import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hline(img: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, c)


def vline(img: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, c)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], fill=c)


def apply_mask_with_outline(
    img: Image.Image,
    coords: set[tuple[int, int]],
    outline_col: tuple[int, int, int, int],
    fill_fn,
) -> None:
    for x, y in coords:
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in coords:
                is_edge = True
                break
        if is_edge:
            px(img, x, y, outline_col)
        else:
            px(img, x, y, fill_fn(x, y))


def draw_anchor_coat_tree() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    INK = PAL["ink"]
    WOOD = PAL["wood"]
    STEEL = PAL["steel"]
    RED = PAL["red"]

    # 1. Soft opaque contact shadow under the low oak block
    hline(img, 7, 24, 46, INK[1])
    rect(img, 5, 44, 26, 45, INK[1])
    rect(img, 6, 43, 25, 45, INK[0])
    px(img, 4, 44, INK[1])
    px(img, 27, 44, INK[1])

    # 2. Low oak block (3/4 top-down: top plane y=33..37, front face y=38..44)
    # Top plane with beveled outer corners
    hline(img, 6, 25, 33, WOOD[0])
    for y in range(34, 38):
        px(img, 5, y, WOOD[0])
        px(img, 26, y, WOOD[0])
        for x in range(6, 26):
            if y == 34 and x <= 14:
                c = WOOD[6]
            elif x <= 15:
                c = WOOD[5]
            elif x <= 21:
                c = WOOD[4]
            else:
                c = WOOD[3]
            px(img, x, y, c)

    # Subtle wood grain on top plane
    hline(img, 7, 11, 35, WOOD[4])
    hline(img, 19, 24, 35, WOOD[3])
    hline(img, 6, 13, 37, WOOD[6])
    hline(img, 14, 20, 37, WOOD[5])
    hline(img, 21, 25, 37, WOOD[4])

    # Front face of oak block (y=38..44)
    for y in range(38, 44):
        px(img, 5, y, WOOD[0])
        px(img, 26, y, WOOD[0])
        for x in range(6, 26):
            if y == 43:
                c = WOOD[2] if x < 15 else WOOD[1]
            elif x <= 9:
                c = WOOD[4]
            elif x <= 17:
                c = WOOD[3]
            elif x <= 22:
                c = WOOD[2]
            else:
                c = WOOD[1]
            px(img, x, y, c)
    hline(img, 6, 25, 44, WOOD[0])

    # Oak block grain cracks & end-grain texture
    vline(img, 10, 39, 42, WOOD[2])
    px(img, 11, 39, WOOD[4])
    vline(img, 16, 40, 43, WOOD[2])
    hline(img, 7, 9, 41, WOOD[3])

    # Iron corner straps on oak block
    for bx0, bx1, shade in ((5, 8, STEEL[4]), (23, 26, STEEL[2])):
        rect(img, bx0, 39, bx1, 41, STEEL[0])
        hline(img, bx0 + 1, bx1 - 1, 40, shade)

    # Iron base collar/socket set into top of oak block
    rect(img, 11, 34, 20, 36, STEEL[0])
    hline(img, 12, 16, 35, STEEL[4])
    hline(img, 17, 19, 35, STEEL[2])
    px(img, 12, 35, STEEL[5])

    # 3. Stout iron anchor (shank + curving arms + broad flukes)
    anchor_body: set[tuple[int, int]] = set()

    # Central shank
    for y in range(10, 35):
        for x in range(13, 19):
            anchor_body.add((x, y))

    # Curving arms from crown (y=34) out to broad flukes
    arm_spans = {
        34: (12, 19),
        33: (10, 21),
        32: (8, 23),
        31: (7, 13),
        30: (6, 12),
        29: (5, 11),
        28: (4, 10),
        27: (4, 9),
        26: (4, 9),
    }
    for y, (lx0, lx1) in arm_spans.items():
        for x in range(lx0, lx1 + 1):
            anchor_body.add((x, y))
            anchor_body.add((31 - x, y))

    # Broad triangular flukes (palms) left & right
    fluke_spans = {
        19: (2, 4),
        20: (2, 6),
        21: (2, 8),
        22: (2, 10),
        23: (2, 10),
        24: (3, 10),
        25: (3, 9),
    }
    for y, (lx0, lx1) in fluke_spans.items():
        for x in range(lx0, lx1 + 1):
            anchor_body.add((x, y))
            anchor_body.add((31 - x, y))

    def shade_anchor(x: int, y: int) -> tuple[int, int, int, int]:
        # Central shank shading
        if 13 < x < 18 and y < 31:
            if x == 14:
                return STEEL[5] if y < 24 else STEEL[4]
            if x == 15:
                return STEEL[4]
            if x == 16:
                return STEEL[3]
            return STEEL[2]
        # Left fluke & arm (lit from top-left)
        if x <= 15:
            if y <= 23:
                if x <= 5 or y <= 21:
                    return STEEL[5]
                return STEEL[4]
            if y <= 28:
                return STEEL[4] if x <= 6 else STEEL[2]
            return STEEL[4] if y <= 31 else STEEL[3]
        # Right fluke & arm
        if y <= 23:
            if y <= 21 and x <= 27:
                return STEEL[5]
            return STEEL[4] if x <= 25 else STEEL[3]
        if y <= 28:
            return STEEL[3] if x <= 25 else STEEL[1]
        return STEEL[2] if x >= 19 else STEEL[3]

    apply_mask_with_outline(img, anchor_body, STEEL[0], shade_anchor)

    # Specular bevel highlights on broad flukes and shank
    px(img, 3, 20, STEEL[6])
    px(img, 4, 21, STEEL[6])
    px(img, 5, 22, STEEL[6])
    px(img, 27, 20, STEEL[5])
    px(img, 26, 21, STEEL[5])
    vline(img, 14, 16, 22, STEEL[6])
    # Center ridge line on flukes for crisp 3D palm geometry
    px(img, 6, 23, STEEL[2])
    px(img, 7, 24, STEEL[2])
    px(img, 25, 23, STEEL[2])
    px(img, 24, 24, STEEL[2])

    # Horizontal iron stock bar near top (y=12..15) with ball finials
    rect(img, 7, 12, 24, 15, STEEL[0])
    hline(img, 8, 18, 13, STEEL[5])
    hline(img, 19, 23, 13, STEEL[4])
    hline(img, 8, 16, 14, STEEL[3])
    hline(img, 17, 23, 14, STEEL[2])
    px(img, 9, 13, STEEL[6])
    px(img, 10, 13, STEEL[6])

    # Left and right stock ball ends
    for bx in (5, 24):
        rect(img, bx, 11, bx + 2, 15, STEEL[0])
        px(img, bx + 1, 12, STEEL[6] if bx == 5 else STEEL[5])
        px(img, bx + 1, 13, STEEL[4] if bx == 5 else STEEL[3])
        px(img, bx + 1, 14, STEEL[2])

    # Stock collar around shank
    rect(img, 12, 11, 19, 16, STEEL[0])
    rect(img, 13, 12, 18, 15, STEEL[3])
    hline(img, 13, 16, 12, STEEL[5])
    vline(img, 13, 12, 14, STEEL[5])
    vline(img, 18, 13, 15, STEEL[2])

    # Top ring (ring-up, y=1..10, x=11..20)
    ring_outer = {
        1: (14, 17),
        2: (13, 18),
        3: (12, 19),
        4: (12, 19),
        5: (11, 20),
        6: (11, 20),
        7: (12, 19),
        8: (12, 19),
        9: (13, 18),
        10: (14, 17),
    }
    ring_hole = {
        4: (15, 16),
        5: (14, 17),
        6: (14, 17),
        7: (15, 16),
    }
    ring_coords: set[tuple[int, int]] = set()
    for y, (x0, x1) in ring_outer.items():
        for x in range(x0, x1 + 1):
            if y in ring_hole and ring_hole[y][0] <= x <= ring_hole[y][1]:
                continue
            ring_coords.add((x, y))

    def shade_ring(x: int, y: int) -> tuple[int, int, int, int]:
        if y <= 3 and x <= 16:
            return STEEL[6]
        if x <= 14 and y <= 6:
            return STEEL[5]
        if y <= 5:
            return STEEL[4]
        return STEEL[3] if x <= 16 else STEEL[2]

    apply_mask_with_outline(img, ring_coords, STEEL[0], shade_ring)
    # Ring shackle bolt at y=9..11
    rect(img, 13, 9, 18, 11, STEEL[0])
    hline(img, 14, 16, 10, STEEL[5])
    px(img, 17, 10, STEEL[3])

    # 4. Red sash looped over the right broad fluke with two ends falling down the front
    # Top loop wrapping snugly over the right broad fluke (x=20..27, y=21..27)
    sash_loop: set[tuple[int, int]] = set()
    loop_rows = {
        21: (21, 25),
        22: (20, 26),
        23: (20, 27),
        24: (19, 27),
        25: (19, 27),
        26: (19, 26),
        27: (18, 26),
    }
    for y, (x0, x1) in loop_rows.items():
        for x in range(x0, x1 + 1):
            sash_loop.add((x, y))

    # Tail 1 (inner sash end falling down the front across arm and oak block face)
    tail1: set[tuple[int, int]] = set()
    for y in range(27, 43):
        x_shift = -1 if y >= 34 else 0
        for x in range(18 + x_shift, 22 + x_shift):
            tail1.add((x, y))

    # Tail 2 (outer sash end falling down the front to the right)
    tail2: set[tuple[int, int]] = set()
    for y in range(26, 40):
        for x in range(23, 27):
            tail2.add((x, y))

    all_sash = sash_loop | tail1 | tail2
    for x, y in all_sash:
        px(img, x, y, RED[0])

    # Shade top loop fold & knot overlap
    hline(img, 22, 24, 22, RED[5])
    hline(img, 21, 25, 23, RED[4])
    px(img, 22, 23, RED[5])
    hline(img, 20, 26, 24, RED[3])
    px(img, 21, 24, RED[4])
    hline(img, 20, 25, 25, RED[4])
    hline(img, 23, 26, 25, RED[2])  # crease under fold
    hline(img, 20, 22, 26, RED[4])
    hline(img, 23, 25, 26, RED[3])

    # Separate the two falling ends clearly with dark red crease/outline at x=22 (and x=21..22 lower)
    for y in range(27, 42):
        x_shift = -1 if y >= 34 else 0
        lx0 = 18 + x_shift
        px(img, lx0, y, RED[0])
        px(img, lx0 + 1, y, RED[4] if y < 38 else RED[3])
        px(img, lx0 + 2, y, RED[3] if y % 4 != 0 else RED[2])
        px(img, lx0 + 3, y, RED[0])
    # Highlight fold & fringed hem on Tail 1
    vline(img, 19, 28, 32, RED[5])
    vline(img, 18, 35, 39, RED[4])
    px(img, 18, 42, RED[0])
    px(img, 20, 42, RED[0])
    px(img, 19, 43, RED[0])

    # Shade Tail 2
    for y in range(27, 39):
        px(img, 23, y, RED[0])
        px(img, 24, y, RED[4] if y < 35 else RED[3])
        px(img, 25, y, RED[2] if y >= 33 else RED[3])
        px(img, 26, y, RED[0])
    vline(img, 24, 28, 31, RED[5])
    px(img, 24, 39, RED[0])
    px(img, 26, 39, RED[0])
    px(img, 25, 40, RED[0])

    return img


def draw_cloth_roll_vertical(
    img: Image.Image,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    ramp: list[tuple[int, int, int, int]],
) -> None:
    # Plump front-to-back fabric roll exposed in chest cavity
    w = x1 - x0 + 1
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if y == y0 or y == y1:
                px(img, x, y, ramp[0])
            elif x == x0:
                px(img, x, y, ramp[4])
            elif x == x0 + 1:
                px(img, x, y, ramp[min(len(ramp) - 1, 5)])
            elif x == x1 and w >= 4:
                px(img, x, y, ramp[1])
            else:
                px(img, x, y, ramp[3])
    # Top highlight sheen
    hline(img, x0 + 1, max(x0 + 1, x1 - 1), y0 + 1, ramp[min(len(ramp) - 1, 5)])
    # Rolled spiral end visible near front of roll
    sy = y1 - 2
    px(img, x0 + 1, sy, ramp[1])
    if w >= 4:
        px(img, x0 + 2, sy, ramp[min(len(ramp) - 1, 5)])
        px(img, x0 + 2, sy + 1, ramp[2])


def draw_sea_chest_foldout_steps() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    INK = PAL["ink"]
    CHA = PAL["cha"]
    YELLOW = PAL["yellow"]
    RED = PAL["red"]
    CREAM = PAL["cream"]

    # 1. Soft contact shadow under the deep central chest
    hline(img, 12, 35, 30, INK[1])
    rect(img, 10, 28, 37, 29, INK[1])
    rect(img, 11, 27, 36, 29, INK[0])
    # Subtle side shadow wings under foldout trays
    hline(img, 4, 10, 29, INK[1])
    hline(img, 37, 43, 29, INK[1])

    # 2. Diagonal brass cantilever support struts under left & right swung-out trays
    for step in range(7):
        # Left strut: (5, 19) -> (11, 25)
        lx, ly = 5 + step, 19 + step
        px(img, lx, ly - 1, YELLOW[0])
        px(img, lx, ly, YELLOW[4] if step < 4 else YELLOW[3])
        px(img, lx, ly + 1, YELLOW[0])
        # Right strut: (42, 19) -> (36, 25)
        rx, ry = 42 - step, 19 + step
        px(img, rx, ry - 1, YELLOW[0])
        px(img, rx, ry, YELLOW[3] if step < 4 else YELLOW[2])
        px(img, rx, ry + 1, YELLOW[0])

    # 3. Deep central teak chest (x=12..35, y=4..28)
    # Outer chest shell
    rect(img, 12, 4, 35, 28, CHA[0])
    # Teak upper rim & side walls of central chest cavity (y=4..14)
    hline(img, 13, 34, 5, CHA[6])
    hline(img, 13, 24, 5, CHA[7])
    rect(img, 13, 6, 14, 14, CHA[5])
    rect(img, 33, 6, 34, 14, CHA[4])
    # Brass back-corner caps
    rect(img, 12, 4, 14, 6, YELLOW[0])
    px(img, 13, 5, YELLOW[5])
    rect(img, 33, 4, 35, 6, YELLOW[0])
    px(img, 34, 5, YELLOW[3])

    # Deep interior recess (x=15..32, y=6..14)
    rect(img, 15, 6, 32, 14, CHA[1])
    hline(img, 15, 32, 6, CHA[0])

    # Exposed rolls of red and cream mending cloth inside central chest (above brass-bound front)
    draw_cloth_roll_vertical(img, 15, 18, 6, 14, RED)
    vline(img, 19, 6, 14, CHA[0])
    draw_cloth_roll_vertical(img, 20, 23, 5, 14, CREAM)
    vline(img, 24, 6, 14, CHA[0])
    draw_cloth_roll_vertical(img, 25, 28, 6, 14, RED)
    vline(img, 29, 6, 14, CHA[0])
    draw_cloth_roll_vertical(img, 30, 32, 6, 14, CREAM)

    # Central chest front face (y=15..28): rich teak panels with brass-bound perimeter & lockplate
    for y in range(16, 27):
        for x in range(15, 33):
            if y == 21:
                c = CHA[2] if x < 24 else CHA[1]
            elif y < 21:
                c = CHA[5] if x < 21 else (CHA[4] if x < 28 else CHA[3])
            else:
                c = CHA[4] if x < 20 else (CHA[3] if x < 27 else CHA[2])
            px(img, x, y, c)
    # Teak plank highlight lines
    hline(img, 15, 20, 17, CHA[6])
    hline(img, 15, 19, 22, CHA[5])

    # Brass-bound front framing: top brass rail (y=14..15), bottom brass rail (y=26..28), side brass straps (x=12..14, 33..35)
    # Top brass rail right below the exposed cloth rolls
    rect(img, 12, 14, 35, 16, YELLOW[0])
    hline(img, 13, 25, 15, YELLOW[4])
    hline(img, 14, 19, 15, YELLOW[5])
    hline(img, 26, 34, 15, YELLOW[3])

    # Bottom brass rail
    rect(img, 12, 26, 35, 28, YELLOW[0])
    hline(img, 13, 24, 27, YELLOW[3])
    hline(img, 25, 34, 27, YELLOW[2])

    # Left vertical brass binding strap
    rect(img, 12, 14, 14, 28, YELLOW[0])
    vline(img, 13, 15, 27, YELLOW[4])
    px(img, 13, 16, YELLOW[5])
    px(img, 13, 21, YELLOW[5])
    px(img, 13, 26, YELLOW[5])

    # Right vertical brass binding strap
    rect(img, 33, 14, 35, 28, YELLOW[0])
    vline(img, 34, 15, 27, YELLOW[2])
    px(img, 34, 16, YELLOW[4])
    px(img, 34, 21, YELLOW[3])
    px(img, 34, 26, YELLOW[3])

    # Central brass lockplate / escutcheon (x=21..26, y=15..21)
    rect(img, 21, 15, 26, 21, YELLOW[0])
    rect(img, 22, 16, 25, 20, YELLOW[3])
    hline(img, 22, 24, 16, YELLOW[5])
    vline(img, 22, 16, 19, YELLOW[4])
    # Keyhole
    px(img, 23, 18, INK[0])
    px(img, 24, 18, INK[0])
    px(img, 23, 19, INK[0])

    # Brass front corner gussets at bottom
    px(img, 15, 25, YELLOW[0])
    px(img, 15, 26, YELLOW[4])
    px(img, 32, 25, YELLOW[0])
    px(img, 32, 26, YELLOW[3])

    # 4. Two shallow teak sewing trays swinging sideways (left: x=1..13, right: x=34..46, y=8..19)
    # Left shallow tray
    rect(img, 1, 8, 13, 19, CHA[0])
    # Top rim of left tray (y=8..14)
    hline(img, 2, 12, 9, CHA[7])
    vline(img, 2, 9, 14, CHA[6])
    vline(img, 12, 9, 14, CHA[5])
    rect(img, 3, 10, 11, 13, CHA[1])
    # Center teak divider at x=7
    vline(img, 7, 9, 14, CHA[5])
    px(img, 7, 9, CHA[7])

    # Rolls of cream & red cloth inside left shallow tray
    draw_cloth_roll_vertical(img, 3, 6, 9, 13, CREAM)
    draw_cloth_roll_vertical(img, 8, 11, 9, 13, RED)

    # Front rim & shallow teak face of left tray (y=14..19)
    hline(img, 2, 12, 14, CHA[6])
    for y in range(15, 19):
        for x in range(2, 13):
            if y == 18:
                px(img, x, y, CHA[2])
            else:
                px(img, x, y, CHA[5] if x <= 7 else CHA[4])
    # Brass corner caps & swing hinge connecting left tray to chest
    rect(img, 1, 14, 3, 19, YELLOW[0])
    vline(img, 2, 15, 18, YELLOW[4])
    px(img, 2, 15, YELLOW[5])
    rect(img, 11, 13, 14, 17, YELLOW[0])
    rect(img, 12, 14, 13, 16, YELLOW[4])
    px(img, 12, 14, YELLOW[5])

    # Right shallow tray (x=34..46, y=8..19)
    rect(img, 34, 8, 46, 19, CHA[0])
    hline(img, 35, 45, 9, CHA[6])
    vline(img, 35, 9, 14, CHA[5])
    vline(img, 45, 9, 14, CHA[4])
    rect(img, 36, 10, 44, 13, CHA[1])
    # Center teak divider at x=40
    vline(img, 40, 9, 14, CHA[4])
    px(img, 40, 9, CHA[6])

    # Rolls of red & cream cloth inside right shallow tray
    draw_cloth_roll_vertical(img, 36, 39, 9, 13, RED)
    draw_cloth_roll_vertical(img, 41, 44, 9, 13, CREAM)

    # Front rim & shallow teak face of right tray (y=14..19)
    hline(img, 35, 45, 14, CHA[5])
    for y in range(15, 19):
        for x in range(35, 46):
            if y == 18:
                px(img, x, y, CHA[1])
            else:
                px(img, x, y, CHA[4] if x <= 40 else CHA[3])
    # Brass swing hinge & outer brass corner cap on right tray
    rect(img, 33, 13, 36, 17, YELLOW[0])
    rect(img, 34, 14, 35, 16, YELLOW[3])
    px(img, 34, 14, YELLOW[4])
    rect(img, 44, 14, 46, 19, YELLOW[0])
    vline(img, 45, 15, 18, YELLOW[2])
    px(img, 45, 15, YELLOW[4])

    return img


def draw_sailors_barrel_shower() -> Image.Image:
    random.seed(303)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    INK = PAL["ink"]
    WOOD = PAL["wood"]
    CEDAR = PAL["cedar"]
    BLUE = PAL["blue"]
    STEEL = PAL["steel"]
    GLASS = PAL["glass"]
    STRAW = PAL["straw"]

    # 1. Soft opaque contact shadow under the broad slatted footboard
    hline(img, 5, 26, 46, INK[1])
    rect(img, 3, 44, 28, 45, INK[1])
    rect(img, 4, 43, 27, 45, INK[0])
    px(img, 2, 44, INK[1])
    px(img, 29, 44, INK[1])

    # 2. Broad slatted footboard (x=2..29, y=33..44)
    # Underlying cross-runner battens
    rect(img, 3, 35, 28, 44, CEDAR[0])
    hline(img, 4, 27, 43, CEDAR[1])

    # 7 front-to-back wooden slats with 1px dark drainage gaps between them
    slats = [(2, 4), (6, 8), (10, 12), (14, 17), (19, 21), (23, 25), (27, 29)]
    for idx, (sx0, sx1) in enumerate(slats):
        # Outline top and bottom of each slat
        hline(img, sx0, sx1, 33, CEDAR[0])
        hline(img, sx0, sx1, 43, CEDAR[0])
        if idx == 0:
            vline(img, sx0, 33, 43, CEDAR[0])
        if idx == len(slats) - 1:
            vline(img, sx1, 33, 43, CEDAR[0])

        # Top plane of slat (y=34..39)
        for y in range(34, 40):
            for x in range(sx0, sx1 + 1):
                if (idx == 0 and x == sx0) or (idx == len(slats) - 1 and x == sx1):
                    continue
                # Damp darkened splash zone directly below the cask's open mouth (x=11..20, y=35..38)
                dist_wet = ((x - 15.5) / 5.0) ** 2 + ((y - 36.8) / 2.3) ** 2
                if dist_wet <= 1.0:
                    c = CEDAR[2] if dist_wet < 0.55 else CEDAR[3]
                else:
                    if x <= 11:
                        c = CEDAR[5]
                    elif x <= 21:
                        c = CEDAR[4]
                    else:
                        c = CEDAR[3]
                    if y == 34 and x <= 18:
                        c = CEDAR[6] if x <= 9 else CEDAR[5]
                px(img, x, y, c)

        # Front bevel highlight at y=40
        for x in range(sx0, sx1 + 1):
            if (idx == 0 and x == sx0) or (idx == len(slats) - 1 and x == sx1):
                continue
            px(img, x, 40, CEDAR[6] if x <= 14 else CEDAR[5])

        # Slat end-grain front face (y=41..42)
        for y in (41, 42):
            for x in range(sx0, sx1 + 1):
                if (idx == 0 and x == sx0) or (idx == len(slats) - 1 and x == sx1):
                    continue
                c = CEDAR[3] if (x <= 15 and y == 41) else CEDAR[2]
                if x >= 23 and y == 42:
                    c = CEDAR[1]
                px(img, x, y, c)

    # Ensure drainage slots between slats read dark and crisp
    for gx in (5, 9, 13, 18, 22, 26):
        vline(img, gx, 33, 40, CEDAR[0])
        vline(img, gx, 41, 43, INK[0])

    # Tiny water droplet glints on damp center of footboard
    px(img, 14, 36, GLASS[4])
    px(img, 17, 37, GLASS[3])

    # 3. Rear horizontal oak brace connecting the two stout uprights (y=27..30, x=8..23)
    rect(img, 8, 27, 23, 30, WOOD[0])
    hline(img, 9, 17, 28, WOOD[4])
    hline(img, 18, 22, 28, WOOD[3])
    hline(img, 9, 16, 29, WOOD[2])
    hline(img, 17, 22, 29, WOOD[1])

    # 4. Two stout oak uprights (left: x=3..8, right: x=23..28, y=5..38)
    for is_left, ux0, ux1 in ((True, 3, 8), (False, 23, 28)):
        rect(img, ux0, 5, ux1, 38, WOOD[0])
        # 3/4 square post top cap (y=5..7)
        for x in range(ux0 + 1, ux1):
            px(img, x, 6, WOOD[6] if (is_left and x <= ux0 + 2) else WOOD[5])
            px(img, x, 7, WOOD[6] if is_left else WOOD[5])
        hline(img, ux0 + 1, ux1 - 1, 8, WOOD[0])

        # Stout vertical post front face (y=9..37)
        for y in range(9, 38):
            px(img, ux0 + 1, y, WOOD[5] if is_left else WOOD[4])
            px(img, ux0 + 2, y, WOOD[4] if is_left else WOOD[3])
            px(img, ux0 + 3, y, WOOD[3] if is_left else WOOD[2])
            px(img, ux0 + 4, y, WOOD[2] if is_left else WOOD[1])

        # Vertical oak grain accents
        vline(img, ux0 + 2, 12, 18, WOOD[3] if is_left else WOOD[2])
        vline(img, ux0 + 3, 22, 29, WOOD[2] if is_left else WOOD[1])
        vline(img, ux0 + 1, 10, 16, WOOD[6] if is_left else WOOD[5])

    # Iron base brackets anchoring uprights onto the footboard
    rect(img, 8, 35, 9, 38, STEEL[0])
    px(img, 8, 36, STEEL[4])
    rect(img, 22, 35, 23, 38, STEEL[0])
    px(img, 23, 36, STEEL[2])

    # Iron trunnion bearings on inner faces of uprights (y=11..15)
    rect(img, 6, 11, 9, 15, STEEL[0])
    rect(img, 7, 12, 8, 14, STEEL[4])
    px(img, 7, 12, STEEL[6])

    rect(img, 22, 11, 25, 15, STEEL[0])
    rect(img, 23, 12, 24, 14, STEEL[3])
    px(img, 23, 12, STEEL[4])

    # 5. Short braided tilt-cord hanging from left side of cask (clear of central drop zone)
    vline(img, 9, 17, 25, STRAW[0])
    vline(img, 10, 18, 24, STRAW[0])
    for cy in range(18, 25):
        px(img, 9, cy, STRAW[4] if cy % 2 == 0 else STRAW[2])
    rect(img, 8, 24, 10, 26, STRAW[0])
    px(img, 9, 25, STRAW[4])

    # 6. Little blue cask tipping forward between the two uprights (x=9..22, y=2..23)
    # Upper/back rounded barrel body (tilted forward toward viewer)
    cask_rows = {
        2: (13, 18),
        3: (11, 20),
        4: (10, 21),
        5: (10, 21),
        6: (9, 22),
        7: (9, 22),
        8: (9, 22),
        9: (9, 22),
        10: (9, 22),
        11: (9, 22),
        12: (9, 22),
        13: (9, 22),
        14: (9, 22),
        15: (9, 22),
        16: (10, 21),
    }
    cask_coords: set[tuple[int, int]] = set()
    for y, (x0, x1) in cask_rows.items():
        for x in range(x0, x1 + 1):
            cask_coords.add((x, y))

    def shade_blue_cask(x: int, y: int) -> tuple[int, int, int, int]:
        # Stave seam lines converging slightly toward upper back
        if x in (13, 16, 19) and y % 2 == 0:
            return BLUE[2] if x <= 16 else BLUE[1]
        if x <= 12:
            return BLUE[5] if y <= 10 else BLUE[4]
        if x <= 15:
            return BLUE[4] if y <= 11 else BLUE[3]
        if x <= 18:
            return BLUE[3]
        return BLUE[2] if x <= 20 else BLUE[1]

    apply_mask_with_outline(img, cask_coords, BLUE[0], shade_blue_cask)
    # Specular highlight on upper-left stave belly
    px(img, 12, 4, BLUE[5])
    px(img, 13, 4, BLUE[5])
    px(img, 11, 5, BLUE[5])

    # Two curved iron hoops arching over the forward-tipped barrel
    for base_y in (6, 11):
        for x in range(10, 22):
            # Arch higher in center (15.5) and dip down at sides (10, 21)
            arch = int(round(((x - 15.5) / 5.5) ** 2 * 2.4))
            hy = base_y + arch
            if (x, hy) in cask_coords:
                if x <= 13:
                    hc = STEEL[5]
                elif x <= 17:
                    hc = STEEL[4]
                elif x <= 19:
                    hc = STEEL[3]
                else:
                    hc = STEEL[2]
                px(img, x, hy, hc)
                if (x, hy + 1) in cask_coords:
                    px(img, x, hy + 1, STEEL[1] if x >= 17 else STEEL[2])
        px(img, 12, base_y + 1, STEEL[6])

    # 7. Forward-tipped elliptical OPEN MOUTH directly above the slatted footboard (x=10..21, y=14..23)
    mouth_rows = {
        14: (13, 18),
        15: (11, 20),
        16: (10, 21),
        17: (10, 21),
        18: (10, 21),
        19: (10, 21),
        20: (10, 21),
        21: (10, 21),
        22: (11, 20),
        23: (13, 18),
    }
    mouth_outer: set[tuple[int, int]] = set()
    for y, (x0, x1) in mouth_rows.items():
        for x in range(x0, x1 + 1):
            mouth_outer.add((x, y))

    # Outer blue chime outline of open mouth
    for x, y in mouth_outer:
        px(img, x, y, BLUE[0])

    # Wooden chime rim of open mouth (1px inside outer blue edge)
    rim_rows = {
        15: (13, 18),
        16: (11, 20),
        17: (11, 20),
        18: (11, 20),
        19: (11, 20),
        20: (11, 20),
        21: (11, 20),
        22: (13, 18),
    }
    for y, (x0, x1) in rim_rows.items():
        for x in range(x0, x1 + 1):
            if y <= 16:
                c = CEDAR[3] if x <= 16 else CEDAR[2]
            elif y >= 21:
                c = CEDAR[6] if x <= 16 else CEDAR[5]
            else:
                c = CEDAR[5] if x <= 13 else CEDAR[3]
            px(img, x, y, c)

    # Hollow dark interior of the open cask mouth (x=12..19, y=16..20)
    hollow_rows = {
        16: (13, 18),
        17: (12, 19),
        18: (12, 19),
        19: (12, 19),
        20: (13, 18),
    }
    for y, (x0, x1) in hollow_rows.items():
        for x in range(x0, x1 + 1):
            if y <= 17:
                c = INK[0]
            elif y == 18:
                c = BLUE[0]
            elif y == 19:
                c = BLUE[1] if 13 <= x <= 17 else BLUE[0]
            else:
                # Residual water sheen right inside the tipping lower lip
                c = GLASS[4] if 14 <= x <= 16 else GLASS[2]
            px(img, x, y, c)
    px(img, 15, 20, GLASS[5])

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for i, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: invalid alpha {a} at pixel index {i}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at pixel index {i}")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-anchor-coat-tree", (32, 48), draw_anchor_coat_tree()),
        ("fa-sea-chest-foldout-steps", (48, 32), draw_sea_chest_foldout_steps()),
        ("fa-sailors-barrel-shower", (32, 48), draw_sailors_barrel_shower()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()