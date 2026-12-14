#!/usr/bin/env python3
"""
Blank-slate standalone pixel-art generator for:
  bd-eco-grove-corner-ne (80x80 px = 5x5 tiles)

Sculpts an L-shaped 3/4 northeast forest corner grove framing an open southwest
glade pocket:
  1. Tall anchor oak at top-right (x=28..76, y=03..54) with visible mid-ground trunk
  2. Medium overlapping oak extending west along top-left (x=04..42, y=06..48)
  3. Inner-corner beveled 3/4 mossy slate boulder anchor (x=20..41, y=46..59)
  4. Foreground oak extending south along bottom-right (x=34..76, y=32..76)

100% locked to palette_oak_ecosystem_24.json. Zero blob()/fillEllipse/radial
gradients, zero floating 2x2 bark holes, zero internal crown sky-holes, open
top-left sel-out, jagged serrated 2-5px Keyaki/Beodeul oak leaf-tuft shelves,
cylindrical trunks with low-slung organic 3/4 root flares, and 2px grounded
base contact shadows.
"""

from pathlib import Path
from collections import deque
from PIL import Image

W, H = 80, 80

PALETTE_HEX = {
    # Foliage / Moss (dark -> bright)
    "0": "#071d1b",  # deepest overhang & 2px grounded contact shadow
    "1": "#133120",  # deep crevice shadow between overlapping leaf shelves
    "2": "#254d2c",  # lower-mid shaded forest green
    "3": "#366324",  # core rich oak mid-green
    "4": "#587937",  # sunlit upper-mid olive-green (open top-left sel-out)
    "5": "#94b353",  # sunlit top-left crown leaf-tuft highlight
    # Bark / Wood (dark -> bright)
    "b": "#2e2016",  # dark right bark contour & under-canopy collar shadow
    "c": "#4c3620",  # shaded right-center bark & vertical bark furrow
    "d": "#70502e",  # core mid-brown oak bark
    "e": "#967042",  # sunlit left bark ridge & top of 3/4 root flare
    # Mossy Slate Rock (dark -> bright)
    "s": "#2b3934",  # dark right/under-lip slate face
    "t": "#6f7c78",  # shaded front-right vertical slate face
    "u": "#929491",  # lit front-left vertical slate face & 1px bevel lip
    "v": "#b4c8b0",  # 3/4 mossy-slate top plane
    "w": "#d9d2be",  # sunlit top-left slate ridge highlight
}


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RGBA = {k: hex_to_rgba(v) for k, v in PALETTE_HEX.items()}
TRANSPARENT = (0, 0, 0, 0)


def make_grid() -> list[list[str]]:
    return [["." for _ in range(W)] for _ in range(H)]


def stamp(grid: list[list[str]], x0: int, y0: int, rows: list[str]) -> None:
    """Stamp an ASCII pixel-art matrix onto grid ('.' = transparent)."""
    for dy, row in enumerate(rows):
        y = y0 + dy
        if not (0 <= y < H):
            continue
        for dx, ch in enumerate(row):
            if ch == "." or ch == " ":
                continue
            x = x0 + dx
            if 0 <= x < W:
                grid[y][x] = ch


def fill_stepped_core(
    grid: list[list[str]], y0: int, spans: list[tuple[int, int, str]]
) -> None:
    """
    Fill a stepped scanline interior foliage core so overlapping serrated bough
    tufts never leave transparent sky pinholes inside a crown.
    """
    for dy, (x_left, x_right, ch) in enumerate(spans):
        y = y0 + dy
        if 0 <= y < H:
            for x in range(max(0, x_left), min(W - 1, x_right) + 1):
                grid[y][x] = ch


# ---------------------------------------------------------------------------
# Bespoke Asymmetric Jagged Serrated Oak Leaf-Tuft Bough Stamps
# Crisp 3-4 stepped value planes lit from 45-deg top-left, serrated 2-5px outer
# notches, open top-left sel-out, and deep forest-green inter-lobe crevices.
# ---------------------------------------------------------------------------

# Tree A Apex Crest (27x13) - broad majestic ancient oak dome with stepped leaf teeth
CROWN_A_CREST = [
    ".........45554...4554......",
    ".....44555555544555553.....",
    "...45555544555555445533....",
    "..4555555555445555443332...",
    ".455445555444444433332321..",
    "45555444443334433332222211.",
    "44554433333333332222122211.",
    ".444333322333222221111211..",
    "334333222222222111111111...",
    ".3332221112221111100111....",
    "..22211111111111000011.....",
]

# Tree B Apex Crest (23x11) - wind-swept westward-leaning jagged oak crown
CROWN_B_CREST = [
    "....45554...4454.......",
    "..4555555444555543.....",
    ".455544555555444433....",
    "45555555445544333322...",
    "455445544334433322321..",
    ".455443333333322222211.",
    "3444333223332221122211.",
    ".33433222222211111211..",
    "..332221112211100111...",
    "...2211111111000011....",
]

# Tree C Apex Crest (24x11) - lush foreground serrated oak crest
CROWN_C_CREST = [
    ".......455554...454.....",
    "....4455555554445554....",
    "..4555554455555544433...",
    ".455555555445544333322..",
    "45544554443344333222321.",
    "445544333333333222122211",
    ".4443332233222222111211.",
    "3343332222222111111111..",
    ".33322211122111100011...",
    "..222111111110000011....",
]

# Sunlit upper-left wing bough (19x10) - strong serrated west leaf fingers
BOUGH_SUN_WEST = [
    ".....45554..4554...",
    "...45555554455543..",
    "..4554455555444332.",
    ".45555544444333322.",
    "4554454433433322221",
    "4455443333332221211",
    ".44433322322211111.",
    "33433222222111111..",
    ".332221112111011...",
    "..221111111000.....",
]

# Mid-crown overlapping oak shelf (20x10) - broad stepped mid-green & sunlit brow
BOUGH_MID_SHELF = [
    "....44554...4454....",
    "..445555544455543...",
    ".45554455554443332..",
    ".445544344433332221.",
    "3444433333332222221.",
    "33443322332221122111",
    ".333322222221111211.",
    "..2322111221110111..",
    "...22111111100011...",
]

# Shaded eastern / right-flank bough (18x10) - serrated shaded east leaf shelves
BOUGH_EAST_SHADE = [
    "....34443..3443...",
    "..33445543344432..",
    ".3344444333333222.",
    ".3334433322223221.",
    "233333322222222211",
    ".23332221122211211",
    "..2222211122111210",
    "..2221111111110110",
    "...21110011100010.",
    "....1100..100000..",
]

# Lower-left glade-facing overhang bough (18x10) - bright top-left, grounded bottom rim
BOUGH_LOWER_WEST = [
    "....4554..4454....",
    "..4555554455443...",
    ".455445554433332..",
    "45554443333322221.",
    "44544333233221221.",
    ".4433322222211111.",
    "33332221122111010.",
    ".332211111110000..",
    "..221100110000....",
    "...1100..000......",
]

# Lower-right deep overhang bough (20x9) - deep forest shadow on bottom-right rim
BOUGH_LOWER_EAST = [
    "....33443..3343.....",
    "..33444443334432....",
    ".2334443333322221...",
    ".23333332222222111..",
    "2223322221222111211.",
    ".222221111221111110.",
    "..122111011110001100",
    "...1111000110000010.",
    "....11000..0000000..",
]

# Under-canopy collar shadow cushion (18x6)
BOUGH_COLLAR_DARK = [
    "...223322..2232...",
    ".222232222223221..",
    "12222211122221110.",
    ".1121110012111000.",
    "..11100001100000..",
    "...0000..00000....",
]

# Serrated western edge leaf-spray tuft (10x7) - jagged 2-4px teeth jutting west
TUFT_WEST_SPRAY = [
    "....4554..",
    "..4555543.",
    "4555444332",
    "4454333221",
    ".34332221.",
    "..332211..",
]

# Serrated eastern edge leaf-spray tuft (10x7) - jagged 2-4px teeth jutting east
TUFT_EAST_SPRAY = [
    "..3443....",
    ".3444332..",
    "334333221.",
    ".332222211",
    "..22211210",
    "...211100.",
]

# Clean stepped inter-lobe shelf crease (14x6) - bold directional crevice + mid shelf
SHELF_CREASE = [
    "..1111221111..",
    ".111222211122.",
    "11223333222332",
    ".2334443333432",
    "..334433333321",
    "...3332222221.",
]


# ---------------------------------------------------------------------------
# Lush Solid Mossy Forest Floor Beds, Cylindrical Oak Trunks & 3/4 Slate Rock
# ---------------------------------------------------------------------------

# NW mossy woodland mound (33x9) under Tree B
FLOOR_NW_MOUND = [
    ".......4554...4454...3443........",
    "....445555544455543334444322.....",
    "..445554444434444333333333221....",
    ".45554433333333332222333222211...",
    "445443332223333222211222211221...",
    "3443332222222222111111221111110..",
    ".333222111122211110001111000110..",
    "..1100000001110000000000000000...",
    "...0000000000000000000000000.....",
]

# Central-NE mossy understory floor connecting Tree B, Tree A, Slate Rock & Tree C
FLOOR_NE_MOUND = [
    ".....34443...3443....3343.......",
    "..3344554433344443222344322.....",
    ".334444433323333322223332221....",
    "33443332222223322211122221121...",
    "233332221111222211100112111110..",
    ".22221111000111110000111000110..",
    "..110000000000000000000000000...",
    "...0000000000000000000000000....",
]

# Solid SE mossy woodland mound under Tree C (35x9)
FLOOR_SE_MOUND = [
    "........4554....4454....3443.......",
    ".....4455555443455543323444322.....",
    "...4455544443334444332233333221....",
    "..455443333332233332222233222211...",
    ".3444333222222233222111222211221...",
    "334333222111222221111001121111110..",
    ".33222111100112211100001110001110..",
    "..110000000001110000000000000000...",
    "...0000000000000000000000000000....",
]

# Bridge turf between Tree A's roots and Tree C's NW understory
FLOOR_EAST_BRIDGE = [
    "...3443...3343....2332...",
    ".3344433223443221233321..",
    "233333222233322111222110.",
    "222221111122211000111100.",
    ".1110000001100000000000..",
]

# Tree A (Top-Right Tall Anchor Oak) Cylindrical Trunk & Low-Slung 3/4 Root Flare
# Placed at x=38, y=28 -> solid cylindrical trunk visible in understory window!
TREE_A_TRUNK = [
    "..bbccb......bbccb...",
    "...bcddcb...bccdcb...",
    "....cdedccbbcddcb....",
    ".....deeddddddcb.....",
    ".....edeedddccbb.....",
    ".....edeedcdccbb.....",
    ".....edeedcdccbb.....",
    ".....edeedddccbb.....",
    ".....edeedcdccbb.....",
    ".....edeedddccbb.....",
    ".....edeedcdccbb.....",
    ".....edeedddccbb.....",
    "....deeeedcdcccbb....",
    "...deeeedddcdcccbb...",
    "..deeedcbdeedcdccbb..",
    ".deedbb44deedbbcdccb.",
    "eedbb333.deedb22cdccb",
    "cbb0022..ddcbb00.ccbb",
    "0000......0000...0000",
]

# Tree B (Top-Left West-Extending Oak) Cylindrical Trunk & Low-Slung Root Runner
# Placed at x=13, y=28 -> descends cleanly as a solid cylinder to low organic toes
# plus a gnarled surface root runner snaking east toward the mossy slate rock!
TREE_B_TRUNK = [
    "..bccb.....bbccb........",
    "...cddcb..bccdcb........",
    "....deedcbcddcb.........",
    ".....edeedddccb.........",
    ".....edeedcdccb.........",
    ".....edeedddcbb.........",
    ".....edeedcdcbb.........",
    ".....edeedddcbb.........",
    ".....edeedcdcbb.........",
    ".....edeedddcbb.........",
    "....deeeedcdccbb........",
    "...deeeedddcdcccbb......",
    "..deeedcbdeedccddccbb...",
    ".deedbb44deedbbccdddccb.",
    "eedbb343.deedb22bbccddcb",
    "cbb0012..ddcbb00...bccbb",
    "0000.....00000......0000",
]

# Inner-Corner Beveled 3/4 Mossy Slate Boulder Anchor (22x14)
# Placed at x=20, y=46 -> foreground 3/4 rock anchor framing SW glade pocket!
# - Distinct flat-angled 3/4 top plane (w=#d9d2be + v=#b4c8b0)
# - Lush draping NW moss cap (5/4/3/2) connecting from Tree B/A moss floor
# - Crisp 1px bevel lip -> stepped vertical slate cliff faces (u -> t -> s)
# - Companion SW corner slate stone + 2px #071d1b grounded contact shadow
INNER_SLATE_ROCK = [
    ".....45554.wwwwvvvv...",
    "...45555554wwvvvvvvv..",
    "..455445433vvvvvvvvvvu",
    "..44333222vvvwwwwvvvtu",
    "...3322111wwwwuuuuutts",
    ".vww22111uuuuuuuutttss",
    "vvwwwuuuuuuuuuttttttss",
    "uuuuutttttuuuutttttsss",
    "uuuttttssssstttttsssss",
    "uutttssss000ssstttssss",
    ".000000000000ssstssss0",
    "..00000000000000000000",
    "............000000000.",
]

# Tree C (Bottom-Right Foreground South-Extending Oak) Cylindrical Trunk & Roots
# Placed at x=47, y=56 -> solid cylindrical stem with low-slung 3/4 root toes
TREE_C_TRUNK = [
    "..bccb......bbccb.....",
    "...cddcb...bccdcb.....",
    "....deedccbcddcb......",
    ".....edeeddddccbb.....",
    ".....edeedcdcccbb.....",
    ".....edeedddcccbb.....",
    ".....edeedcdcccbb.....",
    ".....edeedddcccbb.....",
    ".....edeedcdcccbb.....",
    ".....edeedddcccbb.....",
    "....deeeedcdccccbb....",
    "...deeeedddcdccccbb...",
    "..deeedcbdeedcdcccbb..",
    ".deedbb44deedbbcdccbb.",
    "eedbb343.deedb22cdccbb",
    "cbb0012..ddcbb00.bccbb",
    "0000.....00000....0000",
]


def fill_enclosed_transparent_pinholes(grid: list[list[str]]) -> None:
    """
    Flood-fill transparency from the canvas border; any interior '.' pocket not
    connected to the outer sky/glade border (or tiny 1-3px canopy pinholes) is
    filled with deep forest foliage ('1') so crowns never have accidental holes.
    """
    exterior = [[False] * W for _ in range(H)]
    q: deque[tuple[int, int]] = deque()
    for x in range(W):
        for y in (0, H - 1):
            if grid[y][x] == "." and not exterior[y][x]:
                exterior[y][x] = True
                q.append((x, y))
    for y in range(H):
        for x in (0, W - 1):
            if grid[y][x] == "." and not exterior[y][x]:
                exterior[y][x] = True
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < W and 0 <= ny < H and not exterior[ny][nx] and grid[ny][nx] == ".":
                exterior[ny][nx] = True
                q.append((nx, ny))

    visited_int = [[False] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if grid[y][x] == "." and not exterior[y][x] and not visited_int[y][x]:
                pq = deque([(x, y)])
                visited_int[y][x] = True
                pocket = [(x, y)]
                while pq:
                    cx, cy = pq.popleft()
                    for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                        if (
                            0 <= nx < W
                            and 0 <= ny < H
                            and not exterior[ny][nx]
                            and not visited_int[ny][nx]
                            and grid[ny][nx] == "."
                        ):
                            visited_int[ny][nx] = True
                            pq.append((nx, ny))
                            pocket.append((nx, ny))
                # Only fill tiny accidental canopy pinholes (<= 16 px); keep the
                # intentional understory window between tree trunks transparent!
                if len(pocket) <= 16:
                    for px_x, px_y in pocket:
                        grid[px_y][px_x] = "1"


def clean_single_pixel_islands(grid: list[list[str]]) -> None:
    """
    Eliminate any accidental 1px isolated color island (4-connected size == 1)
    by merging it into the dominant same-ramp orthogonal neighbor, preserving
    all 2-5px jagged clusters and crisp 1px bevel lines.
    """
    foliage_set = {"0", "1", "2", "3", "4", "5"}
    bark_set = {"b", "c", "d", "e"}
    stone_set = {"s", "t", "u", "v", "w"}

    def family_of(ch: str) -> set[str]:
        if ch in foliage_set:
            return foliage_set
        if ch in bark_set:
            return bark_set
        if ch in stone_set:
            return stone_set
        return {ch}

    for _pass in range(4):
        visited = [[False] * W for _ in range(H)]
        changes: list[tuple[int, int, str]] = []
        for y in range(H):
            for x in range(W):
                ch = grid[y][x]
                if ch == "." or visited[y][x]:
                    continue
                q = deque([(x, y)])
                visited[y][x] = True
                comp = [(x, y)]
                while q:
                    cx, cy = q.popleft()
                    for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                        if 0 <= nx < W and 0 <= ny < H and not visited[ny][nx] and grid[ny][nx] == ch:
                            visited[ny][nx] = True
                            q.append((nx, ny))
                            comp.append((nx, ny))
                if len(comp) == 1:
                    fam = family_of(ch)
                    same_fam: list[str] = []
                    any_nbr: list[str] = []
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < W and 0 <= ny < H and grid[ny][nx] != ".":
                            nch = grid[ny][nx]
                            any_nbr.append(nch)
                            if nch in fam:
                                same_fam.append(nch)
                    pool = same_fam if same_fam else any_nbr
                    if pool:
                        best = max(set(pool), key=pool.count)
                        changes.append((x, y, best))
                    else:
                        changes.append((x, y, "."))
        if not changes:
            break
        for x, y, new_ch in changes:
            grid[y][x] = new_ch


def enforce_open_topleft_selout(grid: list[list[str]]) -> None:
    """
    Ensure sunlit upper-left outer silhouette pixels of foliage never wrap
    with dark outline ('0' or '1').
    """
    for y in range(H - 10):
        for x in range(W):
            ch = grid[y][x]
            if ch not in ("0", "1"):
                continue
            up_empty = (y == 0) or (grid[y - 1][x] == ".")
            left_empty = (x == 0) or (grid[y][x - 1] == ".")
            down_filled = (y + 1 < H) and (grid[y + 1][x] != ".")
            right_filled = (x + 1 < W) and (grid[y][x + 1] != ".")
            if up_empty and left_empty and (down_filled or right_filled):
                nbrs = [
                    grid[ny][nx]
                    for nx, ny in ((x + 1, y), (x, y + 1), (x + 1, y + 1))
                    if 0 <= nx < W and 0 <= ny < H
                ]
                if any(n in ("2", "3", "4", "5") for n in nbrs):
                    grid[y][x] = "3" if "4" not in nbrs and "5" not in nbrs else "4"


def build_grove() -> Image.Image:
    grid = make_grid()

    # -----------------------------------------------------------------------
    # 1. Cohesive L-shaped Mossy Forest Floor Mounds
    # -----------------------------------------------------------------------
    stamp(grid, 7, 40, FLOOR_NW_MOUND)
    stamp(grid, 33, 45, FLOOR_NE_MOUND)
    stamp(grid, 44, 52, FLOOR_EAST_BRIDGE)
    stamp(grid, 40, 68, FLOOR_SE_MOUND)

    # -----------------------------------------------------------------------
    # 2. Tree A — Tall Anchor Oak at Top-Right (x=28..76, y=03..54)
    # -----------------------------------------------------------------------
    stamp(grid, 38, 31, TREE_A_TRUNK)

    fill_stepped_core(
        grid,
        8,
        [
            (37, 62, "3"),
            (35, 65, "3"),
            (33, 68, "3"),
            (32, 70, "2"),
            (31, 71, "2"),
            (31, 72, "2"),
            (31, 72, "2"),
            (32, 73, "2"),
            (32, 73, "2"),
            (33, 73, "2"),
            (34, 73, "1"),
            (35, 73, "1"),
            (35, 73, "1"),
            (36, 73, "1"),
            (36, 72, "1"),
            (37, 72, "1"),
            (38, 72, "1"),
            (40, 71, "1"),
            (41, 70, "1"),
            (42, 69, "1"),
            (54, 68, "1"),
            (55, 67, "1"),
            (56, 66, "1"),
        ],
    )

    # Lower-east overhang tier of Tree A reaching y=27..36 behind Tree C's crest
    stamp(grid, 55, 27, BOUGH_LOWER_EAST)
    stamp(grid, 66, 25, TUFT_EAST_SPRAY)
    stamp(grid, 40, 27, BOUGH_COLLAR_DARK)
    stamp(grid, 56, 20, BOUGH_EAST_SHADE)
    stamp(grid, 33, 21, BOUGH_LOWER_WEST)
    stamp(grid, 58, 12, BOUGH_EAST_SHADE)
    stamp(grid, 67, 17, TUFT_EAST_SPRAY)
    stamp(grid, 28, 11, BOUGH_SUN_WEST)
    stamp(grid, 44, 17, BOUGH_MID_SHELF)
    stamp(grid, 51, 7, BOUGH_MID_SHELF)
    stamp(grid, 35, 3, CROWN_A_CREST)
    stamp(grid, 45, 13, SHELF_CREASE)
    stamp(grid, 55, 17, SHELF_CREASE)
    stamp(grid, 55, 25, SHELF_CREASE)

    # -----------------------------------------------------------------------
    # 3. Tree B — Medium Overlapping West-Extending Tree (x=04..41, y=06..48)
    # -----------------------------------------------------------------------
    stamp(grid, 13, 28, TREE_B_TRUNK)

    fill_stepped_core(
        grid,
        11,
        [
            (13, 33, "3"),
            (10, 35, "3"),
            (8, 37, "3"),
            (7, 38, "2"),
            (7, 39, "2"),
            (7, 39, "2"),
            (7, 39, "2"),
            (8, 39, "1"),
            (8, 38, "1"),
            (9, 37, "1"),
            (10, 36, "1"),
            (11, 35, "1"),
            (12, 34, "1"),
            (14, 31, "1"),
            (16, 28, "1"),
        ],
    )

    # Cast-shadow depth crease where Tree B overlaps in front of Tree A
    stamp(
        grid,
        34,
        13,
        [
            "..1122..",
            ".11122..",
            ".01122..",
            "001112..",
            "001112..",
            "00111...",
            ".0011...",
        ],
    )

    stamp(grid, 14, 24, BOUGH_COLLAR_DARK)
    stamp(grid, 21, 20, BOUGH_LOWER_EAST)
    stamp(grid, 4, 18, BOUGH_LOWER_WEST)
    stamp(grid, 3, 14, TUFT_WEST_SPRAY)
    stamp(grid, 21, 12, BOUGH_EAST_SHADE)
    stamp(grid, 6, 10, BOUGH_SUN_WEST)
    stamp(grid, 12, 6, CROWN_B_CREST)
    stamp(grid, 17, 15, SHELF_CREASE)

    # -----------------------------------------------------------------------
    # 4. Inner-Corner Beveled 3/4 Mossy Slate Boulder Anchor (x=20..41, y=46..58)
    #    Drawn BEFORE Tree C so Tree C's west leaf tips naturally overhang 2-3px
    #    of its east shoulder with ZERO brown pixels ever touching foliage!
    # -----------------------------------------------------------------------
    stamp(grid, 20, 46, INNER_SLATE_ROCK)

    # -----------------------------------------------------------------------
    # 5. Tree C — Foreground South-Extending Oak at Bottom-Right (x=36..76, y=32..76)
    # -----------------------------------------------------------------------
    stamp(grid, 47, 56, TREE_C_TRUNK)

    fill_stepped_core(
        grid,
        37,
        [
            (49, 68, "3"),
            (46, 70, "3"),
            (44, 72, "3"),
            (42, 73, "2"),
            (40, 73, "2"),
            (39, 74, "2"),
            (39, 74, "2"),
            (39, 74, "2"),
            (39, 74, "1"),
            (40, 74, "1"),
            (40, 73, "1"),
            (41, 73, "1"),
            (42, 72, "1"),
            (43, 71, "1"),
            (44, 70, "1"),
            (46, 68, "1"),
            (48, 63, "1"),
        ],
    )

    stamp(grid, 48, 52, BOUGH_COLLAR_DARK)
    stamp(grid, 56, 48, BOUGH_LOWER_EAST)
    stamp(grid, 37, 45, BOUGH_LOWER_WEST)
    stamp(grid, 58, 38, BOUGH_EAST_SHADE)
    stamp(grid, 67, 43, TUFT_EAST_SPRAY)
    stamp(grid, 39, 39, BOUGH_SUN_WEST)
    stamp(grid, 36, 42, TUFT_WEST_SPRAY)
    stamp(grid, 48, 41, BOUGH_MID_SHELF)
    stamp(grid, 47, 32, CROWN_C_CREST)
    stamp(grid, 50, 39, SHELF_CREASE)
    stamp(grid, 56, 45, SHELF_CREASE)

    # Eliminate any enclosed transparent pinholes, enforce open top-left sel-out,
    # and clean any single-pixel color islands
    fill_enclosed_transparent_pinholes(grid)
    enforce_open_topleft_selout(grid)
    clean_single_pixel_islands(grid)

    img = Image.new("RGBA", (W, H), TRANSPARENT)
    px = img.load()
    for y in range(H):
        for x in range(W):
            ch = grid[y][x]
            if ch != ".":
                px[x, y] = RGBA[ch]
    return img


def main() -> None:
    out_path = (
        Path(__file__).resolve().parent / "pieces" / "bd-eco-grove-corner-ne.png"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img = build_grove()
    img.save(out_path)
    print(f"Wrote {out_path} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
