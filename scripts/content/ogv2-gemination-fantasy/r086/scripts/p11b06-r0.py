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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hspan(draw: ImageDraw.ImageDraw, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 <= x1:
        draw.line([(x0, y), (x1, y)], fill=color)


def is_cardinal_boundary(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def draw_double_coconut_husk() -> Image.Image:
    """
    32x16 px 3/4 top-down fallen coconut husk split from one side into three thick
    fanned wedges still joined at the brown fibrous stem-base on the upper-left,
    revealing a smooth dark inner nut nestled between the three pale coir faces.
    Deep V-notches separate the three pointed wedge lobes so it never reads as an eye.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadows on the ground beneath base and three splayed wedges
    hspan(draw, 2, 3, 9, pave[1])
    hspan(draw, 2, 3, 13, pave[1])
    hspan(draw, 2, 9, 14, pave[1])
    hspan(draw, 4, 8, 14, pave[0])
    hspan(draw, 4, 8, 15, pave[1])

    # Shadow under lower-right wedge (leaving bottom-front V-notch at x=10..11 open)
    hspan(draw, 25, 26, 12, pave[1])
    hspan(draw, 23, 25, 13, pave[1])
    set_px(img, 23, 13, pave[0])
    hspan(draw, 12, 24, 14, pave[1])
    hspan(draw, 14, 22, 14, pave[0])
    hspan(draw, 14, 21, 15, pave[1])

    # Tight contact shadow under upper-right wedge (keeping right V-notch y=7..9 transparent)
    hspan(draw, 28, 29, 5, pave[1])
    hspan(draw, 24, 27, 6, pave[1])
    hspan(draw, 16, 20, 7, pave[1])
    hspan(draw, 17, 19, 7, pave[0])

    # 2. Wedge A: Upper-right fanned wedge tapering to pointed tip at (30, 4)
    # Top outline & outer brown fibrous back rim
    hspan(draw, 14, 22, 1, wood[0])
    hspan(draw, 11, 13, 2, wood[0])
    hspan(draw, 14, 18, 2, wood[5])
    hspan(draw, 19, 22, 2, wood[4])
    hspan(draw, 23, 26, 2, wood[0])

    # Pale concave fibrous inner face + outer brown tip
    hspan(draw, 27, 29, 3, wood[0])
    hspan(draw, 24, 26, 3, wood[4])
    hspan(draw, 13, 18, 3, cream[5])
    hspan(draw, 19, 20, 3, straw[2])
    hspan(draw, 21, 23, 3, cream[4])

    set_px(img, 30, 4, wood[0])
    set_px(img, 29, 4, wood[4])
    set_px(img, 28, 4, cream[3])
    hspan(draw, 13, 16, 4, cream[5])
    hspan(draw, 17, 19, 4, cedar[4])
    hspan(draw, 20, 23, 4, cream[4])
    hspan(draw, 24, 25, 4, straw[2])
    hspan(draw, 26, 27, 4, cream[3])

    # Lower inner thickness & brown husk edge above V-gap
    hspan(draw, 25, 27, 5, wood[0])
    hspan(draw, 22, 24, 5, wood[2])
    hspan(draw, 14, 16, 5, cream[4])
    hspan(draw, 17, 19, 5, cream[3])
    hspan(draw, 20, 21, 5, cream[2])
    hspan(draw, 14, 24, 6, wood[0])

    # 3. Joined brown fibrous stem-base on top-left (x=1..10, y=2..8)
    hspan(draw, 4, 9, 2, wood[0])
    set_px(img, 3, 3, wood[0])
    hspan(draw, 4, 6, 3, wood[6])
    hspan(draw, 7, 9, 3, wood[5])
    set_px(img, 10, 3, wood[3])

    set_px(img, 2, 4, wood[0])
    hspan(draw, 3, 5, 4, wood[5])
    hspan(draw, 6, 7, 4, wood[4])
    hspan(draw, 8, 9, 4, wood[5])

    set_px(img, 1, 5, wood[0])
    set_px(img, 2, 5, wood[4])
    hspan(draw, 3, 5, 5, wood[5])
    hspan(draw, 6, 8, 5, wood[4])

    set_px(img, 1, 6, wood[0])
    set_px(img, 2, 6, wood[2])
    hspan(draw, 3, 5, 6, wood[4])
    hspan(draw, 6, 8, 6, wood[3])

    set_px(img, 2, 7, wood[0])
    hspan(draw, 3, 5, 7, wood[3])
    hspan(draw, 6, 8, 7, wood[2])

    set_px(img, 3, 8, wood[0])
    hspan(draw, 4, 7, 8, wood[2])
    set_px(img, 8, 8, wood[1])

    # 4. Wedge C: Front-left splayed wedge pointing down-left to (2, 12)
    set_px(img, 5, 8, wood[3])
    hspan(draw, 6, 7, 8, cream[4])
    hspan(draw, 8, 9, 8, cream[5])
    set_px(img, 10, 8, cream[0])

    set_px(img, 4, 9, wood[0])
    set_px(img, 5, 9, wood[4])
    set_px(img, 6, 9, cream[4])
    set_px(img, 7, 9, straw[2])
    set_px(img, 8, 9, cream[5])
    set_px(img, 9, 9, cream[3])
    set_px(img, 10, 9, cream[0])

    set_px(img, 3, 10, wood[0])
    set_px(img, 4, 10, wood[4])
    set_px(img, 5, 10, cream[4])
    set_px(img, 6, 10, cream[5])
    set_px(img, 7, 10, cedar[4])
    set_px(img, 8, 10, cream[3])
    set_px(img, 9, 10, cream[2])
    set_px(img, 10, 10, cream[0])

    set_px(img, 2, 11, wood[0])
    set_px(img, 3, 11, cream[3])
    set_px(img, 4, 11, cream[3])
    set_px(img, 5, 11, straw[2])
    set_px(img, 6, 11, cream[3])
    set_px(img, 7, 11, cream[2])
    set_px(img, 8, 11, wood[3])
    set_px(img, 9, 11, wood[0])

    # 3D brown fibrous front bark wall of Wedge C
    set_px(img, 2, 12, wood[0])
    for x, c in ((3, wood[4]), (4, wood[3]), (5, wood[4]), (6, wood[3]), (7, wood[2]), (8, wood[1]), (9, wood[0])):
        set_px(img, x, 12, c)
    set_px(img, 3, 13, wood[0])
    for x, c in ((4, wood[2]), (5, wood[1]), (6, wood[2]), (7, wood[1]), (8, wood[0])):
        set_px(img, x, 13, c)
    hspan(draw, 4, 8, 14, wood[0])

    # 5. Wedge B: Lower-right splayed wedge pointing right-down to (27, 11)
    hspan(draw, 14, 20, 8, cream[0])

    set_px(img, 11, 9, cream[2])
    for x, c in (
        (12, cream[4]), (13, cream[5]), (14, cream[6]), (15, cream[6]),
        (16, cream[5]), (17, straw[2]), (18, cream[4]), (19, cream[4]), (20, cream[3]),
    ):
        set_px(img, x, 9, c)
    hspan(draw, 21, 23, 9, cream[0])

    set_px(img, 11, 10, cream[0])
    for x, c in (
        (12, cream[3]), (13, cream[5]), (14, cream[5]), (15, cedar[4]),
        (16, cedar[4]), (17, cream[4]), (18, cream[4]), (19, straw[2]),
        (20, straw[2]), (21, cream[3]), (22, cream[3]), (23, cream[2]),
    ):
        set_px(img, x, 10, c)
    hspan(draw, 24, 26, 10, cream[0])

    set_px(img, 11, 11, wood[0])
    for x, c in (
        (12, wood[4]), (13, wood[5]), (14, cream[3]), (15, cream[4]),
        (16, cream[4]), (17, cream[3]), (18, cream[3]), (19, cream[2]),
        (20, wood[4]), (21, wood[5]), (22, wood[4]), (23, wood[3]),
        (24, cream[3]), (25, cream[2]), (26, wood[3]), (27, wood[0]),
    ):
        set_px(img, x, 11, c)

    # Thick 3D brown fibrous front bark wall of Wedge B
    set_px(img, 12, 12, wood[0])
    bark_row_12 = [wood[4], wood[5], wood[3], wood[4], wood[5], wood[3], wood[4], wood[3], wood[4], wood[2], wood[3], wood[2]]
    for idx, c in enumerate(bark_row_12):
        set_px(img, 13 + idx, 12, c)
    hspan(draw, 25, 26, 12, wood[0])

    set_px(img, 12, 13, wood[0])
    bark_row_13 = [wood[2], wood[3], wood[1], wood[2], wood[3], wood[2], wood[1], wood[2], wood[1], wood[1]]
    for idx, c in enumerate(bark_row_13):
        set_px(img, 13 + idx, 13, c)
    hspan(draw, 23, 24, 13, wood[0])

    hspan(draw, 13, 22, 14, wood[0])

    # 6. Smooth dark coconut nut nestled in the split pocket (x=8..15, y=3..9)
    hspan(draw, 10, 13, 3, darkwood[0])

    set_px(img, 8, 4, darkwood[0])
    set_px(img, 9, 4, darkwood[0])
    set_px(img, 10, 4, wood[5])      # crisp top-left smooth gloss
    set_px(img, 11, 4, wood[5])
    set_px(img, 12, 4, darkwood[5])
    set_px(img, 13, 4, darkwood[3])
    set_px(img, 14, 4, darkwood[0])

    set_px(img, 8, 5, darkwood[0])
    set_px(img, 9, 5, darkwood[1])   # coconut germination pore 1
    set_px(img, 10, 5, darkwood[5])
    set_px(img, 11, 5, darkwood[4])
    set_px(img, 12, 5, darkwood[4])
    set_px(img, 13, 5, darkwood[3])
    set_px(img, 14, 5, darkwood[2])
    set_px(img, 15, 5, darkwood[0])

    set_px(img, 8, 6, darkwood[0])
    set_px(img, 9, 6, darkwood[4])
    set_px(img, 10, 6, darkwood[4])
    set_px(img, 11, 6, darkwood[4])
    set_px(img, 12, 6, darkwood[3])
    set_px(img, 13, 6, darkwood[3])
    set_px(img, 14, 6, darkwood[2])
    set_px(img, 15, 6, darkwood[0])

    set_px(img, 8, 7, cedar[3])      # fine coir fiber overlapping nut base
    set_px(img, 9, 7, darkwood[1])   # coconut germination pore 2
    set_px(img, 10, 7, darkwood[3])
    set_px(img, 11, 7, darkwood[3])
    set_px(img, 12, 7, darkwood[2])
    set_px(img, 13, 7, darkwood[2])
    set_px(img, 14, 7, darkwood[1])
    set_px(img, 15, 7, darkwood[0])

    set_px(img, 8, 8, darkwood[0])
    set_px(img, 9, 8, cedar[4])      # fine coir fiber attachment
    set_px(img, 10, 8, darkwood[2])
    hspan(draw, 11, 13, 8, darkwood[1])
    set_px(img, 14, 8, darkwood[0])

    hspan(draw, 9, 13, 9, darkwood[0])

    return img


def draw_rocking_limestone() -> Image.Image:
    """
    32x32 px 3/4 top-down broad cream limestone boulder balanced precariously on
    a much smaller angular grey ground rock. Features a flat stepped upper plateau
    tilted ~11 degrees down-right to show rocking motion, craggy fractured cliff
    walls with deep geological cracks, deep dark undercuts on both left and right,
    and loose limestone rubble chips at the base (zero mushroom resemblance).
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cream = PAL["cream"]
    stone = PAL["stone"]
    pave = PAL["pavement"]

    # 1. Ground contact shadows (opaque dark shades only)
    hspan(draw, 4, 6, 28, pave[1])
    hspan(draw, 7, 25, 28, pave[1])
    hspan(draw, 9, 22, 28, pave[0])
    hspan(draw, 6, 27, 29, pave[1])
    hspan(draw, 9, 23, 29, pave[0])
    hspan(draw, 10, 24, 30, pave[1])
    hspan(draw, 25, 27, 30, pave[1])

    # 2. Two small fallen limestone chips on the ground flanking the base rock
    # Left chip (x=4..7, y=26..28)
    hspan(draw, 5, 6, 26, cream[0])
    set_px(img, 4, 27, cream[0])
    set_px(img, 5, 27, cream[5])
    set_px(img, 6, 27, cream[3])
    set_px(img, 7, 27, cream[0])
    hspan(draw, 5, 6, 28, cream[0])

    # Right chip (x=24..27, y=27..29)
    hspan(draw, 25, 26, 27, cream[0])
    set_px(img, 24, 28, cream[0])
    set_px(img, 25, 28, cream[4])
    set_px(img, 26, 28, cream[2])
    set_px(img, 27, 28, cream[0])
    hspan(draw, 25, 26, 29, cream[0])

    # 3. Smaller angular ground rock supporting the boulder (stone ramp, pyramid-like)
    base_spans = {
        21: [(14, 16)],
        22: [(13, 17)],
        23: [(11, 18)],
        24: [(10, 19)],
        25: [(10, 20)],
        26: [(9, 21)],
        27: [(9, 21)],
        28: [(10, 20)],
        29: [(12, 18)],
    }
    base_mask: set[tuple[int, int]] = set()
    for y, segs in base_spans.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                base_mask.add((x, y))

    for (x, y) in sorted(base_mask):
        if is_cardinal_boundary(base_mask, x, y):
            set_px(img, x, y, stone[0])
        else:
            # Cast shadow directly under boulder fulcrum
            if y <= 23 or (y == 24 and x >= 14):
                col = stone[1]
            # Lit 3/4 upper-left shoulder of the small ground rock
            elif x <= 13 and y <= 25:
                col = stone[5] if (x, y) in ((11, 24), (12, 24)) else stone[4]
            # Front-left lit facet
            elif x <= 14:
                col = stone[4] if (x, y) == (11, 26) else stone[3]
            # Center ridge & small crack
            elif x <= 16:
                col = stone[1] if (x == 15 and y in (26, 27)) else stone[2]
            # Right shaded facet
            else:
                col = stone[1] if x >= 19 else stone[2]
            set_px(img, x, y, col)

    # 4. Big tilted cream limestone boulder (x=2..29, y=2..22)
    # Tilted clockwise (~11 deg): high left cliff (y=15), narrow central pivot (x=14..17, y=22),
    # low-dipping overhanging right lobe (x=23..26, y=21..22) with concave undercut recess (x=18..22).
    boulder_spans = {
        2: [(8, 15)],
        3: [(5, 19)],
        4: [(4, 22)],
        5: [(3, 25)],
        6: [(3, 27)],
        7: [(2, 28)],
        8: [(2, 28)],
        9: [(2, 29)],
        10: [(2, 29)],
        11: [(2, 29)],
        12: [(2, 29)],
        13: [(2, 29)],
        14: [(3, 29)],
        15: [(3, 29)],
        16: [(6, 28)],
        17: [(7, 28)],
        18: [(10, 28)],
        19: [(11, 28)],
        20: [(12, 27)],
        21: [(13, 17), (22, 27)],
        22: [(14, 17), (24, 26)],
    }

    boulder_mask: set[tuple[int, int]] = set()
    for y, segs in boulder_spans.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                boulder_mask.add((x, y))

    boulder_interior: set[tuple[int, int]] = set()
    for (x, y) in boulder_mask:
        if not is_cardinal_boundary(boulder_mask, x, y):
            boulder_interior.add((x, y))

    def rim_y(x: int) -> int:
        if x <= 5:
            return 8
        if x <= 10:
            return 9
        if x <= 16:
            return 10
        if x <= 22:
            return 11
        return 12

    def undercut_lip_y(x: int) -> int:
        if x <= 13:
            return 13 + (x - 3) // 2
        if x <= 17:
            return 20
        return 19 - max(0, (x - 20)) // 4

    # First pass: outline & base faceted volume shading
    for (x, y) in sorted(boulder_mask):
        if (x, y) not in boulder_interior:
            set_px(img, x, y, cream[0])
            continue

        ry = rim_y(x)
        ly = undercut_lip_y(x)

        if y < ry:
            # Tilted 3/4 upper limestone plateau (~38-42% of boulder height)
            col = cream[5] if x <= 18 else cream[4]
            # Crisp top-left edge highlight
            if (x - 1, y) not in boulder_interior or (x, y - 1) not in boulder_interior:
                if x <= 17 and y <= 8:
                    col = cream[6]
            set_px(img, x, y, col)
        elif y == ry:
            # Sharp rocky front brow separating top plateau from cliff wall
            if x <= 11:
                col = cream[6]
            elif x <= 18:
                col = cream[6] if x in (14, 15) else cream[5]
            elif x <= 24:
                col = cream[4]
            else:
                col = cream[3]
            set_px(img, x, y, col)
        elif y > ly:
            # Deep dark undercut ceilings on left and right sides
            col = cream[2] if (x <= 11 and y == ly + 1) else cream[1]
            set_px(img, x, y, col)
        else:
            # Craggy vertical/tilted front cliff facets
            if x <= 8:
                col = cream[4] if y <= 11 else cream[3]
            elif x <= 16:
                col = cream[3] if y <= 15 else cream[2]
            elif x <= 23:
                col = cream[3] if y == ry + 1 else cream[2]
            else:
                col = cream[2] if y <= 15 else cream[1]
            set_px(img, x, y, col)

    # Second pass on interior pixels: stepped top terrace, tilted bedding strata, and deep cracks
    def set_interior(x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if (x, y) in boulder_interior:
            set_px(img, x, y, col)

    # Stepped sedimentary shelf on the tilted top plane
    for x in range(6, 18):
        sy = 5 + (x - 6) // 4
        if sy < rim_y(x):
            set_interior(x, sy - 1, cream[6])
            set_interior(x, sy, cream[3])

    # Small weathered limestone surface pits on top plateau
    for px, py, c in ((8, 7, cream[4]), (9, 7, cream[3]), (18, 6, cream[3]), (23, 8, cream[3]), (25, 10, cream[3])):
        set_interior(px, py, c)

    # Tilted horizontal sedimentary bedding seams across front cliff face
    for x in range(4, 28):
        sy1 = 11 + (x - 3) // 5
        if rim_y(x) < sy1 < undercut_lip_y(x):
            set_interior(x, sy1, cream[2] if x <= 10 else cream[1])
            lip_col = cream[5] if x <= 9 else (cream[4] if x <= 17 else cream[3])
            if sy1 + 1 <= undercut_lip_y(x):
                set_interior(x, sy1 + 1, lip_col)

    for x in range(10, 27):
        sy2 = 15 + (x - 10) // 5
        if rim_y(x) < sy2 < undercut_lip_y(x):
            set_interior(x, sy2, cream[1])
            if sy2 + 1 <= undercut_lip_y(x):
                set_interior(x, sy2 + 1, cream[3] if x <= 17 else cream[2])

    # Major jagged geological fissure splitting top plane and front cliff
    main_crack = [
        (14, 5, cream[2]), (13, 6, cream[1]), (13, 7, cream[1]), (13, 8, cream[1]), (12, 9, cream[1]),
        (12, 10, cream[0]),  # notches the sunlit front rim
        (12, 11, cream[0]), (12, 12, cream[0]), (11, 13, cream[1]), (11, 14, cream[1]), (11, 15, cream[1]),
        # Branched right fork
        (13, 13, cream[1]), (14, 14, cream[1]), (14, 15, cream[1]), (15, 16, cream[0]),
    ]
    for cx, cy, col in main_crack:
        set_interior(cx, cy, col)
    for hx, hy, col in (
        (14, 6, cream[6]), (14, 7, cream[6]), (13, 9, cream[6]),
        (13, 10, cream[6]), (13, 11, cream[5]), (13, 12, cream[4]), (12, 14, cream[4]),
    ):
        set_interior(hx, hy, col)

    # Secondary stress fracture on the tilted right half
    right_crack = [
        (20, 8, cream[3]), (21, 9, cream[2]), (21, 10, cream[2]),
        (21, 11, cream[1]),  # notches the front rim
        (21, 12, cream[0]), (22, 13, cream[0]), (22, 14, cream[1]), (23, 15, cream[1]), (23, 16, cream[1]),
    ]
    for cx, cy, col in right_crack:
        set_interior(cx, cy, col)
    for hx, hy, col in ((22, 11, cream[5]), (22, 12, cream[4]), (23, 14, cream[3])):
        set_interior(hx, hy, col)

    # Left cheek rock crack
    for cx, cy, col in ((6, 9, cream[2]), (6, 10, cream[1]), (7, 11, cream[1]), (7, 12, cream[1])):
        set_interior(cx, cy, col)
    set_interior(7, 10, cream[5])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wild-double-coconut-husk", (32, 16), draw_double_coconut_husk()),
        ("fa-wild-rocking-limestone", (32, 32), draw_rocking_limestone()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()