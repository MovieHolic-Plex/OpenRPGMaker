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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()
}
VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for shades in PAL.values() for c in shades
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def rect(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    fill: tuple[int, int, int, int],
) -> None:
    draw.rectangle([x0, y0, x1, y1], fill=fill)


def hspan(
    img: Image.Image,
    x0: int,
    x1: int,
    y: int,
    color: tuple[int, int, int, int],
) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def draw_dough_loaf(img: Image.Image, x0: int, y0: int) -> None:
    c = PAL["cream"]
    w = PAL["white"]
    row_spans = [
        (3, 8),
        (2, 9),
        (1, 10),
        (0, 11),
        (0, 11),
        (0, 11),
        (1, 10),
        (1, 10),
        (2, 9),
    ]
    for dy, (sx, ex) in enumerate(row_spans):
        for dx in range(sx, ex + 1):
            is_top = dy == 0 or (dx < row_spans[dy - 1][0] or dx > row_spans[dy - 1][1])
            is_bot = dy == 8 or (dx < row_spans[dy + 1][0] or dx > row_spans[dy + 1][1])
            is_side = dx == sx or dx == ex
            if is_top or is_side or is_bot:
                if dy == 8 and 4 <= dx <= 7:
                    col = c[1]
                else:
                    col = c[0]
            else:
                light = (5.0 - dx) * 0.9 + (3.5 - dy) * 1.15
                if light > 4.2:
                    col = w[6]
                elif light > 2.2:
                    col = c[6]
                elif light > 0.2:
                    col = c[5]
                elif light > -2.0:
                    col = c[4]
                elif light > -3.8:
                    col = c[3]
                else:
                    col = c[2]
            px(img, x0 + dx, y0 + dy, col)

    # Baker's score slashes and puffed flour ridges
    scores_dark = [(4, 2), (5, 3), (7, 3), (8, 4)]
    scores_lit = [(3, 2), (4, 3), (6, 3), (7, 4), (5, 2), (6, 2)]
    for dx, dy in scores_lit:
        px(img, x0 + dx, y0 + dy, w[6])
    for dx, dy in scores_dark:
        px(img, x0 + dx, y0 + dy, c[2])


def build_breadboard_cart() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    pav = PAL["pavement"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    white = PAL["white"]

    # 1. Ground contact shadows (opaque dark ramp shades)
    hspan(img, 6, 13, 29, pav[0])
    hspan(img, 7, 12, 28, ink[0])
    hspan(img, 6, 11, 30, pav[0])
    hspan(img, 12, 32, 27, pav[0])
    hspan(img, 13, 31, 26, ink[0])
    hspan(img, 31, 45, 29, pav[0])
    hspan(img, 33, 43, 30, pav[0])
    hspan(img, 33, 44, 28, ink[0])
    hspan(img, 35, 42, 29, ink[0])

    # 2. Rear support leg and dark under-chassis structure
    rect(draw, 12, 23, 15, 27, dwood[0])
    rect(draw, 13, 24, 14, 26, dwood[2])
    px(img, 13, 24, dwood[3])

    rect(draw, 11, 24, 33, 25, dwood[0])
    hspan(img, 12, 31, 24, dwood[1])

    # Axle housing connecting cart to disk wheel
    rect(draw, 30, 20, 34, 24, steel[0])
    rect(draw, 31, 21, 33, 23, steel[2])
    hspan(img, 31, 33, 21, steel[4])

    # 3. Left oak push handles
    # Back handle
    rect(draw, 2, 10, 6, 12, wood[0])
    hspan(img, 3, 5, 11, wood[4])
    px(img, 3, 11, wood[5])
    # Front handle
    rect(draw, 1, 15, 6, 18, wood[0])
    hspan(img, 2, 5, 16, wood[5])
    hspan(img, 2, 5, 17, wood[3])
    px(img, 2, 16, wood[6])

    # 4. Front-left stout oak leg
    rect(draw, 7, 22, 11, 29, wood[0])
    for y in range(23, 29):
        px(img, 8, y, wood[5] if y < 26 else wood[4])
        px(img, 9, y, wood[3])
        px(img, 10, y, wood[2])
    px(img, 9, 26, steel[4])
    px(img, 9, 27, steel[1])

    # 5. Low oak cart front apron (x=6..31, y=17..24)
    rect(draw, 6, 17, 31, 24, wood[0])
    hspan(img, 7, 30, 18, wood[1])  # Overhang cast shadow under board
    for x in range(7, 31):
        base = 5 if x < 15 else (4 if x < 23 else 3)
        px(img, x, 19, wood[base])
        px(img, x, 20, wood[max(2, base - 1)])
        px(img, x, 21, wood[1])  # Horizontal plank seam
        px(img, x, 22, wood[max(2, base - 1)])
        px(img, x, 23, wood[max(1, base - 2)])
    # Subtle wood grain knots on front apron
    px(img, 13, 19, wood[6])
    px(img, 14, 19, wood[6])
    px(img, 19, 22, wood[4])
    px(img, 20, 22, wood[2])

    # Iron corner straps on apron
    for bx in (7, 29):
        rect(draw, bx, 18, bx + 1, 23, steel[0])
        for y in range(18, 24):
            px(img, bx + (1 if bx == 7 else 0), y, steel[3] if y > 18 else steel[1])
        px(img, bx + (1 if bx == 7 else 0), 19, steel[6])
        px(img, bx + (1 if bx == 7 else 0), 22, steel[5])

    # 6. Flour-dusted Cedar Kneading Board spanning the cart (x=4..36, y=4..17)
    rect(draw, 4, 4, 36, 17, cedar[0])

    # Back raised cleat (y=4..6)
    hspan(img, 5, 35, 5, cedar[6])
    hspan(img, 26, 35, 5, cedar[5])
    hspan(img, 7, 33, 6, cedar[3])

    # Left & right raised side rails
    for y in range(5, 15):
        px(img, 5, y, cedar[6] if y < 12 else cedar[5])
        px(img, 6, y, cedar[4])
        px(img, 34, y, cedar[3])
        px(img, 35, y, cedar[5] if y < 11 else cedar[4])
    # Side rail front end-grain faces (y=15..16)
    px(img, 5, 15, cedar[5])
    px(img, 6, 15, cedar[4])
    px(img, 5, 16, cedar[3])
    px(img, 6, 16, cedar[2])
    px(img, 34, 15, cedar[4])
    px(img, 35, 15, cedar[3])
    px(img, 34, 16, cedar[2])
    px(img, 35, 16, cedar[1])

    # Flat kneading board top plane (x=7..33, y=6..14)
    rng = random.Random(101)
    for y in range(6, 15):
        for x in range(7, 34):
            if y == 6:
                col = cedar[3]
            else:
                shade = 6 if (x + y < 25) else (5 if (x + y < 37) else 4)
                if y in (9, 12) and (x % 5 != 0):
                    shade = max(3, shade - 1)
                if rng.random() < 0.08:
                    shade = min(6, shade + 1)
                col = cedar[shade]
            px(img, x, y, col)

    # Kneading board front thickness face (x=7..33, y=15..16)
    for x in range(7, 34):
        px(img, x, 15, cedar[5] if x < 24 else cedar[4])
        px(img, x, 16, cedar[3] if x < 18 else cedar[2])
    px(img, 7, 15, cedar[0])
    px(img, 33, 15, cedar[0])

    # Flour dusting across the kneading board
    flour_dense = [
        (8, 10), (9, 10), (8, 11), (9, 11), (10, 11), (11, 12), (12, 12),
        (13, 12), (14, 12), (18, 10), (19, 10), (20, 10), (21, 10),
        (18, 11), (19, 11), (20, 11), (21, 11), (22, 11), (19, 12),
        (20, 12), (21, 12), (22, 12), (20, 13), (21, 13), (22, 13),
        (23, 13), (24, 13), (31, 11), (32, 11), (32, 12), (31, 13),
        (19, 8), (20, 8), (20, 9), (21, 9),
    ]
    for fx, fy in flour_dense:
        px(img, fx, fy, white[6] if (fx + fy) % 2 == 0 else cream[6])

    flour_specks = [
        (7, 9), (8, 8), (8, 13), (10, 13), (15, 13), (17, 13), (18, 14),
        (20, 14), (25, 14), (29, 14), (32, 9), (33, 10), (33, 12),
        (21, 7), (23, 7), (31, 8), (19, 15), (20, 15), (21, 15), (20, 16),
    ]
    for i, (fx, fy) in enumerate(flour_specks):
        px(img, fx, fy, white[5] if i % 2 == 0 else cream[5])

    # 7. Two plump dough loaves on top of the kneading board
    # Cast shadows of loaves on board
    hspan(img, 11, 19, 11, cream[2])
    hspan(img, 13, 19, 12, cedar[3])
    px(img, 19, 10, cream[2])

    hspan(img, 24, 32, 13, cream[2])
    hspan(img, 25, 32, 14, cedar[3])
    px(img, 32, 12, cream[2])

    # Left loaf (x=8..19, y=2..10) & Right loaf (x=21..32, y=4..12)
    draw_dough_loaf(img, 8, 2)
    draw_dough_loaf(img, 21, 4)

    # 8. Single broad disk wheel visible beside the front apron (x=31..45, y=16..29)
    cx_back, cy = 36.6, 22.5
    cx_front = 39.2
    rx, ry = 5.7, 6.5

    # Broad iron-shod tire tread thickness on left side of wheel
    for y in range(16, 30):
        for x in range(31, 42):
            nx = (x - cx_back) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.05:
                if d2 > 0.74 or x == 31:
                    col = steel[0]
                else:
                    if y < 20:
                        col = steel[5]
                    elif y < 23:
                        col = steel[4]
                    elif y < 26:
                        col = steel[2]
                    else:
                        col = steel[1]
                px(img, x, y, col)

    # Front circular face of solid oak disk wheel with iron rim
    for y in range(16, 30):
        for x in range(33, 46):
            nx = (x - cx_front) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.05:
                if d2 > 0.77:
                    col = steel[0]
                elif d2 > 0.56:
                    col = steel[4] if (nx + ny < -0.2) else (steel[3] if (nx + ny < 0.4) else steel[2])
                else:
                    # Solid cross-planked oak disk interior
                    if y in (20, 25):
                        col = wood[1]
                    else:
                        lval = -(nx * 0.9 + ny * 1.0)
                        if lval > 0.45:
                            col = wood[6]
                        elif lval > 0.05:
                            col = wood[5]
                        elif lval > -0.35:
                            col = wood[4]
                        else:
                            col = wood[3] if y < 26 else wood[2]
                px(img, x, y, col)

    # Rim rivets on oak disk
    for rx_pt, ry_pt in [(36, 18), (42, 18), (36, 27), (42, 27)]:
        px(img, rx_pt, ry_pt, steel[5])

    # Protruding central oak collar & iron axle cap
    rect(draw, 38, 21, 41, 24, wood[0])
    px(img, 39, 21, wood[5])
    px(img, 38, 22, wood[5])
    rect(draw, 39, 22, 42, 24, steel[0])
    px(img, 40, 22, steel[6])
    px(img, 41, 22, steel[4])
    px(img, 40, 23, steel[3])
    px(img, 41, 23, steel[2])

    return img


def build_bark_tinder_sheaf() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    token_map: dict[str, tuple[int, int, int, int] | None] = {
        ".": None,
        "s": PAL["ink"][0],
        "p": PAL["pavement"][0],
        "k": PAL["cream"][0],
        "d": PAL["cream"][1],
        "l": PAL["wood"][1],
        "m": PAL["cream"][3],
        "b": PAL["cream"][4],
        "c": PAL["cream"][5],
        "w": PAL["cream"][6],
        "W": PAL["white"][6],
        "o": PAL["cedar"][0],
        "u": PAL["cedar"][2],
        "i": PAL["cedar"][4],
        "I": PAL["cedar"][5],
        "h": PAL["cedar"][6],
        "R": PAL["red"][0],
        "r": PAL["red"][1],
        "e": PAL["red"][2],
        "E": PAL["red"][3],
        "F": PAL["red"][4],
        "G": PAL["red"][5],
    }

    rows = [
        "................................",
        "...................kkkkkk.......",
        "...............kkkkWWWWiIko.....",
        "............kkkWWWccdlcoiIkkkk..",
        "..........kkWWccbbccbbkoiuohWWk.",
        ".kkkRRRRRRRkWccbldcckkkkkkoiIwk.",
        ".kWWRGeGeGRkWWcckkkkkkkWWWoiIwk.",
        ".kccRFeFeFRkkkkkWWWcccdlccouIwk.",
        ".kiiREeEeERkWWWWcccbbccbbloiiwk.",
        ".kbbRErErERkkkkkkkkkokkkkmmkoo..",
        ".kkkRRRRRRRkWWWWccdlcoiIwkssss..",
        "..pssRFEFRpskWWccbldccouIwkpp...",
        "....pRErERsskmmccbbbbcoiiwk.....",
        ".....pRsRpssskkkkkkkkkkoook.....",
        "...........ppsssssssssssssp.....",
        "................................",
    ]

    for y, row in enumerate(rows):
        if len(row) != 32:
            raise RuntimeError(f"Row {y} width mismatch: {len(row)}")
        for x, ch in enumerate(row):
            col = token_map[ch]
            if col is not None:
                px(img, x, y, col)

    return img


def build_duckboard_bed() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    pav = PAL["pavement"]
    fwood = PAL["floorwood"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    blue = PAL["blue"]

    # 1. Ground contact shadow under unrolled bed & thick foot spiral
    hspan(img, 3, 33, 26, ink[0])
    hspan(img, 2, 33, 27, pav[0])
    hspan(img, 33, 44, 27, ink[0])
    hspan(img, 32, 45, 28, pav[0])
    hspan(img, 35, 42, 28, ink[0])

    # 2. Underlying horizontal webbing straps / side runners (x=3..33)
    rect(draw, 3, 12, 33, 13, wood[2])
    hspan(img, 3, 33, 12, wood[3])
    rect(draw, 3, 19, 33, 20, wood[2])
    rect(draw, 3, 24, 33, 25, wood[0])
    hspan(img, 3, 33, 24, wood[1])

    # Dark 1px gaps between slats
    for gx in (6, 10, 14, 18, 22, 26, 30):
        for y in range(11, 25):
            if y in (12, 13):
                px(img, gx, y, wood[2])
            elif y in (19, 20):
                px(img, gx, y, wood[1])
            else:
                px(img, gx, y, fwood[0])
        px(img, gx, 10, pav[0])

    # Leftmost outer outline of bed head slat
    for y in range(11, 25):
        px(img, 2, y, fwood[0])

    # 3. Honey-colored wooden slats lying half unrolled (x=3..32, y=10..25)
    slat_starts = [3, 7, 11, 15, 19, 23, 27, 31]
    for idx, sx in enumerate(slat_starts):
        width = 2 if sx == 31 else 3
        ao_near_roll = 1 if sx >= 31 else 0
        for dx in range(width):
            x = sx + dx
            px(img, x, 10, fwood[0])
            px(img, x, 25, fwood[0])

            # Top surface of slat (y=11..21)
            for y in range(11, 22):
                if dx == 0:
                    col = yellow[4] if (y < 16 and not ao_near_roll) else fwood[5 - ao_near_roll]
                elif dx == 1:
                    col = fwood[5 - ao_near_roll] if y < 17 else fwood[4 - ao_near_roll]
                    if y in (12, 20):
                        col = fwood[2]  # Fastener pin on strap line
                    elif (idx + y) % 5 == 0:
                        col = fwood[4 - ao_near_roll]
                else:
                    col = fwood[4 - ao_near_roll] if y < 15 else fwood[3 - ao_near_roll]
                px(img, x, y, col)

            # Front top bevel (y=22) and thick end-grain front face (y=23..24)
            if dx == 0:
                px(img, x, 22, yellow[4] if not ao_near_roll else fwood[4])
                px(img, x, 23, fwood[3 - ao_near_roll])
                px(img, x, 24, fwood[2 - ao_near_roll])
            elif dx == 1:
                px(img, x, 22, fwood[5 - ao_near_roll])
                px(img, x, 23, fwood[2 - ao_near_roll])
                px(img, x, 24, fwood[1])
            else:
                px(img, x, 22, fwood[4 - ao_near_roll])
                px(img, x, 23, fwood[2 - ao_near_roll])
                px(img, x, 24, fwood[1])

    # Cast shadow from blue cushion onto adjacent honey slats
    for y in range(11, 23):
        px(img, 17, y, fwood[2] if y < 22 else fwood[1])
    for x in range(5, 17):
        if x not in (6, 10, 14):
            px(img, x, 22, fwood[2])
            px(img, x, 23, fwood[1])

    # 4. Plump Blue Cushion resting on the flat head end (x=4..16, y=7..21)
    cushion_spans = {
        7: (6, 14),
        8: (5, 15),
        9: (4, 16),
        10: (4, 16),
        11: (4, 16),
        12: (4, 16),
        13: (4, 16),
        14: (4, 16),
        15: (4, 16),
        16: (4, 16),
        17: (4, 16),
        18: (4, 16),
        19: (4, 16),
        20: (5, 15),
        21: (6, 14),
    }
    for y, (cx0, cx1) in cushion_spans.items():
        for x in range(cx0, cx1 + 1):
            is_top = y == 7 or (x < cushion_spans[y - 1][0] or x > cushion_spans[y - 1][1])
            is_bot = y == 21 or (x < cushion_spans[y + 1][0] or x > cushion_spans[y + 1][1])
            is_side = x == cx0 or x == cx1
            if is_top or is_bot or is_side:
                col = blue[0]
            elif y <= 15:
                # Cushion top plane
                d_lit = (x - 7) * 0.8 + (y - 9) * 1.0
                if d_lit < 2.2:
                    col = blue[5]
                elif d_lit < 5.2:
                    col = blue[4]
                elif d_lit < 8.5:
                    col = blue[3]
                else:
                    col = blue[2]
            elif y == 16:
                # Piped pillow seam separating top from front bolster
                col = blue[2] if x < 13 else blue[1]
            else:
                # Plump front bolster face (y=17..20)
                if y == 17 and x <= 11:
                    col = blue[4]
                elif y <= 18 and x <= 12:
                    col = blue[3]
                elif y == 19 and x <= 10:
                    col = blue[2]
                else:
                    col = blue[1]
            px(img, x, y, col)

    # Central tufted pillow dimple on cushion top
    px(img, 9, 12, blue[2])
    px(img, 10, 12, blue[1])
    px(img, 11, 12, blue[2])
    px(img, 9, 13, blue[4])
    px(img, 10, 13, blue[5])
    px(img, 11, 13, blue[4])

    # 5. Half-unrolled Cylinder Top & Thick Spiral at the foot end (x=32..44, y=5..26)
    # 3/4 cylindrical slatted top body (y=5..17)
    arch_offsets = [4, 2, 1, 1, 0, 0, 0, 0, 0, 1, 1, 2, 4]
    for dx in range(13):
        x = 32 + dx
        y_top = 5 + arch_offsets[dx]
        for y in range(y_top, 18):
            if dx in (0, 12) or y == y_top:
                col = fwood[0]
            elif dx in (3, 6, 9):
                # Longitudinal gaps between rolled slats with binding strap visible
                if y == y_top + 4:
                    col = wood[3] if dx == 6 else wood[2]
                else:
                    col = fwood[1] if dx != 6 else fwood[2]
            elif dx in (1, 2):
                col = fwood[3] if dx == 1 else fwood[4]
            elif dx in (4, 5):
                col = yellow[5] if y <= y_top + 2 else (yellow[4] if y <= y_top + 5 else fwood[5])
            elif dx in (7, 8):
                col = yellow[4] if y <= y_top + 2 else (fwood[5] if dx == 7 else fwood[4])
            else:
                col = fwood[3] if dx == 10 else fwood[2]

            # Subtle fastener pin row along rolled slats
            if dx in (2, 5, 8, 10) and y == y_top + 4:
                col = fwood[2] if dx < 9 else fwood[1]
            px(img, x, y, col)

    # 13x13 Thick Spiral front cross-section (x=32..44, y=14..26)
    spiral_colors = {
        "O": fwood[0],
        "D": fwood[1],
        "M": fwood[2],
        "H": fwood[3],
        "L": fwood[4],
        "B": fwood[5],
        "Y": yellow[4],
    }
    spiral_map = [
        "....OOOOO....",
        "..OOYYYYLOO..",
        ".OYYBBBLLHMO.",
        ".OYBOOOOOHMO.",
        "OYBODBBLDOHMO",
        "OYBOLOOOHOHMO",
        "OBLOLBLOHOHMO",
        "OBLOOOOHHOHMO",
        "OBLLLHHMDOMDO",
        "DOOOOOOOOMDO.",
        "HHHHMMMMDDDO.",
        "OOMMMMDDDOO..",
        "..OOOOOOO....",
    ]
    for dy, row in enumerate(spiral_map):
        if len(row) != 13:
            raise RuntimeError(f"Spiral row {dy} width mismatch: {len(row)}")
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, 32 + dx, 14 + dy, spiral_colors[ch])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-breadboard-cart", (48, 32), build_breadboard_cart()),
        ("fa-camp-bark-tinder-sheaf", (32, 16), build_bark_tinder_sheaf()),
        ("fa-camp-duckboard-bed", (48, 32), build_duckboard_bed()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()