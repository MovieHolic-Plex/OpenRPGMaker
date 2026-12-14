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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(c), 255) for c in cols]
    for name, cols in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols
}


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PALETTE[ramp][idx]


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def frect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)], fill=color)


def stamp_spiral_7x7(img: Image.Image, ox: int, oy: int, shade_shift: int = 0) -> None:
    s = shade_shift
    c6 = C("cream", max(3, 6 - s))
    c5 = C("cream", max(2, 5 - s))
    c4 = C("cream", max(2, 4 - s))
    c3 = C("cream", max(1, 3 - s))
    c1 = C("cream", 1)
    c0 = C("cream", 0)

    # Front cylinder lip meeting spiral face
    for dx in (2, 3, 4):
        px(img, ox + dx, oy + 0, c1)

    # Row 1
    px(img, ox + 1, oy + 1, c0)
    px(img, ox + 2, oy + 1, c6)
    px(img, ox + 3, oy + 1, c6)
    px(img, ox + 4, oy + 1, c5)
    px(img, ox + 5, oy + 1, c0)

    # Row 2
    px(img, ox + 0, oy + 2, c0)
    px(img, ox + 1, oy + 2, c6)
    px(img, ox + 2, oy + 2, c1)
    px(img, ox + 3, oy + 2, c1)
    px(img, ox + 4, oy + 2, c1)
    px(img, ox + 5, oy + 2, c5)
    px(img, ox + 6, oy + 2, c0)

    # Row 3
    px(img, ox + 0, oy + 3, c0)
    px(img, ox + 1, oy + 3, c5)
    px(img, ox + 2, oy + 3, c0)
    px(img, ox + 3, oy + 3, c6)
    px(img, ox + 4, oy + 3, c5)
    px(img, ox + 5, oy + 3, c1)
    px(img, ox + 6, oy + 3, c0)

    # Row 4
    px(img, ox + 0, oy + 4, c0)
    px(img, ox + 1, oy + 4, c5)
    px(img, ox + 2, oy + 4, c1)
    px(img, ox + 3, oy + 4, c1)
    px(img, ox + 4, oy + 4, c5)
    px(img, ox + 5, oy + 4, c4)
    px(img, ox + 6, oy + 4, c0)

    # Row 5
    px(img, ox + 1, oy + 5, c0)
    px(img, ox + 2, oy + 5, c4)
    px(img, ox + 3, oy + 5, c4)
    px(img, ox + 4, oy + 5, c3)
    px(img, ox + 5, oy + 5, c0)

    # Row 6
    for dx in (2, 3, 4):
        px(img, ox + dx, oy + 6, c0)


def stamp_spiral_8x7(img: Image.Image, ox: int, oy: int) -> None:
    c6 = C("cream", 6)
    c5 = C("cream", 5)
    c4 = C("cream", 4)
    c3 = C("cream", 3)
    c1 = C("cream", 1)
    c0 = C("cream", 0)

    # Row 0 (front lip from receding cylinder)
    for dx in (2, 3, 4, 5):
        px(img, ox + dx, oy + 0, c1)

    # Row 1
    px(img, ox + 1, oy + 1, c0)
    px(img, ox + 2, oy + 1, c6)
    px(img, ox + 3, oy + 1, c6)
    px(img, ox + 4, oy + 1, c5)
    px(img, ox + 5, oy + 1, c5)
    px(img, ox + 6, oy + 1, c0)

    # Row 2
    px(img, ox + 0, oy + 2, c0)
    px(img, ox + 1, oy + 2, c6)
    for dx in (2, 3, 4, 5):
        px(img, ox + dx, oy + 2, c1)
    px(img, ox + 6, oy + 2, c5)
    px(img, ox + 7, oy + 2, c0)

    # Row 3
    px(img, ox + 0, oy + 3, c0)
    px(img, ox + 1, oy + 3, c5)
    px(img, ox + 2, oy + 3, c0)
    px(img, ox + 3, oy + 3, c6)
    px(img, ox + 4, oy + 3, c6)
    px(img, ox + 5, oy + 3, c5)
    px(img, ox + 6, oy + 3, c1)
    px(img, ox + 7, oy + 3, c0)

    # Row 4
    px(img, ox + 0, oy + 4, c0)
    px(img, ox + 1, oy + 4, c5)
    for dx in (2, 3, 4):
        px(img, ox + dx, oy + 4, c1)
    px(img, ox + 5, oy + 4, c5)
    px(img, ox + 6, oy + 4, c4)
    px(img, ox + 7, oy + 4, c0)

    # Row 5
    px(img, ox + 1, oy + 5, c0)
    px(img, ox + 2, oy + 5, c4)
    px(img, ox + 3, oy + 5, c4)
    px(img, ox + 4, oy + 5, c3)
    px(img, ox + 5, oy + 5, c3)
    px(img, ox + 6, oy + 5, c0)

    # Row 6
    for dx in (2, 3, 4, 5):
        px(img, ox + dx, oy + 6, c0)


def draw_parchment_sling() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under frames and sagging sling belly
    hline(img, 1, 6, 28, C("pavement", 0))
    hline(img, 2, 5, 29, C("pavement", 0))
    hline(img, 25, 30, 28, C("pavement", 0))
    hline(img, 26, 29, 29, C("pavement", 0))

    hline(img, 7, 24, 27, C("pavement", 0))
    hline(img, 8, 23, 28, C("asphalt", 0))
    hline(img, 10, 21, 29, C("pavement", 0))
    hline(img, 13, 18, 29, C("ink", 0))
    hline(img, 13, 18, 30, C("pavement", 0))

    # 2. Low rear wooden stretcher bar peeking behind the sagging canvas
    hline(img, 5, 26, 22, C("wood", 0))
    hline(img, 5, 26, 23, C("wood", 2))
    hline(img, 5, 26, 24, C("wood", 0))

    # 3. Back pocket and inner side wings of the deep blue canvas sling
    for x in range(5, 27):
        if x in (5, 6, 25, 26):
            yb = 6
        elif x in (7, 8, 9, 22, 23, 24):
            yb = 7
        else:
            yb = 8
        px(img, x, yb, C("navy", 0))
        px(img, x, yb + 1, C("blue", 3) if x < 17 else C("navy", 3))
        for y in range(yb + 2, 19):
            if x <= 7:
                col = C("navy", 1) if y > 10 else C("blue", 1)
            elif x >= 24:
                col = C("navy", 2) if y < 14 else C("navy", 1)
            else:
                col = C("navy", 0)
            px(img, x, y, col)

    # 4. Receding 3/4 cylindrical tops of the three parchment rolls
    # Left roll cylinder (x=6..12, y=7..14)
    hline(img, 7, 11, 7, C("cream", 0))
    left_cyl = [C("cream", 0), C("cream", 4), C("cream", 6), C("cream", 5), C("cream", 4), C("cream", 3), C("cream", 1)]
    for y in range(8, 15):
        for dx, col in enumerate(left_cyl):
            px(img, 6 + dx, y, col)
    # Twine tie on left roll top
    for dx, idx in [(1, 3), (2, 5), (3, 4), (4, 3), (5, 2)]:
        px(img, 6 + dx, 10, C("cedar", idx))

    # Right roll cylinder (x=19..25, y=7..14)
    hline(img, 20, 24, 7, C("cream", 0))
    right_cyl = [C("cream", 1), C("cream", 4), C("cream", 6), C("cream", 5), C("cream", 3), C("cream", 2), C("cream", 0)]
    for y in range(8, 15):
        for dx, col in enumerate(right_cyl):
            px(img, 19 + dx, y, col)
    # Twine tie on right roll top
    for dx, idx in [(1, 3), (2, 5), (3, 4), (4, 2), (5, 1)]:
        px(img, 19 + dx, 10, C("cedar", idx))

    # Center roll cylinder sitting lower in the sag (x=12..19, y=8..16)
    hline(img, 13, 18, 8, C("cream", 0))
    center_cyl = [
        C("cream", 0), C("cream", 4), C("cream", 6), C("cream", 6),
        C("cream", 5), C("cream", 4), C("cream", 3), C("cream", 0),
    ]
    for y in range(9, 17):
        for dx, col in enumerate(center_cyl):
            px(img, 12 + dx, y, col)
    # Twine tie on center roll top
    for dx, idx in [(1, 3), (2, 5), (3, 5), (4, 4), (5, 3), (6, 2)]:
        px(img, 12 + dx, 11, C("cedar", idx))

    # 5. Deep blue sagging front canvas cradle and folded hem
    sling_bounds = {
        5: (13, 19),
        6: (15, 21),
        7: (18, 22),
        8: (19, 23),
        9: (19, 24),
        10: (19, 24),
        11: (19, 25),
        12: (20, 25),
        13: (21, 26),
        14: (21, 26),
        15: (21, 26),
        16: (21, 26),
        17: (21, 26),
        18: (21, 26),
        19: (20, 25),
        20: (19, 25),
        21: (19, 24),
        22: (19, 24),
        23: (19, 23),
        24: (18, 22),
        25: (15, 21),
        26: (13, 19),
    }
    for x, (yt, yb) in sling_bounds.items():
        for y in range(yt, yb + 1):
            if y == yb:
                col = C("navy", 0)
            elif y == yb - 1:
                col = C("navy", 1)
            elif y == yt or (x in (5, 6, 25, 26) and y == yt + 1):
                col = C("blue", 4) if x <= 17 else C("navy", 4)
            elif y == yt + 1:
                col = C("blue", 3) if x <= 17 else C("blue", 2)
            else:
                col = C("blue", 2) if x <= 15 else C("navy", 2)
            px(img, x, y, col)

    # Diagonal fabric tension creases along the sagging canvas front
    for x, y, col in [
        (6, 16, C("blue", 4)), (7, 19, C("blue", 4)), (8, 20, C("blue", 4)),
        (9, 21, C("blue", 3)), (10, 22, C("blue", 3)), (11, 23, C("blue", 3)),
        (12, 23, C("blue", 2)), (14, 22, C("blue", 4)), (15, 22, C("blue", 4)),
        (25, 16, C("navy", 4)), (24, 19, C("navy", 4)), (23, 20, C("blue", 2)),
        (22, 21, C("blue", 2)), (21, 22, C("navy", 3)), (20, 23, C("navy", 2)),
    ]:
        px(img, x, y, col)

    # 6. Broad cream spirals of the three parchment rolls at the open front
    stamp_spiral_7x7(img, 6, 13, shade_shift=0)
    stamp_spiral_7x7(img, 19, 13, shade_shift=1)
    stamp_spiral_8x7(img, 12, 15)

    # 7. Two low wooden end frames (3/4 top rails + front posts + flared feet)
    # Left end frame (x=1..4, foot x=1..5)
    hline(img, 2, 3, 5, C("wood", 0))
    px(img, 1, 6, C("wood", 0))
    px(img, 2, 6, C("wood", 6))
    px(img, 3, 6, C("wood", 5))
    px(img, 4, 6, C("wood", 0))
    for y in range(7, 13):
        px(img, 1, y, C("wood", 0))
        px(img, 2, y, C("wood", 6))
        px(img, 3, y, C("wood", 5))
        px(img, 4, y, C("wood", 1))
    # Brass canvas-fastening pins on left rail
    px(img, 3, 8, C("yellow", 4))
    px(img, 3, 11, C("yellow", 4))

    # Front post bevel cap
    px(img, 1, 13, C("wood", 0))
    px(img, 2, 13, C("wood", 6))
    px(img, 3, 13, C("wood", 6))
    px(img, 4, 13, C("wood", 0))
    # Front upright post
    for y in range(14, 26):
        px(img, 1, y, C("wood", 0))
        px(img, 2, y, C("wood", 5) if y < 20 else C("wood", 4))
        px(img, 3, y, C("wood", 4) if y in (16, 17) else C("wood", 3))
        px(img, 4, y, C("wood", 0))
    # Left sleigh foot
    px(img, 1, 26, C("wood", 0))
    px(img, 2, 26, C("wood", 5))
    px(img, 3, 26, C("wood", 5))
    px(img, 4, 26, C("wood", 4))
    px(img, 5, 26, C("wood", 0))
    px(img, 1, 27, C("wood", 0))
    px(img, 2, 27, C("wood", 4))
    px(img, 3, 27, C("wood", 3))
    px(img, 4, 27, C("wood", 3))
    px(img, 5, 27, C("wood", 0))
    hline(img, 1, 5, 28, C("wood", 0))

    # Right end frame (x=27..30, foot x=26..30)
    hline(img, 28, 29, 5, C("wood", 0))
    px(img, 27, 6, C("wood", 0))
    px(img, 28, 6, C("wood", 5))
    px(img, 29, 6, C("wood", 4))
    px(img, 30, 6, C("wood", 0))
    for y in range(7, 13):
        px(img, 27, y, C("wood", 1))
        px(img, 28, y, C("wood", 5))
        px(img, 29, y, C("wood", 4))
        px(img, 30, y, C("wood", 0))
    # Brass canvas-fastening pins on right rail
    px(img, 28, 8, C("yellow", 3))
    px(img, 28, 11, C("yellow", 3))

    # Front post bevel cap
    px(img, 27, 13, C("wood", 0))
    px(img, 28, 13, C("wood", 5))
    px(img, 29, 13, C("wood", 4))
    px(img, 30, 13, C("wood", 0))
    # Front upright post
    for y in range(14, 26):
        px(img, 27, y, C("wood", 0))
        px(img, 28, y, C("wood", 4) if y < 20 else C("wood", 3))
        px(img, 29, y, C("wood", 3) if y in (16, 17) else C("wood", 2))
        px(img, 30, y, C("wood", 0))
    # Right sleigh foot
    px(img, 26, 26, C("wood", 0))
    px(img, 27, 26, C("wood", 4))
    px(img, 28, 26, C("wood", 3))
    px(img, 29, 26, C("wood", 3))
    px(img, 30, 26, C("wood", 0))
    px(img, 26, 27, C("wood", 0))
    px(img, 27, 27, C("wood", 3))
    px(img, 28, 27, C("wood", 3))
    px(img, 29, 27, C("wood", 2))
    px(img, 30, 27, C("wood", 0))
    hline(img, 26, 30, 28, C("wood", 0))

    return img


def draw_tasseled_book_bin() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft hexagonal contact shadow underneath
    for dx, x in enumerate([4, 5, 6, 7, 8]):
        yb = 23 + dx
        px(img, x, yb + 1, C("pavement", 0))
    for dx, x in enumerate([27, 26, 25, 24, 23]):
        yb = 23 + dx
        px(img, x, yb + 1, C("asphalt", 0))
        px(img, x + 1, yb + 1, C("pavement", 0))
        px(img, x, yb + 2, C("pavement", 0))
    hline(img, 9, 22, 29, C("asphalt", 0))
    hline(img, 10, 23, 30, C("pavement", 0))

    # 2. Hexagonal top rim (back + angled back sides) and shadowed bin cavity
    for y in range(7, 19):
        for x in range(5, 27):
            if (x - 9) + (y - 6) >= 0 and (22 - x) + (y - 6) >= 0:
                px(img, x, y, C("darkwood", 0) if y < 14 else C("wood", 1))

    # Back flat rim (x=9..22, y=5..7)
    hline(img, 9, 22, 5, C("wood", 0))
    hline(img, 9, 15, 6, C("cedar", 5))
    hline(img, 16, 22, 6, C("cedar", 4))
    hline(img, 9, 22, 7, C("wood", 1))

    # Back-left diagonal rim (x=8..4, y=6..10)
    for i in range(5):
        x = 8 - i
        y = 6 + i
        px(img, x, y - 1, C("wood", 0))
        px(img, x - 1, y, C("wood", 0))
        px(img, x, y, C("cedar", 6))
        px(img, x + 1, y, C("cedar", 5))
        px(img, x + 1, y + 1, C("wood", 1))

    # Back-right diagonal rim (x=23..27, y=6..10)
    for i in range(5):
        x = 23 + i
        y = 6 + i
        px(img, x, y - 1, C("wood", 0))
        px(img, x + 1, y, C("wood", 0))
        px(img, x, y, C("cedar", 3))
        px(img, x - 1, y, C("cedar", 4))
        px(img, x - 1, y + 1, C("wood", 1))

    # 3. Three upright leather volumes standing inside the cavity (3/4 top + spines)
    # Left leather volume: warm russet saddle leather (x=8..12, y=5..17)
    hline(img, 8, 12, 5, C("floorwood", 0))
    for y in (6, 7):
        px(img, 8, y, C("floorwood", 0))
        px(img, 9, y, C("white", 6))
        px(img, 10, y, C("white", 5))
        px(img, 11, y, C("cream", 5))
        px(img, 12, y, C("floorwood", 1))
    px(img, 8, 8, C("floorwood", 1))
    px(img, 9, 8, C("floorwood", 5))
    px(img, 10, 8, C("floorwood", 4))
    px(img, 11, 8, C("floorwood", 4))
    px(img, 12, 8, C("floorwood", 1))
    for y in range(9, 18):
        px(img, 8, y, C("floorwood", 0))
        px(img, 9, y, C("floorwood", 5))
        px(img, 10, y, C("floorwood", 4))
        px(img, 11, y, C("floorwood", 3))
        px(img, 12, y, C("floorwood", 0))
    for ry in (11, 15):
        px(img, 9, ry, C("yellow", 5))
        px(img, 10, ry, C("yellow", 4))
        px(img, 11, ry, C("yellow", 2))

    # Right leather volume: chestnut burgundy leather (x=19..23, y=6..17)
    hline(img, 19, 23, 6, C("brick", 0))
    for y in (7, 8):
        px(img, 19, y, C("brick", 1))
        px(img, 20, y, C("white", 5))
        px(img, 21, y, C("cream", 5))
        px(img, 22, y, C("cream", 4))
        px(img, 23, y, C("brick", 0))
    px(img, 19, 9, C("brick", 1))
    px(img, 20, 9, C("brick", 5))
    px(img, 21, 9, C("brick", 4))
    px(img, 22, 9, C("brick", 3))
    px(img, 23, 9, C("brick", 0))
    for y in range(10, 18):
        px(img, 19, y, C("brick", 0))
        px(img, 20, y, C("brick", 5))
        px(img, 21, y, C("brick", 4))
        px(img, 22, y, C("brick", 2))
        px(img, 23, y, C("brick", 0))
    for ry in (12, 15):
        px(img, 20, ry, C("yellow", 4))
        px(img, 21, ry, C("yellow", 3))
        px(img, 22, ry, C("yellow", 2))

    # Center tallest leather volume: dark walnut espresso leather (x=13..18, y=4..17)
    hline(img, 13, 18, 4, C("darkwood", 0))
    for y in (5, 6, 7):
        px(img, 13, y, C("darkwood", 0) if y == 5 else C("darkwood", 2))
        px(img, 14, y, C("white", 6) if y < 7 else C("cream", 5))
        px(img, 15, y, C("white", 6) if y < 7 else C("cream", 5))
        px(img, 16, y, C("white", 4) if y < 7 else C("cream", 4))
        px(img, 17, y, C("cream", 5) if y < 7 else C("cream", 4))
        px(img, 18, y, C("darkwood", 0))
    px(img, 13, 8, C("darkwood", 1))
    px(img, 14, 8, C("wood", 5))
    px(img, 15, 8, C("darkwood", 5))
    px(img, 16, 8, C("darkwood", 4))
    px(img, 17, 8, C("darkwood", 3))
    px(img, 18, 8, C("darkwood", 0))
    for y in range(9, 18):
        px(img, 13, y, C("darkwood", 0))
        px(img, 14, y, C("darkwood", 5))
        px(img, 15, y, C("darkwood", 4))
        px(img, 16, y, C("darkwood", 3))
        px(img, 17, y, C("darkwood", 2))
        px(img, 18, y, C("darkwood", 0))
    for ry in (10, 13, 16):
        px(img, 14, ry, C("yellow", 5))
        px(img, 15, ry, C("yellow", 4))
        px(img, 16, ry, C("yellow", 3))
        px(img, 17, ry, C("yellow", 1))

    # 4. Hexagonal front walls: left-angled facet, low-cut pale front panel, right-angled facet
    # Left outer post (x=3..4)
    vline(img, 3, 10, 23, C("wood", 0))
    px(img, 4, 10, C("cedar", 6))
    vline(img, 4, 11, 22, C("wood", 5))
    px(img, 4, 23, C("wood", 0))

    # Front-left angled facet (x=5..7)
    for dx, x in enumerate([5, 6, 7]):
        yt = 12 + dx
        yb = 24 + dx
        px(img, x, yt - 1, C("wood", 0))
        px(img, x, yt, C("cedar", 6))
        px(img, x, yt + 1, C("wood", 2))
        for y in range(yt + 2, yb - 1):
            col = C("cream", 6) if x < 7 else C("cream", 5)
            if y == yb - 2:
                col = C("cream", 4)
            px(img, x, y, col)
        px(img, x, yb - 1, C("wood", 4))
        px(img, x, yb, C("wood", 0))

    # Front-left corner post (x=8..9)
    px(img, 8, 14, C("wood", 0))
    px(img, 8, 15, C("cedar", 5))
    vline(img, 8, 16, 26, C("wood", 4))
    px(img, 8, 27, C("wood", 0))

    px(img, 9, 15, C("wood", 0))
    vline(img, 9, 16, 27, C("wood", 2))
    px(img, 9, 28, C("wood", 0))

    # Right outer post (x=27..28)
    vline(img, 28, 10, 23, C("wood", 0))
    px(img, 27, 10, C("cedar", 3))
    vline(img, 27, 11, 22, C("wood", 2))
    px(img, 27, 23, C("wood", 0))

    # Front-right angled facet (x=24..26)
    for dx, x in enumerate([26, 25, 24]):
        yt = 12 + dx
        yb = 24 + dx
        px(img, x, yt - 1, C("wood", 0))
        px(img, x, yt, C("cedar", 4))
        px(img, x, yt + 1, C("wood", 1))
        for y in range(yt + 2, yb - 1):
            col = C("cream", 3) if x < 26 else C("cream", 2)
            if y == yb - 2:
                col = C("cream", 2)
            px(img, x, y, col)
        px(img, x, yb - 1, C("wood", 2))
        px(img, x, yb, C("wood", 0))

    # Front-right corner post (x=22..23)
    px(img, 23, 14, C("wood", 0))
    px(img, 23, 15, C("cedar", 4))
    vline(img, 23, 16, 26, C("wood", 3))
    px(img, 23, 27, C("wood", 0))

    px(img, 22, 15, C("wood", 0))
    vline(img, 22, 16, 27, C("wood", 1))
    px(img, 22, 28, C("wood", 0))

    # Center low-cut cutout sill & pale front panel (x=10..21, y=16..28)
    px(img, 10, 16, C("wood", 0))
    px(img, 10, 17, C("cedar", 5))
    px(img, 21, 16, C("wood", 0))
    px(img, 21, 17, C("cedar", 3))

    hline(img, 11, 20, 17, C("wood", 0))
    hline(img, 10, 16, 18, C("cedar", 5))
    hline(img, 17, 21, 18, C("cedar", 4))

    # Pale front panel (x=10..21, y=19..26)
    hline(img, 10, 21, 19, C("cream", 3))
    for y in range(20, 26):
        for x in range(10, 22):
            if x == 10 and y == 20:
                col = C("cream", 6)
            elif x == 21:
                col = C("cream", 3)
            elif x <= 15:
                col = C("cream", 5)
            else:
                col = C("cream", 4)
            px(img, x, y, col)
    hline(img, 10, 21, 26, C("cream", 3))

    # Base molding (y=27..28)
    hline(img, 10, 16, 27, C("wood", 4))
    hline(img, 17, 21, 27, C("wood", 3))
    hline(img, 9, 22, 28, C("wood", 0))

    # 5. Single thick red tassel falling over the pale front panel
    # Drop shadow cast onto the pale front panel
    for sy in range(21, 26):
        px(img, 19, sy, C("cream", 2))
    hline(img, 14, 18, 26, C("cream", 2))

    # Cord drape & gold cinch collar
    px(img, 15, 17, C("red", 4))
    px(img, 16, 17, C("red", 2))

    px(img, 14, 18, C("red", 0))
    px(img, 15, 18, C("red", 5))
    px(img, 16, 18, C("red", 3))
    px(img, 17, 18, C("red", 0))

    px(img, 14, 19, C("yellow", 0))
    px(img, 15, 19, C("yellow", 5))
    px(img, 16, 19, C("yellow", 3))
    px(img, 17, 19, C("yellow", 0))

    # Plump flared red silk tassel body (x=13..18, y=20..24)
    tassel_rows = [
        (20, [C("red", 0), C("red", 5), C("red", 4), C("red", 3), C("red", 2), C("red", 0)]),
        (21, [C("red", 0), C("red", 5), C("red", 4), C("red", 2), C("red", 3), C("red", 0)]),
        (22, [C("red", 0), C("red", 5), C("red", 3), C("red", 2), C("red", 1), C("red", 0)]),
        (23, [C("red", 0), C("red", 4), C("red", 3), C("red", 2), C("red", 1), C("red", 0)]),
        (24, [C("red", 0), C("red", 4), C("red", 2), C("red", 3), C("red", 1), C("red", 0)]),
    ]
    for y, cols in tassel_rows:
        for dx, col in enumerate(cols):
            px(img, 13 + dx, y, col)

    # Tassel fringe tips at y=25
    for dx, col in enumerate([C("red", 0), C("red", 3), C("red", 0), C("red", 2), C("red", 0), C("red", 0)]):
        px(img, 13 + dx, 25, col)

    return img


def draw_hourglass_desk_lamp() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft floor contact shadow under the low square table
    frect(img, 6, 28, 26, 29, C("pavement", 0))
    hline(img, 4, 8, 29, C("asphalt", 0))
    hline(img, 5, 8, 30, C("pavement", 0))
    hline(img, 23, 28, 29, C("asphalt", 0))
    hline(img, 24, 27, 30, C("pavement", 0))
    hline(img, 8, 11, 28, C("asphalt", 0))
    hline(img, 20, 23, 28, C("asphalt", 0))

    # 2. Low square book table: back legs, front legs, dark wooden apron, 3/4 tabletop
    # Recessed back legs peeking below the apron
    for bx, col in [(8, C("darkwood", 0)), (9, C("darkwood", 2)), (10, C("darkwood", 0)),
                    (21, C("darkwood", 0)), (22, C("darkwood", 1)), (23, C("darkwood", 0))]:
        px(img, bx, 26, col)
        px(img, bx, 27, C("darkwood", 0))

    # Front-left square leg (x=4..7, y=22..29)
    vline(img, 4, 22, 29, C("darkwood", 0))
    vline(img, 5, 23, 28, C("darkwood", 4))
    px(img, 5, 22, C("darkwood", 2))
    vline(img, 6, 23, 28, C("darkwood", 3))
    px(img, 6, 22, C("darkwood", 1))
    vline(img, 7, 22, 24, C("darkwood", 1))
    vline(img, 7, 25, 29, C("darkwood", 0))
    hline(img, 4, 7, 29, C("darkwood", 0))

    # Front-right square leg (x=24..27, y=22..29)
    vline(img, 24, 22, 24, C("darkwood", 1))
    vline(img, 24, 25, 29, C("darkwood", 0))
    vline(img, 25, 23, 28, C("darkwood", 3))
    px(img, 25, 22, C("darkwood", 1))
    vline(img, 26, 23, 28, C("darkwood", 2))
    px(img, 26, 22, C("darkwood", 1))
    vline(img, 27, 22, 29, C("darkwood", 0))
    hline(img, 24, 27, 29, C("darkwood", 0))

    # Dark wooden apron (x=8..23, y=22..25)
    hline(img, 8, 23, 22, C("darkwood", 1))
    hline(img, 8, 12, 23, C("darkwood", 4))
    hline(img, 13, 18, 23, C("darkwood", 5))
    hline(img, 19, 23, 23, C("darkwood", 3))
    hline(img, 8, 17, 24, C("darkwood", 3))
    hline(img, 18, 23, 24, C("darkwood", 2))
    px(img, 9, 23, C("darkwood", 2))
    px(img, 22, 23, C("darkwood", 1))
    hline(img, 8, 23, 25, C("darkwood", 0))

    # Square 3/4 tabletop (x=3..28, y=14..21)
    hline(img, 4, 27, 14, C("wood", 0))
    vline(img, 3, 15, 21, C("wood", 0))
    vline(img, 28, 15, 21, C("wood", 0))

    for y in range(15, 21):
        for x in range(4, 28):
            dist = math.hypot((x - 15.5) * 0.75, (y - 17.5) * 1.3)
            if dist < 4.2:
                col = C("cedar", 6)
            elif dist < 5.6:
                col = C("floorwood", 5)
            elif dist < 7.2:
                col = C("cedar", 5)
            else:
                if x == 4 or (y == 15 and x < 14):
                    col = C("wood", 6)
                elif x >= 25:
                    col = C("wood", 3)
                elif x in (5, 26) or y in (16, 19):
                    col = C("wood", 4)
                else:
                    col = C("wood", 5)
            px(img, x, y, col)

    # Tabletop front edge bevel (y=21)
    hline(img, 4, 9, 21, C("wood", 5))
    hline(img, 10, 21, 21, C("cedar", 5))
    hline(img, 22, 27, 21, C("wood", 3))
    px(img, 3, 21, C("darkwood", 0))
    px(img, 28, 21, C("darkwood", 0))

    # 3. Hourglass-shaped amber lantern standing centered on the tabletop
    # Subtle contact shadow around the brass base on the tabletop
    px(img, 22, 18, C("wood", 2))
    px(img, 21, 19, C("wood", 2))

    # Circular 3/4 brass base (y=17..19)
    base_y17 = [
        C("yellow", 0), C("yellow", 5), C("yellow", 5), C("yellow", 4),
        C("yellow", 4), C("yellow", 4), C("yellow", 3), C("yellow", 3),
        C("yellow", 3), C("yellow", 2), C("yellow", 2), C("yellow", 1),
        C("yellow", 1), C("yellow", 0),
    ]
    for dx, col in enumerate(base_y17):
        px(img, 9 + dx, 17, col)

    base_y18 = [
        C("yellow", 0), C("yellow", 4), C("yellow", 4), C("yellow", 3),
        C("yellow", 3), C("yellow", 3), C("yellow", 2), C("yellow", 2),
        C("yellow", 2), C("yellow", 1), C("yellow", 1), C("yellow", 0),
    ]
    for dx, col in enumerate(base_y18):
        px(img, 10 + dx, 18, col)
    hline(img, 11, 20, 19, C("yellow", 0))

    # Lower glowing amber chamber (y=12..16, flaring from 8px out to 12px)
    lower_rows = [
        (12, 12, [C("orange", 0), C("orange", 4), C("orange", 5), C("yellow", 5), C("orange", 5), C("orange", 4), C("orange", 2), C("orange", 0)]),
        (13, 11, [C("orange", 0), C("white", 6), C("orange", 5), C("yellow", 5), C("yellow", 5), C("yellow", 5), C("orange", 4), C("orange", 4), C("orange", 2), C("orange", 0)]),
        (14, 10, [C("orange", 0), C("orange", 4), C("orange", 5), C("yellow", 5), C("cream", 6), C("cream", 6), C("cream", 6), C("yellow", 5), C("orange", 4), C("orange", 3), C("orange", 2), C("orange", 0)]),
        (15, 10, [C("orange", 0), C("orange", 3), C("orange", 5), C("yellow", 5), C("cream", 6), C("cream", 6), C("yellow", 5), C("yellow", 4), C("orange", 4), C("orange", 3), C("orange", 1), C("orange", 0)]),
        (16, 10, [C("orange", 0), C("orange", 2), C("orange", 4), C("orange", 5), C("orange", 5), C("orange", 5), C("orange", 4), C("orange", 3), C("orange", 3), C("orange", 2), C("orange", 1), C("orange", 0)]),
    ]
    for y, x0, cols in lower_rows:
        for dx, col in enumerate(cols):
            px(img, x0 + dx, y, col)

    # Narrow brass waist pinching the center (y=10..11, x=13..18, 6px wide)
    for dx, col in enumerate([C("yellow", 0), C("yellow", 5), C("yellow", 4), C("yellow", 3), C("yellow", 2), C("yellow", 0)]):
        px(img, 13 + dx, 10, col)
    for dx, col in enumerate([C("yellow", 0), C("yellow", 4), C("yellow", 3), C("yellow", 2), C("yellow", 1), C("yellow", 0)]):
        px(img, 13 + dx, 11, col)

    # Upper glowing amber chamber (y=6..9, tapering from 12px down to 8px)
    upper_rows = [
        (6, 10, [C("orange", 0), C("white", 6), C("orange", 4), C("orange", 5), C("yellow", 5), C("yellow", 5), C("yellow", 5), C("orange", 4), C("orange", 4), C("orange", 3), C("orange", 1), C("orange", 0)]),
        (7, 10, [C("orange", 0), C("orange", 4), C("orange", 5), C("yellow", 5), C("cream", 6), C("cream", 6), C("cream", 6), C("yellow", 5), C("orange", 4), C("orange", 3), C("orange", 2), C("orange", 0)]),
        (8, 11, [C("orange", 0), C("orange", 4), C("yellow", 5), C("cream", 6), C("cream", 6), C("yellow", 5), C("orange", 5), C("orange", 3), C("orange", 2), C("orange", 0)]),
        (9, 12, [C("orange", 0), C("orange", 4), C("orange", 5), C("yellow", 5), C("orange", 5), C("orange", 3), C("orange", 2), C("orange", 0)]),
    ]
    for y, x0, cols in upper_rows:
        for dx, col in enumerate(cols):
            px(img, x0 + dx, y, col)

    # 3/4 top brass cap and finial ring (y=1..5)
    hline(img, 15, 16, 1, C("yellow", 0))
    for dx, col in enumerate([C("yellow", 0), C("yellow", 5), C("yellow", 3), C("yellow", 0)]):
        px(img, 14 + dx, 2, col)

    cap_y3 = [
        C("yellow", 0), C("yellow", 0), C("yellow", 0), C("yellow", 5),
        C("yellow", 4), C("yellow", 3), C("yellow", 2), C("yellow", 0),
        C("yellow", 0), C("yellow", 0),
    ]
    for dx, col in enumerate(cap_y3):
        px(img, 11 + dx, 3, col)

    cap_y4 = [
        C("yellow", 0), C("yellow", 5), C("yellow", 5), C("yellow", 5),
        C("yellow", 4), C("yellow", 4), C("yellow", 4), C("yellow", 3),
        C("yellow", 3), C("yellow", 2), C("yellow", 2), C("yellow", 0),
    ]
    for dx, col in enumerate(cap_y4):
        px(img, 10 + dx, 4, col)

    cap_y5 = [
        C("yellow", 0), C("yellow", 4), C("yellow", 4), C("yellow", 3),
        C("yellow", 3), C("yellow", 3), C("yellow", 3), C("yellow", 2),
        C("yellow", 2), C("yellow", 2), C("yellow", 1), C("yellow", 1),
        C("yellow", 1), C("yellow", 0),
    ]
    for dx, col in enumerate(cap_y5):
        px(img, 9 + dx, 5, col)

    return img


def validate_sprite(sprite_id: str, img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-parchment-sling", draw_parchment_sling(), (32, 32)),
        ("fa-library-tasseled-book-bin", draw_tasseled_book_bin(), (32, 32)),
        ("fa-library-hourglass-desk-lamp", draw_hourglass_desk_lamp(), (32, 32)),
    ]

    for sprite_id, img, size in sprites:
        validate_sprite(sprite_id, img, size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()