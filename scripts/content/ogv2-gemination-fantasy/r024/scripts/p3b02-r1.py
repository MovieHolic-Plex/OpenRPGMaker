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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}
CLEAR = (0, 0, 0, 0)


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def draw_birch_toboggan() -> Image.Image:
    img = Image.new("RGBA", (48, 16), CLEAR)
    draw = ImageDraw.Draw(img)

    cedar = PAL["cedar"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    red = PAL["red"]
    tile = PAL["tile"]
    cw = PAL["coolwhite"]

    def y_top_at(x: int) -> int:
        if x < 15:
            return 3
        return 3 + (x - 15) // 7

    # 1. Opaque contact shadow on snow underneath sled bed, curled nose, and tow loop
    hline(img, 2, 6, 12, cw[0])
    hline(img, 3, 6, 11, tile[2])
    for x in range(7, 15):
        put(img, x, 11, tile[1])
        put(img, x, 12, tile[2] if x < 12 else tile[1])
    for x in range(14, 43):
        yt = y_top_at(x)
        ys = yt + 9
        if ys <= 15:
            col = cw[0] if x in (14, 42) else (tile[2] if x > 38 else tile[1])
            put(img, x, ys, col)
        if ys - 1 <= 15 and x >= 39:
            put(img, x + 1, min(15, ys - 1), tile[2])
    put(img, 43, 14, cw[0])
    put(img, 44, 13, tile[2])
    put(img, 45, 11, cw[0])

    # 2. Diagonal slatted birch bed (4 lengthwise pale planks + front edge thickness)
    slat_max_x = {
        0: 45,  # far outline
        1: 45,  # slat 1 (farthermost)
        2: 44,  # seam 1-2
        3: 44,  # slat 2
        4: 43,  # seam 2-3
        5: 42,  # slat 3
        6: 41,  # slat 4 (nearest top plank)
        7: 41,  # front edge thickness
        8: 41,  # front bottom outline
    }

    for x in range(12, 46):
        yt = y_top_at(x)
        # r=0: far dark outline
        if x <= slat_max_x[0]:
            put(img, x, yt, cedar[0])
        # r=1: Slat 1 (bright pale birch)
        if x <= slat_max_x[1]:
            c1 = cream[6] if (x % 5 == 0 and x < 34) else (cream[5] if x < 38 else cream[4])
            put(img, x, yt + 1, c1)
        # r=2: Slat seam 1
        if x <= slat_max_x[2]:
            put(img, x, yt + 2, cedar[2] if x % 4 != 0 else cedar[3])
        # r=3: Slat 2
        if x <= slat_max_x[3]:
            c2 = cream[5] if x < 33 else (cedar[6] if x < 40 else cream[4])
            if x % 7 == 2:
                c2 = cream[6]
            put(img, x, yt + 3, c2)
        # r=4: Slat seam 2
        if x <= slat_max_x[4]:
            put(img, x, yt + 4, cedar[2] if x % 3 != 1 else cedar[3])
        # r=5: Slat 3
        if x <= slat_max_x[5]:
            c3 = cedar[6] if x < 35 else cedar[5]
            if x % 6 == 1:
                c3 = cream[5]
            put(img, x, yt + 5, c3)
        # r=6: Slat 4 (with thin seam dash & bright front bevel)
        if x <= slat_max_x[6]:
            c4 = cedar[3] if x % 4 == 2 else (cream[5] if x < 32 else cream[4])
            put(img, x, yt + 6, c4)
        # r=7: Front thickness face of near runner/board
        if x <= slat_max_x[7]:
            cf = cedar[3] if x < 26 else (cedar[2] if x < 36 else cedar[1])
            put(img, x, yt + 7, cf)
        # r=8: Front-bottom dark outline
        if x <= slat_max_x[8]:
            put(img, x, yt + 8, cedar[0])

    # Tail plank end-caps & stepped dark birch outlines
    put(img, 46, y_top_at(45) + 1, cedar[0])
    put(img, 45, y_top_at(44) + 2, cedar[1])
    put(img, 45, y_top_at(44) + 3, cedar[0])
    put(img, 44, y_top_at(43) + 4, cedar[0])
    put(img, 43, y_top_at(42) + 5, cedar[0])
    put(img, 42, y_top_at(41) + 6, cedar[1])
    put(img, 42, y_top_at(41) + 7, cedar[0])

    # 3. Three diagonal hardwood cross-cleats & red side-lashing cords along bed
    for xc in (18, 28, 38):
        for r in range(1, 7):
            cx = xc - (r // 3)
            cy = y_top_at(cx) + r
            put(img, cx, cy, wood[5] if r <= 3 else wood[4])
            put(img, cx + 1, cy, wood[2] if r >= 3 else wood[3])
            if cx + 2 <= slat_max_x.get(r, 40) and r in (1, 3, 5):
                put(img, cx + 2, y_top_at(cx + 2) + r, cedar[4])
        # Red rawhide binding knots at both ends of each crossbar
        put(img, xc, y_top_at(xc) + 1, red[2])
        put(img, xc - 2, y_top_at(xc - 2) + 6, red[3])

    # Subtle side binding cord dashes linking cleats along near rim
    for x in (21, 24, 31, 34):
        put(img, x, y_top_at(x) + 6, red[2])

    # 4. Tall round curled birch nose (slatted belly curling up & over in 3/4 view)
    # Fill cylinder body first with polygon, then sculpt curved slats & spiral hollow
    draw.polygon([(9, 1), (14, 1), (15, 3), (14, 8), (11, 10), (8, 10), (5, 7), (5, 4), (7, 2)], fill=cream[5])

    # Outer outline of the tall round nose
    hline(img, 9, 14, 1, cedar[0])
    put(img, 7, 2, cedar[0])
    put(img, 8, 2, cedar[0])
    put(img, 15, 2, cedar[0])
    put(img, 6, 3, cedar[0])
    put(img, 15, 3, cedar[0])
    vline(img, 5, 4, 7, cedar[0])
    put(img, 6, 8, cedar[0])
    put(img, 7, 9, cedar[0])
    hline(img, 8, 11, 10, cedar[0])
    put(img, 11, 11, cedar[0])

    # Curved pale birch slats & seams wrapping up the outer belly over the hood crest
    # Row y=2 (bright top-left lit crest)
    put(img, 9, 2, cream[6])
    put(img, 10, 2, cream[6])
    put(img, 11, 2, cedar[4])  # curved slat seam
    put(img, 12, 2, cream[5])
    put(img, 13, 2, cedar[4])  # curved slat seam
    put(img, 14, 2, cedar[6])

    # Row y=3
    put(img, 7, 3, cream[6])
    put(img, 8, 3, cream[6])
    put(img, 9, 3, cedar[4])   # curved slat seam
    put(img, 10, 3, cream[5])
    put(img, 11, 3, cream[5])
    put(img, 12, 3, cedar[3])  # curved slat seam
    put(img, 13, 3, cedar[5])
    put(img, 14, 3, cedar[3])

    # Row y=4 (outer belly on left + tucked curl end on right + hollow spiral top)
    put(img, 6, 4, cream[6])
    put(img, 7, 4, cream[5])
    put(img, 8, 4, cedar[4])
    put(img, 9, 4, cedar[5])
    put(img, 10, 4, wood[2])
    put(img, 11, 4, wood[1])
    put(img, 12, 4, cedar[2])
    put(img, 13, 4, wood[2])
    put(img, 14, 4, wood[1])

    # Rows y=5..7 (curved slatted front-left belly + dark hollow spiral tunnel inside curl)
    put(img, 6, 5, cream[6])
    put(img, 7, 5, cedar[4])   # slat groove curving down front
    put(img, 8, 5, cream[5])
    put(img, 9, 5, wood[1])    # hollow curl shadow
    put(img, 10, 5, wood[0])   # deepest curl interior
    put(img, 11, 5, wood[4])   # inner nose dowel crossbar
    put(img, 12, 5, wood[2])
    put(img, 13, 5, cedar[2])

    put(img, 6, 6, cream[5])
    put(img, 7, 6, cedar[6])
    put(img, 8, 6, cedar[3])
    put(img, 9, 6, wood[0])
    put(img, 10, 6, wood[1])
    put(img, 11, 6, wood[1])
    put(img, 12, 6, cedar[3])

    put(img, 6, 7, cedar[6])
    put(img, 7, 7, cedar[3])   # slat groove
    put(img, 8, 7, cream[4])
    put(img, 9, 7, cedar[2])
    put(img, 10, 7, wood[1])
    put(img, 11, 7, cedar[4])
    put(img, 12, 7, cream[5])

    # Rows y=8..9 (lower slatted belly sweeping smoothly from flat bed up into nose)
    put(img, 7, 8, cedar[5])
    put(img, 8, 8, cedar[6])
    put(img, 9, 8, cedar[3])
    put(img, 10, 8, cream[4])
    put(img, 11, 8, cream[5])
    put(img, 12, 8, cedar[3])

    put(img, 8, 9, cedar[3])
    put(img, 9, 9, cedar[4])
    put(img, 10, 9, cedar[3])
    put(img, 11, 9, cedar[4])
    put(img, 12, 9, cream[4])

    # 5. Red tow loop wrapped around the curled nose and extending forward-left
    # Strap binding around the nose hood into the inner dowel
    put(img, 13, 3, red[2])
    put(img, 12, 4, red[3])
    put(img, 10, 6, red[3])
    put(img, 9, 6, red[4])
    put(img, 8, 6, red[2])

    # Open oval red tow loop protruding in front of the nose (with clear inner hole)
    put(img, 3, 6, red[0])
    put(img, 4, 6, red[0])
    put(img, 2, 7, red[0])
    put(img, 3, 7, red[5])
    put(img, 4, 7, red[4])
    put(img, 5, 7, red[3])

    put(img, 1, 8, red[0])
    put(img, 2, 8, red[4])
    put(img, 3, 8, red[1])
    put(img, 4, 8, red[1])

    put(img, 1, 9, red[0])
    put(img, 2, 9, red[4])
    put(img, 3, 9, CLEAR)  # clear center of the tow loop
    put(img, 4, 9, CLEAR)  # clear center of the tow loop
    put(img, 5, 9, red[2])
    put(img, 6, 9, red[1])

    put(img, 1, 10, red[0])
    put(img, 2, 10, red[3])
    put(img, 3, 10, red[3])
    put(img, 4, 10, red[3])
    put(img, 5, 10, red[2])
    put(img, 6, 10, red[0])

    hline(img, 2, 5, 11, red[0])

    return img


def draw_snowball_pyramid() -> Image.Image:
    img = Image.new("RGBA", (32, 16), CLEAR)

    cw = PAL["coolwhite"]
    wh = PAL["white"]
    bl = PAL["blue"]
    tile = PAL["tile"]

    # 1. Ground contact shadow (opaque dark slate-blue shades under scalloped base)
    hline(img, 3, 28, 14, tile[2])
    hline(img, 5, 26, 14, tile[1])
    put(img, 3, 14, cw[0])
    put(img, 28, 14, cw[0])
    hline(img, 11, 20, 15, tile[2])
    hline(img, 13, 18, 15, tile[1])
    put(img, 5, 15, cw[0])
    put(img, 6, 15, cw[0])
    put(img, 25, 15, cw[0])
    put(img, 26, 15, cw[0])

    # Hand-packed chunky 10x8 snowball generator
    def paint_snowball(x0: int, y0: int, variant: int, is_outer_top: bool) -> None:
        # Slightly irregular hand-packed row spans (dx1, dx2) for rows dy=0..7
        if variant == 0:
            spans = [(3, 6), (1, 8), (1, 8), (0, 9), (0, 9), (0, 9), (1, 8), (3, 6)]
        elif variant == 1:
            spans = [(3, 6), (2, 8), (0, 8), (0, 9), (0, 9), (1, 9), (1, 8), (3, 6)]
        else:
            spans = [(3, 6), (1, 7), (1, 9), (0, 9), (0, 9), (0, 8), (1, 8), (3, 6)]

        for dy, (dx1, dx2) in enumerate(spans):
            for dx in range(dx1, dx2 + 1):
                px, py = x0 + dx, y0 + dy
                on_border = (
                    dy == 0
                    or dy == 7
                    or dx == dx1
                    or dx == dx2
                    or (dx < spans[dy - 1][0] or dx > spans[dy - 1][1])
                    or (dx < spans[dy + 1][0] or dx > spans[dy + 1][1])
                )
                if on_border:
                    if dy >= 6 or (dx == dx2 and dy >= 4):
                        col = bl[1]
                    elif dy <= 2 and dx <= 6 and is_outer_top:
                        col = cw[0]
                    elif dx <= 2 and is_outer_top:
                        col = cw[0]
                    else:
                        col = bl[2] if (dx >= 6 or dy >= 5) else cw[0]
                else:
                    # 3D top-left lit hand-packed snow volume
                    dist_tl = (dx - 2.6) * 0.85 + (dy - 2.0) * 1.15
                    if dist_tl < 1.1:
                        col = wh[6]
                    elif dist_tl < 2.6:
                        col = cw[5]
                    elif dist_tl < 4.0:
                        col = cw[4]
                    elif dist_tl < 5.3:
                        col = cw[3]
                    elif dist_tl < 6.4:
                        col = cw[2]
                    else:
                        col = bl[4]
                put(img, px, py, col)

        # Hand-packed snow dimples / flat facets so each ball feels molded by hand
        if variant == 0:
            put(img, x0 + 4, y0 + 2, cw[4])
            put(img, x0 + 2, y0 + 3, wh[6])
            put(img, x0 + 6, y0 + 3, cw[3])
        elif variant == 1:
            put(img, x0 + 3, y0 + 3, cw[4])
            put(img, x0 + 4, y0 + 1, wh[6])
            put(img, x0 + 5, y0 + 4, cw[2])
        else:
            put(img, x0 + 5, y0 + 2, cw[4])
            put(img, x0 + 3, y0 + 2, wh[6])
            put(img, x0 + 4, y0 + 5, cw[2])

    # 2. Draw all 6 snowballs back-to-front in a low 3-2-1 triangular pile
    # Top apex ball (#1)
    paint_snowball(11, 1, 0, True)
    # Middle tier (#2, #3)
    paint_snowball(6, 4, 1, True)
    paint_snowball(16, 4, 2, True)
    # Bottom tier (#4 left, #5 right, #6 center stepped 1px forward in 3/4 view)
    paint_snowball(2, 6, 2, True)
    paint_snowball(20, 6, 1, True)
    paint_snowball(11, 7, 0, False)

    # 3. Sculpt deep blue gaps & shadow crevices between the six white rounds
    # Upper central triangular gap between Top, Middle-Left, and Middle-Right
    for px, py, c in [
        (15, 7, bl[0]), (16, 7, bl[0]),
        (15, 6, bl[1]), (16, 6, bl[1]),
        (14, 7, bl[1]), (17, 7, bl[1]),
        (15, 8, bl[1]), (16, 8, bl[1]),
        (13, 6, bl[2]), (18, 6, bl[2]),
        (12, 5, bl[2]), (19, 5, bl[2]),
        (14, 6, bl[2]), (17, 6, bl[2]),
        (14, 8, bl[3]), (17, 8, bl[3]),
        (13, 5, bl[3]), (18, 5, bl[3]),
    ]:
        put(img, px, py, c)

    # Lower-left deep blue gap between Middle-Left, Bottom-Left, and Bottom-Center
    for px, py, c in [
        (11, 9, bl[0]), (11, 10, bl[0]), (10, 9, bl[0]),
        (10, 8, bl[1]), (11, 8, bl[1]), (12, 9, bl[1]),
        (10, 10, bl[1]), (11, 11, bl[1]), (11, 12, bl[1]),
        (9, 8, bl[2]), (8, 7, bl[2]), (12, 8, bl[2]),
        (12, 10, bl[2]), (10, 11, bl[2]),
        (7, 7, bl[3]), (9, 7, bl[3]), (13, 8, bl[3]),
    ]:
        put(img, px, py, c)

    # Lower-right deep blue gap between Middle-Right, Bottom-Center, and Bottom-Right
    for px, py, c in [
        (20, 9, bl[0]), (20, 10, bl[0]), (21, 9, bl[0]),
        (20, 8, bl[1]), (21, 8, bl[1]), (19, 9, bl[1]),
        (21, 10, bl[1]), (20, 11, bl[1]), (20, 12, bl[1]),
        (22, 8, bl[2]), (23, 7, bl[2]), (19, 8, bl[2]),
        (19, 10, bl[2]), (21, 11, bl[2]),
        (24, 7, bl[3]), (22, 7, bl[3]), (18, 8, bl[3]),
    ]:
        put(img, px, py, c)

    # Re-affirm bright snow highlights on front-center snowball top dome
    put(img, 14, 8, wh[6])
    put(img, 15, 9, wh[6])
    put(img, 13, 9, wh[6])
    put(img, 16, 9, cw[5])

    return img


def draw_ice_swan_statue() -> Image.Image:
    img = Image.new("RGBA", (32, 32), CLEAR)
    draw = ImageDraw.Draw(img)

    gl = PAL["glass"]
    bl = PAL["blue"]
    cw = PAL["coolwhite"]
    tile = PAL["tile"]

    # 1. Opaque winter contact shadow under rectangular plinth
    hline(img, 4, 27, 30, tile[1])
    put(img, 4, 30, tile[2])
    put(img, 27, 30, tile[2])
    hline(img, 2, 29, 29, tile[0])
    put(img, 2, 29, tile[2])
    put(img, 29, 29, tile[1])
    put(img, 30, 29, tile[2])
    put(img, 29, 28, tile[1])
    put(img, 30, 28, tile[2])

    # 2. Rectangular blue-ice plinth in strict 3/4 top-down perspective
    # Top plane (y=20..24): visible flat upper ice surface
    hline(img, 5, 26, 20, gl[0])
    for y, (xl, xr) in [(21, (4, 27)), (22, (4, 27)), (23, (3, 28))]:
        put(img, xl, y, gl[0])
        put(img, xr, y, gl[0])
        for x in range(xl + 1, xr):
            if x < 17:
                c = gl[6]
            elif x < 24:
                c = gl[5]
            else:
                c = gl[4]
            put(img, x, y, c)

    # Crisp gleaming front-top bevel edge of plinth (y=24)
    put(img, 3, 24, gl[0])
    hline(img, 4, 17, 24, cw[5])
    hline(img, 18, 24, 24, gl[6])
    hline(img, 25, 27, 24, gl[5])
    put(img, 28, 24, gl[0])

    # Front vertical face of plinth (y=25..29, x=3..28)
    draw.rectangle([3, 25, 28, 29], outline=gl[0], fill=gl[3])
    for x in range(4, 28):
        if x == 4:
            vline(img, x, 25, 28, gl[5])
        elif x == 27:
            vline(img, x, 25, 28, gl[1])
        else:
            c_top = gl[4] if x < 13 else (gl[3] if x < 21 else gl[2])
            c_mid = gl[4] if x < 10 else (bl[3] if x < 17 else (gl[3] if x < 23 else bl[2]))
            c_bot = gl[3] if x < 10 else (gl[2] if x < 20 else gl[1])
            put(img, x, 25, c_top)
            put(img, x, 26, c_mid)
            put(img, x, 27, c_mid)
            put(img, x, 28, c_bot)

    # Translucent diagonal ice refraction glints across front face
    for px, py, c in [
        (7, 25, gl[6]), (6, 26, gl[6]), (5, 27, gl[5]),
        (14, 25, gl[5]), (13, 26, gl[5]), (12, 27, gl[4]),
        (16, 26, cw[5]), (15, 27, gl[6]), (14, 28, gl[4]),
        (22, 26, gl[4]), (21, 27, gl[4]),
    ]:
        put(img, px, py, c)

    # Swan cast shadow / blue refraction onto plinth top plane (leaving y=24 bright in front)
    hline(img, 9, 13, 23, gl[4])
    hline(img, 14, 19, 23, gl[3])
    hline(img, 20, 23, 23, gl[2])
    hline(img, 22, 24, 22, gl[3])

    # 3. Far wing rising behind back plane (3/4 top-down depth)
    hline(img, 16, 20, 7, gl[0])
    put(img, 15, 8, gl[0])
    put(img, 21, 8, gl[0])
    put(img, 22, 8, gl[0])
    hline(img, 16, 20, 8, gl[5])
    put(img, 17, 8, gl[6])
    put(img, 18, 8, gl[6])
    put(img, 15, 9, gl[5])
    hline(img, 16, 21, 9, bl[3])
    hline(img, 15, 21, 10, bl[2])

    # 4. Stepped fan of 4 carved blue-ice tail feathers (x=21..29, y=6..18)
    # Plume Step 1 (highest inner feather)
    hline(img, 22, 24, 6, gl[0])
    put(img, 25, 7, gl[0])
    put(img, 25, 8, gl[0])
    hline(img, 22, 24, 7, cw[5])
    put(img, 24, 7, gl[6])
    hline(img, 22, 24, 8, gl[5])
    hline(img, 22, 24, 9, bl[2])

    # Plume Step 2 (steps +2px right, +2px down)
    hline(img, 25, 26, 8, gl[0])
    put(img, 27, 9, gl[0])
    put(img, 27, 10, gl[0])
    hline(img, 24, 26, 9, cw[5])
    put(img, 26, 9, gl[6])
    hline(img, 23, 26, 10, gl[5])
    put(img, 26, 10, gl[4])
    hline(img, 23, 26, 11, bl[2])

    # Plume Step 3 (steps +2px right to x=29, +2px down)
    hline(img, 27, 28, 10, gl[0])
    vline(img, 29, 11, 13, gl[0])
    hline(img, 25, 28, 11, gl[6])
    put(img, 25, 11, cw[5])
    hline(img, 24, 28, 12, gl[4])
    put(img, 24, 12, gl[5])
    hline(img, 24, 28, 13, gl[3])
    put(img, 28, 14, gl[0])
    hline(img, 24, 27, 14, bl[1])

    # Plume Step 4 (lowest foreground feather stepping down into rear body)
    vline(img, 27, 15, 16, gl[0])
    hline(img, 25, 26, 17, gl[0])
    hline(img, 23, 24, 18, gl[0])
    hline(img, 24, 26, 15, gl[5])
    hline(img, 23, 26, 16, gl[2])
    hline(img, 22, 24, 17, gl[1])

    # 5. Swan body, visible top back plane, proud breast & sculpted near wing
    # Base body volume resting on the plinth top plane
    draw.polygon([(8, 14), (13, 11), (22, 11), (23, 16), (21, 22), (9, 22), (7, 18), (7, 15)], fill=gl[4])

    # Visible bright horizontal back plane between far & near wings
    hline(img, 13, 19, 10, cw[5])
    hline(img, 13, 20, 11, gl[6])
    hline(img, 13, 17, 12, bl[3])

    # Breast outline & top-left gleaming icy curve
    put(img, 8, 14, gl[0])
    put(img, 9, 14, gl[0])
    vline(img, 7, 15, 18, gl[0])
    put(img, 8, 19, gl[0])
    put(img, 8, 20, gl[0])
    put(img, 9, 21, gl[0])

    for px, py, c in [
        (8, 15, cw[5]), (9, 15, cw[5]), (10, 15, gl[6]),
        (8, 16, cw[5]), (9, 16, gl[6]), (10, 16, gl[5]),
        (8, 17, gl[6]), (9, 17, gl[5]), (10, 17, gl[4]),
        (8, 18, gl[5]), (9, 18, gl[4]), (10, 18, gl[3]),
        (9, 19, gl[4]), (10, 19, gl[3]), (11, 19, gl[3]),
    ]:
        put(img, px, py, c)

    # Near sculpted wing (3 layered feather tiers sweeping up-right)
    # Tier 1 top ridge
    hline(img, 12, 16, 12, cw[5])
    hline(img, 17, 20, 11, cw[5])
    hline(img, 21, 22, 10, gl[6])
    # Tier 1 body + crease
    hline(img, 11, 16, 13, gl[6])
    hline(img, 17, 21, 12, gl[5])
    hline(img, 12, 17, 14, bl[3])
    hline(img, 18, 22, 13, bl[3])
    # Tier 2 body + crease
    hline(img, 11, 16, 15, gl[5])
    put(img, 13, 15, gl[6])
    hline(img, 17, 22, 14, gl[5])
    hline(img, 12, 17, 16, gl[3])
    hline(img, 18, 22, 15, bl[2])
    # Tier 3 lower wing edge + deep blue undercut shadow
    hline(img, 12, 18, 17, gl[4])
    hline(img, 19, 22, 16, gl[3])
    hline(img, 12, 18, 18, bl[1])
    hline(img, 19, 21, 17, bl[1])

    # Lower belly & molded ice foot sitting cleanly on plinth top surface
    hline(img, 10, 15, 20, gl[4])
    hline(img, 16, 20, 20, gl[3])
    put(img, 21, 20, gl[2])
    hline(img, 10, 15, 21, gl[5])
    hline(img, 16, 20, 21, gl[3])
    put(img, 22, 19, gl[0])
    put(img, 22, 20, gl[0])
    put(img, 21, 21, gl[0])
    hline(img, 9, 21, 22, gl[1])
    put(img, 9, 22, gl[0])
    put(img, 21, 22, gl[0])

    # 6. Graceful S-curved neck, head & downward beak enclosing a CLEAR GAP (alpha=0)
    neck_rows = {
        1: [(6, 10, gl[0])],
        2: [(5, 5, gl[0]), (6, 9, cw[5]), (10, 10, gl[6]), (11, 11, gl[0])],
        3: [(4, 4, gl[0]), (5, 6, cw[5]), (7, 7, gl[6]), (8, 9, gl[4]), (10, 10, gl[6]), (11, 11, gl[5]), (12, 12, gl[0])],
        4: [(3, 3, gl[0]), (4, 5, gl[6]), (6, 6, gl[5]), (7, 9, gl[0]), (10, 10, gl[6]), (11, 11, gl[5]), (12, 12, gl[3]), (13, 13, gl[0])],
        5: [(3, 3, gl[0]), (4, 4, gl[6]), (5, 5, bl[0]), (6, 6, gl[4]), (7, 7, gl[0]), (10, 10, gl[0]), (11, 11, gl[6]), (12, 12, gl[4]), (13, 13, gl[0])],
        6: [(3, 3, gl[0]), (4, 4, gl[5]), (5, 5, gl[4]), (6, 6, gl[0]), (10, 10, gl[0]), (11, 11, gl[6]), (12, 12, gl[5]), (13, 13, gl[3]), (14, 14, gl[0])],
        7: [(3, 3, gl[0]), (4, 4, gl[4]), (5, 5, bl[3]), (6, 6, gl[0]), (11, 11, gl[0]), (12, 12, gl[5]), (13, 13, gl[3]), (14, 14, gl[0])],
        8: [(4, 4, gl[0]), (5, 5, gl[5]), (6, 6, gl[0]), (11, 11, gl[0]), (12, 12, gl[6]), (13, 13, gl[4]), (14, 14, gl[0])],
        9: [(5, 5, gl[0]), (11, 11, gl[0]), (12, 12, gl[6]), (13, 13, gl[4]), (14, 14, gl[0])],
        10: [(11, 11, gl[0]), (12, 12, gl[6]), (13, 13, gl[4]), (14, 14, gl[3])],
        11: [(11, 11, gl[0]), (12, 12, gl[6]), (13, 13, gl[5])],
        12: [(10, 10, gl[0]), (11, 11, cw[5]), (12, 12, gl[5])],
        13: [(9, 9, gl[0]), (10, 10, cw[5]), (11, 11, gl[6]), (12, 12, gl[5])],
        14: [(10, 11, cw[5]), (12, 12, gl[6])],
    }
    for y, segs in neck_rows.items():
        for x1, x2, col in segs:
            hline(img, x1, x2, y, col)

    # Explicitly enforce clear transparent gap inside the curved neck
    gap_spans = [
        (5, 8, 9),
        (6, 7, 9),
        (7, 7, 10),
        (8, 7, 10),
        (9, 6, 10),
        (10, 5, 10),
        (11, 6, 10),
        (12, 7, 9),
        (13, 7, 8),
    ]
    for y, x1, x2 in gap_spans:
        hline(img, x1, x2, y, CLEAR)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-birch-toboggan", (48, 16), draw_birch_toboggan()),
        ("fa-snowball-pyramid", (32, 16), draw_snowball_pyramid()),
        ("fa-ice-swan-statue", (32, 32), draw_ice_swan_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()