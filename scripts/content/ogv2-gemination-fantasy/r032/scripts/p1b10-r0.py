import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgba(hex_code, alpha=255):
    h = hex_code.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


RGBA_RAMPS = {
    ramp: [hex_to_rgba(c, 255) for c in colors]
    for ramp, colors in PALETTE.items()
}

VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for colors in RGBA_RAMPS.values()
    for rgba in colors
}


def C(ramp, idx):
    return RGBA_RAMPS[ramp][idx]


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def stamp_grid(img, x0, y0, rows, cmap):
    for dy, row in enumerate(rows):
        tokens = row.split()
        for dx, tok in enumerate(tokens):
            if tok != ".":
                px(img, x0 + dx, y0 + dy, cmap[tok])


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_ribbon_loaf():
    """fa-market-ribbon-loaf: 32x16 px.
    Long glossy 3-strand braided loaf on a flour-dusted wooden board.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under the board and paddle handle
    hline(img, 3, 25, 15, C("pavement", 0))
    px(img, 2, 15, C("pavement", 1))
    px(img, 26, 15, C("pavement", 1))
    px(img, 26, 14, C("pavement", 0))
    hline(img, 27, 29, 12, C("pavement", 0))
    px(img, 30, 11, C("pavement", 1))

    # 2. Flour-dusted wooden serving board in 3/4 top-down perspective
    # Board top plane (y = 6..12) + front thickness face (y = 13)
    draw.rectangle([2, 6, 25, 12], fill=C("cedar", 4))
    draw.rectangle([2, 6, 15, 8], fill=C("cedar", 5))
    hline(img, 3, 18, 12, C("cedar", 5))  # bright front-top bevel edge

    # Wood grain streaks on board top
    hline(img, 2, 5, 9, C("cedar", 3))
    hline(img, 22, 25, 8, C("cedar", 3))
    hline(img, 19, 24, 11, C("cedar", 3))

    # Board front vertical thickness (y = 13)
    hline(img, 2, 15, 13, C("cedar", 2))
    hline(img, 16, 25, 13, C("cedar", 1))

    # Board outlines (rounded corners)
    hline(img, 2, 25, 5, C("cedar", 0))
    vline(img, 1, 6, 13, C("cedar", 0))
    vline(img, 26, 6, 7, C("wood", 0))
    vline(img, 26, 12, 13, C("wood", 0))
    hline(img, 2, 25, 14, C("wood", 0))

    # Right paddle handle (x = 26..30, y = 8..11)
    hline(img, 27, 29, 8, C("cedar", 0))
    hline(img, 26, 29, 9, C("cedar", 5))
    px(img, 28, 9, C("wood", 0))  # hanging hole in handle
    hline(img, 26, 29, 10, C("cedar", 2))
    hline(img, 27, 29, 11, C("wood", 0))
    vline(img, 30, 9, 10, C("wood", 0))

    # Cast shadow of loaf onto board (bottom-right bias)
    hline(img, 5, 24, 11, C("cedar", 2))
    hline(img, 8, 23, 10, C("cedar", 1))
    vline(img, 25, 8, 10, C("cedar", 2))

    # Flour dusting clusters and speckles on board top
    flour_pts = [
        (2, 8, C("white", 5)),
        (2, 9, C("white", 6)),
        (3, 9, C("cream", 5)),
        (3, 10, C("white", 6)),
        (2, 11, C("white", 4)),
        (4, 11, C("white", 5)),
        (5, 12, C("white", 6)),
        (9, 11, C("white", 6)),   # peeking inside bottom notch 1
        (9, 12, C("cream", 5)),
        (14, 11, C("white", 5)),  # peeking inside bottom notch 2
        (15, 12, C("white", 6)),
        (19, 11, C("white", 6)),  # peeking inside bottom notch 3
        (20, 12, C("cream", 5)),
        (24, 7, C("white", 5)),
        (25, 7, C("white", 6)),
        (25, 9, C("white", 5)),
        (24, 10, C("white", 6)),
        (25, 10, C("white", 6)),
        (24, 11, C("cream", 5)),
        (23, 12, C("white", 5)),
        (27, 9, C("white", 6)),
    ]
    for fx, fy, fc in flour_pts:
        px(img, fx, fy, fc)

    # 3. Glossy 3-strand braided ribbon loaf (x = 3..25, y = 1..11)
    # Four braided lobes with three 2px-deep V-notches along BOTH golden edges
    # and three interlocking braided strand tiers across the 3/4 top & front faces.
    loaf_cmap = {
        "0": C("orange", 0),
        "1": C("orange", 1),
        "2": C("orange", 2),
        "3": C("orange", 3),
        "4": C("orange", 4),
        "5": C("orange", 5),
        "g": C("cream", 6),
    }
    loaf_rows = [
        ". . . 1 1 . . . 1 1 . . . 1 1 . . . 1 1 . . .",
        ". . 1 5 4 1 . 1 5 4 1 . 1 5 4 1 . 1 5 4 0 . .",
        ". 1 4 g 5 3 0 4 g 5 3 0 4 g 5 3 0 4 g 5 3 0 .",
        "1 4 5 4 3 2 1 5 4 3 2 1 5 4 3 2 1 5 4 3 2 2 0",
        "1 5 3 2 1 4 5 3 2 1 4 5 3 2 1 4 5 3 2 1 4 3 0",
        "1 4 2 1 4 5 g 4 1 4 5 g 4 1 4 5 g 4 1 4 5 2 0",
        "0 3 1 5 4 2 3 1 5 4 2 3 1 5 4 2 3 1 5 4 2 1 0",
        ". 0 3 5 4 3 1 3 5 4 3 1 3 5 4 3 1 3 5 4 2 0 .",
        ". . 0 3 2 1 0 2 4 3 2 0 2 4 3 2 0 2 3 2 1 0 .",
        ". . 0 2 1 0 . 0 2 1 0 . 0 2 1 0 . 0 2 1 0 . .",
        ". . . 0 0 . . . 0 0 . . . 0 0 . . . 0 0 . . .",
    ]
    stamp_grid(img, 3, 1, loaf_rows, loaf_cmap)

    return img


def draw_parchment_cones():
    """fa-market-parchment-cones: 32x32 px.
    Three broad brown paper cones nest point-down in a squat red holder,
    open mouths stepping outward and a single yellow tulip rising from the middle.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the squat red holder
    hline(img, 8, 23, 28, C("pavement", 0))
    hline(img, 6, 25, 29, C("pavement", 1))
    hline(img, 8, 23, 29, C("pavement", 0))
    hline(img, 9, 22, 30, C("pavement", 1))
    hline(img, 11, 20, 30, C("pavement", 0))

    # 2. Back rim and dark hollow cavity of squat red holder (y = 17..20)
    hline(img, 9, 22, 17, C("red", 0))
    hline(img, 7, 8, 18, C("red", 0))
    hline(img, 23, 24, 18, C("red", 0))
    hline(img, 9, 15, 18, C("red", 3))
    hline(img, 16, 22, 18, C("red", 2))
    px(img, 6, 19, C("red", 0))
    px(img, 25, 19, C("red", 0))
    hline(img, 7, 8, 19, C("red", 4))
    hline(img, 9, 22, 19, C("red", 0))
    hline(img, 23, 24, 19, C("red", 2))
    px(img, 6, 20, C("red", 0))
    px(img, 25, 20, C("red", 0))
    hline(img, 7, 24, 20, C("red", 1))

    paper_cmap = {
        "0": C("cedar", 0),
        "1": C("cedar", 1),
        "2": C("cedar", 2),
        "3": C("cedar", 3),
        "4": C("cedar", 4),
        "5": C("cedar", 5),
        "6": C("cedar", 6),
    }

    # 3. Left outward-stepping broad brown paper cone (point-down into holder)
    left_spans = {
        15: (4, 13),
        16: (5, 13),
        17: (6, 13),
        18: (7, 13),
        19: (8, 13),
        20: (9, 13),
        21: (10, 13),
    }
    for y, (xl, xr) in left_spans.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                c = C("cedar", 0)
            elif x == xl + 1:
                c = C("cedar", 5)
            elif x <= xl + 3:
                c = C("cedar", 4)
            elif x <= xr - 2:
                c = C("cedar", 3)
            else:
                c = C("cedar", 2)
            px(img, x, y, c)
    # Rolled paper overlap seam across left cone
    for step, y in enumerate(range(16, 21)):
        sx = 7 + (step // 2)
        px(img, sx, y, C("cedar", 2))
        px(img, sx + 1, y, C("cedar", 5))

    left_mouth_rows = [
        ". 0 0 . . . . . . . .",
        "0 6 5 0 0 0 0 0 0 0 .",
        "0 6 1 1 2 2 3 3 4 5 0",
        "0 5 1 1 1 2 2 3 3 5 0",
        "0 5 6 1 1 2 2 3 5 4 0",
        ". 0 5 6 6 5 5 5 4 3 0",
        ". . 0 4 2 2 2 2 3 3 0",
    ]
    stamp_grid(img, 2, 9, left_mouth_rows, paper_cmap)

    # 4. Right outward-stepping broad brown paper cone (point-down into holder)
    right_spans = {
        15: (18, 27),
        16: (18, 26),
        17: (18, 25),
        18: (18, 24),
        19: (18, 23),
        20: (18, 22),
        21: (18, 21),
    }
    for y, (xl, xr) in right_spans.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                c = C("cedar", 0)
            elif x == xl + 1:
                c = C("cedar", 4)
            elif x <= (xl + xr) // 2:
                c = C("cedar", 3)
            elif x < xr - 1:
                c = C("cedar", 2)
            else:
                c = C("cedar", 1)
            px(img, x, y, c)
    # Rolled paper overlap seam across right cone
    for step, y in enumerate(range(16, 21)):
        sx = 23 - (step // 2)
        px(img, sx, y, C("cedar", 4))
        px(img, sx + 1, y, C("cedar", 1))

    right_mouth_rows = [
        ". . . . . . . . 0 0 .",
        ". 0 0 0 0 0 0 0 5 4 0",
        "0 6 4 1 1 2 2 3 3 4 0",
        "0 5 1 1 1 2 2 3 3 4 0",
        "0 5 5 1 1 2 2 3 4 3 0",
        "0 4 5 6 5 5 5 4 4 0 .",
        "0 4 4 2 2 2 1 2 0 . .",
    ]
    stamp_grid(img, 19, 9, right_mouth_rows, paper_cmap)

    # 5. Middle nested brown paper cone (back rim & hollow drawn before tulip)
    mid_mouth_back = [
        ". . 0 0 0 0 0 0 0 0 . .",
        ". 0 6 5 2 2 2 3 3 5 0 .",
        "0 6 1 1 1 2 2 2 3 3 4 0",
        "0 5 1 1 1 1 2 2 3 3 4 0",
        "0 5 6 1 1 1 2 2 3 5 4 0",
    ]
    stamp_grid(img, 10, 7, mid_mouth_back, paper_cmap)

    # 6. Single yellow tulip rising from inside the middle cone
    # Stem and clasping tulip leaf emerging from hollow (y = 7..11)
    vline(img, 15, 7, 11, C("foliage", 4))
    vline(img, 16, 7, 11, C("foliage", 2))
    px(img, 14, 7, C("foliage", 0))
    px(img, 17, 7, C("foliage", 0))

    # Slender curving green leaf on left of stem
    px(img, 13, 7, C("foliage", 5))
    px(img, 12, 7, C("foliage", 0))
    vline(img, 12, 8, 10, C("foliage", 0))
    vline(img, 13, 8, 10, C("foliage", 4))
    vline(img, 14, 8, 11, C("foliage", 3))
    px(img, 13, 11, C("foliage", 3))

    # Yellow tulip cup (x = 12..19, y = 1..6)
    tulip_cmap = {
        "0": C("yellow", 0),
        "1": C("yellow", 1),
        "2": C("yellow", 2),
        "3": C("yellow", 3),
        "4": C("yellow", 4),
        "5": C("yellow", 5),
    }
    tulip_rows = [
        ". 0 . 0 0 . 0 .",
        "0 5 0 5 4 0 4 0",
        "0 5 5 4 4 3 3 0",
        "0 4 5 4 3 3 2 0",
        ". 0 4 3 3 2 0 .",
        ". . 0 2 1 0 . .",
    ]
    stamp_grid(img, 12, 1, tulip_rows, tulip_cmap)

    # 7. Front rolled parchment lip & tapering conical body of middle cone
    # Passes cleanly in front of the tulip stem base at y = 12
    mid_front_lip = [
        ". 0 6 6 6 5 5 5 4 4 0 .",
        ". 0 4 2 2 2 2 3 3 2 0 .",
    ]
    stamp_grid(img, 10, 12, mid_front_lip, paper_cmap)

    mid_spans = {
        14: (12, 19),
        15: (12, 19),
        16: (13, 18),
        17: (13, 18),
        18: (13, 18),
        19: (14, 17),
        20: (14, 17),
        21: (14, 17),
    }
    for y, (xl, xr) in mid_spans.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                c = C("cedar", 0)
            elif x == xl + 1:
                c = C("cedar", 5)
            elif x <= (xl + xr) // 2:
                c = C("cedar", 4)
            elif x < xr - 1:
                c = C("cedar", 3)
            else:
                c = C("cedar", 2)
            px(img, x, y, c)
    # Wrapped diagonal seam across front of middle cone
    for step, y in enumerate(range(14, 20)):
        sx = 14 + (step // 2)
        px(img, sx, y, C("cedar", 2))
        if sx + 1 < mid_spans[y][1]:
            px(img, sx + 1, y, C("cedar", 5))

    # 8. Squat red holder front collar & cylindrical body (y = 20..28)
    # Front rim curves across the three nested cone bases
    hline(img, 9, 22, 20, C("red", 0))
    px(img, 6, 21, C("red", 0))
    px(img, 7, 21, C("red", 3))
    hline(img, 8, 13, 21, C("red", 5))
    hline(img, 14, 19, 21, C("red", 4))
    hline(img, 20, 23, 21, C("red", 3))
    px(img, 24, 21, C("red", 1))
    px(img, 25, 21, C("red", 0))

    px(img, 6, 22, C("red", 0))
    px(img, 7, 22, C("red", 2))
    hline(img, 8, 14, 22, C("red", 4))
    hline(img, 15, 20, 22, C("red", 3))
    hline(img, 21, 23, 22, C("red", 2))
    px(img, 24, 22, C("red", 1))
    px(img, 25, 22, C("red", 0))

    # Under-collar groove (y = 23)
    px(img, 7, 23, C("red", 0))
    hline(img, 8, 12, 23, C("red", 3))
    hline(img, 13, 19, 23, C("red", 2))
    hline(img, 20, 23, 23, C("red", 1))
    px(img, 24, 23, C("red", 0))

    # Squat red belly (y = 24..25)
    for y in (24, 25):
        px(img, 7, y, C("red", 0))
        px(img, 8, y, C("red", 3))
        hline(img, 9, 12, y, C("red", 4))
        hline(img, 13, 17, y, C("red", 3))
        hline(img, 18, 21, y, C("red", 2))
        hline(img, 22, 23, y, C("red", 1))
        px(img, 24, y, C("red", 0))
    px(img, 10, 24, C("red", 5))  # upper-left ceramic sheen

    # Molded foot ring (y = 26..27) and curved bottom outline (y = 28)
    px(img, 7, 26, C("red", 0))
    px(img, 8, 26, C("red", 3))
    hline(img, 9, 13, 26, C("red", 4))
    hline(img, 14, 18, 26, C("red", 3))
    hline(img, 19, 21, 26, C("red", 2))
    hline(img, 22, 23, 26, C("red", 1))
    px(img, 24, 26, C("red", 0))

    px(img, 8, 27, C("red", 0))
    hline(img, 9, 13, 27, C("red", 2))
    hline(img, 14, 22, 27, C("red", 1))
    px(img, 23, 27, C("red", 0))

    hline(img, 9, 22, 28, C("red", 0))

    return img


def draw_gourd_bottle_rack():
    """fa-market-gourd-bottle-rack: 48x32 px.
    Three empty honey-coloured bottle gourds hang by their narrow necks
    from a low oak crossbar, with their double-lobed bellies clear of the ground.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    gourd_x_origins = (7, 19, 31)

    # 1. Ground contact shadows under trestle feet + detached drop shadows
    # beneath the three hanging gourds (emphasizing clear air gap y = 25..27)
    for f0 in (1, 41):
        hline(img, f0, f0 + 5, 29, C("pavement", 0))
        hline(img, f0 + 1, f0 + 4, 30, C("pavement", 1))

    for gx in gourd_x_origins:
        hline(img, gx + 3, gx + 6, 28, C("pavement", 1))
        px(img, gx + 2, 29, C("pavement", 1))
        hline(img, gx + 3, gx + 6, 29, C("pavement", 0))
        px(img, gx + 7, 29, C("pavement", 1))

    # 2. Oak trestle feet in 3/4 top-down perspective (y = 23..28)
    for f0 in (1, 41):
        hline(img, f0 + 1, f0 + 4, 23, C("wood", 0))
        # Top plane of wooden skid (y = 24..25)
        px(img, f0, 24, C("wood", 0))
        hline(img, f0 + 1, f0 + 4, 24, C("wood", 4))
        px(img, f0 + 5, 24, C("wood", 0))

        px(img, f0, 25, C("wood", 0))
        hline(img, f0 + 1, f0 + 2, 25, C("wood", 6))
        px(img, f0 + 3, 25, C("wood", 5))
        px(img, f0 + 4, 25, C("wood", 4))
        px(img, f0 + 5, 25, C("wood", 0))

        # Front vertical face of wooden skid (y = 26..27)
        px(img, f0, 26, C("wood", 0))
        hline(img, f0 + 1, f0 + 3, 26, C("wood", 3))
        px(img, f0 + 4, 26, C("wood", 2))
        px(img, f0 + 5, 26, C("wood", 0))

        px(img, f0, 27, C("wood", 0))
        hline(img, f0 + 1, f0 + 2, 27, C("wood", 2))
        hline(img, f0 + 3, f0 + 4, 27, C("wood", 1))
        px(img, f0 + 5, 27, C("wood", 0))

        hline(img, f0 + 1, f0 + 4, 28, C("wood", 0))

    # 3. Upright oak end-posts (x = 2..5 and x = 42..45, y = 1..25)
    for p0 in (2, 42):
        hline(img, p0 + 1, p0 + 2, 1, C("wood", 0))
        # 3/4 top end-grain cap (y = 2..3)
        for cy in (2, 3):
            px(img, p0, cy, C("wood", 0))
            px(img, p0 + 1, cy, C("wood", 6))
            px(img, p0 + 2, cy, C("wood", 5))
            px(img, p0 + 3, cy, C("wood", 0))
        # Vertical post shaft (y = 8..24)
        for py in range(8, 25):
            px(img, p0, py, C("wood", 0))
            px(img, p0 + 1, py, C("wood", 5) if py % 5 != 0 else C("wood", 4))
            px(img, p0 + 2, py, C("wood", 2) if py <= 10 else C("wood", 3))
            px(img, p0 + 3, py, C("wood", 0))
        # Post mortise meeting foot top plane
        px(img, p0 + 1, 25, C("wood", 4))
        px(img, p0 + 2, 25, C("wood", 2))

    # 4. Low horizontal oak crossbar in 3/4 top-down view (x = 0..47, y = 3..8)
    hline(img, 1, 46, 3, C("wood", 0))
    # Preserve post top caps peeking 1px above crossbar
    for p0 in (2, 42):
        px(img, p0 + 1, 3, C("wood", 1))
        px(img, p0 + 2, 3, C("wood", 1))

    # Crossbar top plane (y = 4..5)
    vline(img, 0, 4, 7, C("wood", 0))
    vline(img, 47, 4, 7, C("wood", 0))
    for x in range(1, 47):
        px(img, x, 4, C("wood", 5) if (x % 7 in (1, 2, 3)) else C("wood", 4))
        px(img, x, 5, C("wood", 6) if (x < 34 and x % 6 != 0) else C("wood", 5))

    # Crossbar front face (y = 6..7) and bottom outline (y = 8)
    for x in range(1, 47):
        px(img, x, 6, C("wood", 4) if (x % 8 in (2, 3, 4)) else C("wood", 3))
        px(img, x, 7, C("wood", 2) if x < 38 else C("wood", 1))
    hline(img, 1, 46, 8, C("wood", 0))

    # Joinery pegs where crossbar meets upright posts
    for p0 in (2, 42):
        px(img, p0 + 1, 6, C("wood", 6))
        px(img, p0 + 2, 6, C("wood", 1))

    # Small oak corner angle braces under crossbar
    px(img, 6, 9, C("wood", 4))
    px(img, 7, 9, C("wood", 0))
    px(img, 6, 10, C("wood", 2))
    px(img, 6, 11, C("wood", 0))

    px(img, 40, 9, C("wood", 0))
    px(img, 41, 9, C("wood", 2))
    px(img, 41, 10, C("wood", 1))
    px(img, 41, 11, C("wood", 0))

    # 5. Twine loops wrapping over top & front of oak crossbar
    for gx in gourd_x_origins:
        tx = gx + 4
        px(img, tx, 3, C("straw", 0))
        px(img, tx + 1, 3, C("straw", 0))
        px(img, tx, 4, C("straw", 4))
        px(img, tx + 1, 4, C("straw", 3))
        px(img, tx, 5, C("straw", 5))
        px(img, tx + 1, 5, C("straw", 4))
        px(img, tx, 6, C("straw", 3))
        px(img, tx + 1, 6, C("straw", 2))
        px(img, tx, 7, C("straw", 2))
        px(img, tx + 1, 7, C("straw", 1))
        px(img, tx, 8, C("straw", 1))
        px(img, tx + 1, 8, C("straw", 0))

    # 6. Three empty honey-coloured double-lobed bottle gourds (y = 9..24)
    # Bottom outline at y = 24 stays 4px above ground shadows at y = 28..29.
    gourd_cmap = {
        "0": C("yellow", 0),
        "1": C("orange", 1),
        "2": C("orange", 2),
        "3": C("orange", 3),
        "4": C("orange", 4),
        "y": C("yellow", 4),
        "5": C("yellow", 5),
        "l": C("straw", 3),
        "r": C("straw", 1),
        "s": C("straw", 4),
        "t": C("straw", 2),
        "u": C("straw", 0),
    }
    gourd_rows = [
        ". . . l 0 0 r . . .",
        ". . . 0 4 2 0 . . .",
        ". . . u s t u . . .",
        ". . 0 4 y 3 2 0 . .",
        ". 0 4 5 y 4 3 2 0 .",
        ". 0 3 y 4 3 2 1 0 .",
        ". . 0 3 3 2 1 0 . .",
        ". . . 0 2 1 0 . . .",
        ". 0 0 y 4 3 2 0 0 .",
        "0 4 5 5 y 4 3 2 1 0",
        "0 y 5 y 4 4 3 2 1 0",
        "0 4 y 4 3 3 2 2 1 0",
        "0 3 4 3 3 2 2 1 1 0",
        ". 0 3 3 2 2 1 1 0 .",
        ". . 0 2 2 1 1 0 . .",
        ". . . 0 0 0 0 . . .",
    ]
    for gx in gourd_x_origins:
        stamp_grid(img, gx, 9, gourd_rows, gourd_cmap)

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-ribbon-loaf", (32, 16), draw_ribbon_loaf()),
        ("fa-market-parchment-cones", (32, 32), draw_parchment_cones()),
        ("fa-market-gourd-bottle-rack", (48, 32), draw_gourd_bottle_rack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()