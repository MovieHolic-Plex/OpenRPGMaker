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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(c), 255) for c in shades]
    for name, shades in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for shades in PALETTE_HEX.values() for c in shades
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    shades = PAL[ramp]
    return shades[max(0, min(len(shades) - 1, idx))]


def px(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hline(img: Image.Image, x1: int, x2: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= y < img.height:
        lo = max(0, min(x1, x2))
        hi = min(img.width - 1, max(x1, x2))
        for x in range(lo, hi + 1):
            img.putpixel((x, y), rgba)


def vline(img: Image.Image, x: int, y1: int, y2: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width:
        lo = max(0, min(y1, y2))
        hi = min(img.height - 1, max(y1, y2))
        for y in range(lo, hi + 1):
            img.putpixel((x, y), rgba)


def draw_reedboat_kneeler() -> Image.Image:
    """48x32: Shallow golden reed boat on curved runners, blue kneeling pad, low forearm crossbar."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow beneath runners
    hline(img, 8, 39, 28, col("ink", 1))
    hline(img, 11, 36, 28, col("ink", 0))
    hline(img, 7, 40, 29, col("ink", 1))
    hline(img, 11, 36, 29, col("ink", 0))
    hline(img, 12, 35, 30, col("ink", 1))

    # 2. Far wooden runner tips peeking behind hull ends
    for fx, shade in ((5, 3), (6, 4), (41, 3), (42, 2)):
        px(img, fx, 20, col("wood", 0))
        px(img, fx, 21, col("wood", shade))
        px(img, fx, 22, col("wood", 0))
    px(img, 4, 21, col("wood", 0))
    px(img, 43, 21, col("wood", 0))

    # Wooden cradle blocks connecting reed hull to curved front runner
    for bx, s_left, s_right in ((15, 4, 3), (29, 3, 2)):
        draw.rectangle([bx, 24, bx + 3, 26], fill=col("wood", 0))
        vline(img, bx + 1, 24, 26, col("wood", s_left))
        vline(img, bx + 2, 24, 26, col("wood", s_right))

    # Curved wooden front rocker-runner
    runner_left = [
        (5, 22, 5, 2),
        (6, 22, 5, 3),
        (7, 23, 5, 3),
        (8, 24, 5, 3),
        (9, 24, 5, 3),
        (10, 25, 5, 3),
        (11, 25, 4, 2),
        (12, 26, 4, 2),
        (13, 26, 4, 2),
    ]
    for rx, ry, top_s, bot_s in runner_left:
        px(img, rx, ry - 1, col("wood", 0))
        px(img, rx, ry, col("wood", top_s))
        px(img, rx, ry + 1, col("wood", bot_s))
        px(img, rx, ry + 2, col("wood", 0))
    px(img, 4, 22, col("wood", 0))
    px(img, 4, 23, col("wood", 0))

    for rx in range(14, 34):
        top_s = 4 if rx < 25 else 3
        bot_s = 2 if rx < 25 else 1
        if rx not in (16, 17, 30, 31):
            px(img, rx, 26, col("wood", 0))
        px(img, rx, 27, col("wood", top_s))
        px(img, rx, 28, col("wood", bot_s))
        px(img, rx, 29, col("wood", 0))

    runner_right = [
        (34, 26, 3, 1),
        (35, 26, 3, 1),
        (36, 25, 3, 1),
        (37, 25, 4, 2),
        (38, 24, 4, 2),
        (39, 24, 3, 2),
        (40, 23, 3, 1),
        (41, 22, 3, 1),
        (42, 22, 2, 1),
    ]
    for rx, ry, top_s, bot_s in runner_right:
        px(img, rx, ry - 1, col("wood", 0))
        px(img, rx, ry, col("wood", top_s))
        px(img, rx, ry + 1, col("wood", bot_s))
        px(img, rx, ry + 2, col("wood", 0))
    px(img, 43, 22, col("wood", 0))
    px(img, 43, 23, col("wood", 0))

    # 3. Shallow golden reed boat: back gunwale & recessed interior floor
    hline(img, 10, 37, 10, col("yellow", 0))
    for x in range(10, 38):
        px(img, x, 11, col("yellow", 4 if x < 25 else 3))
        strand = col("straw", 3 if (x % 3) else 4) if x < 26 else col("yellow", 2)
        px(img, x, 12, strand)
        px(img, x, 13, col("yellow", 1))
    for bx in (13, 23, 34):
        px(img, bx, 11, col("red", 3))
        px(img, bx, 12, col("red", 1))

    # Recessed boat floor (visible to sides of blue pad)
    for y in range(14, 20):
        for x in range(9, 39):
            c_mat = col("straw", 2 if ((x + y) % 2 == 0) else 1)
            if y >= 17:
                c_mat = col("yellow", 1)
            px(img, x, y, c_mat)

    # 4. Left & right upturned bound golden reed ends
    # Each tuple: (y, x_start, x_end, is_binding)
    left_prow_rows = [
        (3, 4, 6, False),
        (4, 3, 7, False),
        (5, 2, 7, False),
        (6, 2, 7, False),
        (7, 2, 8, True),
        (8, 2, 8, False),
        (9, 2, 9, False),
        (10, 3, 9, False),
        (11, 3, 10, False),
        (12, 3, 10, True),
        (13, 4, 11, False),
        (14, 4, 11, False),
        (15, 5, 12, False),
        (16, 5, 12, False),
        (17, 6, 12, False),
        (18, 7, 13, False),
        (19, 8, 13, False),
    ]
    for y, xs, xe, is_bind in left_prow_rows:
        if y == 3:
            hline(img, xs, xe, y, col("yellow", 0))
            continue
        w = xe - xs
        for x in range(xs, xe + 1):
            if x == xs or (x == xe and y < 17):
                px(img, x, y, col("red", 0) if is_bind else col("yellow", 0))
            elif y == 4 and x in (xs, xe):
                px(img, x, y, col("yellow", 0))
            else:
                t = (x - xs) / max(1, w)
                if is_bind:
                    s = 4 if t < 0.35 else (3 if t < 0.7 else 1)
                    px(img, x, y, col("red", s))
                else:
                    if t < 0.28:
                        px(img, x, y, col("yellow", 5 if y < 13 else 4))
                    elif t < 0.58:
                        px(img, x, y, col("yellow", 4) if (y % 2 == 0) else col("straw", 4))
                    elif t < 0.82:
                        px(img, x, y, col("yellow", 3))
                    else:
                        px(img, x, y, col("yellow", 2))

        # Mirror right upturned reed end with top-left lighting
        rxs = 47 - xe
        rxe = 47 - xs
        rw = rxe - rxs
        for x in range(rxs, rxe + 1):
            if (x == rxs and y < 17) or x == rxe:
                px(img, x, y, col("red", 0) if is_bind else col("yellow", 0))
            else:
                t = (x - rxs) / max(1, rw)
                if is_bind:
                    s = 3 if t < 0.35 else (2 if t < 0.7 else 1)
                    px(img, x, y, col("red", s))
                else:
                    if t < 0.30:
                        px(img, x, y, col("yellow", 4))
                    elif t < 0.62:
                        px(img, x, y, col("yellow", 3) if (y % 2 == 0) else col("straw", 3))
                    elif t < 0.84:
                        px(img, x, y, col("yellow", 2))
                    else:
                        px(img, x, y, col("yellow", 1))
    hline(img, 41, 43, 3, col("yellow", 0))

    # 5. Blue kneeling pad nestled inside the shallow boat between upturned ends
    hline(img, 14, 33, 13, col("blue", 0))
    for y in range(14, 19):
        px(img, 13, y, col("blue", 0))
        px(img, 34, y, col("blue", 0))
        for x in range(14, 34):
            if y == 14:
                s = 5 if x < 25 else (4 if x < 31 else 3)
            elif y == 15:
                s = 5 if x == 14 else (4 if x < 29 else 3)
            elif y == 16:
                s = 4 if x == 14 else (3 if x < 28 else 2)
            elif y == 17:
                s = 3 if x < 26 else 2
            else:  # y == 18 front cushion bolster edge
                s = 2 if x < 24 else 1
            px(img, x, y, col("blue", s))

    # Quilted tufting dimples on the top plane of the blue pad
    for tx in (18, 23, 29):
        px(img, tx, 15, col("blue", 1))
        px(img, tx + 1, 15, col("blue", 2))
        px(img, tx, 16, col("blue", 5 if tx < 29 else 4))
    hline(img, 14, 33, 19, col("blue", 0))

    # 6. Front bundled golden reed gunwale & lower hull face
    hline(img, 13, 34, 19, col("yellow", 0))
    for y in range(20, 26):
        if y == 20:
            xs, xe = 8, 39
        elif y == 21:
            xs, xe = 8, 39
        elif y == 22:
            xs, xe = 9, 38
        elif y == 23:
            xs, xe = 10, 37
        elif y == 24:
            xs, xe = 11, 36
        else:
            xs, xe = 13, 34

        if y == 25:
            hline(img, xs, xe, y, col("yellow", 0))
            continue

        px(img, xs, y, col("yellow", 0))
        px(img, xe, y, col("yellow", 0))
        if y == 24:
            px(img, xs + 1, y, col("yellow", 0))
            px(img, xe - 1, y, col("yellow", 0))

        for x in range(xs + 1, xe):
            if y == 24 and x in (xs + 1, xe - 1):
                continue
            right_bias = 1 if x > 28 else 0
            if y == 20:
                s = 5 if x < 23 else (4 if x < 33 else 3)
                px(img, x, y, col("yellow", s))
            elif y == 21:
                px(img, x, y, col("straw", 4 - right_bias) if (x % 4 != 0) else col("yellow", 3 - right_bias))
            elif y == 22:
                px(img, x, y, col("yellow", 3 - right_bias))
            elif y == 23:
                px(img, x, y, col("straw", 2) if x < 27 else col("yellow", 1))
            elif y == 24:
                px(img, x, y, col("yellow", 2 if x < 24 else 1))

    # Vertical cord lashings binding the front reed hull
    for lx in (13, 19, 24, 29, 34):
        px(img, lx, 20, col("red", 4 if lx < 26 else 3))
        px(img, lx, 21, col("red", 3 if lx < 26 else 2))
        px(img, lx, 22, col("red", 2))
        px(img, lx, 23, col("red", 1))
        if 13 < lx < 34:
            px(img, lx, 24, col("red", 0))

    # 7. Low wooden crossbar for the forearms on short uprights above rear rim
    # Clear 1px daylight between posts at y=9 so the elevated bar reads unmistakably
    for px_post, s_mid in ((15, 4), (30, 3)):
        for py in range(8, 12):
            px(img, px_post, py, col("wood", 0))
            px(img, px_post + 1, py, col("cedar", s_mid))
            px(img, px_post + 2, py, col("wood", 0))
        hline(img, px_post, px_post + 2, 12, col("wood", 0))

    # Horizontal forearm crossbar (x=12..35, y=4..8)
    hline(img, 13, 34, 4, col("wood", 0))
    for y, s_left, s_right in ((5, 6, 5), (6, 4, 3), (7, 2, 1)):
        px(img, 12, y, col("wood", 0))
        px(img, 35, y, col("wood", 0))
        for x in range(13, 35):
            s = s_left if x < 26 else s_right
            if x == 13 and y == 5:
                s = 6
            px(img, x, y, col("cedar", s))
    hline(img, 13, 34, 8, col("wood", 0))
    # Connect posts cleanly into underside of crossbar
    px(img, 16, 8, col("cedar", 2))
    px(img, 31, 8, col("cedar", 1))

    return img


def _stamp_wheat_ear(
    img: Image.Image,
    x0: int,
    y0: int,
    pattern: list[tuple[int, str]],
    lit_right_from_flame: bool = False,
) -> None:
    """Stamp a sculpted 6px-wide bronze wheat ear from a character shading map."""
    for dy, (dx_off, row_str) in enumerate(pattern):
        for dx, ch in enumerate(row_str):
            if ch == ".":
                continue
            shade = int(ch)
            if lit_right_from_flame and dx in (1, 2) and shade >= 4:
                shade = min(7, shade + 1)
            px(img, x0 + dx_off + dx, y0 + dy, col("cha", shade))


def draw_crown_of_wheat_lamp() -> Image.Image:
    """32x32: Five broad bronze wheat ears around a single amber flame, stems joining shallow oil cup on splayed foot."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow
    hline(img, 8, 23, 28, col("ink", 1))
    hline(img, 10, 21, 28, col("ink", 0))
    hline(img, 7, 24, 29, col("ink", 1))
    hline(img, 10, 21, 29, col("ink", 0))
    hline(img, 10, 21, 30, col("ink", 1))

    # 2. Splayed bronze foot (y=22..28, x=7..24)
    foot_rows = [
        (22, 12, [0, 5, 6, 5, 4, 3, 2, 0]),
        (23, 12, [0, 4, 5, 4, 3, 2, 1, 0]),
        (24, 10, [0, 5, 6, 6, 5, 4, 4, 3, 3, 2, 1, 0]),
        (25, 8, [0, 5, 6, 7, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0]),
        (26, 7, [0, 5, 6, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 2, 1, 1, 0]),
        (27, 7, [0, 2, 3, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 1, 1, 1, 0, 0]),
        (28, 9, [0] * 14),
    ]
    for y, xs, shades in foot_rows:
        for i, s in enumerate(shades):
            px(img, xs + i, y, col("cha", s))

    # 3. Back stem & Ear 1 (Back-Center wheat ear, x=13..18, y=0..7)
    for sy in range(7, 15):
        px(img, 14, sy, col("cha", 0))
        px(img, 15, sy, col("cha", 5))
        px(img, 16, sy, col("cha", 3))
        px(img, 17, sy, col("cha", 0))

    ear_center = [
        (0, "..00.."),
        (0, ".0750."),
        (0, "076340"),
        (0, "052640"),
        (0, "076230"),
        (0, "042630"),
        (0, "065320"),
        (0, ".0320."),
    ]
    _stamp_wheat_ear(img, 13, 0, ear_center)

    # 4. Ear 2 (Upper-Left, x=1..6, y=3..10) & Ear 3 (Upper-Right, x=25..30, y=3..10) + curved outer stems
    # Left outer stem curving into shallow oil cup
    left_stem = [
        (11, 2, [0, 6, 4, 0]),
        (12, 3, [0, 6, 4, 0]),
        (13, 3, [0, 6, 5, 3, 0]),
        (14, 4, [0, 6, 4, 0]),
        (15, 4, [0, 6, 5, 3, 0]),
        (16, 5, [0, 6, 4, 0]),
        (17, 5, [0, 5, 4, 2, 0]),
        (18, 6, [0, 5, 4, 2, 0]),
        (19, 7, [0, 5, 4, 3, 0]),
    ]
    for y, xs, shades in left_stem:
        for i, s in enumerate(shades):
            px(img, xs + i, y, col("cha", s))

    # Right outer stem curving into shallow oil cup
    right_stem = [
        (11, 26, [0, 5, 3, 0]),
        (12, 25, [0, 5, 3, 0]),
        (13, 24, [0, 5, 4, 2, 0]),
        (14, 24, [0, 5, 2, 0]),
        (15, 23, [0, 5, 3, 2, 0]),
        (16, 23, [0, 4, 2, 0]),
        (17, 22, [0, 4, 3, 1, 0]),
        (18, 21, [0, 4, 3, 1, 0]),
        (19, 21, [0, 4, 2, 1, 0]),
    ]
    for y, xs, shades in right_stem:
        for i, s in enumerate(shades):
            px(img, xs + i, y, col("cha", s))

    ear_upper_left = [
        (0, ".00..."),
        (0, "0760.."),
        (0, "07640."),
        (0, "052740"),
        (0, "076240"),
        (0, "052640"),
        (0, ".06530"),
        (0, ".0430."),
    ]
    _stamp_wheat_ear(img, 1, 3, ear_upper_left)

    ear_upper_right = [
        (0, "...00."),
        (0, "..0640"),
        (0, ".06530"),
        (0, "065230"),
        (0, "052530"),
        (0, "065220"),
        (0, "05420."),
        (0, ".0420."),
    ]
    _stamp_wheat_ear(img, 25, 3, ear_upper_right, lit_right_from_flame=True)

    # 5. Shallow bronze oil cup (y=14..21, x=7..24) with glowing oil pool
    hline(img, 10, 21, 14, col("cha", 0))
    for y in range(15, 22):
        if y == 15:
            xs, xe = 8, 23
        elif y in (16, 17, 18):
            xs, xe = 7, 24
        elif y == 19:
            xs, xe = 7, 24
        elif y == 20:
            xs, xe = 8, 23
        else:
            xs, xe = 10, 21

        if y == 21:
            hline(img, xs, xe, y, col("cha", 0))
            px(img, 13, 21, col("cha", 5))
            px(img, 14, 21, col("cha", 5))
            px(img, 15, 21, col("cha", 4))
            px(img, 16, 21, col("cha", 3))
            px(img, 17, 21, col("cha", 2))
            px(img, 18, 21, col("cha", 2))
            continue

        px(img, xs, y, col("cha", 0))
        px(img, xe, y, col("cha", 0))
        for x in range(xs + 1, xe):
            if y == 15:
                if 10 <= x <= 21:
                    px(img, x, y, col("orange", 1 if x in (10, 21) else 2))
                else:
                    px(img, x, y, col("cha", 6 if x < 16 else 4))
            elif y in (16, 17):
                if 9 <= x <= 22:
                    dist = abs(x - 15.5)
                    s_oil = 4 if dist < 2.2 else (3 if dist < 4.0 else (2 if dist < 5.5 else 0))
                    px(img, x, y, col("orange", s_oil))
                else:
                    px(img, x, y, col("cha", 6 if x < 16 else 3))
            elif y == 18:
                # Front bronze rim of shallow oil cup
                s_rim = 7 if x < 13 else (6 if x < 17 else (4 if x < 21 else 3))
                px(img, x, y, col("cha", s_rim))
            elif y == 19:
                s_bowl = 5 if x < 14 else (4 if x < 18 else (3 if x < 21 else 2))
                px(img, x, y, col("cha", s_bowl))
            elif y == 20:
                s_bowl = 4 if x < 14 else (3 if x < 18 else 1)
                px(img, x, y, col("cha", s_bowl))

    # Central bronze wick collar in the oil pool
    hline(img, 14, 17, 17, col("cha", 1))

    # 6. Single central amber flame rising from oil cup (x=13..18, y=8..16)
    # Every pixel uses orange/yellow ramps with dark amber outline
    flame_rows = [
        (8, 15, [("orange", 2), ("orange", 1)]),
        (9, 14, [("orange", 1), ("orange", 4), ("orange", 3), ("orange", 1)]),
        (10, 14, [("orange", 2), ("yellow", 4), ("orange", 4), ("orange", 1)]),
        (11, 13, [("orange", 1), ("orange", 4), ("yellow", 5), ("yellow", 4), ("orange", 3), ("orange", 1)]),
        (12, 13, [("orange", 1), ("orange", 4), ("yellow", 5), ("yellow", 5), ("orange", 4), ("orange", 1)]),
        (13, 13, [("orange", 1), ("orange", 5), ("yellow", 5), ("yellow", 5), ("orange", 4), ("orange", 1)]),
        (14, 13, [("orange", 1), ("orange", 4), ("yellow", 5), ("yellow", 4), ("orange", 3), ("orange", 1)]),
        (15, 13, [("orange", 1), ("orange", 3), ("orange", 5), ("orange", 4), ("orange", 2), ("orange", 1)]),
        (16, 14, [("orange", 1), ("orange", 4), ("orange", 3), ("orange", 1)]),
    ]
    for fy, xs, cols_row in flame_rows:
        for i, (r_name, r_idx) in enumerate(cols_row):
            px(img, xs + i, fy, col(r_name, r_idx))

    # 7. Ear 4 (Front-Left, x=6..11, y=10..17) & Ear 5 (Front-Right, x=20..25, y=10..17) + stems joining cup
    ear_front_left = [
        (0, "..00.."),
        (0, ".0760."),
        (0, "076440"),
        (0, "052750"),
        (0, "076240"),
        (0, "052640"),
        (0, "065330"),
        (0, ".0530."),
    ]
    _stamp_wheat_ear(img, 6, 10, ear_front_left)

    ear_front_right = [
        (0, "..00.."),
        (0, ".0640."),
        (0, "075320"),
        (0, "062530"),
        (0, "065220"),
        (0, "052420"),
        (0, "054210"),
        (0, ".0420."),
    ]
    _stamp_wheat_ear(img, 20, 10, ear_front_right, lit_right_from_flame=True)

    # Front two stems sweeping down across the shallow cup to join at its base collar
    front_left_stem = [
        (18, 8, [0, 6, 5, 0]),
        (19, 9, [0, 6, 5, 3, 0]),
        (20, 10, [0, 6, 5, 4, 0]),
        (21, 11, [0, 5, 4, 3]),
    ]
    for y, xs, shades in front_left_stem:
        for i, s in enumerate(shades):
            px(img, xs + i, y, col("cha", s))

    front_right_stem = [
        (18, 20, [0, 5, 3, 0]),
        (19, 18, [0, 5, 3, 2, 0]),
        (20, 17, [0, 4, 3, 2, 0]),
        (21, 17, [3, 3, 2, 0]),
    ]
    for y, xs, shades in front_right_stem:
        for i, s in enumerate(shades):
            px(img, xs + i, y, col("cha", s))

    return img


def draw_melon_offering_sledge() -> Image.Image:
    """48x32: Deeply ribbed golden melon lengthwise on red lacquer sled, two white cloth bands, curled runners in front."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under sled runners
    hline(img, 6, 44, 28, col("ink", 1))
    hline(img, 9, 42, 28, col("ink", 0))
    hline(img, 6, 44, 29, col("ink", 1))
    hline(img, 10, 41, 29, col("ink", 0))
    hline(img, 11, 40, 30, col("ink", 1))

    # 2. Far curled red-lacquer runner visible in front-left (3/4 depth offset)
    far_curl = [
        (12, 3, [0, 0, 0]),
        (13, 2, [0, 5, 4, 3, 0]),
        (14, 1, [0, 5, 3, 0, 3, 0]),
        (15, 1, [0, 4, 2, 0, 0, 0]),
        (16, 1, [0, 4, 2, 0]),
        (17, 1, [0, 3, 2, 0]),
        (18, 2, [0, 3, 3, 2, 0]),
        (19, 3, [0, 2, 3, 3, 2, 2, 2, 0]),
        (20, 4, [0, 0, 0, 2, 2, 1, 0]),
    ]
    for y, xs, shades in far_curl:
        for i, s in enumerate(shades):
            px(img, xs + i, y, col("red", s))

    # Front crossbar tying far runner to near runner
    hline(img, 6, 10, 19, col("red", 0))
    hline(img, 6, 10, 20, col("red", 4))
    hline(img, 6, 10, 21, col("red", 2))

    # 3. Red lacquer sled upper tray / deck (visible around ends of melon in 3/4 view)
    hline(img, 11, 44, 15, col("red", 0))
    for y in range(16, 21):
        xs = 10 if y >= 17 else 11
        xe = 45 if y >= 18 else 44
        px(img, xs, y, col("red", 0))
        px(img, xe, y, col("red", 0))
        for x in range(xs + 1, xe):
            if x < 16:
                s = 5 if (y == 16 and x < 14) else 4
            elif x > 39:
                s = 3 if y < 19 else 2
            else:
                s = 3
            px(img, x, y, col("red", s))

    # 4. Single deeply ribbed golden melon sitting lengthwise (x=12..42, y=3..20)
    cx, cy = 27.2, 11.8
    rx, ry = 14.8, 8.7
    grooves = (-0.60, -0.20, 0.20, 0.58)
    melon_mask: set[tuple[int, int]] = set()
    melon_grooves: set[tuple[int, int]] = set()

    for y in range(2, 22):
        for x in range(12, 43):
            nx = (x - cx) / rx
            if abs(nx) >= 1.0:
                continue
            base_ry = ry * math.sqrt(max(0.0, 1.0 - nx * nx))
            if base_ry < 0.8:
                continue
            v = (y - cy) / base_ry
            # Subtle lobe scalloping along outer profile so ribs look deeply sculpted
            min_g_dist = min(abs(v - g) for g in grooves)
            scallop = 1.0 - (0.06 if (min_g_dist < 0.09 and abs(nx) < 0.82) else 0.0)
            if abs(v) <= scallop:
                melon_mask.add((x, y))

    for (x, y) in melon_mask:
        is_outline = any(
            (x + dx, y + dy) not in melon_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            px(img, x, y, col("yellow", 0))
            continue

        nx = (x - cx) / rx
        base_ry = ry * math.sqrt(max(0.01, 1.0 - nx * nx))
        v = (y - cy) / base_ry

        # Determine closest longitudinal rib groove
        g_idx = min(range(len(grooves)), key=lambda i: abs(v - grooves[i]))
        g_val = grooves[g_idx]
        g_dist = abs(v - g_val)
        groove_thresh = 0.075 + 0.015 * (1.0 - abs(nx))

        # Overall 3D top-left lighting across melon ellipsoid
        light = -0.38 * nx - 0.58 * v + 0.52

        if abs(nx) < 0.86 and g_dist < groove_thresh:
            melon_grooves.add((x, y))
            if light > 0.35:
                px(img, x, y, col("orange", 2) if g_idx in (1, 2) else col("yellow", 1))
            elif light > 0.05:
                px(img, x, y, col("yellow", 1))
            else:
                px(img, x, y, col("yellow", 0))
        else:
            # Find which lobe we are on to add local convex rib roundness
            bounds = [-1.05, *grooves, 1.05]
            lobe_light = 0.0
            for bi in range(len(bounds) - 1):
                if bounds[bi] <= v <= bounds[bi + 1]:
                    lt = (v - bounds[bi]) / max(0.05, bounds[bi + 1] - bounds[bi])
                    # Top edge of each lobe catches extra light; lower edge rolls into groove shadow
                    lobe_light = 0.20 * (0.5 - lt)
                    break

            total_l = light + lobe_light
            if total_l > 0.80:
                px(img, x, y, col("yellow", 5))
            elif total_l > 0.54:
                px(img, x, y, col("yellow", 4))
            elif total_l > 0.26:
                px(img, x, y, col("yellow", 3))
            elif total_l > 0.02:
                px(img, x, y, col("yellow", 2))
            else:
                px(img, x, y, col("yellow", 1))

    # Left blossom scar dimple & right curled woody-green melon stem
    px(img, 13, 11, col("yellow", 1))
    px(img, 13, 12, col("yellow", 0))
    px(img, 14, 12, col("yellow", 1))

    stem_pixels = [
        (42, 11, 2), (42, 12, 1),
        (43, 10, 0), (43, 11, 3), (43, 12, 1), (43, 13, 0),
        (44, 9, 0), (44, 10, 3), (44, 11, 2), (44, 12, 0),
        (45, 9, 0), (45, 10, 0),
    ]
    for sx, sy, ss in stem_pixels:
        px(img, sx, sy, col("moss", ss))

    # 5. Two white cloth bands crossing the melon's back
    for band_base_x in (20, 31):
        for y in range(3, 21):
            melon_xs = [mx for (mx, my) in melon_mask if my == y]
            if not melon_xs:
                continue
            # Slight 3D forward bow across the rounded melon belly
            bow = -1 if 8 <= y <= 15 else 0
            bx0 = band_base_x + bow
            for dx in range(4):
                bx = bx0 + dx
                if (bx, y) not in melon_mask:
                    continue
                is_top_or_bot = ((bx, y - 1) not in melon_mask) or ((bx, y + 1) not in melon_mask)
                in_groove = (bx, y) in melon_grooves
                if dx in (0, 3) or is_top_or_bot:
                    # Outline cloth band with darkest shades of white ramp
                    edge_s = 0 if (dx == 3 or y >= 16 or is_top_or_bot) else 1
                    px(img, bx, y, col("white", edge_s))
                else:
                    if in_groove:
                        # Subtle dip crease where taut cloth crosses deep melon rib groove
                        px(img, bx, y, col("white", 3 if y < 13 else 2))
                    elif y <= 6:
                        px(img, bx, y, col("white", 5))
                    elif y <= 11:
                        px(img, bx, y, col("white", 6 if dx == 1 else 5))
                    elif y <= 15:
                        px(img, bx, y, col("white", 4))
                    elif y <= 18:
                        px(img, bx, y, col("white", 3))
                    else:
                        px(img, bx, y, col("white", 2))

    # 6. Red lacquer sled front side-rail cradling melon + white cloth anchor tabs
    for x in range(10, 45):
        # Cradle ends rise 1px at corners
        top_y = 20 if (x < 14 or x > 40) else 21
        if top_y == 20:
            px(img, x, 20, col("red", 5 if x < 14 else 3))
        s_lip = 5 if x < 22 else (4 if x < 35 else 3)
        px(img, x, 21, col("red", s_lip if top_y == 21 else (3 if x < 20 else 2)))
        px(img, x, 22, col("red", 3 if x < 28 else 2))
        px(img, x, 23, col("red", 2 if x < 26 else 1))
        px(img, x, 24, col("red", 0))
    for y in range(20, 25):
        px(img, 9 if y >= 21 else 10, y, col("red", 0))
        px(img, 45, y, col("red", 0))

    # White cloth band tie-down tabs overlapping the sled front rail
    for tab_x in (20, 31):
        for dx, ws_top, ws_bot in ((0, 0, 0), (1, 4, 2), (2, 3, 2), (3, 0, 0)):
            px(img, tab_x + dx, 20, col("white", ws_top))
            px(img, tab_x + dx, 21, col("white", ws_bot))
        hline(img, tab_x + 1, tab_x + 2, 22, col("white", 0))

    # 7. Near sled stanchions, full horizontal runner & prominent curled runner scroll in front
    for sx in (14, 26, 38):
        for sy in (24, 25, 26):
            px(img, sx, sy, col("red", 0))
            px(img, sx + 1, sy, col("red", 3 if sx < 30 else 2))
            px(img, sx + 2, sy, col("red", 2 if sx < 30 else 1))
            px(img, sx + 3, sy, col("red", 0))

    # Shadow visible in gaps between runner stanchions
    for gx in list(range(18, 26)) + list(range(30, 38)):
        px(img, gx, 25, col("ink", 0))

    # Horizontal near runner blade (x=9..45, y=25..28) with slight rear uptick
    for x in range(9, 43):
        if x not in (15, 16, 27, 28, 39, 40):
            px(img, x, 26, col("red", 0))
        s_run = 4 if x < 24 else (3 if x < 36 else 2)
        px(img, x, 27, col("red", s_run))
        px(img, x, 28, col("red", 0))
    # Rear runner bevel uptick
    for rx, ry, rs in ((43, 26, 2), (44, 25, 2)):
        px(img, rx, ry - 1, col("red", 0))
        px(img, rx, ry, col("red", rs))
        px(img, rx, ry + 1, col("red", 0))
    px(img, 45, 25, col("red", 0))

    # Prominent near curled runner scroll in front (x=3..10, y=16..28)
    near_curl = [
        (16, 5, [0, 0, 0, 0]),
        (17, 4, [0, 5, 5, 4, 3, 0]),
        (18, 3, [0, 5, 4, 0, 0, 3, 2, 0]),
        (19, 3, [0, 5, 3, 0, None, 0, 3, 0]),
        (20, 3, [0, 4, 3, 0, 0, 3, 0]),
        (21, 3, [0, 4, 3, 0, 0]),
        (22, 3, [0, 4, 3, 0]),
        (23, 3, [0, 4, 3, 0]),
        (24, 4, [0, 4, 3, 0]),
        (25, 5, [0, 4, 3, 2, 0]),
        (26, 6, [0, 4, 4, 3, 0]),
        (27, 7, [0, 3, 4, 4]),
        (28, 8, [0, 0, 0]),
    ]
    for y, xs, shades in near_curl:
        for i, s in enumerate(shades):
            if s is not None:
                px(img, xs + i, y, col("red", s))

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-temple-reedboat-kneeler", (48, 32), draw_reedboat_kneeler()),
        ("fa-temple-crown-of-wheat-lamp", (32, 32), draw_crown_of_wheat_lamp()),
        ("fa-temple-melon-offering-sledge", (48, 32), draw_melon_offering_sledge()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()