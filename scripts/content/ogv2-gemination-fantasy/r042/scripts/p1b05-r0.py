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
VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_tortoiseshell_desk() -> Image.Image:
    """48x32 kidney-shaped walnut reading table with deep front cutout,
    one closed teal book on its far lobe, and two broad slab feet below."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rng = random.Random(483201)

    wood = PAL["wood"]
    teal = PAL["teal"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadows under the two broad slab feet
    hline(img, 6, 17, 29, ink[0])
    hline(img, 7, 16, 30, ink[1])
    put(img, 5, 29, ink[1])
    put(img, 18, 29, ink[1])

    hline(img, 31, 42, 29, ink[0])
    hline(img, 32, 41, 30, ink[1])
    put(img, 30, 29, ink[1])
    put(img, 43, 29, ink[1])

    # 2. Two broad walnut slab feet below (left x=5..16, right x=31..42)
    # Left broad slab foot: front broad panel x=6..14, inner side thickness x=15..16
    rect(img, 6, 19, 16, 28, wood[0])
    rect(img, 7, 20, 14, 26, wood[3])
    vline(img, 7, 21, 26, wood[5])
    vline(img, 8, 21, 26, wood[4])
    vline(img, 9, 21, 26, wood[4])
    vline(img, 13, 21, 26, wood[2])
    vline(img, 14, 21, 26, wood[3])
    # Walnut grain streaks on left slab
    vline(img, 10, 22, 25, wood[4])
    put(img, 11, 23, wood[2])
    put(img, 12, 25, wood[2])
    # Inner 3D side return thickness of left slab
    vline(img, 15, 19, 27, wood[1])
    # Under-apron cast shadow
    hline(img, 7, 15, 20, wood[1])
    hline(img, 7, 14, 21, wood[2])
    put(img, 7, 21, wood[3])
    # Stepped broad base shoe of left slab foot (x=5..16, y=27..29)
    hline(img, 5, 16, 27, wood[0])
    hline(img, 6, 8, 27, wood[5])
    hline(img, 9, 13, 27, wood[4])
    put(img, 14, 27, wood[3])
    put(img, 15, 27, wood[2])
    hline(img, 5, 16, 28, wood[0])
    hline(img, 6, 8, 28, wood[4])
    hline(img, 9, 13, 28, wood[3])
    hline(img, 14, 15, 28, wood[1])
    hline(img, 5, 15, 29, wood[0])

    # Right broad slab foot: inner side thickness x=31..32, front broad panel x=33..41
    rect(img, 31, 19, 41, 28, wood[0])
    vline(img, 32, 19, 27, wood[2])
    put(img, 32, 20, wood[1])
    rect(img, 33, 20, 40, 26, wood[2])
    vline(img, 33, 21, 26, wood[4])
    vline(img, 34, 21, 26, wood[3])
    vline(img, 35, 21, 26, wood[3])
    vline(img, 36, 21, 26, wood[3])
    vline(img, 40, 21, 26, wood[1])
    # Walnut grain streaks on right slab
    vline(img, 37, 22, 24, wood[3])
    put(img, 38, 24, wood[1])
    # Under-apron cast shadow
    hline(img, 32, 40, 20, wood[1])
    hline(img, 33, 40, 21, wood[1])
    put(img, 33, 21, wood[2])
    # Stepped broad base shoe of right slab foot (x=31..42, y=27..29)
    hline(img, 31, 42, 27, wood[0])
    put(img, 32, 27, wood[3])
    hline(img, 33, 36, 27, wood[4])
    hline(img, 37, 40, 27, wood[3])
    put(img, 41, 27, wood[2])
    hline(img, 31, 42, 28, wood[0])
    hline(img, 32, 35, 28, wood[3])
    hline(img, 36, 39, 28, wood[2])
    hline(img, 40, 41, 28, wood[1])
    hline(img, 32, 42, 29, wood[0])

    # 3. Kidney tabletop contour (x in 3..44) with deep curved front cutout
    profile_by_d = {
        3: (9, 12),
        4: (7, 14),
        5: (6, 15),
        6: (5, 15),
        7: (4, 16),
        8: (4, 16),
        9: (3, 16),
        10: (3, 16),
        11: (3, 16),
        12: (3, 16),
        13: (3, 16),
        14: (3, 16),
        15: (3, 15),
        16: (3, 15),
        17: (4, 14),
        18: (4, 12),
        19: (4, 11),
        20: (4, 10),
        21: (4, 10),
        22: (4, 10),
        23: (4, 10),
    }

    y_top = {}
    y_bot = {}
    for x in range(3, 45):
        d = min(x, 47 - x)
        y_top[x], y_bot[x] = profile_by_d[d]

    apron_h = 4

    # Draw front vertical contoured rim & apron (4 px deep below y_bot)
    for x in range(3, 45):
        yb = y_bot[x]
        for dy in range(1, apron_h + 1):
            y = yb + dy
            if x in (3, 44) or dy == apron_h:
                col = wood[0]
            else:
                # Check if exposed side edge due to neighbor apron ending higher
                left_end = y_bot[x - 1] + apron_h
                right_end = y_bot[x + 1] + apron_h
                if y > left_end or y > right_end:
                    col = wood[0]
                elif 18 <= x <= 29:
                    # Deep curved front cutout interior shadow
                    if dy == 1:
                        col = wood[3] if x <= 22 else wood[2]
                    elif dy == 2:
                        col = wood[2] if x <= 21 else wood[1]
                    else:
                        col = wood[1]
                elif x < 18:
                    # Lit left lobe front face
                    if dy == 1:
                        col = wood[4] if x <= 13 else wood[3]
                    elif dy == 2:
                        col = wood[3] if x <= 14 else wood[2]
                    else:
                        col = wood[2]
                else:
                    # Shaded right lobe front face
                    if dy == 1:
                        col = wood[3] if x <= 38 else wood[2]
                    elif dy == 2:
                        col = wood[2] if x <= 39 else wood[1]
                    else:
                        col = wood[1]
            put(img, x, y, col)

    # Draw tabletop top plane with figured walnut / tortoiseshell burl sheen
    for x in range(3, 45):
        yt = y_top[x]
        yb = y_bot[x]
        for y in range(yt, yb + 1):
            is_back_outline = (
                x in (3, 44)
                or y == yt
                or y < y_top.get(x - 1, 99)
                or y < y_top.get(x + 1, 99)
            )
            is_front_lip = (
                y == yb
                or y > y_bot.get(x - 1, -1)
                or y > y_bot.get(x + 1, -1)
            )
            if is_back_outline:
                put(img, x, y, wood[0])
            elif is_front_lip:
                # Bullnose front bevel separating top plane from front apron
                if x <= 16:
                    put(img, x, y, wood[6] if x <= 11 else wood[5])
                elif x <= 29:
                    put(img, x, y, wood[5] if x <= 23 else wood[4])
                else:
                    put(img, x, y, wood[4] if x <= 40 else wood[3])
            else:
                # Top rim highlight near top-left edge
                is_inner_top_bevel = (
                    y == yt + 1
                    or x == 4
                    or y - 1 < y_top.get(x - 1, 99)
                )
                if is_inner_top_bevel:
                    if x <= 24:
                        put(img, x, y, wood[6] if x <= 15 else wood[5])
                    else:
                        put(img, x, y, wood[5] if x <= 36 else wood[4])
                else:
                    # Figured walnut / tortoiseshell burl surface
                    bias = (44 - x) * 0.04 + (16 - y) * 0.06
                    n = math.sin(x * 0.65 + y * 0.9) + 0.5 * math.cos(x * 0.4 - y * 1.1) + rng.uniform(-0.25, 0.25)
                    val = bias + n * 0.55
                    if val > 1.75:
                        col = wood[6]
                    elif val > 1.1:
                        col = wood[5]
                    elif val > 0.35:
                        col = wood[4]
                    elif val > -0.35:
                        col = wood[3]
                    else:
                        col = wood[2]
                    put(img, x, y, col)

    # Subtle inlaid walnut border groove 2px inside both lobes
    for x in range(7, 16):
        put(img, x, 5, wood[3])
    for x in range(32, 41):
        put(img, x, 5, wood[3])

    # 4. Closed teal book on the far right lobe (x=30..39, y=5..11)
    # Contact shadow of book on walnut desktop
    hline(img, 31, 40, 12, wood[1])
    vline(img, 40, 6, 11, wood[2])
    put(img, 40, 11, wood[1])

    # Book outer silhouette in teal[0]
    hline(img, 31, 39, 5, teal[0])
    vline(img, 30, 6, 10, teal[0])
    vline(img, 39, 5, 11, teal[0])
    hline(img, 31, 39, 11, teal[0])
    put(img, 30, 10, teal[0])

    # Rounded spine on left (x=31, y=6..10)
    vline(img, 31, 6, 9, teal[4])
    put(img, 31, 10, teal[2])
    put(img, 31, 7, yellow[4])
    put(img, 31, 9, yellow[3])

    # Closed teal upper cover (x=32..38, y=6..9)
    rect(img, 32, 6, 38, 8, teal[3])
    hline(img, 32, 36, 6, teal[4])
    put(img, 32, 6, teal[5])
    vline(img, 38, 6, 8, teal[2])
    # Small gold centerpiece emblem on teal cover
    put(img, 35, 7, yellow[4])
    put(img, 34, 7, teal[4])
    # Front bevel of top teal board (y=9)
    hline(img, 32, 37, 9, teal[2])
    put(img, 38, 9, teal[1])

    # Cream closed page block visible at front edge (y=10, x=32..38)
    hline(img, 32, 35, 10, cream[5])
    hline(img, 36, 37, 10, cream[4])
    put(img, 38, 10, cream[3])

    return img


def draw_swan_bookends() -> Image.Image:
    """32x32 two squat black-and-white marble penguin statues on flat square feet,
    bracing a single thick ocher book between their straight backs."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    kuro = PAL["kuro"]
    white = PAL["white"]
    stone = PAL["stone"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    red = PAL["red"]
    ink = PAL["ink"]

    # 1. Soft opaque floor contact shadow under square feet and central book
    hline(img, 2, 29, 28, ink[1])
    hline(img, 4, 27, 29, ink[0])
    put(img, 3, 29, ink[1])
    put(img, 28, 29, ink[1])
    hline(img, 1, 4, 27, ink[1])
    hline(img, 27, 30, 27, ink[1])

    # 2. Single thick ocher book standing upright in center (x=12..19, y=4..28)
    rect(img, 12, 4, 19, 28, yellow[0])

    # 3/4 top plane of thick book (y=5..8): cream page block flanked by thick ocher boards
    vline(img, 13, 5, 8, yellow[4])
    put(img, 13, 5, yellow[5])
    vline(img, 18, 5, 8, yellow[3])
    put(img, 18, 8, yellow[2])

    # Cream page block top edges (x=14..17, y=5..7)
    vline(img, 14, 5, 7, cream[6])
    vline(img, 15, 5, 7, cream[5])
    vline(img, 16, 5, 7, cream[4])
    vline(img, 17, 5, 7, cream[3])
    put(img, 15, 6, cream[3])
    put(img, 16, 7, cream[2])

    # Front top bevel of thick curved spine (y=8, x=13..18)
    hline(img, 13, 14, 8, yellow[5])
    hline(img, 15, 16, 8, yellow[4])
    hline(img, 17, 18, 8, yellow[3])

    # Thick spine front face (y=9..27, x=13..18)
    for y in range(9, 28):
        put(img, 13, y, yellow[4])
        put(img, 14, y, yellow[5] if y <= 15 else yellow[4])
        put(img, 15, y, yellow[3])
        put(img, 16, y, yellow[3])
        put(img, 17, y, yellow[2])
        put(img, 18, y, yellow[1])

    # Raised horizontal binding ribs across spine
    for ry in (11, 17, 23):
        hline(img, 13, 14, ry, yellow[5])
        hline(img, 15, 16, ry, yellow[4])
        hline(img, 17, 18, ry, yellow[3])
        hline(img, 13, 14, ry + 1, yellow[2])
        hline(img, 15, 18, ry + 1, yellow[1])

    # Dark crimson spine label between upper ribs (y=14..15, x=14..17)
    rect(img, 14, 14, 17, 15, red[1])
    put(img, 14, 14, red[3])
    put(img, 15, 14, yellow[4])
    put(img, 14, 15, red[2])

    # 3. Left squat black-and-white marble penguin statue (x=1..11, y=9..28)
    # Straight vertical back at x=11 pressing flush against book's x=12
    vline(img, 11, 10, 25, kuro[0])

    # Squat marble head (y=9..13) + carved marble beak pointing left (x=1..3, y=11..13)
    hline(img, 6, 10, 9, kuro[0])
    put(img, 5, 10, kuro[0])
    hline(img, 6, 7, 10, kuro[5])
    hline(img, 8, 9, 10, kuro[3])
    put(img, 10, 10, kuro[2])

    # Beak + eye row (y=11..13)
    hline(img, 2, 3, 11, stone[0])
    put(img, 4, 11, kuro[0])
    put(img, 5, 11, kuro[4])
    put(img, 6, 11, white[6])  # bright marble eye/brow highlight
    put(img, 7, 11, kuro[1])   # dark carved eye socket
    hline(img, 8, 9, 11, kuro[2])
    put(img, 10, 11, kuro[1])

    put(img, 1, 12, stone[0])
    put(img, 2, 12, white[5])
    put(img, 3, 12, stone[4])
    put(img, 4, 12, white[6])
    put(img, 5, 12, white[4])
    put(img, 6, 12, kuro[3])
    hline(img, 7, 9, 12, kuro[2])
    put(img, 10, 12, kuro[1])

    hline(img, 2, 3, 13, stone[0])
    put(img, 4, 13, white[6])
    hline(img, 5, 6, 13, white[5])
    put(img, 7, 13, kuro[4])
    hline(img, 8, 9, 13, kuro[2])
    put(img, 10, 13, kuro[1])

    # Squat plump body (y=14..24): white marble belly front-left, black marble back & folded flipper
    put(img, 3, 14, white[0])
    hline(img, 4, 5, 14, white[6])
    put(img, 6, 14, white[4])
    put(img, 7, 14, kuro[0])
    put(img, 8, 14, kuro[3])
    hline(img, 9, 10, 14, kuro[2])

    for y in range(15, 22):
        put(img, 2, y, white[0])
        put(img, 3, y, white[6] if y <= 18 else white[5])
        put(img, 4, y, white[6] if y <= 17 else white[5])
        put(img, 5, y, white[5] if y <= 19 else white[4])
        put(img, 6, y, white[5] if y <= 18 else white[4])
        # Folded black marble wing/flipper & straight back
        put(img, 7, y, kuro[4] if y <= 19 else kuro[3])
        put(img, 8, y, kuro[3] if y <= 17 else kuro[2])
        put(img, 9, y, kuro[2] if y <= 19 else kuro[0])
        put(img, 10, y, kuro[1])

    # Subtle natural marble veining on left penguin (white & black marble veins)
    put(img, 4, 17, white[3])
    put(img, 5, 18, white[3])
    put(img, 3, 20, white[3])
    put(img, 9, 16, kuro[5])
    put(img, 8, 18, kuro[4])

    # Lower squat body taper (y=22..24)
    put(img, 2, 22, white[0])
    hline(img, 3, 4, 22, white[5])
    hline(img, 5, 6, 22, white[4])
    put(img, 7, 22, white[3])
    hline(img, 8, 9, 22, kuro[2])
    put(img, 10, 22, kuro[1])

    put(img, 3, 23, white[0])
    hline(img, 4, 6, 23, white[4])
    put(img, 7, 23, white[2])
    hline(img, 8, 10, 23, kuro[1])

    put(img, 3, 24, white[0])
    hline(img, 4, 7, 24, white[2])
    hline(img, 8, 10, 24, kuro[1])

    # Left penguin flat square marble feet (two stepped 3/4 square block feet)
    # Far-left flat square foot (x=1..5, y=24..27)
    hline(img, 1, 3, 24, white[0])
    put(img, 1, 25, white[0])
    hline(img, 2, 4, 25, white[6])
    put(img, 1, 26, white[0])
    hline(img, 2, 4, 26, white[3])
    hline(img, 1, 4, 27, white[0])

    # Near-front flat square foot (x=4..11, y=25..28)
    put(img, 4, 25, white[0])
    hline(img, 5, 8, 25, white[5])
    hline(img, 9, 10, 25, white[4])
    put(img, 11, 25, white[0])

    put(img, 4, 26, white[0])
    hline(img, 5, 8, 26, white[6])
    hline(img, 9, 10, 26, white[4])
    put(img, 11, 26, white[0])

    put(img, 4, 27, white[0])
    hline(img, 5, 8, 27, white[3])
    hline(img, 9, 10, 27, white[2])
    put(img, 11, 27, white[0])

    hline(img, 4, 11, 28, white[0])

    # 4. Right squat black-and-white marble penguin statue (x=20..30, y=9..28)
    # Straight vertical back at x=20 pressing flush against book's x=19 (shaded for top-left light)
    vline(img, 20, 10, 25, kuro[0])

    # Squat marble head (y=9..13) + carved marble beak pointing right (x=28..30, y=11..13)
    hline(img, 21, 25, 9, kuro[0])
    hline(img, 21, 22, 10, kuro[4])
    hline(img, 23, 24, 10, kuro[3])
    put(img, 25, 10, kuro[2])
    put(img, 26, 10, kuro[0])

    put(img, 21, 11, kuro[3])
    hline(img, 22, 23, 11, kuro[2])
    put(img, 24, 11, kuro[1])
    put(img, 25, 11, white[5])
    put(img, 26, 11, kuro[2])
    put(img, 27, 11, kuro[0])
    hline(img, 28, 29, 11, stone[0])

    put(img, 21, 12, kuro[3])
    hline(img, 22, 24, 12, kuro[2])
    put(img, 25, 12, kuro[1])
    put(img, 26, 12, white[4])
    put(img, 27, 12, white[5])
    put(img, 28, 12, stone[4])
    put(img, 29, 12, stone[3])
    put(img, 30, 12, stone[0])

    put(img, 21, 13, kuro[2])
    hline(img, 22, 23, 13, kuro[2])
    put(img, 24, 13, kuro[3])
    hline(img, 25, 26, 13, white[5])
    put(img, 27, 13, white[4])
    hline(img, 28, 29, 13, stone[0])

    # Squat plump body (y=14..24) with top-left lighting
    hline(img, 21, 22, 14, kuro[3])
    put(img, 23, 14, kuro[2])
    put(img, 24, 14, kuro[0])
    put(img, 25, 14, white[5])
    hline(img, 26, 27, 14, white[4])
    put(img, 28, 14, white[0])

    for y in range(15, 22):
        put(img, 21, y, kuro[3] if y <= 18 else kuro[2])
        put(img, 22, y, kuro[2] if y <= 19 else kuro[0])
        put(img, 23, y, kuro[2] if y <= 18 else kuro[1])
        put(img, 24, y, kuro[3] if y <= 17 else kuro[1])
        # White marble belly facing front-right
        put(img, 25, y, white[5] if y <= 19 else white[4])
        put(img, 26, y, white[5] if y <= 18 else white[4])
        put(img, 27, y, white[4] if y <= 18 else white[3])
        put(img, 28, y, white[3] if y <= 18 else white[2])
        put(img, 29, y, white[0])

    # Natural marble veining on right penguin
    put(img, 22, 16, kuro[4])
    put(img, 23, 18, kuro[4])
    put(img, 26, 17, white[2])
    put(img, 27, 18, white[2])
    put(img, 28, 20, white[1])

    # Lower squat body taper (y=22..24)
    put(img, 21, 22, kuro[2])
    hline(img, 22, 23, 22, kuro[1])
    put(img, 24, 22, white[3])
    hline(img, 25, 26, 22, white[4])
    hline(img, 27, 28, 22, white[3])
    put(img, 29, 22, white[0])

    hline(img, 21, 23, 23, kuro[1])
    put(img, 24, 23, white[2])
    hline(img, 25, 27, 23, white[3])
    put(img, 28, 23, white[0])

    hline(img, 21, 23, 24, kuro[1])
    hline(img, 24, 27, 24, white[2])
    put(img, 28, 24, white[0])

    # Right penguin flat square marble feet
    # Far-right flat square foot (x=26..30, y=24..27)
    hline(img, 28, 30, 24, white[0])
    hline(img, 27, 29, 25, white[4])
    put(img, 30, 25, white[0])
    hline(img, 27, 29, 26, white[2])
    put(img, 30, 26, white[0])
    hline(img, 27, 30, 27, white[0])

    # Near-front flat square foot (x=20..27, y=25..28)
    put(img, 20, 25, white[0])
    hline(img, 21, 22, 25, white[4])
    hline(img, 23, 26, 25, white[5])
    put(img, 27, 25, white[0])

    put(img, 20, 26, white[0])
    hline(img, 21, 24, 26, white[5])
    hline(img, 25, 26, 26, white[4])
    put(img, 27, 26, white[0])

    put(img, 20, 27, white[0])
    hline(img, 21, 24, 27, white[3])
    hline(img, 25, 26, 27, white[2])
    put(img, 27, 27, white[0])

    hline(img, 20, 27, 28, white[0])

    return img


def draw_flap_case() -> Image.Image:
    """32x32 low ocher manuscript box with four stiff outward-folded leather flaps,
    exposing the cream page block and dark red cover of one large bound play."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    yellow = PAL["yellow"]
    red = PAL["red"]
    cream = PAL["cream"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadows under flaps and low box
    hline(img, 3, 8, 22, ink[0])
    put(img, 2, 22, ink[1])
    hline(img, 23, 28, 22, ink[0])
    put(img, 29, 22, ink[1])

    hline(img, 8, 10, 24, ink[0])
    put(img, 7, 24, ink[1])
    hline(img, 21, 23, 24, ink[0])
    put(img, 24, 24, ink[1])

    hline(img, 11, 20, 30, ink[0])
    put(img, 10, 30, ink[1])
    put(img, 21, 30, ink[1])
    put(img, 21, 29, ink[1])

    # 2. North (back) stiff leather flap folded outward (x=9..22, y=2..7)
    hline(img, 11, 20, 2, yellow[0])
    put(img, 10, 3, yellow[0])
    hline(img, 11, 17, 3, yellow[5])
    hline(img, 18, 20, 3, yellow[4])
    put(img, 21, 3, yellow[0])

    put(img, 10, 4, yellow[0])
    put(img, 11, 4, yellow[5])
    hline(img, 12, 19, 4, yellow[4])
    put(img, 20, 4, yellow[3])
    put(img, 21, 4, yellow[0])
    # Leather strap slot / brass eyelet on back flap
    put(img, 15, 4, yellow[1])
    put(img, 16, 4, yellow[5])

    put(img, 9, 5, yellow[0])
    put(img, 10, 5, yellow[5])
    put(img, 11, 5, yellow[3])
    hline(img, 12, 19, 5, yellow[4])
    put(img, 20, 5, yellow[2])
    put(img, 21, 5, yellow[3])
    put(img, 22, 5, yellow[0])

    put(img, 9, 6, yellow[0])
    put(img, 10, 6, yellow[4])
    hline(img, 11, 19, 6, yellow[3])
    hline(img, 20, 21, 6, yellow[2])
    put(img, 22, 6, yellow[0])

    put(img, 9, 7, yellow[0])
    hline(img, 10, 21, 7, yellow[2])
    put(img, 22, 7, yellow[0])

    # 3. West (left) stiff leather flap folded outward (x=1..7, y=9..21)
    hline(img, 5, 7, 9, yellow[0])
    hline(img, 3, 4, 10, yellow[0])
    hline(img, 5, 7, 10, yellow[5])
    put(img, 2, 11, yellow[0])
    hline(img, 3, 4, 11, yellow[5])
    hline(img, 5, 6, 11, yellow[4])
    put(img, 7, 11, yellow[2])

    for y in range(12, 18):
        put(img, 1, y, yellow[0])
        put(img, 2, y, yellow[5])
        put(img, 3, y, yellow[3])  # tooled inset border line
        hline(img, 4, 6, y, yellow[4])
        put(img, 7, y, yellow[2])  # hinge fold crease
    # Side clasp slit on left flap
    put(img, 3, 14, yellow[1])
    put(img, 3, 15, yellow[5])

    put(img, 1, 18, yellow[0])
    hline(img, 2, 3, 18, yellow[4])
    hline(img, 4, 6, 18, yellow[3])
    put(img, 7, 18, yellow[2])

    # Stiff front bevel + 2px leather thickness on left flap (y=19..21)
    put(img, 2, 19, yellow[0])
    hline(img, 3, 6, 19, yellow[4])
    put(img, 7, 19, yellow[3])

    put(img, 2, 20, yellow[0])
    hline(img, 3, 6, 20, yellow[2])
    put(img, 7, 20, yellow[1])

    hline(img, 3, 7, 21, yellow[0])

    # 4. East (right) stiff leather flap folded outward (x=24..30, y=9..21)
    hline(img, 24, 26, 9, yellow[0])
    hline(img, 24, 26, 10, yellow[4])
    hline(img, 27, 28, 10, yellow[0])
    put(img, 24, 11, yellow[1])
    hline(img, 25, 26, 11, yellow[3])
    hline(img, 27, 28, 11, yellow[4])
    put(img, 29, 11, yellow[0])

    for y in range(12, 18):
        put(img, 24, y, yellow[1])  # shaded hinge fold crease
        hline(img, 25, 27, y, yellow[3])
        put(img, 28, y, yellow[2])  # tooled inset border line
        put(img, 29, y, yellow[3] if y <= 14 else yellow[2])
        put(img, 30, y, yellow[0])
    # Side clasp tab detail on right flap
    put(img, 28, 14, yellow[4])
    put(img, 28, 15, yellow[1])

    put(img, 24, 18, yellow[1])
    hline(img, 25, 29, 18, yellow[2])
    put(img, 30, 18, yellow[0])

    # Stiff front bevel + 2px leather thickness on right flap (y=19..21)
    hline(img, 24, 28, 19, yellow[3])
    put(img, 29, 19, yellow[0])

    hline(img, 24, 28, 20, yellow[1])
    put(img, 29, 20, yellow[0])

    hline(img, 24, 28, 21, yellow[0])

    # 5. Low ocher manuscript box tray (x=8..23, y=8..23)
    rect(img, 8, 8, 23, 23, yellow[0])
    # Back rim (y=8)
    hline(img, 9, 16, 8, yellow[5])
    hline(img, 17, 22, 8, yellow[4])
    # Left & right raised box walls
    vline(img, 8, 9, 15, yellow[5])
    vline(img, 8, 16, 21, yellow[4])
    vline(img, 23, 9, 15, yellow[3])
    vline(img, 23, 16, 21, yellow[2])
    # Deep interior box recess lining (x=9..22, y=9..20)
    rect(img, 9, 9, 22, 20, yellow[0])
    vline(img, 22, 9, 20, yellow[1])
    # Low front wall of manuscript box (y=21..23, visible flanking front flap)
    hline(img, 8, 15, 21, yellow[4])
    hline(img, 16, 23, 21, yellow[2])
    put(img, 9, 22, yellow[2])
    put(img, 22, 22, yellow[1])

    # 6. South (front) stiff leather flap folded forward (x=9..22, y=22..29)
    put(img, 9, 22, yellow[0])
    hline(img, 10, 21, 22, yellow[1])
    put(img, 22, 22, yellow[0])

    put(img, 9, 23, yellow[0])
    hline(img, 10, 15, 23, yellow[4])
    hline(img, 16, 21, 23, yellow[3])
    put(img, 22, 23, yellow[0])

    put(img, 9, 24, yellow[0])
    put(img, 10, 24, yellow[4])
    put(img, 11, 24, yellow[2])
    hline(img, 12, 19, 24, yellow[3])
    hline(img, 20, 21, 24, yellow[2])
    put(img, 22, 24, yellow[0])

    put(img, 10, 25, yellow[0])
    put(img, 11, 25, yellow[4])
    hline(img, 12, 19, 25, yellow[3])
    put(img, 20, 25, yellow[2])
    put(img, 21, 25, yellow[0])
    # Brass toggle button clasp on front flap
    put(img, 15, 25, yellow[5])
    put(img, 16, 25, yellow[1])

    put(img, 10, 26, yellow[0])
    put(img, 11, 26, yellow[4])
    hline(img, 12, 16, 26, yellow[3])
    hline(img, 17, 20, 26, yellow[2])
    put(img, 21, 26, yellow[0])

    # Front flap bevel + stiff front thickness face (y=27..29)
    put(img, 11, 27, yellow[0])
    hline(img, 12, 16, 27, yellow[4])
    hline(img, 17, 19, 27, yellow[3])
    put(img, 20, 27, yellow[0])

    put(img, 11, 28, yellow[0])
    hline(img, 12, 16, 28, yellow[2])
    hline(img, 17, 19, 28, yellow[1])
    put(img, 20, 28, yellow[0])

    hline(img, 11, 20, 29, yellow[0])

    # 7. Large bound play inside box (x=10..21, y=9..20): dark red cover + thick cream page block
    # Spine along left side (x=10..11, y=9..20)
    vline(img, 10, 10, 20, red[0])
    vline(img, 11, 10, 16, red[3])
    vline(img, 11, 17, 19, red[1])
    put(img, 11, 20, red[0])
    # Gold binding bands on play spine
    put(img, 11, 11, yellow[4])
    put(img, 11, 14, yellow[4])

    # Dark red upper cover board (x=11..19, y=9..16)
    hline(img, 11, 19, 9, red[0])
    hline(img, 12, 18, 10, red[3])
    vline(img, 19, 10, 16, red[0])

    for y in range(11, 16):
        hline(img, 12, 15, y, red[2])
        hline(img, 16, 18, y, red[1])
    put(img, 12, 11, red[3])
    put(img, 13, 11, red[3])

    # Embossed gilt play title/ornament on dark red cover
    put(img, 14, 12, yellow[5])
    put(img, 15, 12, yellow[4])
    put(img, 16, 12, yellow[3])
    put(img, 14, 14, yellow[4])
    put(img, 15, 14, yellow[3])

    # Front overhanging lip of dark red upper board (y=16)
    hline(img, 12, 19, 16, red[0])

    # Exposed thick cream page block: right fore-edge (x=20..21, y=10..16) + front face (x=12..21, y=17..19)
    put(img, 20, 10, cream[1])
    put(img, 21, 10, cream[0])
    for y in range(11, 17):
        put(img, 20, y, cream[6] if y % 2 == 1 else cream[5])
        put(img, 21, y, cream[4] if y % 2 == 1 else cream[3])

    # Front 3px-tall cream page block stack (y=17..19, x=12..21)
    hline(img, 12, 17, 17, cream[4])
    hline(img, 18, 19, 17, cream[3])
    put(img, 20, 17, cream[5])
    put(img, 21, 17, cream[3])

    hline(img, 12, 16, 18, cream[6])
    hline(img, 17, 19, 18, cream[5])
    put(img, 20, 18, cream[4])
    put(img, 21, 18, cream[3])

    hline(img, 12, 15, 19, cream[5])
    hline(img, 16, 18, 19, cream[4])
    hline(img, 19, 21, 19, cream[3])

    # Lower dark red cover board peeking below cream page block (y=20, x=12..21)
    hline(img, 12, 19, 20, red[1])
    hline(img, 20, 21, 20, red[0])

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
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-tortoiseshell-desk", (48, 32), draw_tortoiseshell_desk()),
        ("fa-library-swan-bookends", (32, 32), draw_swan_bookends()),
        ("fa-library-flap-case", (32, 32), draw_flap_case()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()