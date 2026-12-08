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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def draw_rocker_runner(
    img: Image.Image,
    spans: dict[int, tuple[int, int]],
    is_front: bool,
) -> None:
    w_ramp = RAMP["wood"]
    for x, (yt, yb) in spans.items():
        for y in range(yt, yb + 1):
            is_edge = (
                y == yt
                or y == yb
                or (x - 1 not in spans)
                or (y < spans[x - 1][0] or y > spans[x - 1][1])
                or (x + 1 not in spans)
                or (y < spans[x + 1][0] or y > spans[x + 1][1])
            )
            if is_edge:
                px(img, x, y, w_ramp[0])
                continue

            rel_y = y - yt
            if rel_y == 1:
                if is_front:
                    if x <= 7 or (13 <= x <= 21):
                        col = w_ramp[6]
                    elif x <= 32 or (41 <= x <= 44):
                        col = w_ramp[5]
                    else:
                        col = w_ramp[4]
                else:
                    col = w_ramp[5] if x < 24 else w_ramp[4]
            elif rel_y == 2:
                if is_front:
                    if x < 18:
                        col = w_ramp[4] if (x + y) % 5 != 0 else w_ramp[5]
                    elif x < 34:
                        col = w_ramp[3] if (x + y) % 4 != 0 else w_ramp[4]
                    else:
                        col = w_ramp[3]
                else:
                    col = w_ramp[3] if x < 24 else w_ramp[2]
            else:
                if is_front:
                    col = w_ramp[2] if x < 30 else w_ramp[1]
                else:
                    col = w_ramp[2] if x < 20 else w_ramp[1]
            px(img, x, y, col)


def make_bottle_rocker() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = RAMP["ink"]
    pav = RAMP["pavement"]
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    red = RAMP["red"]
    orange = RAMP["orange"]
    yellow = RAMP["yellow"]
    cream = RAMP["cream"]

    # 1. Ground contact shadow (opaque dark ramp pixels)
    hline(img, 14, 33, 29, pav[0])
    hline(img, 11, 36, 28, ink[0])
    hline(img, 9, 13, 27, pav[0])
    hline(img, 34, 38, 27, pav[0])
    hline(img, 16, 31, 27, ink[0])
    hline(img, 7, 10, 25, pav[0])
    hline(img, 37, 40, 25, pav[0])
    hline(img, 8, 11, 21, pav[0])
    hline(img, 36, 39, 21, pav[0])

    # 2. Back oak rocker runner with rising curved scroll tips
    back_spans: dict[int, tuple[int, int]] = {}
    for x in range(4, 44):
        d = int(abs(x - 23.5))
        if d <= 4:
            back_spans[x] = (15, 19)
        elif d <= 8:
            back_spans[x] = (14, 18)
        elif d <= 11:
            back_spans[x] = (13, 17)
        elif d <= 13:
            back_spans[x] = (12, 16)
        elif d == 14:
            back_spans[x] = (11, 15)
        elif d == 15:
            back_spans[x] = (9, 14)
        elif d == 16:
            back_spans[x] = (7, 12)
        elif d == 17:
            back_spans[x] = (5, 10)
        elif d == 18:
            back_spans[x] = (4, 9)
        else:
            back_spans[x] = (5, 8)
    draw_rocker_runner(img, back_spans, is_front=False)
    # Highlight scroll tips on back runner
    px(img, 5, 5, wood[6])
    px(img, 6, 6, wood[5])
    px(img, 42, 5, wood[5])

    # 3. 3/4 Oak cross-stretchers joining back and front runners at either end
    for dy, x_off in enumerate([8, 8, 7, 7, 6, 6]):
        y = 13 + dy
        px(img, x_off - 1, y, wood[0])
        px(img, x_off, y, wood[5])
        px(img, x_off + 1, y, wood[3])
        px(img, x_off + 2, y, wood[0])

        rx = 39 + (8 - x_off)
        px(img, rx - 2, y, wood[0])
        px(img, rx - 1, y, wood[4])
        px(img, rx, y, wood[2])
        px(img, rx + 1, y, wood[0])

    # 4. Back suspension straps & inner pocket of the red leather sling
    draw.rectangle([10, 11, 13, 16], fill=red[2], outline=red[0])
    hline(img, 11, 12, 12, red[4])
    draw.rectangle([30, 12, 34, 20], fill=red[1], outline=red[0])
    hline(img, 31, 33, 13, red[3])
    hline(img, 31, 33, 14, red[2])

    # 5. Fat sideways amber flask
    flask_spans: dict[int, tuple[int, int]] = {
        11: (8, 13),
        12: (6, 15),
        13: (5, 16),
        14: (4, 17),
        26: (4, 17),
        27: (5, 16),
        28: (6, 15),
        29: (7, 14),
        30: (8, 13),
        31: (8, 13),
        32: (8, 13),
        33: (8, 13),
        34: (7, 14),
        35: (7, 14),
    }
    for x in range(15, 26):
        flask_spans[x] = (3, 18)

    for x, (yt, yb) in flask_spans.items():
        for y in range(yt, yb + 1):
            is_edge = (
                y == yt
                or y == yb
                or (x - 1 not in flask_spans)
                or (y < flask_spans[x - 1][0] or y > flask_spans[x - 1][1])
                or (x + 1 not in flask_spans and x < 35)
                or (x + 1 in flask_spans and (y < flask_spans[x + 1][0] or y > flask_spans[x + 1][1]))
                or x == 35
            )
            if is_edge:
                px(img, x, y, orange[0])
                continue

            # Amber glass volume, sideways liquid meniscus & lower internal bounce light
            if x <= 29:
                dist_hl = math.hypot((x - 17.5) / 1.6, y - 6.2)
                if dist_hl < 2.3:
                    col = orange[5]
                elif dist_hl < 4.5 or y <= 7:
                    col = orange[4]
                elif y <= 10:
                    col = orange[3]
                elif y == 11:
                    col = yellow[3] if 14 <= x <= 25 else orange[2]
                elif 15 <= x <= 23 and y in (14, 15):
                    col = orange[3]
                elif x >= 24 or y >= 15:
                    col = orange[1]
                else:
                    col = orange[2]
            elif x <= 33:
                # Flask neck
                if y == 9:
                    col = orange[5] if x in (31, 32) else orange[4]
                elif y == 10:
                    col = orange[3]
                elif y == 11:
                    col = orange[2]
                else:
                    col = orange[1]
            else:
                # Rolled lip collar interior
                if y == 8:
                    col = cream[6]
                elif y == 9:
                    col = orange[5]
                elif y in (10, 11):
                    col = orange[3]
                else:
                    col = orange[2]
            px(img, x, y, col)

    # Glass collar vertical separation & crisp specular highlights
    vline(img, 34, 8, 13, orange[4])
    px(img, 34, 8, cream[6])
    px(img, 34, 13, orange[1])
    hline(img, 15, 19, 5, cream[6])
    hline(img, 14, 17, 6, yellow[5])
    px(img, 21, 5, cream[6])
    px(img, 13, 7, yellow[5])

    # Cork stopper in flask mouth
    for x in (36, 37):
        px(img, x, 8, cedar[0])
        px(img, x, 9, cedar[5])
        px(img, x, 10, cedar[4])
        px(img, x, 11, cedar[3])
        px(img, x, 12, cedar[2])
        px(img, x, 13, cedar[0])
    px(img, 38, 9, cedar[0])
    px(img, 38, 10, cedar[4])
    px(img, 38, 11, cedar[2])
    px(img, 38, 12, cedar[0])

    # 6. Red leather sling cradling the lower belly of the sideways flask
    sling_top: dict[int, int] = {
        10: 13,
        11: 13,
        12: 14,
        13: 14,
        14: 15,
        15: 15,
        16: 15,
        25: 15,
        26: 15,
        27: 15,
        28: 14,
        29: 14,
        30: 14,
        31: 13,
        32: 13,
        33: 14,
        34: 15,
    }
    for x in range(17, 25):
        sling_top[x] = 16

    for x, yt in sling_top.items():
        yb = 24
        for y in range(yt, yb + 1):
            if x in (10, 34) or y == yt or y == yb:
                px(img, x, y, red[0])
            elif y == yt + 1:
                if x < 27 and x % 3 == 1:
                    px(img, x, y, red[5])
                else:
                    px(img, x, y, red[4] if x < 26 else red[3])
            elif y <= yt + 3:
                px(img, x, y, red[3] if x < 22 else red[2])
            elif y <= yt + 5:
                px(img, x, y, red[2] if x < 24 else red[1])
            else:
                px(img, x, y, red[1])

    # 7. Front oak rocker runner with rising curved scroll tips
    front_spans: dict[int, tuple[int, int]] = {}
    for x in range(2, 46):
        d = int(abs(x - 23.5))
        if d <= 4:
            front_spans[x] = (23, 27)
        elif d <= 8:
            front_spans[x] = (22, 26)
        elif d <= 11:
            front_spans[x] = (21, 25)
        elif d <= 14:
            front_spans[x] = (20, 24)
        elif d == 15:
            front_spans[x] = (18, 23)
        elif d == 16:
            front_spans[x] = (17, 22)
        elif d == 17:
            front_spans[x] = (15, 20)
        elif d == 18:
            front_spans[x] = (13, 18)
        elif d == 19:
            front_spans[x] = (11, 16)
        elif d == 20:
            front_spans[x] = (10, 15)
        else:
            front_spans[x] = (11, 14)
    draw_rocker_runner(img, front_spans, is_front=True)
    px(img, 3, 11, wood[6])
    px(img, 4, 12, wood[6])
    px(img, 44, 11, wood[5])

    # 8. Front red leather sling straps looping over the front oak runner with brass rivets
    for sx, sy in [(12, 21), (29, 22)]:
        vline(img, sx, sy, sy + 4, red[0])
        vline(img, sx + 3, sy, sy + 4, red[0])
        hline(img, sx, sx + 3, sy - 1, red[0])
        hline(img, sx, sx + 3, sy + 4, red[0])
        px(img, sx + 1, sy, red[5] if sx < 20 else red[4])
        px(img, sx + 2, sy, red[4] if sx < 20 else red[3])
        for dy in (1, 2, 3):
            px(img, sx + 1, sy + dy, red[3] if sx < 20 else red[2])
            px(img, sx + 2, sy + dy, red[2] if sx < 20 else red[1])
        px(img, sx + 1, sy + 2, yellow[5] if sx < 20 else yellow[4])
        px(img, sx + 2, sy + 2, yellow[3] if sx < 20 else yellow[2])

    return img


def make_salt_pan() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    ink = RAMP["ink"]
    pav = RAMP["pavement"]
    cop = RAMP["orange"]
    wht = RAMP["white"]

    # 1. Soft stepped opaque contact shadow underneath pan and ledges
    hline(img, 4, 27, 13, pav[0])
    hline(img, 6, 25, 13, ink[0])
    hline(img, 7, 24, 14, pav[0])
    hline(img, 12, 19, 14, ink[0])

    # 2. Shallow oval copper pan (back/side oval rim, ear handles, and curved front belly)
    hline(img, 8, 23, 1, cop[0])
    hline(img, 5, 7, 2, cop[0])
    hline(img, 24, 26, 2, cop[0])
    hline(img, 8, 16, 2, cop[4])
    hline(img, 17, 23, 2, cop[3])
    px(img, 11, 2, cop[5])
    px(img, 12, 2, cop[5])

    # Oval side rims & copper side lug handles
    px(img, 3, 3, cop[0])
    px(img, 4, 3, cop[0])
    hline(img, 5, 7, 3, cop[4])
    hline(img, 24, 26, 3, cop[2])
    px(img, 27, 3, cop[0])
    px(img, 28, 3, cop[0])

    px(img, 2, 4, cop[0])
    px(img, 3, 4, cop[5])
    px(img, 4, 4, cop[4])
    px(img, 27, 4, cop[3])
    px(img, 28, 4, cop[2])
    px(img, 29, 4, cop[0])

    for y in (5, 6, 7):
        px(img, 1, y, cop[0])
        px(img, 30, y, cop[0])
        px(img, 2, y, cop[5] if y == 5 else cop[3])
        px(img, 3, y, cop[5] if y <= 6 else cop[4])
        px(img, 4, y, cop[4] if y <= 6 else cop[3])
        px(img, 27, y, cop[3] if y == 5 else cop[2])
        px(img, 28, y, cop[2] if y <= 6 else cop[1])
        px(img, 29, y, cop[3] if y == 5 else cop[1])
    px(img, 1, 6, cop[4])
    px(img, 2, 5, cop[0])
    px(img, 2, 7, cop[0])
    px(img, 29, 5, cop[0])
    px(img, 29, 7, cop[0])
    px(img, 30, 6, cop[2])

    # Near copper lip and shallow curved front copper wall
    px(img, 2, 8, cop[0])
    hline(img, 3, 5, 8, cop[5])
    hline(img, 6, 17, 8, cop[4])
    hline(img, 18, 28, 8, cop[3])
    px(img, 29, 8, cop[0])

    px(img, 2, 9, cop[0])
    hline(img, 3, 8, 9, cop[4])
    hline(img, 9, 20, 9, cop[3])
    hline(img, 21, 28, 9, cop[2])
    px(img, 29, 9, cop[0])

    px(img, 3, 10, cop[0])
    hline(img, 4, 10, 10, cop[3])
    hline(img, 11, 21, 10, cop[2])
    hline(img, 22, 27, 10, cop[1])
    px(img, 28, 10, cop[0])

    px(img, 4, 11, cop[0])
    hline(img, 5, 12, 11, cop[2])
    hline(img, 13, 26, 11, cop[1])
    px(img, 27, 11, cop[0])

    hline(img, 5, 26, 12, cop[0])
    hline(img, 7, 24, 12, cop[1])

    # 3. Stepped white salt crust inside the oval pan
    # Base inner crust bed & middle terrace (y = 3..7)
    hline(img, 8, 23, 3, wht[0])
    hline(img, 5, 26, 4, wht[0])
    hline(img, 6, 9, 4, wht[5])
    hline(img, 22, 25, 4, wht[4])

    for y in (5, 6, 7):
        px(img, 5, y, wht[0])
        px(img, 26, y, wht[0])
    hline(img, 6, 16, 5, wht[5])
    hline(img, 17, 25, 5, wht[4])
    hline(img, 6, 15, 6, wht[5])
    hline(img, 16, 25, 6, wht[4])
    px(img, 7, 6, wht[6])
    px(img, 12, 6, wht[6])
    # Middle terrace front step riser at y = 7
    hline(img, 6, 15, 7, wht[2])
    hline(img, 16, 25, 7, wht[1])

    # Highest central stepped salt tier (y = 3..5, x = 9..22)
    px(img, 10, 3, wht[1])
    hline(img, 11, 17, 3, wht[6])
    hline(img, 18, 20, 3, wht[5])
    px(img, 21, 3, wht[1])

    px(img, 9, 4, wht[1])
    hline(img, 10, 16, 4, wht[6])
    hline(img, 17, 21, 4, wht[5])
    px(img, 22, 4, wht[1])

    # Upper tier crisp vertical step riser at y = 5
    px(img, 9, 5, wht[2])
    hline(img, 10, 16, 5, wht[3])
    hline(img, 17, 21, 5, wht[2])
    px(img, 22, 5, wht[1])

    # 4. Three square ledges spilling forward over the near copper lip
    # Left square ledge (x = 6..11, y = 8..12)
    for y in range(8, 13):
        px(img, 6, y, wht[0])
        px(img, 11, y, wht[0])
    hline(img, 7, 8, 8, wht[6])
    hline(img, 9, 10, 8, wht[5])
    hline(img, 7, 9, 9, wht[5])
    px(img, 10, 9, wht[4])
    hline(img, 7, 8, 10, wht[3])
    hline(img, 9, 10, 10, wht[2])
    hline(img, 7, 8, 11, wht[2])
    hline(img, 9, 10, 11, wht[1])
    hline(img, 6, 11, 12, wht[0])

    # Center square ledge (x = 13..18, y = 8..13, stepping 1px further forward)
    px(img, 13, 8, wht[1])
    hline(img, 14, 15, 8, wht[6])
    hline(img, 16, 17, 8, wht[5])
    px(img, 18, 8, wht[1])
    for y in range(9, 14):
        px(img, 13, y, wht[0])
        px(img, 18, y, wht[0])
    hline(img, 14, 15, 9, wht[6])
    hline(img, 16, 17, 9, wht[5])
    hline(img, 14, 16, 10, wht[5])
    px(img, 17, 10, wht[4])
    hline(img, 14, 15, 11, wht[3])
    hline(img, 16, 17, 11, wht[2])
    hline(img, 14, 15, 12, wht[2])
    hline(img, 16, 17, 12, wht[1])
    hline(img, 13, 18, 13, wht[0])

    # Right square ledge (x = 20..25, y = 8..12)
    for y in range(8, 13):
        px(img, 20, y, wht[0])
        px(img, 25, y, wht[0])
    hline(img, 21, 22, 8, wht[5])
    hline(img, 23, 24, 8, wht[4])
    px(img, 21, 9, wht[5])
    hline(img, 22, 23, 9, wht[4])
    px(img, 24, 9, wht[3])
    hline(img, 21, 23, 10, wht[2])
    px(img, 24, 10, wht[1])
    px(img, 21, 11, wht[2])
    hline(img, 22, 24, 11, wht[1])
    hline(img, 20, 25, 12, wht[0])

    return img


def paint_grid(
    img: Image.Image,
    x0: int,
    y0: int,
    rows: list[str],
    ramp: list[tuple[int, int, int, int]],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, x0 + dx, y0 + dy, ramp[int(ch)])


def make_cork_bale() -> Image.Image:
    random.seed(303)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ink = RAMP["ink"]
    pav = RAMP["pavement"]
    fw = RAMP["floorwood"]
    cr = RAMP["cream"]

    # 1. Ground contact shadow
    hline(img, 3, 28, 29, pav[0])
    hline(img, 5, 26, 29, ink[0])
    hline(img, 5, 26, 30, pav[0])

    # 2. Top plane of squat square bale (y = 3..11, ~35% of bale height)
    hline(img, 4, 27, 3, fw[0])
    px(img, 15, 3, (0, 0, 0, 0))
    px(img, 15, 4, fw[0])

    for y in range(4, 12):
        px(img, 3, y, fw[0])
        px(img, 28, y, fw[0])
        # Upward-curled lateral bark edges on left (x=4..6) and right (x=25..27)
        px(img, 4, y, fw[5] if y <= 9 else fw[4])
        px(img, 5, y, fw[4])
        px(img, 6, y, fw[2])
        px(img, 25, y, fw[2])
        px(img, 26, y, fw[4] if y <= 8 else fw[3])
        px(img, 27, y, fw[3] if y <= 7 else fw[2])
        for x in range(7, 25):
            if x == 15 and y == 4:
                continue
            px(img, x, y, fw[4] if x <= 16 else fw[3])

    # Cork bark speckles, lenticels & strap cast shadows on top plane
    for sx, sy in [(7, 5), (13, 5), (14, 5), (13, 6), (15, 7), (14, 9), (16, 10)]:
        px(img, sx, sy, fw[5])
    for dx_p, dy_p in [(13, 7), (14, 7), (17, 6), (18, 6), (15, 10), (18, 9), (19, 8), (7, 8)]:
        px(img, dx_p, dy_p, fw[2])
    vline(img, 12, 4, 11, fw[2])
    vline(img, 24, 4, 11, fw[1])

    # 3. Front face (y = 11..28): 3 thick stacked cork sheets with forward-facing curled bark scrolls
    # Sheet 1 (top cork sheet front curled bark edge, y = 11..16)
    paint_grid(
        img,
        3,
        11,
        [
            "05543",
            "05421",
            "05014",
            "04434",
            "03332",
            ".0000",
        ],
        fw,
    )
    paint_grid(
        img,
        12,
        11,
        [
            "44334543",
            "42114543",
            "54015302",
            "45544232",
            "34433221",
            "00000000",
        ],
        fw,
    )
    paint_grid(
        img,
        24,
        11,
        [
            "23430",
            "12430",
            "31030",
            "33320",
            "22210",
            "0000.",
        ],
        fw,
    )

    # Sheet 2 (middle thick cork sheet, slightly wider bark overhang x = 2..29, y = 17..22)
    paint_grid(
        img,
        2,
        17,
        [
            ".04554",
            "054102",
            "053034",
            "044212",
            ".03322",
            "..0000",
        ],
        fw,
    )
    paint_grid(
        img,
        12,
        17,
        [
            "45543233",
            "54103103",
            "43034024",
            "34214443",
            "23322332",
            "00000000",
        ],
        fw,
    )
    paint_grid(
        img,
        24,
        17,
        [
            "34430.",
            "201330",
            "320230",
            "212320",
            "12220.",
            "0000..",
        ],
        fw,
    )

    # Sheet 3 (bottom thick cork sheet, x = 3..28, y = 23..28)
    paint_grid(
        img,
        3,
        23,
        [
            "04543",
            "05412",
            "04033",
            "04202",
            "03321",
            ".0000",
        ],
        fw,
    )
    paint_grid(
        img,
        12,
        23,
        [
            "34544432",
            "45432443",
            "43123213",
            "40210103",
            "33211222",
            "00000000",
        ],
        fw,
    )
    paint_grid(
        img,
        24,
        23,
        [
            "23430",
            "21330",
            "22030",
            "10220",
            "12210",
            "0000.",
        ],
        fw,
    )

    # 4. Two cream straps across the top plane and tightly binding the front face
    for sx, is_left in [(8, True), (20, False)]:
        hline(img, sx, sx + 3, 3, cr[0])
        hline(img, sx, sx + 3, 28, cr[0])
        vline(img, sx, 3, 28, cr[0])
        vline(img, sx + 3, 3, 28, cr[0])

        # Top plane segment (y = 4..10)
        for y in range(4, 11):
            if is_left:
                c1 = cr[5] if y == 7 else cr[6]
                c2 = cr[4] if y in (5, 8) else cr[5]
            else:
                c1 = cr[6] if y in (4, 7) else cr[5]
                c2 = cr[3] if y in (6, 9) else cr[4]
            px(img, sx + 1, y, c1)
            px(img, sx + 2, y, c2)

        # Top-to-front corner catchlight (y = 11..12)
        px(img, sx + 1, 11, cr[6])
        px(img, sx + 2, 11, cr[6] if is_left else cr[5])
        px(img, sx + 1, 12, cr[5] if is_left else cr[4])
        px(img, sx + 2, 12, cr[4] if is_left else cr[3])

        # Front vertical strap face with sheet-seam tension indents & cinch sleeve
        for y in range(13, 28):
            if y in (16, 22):
                c1 = cr[2] if is_left else cr[1]
                c2 = cr[1]
            elif y == 17:
                c1 = cr[5] if is_left else cr[4]
                c2 = cr[5] if is_left else cr[4]
            elif y == 18:
                c1 = cr[2] if is_left else cr[1]
                c2 = cr[1]
            elif y == 19:
                c1 = cr[5] if is_left else cr[4]
                c2 = cr[4] if is_left else cr[3]
            elif y >= 26:
                c1 = cr[3] if is_left else cr[2]
                c2 = cr[2] if is_left else cr[1]
            else:
                c1 = cr[4] if is_left else cr[3]
                c2 = cr[3] if is_left else cr[2]
            px(img, sx + 1, y, c1)
            px(img, sx + 2, y, c2)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(
                f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) not in palette"
            )


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-bottle-rocker", (48, 32), make_bottle_rocker()),
        ("fa-salt-pan", (32, 16), make_salt_pan()),
        ("fa-cork-bale", (32, 32), make_cork_bale()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()