#!/usr/bin/env python3
"""
Standalone fresh blank-slate generator for beodeul_city 3/4 RPG sprite:
  bd-eco-grove-windbreak-ns (48x96 px = 3x6 tiles)

Sculpts a north-south staggered 3-tree 3/4 woodland oak windbreak border:
  - North tree crown (y=03..34, shifted right-center x=12..45) + cylindrical shaded
    oak trunk descending on the right (x=31..39, y=31..48) behind South tree's crown
  - Middle overlapping tree crown (y=23..56, shifted left x=02..35) overlapping North
    tree's lower-left and casting a crisp 45-deg top-left leaf-notched shadow onto
    Foreground South tree's upper-left shoulder + grounded cylindrical trunk & roots
    clearly visible on the mid-left (x=05..15, y=54..76)
  - Foreground south tree crown (y=46..77, shifted right-center x=11..46) with heroic
    V-forked cylindrical root-flared oak trunk grounded at y=74..92, mossy slate
    windbreak stones, low woodland shrubs, amber fungi accent, and 2px dark base shadow.

100% locked to palette_oak_ecosystem_24.json (pv=0, av=0, #000000=0, binary alpha).
Zero smooth spheres/ellipses/blobs: every crown is built from solid interlocking
jagged serrated 2-5px leaf-tuft bough shelves lit from 45-deg top-left.
"""

from pathlib import Path
from collections import deque
from PIL import Image

W, H = 48, 96

# Locked 24-color palette: palette_oak_ecosystem_24.json
PAL = {
    # Foliage / Moss (0=darkest -> 5=brightest)
    "F0": (0x07, 0x1D, 0x1B, 255),  # #071d1b darkest ink green (bottom-right overhang & 2px foot shadow)
    "F1": (0x13, 0x31, 0x20, 255),  # #133120 deep canopy crevice / cast shadow
    "F2": (0x25, 0x4D, 0x2C, 255),  # #254d2c cool shaded under-plane green
    "F3": (0x36, 0x63, 0x24, 255),  # #366324 rich core oak green
    "F4": (0x58, 0x79, 0x37, 255),  # #587937 warm lit olive leaf clusters
    "F5": (0x94, 0xB3, 0x53, 255),  # #94b353 sunlit top-left chartreuse leaf tips
    # Bark / Wood (0=darkest -> 3=brightest)
    "B0": (0x2E, 0x20, 0x16, 255),  # #2e2016 deep right bark sel-out & under-canopy trunk shadow
    "B1": (0x4C, 0x36, 0x20, 255),  # #4c3620 shaded right-center bark & root furrow
    "B2": (0x70, 0x50, 0x2E, 255),  # #70502e warm mid-brown cylindrical core bark
    "B3": (0x96, 0x70, 0x42, 255),  # #967042 sunlit left bark ridge & flared root highlight
    # Mossy Slate Stone (0=darkest -> 4=brightest)
    "S0": (0x2B, 0x39, 0x34, 255),  # #2b3934 stone bottom/right crevice
    "S1": (0x6F, 0x7C, 0x78, 255),  # #6f7c78 shaded stone front face
    "S2": (0x92, 0x94, 0x91, 255),  # #929491 mid slate stone bevel
    "S3": (0xB4, 0xC8, 0xB0, 255),  # #b4c8b0 lit mossy-slate top plane
    "S4": (0xD9, 0xD2, 0xBE, 255),  # #d9d2be crisp top-left stone bevel glint
    # Woodland Fungi accent
    "M1": (0xA2, 0x5A, 0x30, 255),  # #a25a30 shaded amber cap
    "M2": (0xDC, 0x9F, 0x5C, 255),  # #dc9f5c lit amber mushroom cap
    "M3": (0xFF, 0xF0, 0xC0, 255),  # #fff0c0 pale mushroom stem
}

RAMP_OF = {}
for prefix in ("F", "B", "S", "M"):
    for k, rgba in PAL.items():
        if k.startswith(prefix):
            RAMP_OF[rgba] = prefix


# Handcrafted chunky serrated Keyaki/Beodeul oak bough-shelf templates.
# Digits '5'..'0' denote local 45-deg top-left foliage planes:
#   5 = bold sunlit top-left leaf-tuft pad (with crisp 2-3px '4' leaf-notch accents)
#   4 = warm olive upper-mid leaf tufts
#   3 = rich core oak green leaf tufts
#   2 = cool shaded lower-right turn
#   1 = deep bough-crevice shadow
#   0 = darkest bottom-right overhang lip
BOUGHS = {
    # Broad triple-tuft serrated crown apex shelf (21x12)
    "apex_triple": [
        "....55555...5555.....",
        "..55555555.555554.44.",
        ".5554455555555544443.",
        "555555555445554443332",
        "555555555544444333221",
        ".55444554444333332211",
        ".44444443334333222110",
        "..4433333333222221100",
        ".4433322333222111100.",
        "..33222222211111000..",
        "...22111.22111000....",
        "....110...11000......",
    ],
    # Jagged windswept left-projecting bough fan (16x12)
    "bough_left": [
        "....55555..555..",
        "..555555555544..",
        ".55544555554443.",
        "5555555544443332",
        "5555544444333221",
        "5544444334332211",
        ".444333333222110",
        "4443322332221100",
        ".333222222111000",
        "..3322111111000.",
        "...22110.11000..",
        "....100...000...",
    ],
    # Serrated right-stepping shoulder/flank bough (16x11)
    "bough_right": [
        "...55555..444...",
        ".5555554444443..",
        "555554443344332.",
        "5544443333332221",
        ".444333223322111",
        ".333322222221100",
        "..33222112211100",
        "...2211111111000",
        "...211100.11000.",
        "....1100...000..",
    ],
    # Wide foreground interlocking heart shelf with serrated lower tufts (19x11)
    "heart_shelf": [
        "...555555..5555....",
        ".555555555555544...",
        "555445555555444332.",
        "5555555545544433221",
        "5554445544433332211",
        ".444444433333222110",
        "4443344332232221100",
        ".33333322222211100.",
        "..3322211122111000.",
        "...221110.111000...",
    ],
    # Deep overhanging lower skirt with notched leaf tips (17x8)
    "skirt_wide": [
        "..4444..44433....",
        ".4444334433322...",
        "443333333322211..",
        "3332233222211110.",
        ".3322222112111000",
        "..22211111111000.",
        "...211001110000..",
        "....100..1000....",
    ],
    # Solid interior core backing (prevents any sky holes while keeping jagged margin) (18x9)
    "core_backing": [
        "...3333..33222....",
        ".33332233222211...",
        "3332222222211111..",
        "32222112211111110.",
        "222111111111111000",
        ".22111111111110000",
        ".2111111111110000.",
        "..11110011110000..",
        "...1100..110000...",
    ],
    # Low jagged woodland shrub (12x6)
    "shrub_bush": [
        "...555..44..",
        ".5555444433.",
        "554444333221",
        "443333222110",
        ".33222111100",
        "..221100000.",
    ],
}

RAMP_SUNLIT = {"5": "F5", "4": "F4", "3": "F3", "2": "F2", "1": "F1", "0": "F0"}
RAMP_MIDLIT = {"5": "F4", "4": "F4", "3": "F3", "2": "F2", "1": "F1", "0": "F0"}
RAMP_SHADED = {"5": "F3", "4": "F3", "3": "F2", "2": "F1", "1": "F1", "0": "F0"}
RAMP_CASTSH = {"5": "F2", "4": "F2", "3": "F1", "2": "F1", "1": "F0", "0": "F0"}


def fill_rows(grid, x0, y0, rows, cmap):
    for dy, row in enumerate(rows):
        y = y0 + dy
        if not (0 <= y < H):
            continue
        for dx, ch in enumerate(row):
            if ch in (".", " "):
                continue
            x = x0 + dx
            if 0 <= x < W and ch in cmap and cmap[ch] is not None:
                grid[y][x] = PAL[cmap[ch]]


def stamp_bough(grid, name, x0, y0, ramp=RAMP_SUNLIT):
    fill_rows(grid, x0, y0, BOUGHS[name], ramp)


def draw_north_tree(grid):
    """
    Tree 1 (North / Back-East anchor):
      - Jagged 6-bough oak crown spanning x=12..45, y=03..34
      - Cylindrical shaded oak trunk descending at x=30..39, y=31..48 cleanly tucking
        behind Foreground South Tree's upper-right crown (no floating side bush!)
    """
    north_trunk = [
        ".0000..0000.",  # y=31 V-forked boughs under North canopy shadow
        "..001101100.",  # y=32
        "...1221110..",  # y=33
        "...2222110..",  # y=34
        "...3222110..",  # y=35 45-deg sunlit left bark ridge emerges
        "...3322110..",  # y=36
        "...3321110..",  # y=37 diagonal bark furrow
        "...3221210..",  # y=38
        "...3322210..",  # y=39
        "...3322110..",  # y=40
        "...3221110..",  # y=41
        "..332221100.",  # y=42 slight flare before tucking behind South crown
        "..332212100.",  # y=43
        "..322111100.",  # y=44
        "..221111000.",  # y=45
        "..111110000.",  # y=46 tucks behind South Tree's upper-right crown
        "..00000000..",  # y=47
    ]
    fill_rows(grid, 29, 31, north_trunk, {"3": "B3", "2": "B2", "1": "B1", "0": "B0"})

    # Solid interior core backing (zero sky holes inside North crown!)
    stamp_bough(grid, "core_backing", 16, 13, RAMP_SHADED)
    stamp_bough(grid, "core_backing", 24, 18, RAMP_SHADED)
    stamp_bough(grid, "core_backing", 16, 20, RAMP_SHADED)

    # Lower overhanging skirts (y=23..34)
    stamp_bough(grid, "skirt_wide", 15, 24, RAMP_SHADED)
    stamp_bough(grid, "skirt_wide", 27, 25, RAMP_SHADED)
    stamp_bough(grid, "bough_right", 30, 20, RAMP_MIDLIT)

    # Mid-tier windswept bough shelves (y=12..26)
    stamp_bough(grid, "bough_right", 30, 12, RAMP_MIDLIT)
    stamp_bough(grid, "bough_left", 12, 13, RAMP_SUNLIT)
    stamp_bough(grid, "heart_shelf", 21, 15, RAMP_SUNLIT)

    # Sunlit jagged North Apex crown shelf (y=03..15)
    stamp_bough(grid, "bough_left", 15, 6, RAMP_SUNLIT)
    stamp_bough(grid, "apex_triple", 20, 3, RAMP_SUNLIT)

    # Crisp warm bark branch-knuckle peeks inside deep crevices
    fill_rows(grid, 29, 24, ["22", "10"], {"2": "B2", "1": "B1", "0": "B0"})
    fill_rows(grid, 22, 14, ["21", "10"], {"2": "B2", "1": "B1", "0": "B0"})


def draw_middle_tree(grid):
    """
    Tree 2 (Middle Overlapping West/Left zigzag oak):
      - Crown spans x=02..35, y=23..56 (shifted strongly LEFT from North Tree!)
      - Overlaps cleanly in front of North Tree's lower-left (y=23..34) with a crisp
        dark separation pocket on North Tree behind it (zero pinhole gap!)
      - Cylindrical 45-deg shaded trunk & flared roots clearly visible on the left
        at x=05..17, y=53..76
    """
    # Deep dark occlusion pocket bridging North Tree's lower belly behind Tree 2's upper rim
    fill_rows(
        grid,
        15,
        21,
        [
            "..221111111111000...",
            ".21111110000000000..",
            ".111100000000000000.",
            "111000000000000000..",
        ],
        {"2": "F2", "1": "F1", "0": "F0"},
    )

    # Tree 2 cylindrical trunk + forked bough collar + splayed 3/4 roots (x=5..18, y=53..76)
    mid_trunk = [
        ".0000...00000.",  # y=53 V-forked primary branches under canopy shadow
        "..0110000110..",  # y=54
        "..222111110...",  # y=55
        "..322211110...",  # y=56 45-deg sunlit left bark ridge
        "..332221110...",  # y=57
        "..332211110...",  # y=58 diagonal bark furrow
        "..333212110...",  # y=59
        "..332222110...",  # y=60
        "..322211110...",  # y=61
        "..332221100...",  # y=62
        "...33221110...",  # y=63 organic taper
        "..333221110...",  # y=64
        "..332212110...",  # y=65 lower diagonal bark furrow
        "..332222110...",  # y=66
        ".33322211100..",  # y=67 root collar flare
        ".33222121100..",  # y=68
        "3322132211100.",  # y=69 splayed 3/4 root toes divide
        "3321032211110.",  # y=70
        "321003211000..",  # y=71 solid bark/shadow seat into shrub below
        "2100021000....",  # y=72
    ]
    fill_rows(grid, 5, 53, mid_trunk, {"3": "B3", "2": "B2", "1": "B1", "0": "B0"})

    # Solid interior core backing for Middle Tree (zero sky holes!)
    stamp_bough(grid, "core_backing", 6, 33, RAMP_SHADED)
    stamp_bough(grid, "core_backing", 13, 39, RAMP_SHADED)
    stamp_bough(grid, "core_backing", 7, 42, RAMP_SHADED)

    # 1) Lower shaded overhang skirts (y=46..56)
    stamp_bough(grid, "skirt_wide", 3, 48, RAMP_SHADED)
    stamp_bough(grid, "skirt_wide", 14, 49, RAMP_SHADED)
    stamp_bough(grid, "bough_right", 19, 43, RAMP_MIDLIT)

    # 2) Broad mid-tier windswept shelves jutting West to x=2 (y=31..49)
    stamp_bough(grid, "bough_left", 2, 39, RAMP_MIDLIT)
    stamp_bough(grid, "bough_right", 20, 33, RAMP_MIDLIT)
    stamp_bough(grid, "bough_left", 2, 30, RAMP_SUNLIT)
    stamp_bough(grid, "heart_shelf", 10, 38, RAMP_SUNLIT)

    # 3) Sunlit Upper-Right Overlapping Bough & Middle Tree Jagged Apex (y=23..37)
    stamp_bough(grid, "bough_right", 18, 27, RAMP_SUNLIT)
    stamp_bough(grid, "heart_shelf", 9, 30, RAMP_SUNLIT)
    stamp_bough(grid, "apex_triple", 6, 23, RAMP_SUNLIT)

    # Crisp warm bark branch-knuckle peeks inside deep crevices
    fill_rows(grid, 12, 48, ["21", "10"], {"2": "B2", "1": "B1", "0": "B0"})
    fill_rows(grid, 20, 37, ["22", "10"], {"2": "B2", "1": "B1", "0": "B0"})


def draw_foreground_south_tree_and_windbreak_base(grid):
    """
    Tree 3 (Foreground South Hero Oak + Continuous N-S Woodland Windbreak Base):
      - Shifted slightly east (crown x=11..46, y=46..77) so Middle Tree's cylindrical
        trunk on the left (x=5..13, y=56..73) stands out in crisp 3/4 depth!
      - Receives a bold 45-deg top-left cast shadow across x=13..27, y=47..56 from
        Middle Tree's overhanging canopy.
      - Muscular V-forked cylindrical trunk & splayed 3/4 roots grounded at y=73..92,
        flanked by mossy slate stones, woodland shrubs, amber fungi, and 2px foot shadow.
    """
    # 1) Diagonal N-S mossy woodland windbreak berm & shrubs (y=71..91)
    stamp_bough(grid, "shrub_bush", 3, 71, RAMP_SUNLIT)
    stamp_bough(grid, "shrub_bush", 7, 76, RAMP_MIDLIT)

    turf_berm = [
        "..44332211...........................",  # y=79
        "..443332221111.......................",  # y=80
        "...3332221111111.........443322......",  # y=81
        "...4433221111111111111..44433221.....",  # y=82
        "....33222111111111111113333222110....",  # y=83
        ".....22211111111111111112222111100...",  # y=84
        ".....211111111111111111112211111000..",  # y=85
        "......11111111111111111111111111000..",  # y=86
        "......11111111111111111111111111000..",  # y=87
        ".......001111111111111111111111000...",  # y=88
        "........0000111111111111111111000....",  # y=89
        "..........0000011111111111110000.....",  # y=90
    ]
    fill_rows(grid, 6, 79, turf_berm, {"4": "F4", "3": "F3", "2": "F2", "1": "F1", "0": "F0"})

    # Right low woodland shrub tucked under South Tree's right skirt (x=35..46, y=78..85)
    stamp_bough(grid, "shrub_bush", 35, 78, RAMP_MIDLIT)

    # 2) Left mossy slate windbreak boulder (x=8..18, y=82..89)
    left_stone = [
        "..44333mm.",  # y=82 3/4 sunlit top plane + moss cap
        ".443333mmm",  # y=83
        ".3332222nn",  # y=84 1px bevel lip
        ".222111110",  # y=85 shaded vertical front face
        ".221111100",  # y=86
        "..0001100.",  # y=87 stone base crevice
    ]
    fill_rows(
        grid,
        8,
        82,
        left_stone,
        {"4": "S4", "3": "S3", "2": "S2", "1": "S1", "0": "S0", "m": "F4", "n": "F3"},
    )

    # 3) Foreground Hero V-Forked Cylindrical Oak Trunk & Splayed 3/4 Roots (x=16..38, y=73..91)
    south_trunk = [
        "00000......000000.....",  # y=73 broad V-forked boughs emerging under canopy
        ".022100...0011100.....",  # y=74
        "..322110.0122110......",  # y=75 lit left bough fork + shaded right bough fork
        "...332210122110.......",  # y=76 forks unite into sturdy main cylinder
        "....33222221110.......",  # y=77 45-deg sunlit left bark ridge
        "....33322211110.......",  # y=78
        "....33322112110.......",  # y=79 diagonal bark furrow (zero 2x2 square holes!)
        "....33221122110.......",  # y=80
        "....33222221110.......",  # y=81
        "....33322112110.......",  # y=82 lower diagonal bark furrow
        "....33221222110.......",  # y=83
        "...3332222211100......",  # y=84 muscular root buttress flare
        "..333222222111100.....",  # y=85
        ".33221333221221100....",  # y=86 3 splayed 3/4 root toes divide
        "33210.332210.221100...",  # y=87 left, center-front, and right root toes
        "33200..32210..221100..",  # y=88
        "2200...32100...221100.",  # y=89
        "000....0000.....0000..",  # y=90 grounded root tips
    ]
    fill_rows(grid, 16, 73, south_trunk, {"3": "B3", "2": "B2", "1": "B1", "0": "B0"})

    # 4) Right mossy slate stone nestled beside right root toe (x=34..44, y=84..90)
    right_stone = [
        "..mm33443.",  # y=84 moss shoulder + 3/4 top lit plane
        ".nn333332.",  # y=85
        ".222211110",  # y=86 bevel + front face
        ".221111100",  # y=87 front face
        "..0011100.",  # y=88 base crevice
    ]
    fill_rows(
        grid,
        34,
        84,
        right_stone,
        {"4": "S4", "3": "S3", "2": "S2", "1": "S1", "0": "S0", "m": "F4", "n": "F3"},
    )

    # 5) Woodland amber mushroom cluster tucked beside left root toe (>=2px clusters)
    fill_rows(
        grid,
        19,
        88,
        [
            "221.",
            "2211",
            ".33.",
        ],
        {"2": "M2", "1": "M1", "3": "M3"},
    )

    # 6) Solid opaque 2px dark grounded contact shadow hugging the entire diagonal foot (zero gaps!)
    fill_rows(grid, 4, 76, ["0000..", ".0000."], {"0": "F0"})
    fill_rows(
        grid,
        8,
        88,
        [
            ".00000000....................000000.",  # y=88 seals stone undersides cleanly
            "..00000000..................0000000.",  # y=89
            "....00000000..............00000000..",  # y=90
            "......000000000000000000000000000...",  # y=91 main 2px foreground contact shadow row 1
            "........00000000000000000000000.....",  # y=92 main 2px foreground contact shadow row 2
        ],
        {"0": "F0"},
    )

    # ---------------- FOREGROUND SOUTH TREE CANOPY (x=11..46, y=46..77) ----------------
    # Solid interior core backing (zero sky holes inside South crown!)
    stamp_bough(grid, "core_backing", 16, 53, RAMP_SHADED)
    stamp_bough(grid, "core_backing", 25, 57, RAMP_SHADED)
    stamp_bough(grid, "core_backing", 18, 63, RAMP_SHADED)

    # 1) Upper-Left Cast-Shadow Bough (x=14..29, y=47..57):
    #    Positioned directly down-right of Middle Tree's overhanging crown -> crisp cast shadow!
    stamp_bough(grid, "bough_left", 14, 47, RAMP_CASTSH)
    stamp_bough(grid, "skirt_wide", 16, 51, RAMP_SHADED)

    # 2) Lower overhanging skirts above trunk V-fork (y=66..77)
    stamp_bough(grid, "skirt_wide", 14, 66, RAMP_SHADED)
    stamp_bough(grid, "skirt_wide", 27, 67, RAMP_SHADED)
    stamp_bough(grid, "skirt_wide", 20, 68, RAMP_MIDLIT)

    # 3) Eastern windswept flank boughs (x=30..46, y=53..73)
    stamp_bough(grid, "bough_right", 30, 61, RAMP_SHADED)
    stamp_bough(grid, "bough_right", 30, 52, RAMP_MIDLIT)

    # 4) Upper-Right Sunlit Crown Apex (x=25..45, y=46..58) - emerges out of Middle Tree's shadow!
    stamp_bough(grid, "apex_triple", 25, 46, RAMP_SUNLIT)

    # 5) Forward-Projecting Mid-Left & Center Sunlit Boughs (x=11..38, y=54..70) - jut forward into sun!
    stamp_bough(grid, "bough_left", 11, 56, RAMP_SUNLIT)
    stamp_bough(grid, "heart_shelf", 20, 61, RAMP_MIDLIT)
    stamp_bough(grid, "heart_shelf", 20, 54, RAMP_SUNLIT)

    # Crisp warm bark branch-knuckle peeks inside deep foreground crevices
    fill_rows(grid, 26, 66, ["22", "10"], {"2": "B2", "1": "B1", "0": "B0"})
    fill_rows(grid, 34, 60, ["21", "10"], {"2": "B2", "1": "B1", "0": "B0"})
    fill_rows(grid, 19, 65, ["21", "10"], {"2": "B2", "1": "B1", "0": "B0"})


def enforce_open_topleft_selout(grid):
    """
    Ensure zero dark outline ring along top-left sunlit crown contours:
    any F0/F1 pixel on an upper-left outer corner (exposed to transparent air above and left)
    above the base turf (y < 71) is lifted into lit/mid foliage.
    """
    for y in range(71):
        for x in range(W):
            c = grid[y][x]
            if c in (PAL["F0"], PAL["F1"]):
                top_empty = (y == 0) or (grid[y - 1][x] is None)
                left_empty = (x == 0) or (grid[y][x - 1] is None)
                if top_empty and left_empty:
                    grid[y][x] = PAL["F2"] if (13 <= x <= 26 and 46 <= y <= 54) else PAL["F4"]


def eliminate_1px_speckles(grid, passes=8):
    """
    Merge any isolated 1px 4-connected color singletons created where stamps overlap
    into their best matching adjacent multi-pixel cluster (same material ramp preferred),
    guaranteeing crisp 2-5px+ pixel clusters with zero 1px hash noise.
    """
    for _ in range(passes):
        changed = False
        visited = [[False] * W for _ in range(H)]
        for y in range(H):
            for x in range(W):
                c = grid[y][x]
                if c is None or visited[y][x]:
                    continue
                comp = []
                q = deque([(x, y)])
                visited[y][x] = True
                while q:
                    cx, cy = q.popleft()
                    comp.append((cx, cy))
                    for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                        if 0 <= nx < W and 0 <= ny < H and not visited[ny][nx] and grid[ny][nx] == c:
                            visited[ny][nx] = True
                            q.append((nx, ny))
                if len(comp) == 1:
                    px, py = comp[0]
                    neighbors = []
                    for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                        if 0 <= nx < W and 0 <= ny < H and grid[ny][nx] is not None:
                            neighbors.append(grid[ny][nx])
                    if not neighbors:
                        grid[py][px] = None
                        changed = True
                    else:
                        my_ramp = RAMP_OF.get(c, "")
                        same_ramp = [n for n in neighbors if RAMP_OF.get(n, "") == my_ramp]
                        pool = same_ramp if same_ramp else neighbors
                        best = max(set(pool), key=pool.count)
                        grid[py][px] = best
                        changed = True
        if not changed:
            break


def main():
    grid = [[None for _ in range(W)] for _ in range(H)]

    draw_north_tree(grid)
    draw_middle_tree(grid)
    draw_foreground_south_tree_and_windbreak_base(grid)
    enforce_open_topleft_selout(grid)
    eliminate_1px_speckles(grid, passes=8)

    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()
    for y in range(H):
        for x in range(W):
            if grid[y][x] is not None:
                px[x, y] = grid[y][x]

    out_path = Path(__file__).resolve().parent / "pieces" / "bd-eco-grove-windbreak-ns.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG")
    print(f"Wrote {out_path} ({W}x{H})")


if __name__ == "__main__":
    main()
