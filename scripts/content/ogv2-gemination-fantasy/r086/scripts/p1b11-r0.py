import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


def put(px, x: int, y: int, color: tuple[int, int, int, int], w: int = 48, h: int = 32) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hline(px, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(px, x, y, color)


def draw_keg_sledge() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    red = PAL["red"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    maple = PAL["maple"]
    orange = PAL["orange"]
    asphalt = PAL["asphalt"]

    # ------------------------------------------------------------------
    # 1. Opaque soft contact shadow & undercarriage ground shadow
    # ------------------------------------------------------------------
    # Under near runner shoe (y=30)
    put(px, 2, 30, asphalt[2])
    hline(px, 3, 5, 30, asphalt[1])
    hline(px, 6, 37, 30, asphalt[0])
    hline(px, 38, 40, 30, asphalt[1])
    put(px, 41, 30, asphalt[2])
    put(px, 40, 29, asphalt[1])
    put(px, 41, 29, asphalt[2])

    # Undercarriage ground shadow visible in the open slot under the sled deck (y=24..25)
    hline(px, 4, 36, 25, asphalt[2])
    hline(px, 6, 35, 25, asphalt[1])
    hline(px, 11, 27, 25, asphalt[0])
    hline(px, 11, 27, 24, red[0])  # glimpse of far runner/cross-rail in deep shadow

    # Contact shadow under far runner toe
    hline(px, 35, 37, 22, asphalt[2])
    put(px, 38, 21, asphalt[2])

    # ------------------------------------------------------------------
    # 2. Far sled runner (rear heel + front upturned scroll curl)
    # ------------------------------------------------------------------
    # Rear upturned heel peeking out behind left side of sled deck
    far_heel = [
        (2, 16, red[0]), (3, 16, red[0]),
        (2, 17, red[0]), (3, 17, red[3]), (4, 17, red[0]),
        (2, 18, steel[0]), (3, 18, red[2]), (4, 18, red[1]),
        (3, 19, steel[0]), (4, 19, steel[1]),
    ]
    for x, y, c in far_heel:
        put(px, x, y, c)

    # Front upturned runner curl (back runner in 3/4 view, x=35..43, y=7..21)
    far_curl = [
        # Scroll tip at top
        (40, 7, red[0]), (41, 7, red[0]),
        (39, 8, red[0]), (40, 8, red[4]), (41, 8, red[3]), (42, 8, red[0]),
        (39, 9, red[0]), (40, 9, red[1]), (41, 9, red[2]), (42, 9, steel[0]),
        # Descending curved runner & steel outer shoe
        (40, 10, red[0]), (41, 10, red[3]), (42, 10, steel[2]), (43, 10, steel[0]),
        (40, 11, red[0]), (41, 11, red[2]), (42, 11, steel[2]), (43, 11, steel[0]),
        (40, 12, red[0]), (41, 12, red[2]), (42, 12, steel[1]), (43, 12, steel[0]),
        (39, 13, red[0]), (40, 13, red[3]), (41, 13, red[1]), (42, 13, steel[1]), (43, 13, steel[0]),
        (39, 14, red[0]), (40, 14, red[2]), (41, 14, steel[2]), (42, 14, steel[0]),
        (38, 15, red[0]), (39, 15, red[3]), (40, 15, red[1]), (41, 15, steel[1]), (42, 15, steel[0]),
        (38, 16, red[0]), (39, 16, red[2]), (40, 16, steel[2]), (41, 16, steel[0]),
        (38, 17, red[0]), (39, 17, red[2]), (40, 17, steel[1]), (41, 17, steel[0]),
        (37, 18, red[0]), (38, 18, red[2]), (39, 18, steel[1]), (40, 18, steel[0]),
        (35, 19, red[0]), (36, 19, red[0]), (37, 19, red[2]), (38, 19, steel[1]), (39, 19, steel[0]),
        (35, 20, red[1]), (36, 20, steel[1]), (37, 20, steel[1]), (38, 20, steel[0]),
        (35, 21, steel[0]), (36, 21, steel[0]), (37, 21, steel[0]),
    ]
    for x, y, c in far_curl:
        put(px, x, y, c)

    # ------------------------------------------------------------------
    # 3. Short red sled deck (3/4 top plane y=12..21 + front side rail y=22..23)
    # ------------------------------------------------------------------
    for y in range(12, 22):
        t = (y - 12) / 9.0
        xl = int(round(5 - 2 * t))
        xr = int(round(34 + 2 * t))

        for x in range(xl, xr + 1):
            if y == 12 or x == xl or x == xr:
                put(px, x, y, red[0])
            elif y in (15, 18):
                # Horizontal plank seams across the red sled bed
                c = red[1] if x < 28 else red[0]
                put(px, x, y, c)
            elif y == 21:
                # Lit front bevel of top deck plane
                if x < 11:
                    put(px, x, y, red[5] if x in (5, 6) else red[4])
                elif x < 27:
                    put(px, x, y, red[3])
                else:
                    put(px, x, y, red[2])
            else:
                # Main top-plane red planks with top-left illumination & keg cast shadow
                if x <= xl + 1:
                    put(px, x, y, red[4])
                elif x < 10:
                    put(px, x, y, red[4] if y < 17 else red[3])
                elif 26 <= x <= 32 and 15 <= y <= 20:
                    put(px, x, y, red[1])  # ambient/cast shadow right of keg
                elif x >= xr - 1:
                    put(px, x, y, red[2])
                else:
                    put(px, x, y, red[3])

        # Subtle wood grain knots/streaks on visible ends of red planks
        if y in (13, 16, 19):
            put(px, xl + 2, y, red[5] if y == 13 else red[4])
            if xr - 2 > 30:
                put(px, xr - 2, y, red[2])

    # Front thickness rail of sled deck (y=22..23, x=3..36)
    draw.rectangle([3, 22, 36, 23], fill=red[0])
    for x in range(4, 36):
        if x < 12:
            put(px, x, 22, red[3])
        elif x < 26:
            put(px, x, 22, red[2])
        else:
            put(px, x, 22, red[1])

    # Right end-grain thickness of sled deck along sloped edge
    for y in range(13, 22):
        t = (y - 12) / 9.0
        xr = int(round(34 + 2 * t))
        put(px, xr, y + 1, red[1])
        put(px, xr, min(23, y + 2), red[0])

    # Steel corner hardware straps on sled deck corners
    put(px, 5, 13, steel[4])
    put(px, 4, 21, steel[4])
    put(px, 4, 22, steel[2])
    put(px, 35, 21, steel[3])
    put(px, 35, 22, steel[1])

    # ------------------------------------------------------------------
    # 4. Near sled bolsters, iron brace & near upturned runner
    # ------------------------------------------------------------------
    # Left bolster stanchion (x=7..10, y=24..25)
    for y in (24, 25):
        put(px, 7, y, red[0])
        put(px, 8, y, red[3])
        put(px, 9, y, red[2])
        put(px, 10, y, red[0])
    put(px, 8, 24, steel[4])

    # Right bolster stanchion (x=28..31, y=24..25)
    for y in (24, 25):
        put(px, 28, y, red[0])
        put(px, 29, y, red[2])
        put(px, 30, y, red[1])
        put(px, 31, y, red[0])
    put(px, 29, 24, steel[3])

    # Diagonal wrought-iron front runner brace
    brace = [
        (34, 24, steel[2]), (35, 24, steel[3]),
        (35, 25, steel[0]), (36, 25, steel[2]),
        (37, 26, steel[2]),
    ]
    for x, y, c in brace:
        put(px, x, y, c)

    # Near runner rear upturned heel (x=1..4, y=24..29)
    near_heel = [
        (1, 24, red[0]), (2, 24, red[0]),
        (1, 25, red[0]), (2, 25, red[4]), (3, 25, red[0]),
        (1, 26, steel[0]), (2, 26, red[3]), (3, 26, red[3]), (4, 26, red[0]),
        (2, 27, steel[2]), (3, 27, red[3]), (4, 27, red[3]),
        (2, 28, steel[0]), (3, 28, steel[3]), (4, 28, steel[3]),
        (3, 29, steel[0]), (4, 29, steel[0]),
    ]
    for x, y, c in near_heel:
        put(px, x, y, c)

    # Near runner main horizontal beam & steel bottom shoe (x=5..37, y=26..29)
    for x in range(5, 38):
        put(px, x, 26, red[0])
        put(px, x, 27, red[3] if x < 22 else red[2])
        put(px, x, 28, steel[3] if x < 20 else steel[2])
        put(px, x, 29, steel[0])
    # Clean mortise joints under bolsters
    put(px, 8, 26, red[2])
    put(px, 9, 26, red[1])
    put(px, 29, 26, red[1])
    put(px, 30, 26, red[1])

    # Near runner front upturned scroll curl (x=38..45, y=15..29)
    near_curl = [
        (42, 15, red[0]), (43, 15, red[0]),
        (41, 16, red[0]), (42, 16, red[5]), (43, 16, red[4]), (44, 16, red[0]),
        (41, 17, red[0]), (42, 17, red[2]), (43, 17, red[3]), (44, 17, steel[0]),
        (42, 18, red[0]), (43, 18, red[4]), (44, 18, steel[3]), (45, 18, steel[0]),
        (42, 19, red[0]), (43, 19, red[3]), (44, 19, steel[3]), (45, 19, steel[0]),
        (42, 20, red[0]), (43, 20, red[3]), (44, 20, steel[2]), (45, 20, steel[0]),
        (41, 21, red[0]), (42, 21, red[3]), (43, 21, red[2]), (44, 21, steel[2]), (45, 21, steel[0]),
        (41, 22, red[0]), (42, 22, red[2]), (43, 22, steel[2]), (44, 22, steel[0]),
        (40, 23, red[0]), (41, 23, red[3]), (42, 23, red[1]), (43, 23, steel[2]), (44, 23, steel[0]),
        (40, 24, red[0]), (41, 24, red[2]), (42, 24, steel[2]), (43, 24, steel[0]),
        (39, 25, red[0]), (40, 25, red[2]), (41, 25, red[1]), (42, 25, steel[1]), (43, 25, steel[0]),
        (38, 26, red[0]), (39, 26, red[2]), (40, 26, steel[2]), (41, 26, steel[1]), (42, 26, steel[0]),
        (38, 27, red[2]), (39, 27, steel[2]), (40, 27, steel[1]), (41, 27, steel[0]),
        (38, 28, steel[2]), (39, 28, steel[1]), (40, 28, steel[0]),
        (38, 29, steel[0]), (39, 29, steel[0]),
    ]
    for x, y, c in near_curl:
        put(px, x, y, c)

    # ------------------------------------------------------------------
    # 5. Darkwood cradle chocks securing the keg on the sled deck
    # ------------------------------------------------------------------
    chocks = [
        (7, 18, darkwood[0]), (8, 18, darkwood[3]),
        (6, 19, darkwood[0]), (7, 19, darkwood[3]), (8, 19, darkwood[2]),
        (6, 20, darkwood[0]), (7, 20, darkwood[0]), (8, 20, darkwood[0]),
        (29, 18, darkwood[1]), (30, 18, darkwood[0]),
        (29, 19, darkwood[1]), (30, 19, darkwood[1]), (31, 19, darkwood[0]),
        (29, 20, darkwood[0]), (30, 20, darkwood[0]), (31, 20, darkwood[0]),
    ]
    for x, y, c in chocks:
        put(px, x, y, c)

    # ------------------------------------------------------------------
    # 6. Upright squat maple-syrup keg (x=7..30, y=2..20)
    # ------------------------------------------------------------------
    keg_spans = {
        2: (14, 23),
        3: (11, 26),
        4: (9, 28),
        5: (8, 29),
        6: (8, 29),
        7: (8, 29),
        8: (8, 29),
        9: (8, 29),
        10: (7, 30),
        11: (7, 30),
        12: (7, 30),
        13: (7, 30),
        14: (7, 30),
        15: (7, 30),
        16: (8, 29),
        17: (8, 29),
        18: (9, 28),
        19: (11, 26),
        20: (14, 23),
    }

    # Base cylindrical stave body & outline
    stave_seams = {10, 14, 19, 23, 27}
    for y, (xl, xr) in keg_spans.items():
        for x in range(xl, xr + 1):
            if y == 2 or y == 20 or x == xl or x == xr:
                put(px, x, y, wood[0])
                continue
            # Ensure continuous 1px outline along curved top/bottom corners
            prev_span = keg_spans.get(y - 1)
            next_span = keg_spans.get(y + 1)
            if prev_span and (x < prev_span[0] or x > prev_span[1]):
                put(px, x, y, wood[0])
                continue
            if next_span and (x < next_span[0] or x > next_span[1]):
                put(px, x, y, wood[0])
                continue

            # Cylindrical stave shading (light from top-left)
            if x <= 9:
                shade = 4
            elif x <= 13:
                shade = 6 if (x in (11, 12) and 9 <= y <= 16) else 5
            elif x <= 18:
                shade = 5 if y <= 12 else 4
            elif x <= 23:
                shade = 3
            elif x <= 26:
                shade = 2
            else:
                shade = 1

            if x in stave_seams and y >= 9:
                shade = max(1, shade - 1)

            put(px, x, y, wood[shade])

    # Top plane of squat keg: raised chine rim + recessed wooden lid (y=3..9, ~42% of height)
    lid_spans = {
        3: (14, 23),
        4: (11, 26),
        5: (9, 28),
        6: (9, 28),
        7: (10, 27),
        8: (11, 26),
    }
    for y, (xl, xr) in lid_spans.items():
        for x in range(xl, xr + 1):
            if y == 3:
                put(px, x, y, wood[6] if x <= 19 else wood[5])
            elif y == 4:
                if x <= 13:
                    put(px, x, y, wood[6])
                elif x >= 24:
                    put(px, x, y, wood[4])
                else:
                    # Inner back shadow of recessed lid
                    put(px, x, y, wood[2] if x <= 19 else wood[3])
            elif y in (5, 6, 7):
                if x <= xl + 1:
                    put(px, x, y, wood[6] if y == 5 else wood[5])
                elif x >= xr - 1:
                    put(px, x, y, wood[3])
                else:
                    # Recessed horizontal lid planks
                    if y == 6:
                        put(px, x, y, wood[3] if x > 22 else wood[4])
                    else:
                        put(px, x, y, wood[5] if x <= 20 else wood[4])
            elif y == 8:
                # Front raised chine lip
                if x <= 16:
                    put(px, x, y, wood[6] if x in (12, 13, 14) else wood[5])
                elif x <= 22:
                    put(px, x, y, wood[4])
                else:
                    put(px, x, y, wood[3])

    # Front shadow directly underneath the keg's top chine rim
    for x in range(11, 27):
        y_lip = 9 if 14 <= x <= 23 else 8
        if y_lip == 9:
            put(px, x, 9, wood[2] if x <= 19 else wood[1])

    # Two curved steel hoops wrapping the squat keg in 3/4 perspective
    def hoop_drop(x: int) -> int:
        d = abs(x - 18.5)
        if d <= 4.5:
            return 3
        if d <= 7.5:
            return 2
        if d <= 9.5:
            return 1
        return 0

    for base_y in (8, 15):
        for x in range(7, 31):
            y0 = base_y + hoop_drop(x)
            for dy in (0, 1):
                yy = y0 + dy
                xl, xr = keg_spans.get(yy, (99, -1))
                if xl <= x <= xr:
                    if x == xl or x == xr:
                        put(px, x, yy, steel[0])
                    else:
                        if x <= 10:
                            c = steel[4] if dy == 0 else steel[2]
                        elif x <= 14:
                            c = steel[5] if dy == 0 else steel[3]
                        elif x <= 20:
                            c = steel[4] if dy == 0 else steel[2]
                        elif x <= 25:
                            c = steel[3] if dy == 0 else steel[1]
                        else:
                            c = steel[2] if dy == 0 else steel[1]
                        put(px, x, yy, c)
        # Metallic rivets on hoops
        put(px, 12, base_y + 2, steel[6])
        put(px, 24, base_y + 2, steel[4])

    # Cream parchment barrel label with crisp crimson maple leaf on front staves (x=15..21, y=13..17)
    for y in range(13, 18):
        for x in range(15, 22):
            if x == 21 or y == 17:
                put(px, x, y, cream[2] if (x == 21 or x >= 19) else cream[3])
            elif x <= 17 and y <= 15:
                put(px, x, y, cream[5])
            else:
                put(px, x, y, cream[4])

    maple_leaf = [
        (18, 13, maple[3]),
        (16, 14, maple[4]), (17, 14, maple[3]), (18, 14, maple[2]), (19, 14, maple[3]), (20, 14, maple[3]),
        (17, 15, maple[3]), (18, 15, maple[2]), (19, 15, maple[2]),
        (18, 16, maple[1]),
    ]
    for x, y, c in maple_leaf:
        put(px, x, y, c)

    # Wide bung on the top lid (x=15..22, y=4..7) + subtle amber syrup glaze
    bung_pixels = [
        (16, 4, straw[0]), (17, 4, straw[5]), (18, 4, straw[5]), (19, 4, straw[4]), (20, 4, straw[3]), (21, 4, straw[0]),
        (15, 5, straw[0]), (16, 5, straw[5]), (17, 5, straw[4]), (18, 5, straw[4]), (19, 5, straw[4]), (20, 5, straw[3]), (21, 5, straw[2]), (22, 5, straw[0]),
        (15, 6, straw[0]), (16, 6, straw[2]), (17, 6, straw[2]), (18, 6, straw[2]), (19, 6, straw[1]), (20, 6, straw[1]), (21, 6, straw[1]), (22, 6, straw[0]),
        (16, 7, straw[0]), (17, 7, straw[0]), (18, 7, straw[0]), (19, 7, straw[0]), (20, 7, straw[0]), (21, 7, straw[0]),
        (22, 7, orange[2]), (23, 6, orange[1]),
    ]
    for x, y, c in bung_pixels:
        put(px, x, y, c)

    # ------------------------------------------------------------------
    # 7. Turned wooden tap projecting between the upturned runners
    # ------------------------------------------------------------------
    tap_pixels = [
        # T-handle stopcock on top (x=31..35, y=9..11)
        (32, 9, cedar[0]), (33, 9, cedar[0]), (34, 9, cedar[0]),
        (31, 10, cedar[0]), (32, 10, cedar[6]), (33, 10, cedar[5]), (34, 10, cedar[4]), (35, 10, cedar[0]),
        (32, 11, cedar[0]), (33, 11, cedar[4]), (34, 11, cedar[0]),
        # Mounting collar & horizontal wooden spigot barrel (x=28..36, y=12..15)
        (28, 12, cedar[0]), (29, 12, cedar[0]), (30, 12, cedar[0]), (31, 12, cedar[0]), (32, 12, cedar[0]),
        (33, 12, cedar[4]), (34, 12, cedar[0]), (35, 12, cedar[0]),
        (28, 13, cedar[0]), (29, 13, cedar[4]), (30, 13, cedar[6]), (31, 13, cedar[6]), (32, 13, cedar[5]),
        (33, 13, cedar[5]), (34, 13, cedar[5]), (35, 13, cedar[4]), (36, 13, cedar[0]),
        (28, 14, cedar[0]), (29, 14, cedar[2]), (30, 14, cedar[4]), (31, 14, cedar[3]), (32, 14, cedar[3]),
        (33, 14, cedar[3]), (34, 14, cedar[3]), (35, 14, cedar[2]), (36, 14, cedar[0]),
        (28, 15, cedar[0]), (29, 15, cedar[0]), (30, 15, cedar[0]), (31, 15, cedar[0]), (32, 15, cedar[0]),
        (33, 15, cedar[0]), (34, 15, cedar[3]), (35, 15, cedar[2]), (36, 15, cedar[0]),
        # Downward projecting spout nozzle & golden maple-syrup droplet
        (33, 16, cedar[0]), (34, 16, cedar[3]), (35, 16, cedar[1]), (36, 16, cedar[0]),
        (34, 17, cedar[0]), (35, 17, orange[3]), (36, 17, cedar[0]),
    ]
    for x, y, c in tap_pixels:
        put(px, x, y, c)

    return img


def validate_sprite(
    img: Image.Image,
    expected_size: tuple[int, int],
    allowed_rgb: set[tuple[int, int, int]],
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(
                    f"Pixel at ({x}, {y}) has RGB #{r:02x}{g:02x}{b:02x} outside locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Output directory path required as sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-lodge-maple-syrup-keg-sledge"
    img = draw_keg_sledge()
    validate_sprite(img, (48, 32), ALLOWED_RGB)
    img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()