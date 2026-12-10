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
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put_px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put_px(img, x, y, color)


def fill_rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_desert_scarab_statue() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cr = PAL["cream"]
    ch = PAL["cha"]
    yl = PAL["yellow"]
    ink = PAL["ink"]
    pv = PAL["pavement"]

    # 1. Opaque contact shadow beneath sandstone plinth (top-left light -> shifted bottom-right)
    hline(img, 4, 28, 30, ink[0])
    put_px(img, 3, 30, pv[0])
    put_px(img, 29, 30, pv[0])
    put_px(img, 29, 29, ink[0])
    vline(img, 30, 27, 29, pv[0])

    # 2. Sandstone plinth: top plane (y=14..21) + cornice + carved front face + base foot (y=22..29)
    hline(img, 5, 26, 14, cr[0])
    put_px(img, 4, 15, cr[0])
    hline(img, 5, 15, 15, cr[5])
    hline(img, 16, 26, 15, cr[4])
    put_px(img, 27, 15, cr[0])

    for y in range(16, 22):
        put_px(img, 3, y, cr[0])
        put_px(img, 28, y, cr[0])
        put_px(img, 4, y, cr[5])
        for x in range(5, 28):
            if x <= 14:
                c = cr[4]
            elif x <= 23:
                c = cr[3]
            else:
                c = cr[2]
            put_px(img, x, y, c)

    # Sandstone top masonry joints & cast shadow from statue/ball
    vline(img, 7, 18, 21, cr[3])
    put_px(img, 8, 19, cr[5])
    vline(img, 24, 16, 19, cr[1])
    fill_rect(img, 7, 15, 24, 19, cr[2])
    fill_rect(img, 16, 16, 25, 20, cr[1])
    hline(img, 11, 21, 21, cr[1])

    # Plinth upper cornice lip (y=22..23, x=2..29)
    put_px(img, 2, 22, cr[0])
    hline(img, 3, 13, 22, cr[6])
    hline(img, 14, 21, 22, cr[5])
    hline(img, 22, 26, 22, cr[4])
    hline(img, 27, 28, 22, cr[3])
    put_px(img, 29, 22, cr[0])

    put_px(img, 2, 23, cr[0])
    hline(img, 3, 11, 23, cr[3])
    hline(img, 12, 21, 23, cr[2])
    hline(img, 22, 28, 23, cr[1])
    put_px(img, 29, 23, cr[0])

    # Plinth chiseled front face (y=24..27, x=3..28)
    for y in range(24, 28):
        put_px(img, 3, y, cr[0])
        put_px(img, 28, y, cr[0])

    put_px(img, 4, 24, cr[4])
    hline(img, 5, 14, 24, cr[2])
    hline(img, 15, 27, 24, cr[1])

    for y in range(25, 28):
        put_px(img, 4, y, cr[5])
        put_px(img, 5, y, cr[4])
        put_px(img, 6, y, cr[2])
        hline(img, 7, 15, y, cr[3])
        hline(img, 16, 24, y, cr[2])
        put_px(img, 25, y, cr[1])
        put_px(img, 26, y, cr[3])
        put_px(img, 27, y, cr[2])

    # Carved winged-sun motif on plinth front face
    hline(img, 9, 13, 25, cr[5])
    hline(img, 10, 13, 26, cr[1])
    fill_rect(img, 15, 25, 16, 26, cr[5])
    put_px(img, 16, 26, cr[4])
    hline(img, 15, 16, 27, cr[1])
    hline(img, 18, 22, 25, cr[4])
    hline(img, 18, 21, 26, cr[1])

    # Plinth base step (y=28..29)
    put_px(img, 2, 28, cr[0])
    hline(img, 3, 12, 28, cr[5])
    hline(img, 13, 20, 28, cr[4])
    hline(img, 21, 26, 28, cr[3])
    hline(img, 27, 28, 28, cr[2])
    put_px(img, 29, 28, cr[0])
    hline(img, 3, 28, 29, cr[0])

    # 3. Broad bronze scarab statue: hind/mid legs anchored onto plinth
    # Hind legs (y=6..15)
    for y in range(7, 15):
        put_px(img, 4, y, ch[0])
        put_px(img, 5, y, ch[5] if y <= 10 else ch[4])
        put_px(img, 26, y, ch[2] if y <= 10 else ch[1])
        put_px(img, 27, y, ch[0])
    put_px(img, 5, 6, ch[0])
    put_px(img, 26, 6, ch[0])
    hline(img, 4, 6, 15, ch[0])
    hline(img, 25, 27, 15, ch[0])

    # Mid legs gripping plinth sides (y=12..17)
    for y, xl in [(12, 4), (13, 3), (14, 3), (15, 3), (16, 4)]:
        put_px(img, xl, y, ch[0])
        put_px(img, xl + 1, y, ch[6] if y <= 14 else ch[5])
        put_px(img, xl + 2, y, ch[4])
        xr = 31 - xl
        put_px(img, xr, y, ch[0])
        put_px(img, xr - 1, y, ch[2] if y <= 14 else ch[1])
        put_px(img, xr - 2, y, ch[3])
    hline(img, 4, 6, 17, ch[0])
    hline(img, 25, 27, 17, ch[0])

    # Broad domed bronze elytra (wing-cases, y=2..9, x=6..25)
    elytra_spans = {
        2: (11, 20),
        3: (8, 23),
        4: (7, 24),
        5: (6, 25),
        6: (6, 25),
        7: (6, 25),
        8: (6, 25),
        9: (6, 25),
    }
    for y, (x1, x2) in elytra_spans.items():
        for x in range(x1, x2 + 1):
            is_border = (
                y == 2
                or x == x1
                or x == x2
                or (y == 3 and (x < 11 or x > 20))
                or (y == 4 and (x == 7 or x == 24))
            )
            if is_border:
                put_px(img, x, y, ch[0])
            elif x == 15:
                put_px(img, x, y, ch[1])  # central elytral suture
            elif x == 16:
                put_px(img, x, y, ch[5] if y <= 6 else ch[4])
            elif x < 15:
                dist = math.hypot(x - 10.2, (y - 4.8) * 1.2)
                if dist < 2.2:
                    c = ch[7]
                elif dist < 3.9:
                    c = ch[6]
                elif dist < 5.4:
                    c = ch[5]
                else:
                    c = ch[4]
                if x == 11 and 6 <= y <= 8:
                    c = ch[5]  # subtle bronze striation flute
                put_px(img, x, y, c)
            else:
                if x <= 18:
                    c = ch[4] if y <= 6 else ch[3]
                elif x <= 20:
                    c = ch[3]
                elif x <= 22:
                    c = ch[2]
                else:
                    c = ch[1]
                if x == 23 and 5 <= y <= 6:
                    c = ch[3]  # subtle metallic rim bounce
                put_px(img, x, y, c)

    # Transverse suture & broad convex pronotum (thoracic shield, y=9..13, x=5..26)
    for x in range(7, 25):
        sy = 9 if (x <= 10 or x >= 21) else 10
        put_px(img, x, sy, ch[1])

    pronotum_spans = {
        10: (5, 26),
        11: (5, 26),
        12: (6, 25),
        13: (8, 23),
    }
    for y, (x1, x2) in pronotum_spans.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or (y == 13 and (x <= 10 or x >= 21)):
                put_px(img, x, y, ch[0])
                continue
            if y == 10 and 11 <= x <= 20:
                continue  # preserve curved suture
            if x <= 11:
                c = ch[7] if (8 <= x <= 10 and y in (10, 11)) else ch[6]
            elif x <= 15:
                c = ch[5]
            elif x <= 19:
                c = ch[4] if y <= 11 else ch[3]
            elif x <= 22:
                c = ch[2]
            else:
                c = ch[1]
            put_px(img, x, y, c)

    # Scalloped scarab head / rayed clypeus behind top crown of sun ball (y=11..12, x=11..20)
    put_px(img, 11, 12, ch[6])
    put_px(img, 20, 12, ch[2])
    hline(img, 12, 15, 11, ch[6])
    hline(img, 16, 19, 11, ch[4])
    put_px(img, 12, 11, ch[0])
    put_px(img, 19, 11, ch[0])

    # 4. Gold sun ball fixed onto plinth front-center (10x10 sphere: x=11..20, y=12..21)
    # Bronze mounting ring fixing sun ball to plinth
    hline(img, 12, 19, 21, ch[0])
    hline(img, 13, 15, 21, ch[5])
    hline(img, 16, 18, 21, ch[2])

    ball_spans = {
        12: (14, 17),
        13: (13, 18),
        14: (12, 19),
        15: (11, 20),
        16: (11, 20),
        17: (11, 20),
        18: (11, 20),
        19: (12, 19),
        20: (13, 18),
        21: (14, 17),
    }
    for y, (x1, x2) in ball_spans.items():
        for x in range(x1, x2 + 1):
            prev_span = ball_spans.get(y - 1)
            next_span = ball_spans.get(y + 1)
            is_edge = (
                x == x1
                or x == x2
                or prev_span is None
                or next_span is None
                or x < prev_span[0]
                or x > prev_span[1]
                or x < next_span[0]
                or x > next_span[1]
            )
            if is_edge:
                put_px(img, x, y, yl[0])
            else:
                d = math.hypot(x - 13.7, y - 14.5)
                if d < 1.7:
                    c = yl[5]
                elif d < 3.1:
                    c = yl[4]
                elif d < 4.5:
                    c = yl[3]
                elif d < 5.7:
                    c = yl[2]
                else:
                    c = yl[1]
                if (x, y) in ((17, 19), (18, 18)):
                    c = yl[2]  # warm sandstone bounce light
                put_px(img, x, y, c)

    # 5. Broad toothed bronze forelegs bracing the gold sun ball on left and right (y=13..20)
    # Left foreleg (x=5..11) with 3 outer tibial teeth
    left_leg_rows = [
        (13, 6, [ch[0], ch[6], ch[6], ch[4], ch[0]]),
        (14, 5, [ch[0], ch[7], ch[6], ch[5], ch[4], ch[0]]),
        (15, 6, [ch[0], ch[6], ch[5], ch[4], ch[0]]),
        (16, 5, [ch[0], ch[6], ch[5], ch[5], ch[3], ch[0]]),
        (17, 6, [ch[0], ch[5], ch[5], ch[4], ch[0]]),
        (18, 5, [ch[0], ch[5], ch[4], ch[4], ch[3], ch[0]]),
        (19, 7, [ch[0], ch[5], ch[5], ch[4], ch[0]]),
        (20, 8, [ch[0], ch[0], ch[0], ch[0]]),
    ]
    for y, xs, cols in left_leg_rows:
        for i, col in enumerate(cols):
            put_px(img, xs + i, y, col)

    # Right foreleg (x=20..26) with 3 matching outer tibial teeth, shaded away from light
    right_leg_rows = [
        (13, 21, [ch[0], ch[4], ch[3], ch[2], ch[0]]),
        (14, 21, [ch[0], ch[4], ch[3], ch[2], ch[1], ch[0]]),
        (15, 21, [ch[0], ch[3], ch[3], ch[2], ch[0]]),
        (16, 21, [ch[0], ch[3], ch[2], ch[2], ch[1], ch[0]]),
        (17, 21, [ch[0], ch[3], ch[2], ch[1], ch[0]]),
        (18, 21, [ch[0], ch[3], ch[2], ch[2], ch[1], ch[0]]),
        (19, 20, [ch[0], ch[3], ch[2], ch[1], ch[0]]),
        (20, 20, [ch[0], ch[0], ch[0], ch[0]]),
    ]
    for y, xs, cols in right_leg_rows:
        for i, col in enumerate(cols):
            put_px(img, xs + i, y, col)

    return img


def draw_dune_silk_bolts() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    og = PAL["orange"]
    yl = PAL["yellow"]
    nv = PAL["navy"]
    bl = PAL["blue"]
    rd = PAL["red"]
    mp = PAL["maple"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    ink = PAL["ink"]
    pv = PAL["pavement"]

    def y_front_left(x: int) -> int:
        return 19 + ((x - 2) * 2) // 13

    def y_front_right(x: int) -> int:
        return y_front_left(47 - x)

    # 1. Opaque contact shadows under the three fanned bolts & binding
    for x in range(3, 17):
        yb = y_front_left(min(15, x)) + 6
        put_px(img, x, yb + 1, ink[0])
        if x >= 5:
            put_px(img, x, yb + 2, pv[0])
    hline(img, 17, 31, 29, ink[0])
    hline(img, 18, 30, 30, pv[0])
    for x in range(32, 46):
        yb = y_front_right(min(45, x)) + 6
        put_px(img, x, yb + 1, ink[0])
        if x <= 44:
            put_px(img, x, yb + 2, pv[0])
    vline(img, 46, 22, 26, pv[0])

    # 2. Rear bolt tails peeking behind the broad leather binding (y=2..6)
    # Left tail (Saffron)
    hline(img, 14, 19, 3, og[0])
    for y in (4, 5):
        put_px(img, 13, y, og[0])
        hline(img, 14, 17, y, og[5] if y == 4 else og[4])
        hline(img, 18, 19, y, og[3])
    put_px(img, 12, 6, og[0])
    hline(img, 13, 18, 6, og[3])

    # Center tail (Indigo)
    hline(img, 20, 27, 2, nv[0])
    for y in (3, 4, 5):
        put_px(img, 20, y, nv[0])
        hline(img, 21, 24, y, bl[3] if y == 3 else nv[3])
        hline(img, 25, 26, y, nv[2])
        put_px(img, 27, y, nv[0])

    # Right tail (Crimson)
    hline(img, 28, 33, 3, rd[0])
    for y in (4, 5):
        hline(img, 28, 30, y, rd[3])
        hline(img, 31, 33, y, rd[4] if y == 4 else rd[2])
        put_px(img, 34, y, rd[0])
    hline(img, 29, 34, 6, rd[2])
    put_px(img, 35, 6, rd[0])

    # 3. Left flat bolt: Saffron silk (x=2..19, y=10..27)
    # 3a. Inner 3D right side wall receding from front-right (15,21..27) back to (19,11..17)
    for y in range(11, 22):
        xr = int(round(19 - (y - 10) * 4.0 / 11.0))
        for dy in range(1, 7):
            if dy == 6:
                c = og[0]
            elif dy in (2, 4):
                c = og[1]
            else:
                c = og[2]
            put_px(img, xr, y + dy, c)
            if xr > 15:
                put_px(img, xr - 1, y + dy, c)

    # 3b. Saffron top flat silk plane
    for y in range(10, 22):
        xl = max(2, 21 - y)
        xr = int(round(19 - (y - 10) * 4.0 / 11.0))
        for x in range(xl, xr + 1):
            if x <= 15 and y >= y_front_left(x):
                continue
            if x == xl:
                c = og[0]
            elif x == xr:
                c = og[2]
            elif y <= 12:
                c = og[2] if y == 12 else og[1]
            else:
                sheen = x + y
                if 25 <= sheen <= 26 and x <= 11:
                    c = yl[5]
                elif 24 <= sheen <= 28:
                    c = og[5]
                elif x <= 11:
                    c = og[4]
                else:
                    c = og[3]
            put_px(img, x, y, c)

    # 3c. Saffron squared folded front end (x=2..15, thickness 7px showing 3 accordion folds)
    for x in range(2, 16):
        yf = y_front_left(x)
        for dy in range(0, 7):
            y = yf + dy
            if x == 2 or x == 15 or dy == 6:
                c = og[0]
            elif dy == 0:
                c = og[5] if x <= 10 else og[4]
            elif dy == 1:
                c = og[4] if x <= 11 else og[3]
            elif dy == 2:
                # Fold groove 1 with U-fold loop on right (x=13..14)
                if x >= 13:
                    c = og[4]
                elif x == 4:
                    c = yl[5]
                else:
                    c = og[1]
            elif dy == 3:
                c = og[4] if x <= 4 else (og[3] if x <= 12 else og[2])
            elif dy == 4:
                # Fold groove 2 with U-fold loop on left (x=3..4)
                if x <= 4:
                    c = og[4]
                elif x == 13:
                    c = og[4]
                else:
                    c = og[1]
            else:  # dy == 5
                c = og[3] if x <= 9 else og[2]
            put_px(img, x, y, c)

    # 4. Right flat bolt: Crimson silk (x=28..45, y=10..27)
    # 4a. Inner 3D left side wall receding from front-left (32,21..27) back to (28,11..17)
    for y in range(11, 22):
        xl = 47 - int(round(19 - (y - 10) * 4.0 / 11.0))
        for dy in range(1, 7):
            if dy == 6:
                c = rd[0]
            elif dy in (2, 4):
                c = mp[1]
            else:
                c = rd[2]
            put_px(img, xl, y + dy, c)
            if xl < 32:
                put_px(img, xl + 1, y + dy, c)

    # 4b. Crimson top flat silk plane (lit from top-left)
    for y in range(10, 22):
        xl = 47 - int(round(19 - (y - 10) * 4.0 / 11.0))
        xr = min(45, 26 + y)
        for x in range(xl, xr + 1):
            if x >= 32 and y >= y_front_right(x):
                continue
            if x == xr:
                c = rd[0]
            elif x == xl:
                c = rd[3]
            elif y <= 12:
                c = rd[1] if y == 12 else mp[1]
            else:
                sheen = (x - 24) + y
                if 23 <= sheen <= 24 and x <= 37:
                    c = rd[5]
                elif 22 <= sheen <= 26 and x <= 40:
                    c = rd[4]
                elif x <= 39:
                    c = rd[3]
                else:
                    c = rd[2]
            put_px(img, x, y, c)

    # 4c. Crimson squared folded front end (x=32..45, thickness 7px showing 3 accordion folds)
    for x in range(32, 46):
        yf = y_front_right(x)
        for dy in range(0, 7):
            y = yf + dy
            if x == 32 or x == 45 or dy == 6:
                c = rd[0]
            elif dy == 0:
                c = rd[4] if x <= 39 else rd[3]
            elif dy == 1:
                c = rd[3] if x <= 39 else rd[2]
            elif dy == 2:
                # Fold groove 1 with U-fold loop on left (x=33..34)
                if x <= 34:
                    c = rd[4]
                else:
                    c = mp[1]
            elif dy == 3:
                c = rd[3] if (x <= 37 or x >= 43) else rd[2]
            elif dy == 4:
                # Fold groove 2 with U-fold loop on right (x=43..44)
                if x >= 43:
                    c = rd[2]
                else:
                    c = mp[1]
            else:  # dy == 5
                c = rd[2] if x <= 38 else rd[1]
            put_px(img, x, y, c)

    # 5. Center flat bolt: Indigo silk (x=17..30, y=11..28)
    # 5a. Indigo top flat silk plane
    for y in range(11, 22):
        t = (y - 11) / 10.0
        xl = int(round(19 - 2.0 * t))
        xr = int(round(28 + 2.0 * t))
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                c = nv[0]
            elif y <= 12:
                c = nv[1]
            elif y == 13:
                c = nv[2]
            else:
                sheen = (x - 10) + y
                if 25 <= sheen <= 26 and 20 <= x <= 23:
                    c = bl[5]
                elif 24 <= sheen <= 28 and x <= 26:
                    c = bl[4]
                elif x <= 23:
                    c = bl[3]
                elif x <= 27:
                    c = bl[2]
                else:
                    c = nv[2]
            put_px(img, x, y, c)

    # 5b. Indigo squared folded front end (x=17..30, y=22..28)
    for x in range(17, 31):
        for dy in range(0, 7):
            y = 22 + dy
            if x == 17 or x == 30 or dy == 6:
                c = nv[0]
            elif dy == 0:
                c = bl[4] if x <= 24 else bl[3]
            elif dy == 1:
                c = bl[3] if x <= 24 else bl[2]
            elif dy == 2:
                # Fold groove 1 with right U-fold loop (x=28..29)
                if x >= 28:
                    c = bl[3]
                elif x == 19:
                    c = bl[4]
                else:
                    c = nv[1]
            elif dy == 3:
                if x == 18:
                    c = bl[4]
                elif x <= 23:
                    c = bl[3]
                elif x <= 27:
                    c = nv[3]
                else:
                    c = nv[2]
            elif dy == 4:
                # Fold groove 2 with left U-fold loop (x=18..19)
                if x <= 19:
                    c = bl[3]
                else:
                    c = nv[1]
            else:  # dy == 5
                c = nv[3] if x <= 23 else nv[2]
            put_px(img, x, y, c)

    # 6. Broad leather binding wrapping across the gathered bolts (x=10..37, y=4..13)
    for x in range(11, 37):
        if 18 <= x <= 29:
            arch = 0
        elif 13 <= x <= 34:
            arch = 1
        else:
            arch = 2

        put_px(img, x, 4 + arch, wd[0])  # back leather outline
        for k in range(5, 10):
            y = k + arch
            if x <= 18:
                c = wd[6] if k <= 7 else wd[5]
            elif x <= 27:
                c = wd[5] if k <= 7 else wd[4]
            elif x <= 32:
                c = wd[4] if k <= 7 else wd[3]
            else:
                c = wd[3] if k <= 7 else wd[2]

            # Saddle stitching rows near top and bottom rims of leather band
            if k in (5, 9) and x % 2 == 0 and not (21 <= x <= 26):
                c = cd[6] if x <= 18 else (cd[5] if x <= 28 else wd[5])
            put_px(img, x, y, c)

        # Front leather thickness & outline
        put_px(img, x, 10 + arch, wd[2] if x <= 24 else wd[1])
        put_px(img, x, 11 + arch, wd[0])

    # Side leather wrap flaps hugging outer left and right bolt thicknesses
    for y in range(7, 14):
        put_px(img, 10, y, wd[0])
        if 8 <= y <= 12:
            put_px(img, 11, y, wd[5] if y <= 10 else wd[3])
        put_px(img, 37, y, wd[0])
        if 8 <= y <= 12:
            put_px(img, 36, y, wd[2] if y <= 10 else wd[1])
    put_px(img, 11, 13, wd[0])
    put_px(img, 36, 13, wd[0])

    # Brass buckle clasp centered on broad leather binding (x=22..25, y=5..9)
    fill_rect(img, 22, 5, 25, 9, yl[3])
    put_px(img, 22, 5, yl[5])
    put_px(img, 23, 5, yl[4])
    put_px(img, 22, 6, yl[4])
    vline(img, 25, 6, 9, yl[1])
    hline(img, 22, 25, 9, yl[1])
    put_px(img, 25, 9, yl[0])
    # Leather keeper tongue inside buckle
    fill_rect(img, 23, 6, 24, 8, wd[3])
    put_px(img, 23, 7, yl[4])  # brass buckle prong

    return img


def draw_oasis_sandalwood_chest() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    yl = PAL["yellow"]
    rd = PAL["red"]
    mp = PAL["maple"]
    br = PAL["brick"]
    cr = PAL["cream"]
    cd = PAL["cedar"]
    ink = PAL["ink"]
    pv = PAL["pavement"]

    # 1. Opaque contact shadow beneath low chest
    hline(img, 3, 29, 29, ink[0])
    hline(img, 4, 28, 30, pv[0])
    vline(img, 30, 26, 28, pv[0])

    # 2. Chest rear rim & dark interior cavity (y=8..16, x=4..27)
    hline(img, 4, 27, 8, dw[0])
    hline(img, 4, 15, 9, wd[3])
    hline(img, 16, 27, 9, wd[2])
    fill_rect(img, 4, 10, 27, 16, dw[0])

    # Rear wedged red sandalwood billets filling chest interior depth
    fill_rect(img, 5, 9, 9, 15, mp[2])
    vline(img, 6, 9, 14, rd[2])
    hline(img, 5, 9, 8, mp[0])

    fill_rect(img, 22, 9, 26, 15, mp[1])
    vline(img, 23, 9, 14, mp[2])
    hline(img, 22, 26, 8, mp[0])

    fill_rect(img, 10, 8, 21, 15, rd[1])

    # 3. Three thick pieces of red sandalwood with pale cut ends rising above the front lip
    # Piece 1 (Left thick billet, x=6..12, rising to y=5)
    for y in range(8, 16):
        put_px(img, 6, y, mp[0])
        put_px(img, 7, y, rd[4])
        put_px(img, 8, y, br[5] if y in (10, 13) else rd[3])
        put_px(img, 9, y, rd[3] if y <= 11 else rd[2])
        put_px(img, 10, y, rd[2])
        put_px(img, 11, y, rd[1])
        put_px(img, 12, y, mp[0])

    # Pale cut end 1 (x=6..12, y=5..9)
    hline(img, 7, 10, 5, cd[0])
    put_px(img, 6, 6, cd[0])
    hline(img, 7, 8, 6, cr[6])
    hline(img, 9, 10, 6, cr[5])
    put_px(img, 11, 6, cd[0])

    put_px(img, 6, 7, cd[0])
    put_px(img, 7, 7, cr[5])
    put_px(img, 8, 7, cr[4])
    put_px(img, 9, 7, br[5])  # heartwood pith ring
    put_px(img, 10, 7, cr[4])
    put_px(img, 11, 7, cr[3])
    put_px(img, 12, 7, cd[0])

    put_px(img, 6, 8, mp[0])
    hline(img, 7, 8, 8, cr[4])
    hline(img, 9, 10, 8, cr[3])
    put_px(img, 11, 8, cr[2])
    put_px(img, 12, 8, mp[0])
    hline(img, 7, 10, 9, cd[2])

    # Piece 3 (Right thick billet, x=19..25, rising to y=6)
    for y in range(9, 16):
        put_px(img, 19, y, mp[0])
        put_px(img, 20, y, rd[3])
        put_px(img, 21, y, rd[3] if 11 <= y <= 13 else rd[2])
        put_px(img, 22, y, rd[2])
        put_px(img, 23, y, rd[1])
        put_px(img, 24, y, mp[1])
        put_px(img, 25, y, mp[0])

    # Pale cut end 3 (x=19..25, y=6..10)
    hline(img, 21, 24, 6, cd[0])
    put_px(img, 20, 7, cd[0])
    hline(img, 21, 22, 7, cr[5])
    hline(img, 23, 24, 7, cr[4])
    put_px(img, 25, 7, cd[0])

    put_px(img, 19, 8, cd[0])
    put_px(img, 20, 8, cr[5])
    put_px(img, 21, 8, cr[4])
    put_px(img, 22, 8, br[4])  # heartwood pith ring
    put_px(img, 23, 8, cr[3])
    put_px(img, 24, 8, cr[2])
    put_px(img, 25, 8, cd[0])

    put_px(img, 19, 9, mp[0])
    hline(img, 20, 21, 9, cr[4])
    hline(img, 22, 23, 9, cr[3])
    put_px(img, 24, 9, cr[2])
    put_px(img, 25, 9, mp[0])
    hline(img, 20, 23, 10, cd[2])

    # Piece 2 (Center thickest billet, x=12..19, rising tallest to y=3)
    for y in range(7, 16):
        put_px(img, 12, y, mp[0])
        put_px(img, 13, y, rd[4])
        put_px(img, 14, y, rd[4] if 9 <= y <= 11 else rd[3])
        put_px(img, 15, y, rd[3])
        put_px(img, 16, y, br[4] if 11 <= y <= 14 else rd[2])
        put_px(img, 17, y, rd[2] if y <= 11 else rd[1])
        put_px(img, 18, y, mp[1])
        put_px(img, 19, y, mp[0])

    # Pale cut end 2 (x=12..19, y=3..8)
    hline(img, 14, 17, 3, cd[0])
    put_px(img, 13, 4, cd[0])
    hline(img, 14, 15, 4, cr[6])
    hline(img, 16, 17, 4, cr[5])
    put_px(img, 18, 4, cd[0])

    put_px(img, 12, 5, cd[0])
    hline(img, 13, 14, 5, cr[6])
    put_px(img, 15, 5, cr[4])
    put_px(img, 16, 5, cr[5])
    put_px(img, 17, 5, cr[4])
    put_px(img, 18, 5, cr[3])
    put_px(img, 19, 5, cd[0])

    put_px(img, 12, 6, cd[0])
    put_px(img, 13, 6, cr[5])
    put_px(img, 14, 6, cr[4])
    put_px(img, 15, 6, br[5])  # heartwood pith core
    put_px(img, 16, 6, cd[3])
    put_px(img, 17, 6, cr[4])
    put_px(img, 18, 6, cr[3])
    put_px(img, 19, 6, cd[0])

    put_px(img, 12, 7, mp[0])
    hline(img, 13, 16, 7, cr[4])
    hline(img, 17, 18, 7, cr[3])
    put_px(img, 19, 7, mp[0])
    hline(img, 14, 17, 8, cd[2])

    # 4. Low chest sloping side walls, sloping front lip, front planks, and brass corners
    # Rear brass corner caps (y=8..10)
    vline(img, 3, 8, 10, yl[0])
    hline(img, 3, 5, 8, yl[0])
    put_px(img, 4, 9, yl[5])
    put_px(img, 5, 9, yl[4])
    put_px(img, 4, 10, yl[4])
    put_px(img, 5, 10, dw[0])

    vline(img, 28, 8, 10, yl[0])
    hline(img, 26, 28, 8, yl[0])
    put_px(img, 26, 9, yl[3])
    put_px(img, 27, 9, yl[2])
    put_px(img, 26, 10, dw[0])
    put_px(img, 27, 10, yl[2])

    # Forward-sloping side walls (y=11..14) leading down to the sloping front lip
    for y in (11, 12):
        put_px(img, 3, y, dw[0])
        put_px(img, 4, y, wd[5])
        put_px(img, 5, y, dw[1])
        put_px(img, 26, y, dw[1])
        put_px(img, 27, y, wd[3])
        put_px(img, 28, y, dw[0])
    for y in (13, 14):
        put_px(img, 2, y, dw[0])
        put_px(img, 3, y, wd[6])
        put_px(img, 4, y, wd[5])
        put_px(img, 5, y, dw[1])
        put_px(img, 26, y, dw[1])
        put_px(img, 27, y, wd[4])
        put_px(img, 28, y, wd[3])
        put_px(img, 29, y, dw[0])

    # Sloping front lip (y=15..18, x=6..25 wooden bevel)
    hline(img, 6, 25, 15, dw[0])
    hline(img, 6, 14, 16, wd[6])
    hline(img, 15, 20, 16, wd[5])
    hline(img, 21, 25, 16, wd[4])

    hline(img, 6, 13, 17, wd[5])
    hline(img, 14, 20, 17, wd[4])
    hline(img, 21, 25, 17, wd[3])

    hline(img, 6, 15, 18, wd[3])
    hline(img, 16, 25, 18, wd[2])

    # Low dark hardwood chest front face (y=19..28, x=2..29)
    vline(img, 2, 21, 23, dw[0])
    vline(img, 29, 21, 23, dw[0])
    hline(img, 6, 25, 19, dw[1])

    for y in range(20, 23):
        hline(img, 3, 12, y, dw[4])
        hline(img, 13, 21, y, dw[3])
        hline(img, 22, 28, y, dw[2])
    put_px(img, 8, 21, wd[4])
    put_px(img, 9, 21, wd[4])
    put_px(img, 19, 20, dw[4])

    hline(img, 3, 28, 23, dw[1])  # horizontal plank seam

    hline(img, 6, 14, 24, dw[5])
    hline(img, 15, 21, 24, dw[4])
    hline(img, 22, 25, 24, dw[3])
    for y in range(25, 28):
        hline(img, 6, 13, y, dw[4])
        hline(img, 14, 20, y, dw[3])
        hline(img, 21, 25, y, dw[2])
    hline(img, 6, 25, 28, dw[0])

    # Front-left sloping lip brass corner bracket (x=2..6, y=15..20)
    vline(img, 2, 15, 20, yl[0])
    hline(img, 2, 6, 15, yl[0])
    put_px(img, 3, 16, yl[5])
    put_px(img, 4, 16, yl[5])
    put_px(img, 5, 16, yl[4])
    put_px(img, 6, 16, yl[1])
    put_px(img, 3, 17, yl[5])
    put_px(img, 4, 17, yl[4])
    put_px(img, 5, 17, yl[4])
    put_px(img, 6, 17, yl[1])
    put_px(img, 3, 18, yl[5])
    put_px(img, 4, 18, yl[3])
    put_px(img, 5, 18, yl[0])
    put_px(img, 3, 19, yl[4])
    put_px(img, 4, 19, yl[1])
    put_px(img, 5, 19, yl[0])
    hline(img, 3, 4, 20, yl[0])

    # Front-right sloping lip brass corner bracket (x=25..29, y=15..20)
    vline(img, 29, 15, 20, yl[0])
    hline(img, 25, 29, 15, yl[0])
    put_px(img, 25, 16, yl[1])
    put_px(img, 26, 16, yl[4])
    put_px(img, 27, 16, yl[4])
    put_px(img, 28, 16, yl[3])
    put_px(img, 25, 17, yl[1])
    put_px(img, 26, 17, yl[3])
    put_px(img, 27, 17, yl[3])
    put_px(img, 28, 17, yl[2])
    put_px(img, 26, 18, yl[0])
    put_px(img, 27, 18, yl[3])
    put_px(img, 28, 18, yl[2])
    put_px(img, 26, 19, yl[0])
    put_px(img, 27, 19, yl[1])
    put_px(img, 28, 19, yl[2])
    hline(img, 27, 28, 20, yl[0])

    # Bottom-left brass L-corner bracket (x=2..6, y=24..28)
    vline(img, 2, 24, 28, yl[0])
    hline(img, 2, 6, 28, yl[0])
    hline(img, 3, 4, 24, yl[0])
    put_px(img, 3, 25, yl[5])
    put_px(img, 4, 25, yl[4])
    hline(img, 5, 6, 25, yl[0])
    put_px(img, 3, 26, yl[4])
    put_px(img, 4, 26, yl[3])
    put_px(img, 5, 26, yl[4])
    put_px(img, 6, 26, yl[0])
    put_px(img, 3, 27, yl[4])
    put_px(img, 4, 27, yl[3])
    put_px(img, 5, 27, yl[3])
    put_px(img, 6, 27, yl[0])

    # Bottom-right brass L-corner bracket (x=25..29, y=24..28)
    vline(img, 29, 24, 28, yl[0])
    hline(img, 25, 29, 28, yl[0])
    hline(img, 27, 28, 24, yl[0])
    hline(img, 25, 26, 25, yl[0])
    put_px(img, 27, 25, yl[3])
    put_px(img, 28, 25, yl[2])
    put_px(img, 25, 26, yl[0])
    put_px(img, 26, 26, yl[3])
    put_px(img, 27, 26, yl[2])
    put_px(img, 28, 26, yl[2])
    put_px(img, 25, 27, yl[0])
    put_px(img, 26, 27, yl[2])
    put_px(img, 27, 27, yl[2])
    put_px(img, 28, 27, yl[1])

    # Central brass escutcheon / clasp plaque (x=14..17, y=20..23)
    put_px(img, 14, 20, yl[5])
    put_px(img, 15, 20, yl[4])
    put_px(img, 16, 20, yl[3])
    put_px(img, 17, 20, yl[2])
    put_px(img, 14, 21, yl[4])
    put_px(img, 15, 21, yl[0])
    put_px(img, 16, 21, yl[0])
    put_px(img, 17, 21, yl[2])
    put_px(img, 14, 22, yl[3])
    put_px(img, 15, 22, yl[3])
    put_px(img, 16, 22, yl[2])
    put_px(img, 17, 22, yl[1])
    hline(img, 14, 17, 23, yl[0])

    return img


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-desert-scarab-statue", (32, 32), draw_desert_scarab_statue()),
        ("fa-dune-silk-bolts", (48, 32), draw_dune_silk_bolts()),
        ("fa-oasis-sandalwood-chest", (32, 32), draw_oasis_sandalwood_chest()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()