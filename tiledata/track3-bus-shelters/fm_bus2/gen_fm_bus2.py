#!/usr/bin/env python3
"""Generate 64x48 3/4 Orthographic Rural Wooden Bus Stop Shelter (fm-bus2-shelter.png)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_BUILDING_GEN = "/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab/harness/building-gen"
PALETTE_PATH = f"{REPO_BUILDING_GEN}/palettes/farm-valley.json"

sys.path.insert(0, REPO_BUILDING_GEN)
from building_gen.palette import load_palette, pixel_sha256, verify_part_image  # noqa: E402

OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "c2f81f53ebc571a1548f5de3c4176babc8991bdc76a0c9cb8ddf2b88dc91684f/"
    "antigravity-acp/brain/2045a1d0-069e-4da2-a5f4-5f88af2eb9f0/"
    "scratch/track3_bus/fm_bus2"
)
SPRITE_PATH = OUT_DIR / "fm-bus2-shelter.png"
PREVIEW_PATH = OUT_DIR / "preview_4x.png"

W, H = 64, 48


def set_px(canvas: np.ndarray, x: int, y: int, rgb: tuple[int, int, int]) -> None:
    if 0 <= x < W and 0 <= y < H:
        canvas[y, x, 0] = rgb[0]
        canvas[y, x, 1] = rgb[1]
        canvas[y, x, 2] = rgb[2]
        canvas[y, x, 3] = 255


def fill_rect(
    canvas: np.ndarray,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    rgb: tuple[int, int, int],
) -> None:
    for yy in range(max(0, y0), min(H, y1 + 1)):
        for xx in range(max(0, x0), min(W, x1 + 1)):
            canvas[yy, xx, 0] = rgb[0]
            canvas[yy, xx, 1] = rgb[1]
            canvas[yy, xx, 2] = rgb[2]
            canvas[yy, xx, 3] = 255


def hline(canvas: np.ndarray, x0: int, x1: int, y: int, rgb: tuple[int, int, int]) -> None:
    fill_rect(canvas, x0, y, x1, y, rgb)


def vline(canvas: np.ndarray, x: int, y0: int, y1: int, rgb: tuple[int, int, int]) -> None:
    fill_rect(canvas, x, y0, x, y1, rgb)


def build_sprite(pal) -> Image.Image:
    r = pal.ramps
    canvas = np.zeros((H, W, 4), dtype=np.uint8)

    wood = r["wood"]          # 0..6 warm dark-to-mid timber
    cedar = r["cedar"]        # 0..6 ash-cedar wood
    cha = r["cha"]            # 0..7 warm honey-cedar wood & shingles
    floorw = r["floorwood"]   # 0..5 warm oak planks
    stone = r["stone"]        # 0..6 cool riverstone
    flag = r["flagstone"]     # 0..5 slate flagstone
    pave = r["pavement"]      # 0..6 grounded contact shadow
    steel = r["steel"]        # 0..6 painted ironwork
    cream = r["cream"]        # 0..6 enamel / paper cream
    glass = r["glass"]        # 0..6 sky-tinted glass
    green = r["green"]        # 0..5 transit bus-stop green & leaves
    foliage = r["foliage"]    # 0..6 deep lush foliage
    moss = r["moss"]          # 0..5 subtle shingle moss
    soil = r["soil"]          # 0..5 planter soil
    pink = r["pink"]          # 0..5 spring blossoms
    yellow = r["yellow"]      # 0..5 blossoms & lantern glow
    orange = r["orange"]      # 0..5 warm amber glow & buds
    red = r["red"]            # 0..5 route map pin & coral flowers
    teal = r["teal"]          # 0..5 route map line

    # =========================================================================
    # 1. CRISP 2PX GROUNDED CONTACT SHADOW AT BOTTOM (y=43..45)
    # =========================================================================
    # Planter grounded 2px shadow (x=2..9, y=43..44)
    hline(canvas, 2, 9, 43, pave[0])
    hline(canvas, 3, 8, 44, stone[0])

    # Main shelter platform curb 2px shadow (x=7..46, y=43..44, plinths dip 1px to y=45)
    hline(canvas, 7, 46, 43, pave[0])
    hline(canvas, 7, 46, 44, stone[0])
    hline(canvas, 7, 10, 45, stone[0])   # 2px under front-left stone plinth (base at y=43)
    hline(canvas, 43, 46, 45, stone[0])  # 2px under front-right stone plinth (base at y=43)

    # Stepping cobble & signpost base 2px shadow (x=47..59, y=43..45)
    hline(canvas, 47, 51, 43, pave[0])
    hline(canvas, 48, 51, 44, stone[0])
    hline(canvas, 52, 59, 44, pave[0])   # signpost plinth ends at y=43 -> 2px shadow at y=44..45
    hline(canvas, 53, 58, 45, stone[0])

    # =========================================================================
    # 2. FLAGSTONE WAITING PLATFORM & STEPPING STONES (y=33..42)
    # =========================================================================
    # Platform top deck (x=8..45, y=33..40)
    fill_rect(canvas, 8, 33, 45, 40, stone[4])
    fill_rect(canvas, 9, 34, 44, 36, flag[3])
    fill_rect(canvas, 9, 37, 44, 39, stone[4])

    # Staggered flagstone joints & crisp sunlit bevels
    hline(canvas, 9, 44, 36, flag[2])
    hline(canvas, 9, 44, 39, stone[3])
    for sx in (15, 22, 29, 36, 41):
        vline(canvas, sx, 34, 36, flag[2])
    for sx in (13, 19, 26, 33, 39):
        vline(canvas, sx, 37, 39, stone[2])
        set_px(canvas, sx + 1, 37, stone[5])

    for hx, hy in ((11, 38), (12, 38), (20, 38), (27, 37), (28, 37), (34, 38), (40, 38)):
        set_px(canvas, hx, hy, stone[5])

    # Tiny moss accents in stone joints
    set_px(canvas, 12, 40, moss[2])
    set_px(canvas, 13, 40, moss[3])
    set_px(canvas, 41, 40, moss[2])

    # Front stone curb (x=10..43, y=40..42)
    hline(canvas, 10, 43, 40, stone[5])
    hline(canvas, 10, 43, 41, stone[3])
    hline(canvas, 10, 43, 42, stone[0])
    for cx in (16, 23, 30, 37):
        vline(canvas, cx, 40, 41, stone[2])
        set_px(canvas, cx + 1, 40, stone[6])

    # Rustic stepping stones bridging shelter to signpost (x=48..51, y=39..42)
    hline(canvas, 48, 51, 39, flag[4])
    fill_rect(canvas, 48, 40, 51, 41, flag[3])
    set_px(canvas, 49, 40, stone[5])
    hline(canvas, 48, 51, 42, stone[0])

    # =========================================================================
    # 3. RECESSED SLATTED BACK WINDBREAK WALL & SIDE RAILS (x=9..44, y=18..33)
    # =========================================================================
    fill_rect(canvas, 10, 18, 43, 33, wood[3])

    # Deep under-eaves shadow (y=18..19)
    hline(canvas, 10, 43, 18, wood[1])
    hline(canvas, 10, 43, 19, wood[2])

    # Horizontal shiplap timber slats (y=20..33) — darker lower zone so bench pops forward
    for py in range(20, 34):
        if py < 27:
            col = floorw[3] if (py % 2 == 0) else wood[3]
        else:
            col = wood[3] if (py % 2 == 0) else wood[2]
        hline(canvas, 10, 43, py, col)

    # Center structural vertical post in back wall (x=25..26, y=18..33)
    vline(canvas, 25, 19, 33, wood[3])
    vline(canvas, 26, 19, 33, wood[1])

    # 3/4 Side windbreak half-walls connecting back wall to front posts
    fill_rect(canvas, 9, 27, 10, 38, wood[3])
    hline(canvas, 9, 10, 27, cha[5])
    vline(canvas, 10, 28, 38, wood[2])

    fill_rect(canvas, 43, 27, 44, 38, wood[2])
    hline(canvas, 43, 44, 27, cha[4])

    # --- Left Bay Country Slatted Window Cutouts (3 paned slots, x=11..23, y=19..23) ---
    fill_rect(canvas, 11, 19, 23, 23, wood[2])
    for wx in (12, 16, 20):
        fill_rect(canvas, wx, 20, wx + 2, 22, glass[4])
        set_px(canvas, wx, 20, glass[3])
        set_px(canvas, wx, 21, glass[5])
        set_px(canvas, wx + 1, 21, glass[6])
        set_px(canvas, wx + 2, 22, glass[5])
    hline(canvas, 11, 23, 23, cha[5])
    set_px(canvas, 11, 23, cha[6])

    # --- Right Bay Framed Route Timetable & Map Board (x=27..39, y=19..24) ---
    # Cleanly separated from the hanging lantern at x=41..42!
    fill_rect(canvas, 27, 19, 39, 24, wood[2])
    hline(canvas, 27, 39, 19, cha[4])   # top oak frame bar
    hline(canvas, 27, 39, 24, cha[3])   # bottom oak frame bar
    vline(canvas, 27, 19, 24, cha[4])   # left lit frame edge
    vline(canvas, 39, 19, 24, wood[1])  # right shaded frame edge

    # Cream paper interior (x=28..38, y=20..23)
    fill_rect(canvas, 28, 20, 38, 23, cream[6])
    # Forest-green header strip (y=20)
    hline(canvas, 28, 38, 20, green[2])
    set_px(canvas, 29, 20, cream[6])
    set_px(canvas, 31, 20, green[4])
    set_px(canvas, 32, 20, green[4])

    # Left mini route map (x=28..32, y=21..23)
    fill_rect(canvas, 28, 21, 32, 23, cream[5])
    set_px(canvas, 29, 23, teal[3])
    set_px(canvas, 30, 22, teal[3])
    set_px(canvas, 31, 22, teal[3])
    set_px(canvas, 32, 21, teal[3])
    set_px(canvas, 30, 21, red[3])      # crisp red stop pin

    # Divider & right timetable rows (x=33..38, y=21..23)
    vline(canvas, 33, 21, 23, cream[3])
    for tx in (34, 36, 37):
        set_px(canvas, tx, 21, steel[3])
        set_px(canvas, tx, 23, steel[2])
    set_px(canvas, 34, 22, orange[3])
    set_px(canvas, 36, 22, cream[3])
    set_px(canvas, 38, 22, cream[4])

    # =========================================================================
    # 4. LONG WOODEN WAITING BENCH (x=12..41, y=24..34)
    # =========================================================================
    # Grounded shadow under bench on flagstone deck (x=13..40, y=33..34)
    fill_rect(canvas, 13, 33, 40, 34, stone[1])
    hline(canvas, 14, 39, 32, wood[1])

    # Backrest vertical posts & top finials at y=24
    for bx in (14, 26, 39):
        set_px(canvas, bx, 24, cha[6])
        vline(canvas, bx, 25, 28, wood[2])

    # Upper horizontal backrest slat (x=13..40, y=25..26)
    hline(canvas, 13, 40, 25, cha[6])
    hline(canvas, 13, 32, 25, cha[7])
    hline(canvas, 13, 40, 26, cha[5])
    set_px(canvas, 40, 26, cha[3])

    # Slatted backrest gap (y=27)
    hline(canvas, 13, 40, 27, wood[2])
    for bx in (14, 26, 39):
        set_px(canvas, bx, 27, cha[4])

    # Lower horizontal backrest slat (x=13..40, y=28)
    hline(canvas, 13, 40, 28, cha[5])

    # Sculpted 3/4 Wooden Armrests on left (x=12, y=27..30) & right (x=41, y=27..30)
    set_px(canvas, 12, 27, cha[7])
    set_px(canvas, 12, 28, cha[5])
    set_px(canvas, 41, 27, cha[5])
    set_px(canvas, 41, 28, wood[3])

    # Generous 3/4 Top Bench Seat (x=12..41, y=29..31)
    hline(canvas, 12, 41, 29, cha[5])
    hline(canvas, 12, 41, 30, cha[6])
    hline(canvas, 13, 36, 30, cha[7])
    hline(canvas, 12, 41, 31, cha[4])
    set_px(canvas, 12, 29, cha[6])
    set_px(canvas, 41, 31, wood[2])
    for gx in (19, 26, 34):
        set_px(canvas, gx, 29, cha[4])
        set_px(canvas, gx + 1, 30, cha[6])

    # Sturdy Bench Legs reaching y=34 (3 pairs)
    for lx in (14, 26, 38):
        vline(canvas, lx, 32, 34, cha[4])
        vline(canvas, lx + 1, 32, 34, wood[2])

    # =========================================================================
    # 5. STURDY FRONT TIMBER POSTS, BRACES & COZY HANGING LANTERN (y=18..43)
    # =========================================================================
    # Front-Left Timber Post (x=7..9, y=18..38) + Cut-Stone Plinth (x=6..10, y=39..43)
    vline(canvas, 6, 18, 38, wood[0])
    vline(canvas, 7, 18, 38, cha[5])
    vline(canvas, 8, 18, 38, cha[4])
    vline(canvas, 9, 18, 38, wood[2])
    hline(canvas, 7, 9, 18, wood[1])
    hline(canvas, 7, 9, 19, wood[2])
    set_px(canvas, 7, 24, cha[6])
    set_px(canvas, 8, 29, wood[3])
    set_px(canvas, 7, 34, cha[6])

    # Left diagonal knee brace (x=10..11, y=18..20)
    set_px(canvas, 10, 20, cha[4])
    set_px(canvas, 10, 19, cha[3])
    set_px(canvas, 11, 18, wood[2])

    # Front-Left Stone Plinth (x=6..10, y=39..43)
    hline(canvas, 6, 10, 39, stone[5])
    set_px(canvas, 6, 39, stone[2])
    fill_rect(canvas, 6, 40, 10, 42, stone[3])
    vline(canvas, 7, 40, 41, stone[4])
    vline(canvas, 6, 40, 42, stone[0])
    vline(canvas, 10, 40, 42, stone[1])
    hline(canvas, 6, 10, 42, stone[1])
    hline(canvas, 7, 10, 43, stone[0])

    # Front-Right Timber Post (x=44..46, y=18..38) + Cut-Stone Plinth (x=43..47, y=39..43)
    vline(canvas, 44, 18, 38, cha[4])
    vline(canvas, 45, 18, 38, wood[3])
    vline(canvas, 46, 18, 38, wood[2])
    vline(canvas, 47, 18, 38, wood[0])
    hline(canvas, 44, 46, 18, wood[1])
    hline(canvas, 44, 46, 19, wood[2])
    set_px(canvas, 44, 25, cha[5])
    set_px(canvas, 45, 31, wood[2])

    # Cozy Warm Brass Lantern hanging in clear shaded alcove (x=41..42, y=18..22)
    set_px(canvas, 41, 18, steel[2])
    hline(canvas, 41, 42, 19, steel[3])
    set_px(canvas, 41, 20, yellow[5])
    set_px(canvas, 42, 20, orange[4])
    set_px(canvas, 41, 21, yellow[4])
    set_px(canvas, 42, 21, orange[3])
    hline(canvas, 41, 42, 22, wood[1])

    # Front-Right Stone Plinth (x=43..47, y=39..43)
    hline(canvas, 43, 47, 39, stone[4])
    set_px(canvas, 47, 39, stone[1])
    fill_rect(canvas, 43, 40, 47, 42, stone[2])
    vline(canvas, 44, 40, 41, stone[3])
    vline(canvas, 43, 40, 42, stone[1])
    vline(canvas, 47, 40, 42, stone[0])
    hline(canvas, 43, 47, 42, stone[1])
    hline(canvas, 43, 46, 43, stone[0])

    # =========================================================================
    # 6. PITCHED CEDAR-SHINGLE CANOPY ROOF (x=4..48, y=2..17)
    # =========================================================================
    # Crisp 0-degree horizontal ridge beam (y=2..4, x=6..46)
    hline(canvas, 5, 47, 2, wood[0])
    set_px(canvas, 5, 3, cha[5])
    set_px(canvas, 47, 3, cha[3])
    hline(canvas, 6, 46, 3, cha[6])
    hline(canvas, 7, 34, 3, cha[7])  # warm morning sunlight across ridge
    for rx in (14, 26, 38):
        set_px(canvas, rx, 3, steel[3])
        set_px(canvas, rx + 1, 3, steel[2])

    hline(canvas, 5, 47, 4, cha[2])
    set_px(canvas, 5, 4, wood[0])
    set_px(canvas, 47, 4, wood[0])
    for rx in (14, 26, 38):
        set_px(canvas, rx, 4, steel[1])

    # Generous sunlit 3/4 cedar-shingle roof slope (y=5..15)
    # Pitched 3/4 trapezoidal flare: x=5..47 (y=5..10) -> x=4..48 (y=11..15)
    shingle_courses = [
        # (yt, ym, yb, xl, xr, seam_xs)
        (5, 6, 7, 5, 47, (9, 13, 18, 22, 27, 31, 36, 40, 44)),
        (8, 9, 10, 5, 47, (8, 11, 16, 20, 25, 29, 34, 38, 42)),
        (11, 12, 13, 4, 48, (7, 12, 15, 19, 23, 28, 32, 37, 41, 45)),
    ]
    for c_idx, (yt, ym, yb, xl, xr, seams) in enumerate(shingle_courses):
        # Base warm honey-cedar tones across full span xl+1..xr-1 (zero interior gaps)
        for xx in range(xl + 1, xr):
            sun_zone = xx < (33 - c_idx * 4)
            c_top = cha[7] if (c_idx == 0 and sun_zone) else (cha[6] if sun_zone else cha[5])
            c_mid = cha[6] if (c_idx == 0 and sun_zone) else (cha[5] if sun_zone else cha[4])
            c_bot = cha[3] if c_idx < 2 else cha[2]
            set_px(canvas, xx, yt, c_top)
            set_px(canvas, xx, ym, c_mid)
            set_px(canvas, xx, yb, c_bot)

        # Individual hand-split cedar shake seams & subtle warm wood variation
        for s_i, sx in enumerate(seams):
            vline(canvas, sx, yt, yb, cha[2] if c_idx == 2 else cha[3])
            if sx + 2 < xr - 1:
                if s_i % 3 == 0:
                    set_px(canvas, sx + 1, yb, cha[4] if c_idx < 2 else cha[3])
                    set_px(canvas, sx + 1, ym, floorw[4])
                elif s_i % 3 == 1:
                    set_px(canvas, sx + 1, ym, cha[4])
                    set_px(canvas, sx + 2, ym, cha[4])
                else:
                    set_px(canvas, sx + 1, yt, cha[5])
                    set_px(canvas, sx + 2, yb, cha[4] if c_idx == 0 else cha[3])

    # Lower eaves shingle course (y=14..15, x=4..48) with overlapping shake tips
    for xx in range(5, 48):
        set_px(canvas, xx, 14, cha[6] if xx < 25 else cha[5])
        set_px(canvas, xx, 15, cha[4] if (xx % 4 in (1, 2)) else cha[3])
    for sx in (8, 12, 16, 21, 25, 30, 34, 39, 43):
        vline(canvas, sx, 14, 15, cha[2])

    # Subtle Ghibli moss tufts nestled naturally on roof shingles
    for mx, my, mc in (
        (9, 8, moss[3]), (10, 8, moss[4]), (10, 9, moss[2]), (11, 9, moss[3]),
        (40, 12, moss[2]), (41, 12, moss[3]), (41, 13, moss[1]), (42, 13, moss[2]),
    ):
        set_px(canvas, mx, my, mc)

    # Crisp Wooden Gable Bargeboards / Side Trim on Left & Right Roof Slopes
    for ry in range(5, 16):
        xl = 5 if ry <= 10 else 4
        xr = 47 if ry <= 10 else 48
        set_px(canvas, xl, ry, wood[0])
        set_px(canvas, xl + 1, ry, cha[6] if ry < 11 else cha[5])
        set_px(canvas, xr - 1, ry, wood[3])
        set_px(canvas, xr, ry, wood[0])
    # Seal the 1px step shoulder at y=10 -> y=11 cleanly
    set_px(canvas, 4, 10, wood[0])
    set_px(canvas, 48, 10, wood[0])

    # Sturdy Eaves Fascia Beam & Exposed Rafter Tails (y=16..17, x=4..48)
    hline(canvas, 4, 48, 16, wood[2])
    hline(canvas, 5, 47, 16, cha[3])
    hline(canvas, 6, 28, 16, cha[4])
    set_px(canvas, 4, 16, wood[0])
    set_px(canvas, 48, 16, wood[0])

    hline(canvas, 5, 47, 17, wood[1])
    set_px(canvas, 5, 17, wood[0])
    set_px(canvas, 47, 17, wood[0])
    for rtx in (8, 14, 20, 26, 32, 38, 44):
        set_px(canvas, rtx, 17, cha[5])
        set_px(canvas, rtx + 1, 17, cha[3])

    # =========================================================================
    # 7. LEFT CORNER FLOWER PLANTER BOX (x=1..8, y=29..42)
    # =========================================================================
    fill_rect(canvas, 1, 36, 8, 42, cha[4])
    vline(canvas, 1, 36, 42, wood[0])
    vline(canvas, 8, 36, 42, wood[1])
    hline(canvas, 1, 8, 42, wood[0])
    # Top rim & dark soil
    hline(canvas, 2, 7, 36, cha[6])
    set_px(canvas, 2, 36, cha[7])
    hline(canvas, 2, 7, 35, soil[1])
    # Planter vertical staves & iron hoop
    vline(canvas, 2, 37, 41, cha[5])
    vline(canvas, 4, 37, 41, wood[3])
    vline(canvas, 6, 37, 41, wood[3])
    vline(canvas, 7, 37, 41, wood[2])
    hline(canvas, 2, 7, 39, steel[2])
    set_px(canvas, 2, 39, steel[4])

    # Lush overflowing country foliage & colorful blossoms (x=1..9, y=29..36)
    leaf_pixels = [
        (1, 34, foliage[1]), (2, 34, green[2]), (3, 34, green[3]), (4, 34, foliage[2]),
        (5, 34, green[3]), (6, 34, green[2]), (7, 34, foliage[1]), (8, 34, foliage[1]),
        (1, 33, foliage[1]), (2, 33, green[3]), (3, 33, green[4]), (4, 33, green[3]),
        (5, 33, green[4]), (6, 33, green[3]), (7, 33, green[2]), (8, 33, foliage[1]),
        (1, 32, foliage[2]), (2, 32, green[4]), (3, 32, green[4]), (4, 32, green[5]),
        (5, 32, green[3]), (6, 32, green[4]), (7, 32, foliage[2]),
        (2, 31, foliage[2]), (3, 31, green[4]), (4, 31, green[3]), (5, 31, green[4]),
        (6, 31, foliage[2]),
        (4, 30, foliage[2]), (5, 30, green[3]),
        # Trailing ivy leaves cascading over front of planter
        (3, 35, green[3]), (6, 35, green[2]), (3, 36, green[4]), (6, 36, green[3]),
        (3, 37, foliage[2]),
    ]
    for lx, ly, lc in leaf_pixels:
        set_px(canvas, lx, ly, lc)

    flower_pixels = [
        (2, 31, pink[4]), (2, 32, pink[5]), (3, 32, pink[4]),      # left rose pink cluster
        (5, 30, yellow[5]), (5, 31, orange[4]), (4, 31, yellow[4]),# top sunny marigold
        (7, 32, red[4]), (6, 32, pink[5]),                         # right coral-pink blossom
        (4, 33, yellow[5]),                                        # lower bright floret
    ]
    for fx, fy, fc in flower_pixels:
        set_px(canvas, fx, fy, fc)

    # =========================================================================
    # 8. CLASSIC ROUND GREEN-AND-CREAM BUS STOP SIGNPOST (x=50..60, y=10..43)
    # =========================================================================
    # Note: x=49 is completely open breathing air between roof (x=4..48) and sign (x=50..60)!
    # Painted iron signpost pole (x=54..56, y=21..38)
    vline(canvas, 54, 21, 38, steel[4])
    vline(canvas, 55, 21, 38, steel[3])
    vline(canvas, 56, 21, 38, steel[1])
    hline(canvas, 54, 56, 32, cream[5])
    set_px(canvas, 56, 32, cream[3])
    hline(canvas, 54, 56, 33, green[2])

    # Chamfered Stone Bollard Base (x=52..58, y=39..43)
    hline(canvas, 53, 57, 39, stone[5])
    set_px(canvas, 52, 39, stone[2])
    set_px(canvas, 58, 39, stone[1])
    fill_rect(canvas, 52, 40, 58, 42, stone[3])
    vline(canvas, 53, 40, 41, stone[4])
    vline(canvas, 52, 40, 43, stone[0])
    vline(canvas, 58, 40, 43, stone[0])
    hline(canvas, 53, 57, 42, stone[2])
    hline(canvas, 52, 58, 43, stone[0])

    # Mounted Rectangular Route Timetable Plate on Pole (x=52..58, y=22..28)
    fill_rect(canvas, 52, 22, 58, 28, steel[1])
    hline(canvas, 52, 57, 22, steel[3])
    fill_rect(canvas, 53, 23, 57, 27, cream[6])
    hline(canvas, 53, 57, 23, green[2])
    set_px(canvas, 54, 23, green[4])
    for sy in (25, 27):
        set_px(canvas, 53, sy, steel[3])
        set_px(canvas, 55, sy, steel[3])
        set_px(canvas, 56, sy, cream[3])
    set_px(canvas, 53, 26, orange[3])
    set_px(canvas, 55, 26, cream[4])

    # Canonical 11x11 Rotational-Symmetric Pixel Circle (x=50..60, y=10..20)
    # Row widths: 3, 7, 9, 9, 11, 11, 11, 9, 9, 7, 3
    circle_spans = {
        10: (54, 56),
        11: (52, 58),
        12: (51, 59),
        13: (51, 59),
        14: (50, 60),
        15: (50, 60),
        16: (50, 60),
        17: (51, 59),
        18: (51, 59),
        19: (52, 58),
        20: (54, 56),
    }
    # Paint interior first, then exact 4-connected 1px outer ring
    for cy, (cxl, cxr) in circle_spans.items():
        for cx in range(cxl, cxr + 1):
            if cy <= 13:
                col = green[4] if (cy <= 12 and cx <= 55) else (green[3] if cx <= 56 else green[2])
            elif cy in (14, 15, 16):
                col = cream[6] if cx <= 57 else cream[5]
            else:
                col = green[3] if (cy == 17 and cx <= 54) else (green[2] if cx <= 56 else green[1])
            set_px(canvas, cx, cy, col)

    # Miniature recognizable green bus emblem centered on cream band (x=53..57, y=14..16)
    fill_rect(canvas, 53, 14, 57, 15, green[2])
    set_px(canvas, 54, 14, glass[6])   # left windshield pane
    set_px(canvas, 56, 14, glass[6])   # right windshield pane
    set_px(canvas, 53, 15, yellow[5])  # left headlight
    set_px(canvas, 57, 15, yellow[5])  # right headlight
    set_px(canvas, 54, 16, steel[1])   # left wheel
    set_px(canvas, 56, 16, steel[1])   # right wheel

    # Crisp 1px outer circular contour ring around the 11x11 disc
    for cy, (cxl, cxr) in circle_spans.items():
        for cx in range(cxl, cxr + 1):
            on_edge = (
                cy in (10, 20)
                or cx in (cxl, cxr)
                or (cx < circle_spans[cy - 1][0] or cx > circle_spans[cy - 1][1])
                or (cx < circle_spans[cy + 1][0] or cx > circle_spans[cy + 1][1])
            )
            if on_edge:
                rim_col = steel[1] if (cy <= 13 and cx <= 54) else green[0]
                set_px(canvas, cx, cy, rim_col)

    # Top-left glossy enamel specular catchlight inside upper green crescent
    set_px(canvas, 53, 12, green[5])
    set_px(canvas, 54, 11, green[5])

    return Image.fromarray(canvas, mode="RGBA")


def build_preview_4x(sprite: Image.Image, pal) -> Image.Image:
    """Render 256x192 (4x nearest-neighbor) preview on neutral pastoral grass & cobble ground."""
    r = pal.ramps
    lawn = r["lawn"]
    moss = r["moss"]
    earth = r["earth"]
    stone = r["stone"]
    flag = r["flagstone"]

    bg = np.zeros((H, W, 4), dtype=np.uint8)
    for yy in range(H):
        for xx in range(W):
            if yy < 39:
                checker = ((xx // 2) + (yy // 2)) % 3
                col = moss[3] if checker != 0 else moss[4]
                if (xx * 7 + yy * 13) % 19 == 0:
                    col = lawn[4]
            elif yy == 39:
                col = earth[2] if (xx % 3 != 0) else earth[3]
            else:
                brick_off = 2 if ((yy - 40) // 2) % 2 == 1 else 0
                if (yy - 40) % 2 == 0 and (xx + brick_off) % 4 == 0:
                    col = flag[2]
                else:
                    col = stone[3] if ((xx + brick_off) // 4 + (yy - 40) // 2) % 2 == 0 else flag[3]
            bg[yy, xx, 0] = col[0]
            bg[yy, xx, 1] = col[1]
            bg[yy, xx, 2] = col[2]
            bg[yy, xx, 3] = 255

    bg_im = Image.fromarray(bg, mode="RGBA")
    comp = Image.alpha_composite(bg_im, sprite)
    return comp.resize((W * 4, H * 4), resample=Image.Resampling.NEAREST)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    sprite = build_sprite(pal)
    if sprite.size != (W, H):
        raise ValueError(f"Expected {W}x{H} sprite, got {sprite.size}")
    sprite.save(SPRITE_PATH)

    report = verify_part_image(SPRITE_PATH, pal)
    if not report.ok:
        raise ValueError(f"verify_part_image failed: {report.errors}")
    if report.palette_violations != 0:
        raise ValueError(f"Expected pv=0, got {report.palette_violations}")
    if report.alpha_violations != 0:
        raise ValueError(f"Expected av=0, got {report.alpha_violations}")
    if report.pure_black_pixels != 0:
        raise ValueError(f"Expected pure_black=0, got {report.pure_black_pixels}")

    preview = build_preview_4x(sprite, pal)
    if preview.size != (W * 4, H * 4):
        raise ValueError(f"Expected 256x192 preview, got {preview.size}")
    preview.save(PREVIEW_PATH)

    sha = pixel_sha256(sprite)
    print(
        f"PASS fm-bus2-shelter.png ({report.width}x{report.height}) | "
        f"opaque={report.opaque_pixels} | colors={report.unique_colors} | "
        f"pv={report.palette_violations} | av={report.alpha_violations} | "
        f"pure_black={report.pure_black_pixels} | "
        f"dark0_ratio={report.interior_dark0_ratio:.4f} | sha256={sha}"
    )


if __name__ == "__main__":
    main()
