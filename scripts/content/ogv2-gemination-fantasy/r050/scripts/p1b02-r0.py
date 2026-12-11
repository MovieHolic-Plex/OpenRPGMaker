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
ALLOWED_RGBS = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hspan(img: Image.Image, y: int, x0: int, x1: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vspan(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def draw_turquoise_paste_tub() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cha = PAL["cha"]
    teal = PAL["teal"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Opaque soft contact shadow beneath low oval clay tub
    hspan(img, 13, 23, 25, pav[0])
    hspan(img, 14, 5, 26, pav[0])
    hspan(img, 14, 7, 24, ink[0])
    hspan(img, 15, 9, 23, pav[0])
    hspan(img, 15, 11, 20, ink[0])

    # Clay tub outer silhouette spans per row (y -> (x0, x1))
    tub_spans = {
        2: (10, 21),
        3: (6, 25),
        4: (3, 28),
        5: (2, 29),
        6: (1, 30),
        7: (1, 30),
        8: (2, 29),
        9: (2, 29),
        10: (3, 28),
        11: (4, 27),
        12: (6, 25),
        13: (8, 23),
        14: (11, 20),
    }

    in_tub = set()
    for y, (x0, x1) in tub_spans.items():
        for x in range(x0, x1 + 1):
            in_tub.add((x, y))

    # Base terracotta body fill with top-left to bottom-right lighting
    for (x, y) in in_tub:
        if x <= 7:
            col = cha[5] if y <= 9 else cha[4]
        elif x <= 14:
            col = cha[4] if y <= 11 else cha[3]
        elif x <= 21:
            col = cha[3] if y <= 11 else cha[2]
        elif x <= 26:
            col = cha[2]
        else:
            col = cha[1]
        put(img, x, y, col)

    # Subtle potter's wheel texture & highlight on left front belly
    hspan(img, 10, 4, 9, cha[5])
    put(img, 6, 11, cha[5])
    put(img, 8, 12, cha[3])
    put(img, 22, 11, cha[1])
    put(img, 24, 10, cha[1])

    # Top oval clay rim spans (3/4 top plane)
    rim_spans = {
        2: (10, 21),
        3: (6, 25),
        4: (3, 28),
        5: (2, 29),
        6: (1, 30),
        7: (2, 29),
        8: (4, 27),
        9: (8, 23),
    }
    for y, (x0, x1) in rim_spans.items():
        for x in range(x0, x1 + 1):
            if x <= 10:
                col = cha[6] if y >= 4 else cha[5]
            elif x <= 18:
                col = cha[5]
            elif x <= 24:
                col = cha[4]
            else:
                col = cha[3]
            put(img, x, y, col)

    # Rim overhang shadow line along front clay wall
    for x in (2, 3):
        put(img, x, 8, cha[3])
    for x in (28, 29):
        put(img, x, 8, cha[1])
    hspan(img, 9, 4, 7, cha[3])
    hspan(img, 9, 24, 27, cha[1])
    hspan(img, 10, 8, 11, cha[2])
    hspan(img, 10, 20, 23, cha[1])

    # Clay outer boundary outline (cha[0])
    for (x, y) in in_tub:
        if any((x + dx, y + dy) not in in_tub for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            put(img, x, y, cha[0])

    # Inner clay basin holding turquoise paste
    basin_spans = {
        4: (7, 24),
        5: (4, 27),
        6: (4, 27),
        7: (6, 25),
    }
    for y, (x0, x1) in basin_spans.items():
        for x in range(x0, x1 + 1):
            put(img, x, y, teal[2] if x < 21 else teal[1])

    # Glimpse of shaded inner clay wall at far ends of oval basin
    put(img, 7, 4, cha[2])
    put(img, 24, 4, cha[1])
    put(img, 4, 5, cha[2])
    put(img, 27, 5, cha[1])

    # Inner front rim edge before notch cut
    hspan(img, 8, 6, 11, cha[6])
    hspan(img, 8, 20, 25, cha[4])

    # Thumb-wide front notch (x = 13..18) cut into front clay rim
    put(img, 12, 8, cha[6])
    put(img, 12, 9, cha[5])
    put(img, 19, 8, cha[2])
    put(img, 19, 9, cha[1])

    # Single sweeping curling ridge of turquoise paste across tub interior
    # High crest rises 1px above back rim at y = 1..3 and curls right-to-front
    hspan(img, 1, 12, 18, teal[0])

    put(img, 10, 2, teal[0])
    put(img, 11, 2, teal[0])
    hspan(img, 2, 12, 16, teal[5])
    hspan(img, 2, 17, 18, teal[4])
    put(img, 19, 2, teal[0])
    put(img, 20, 2, teal[0])

    put(img, 8, 3, teal[0])
    put(img, 9, 3, teal[0])
    hspan(img, 3, 10, 13, teal[5])
    hspan(img, 3, 14, 18, teal[4])
    hspan(img, 3, 19, 20, teal[3])
    put(img, 21, 3, teal[0])
    put(img, 22, 3, teal[0])

    # Wave hollow beneath the overarching curl crest & curling right hook
    put(img, 8, 4, teal[4])
    put(img, 9, 4, teal[5])
    put(img, 10, 4, teal[3])
    hspan(img, 4, 11, 18, teal[1])
    put(img, 19, 4, teal[3])
    put(img, 20, 4, teal[5])
    put(img, 21, 4, teal[4])
    put(img, 22, 4, teal[3])
    put(img, 23, 4, teal[2])

    # Left tail of ridge & right curl channeling paste forward toward the notch
    put(img, 5, 5, teal[3])
    put(img, 6, 5, teal[5])
    put(img, 7, 5, teal[5])
    put(img, 8, 5, teal[4])
    hspan(img, 5, 9, 12, teal[2])
    hspan(img, 5, 13, 17, teal[3])
    hspan(img, 5, 18, 20, teal[5])
    put(img, 21, 5, teal[4])
    hspan(img, 5, 22, 24, teal[2])
    hspan(img, 5, 25, 26, teal[1])

    hspan(img, 6, 5, 8, teal[3])
    hspan(img, 6, 9, 12, teal[2])
    hspan(img, 6, 13, 16, teal[5])
    hspan(img, 6, 17, 19, teal[4])
    hspan(img, 6, 20, 23, teal[3])
    hspan(img, 6, 24, 26, teal[1])

    hspan(img, 7, 6, 11, teal[1])
    put(img, 12, 7, teal[2])
    hspan(img, 7, 13, 16, teal[5])
    hspan(img, 7, 17, 18, teal[4])
    put(img, 19, 7, teal[3])
    hspan(img, 7, 20, 25, teal[1])

    # Cast shadow of spilling paste fold onto front clay wall
    vspan(img, 20, 9, 12, cha[1])
    put(img, 19, 13, cha[1])
    put(img, 13, 13, cha[1])
    hspan(img, 13, 14, 18, cha[1])

    # Thick fold of turquoise paste spilling over the thumb-wide front notch
    # Row 8: surging through the notch (x = 13..18)
    hspan(img, 8, 13, 15, teal[5])
    hspan(img, 8, 16, 17, teal[4])
    put(img, 18, 8, teal[3])

    # Row 9: upper plump roll overhanging the front notch
    put(img, 12, 9, teal[0])
    hspan(img, 9, 13, 15, teal[5])
    hspan(img, 9, 16, 17, teal[4])
    put(img, 18, 9, teal[2])
    put(img, 19, 9, teal[0])

    # Row 10: tucked fold crease where paste folds thickly over itself
    put(img, 12, 10, teal[0])
    put(img, 13, 10, teal[3])
    hspan(img, 10, 14, 16, teal[2])
    hspan(img, 10, 17, 18, teal[1])
    put(img, 19, 10, teal[0])

    # Row 11: heavy lower folded bulge
    put(img, 12, 11, teal[0])
    hspan(img, 11, 13, 15, teal[5])
    put(img, 16, 11, teal[4])
    put(img, 17, 11, teal[3])
    put(img, 18, 11, teal[2])
    put(img, 19, 11, teal[0])

    # Row 12: thick rounded lower lip
    put(img, 13, 12, teal[0])
    hspan(img, 12, 14, 15, teal[4])
    put(img, 16, 12, teal[3])
    put(img, 17, 12, teal[2])
    put(img, 18, 12, teal[0])

    # Row 13: bottom outline of the spilling fold
    hspan(img, 13, 14, 17, teal[0])

    return img


def draw_wax_sealed_carboy() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    amb = PAL["orange"]
    red = PAL["red"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Opaque soft contact shadow beneath squat carboy
    hspan(img, 27, 27, 29, pav[0])
    hspan(img, 28, 5, 29, pav[0])
    hspan(img, 28, 25, 28, ink[0])
    hspan(img, 29, 5, 28, pav[0])
    hspan(img, 29, 7, 26, ink[0])
    hspan(img, 30, 8, 24, pav[0])
    hspan(img, 30, 11, 21, ink[0])

    # Squat amber glass carboy with crisp square shoulders (x = 3..28, y = 7..28)
    glass_spans = {
        7: (6, 25),
        8: (4, 27),
    }
    for y in range(9, 26):
        glass_spans[y] = (3, 28)
    glass_spans[26] = (4, 27)
    glass_spans[27] = (5, 26)
    glass_spans[28] = (7, 24)

    in_glass = set()
    for y, (x0, x1) in glass_spans.items():
        for x in range(x0, x1 + 1):
            in_glass.add((x, y))

    # 1) 3/4 Top Square Shoulder Plane (y = 7..14)
    for y in range(7, 15):
        x0, x1 = glass_spans[y]
        for x in range(x0, x1 + 1):
            if x <= 8:
                col = amb[4]
            elif x <= 19:
                col = amb[3]
            elif x <= 24:
                col = amb[2]
            else:
                col = amb[1]
            put(img, x, y, col)

    # Specular sheen on top-left square shoulder corner & front shoulder ridge (y = 13..14)
    hspan(img, 9, 4, 6, amb[5])
    hspan(img, 10, 4, 6, amb[5])
    put(img, 4, 11, amb[5])
    put(img, 4, 12, amb[5])
    put(img, 4, 13, amb[5])
    put(img, 5, 13, amb[5])
    hspan(img, 14, 5, 10, amb[5])
    hspan(img, 14, 11, 21, amb[4])
    hspan(img, 14, 22, 26, amb[3])
    put(img, 27, 13, amb[2])

    # 2) Front Vertical Squat Glass Body (y = 15..28)
    for y in range(15, 28):
        x0, x1 = glass_spans[y]
        for x in range(x0, x1 + 1):
            # Deep amber shading with internal translucent golden belly glow
            if x >= 24:
                col = amb[1]
            elif x >= 21:
                col = amb[2] if y <= 24 else amb[1]
            elif y == 15:
                col = amb[2] if x <= 20 else amb[1]
            else:
                # Internal liquid refraction glow in lower-left/center belly
                dist = math.hypot((x - 12.0) / 7.5, (y - 23.0) / 4.2)
                if dist < 0.55:
                    col = amb[4]
                elif dist < 1.05:
                    col = amb[3]
                else:
                    col = amb[2]
            put(img, x, y, col)

    # Subtle internal liquid meniscus & thick glass bottom punt reflection
    hspan(img, 17, 7, 23, amb[3])
    hspan(img, 26, 5, 26, amb[1])
    hspan(img, 27, 6, 25, amb[1])
    hspan(img, 26, 8, 18, amb[4])
    hspan(img, 26, 19, 21, amb[3])

    # Crisp vertical front-left glass specular highlight & right rim bounce light
    vspan(img, 5, 15, 22, amb[5])
    vspan(img, 6, 15, 20, amb[4])
    vspan(img, 5, 24, 25, amb[5])
    vspan(img, 26, 16, 23, amb[2])

    # Shadow cast by wax cap onto right shoulder
    hspan(img, 9, 24, 25, amb[1])
    hspan(img, 10, 24, 25, amb[1])
    hspan(img, 11, 12, 13, amb[2])
    hspan(img, 11, 18, 19, amb[2])

    # Cast shadows of the 3 heavy wax drips on front glass face
    vspan(img, 12, 15, 20, amb[1])
    hspan(img, 21, 9, 11, amb[1])

    vspan(img, 18, 15, 22, amb[1])
    hspan(img, 24, 15, 17, amb[1])

    vspan(img, 24, 15, 21, amb[0])
    hspan(img, 22, 21, 23, amb[1])

    # Outline amber glass carboy strictly with darkest amber shade (orange[0])
    for (x, y) in in_glass:
        if any((x + dx, y + dy) not in in_glass for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            put(img, x, y, amb[0])

    # 3) Broad Red Wax Cap & Three Heavy Drips Reaching Halfway Down Front
    wax_pixels = set()

    # Broad wax cap top & thick collar (x = 7..24, y = 2..10)
    cap_spans = {
        2: (10, 21),
        3: (8, 23),
        4: (7, 24),
        5: (7, 24),
        6: (7, 24),
        7: (7, 24),
        8: (7, 24),
        9: (7, 24),
        10: (8, 23),
    }
    for y, (x0, x1) in cap_spans.items():
        for x in range(x0, x1 + 1):
            wax_pixels.add((x, y))

    # Left heavy drip (x = 8..11, reaches y = 20)
    for y in range(11, 20):
        for x in range(8, 12):
            wax_pixels.add((x, y))
    wax_pixels.add((9, 20))
    wax_pixels.add((10, 20))

    # Center heavy drip (x = 14..17, swells at bulb, reaches y = 23)
    for y in range(11, 20):
        for x in range(14, 18):
            wax_pixels.add((x, y))
    for y in (20, 21):
        for x in range(13, 18):
            wax_pixels.add((x, y))
    for x in range(14, 18):
        wax_pixels.add((x, 22))
    wax_pixels.add((15, 23))
    wax_pixels.add((16, 23))

    # Right heavy drip (x = 20..23, reaches y = 21)
    for y in range(11, 21):
        for x in range(20, 24):
            wax_pixels.add((x, y))
    wax_pixels.add((21, 21))
    wax_pixels.add((22, 21))

    # Shade red wax cap (3/4 top seal plane y = 2..6 + thick collar y = 7..10)
    for (x, y) in wax_pixels:
        if y <= 6:
            # Pressed top wax seal with raised rim
            if y == 3 and x <= 16:
                col = red[5] if x <= 12 else red[4]
            elif y == 6 and 9 <= x <= 21:
                col = red[5] if x <= 14 else red[4]
            elif 10 <= x <= 21 and y in (4, 5):
                # Stamped inner seal depression
                col = red[2] if (x + y) % 3 == 0 else red[3]
            else:
                col = red[4] if x <= 13 else red[3]
        elif y <= 10:
            # Thick wax collar skirt
            if x <= 11:
                col = red[4]
            elif x <= 18:
                col = red[3]
            else:
                col = red[2] if x <= 21 else red[1]
        else:
            # Three heavy drips across shoulder (y = 11..14) and front face (y = 15..23)
            if x <= 11:
                col = red[4] if x == 9 else red[3]
                if y in (13, 14, 18) and x == 9:
                    col = red[5]
                elif y >= 18 and x == 10:
                    col = red[2]
            elif x <= 18:
                if x <= 14:
                    col = red[4]
                elif x == 15:
                    col = red[4] if y <= 17 else red[3]
                else:
                    col = red[2] if y <= 19 else red[1]
                if y in (13, 14) and x == 15:
                    col = red[5]
                elif y == 20 and x == 14:
                    col = red[5]
            else:
                col = red[3] if x == 21 else red[2]
                if y in (13, 14, 19) and x == 21:
                    col = red[4]
                elif y >= 18 and x == 22:
                    col = red[1]
        put(img, x, y, col)

    # Outline red wax material strictly with darkest wax shade (red[0])
    for (x, y) in wax_pixels:
        if any((x + dx, y + dy) not in wax_pixels for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            put(img, x, y, red[0])

    # Subtle crease under top seal lip at y = 7 to emphasize broad 3/4 cap top plane
    hspan(img, 7, 17, 22, red[1])
    hspan(img, 7, 9, 13, red[3])

    return img


def build_wreath_masks(
    cx: float,
    cy: float,
    rx_out: float,
    ry_out: float,
    rx_in: float,
    ry_in: float,
    thickness: int,
    phase: float,
) -> tuple[set[tuple[int, int]], set[tuple[int, int]], set[tuple[int, int]]]:
    top_plane = set()
    for y in range(16):
        for x in range(32):
            ang = math.atan2((y - cy) / ry_out, (x - cx) / rx_out)
            tuft = 0.07 * math.sin(7.0 * ang + phase) + 0.04 * math.cos(11.0 * ang - phase)
            d_out = ((x - cx) / (rx_out * (1.0 + tuft))) ** 2 + ((y - cy) / (ry_out * (1.0 + tuft))) ** 2
            d_in = ((x - cx) / rx_in) ** 2 + ((y - cy) / ry_in) ** 2
            if d_out <= 1.0 and d_in >= 1.0:
                top_plane.add((x, y))

    full_body = set()
    for (x, y) in top_plane:
        for dy in range(thickness + 1):
            if y + dy < 16:
                full_body.add((x, y + dy))

    hole_pocket = set()
    for y in range(16):
        for x in range(32):
            d_in = ((x - cx) / (rx_in + 0.3)) ** 2 + ((y - (cy + 0.7)) / (ry_in + 0.2)) ** 2
            if d_in < 1.0 and (x, y) not in full_body:
                hole_pocket.add((x, y))

    return top_plane, full_body, hole_pocket


def render_rosemary_wreath(
    img: Image.Image,
    cx: float,
    cy: float,
    top_plane: set[tuple[int, int]],
    full_body: set[tuple[int, int]],
    rng: random.Random,
) -> None:
    mid = PAL["midori"]
    wood = PAL["wood"]

    for (x, y) in full_body:
        ang = math.atan2(y - cy, x - cx)
        if (x, y) in top_plane:
            # Tangential rosemary sprig clusters with top-left lighting
            light = -(x - cx) / 10.0 - (y - cy) / 5.5
            sprig = math.sin(8.0 * ang + (x * 0.45 - y * 0.35))
            val = light * 1.4 + sprig * 0.85
            if val > 1.05:
                col = mid[6]
            elif val > 0.35:
                col = mid[5]
            elif val > -0.35:
                col = mid[4]
            else:
                col = mid[3]
            if rng.random() < 0.07 and val < 0.4:
                col = wood[3] if val < -0.2 else wood[4]
        else:
            # Thick front/inner vertical needle wall
            col = mid[2] if (x - cx) < -1.5 else mid[1]
        put(img, x, y, col)

    # Darkest ramp outline around outer silhouette and central opening
    for (x, y) in full_body:
        if any((x + dx, y + dy) not in full_body for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            put(img, x, y, mid[0])


def draw_rosemary_wreath_stack() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    rng = random.Random(4207)

    mid = PAL["midori"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    top1, body1, hole1 = build_wreath_masks(
        cx=9.5, cy=5.2, rx_out=8.7, ry_out=4.3, rx_in=4.2, ry_in=2.45, thickness=2, phase=0.4
    )
    top2, body2, hole2 = build_wreath_masks(
        cx=21.0, cy=7.4, rx_out=9.1, ry_out=4.4, rx_in=4.4, ry_in=2.55, thickness=2, phase=1.9
    )

    # Floor contact shadows under both wreaths
    for (x, y) in body1 | body2:
        for dy, col in ((2, pav[0]), (1, ink[0])):
            sy = y + dy
            if sy < 16:
                put(img, x, sy, col)
                if x + 1 < 32 and dy == 1:
                    put(img, x + 1, sy, pav[0])

    # Dark central opening for lower/back wreath
    for (x, y) in hole1:
        col = ink[0] if (x < 9 or y < 7) else pav[0]
        put(img, x, y, col)

    # Render back/bottom rosemary wreath
    render_rosemary_wreath(img, 9.5, 5.2, top1, body1, rng)

    # Cast shadow of nearer stacked wreath across lower wreath
    for (x, y) in body2:
        for dx, dy in ((-1, 0), (-2, 0), (-1, 1), (0, 1)):
            sx, sy = x + dx, y + dy
            if (sx, sy) in body1 and (sx, sy) not in body2:
                if any((sx + nx, sy + ny) not in body1 for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                    put(img, sx, sy, mid[0])
                else:
                    put(img, sx, sy, mid[1])

    # Dark central opening for nearer/upper wreath
    for (x, y) in hole2:
        if (x, y) not in body2:
            col = ink[0] if (x < 22 or y < 9) else pav[0]
            put(img, x, y, col)

    # Render nearer stacked rosemary wreath
    render_rosemary_wreath(img, 21.0, 7.4, top2, body2, rng)

    # Crisp rosemary needle highlights on top-left arcs so sprig texture pops at 1x
    for px_coord in ((4, 3), (6, 2), (8, 2), (3, 5), (4, 7), (15, 5), (17, 4), (19, 4), (14, 7), (15, 9)):
        if px_coord in top2 or (px_coord in top1 and px_coord not in body2):
            put(img, px_coord[0], px_coord[1], mid[6])

    # Cream binding wrapped tightly across the nearer ring (x = 19..24, y = 10..14)
    # Row 10: inner edge hook visible from above
    put(img, 19, 10, cream[0])
    put(img, 20, 10, cream[6])
    put(img, 21, 10, cream[5])
    put(img, 22, 10, cream[4])
    put(img, 23, 10, cream[0])

    # Row 11: broad multi-strand cream wrap crossing top plane of nearer ring
    put(img, 19, 11, cream[0])
    put(img, 20, 11, cream[6])
    put(img, 21, 11, cream[5])
    put(img, 22, 11, cream[2])  # strand crease
    put(img, 23, 11, cream[5])
    put(img, 24, 11, cream[0])

    # Row 12: top-to-front bevel wrap with diagonal twine strand seam
    put(img, 19, 12, cream[0])
    put(img, 20, 12, cream[5])
    put(img, 21, 12, cream[2])  # diagonal strand crease
    put(img, 22, 12, cream[5])
    put(img, 23, 12, cream[4])
    put(img, 24, 12, cream[0])

    # Row 13: front vertical face of binding & tucked knot
    put(img, 19, 13, cream[0])
    put(img, 20, 13, cream[3])
    put(img, 21, 13, cream[4])
    put(img, 22, 13, cream[1])  # knot shadow
    put(img, 23, 13, cream[3])
    put(img, 24, 13, cream[0])

    # Row 14: bottom outline of cream binding with subtle knot bump
    put(img, 20, 14, cream[0])
    put(img, 21, 14, cream[3])
    put(img, 22, 14, cream[0])
    put(img, 23, 14, cream[0])
    put(img, 21, 15, cream[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGBS:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-turquoise-paste-tub", (32, 16), draw_turquoise_paste_tub()),
        ("fa-wax-sealed-carboy", (32, 32), draw_wax_sealed_carboy()),
        ("fa-rosemary-wreath-stack", (32, 16), draw_rosemary_wreath_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()