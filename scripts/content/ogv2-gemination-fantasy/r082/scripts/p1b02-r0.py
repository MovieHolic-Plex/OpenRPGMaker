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


C: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2]) for shades in C.values() for rgba in shades
}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            put(img, x, y, color)


def draw_split_log_salt_cellar() -> Image.Image:
    """32x16: Two deep scoops in the pale top of a short split log hold white salt and red pepper, above a rough crescent of dark bark."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    ink = C["ink"]
    asphalt = C["asphalt"]
    cream = C["cream"]
    cedar = C["cedar"]
    darkwood = C["darkwood"]
    wood = C["wood"]
    white = C["white"]
    red = C["red"]

    # Soft opaque contact shadow under the crescent base
    hline(img, 3, 5, 12, asphalt[0])
    hline(img, 26, 28, 12, asphalt[0])
    hline(img, 4, 27, 13, asphalt[0])
    hline(img, 6, 25, 14, asphalt[0])
    hline(img, 9, 22, 14, ink[0])

    # Column span definitions: (pale_top_y0, pale_top_y1, bark_y1)
    # At x=2 and x=29, only the upturned bark tips of the crescent appear
    spans: dict[int, tuple[int | None, int | None, int, int]] = {
        2: (None, None, 5, 8),
        3: (3, 5, 6, 10),
        4: (2, 6, 7, 11),
        5: (2, 7, 8, 11),
        6: (1, 7, 8, 12),
        7: (1, 7, 8, 12),
        8: (1, 8, 9, 12),
        9: (1, 8, 9, 13),
        10: (1, 8, 9, 13),
        11: (1, 8, 9, 13),
        12: (1, 8, 9, 13),
        13: (1, 8, 9, 13),
        14: (1, 8, 9, 13),
        15: (1, 8, 9, 13),
        16: (1, 8, 9, 13),
        17: (1, 8, 9, 13),
        18: (1, 8, 9, 13),
        19: (1, 8, 9, 12),
        20: (1, 8, 9, 13),
        21: (1, 8, 9, 13),
        22: (1, 8, 9, 12),
        23: (1, 8, 9, 12),
        24: (1, 7, 8, 12),
        25: (1, 7, 8, 12),
        26: (2, 7, 8, 11),
        27: (2, 6, 7, 11),
        28: (3, 5, 6, 10),
        29: (None, None, 5, 8),
    }

    # 1. Draw the pale split-wood top plane and rough dark bark crescent
    for x, (py0, py1, by0, by1) in spans.items():
        # Pale split-wood top
        if py0 is not None and py1 is not None:
            for y in range(py0, py1 + 1):
                if y == py0:
                    col = cedar[1] if x < 16 else cedar[0]
                elif x in (3, 28) and y == py0 + 1:
                    col = cedar[1] if x == 3 else cedar[0]
                else:
                    # Top-left lit pale split wood with grain lines
                    if x < 11 and y <= 4:
                        col = cream[6]
                    elif x < 19:
                        col = cream[5]
                    elif x < 25:
                        col = cream[4]
                    else:
                        col = cream[3]

                    # Subtle longitudinal wood grain
                    if y == 3 and x in (13, 14, 15, 16, 26, 27):
                        col = cream[3]
                    elif y == 5 and x in (4, 14, 15, 17, 27):
                        col = cream[3] if x < 18 else cream[2]
                    elif y == 7 and x in (6, 14, 15, 16, 24, 25):
                        col = cream[4] if x < 16 else cream[2]

                    # Front split-edge catchlight right above bark
                    if y == py1:
                        col = cream[5] if x < 15 else (cream[4] if x < 23 else cream[2])
                put(img, x, y, col)

        # Rough crescent of dark bark
        for y in range(by0, by1 + 1):
            if y == by1 or (x in (2, 29) and y in (by0, by1)) or x == 29:
                col = darkwood[0]
            elif x == 2:
                col = darkwood[2] if y == 6 else darkwood[1]
            elif y == by0:
                # Upper bark transition under split wood
                col = darkwood[3] if x < 14 else (darkwood[2] if x < 22 else darkwood[1])
            else:
                # Craggy bark plates lit from top-left
                if x < 10:
                    col = darkwood[5] if (x + y) % 3 == 0 else darkwood[4]
                elif x < 18:
                    col = darkwood[4] if (x + y) % 3 == 1 else darkwood[3]
                elif x < 24:
                    col = darkwood[3] if (x * 2 + y) % 4 == 0 else darkwood[2]
                else:
                    col = darkwood[1]
            put(img, x, y, col)

    # Add jagged bark fissures and rough cambium teeth along the crescent
    for fx, fy in [(5, 9), (8, 10), (11, 11), (14, 10), (17, 11), (20, 10), (23, 10), (26, 9)]:
        put(img, fx, fy, darkwood[1])
    for fx, fy in [(12, 12), (15, 12), (18, 12), (21, 11), (25, 10)]:
        put(img, fx, fy, darkwood[0])
    # Rough bark ridges poking 1px up into the split line
    for rx, ry in [(4, 6), (7, 7), (12, 8), (16, 8), (21, 8), (25, 7)]:
        put(img, rx, ry, darkwood[3] if rx < 15 else darkwood[2])
    # Warm wood-bark highlights on left crescent curve
    for hx, hy in [(4, 8), (6, 9), (7, 9), (9, 10), (10, 10), (13, 11)]:
        put(img, hx, hy, wood[4] if hx < 8 else darkwood[5])

    # 2. Left deep scoop (x=5..13, y=2..7) + mound of white salt
    # Hollowed wooden cavity walls (top-left inner wall casts shadow, bottom-right catches light)
    hline(img, 7, 11, 2, cedar[0])
    put(img, 6, 3, cedar[0])
    hline(img, 7, 11, 3, cedar[1])
    put(img, 12, 3, cedar[2])
    put(img, 5, 4, cedar[0])
    put(img, 5, 5, cedar[1])
    put(img, 6, 4, cedar[2])
    put(img, 13, 4, cedar[3])
    put(img, 13, 5, cedar[4])
    put(img, 6, 6, cedar[2])
    put(img, 12, 6, cedar[4])
    hline(img, 7, 11, 7, cream[6])
    put(img, 12, 7, cream[5])

    # White salt crystals mounded inside the left deep scoop
    salt_pixels = [
        (8, 3, white[6]), (9, 3, white[6]), (10, 3, white[5]), (11, 3, white[3]),
        (7, 4, white[5]), (8, 4, white[6]), (9, 4, white[5]), (10, 4, white[6]), (11, 4, white[4]), (12, 4, white[2]),
        (6, 5, white[3]), (7, 5, white[5]), (8, 5, white[4]), (9, 5, white[6]), (10, 5, white[4]), (11, 5, white[3]), (12, 5, white[1]),
        (7, 6, white[2]), (8, 6, white[3]), (9, 6, white[4]), (10, 6, white[2]), (11, 6, white[1]),
    ]
    for sx, sy, scol in salt_pixels:
        put(img, sx, sy, scol)

    # Highlight center wood bridge separating the two scoops (x=14..17)
    vline(img, 14, 3, 6, cream[6])
    vline(img, 15, 2, 7, cream[5])
    vline(img, 16, 2, 7, cream[4])
    put(img, 15, 4, cream[3])

    # 3. Right deep scoop (x=18..26, y=2..7) + mound of crushed red pepper
    hline(img, 20, 24, 2, cedar[0])
    put(img, 19, 3, cedar[0])
    hline(img, 20, 24, 3, cedar[1])
    put(img, 25, 3, cedar[2])
    put(img, 18, 4, cedar[0])
    put(img, 18, 5, cedar[1])
    put(img, 19, 4, cedar[2])
    put(img, 26, 4, cedar[3])
    put(img, 26, 5, cedar[4])
    put(img, 19, 6, cedar[2])
    put(img, 25, 6, cedar[3])
    hline(img, 20, 24, 7, cream[5])

    # Crushed red pepper mounded inside the right deep scoop
    pepper_pixels = [
        (21, 3, red[4]), (22, 3, red[5]), (23, 3, red[3]), (24, 3, red[2]),
        (20, 4, red[3]), (21, 4, red[5]), (22, 4, red[3]), (23, 4, red[4]), (24, 4, red[2]), (25, 4, red[1]),
        (19, 5, red[2]), (20, 5, red[4]), (21, 5, red[2]), (22, 5, red[4]), (23, 5, red[2]), (24, 5, red[1]), (25, 5, red[0]),
        (20, 6, red[1]), (21, 6, red[2]), (22, 6, red[3]), (23, 6, red[1]), (24, 6, red[0]),
    ]
    for px, py, pcol in pepper_pixels:
        put(img, px, py, pcol)

    return img


def draw_kettle_pannier() -> Image.Image:
    """32x32: A copper kettle sits snugly in a square leather pannier, with its spout poking through a side notch and its round lid rising above the buckled front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ink = C["ink"]
    asphalt = C["asphalt"]
    wood = C["wood"]
    darkwood = C["darkwood"]
    cream = C["cream"]
    orange = C["orange"]
    steel = C["steel"]
    kuro = C["kuro"]

    # 1. Soft opaque contact shadow under the pannier
    hline(img, 4, 24, 29, asphalt[0])
    hline(img, 6, 22, 29, ink[0])
    hline(img, 6, 22, 30, asphalt[0])

    # 2. Square leather pannier back rim, side walls, and dark interior cavity (x=3..25, y=8..16)
    hline(img, 4, 24, 8, wood[0])
    hline(img, 4, 15, 9, wood[4])
    hline(img, 16, 24, 9, wood[3])
    vline(img, 3, 9, 15, wood[0])
    vline(img, 4, 9, 15, wood[5])
    vline(img, 5, 9, 15, wood[3])
    # Saddle stitches on top-left leather rim
    put(img, 4, 10, cream[3])
    put(img, 4, 12, cream[3])

    # Upper-right wall segment behind the side notch (y=9..11)
    vline(img, 23, 9, 11, wood[2])
    vline(img, 24, 9, 11, wood[3])
    vline(img, 25, 9, 11, wood[0])
    hline(img, 23, 25, 11, wood[0])  # upper edge of side notch cutout

    # Dark interior pannier cavity
    rect(img, 6, 10, 22, 16, darkwood[0])
    rect(img, 6, 10, 21, 12, darkwood[1])

    # Subtle folded iron bail handle corners behind kettle shoulders
    for bx, by, bcol in [
        (6, 7, kuro[0]), (7, 6, kuro[0]), (8, 5, kuro[0]), (7, 7, kuro[4]), (8, 6, kuro[3]),
        (20, 5, kuro[0]), (21, 6, kuro[0]), (22, 7, kuro[0]), (20, 6, kuro[2]), (21, 7, kuro[1]),
    ]:
        put(img, bx, by, bcol)

    # 3. Copper kettle belly nestled snugly inside the square pannier opening
    cx_k, cy_k, rx_k, ry_k = 14.0, 12.8, 8.3, 5.2
    for y in range(7, 17):
        for x in range(6, 23):
            dx = (x - cx_k) / rx_k
            dy = (y - cy_k) / ry_k
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.80 and y <= 10:
                    col = orange[0]
                elif dx < -0.35 and dy < 0.1:
                    col = orange[5] if (dx > -0.65 and dy < -0.1) else orange[4]
                elif dx < 0.15:
                    col = orange[4] if dy < -0.15 else orange[3]
                elif dx < 0.55:
                    col = orange[2]
                else:
                    col = orange[1] if d2 < 0.85 else orange[0]
                put(img, x, y, col)

    # 4. Round copper lid rising prominently above the buckled front (x=8..20, y=4..12)
    cx_l, cy_l, rx_l, ry_l = 14.0, 8.2, 6.2, 4.1
    for y in range(4, 13):
        for x in range(8, 21):
            dx = (x - cx_l) / rx_l
            dy = (y - cy_l) / ry_l
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.76:
                    # Distinct round lid rim + dark outline
                    if dy > 0.45:
                        # Front lid flange sitting over kettle body
                        col = orange[0] if d2 >= 0.90 else (orange[5] if dx < -0.1 else (orange[3] if dx < 0.4 else orange[2]))
                    else:
                        col = orange[0]
                else:
                    # Domed copper lid interior
                    if dx < -0.2 and dy < 0.05:
                        col = orange[5]
                    elif dx < 0.2 and dy < 0.25:
                        col = orange[4]
                    elif dx < 0.45 and dy < 0.45:
                        col = orange[3]
                    else:
                        col = orange[2] if dx < 0.6 else orange[1]
                put(img, x, y, col)

    # Recessed lid ring crease for unmistakable round lid silhouette
    for lx, ly, lcol in [
        (10, 10, orange[1]), (11, 11, orange[2]), (12, 11, orange[2]),
        (13, 11, orange[2]), (14, 11, orange[1]), (15, 11, orange[1]),
        (16, 11, orange[1]), (17, 10, orange[0]), (18, 9, orange[0]),
        (10, 11, orange[4]), (11, 12, orange[4]), (12, 12, orange[4]),
        (13, 12, orange[3]), (14, 12, orange[3]), (15, 12, orange[2]), (16, 12, orange[1]),
        (11, 13, orange[0]), (12, 13, orange[0]), (13, 13, orange[0]),
        (14, 13, orange[0]), (15, 13, orange[0]), (16, 13, orange[0]),
    ]:
        put(img, lx, ly, lcol)

    # Round copper finial knob atop the lid (x=12..16, y=2..5)
    put(img, 13, 5, orange[1])
    put(img, 14, 5, orange[2])
    put(img, 15, 5, orange[0])
    hline(img, 13, 15, 2, orange[0])
    put(img, 12, 3, orange[0])
    put(img, 13, 3, orange[5])
    put(img, 14, 3, orange[4])
    put(img, 15, 3, orange[2])
    put(img, 16, 3, orange[0])
    put(img, 12, 4, orange[0])
    put(img, 13, 4, orange[3])
    put(img, 14, 4, orange[2])
    put(img, 15, 4, orange[1])
    put(img, 16, 4, orange[0])

    # 5. Square leather pannier buckled front face (x=3..25, y=14..28)
    # Drawn over y=14..16 kettle lower belly so kettle sits inside; notch stays open at x=22..25, y=12..16
    for y in range(14, 29):
        for x in range(3, 26):
            # Keep right-side notch cut open at x=22..25, y=14..16
            if x >= 22 and y <= 16:
                continue
            # Round bottom outer corners by 1px
            if y == 28 and x in (3, 25):
                continue

            if y == 28 or x == 3 or x == 25 or (x == 21 and y in (14, 15, 16)):
                col = wood[0]
            elif y == 14:
                # Lit front leather lip of the pannier
                col = wood[6] if x < 12 else (wood[5] if x < 18 else wood[4])
            elif y in (15, 16, 17):
                # Upper leather flap/collar
                if x == 4:
                    col = wood[5]
                elif x < 14:
                    col = wood[4]
                elif x < 20:
                    col = wood[3]
                else:
                    col = wood[2]
            elif y == 18:
                # Flap overhang shadow seam
                col = wood[1] if x > 4 else wood[3]
            else:
                # Main square front leather body
                if x == 4 and y < 27:
                    col = wood[4]
                elif y == 27 or x >= 23:
                    col = wood[1]
                elif x < 14:
                    col = wood[3]
                else:
                    col = wood[2]
            put(img, x, y, col)

    # Lower lip of the right-side leather notch (x=22..25, y=17..18)
    put(img, 22, 17, wood[0])
    put(img, 23, 17, wood[4])
    put(img, 24, 17, wood[3])
    put(img, 25, 17, wood[0])

    # Saddle stitching and corner reinforcements on front leather panel
    for sy in (16, 20, 23, 26):
        put(img, 4, sy, cream[3])
    for sy in (20, 23, 26):
        put(img, 23, sy, cream[1])
    put(img, 5, 26, steel[4])
    put(img, 23, 26, steel[3])

    # Two vertical leather closure straps + shiny steel buckles on the front (x=7..10 and x=16..19)
    for sx in (7, 16):
        # Vertical dark leather strap running over rim and down front
        for y in range(14, 27):
            for dx in range(4):
                x = sx + dx
                if y == 14:
                    scol = darkwood[5] if dx < 2 else darkwood[4]
                elif y == 26:
                    if dx in (0, 3):
                        continue
                    scol = darkwood[0]
                elif dx == 3:
                    scol = darkwood[1]
                elif dx == 0:
                    scol = darkwood[4]
                else:
                    scol = darkwood[3] if y < 23 else darkwood[2]
                put(img, x, y, scol)
        put(img, sx + 1, 25, darkwood[3])
        put(img, sx + 2, 25, darkwood[2])

        # 4x4 steel buckle at y=19..22
        hline(img, sx, sx + 3, 19, steel[6])
        put(img, sx + 3, 19, steel[4])
        put(img, sx, 20, steel[6])
        put(img, sx, 21, steel[5])
        put(img, sx + 3, 20, steel[3])
        put(img, sx + 3, 21, steel[2])
        hline(img, sx, sx + 2, 22, steel[4])
        put(img, sx + 3, 22, steel[1])
        hline(img, sx, sx + 3, 23, darkwood[0])
        # Buckle interior + prong
        put(img, sx + 1, 20, darkwood[1])
        put(img, sx + 2, 20, darkwood[0])
        put(img, sx + 1, 21, steel[6])
        put(img, sx + 2, 21, darkwood[1])

    # 6. Curved copper gooseneck spout poking out right through the side notch (x=21..30, y=9..17)
    spout_pixels = [
        # Spout base emerging inside notch (x=21..24)
        (21, 13, orange[0]), (22, 13, orange[0]), (23, 12, orange[0]), (24, 12, orange[0]),
        (21, 14, orange[4]), (22, 14, orange[4]), (23, 13, orange[5]), (24, 13, orange[5]),
        (21, 15, orange[3]), (22, 15, orange[3]), (23, 14, orange[3]), (24, 14, orange[3]),
        (21, 16, orange[1]), (22, 16, orange[1]), (23, 15, orange[2]), (24, 15, orange[1]),
        (22, 17, orange[0]), (23, 16, orange[0]), (24, 16, orange[0]),
        # Gooseneck rising outside pannier (x=25..28)
        (25, 11, orange[0]), (26, 11, orange[0]), (27, 10, orange[0]), (28, 9, orange[0]),
        (25, 12, orange[5]), (26, 12, orange[5]), (27, 11, orange[5]), (28, 10, orange[5]),
        (25, 13, orange[4]), (26, 13, orange[3]), (27, 12, orange[3]), (28, 11, orange[3]),
        (25, 14, orange[1]), (26, 14, orange[1]), (27, 13, orange[1]), (28, 12, orange[1]),
        (25, 15, orange[0]), (26, 15, orange[0]), (27, 14, orange[0]), (28, 13, orange[0]),
        # Flared spout tip & dark opening (x=29..30, y=8..12)
        (29, 8, orange[0]), (30, 8, orange[0]),
        (29, 9, orange[5]), (30, 9, darkwood[0]),
        (29, 10, orange[4]), (30, 10, orange[2]),
        (29, 11, orange[1]), (30, 11, orange[0]),
        (29, 12, orange[0]),
    ]
    for sx, sy, scol in spout_pixels:
        put(img, sx, sy, scol)

    return img


def draw_oatcake(
    img: Image.Image,
    cx: int,
    cy: int,
    yellow: list[tuple[int, int, int, int]],
    orange: list[tuple[int, int, int, int]],
    straw: list[tuple[int, int, int, int]],
    cream: list[tuple[int, int, int, int]],
    kuro: list[tuple[int, int, int, int]],
) -> None:
    """Draws a plump 9x5 golden toasted oatcake in 3/4 view with griddle contact shadow."""
    # Dark cast-iron sizzle shadow under right/bottom edge
    hline(img, cx - 3, cx + 3, cy + 3, kuro[0])
    put(img, cx + 4, cy + 2, kuro[0])
    put(img, cx + 5, cy + 1, kuro[0])

    for dy in range(-2, 3):
        for dx in range(-4, 5):
            if abs(dx) == 4 and abs(dy) == 2:
                continue
            x, y = cx + dx, cy + dy

            # Material outline in darkest/warm golden-brown ramp shades
            is_top_edge = (dy == -2) or (abs(dx) == 4 and dy == -1)
            is_bot_edge = (dy == 2) or (dx == 4 and dy >= 0)
            is_left_edge = (dx == -4 and dy >= 0)

            if is_bot_edge:
                col = yellow[0]
            elif is_top_edge or is_left_edge:
                col = yellow[1] if dx <= 1 else yellow[0]
            elif dy == 1:
                # Toasted biscuit side wall
                col = orange[2] if dx < -1 else (yellow[2] if dx <= 1 else yellow[1])
            else:
                # Golden baked top plane (dy in -1, 0)
                if dx <= -1 and dy == -1:
                    col = yellow[5]
                elif dx <= 1:
                    col = yellow[4]
                else:
                    col = yellow[3]
            put(img, x, y, col)

    # Rolled-oat grain texture flecks
    put(img, cx - 2, cy - 1, cream[6])
    put(img, cx + 1, cy - 1, yellow[5])
    put(img, cx, cy, straw[3])
    put(img, cx + 2, cy, yellow[2])
    put(img, cx - 2, cy, yellow[3])


def draw_oatcake_griddle_cart() -> Image.Image:
    """48x32: Three golden oatcakes sit on the black oval top of a low iron cart, with one broad wooden wheel visible beneath the near edge."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    ink = C["ink"]
    asphalt = C["asphalt"]
    pavement = C["pavement"]
    kuro = C["kuro"]
    steel = C["steel"]
    yellow = C["yellow"]
    orange = C["orange"]
    straw = C["straw"]
    cream = C["cream"]
    wood = C["wood"]
    cedar = C["cedar"]

    # 1. Soft opaque ground contact shadows under legs, chassis, and central broad wheel
    hline(img, 6, 12, 26, asphalt[0])
    hline(img, 7, 11, 27, ink[0])
    hline(img, 35, 41, 26, asphalt[0])
    hline(img, 36, 40, 27, ink[0])
    hline(img, 12, 35, 25, pavement[0])
    hline(img, 14, 33, 26, asphalt[0])
    # Wheel ground contact shadow
    hline(img, 16, 31, 29, asphalt[0])
    hline(img, 18, 29, 29, ink[0])
    hline(img, 18, 29, 30, asphalt[0])

    # 2. Left wrought-iron push handle (x=1..5, y=7..12) & right hitch ring (x=43..45, y=9..12)
    rect(img, 1, 7, 2, 12, kuro[0])
    vline(img, 1, 8, 11, kuro[4])
    put(img, 1, 7, kuro[0])
    put(img, 1, 12, kuro[0])
    hline(img, 2, 5, 8, kuro[4])
    hline(img, 2, 5, 9, kuro[0])
    hline(img, 2, 5, 11, kuro[3])
    hline(img, 2, 5, 12, kuro[0])

    hline(img, 43, 45, 9, kuro[2])
    hline(img, 43, 45, 12, kuro[0])
    put(img, 45, 10, kuro[1])
    put(img, 45, 11, kuro[0])
    put(img, 44, 10, kuro[0])

    # 3. Sturdy low wrought-iron support legs on left and right (x=7..10, x=37..40)
    for lx, is_left in [(7, True), (37, False)]:
        for y in range(19, 27):
            for dx in range(4):
                x = lx + dx
                if dx in (0, 3) or y == 26:
                    col = kuro[0]
                elif dx == 1:
                    col = kuro[3] if is_left else kuro[2]
                else:
                    col = kuro[2] if is_left else kuro[1]
                put(img, x, y, col)
        # Flared iron foot pad
        hline(img, lx - 1, lx + 4, 26, kuro[0])
        hline(img, lx, lx + 2, 25, kuro[3] if is_left else kuro[2])

    # 4. Low iron cart curved chassis / riveted firebox skirt beneath the griddle (x=5..42)
    cx_g, cy_g, rx_g, ry_g = 23.5, 8.5, 19.5, 5.8
    for x in range(5, 43):
        dx = (x - cx_g) / rx_g
        span = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_top = int(round(cy_g + ry_g * span))
        skirt_h = int(round(5 + 3.2 * span))
        y_bot = y_top + skirt_h
        for y in range(y_top, y_bot + 1):
            if x in (5, 42) or y == y_bot:
                col = kuro[0]
            elif y <= y_top + 1:
                # Deep overhang shadow under the griddle lip
                col = kuro[0] if x > 22 else kuro[1]
            elif y == y_bot - 1:
                # Lower structural iron band
                col = kuro[3] if x < 16 else (kuro[2] if x < 31 else kuro[1])
            else:
                # Cylindrical iron shading from top-left light
                if x < 11:
                    col = kuro[4]
                elif x < 18:
                    col = kuro[3]
                elif x < 31:
                    col = kuro[2]
                else:
                    col = kuro[1]
            put(img, x, y, col)

        # Rivets spaced along the iron cart skirt
        if x in (9, 14, 33, 38):
            ry_riv = y_top + 4
            put(img, x, ry_riv, kuro[5] if x < 24 else kuro[4])
            put(img, x, ry_riv + 1, kuro[0])

    # 5. Thick overhanging front bevel of the oval cast-iron griddle
    for y in range(4, 17):
        for x in range(4, 44):
            dx = (x - cx_g) / rx_g
            dy = (y - (cy_g + 1.1)) / ry_g
            d2 = dx * dx + dy * dy
            if d2 <= 1.0 and y >= cy_g:
                if d2 >= 0.86:
                    col = kuro[0]
                else:
                    col = kuro[4] if x < 16 else (kuro[3] if x < 28 else kuro[2])
                put(img, x, y, col)

    # 6. Black oval cast-iron griddle top plane (x=4..43, y=3..14)
    for y in range(3, 15):
        for x in range(4, 44):
            dx = (x - cx_g) / rx_g
            dy = (y - cy_g) / ry_g
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.88:
                    col = kuro[0]
                elif d2 >= 0.72:
                    # Raised seasoned iron lip around the oval griddle
                    if dx < 0.15 and dy < 0.2:
                        col = kuro[5] if dx < -0.25 else kuro[4]
                    elif dx < 0.25:
                        col = kuro[4]
                    else:
                        col = kuro[3] if dy < 0.0 else kuro[2]
                else:
                    # Flat black seasoned iron griddle surface
                    sheen = dx * 1.4 + dy
                    if -0.85 < sheen < -0.35:
                        col = kuro[3] if -0.68 < sheen < -0.50 else kuro[2]
                    elif sheen <= -0.10:
                        col = kuro[2]
                    elif sheen < 0.55:
                        col = kuro[1]
                    else:
                        col = kuro[0] if (x + y) % 2 == 0 else kuro[1]
                put(img, x, y, col)

    # 7. Three golden oatcakes sitting clearly on the black oval griddle top
    draw_oatcake(img, 13, 8, yellow, orange, straw, cream, kuro)
    draw_oatcake(img, 24, 7, yellow, orange, straw, cream, kuro)
    draw_oatcake(img, 34, 9, yellow, orange, straw, cream, kuro)

    # 8. One broad wooden wheel visible beneath the near edge (x=17..30, y=17..29)
    # 3D cylinder wheel: broad wooden tread on left (cx=22.0) + round wooden face on right (cx=25.0)
    cy_w, rx_w, ry_w = 23.5, 5.2, 5.6
    cx_back, cx_front = 22.0, 25.0

    # Draw broad wooden barrel tread first (spanning from cx_back ellipse to cx_front)
    for y in range(18, 30):
        dy = (y - cy_w) / ry_w
        if abs(dy) <= 1.0:
            half_x = rx_w * math.sqrt(max(0.0, 1.0 - dy * dy))
            x_left = int(round(cx_back - half_x))
            x_right = int(round(cx_front))
            for x in range(x_left, x_right + 1):
                if x == x_left or y in (18, 29):
                    col = wood[0]
                elif y <= 20:
                    col = wood[2]  # shadow cast by cart near edge
                elif y in (22, 26):
                    # Wooden felloe block seam across the broad tread
                    col = wood[3] if y == 22 else wood[2]
                elif y < 24:
                    col = cedar[5] if x <= x_left + 2 else cedar[4]
                elif y < 27:
                    col = cedar[3]
                else:
                    col = wood[2] if y == 27 else wood[1]
                put(img, x, y, col)

    # Draw round wooden front face of the wheel (cx=25.0, cy=23.5)
    for y in range(18, 30):
        for x in range(19, 31):
            dx = (x - cx_front) / rx_w
            dy = (y - cy_w) / ry_w
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.78:
                    if dx > -0.25 or y in (18, 29):
                        # Outer right/top/bottom dark wood outline
                        col = wood[0]
                    else:
                        # Front-left wooden rim bevel separating face from broad tread
                        col = wood[2] if y <= 19 else (cedar[5] if dy < 0.15 else cedar[3])
                else:
                    # Sturdy wooden wheel disk + cross-spoke plank joints
                    is_seam = (x == 25) or (y in (23, 24) and abs(x - 25) >= 2)
                    if y <= 19:
                        col = wood[1]
                    elif is_seam:
                        col = wood[1] if (dx > 0 or dy > 0) else wood[2]
                    elif dx < 0 and dy < 0:
                        col = cedar[4]
                    elif dx < 0.25 and dy < 0.25:
                        col = wood[5]
                    elif dx < 0.5 and dy < 0.5:
                        col = wood[4]
                    else:
                        col = wood[2]
                put(img, x, y, col)

    # Dark crease just left of front rim so the 3px broad tread and wheel face separate cleanly
    for y in range(20, 28):
        dy = (y - cy_w) / ry_w
        x_rim = int(round(cx_front - rx_w * math.sqrt(max(0.0, 1.0 - dy * dy))))
        put(img, x_rim - 1, y, wood[3] if y < 24 else wood[1])

    # Central iron axle hub & pin on wheel face (x=24..26, y=22..25)
    rect(img, 24, 22, 26, 25, kuro[0])
    put(img, 24, 22, steel[4])
    put(img, 25, 22, steel[3])
    put(img, 24, 23, steel[6])
    put(img, 25, 23, steel[4])
    put(img, 24, 24, steel[2])
    put(img, 25, 24, kuro[2])

    # Heavy wrought-iron axle bracket / near-edge fender housing bolting wheel beneath the cart (x=16..31, y=17..19)
    hline(img, 17, 30, 17, kuro[4])
    hline(img, 24, 30, 17, kuro[3])
    hline(img, 16, 31, 18, kuro[2])
    hline(img, 17, 30, 19, kuro[0])
    put(img, 16, 19, kuro[0])
    put(img, 31, 19, kuro[0])
    # Mounting bolts on the near-edge wheel bracket
    put(img, 18, 18, steel[5])
    put(img, 29, 18, steel[4])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-camp-split-log-salt-cellar", (32, 16), draw_split_log_salt_cellar()),
        ("fa-camp-kettle-pannier", (32, 32), draw_kettle_pannier()),
        ("fa-camp-oatcake-griddle-cart", (48, 32), draw_oatcake_griddle_cart()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()