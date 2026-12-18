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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def put_span(img: Image.Image, y: int, x1: int, x2: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        img.putpixel((x, y), color)


def put_row_map(img: Image.Image, y: int, mapping: dict[int, tuple[int, int, int, int]]) -> None:
    for x, color in mapping.items():
        img.putpixel((x, y), color)


def draw_ink_jug_cradle() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    wood = PAL["wood"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    white = PAL["white"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque ground contact shadow under and slightly bottom-right of oak base
    put_span(img, 29, 10, 21, asphalt[0])
    img.putpixel((29, 29), asphalt[0])
    put_span(img, 30, 4, 9, asphalt[0])
    img.putpixel((3, 30), asphalt[1])
    put_span(img, 30, 10, 21, asphalt[1])
    put_span(img, 30, 22, 28, asphalt[0])
    img.putpixel((29, 30), asphalt[1])
    for sy in range(26, 29):
        img.putpixel((30, sy), asphalt[0])
    img.putpixel((30, 25), asphalt[1])
    img.putpixel((30, 29), asphalt[1])

    # 2. Sturdy 3/4 top-down oak base frame (top plane y=18..25, front face & feet y=26..29)
    # Back outline
    put_span(img, 18, 4, 27, wood[0])

    # Top plane rows (y=19..24) with subtle 1-point perspective taper & wood grain
    for y in range(19, 25):
        lx = 3 if y <= 20 else 2
        rx = 28 if y <= 20 else 29
        img.putpixel((lx, y), wood[0])
        img.putpixel((rx, y), wood[0])

        for x in range(lx + 1, rx):
            if y == 19:
                col = wood[6] if x < 18 else wood[5]
            elif x == lx + 1:
                col = wood[6] if y <= 21 else wood[5]
            elif x == rx - 1:
                col = wood[3] if y <= 22 else wood[2]
            else:
                # Subtle horizontal oak grain variation
                if (y == 21 and x in (16, 17, 25)) or (y == 23 and x in (5, 6, 14, 15)):
                    col = wood[5]
                elif y >= 22:
                    col = wood[4]
                else:
                    col = wood[5] if x < 20 else wood[4]
            img.putpixel((x, y), col)

    # Recessed tray seat on right side of base & cast shadow under suspended jug on left
    put_span(img, 20, 6, 14, wood[3])
    put_span(img, 21, 5, 15, wood[3])
    put_span(img, 21, 7, 13, wood[2])
    put_span(img, 22, 5, 15, wood[2])
    put_span(img, 22, 8, 13, wood[1])
    put_span(img, 23, 6, 14, wood[3])

    # Carved catch-bowl recess shadow ring on right half of base
    put_span(img, 23, 25, 27, wood[2])
    put_span(img, 24, 17, 27, wood[2])
    img.putpixel((27, 22), wood[2])

    # Front bevel edge separating top plane from front vertical face (y=25)
    img.putpixel((2, 25), wood[0])
    put_span(img, 25, 3, 15, wood[6])
    put_span(img, 25, 16, 18, wood[5])
    put_span(img, 25, 19, 25, wood[4])  # slightly shaded directly in front of the dish
    put_span(img, 25, 26, 27, wood[5])
    img.putpixel((28, 25), wood[3])
    img.putpixel((29, 25), wood[0])

    # Front vertical thickness face of oak base (y=26..27)
    for y in (26, 27):
        img.putpixel((2, y), wood[0])
        img.putpixel((29, y), wood[0])
        for x in range(3, 29):
            if x == 28:
                col = wood[1]
            elif y == 26:
                col = wood[3] if x < 18 else wood[2]
            else:
                col = wood[2] if (x <= 9 or (22 <= x <= 26)) else wood[1]
            img.putpixel((x, y), col)
    # Dowel joinery pegs on front apron
    img.putpixel((5, 26), wood[1])
    img.putpixel((26, 26), wood[1])
    img.putpixel((6, 26), wood[4])

    # Carved left & right oak feet (y=28..29)
    img.putpixel((2, 28), wood[0])
    img.putpixel((3, 28), wood[0])
    put_span(img, 28, 4, 8, wood[2])
    img.putpixel((8, 28), wood[1])
    img.putpixel((9, 28), wood[0])
    put_span(img, 28, 10, 21, wood[0])  # Center apron bottom outline
    img.putpixel((22, 28), wood[0])
    put_span(img, 28, 23, 27, wood[1])
    img.putpixel((28, 28), wood[0])
    img.putpixel((29, 28), wood[0])

    put_span(img, 29, 3, 9, wood[0])
    put_span(img, 29, 22, 28, wood[0])

    # 3. Back oak upright (x=12..16, y=2..19) mounted on back rail of base
    put_span(img, 2, 12, 16, wood[0])
    # 3/4 top end-grain plane of back upright
    put_row_map(img, 3, {12: wood[0], 13: wood[6], 14: wood[6], 15: wood[5], 16: wood[0]})
    put_row_map(img, 4, {12: wood[0], 13: wood[5], 14: wood[5], 15: wood[4], 16: wood[0]})
    # Bevel + vertical shaft
    put_row_map(img, 5, {12: wood[0], 13: wood[4], 14: wood[3], 15: wood[2], 16: wood[0]})
    for y in range(6, 20):
        put_row_map(img, y, {12: wood[0], 13: wood[4], 14: wood[3], 15: wood[1], 16: wood[0]})
    # Brass rear pivot bearing block peeking at y=6..7
    img.putpixel((14, 6), yellow[3])
    img.putpixel((15, 6), yellow[1])
    img.putpixel((14, 7), yellow[2])
    img.putpixel((15, 7), yellow[0])
    # Small back mortise foot anchor on base
    img.putpixel((15, 19), wood[2])
    img.putpixel((16, 19), wood[0])
    img.putpixel((17, 18), wood[0])
    img.putpixel((17, 19), wood[1])

    # 4. Big squat round glazed-black clay ink jug tilted ~70 deg right on pivot
    # Hand-sculpted row-by-row for smooth pottery curves, pierced loop handle, neck pinch & broad spout
    jug_rows = {
        3: {4: kuro[0], 5: kuro[0], 6: kuro[0], 7: kuro[0]},
        4: {3: kuro[0], 4: kuro[5], 5: kuro[5], 6: kuro[5], 7: kuro[4], 8: kuro[0]},
        5: {
            2: kuro[0], 3: kuro[5], 4: kuro[4],
            5: kuro[0], 6: kuro[0],  # top inner border of handle hole
            7: kuro[4], 8: kuro[3], 9: kuro[0],
        },
        6: {
            2: kuro[0], 3: kuro[5], 4: kuro[0],
            # x=5, 6 left transparent -> crisp handle opening
            7: kuro[0], 8: kuro[0], 9: kuro[0], 10: kuro[0], 11: kuro[0], 12: kuro[0],
        },
        7: {
            2: kuro[0], 3: kuro[4], 4: kuro[0],
            # x=5 left transparent -> lower corner of handle opening
            6: kuro[0], 7: kuro[4], 8: kuro[5], 9: kuro[5], 10: kuro[4],
            11: kuro[4], 12: kuro[3], 13: kuro[0], 14: kuro[0],
        },
        8: {
            2: kuro[0], 3: kuro[3], 4: kuro[4], 5: kuro[0],
            6: kuro[5], 7: kuro[6], 8: kuro[6], 9: kuro[5], 10: kuro[4],
            11: kuro[4], 12: kuro[3], 13: kuro[3], 14: kuro[2], 15: kuro[0],
        },
        9: {
            # x=2 transparent notch below handle root
            3: kuro[0], 4: kuro[3], 5: kuro[5], 6: kuro[6], 7: kuro[6], 8: kuro[5],
            9: kuro[5], 10: kuro[4], 11: kuro[3], 12: kuro[3], 13: kuro[3],
            14: kuro[2], 15: kuro[2], 16: kuro[0],
            # x=17 transparent neck pinch
            18: kuro[0], 19: kuro[0], 20: kuro[0],  # flared upper rim
        },
        10: {
            2: kuro[0], 3: kuro[3], 4: kuro[4], 5: kuro[4], 6: kuro[5], 7: kuro[5],
            8: kuro[4], 9: kuro[4], 10: kuro[3], 11: kuro[3], 12: kuro[3],
            13: kuro[3], 14: kuro[2], 15: kuro[2],
            16: kuro[0], 17: kuro[0],  # neck top waist outline
            18: kuro[4], 19: kuro[6], 20: kuro[4], 21: kuro[0],  # glazed rim highlight
        },
        11: {
            2: kuro[0], 3: kuro[3], 4: kuro[4], 5: kuro[4], 6: kuro[4], 7: kuro[4],
            8: kuro[3], 9: kuro[3], 10: kuro[3], 11: kuro[3], 12: kuro[2],
            13: kuro[2], 14: kuro[2], 15: kuro[2],
            16: kuro[3], 17: kuro[4], 18: kuro[4],
            19: ink[0], 20: ink[1],  # dark liquid ink inside tilted 3/4 mouth
            21: kuro[0],
        },
        12: {
            2: kuro[0], 3: kuro[2], 4: kuro[3], 5: kuro[4], 6: kuro[3], 7: kuro[3],
            8: kuro[3], 9: kuro[3], 10: kuro[2], 11: kuro[2], 12: kuro[2],
            13: kuro[2], 14: kuro[2], 15: kuro[2],
            16: kuro[3], 17: kuro[3], 18: kuro[3],
            19: ink[0], 20: ink[0], 21: ink[1],
            22: kuro[0],  # broad pouring lip flares right
        },
        13: {
            2: kuro[0], 3: kuro[2], 4: kuro[3], 5: kuro[3], 6: kuro[3], 7: kuro[3],
            8: kuro[2], 9: kuro[2], 10: kuro[2], 11: kuro[2], 12: kuro[2],
            13: kuro[2], 14: kuro[2], 15: kuro[1],
            16: kuro[2], 17: kuro[2], 18: kuro[2], 19: kuro[4],  # lower mouth rim edge
            20: ink[1], 21: ink[2], 22: kuro[0],  # ink cresting over spout lip
        },
        14: {
            2: kuro[0], 3: kuro[2], 4: kuro[2], 5: kuro[3], 6: kuro[3], 7: kuro[2],
            8: kuro[2], 9: kuro[2], 10: kuro[2], 11: kuro[2], 12: kuro[1],
            13: kuro[1], 14: kuro[1], 15: kuro[1],
            16: kuro[1], 17: kuro[1], 18: kuro[2], 19: kuro[3], 20: kuro[2],
            21: ink[2], 22: ink[0],  # ink pouring over spout tip
        },
        15: {
            2: kuro[0], 3: kuro[1], 4: kuro[2], 5: kuro[2], 6: kuro[2], 7: kuro[2],
            8: kuro[2], 9: kuro[1], 10: kuro[1], 11: kuro[1], 12: kuro[1],
            13: kuro[1], 14: kuro[1], 15: kuro[1],
            16: kuro[0], 17: kuro[0], 18: kuro[0], 19: kuro[0], 20: kuro[0],
        },
        16: {
            3: kuro[0], 4: kuro[1], 5: kuro[2], 6: kuro[2], 7: kuro[2], 8: kuro[1],
            9: kuro[1], 10: kuro[1], 11: kuro[1], 12: kuro[1], 13: kuro[1],
            14: kuro[1], 15: kuro[1], 16: kuro[0],
        },
        17: {
            3: kuro[0], 4: kuro[1], 5: kuro[1], 6: kuro[2], 7: kuro[1], 8: kuro[1],
            9: kuro[1], 10: kuro[1], 11: kuro[1], 12: kuro[1], 13: kuro[2],
            14: kuro[1], 15: kuro[0],
        },
        18: {
            4: kuro[0], 5: kuro[1], 6: kuro[1], 7: kuro[1], 8: kuro[1], 9: kuro[1],
            10: kuro[1], 11: kuro[1], 12: kuro[2], 13: kuro[1], 14: kuro[0],
        },
        19: {
            5: kuro[0], 6: kuro[0], 7: kuro[1], 8: kuro[1], 9: kuro[1], 10: kuro[1],
            11: kuro[1], 12: kuro[0], 13: kuro[0],
        },
        20: {
            7: kuro[0], 8: kuro[0], 9: kuro[0], 10: kuro[0], 11: kuro[0],
        },
    }

    for y, row in jug_rows.items():
        put_row_map(img, y, row)

    # 5. Wrought-iron pivot trunnion strap gripping jug waist between back & front uprights
    strap_pixels = {
        (14, 7): steel[3], (15, 7): steel[0],
        (13, 8): steel[4], (14, 8): steel[2], (15, 8): steel[0],
        (13, 9): steel[4], (14, 9): steel[1],
        (12, 10): steel[3], (13, 10): steel[1],
        (12, 11): steel[2], (13, 11): steel[0],
    }
    for (sx, sy), col in strap_pixels.items():
        img.putpixel((sx, sy), col)

    # 6. Front oak upright (x=9..13, y=11..25) holding front pivot bolt
    put_span(img, 11, 9, 13, wood[0])
    # 3/4 top end-grain plane of front upright
    put_row_map(img, 12, {9: wood[0], 10: wood[6], 11: wood[6], 12: wood[5], 13: wood[0]})
    put_row_map(img, 13, {9: wood[0], 10: wood[5], 11: wood[5], 12: wood[4], 13: wood[0]})
    # Bevel edge
    put_row_map(img, 14, {9: wood[0], 10: wood[4], 11: wood[3], 12: wood[2], 13: wood[0]})
    # Front upright shaft
    for y in range(15, 25):
        put_row_map(img, y, {9: wood[0], 10: wood[4], 11: wood[3], 12: wood[1], 13: wood[0]})

    # Brass pivot bolt & bearing pinned through front upright (x=10..12, y=15..16)
    put_row_map(img, 15, {10: yellow[4], 11: yellow[3], 12: yellow[0]})
    put_row_map(img, 16, {10: yellow[2], 11: yellow[1], 12: yellow[0]})

    # Wooden foot gussets bolting front upright onto oak base rail
    img.putpixel((8, 23), wood[0])
    put_row_map(img, 24, {7: wood[0], 8: wood[4]})
    img.putpixel((14, 23), wood[0])
    put_row_map(img, 24, {14: wood[2], 15: wood[0]})
    put_span(img, 25, 7, 15, wood[0])

    # 7. Small white porcelain catch dish resting in right side of base (x=16..27, y=19..24)
    put_span(img, 19, 18, 25, white[0])
    put_row_map(img, 20, {
        17: white[0], 18: white[5], 19: white[3], 20: white[3],
        21: white[4], 22: white[4], 23: white[5], 24: white[5],
        25: white[4], 26: white[0],
    })
    put_row_map(img, 21, {
        16: white[0], 17: white[6],
        18: ink[0], 19: ink[0], 20: ink[2], 21: ink[0],
        22: ink[0], 23: ink[2], 24: ink[1], 25: ink[0],
        26: white[3], 27: white[0],
    })
    put_row_map(img, 22, {
        16: white[0], 17: white[5], 18: white[6],
        19: ink[1], 20: ink[0], 21: ink[2], 22: ink[2],
        23: ink[0], 24: ink[0],
        25: white[4], 26: white[2], 27: white[0],
    })
    put_row_map(img, 23, {
        17: white[0], 18: white[5], 19: white[6], 20: white[6],
        21: white[6], 22: white[5], 23: white[4], 24: white[3],
        25: white[2], 26: white[0],
    })
    put_span(img, 24, 18, 25, white[0])

    # 8. Thin black ink stream pouring straight down from spout tip (y=15..21) into dish pool
    put_row_map(img, 15, {21: ink[2], 22: ink[0]})
    put_row_map(img, 16, {21: ink[2], 22: ink[0]})
    put_row_map(img, 17, {21: ink[1], 22: ink[0]})
    img.putpixel((21, 18), ink[0])
    img.putpixel((21, 19), ink[0])
    img.putpixel((21, 20), ink[0])
    put_row_map(img, 21, {21: ink[0], 22: ink[2]})

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python draw_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-library-ink-jug-cradle"
    img = draw_ink_jug_cradle()
    validate_sprite(img, (32, 32))

    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()