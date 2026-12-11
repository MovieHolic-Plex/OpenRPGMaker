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
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for cols in PAL.values() for rgb in cols}


def put_px(img: Image.Image, x: int, y: int, rgb: tuple[int, int, int] | None) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        if rgb is None:
            img.putpixel((x, y), (0, 0, 0, 0))
        else:
            img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def hline(img: Image.Image, x1: int, x2: int, y: int, rgb: tuple[int, int, int] | None) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put_px(img, x, y, rgb)


def vline(img: Image.Image, x: int, y1: int, y2: int, rgb: tuple[int, int, int] | None) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put_px(img, x, y, rgb)


def fill_box(
    img: Image.Image, x1: int, y1: int, x2: int, y2: int, rgb: tuple[int, int, int] | None
) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    if rgb is not None:
        draw = ImageDraw.Draw(img)
        draw.rectangle([x1, y1, x2, y2], fill=(rgb[0], rgb[1], rgb[2], 255))
    else:
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                put_px(img, x, y, None)


def draw_thimble_rack() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    st = PAL["steel"]
    asp = PAL["asphalt"]
    ink = PAL["ink"]

    # Ground contact shadow under rack feet and rail span
    fill_box(img, 5, 27, 26, 28, ink[0])
    hline(img, 3, 28, 29, asp[0])
    hline(img, 2, 5, 29, ink[0])
    hline(img, 26, 29, 29, ink[0])
    hline(img, 4, 27, 30, ink[0])

    # Rack back rail and dark tarred slot trough
    hline(img, 2, 29, 15, dw[0])
    hline(img, 2, 29, 16, dw[4])
    put_px(img, 11, 16, dw[5])
    put_px(img, 20, 16, dw[5])
    fill_box(img, 3, 17, 28, 18, dw[0])

    # Left cheek post in 3/4 view (top plane y=13..20, front face y=21..28)
    hline(img, 1, 3, 13, dw[0])
    for y in range(14, 20):
        put_px(img, 1, y, dw[0])
        put_px(img, 2, y, wd[4] if y <= 16 else dw[4])
        put_px(img, 3, y, dw[0])
    put_px(img, 2, 17, asp[1])
    put_px(img, 1, 20, dw[0])
    put_px(img, 2, 20, wd[5])
    put_px(img, 3, 20, dw[5])
    for y in range(21, 28):
        put_px(img, 1, y, dw[0])
        put_px(img, 2, y, dw[4] if y < 25 else dw[3])
        put_px(img, 3, y, dw[2])
    put_px(img, 2, 22, asp[1])
    put_px(img, 2, 23, st[4])
    put_px(img, 2, 24, asp[0])
    fill_box(img, 4, 26, 4, 27, dw[2])
    vline(img, 5, 26, 28, dw[0])
    hline(img, 1, 4, 28, dw[0])

    # Right cheek post in 3/4 view (top plane y=13..20, front face y=21..28)
    hline(img, 28, 30, 13, dw[0])
    for y in range(14, 20):
        put_px(img, 28, y, dw[0])
        put_px(img, 29, y, dw[5] if y <= 15 else dw[3])
        put_px(img, 30, y, dw[0])
    put_px(img, 29, 18, asp[1])
    put_px(img, 28, 20, dw[4])
    put_px(img, 29, 20, dw[5])
    put_px(img, 30, 20, dw[0])
    for y in range(21, 28):
        put_px(img, 28, y, dw[3])
        put_px(img, 29, y, dw[2] if y < 25 else dw[1])
        put_px(img, 30, y, dw[0])
    put_px(img, 29, 23, st[3])
    put_px(img, 29, 24, asp[0])
    put_px(img, 28, 25, asp[1])
    fill_box(img, 27, 26, 27, 27, dw[2])
    vline(img, 26, 26, 28, dw[0])
    hline(img, 27, 30, 28, dw[0])

    # Slot dividers running front-to-back at x=11 and x=20
    for dx_div in (11, 20):
        put_px(img, dx_div, 15, dw[0])
        put_px(img, dx_div, 16, dw[5])
        put_px(img, dx_div, 17, dw[5])
        put_px(img, dx_div, 18, wd[4])

    # Three heavy iron rope thimbles standing point-up with clear teardrop daylight holes
    thimble_rows = {
        2: [(3, st[0]), (4, st[0])],
        3: [(2, st[0]), (3, st[5]), (4, st[3]), (5, st[0])],
        4: [(2, st[0]), (3, st[6]), (4, st[2]), (5, st[0])],
        5: [(1, st[0]), (2, st[5]), (3, st[4]), (4, st[2]), (5, st[1]), (6, st[0])],
        6: [(1, st[0]), (2, st[5]), (3, st[0]), (4, st[0]), (5, st[3]), (6, st[0])],
        7: [(1, st[0]), (2, st[4]), (3, None), (4, None), (5, st[2]), (6, st[0])],
        8: [(0, st[0]), (1, st[5]), (2, st[1]), (3, None), (4, None), (5, st[3]), (6, st[2]), (7, st[0])],
        9: [(0, st[0]), (1, st[5]), (2, st[0]), (3, None), (4, None), (5, st[0]), (6, st[3]), (7, st[0])],
        10: [(0, st[0]), (1, st[5]), (2, None), (3, None), (4, None), (5, None), (6, st[3]), (7, st[0])],
        11: [(0, st[0]), (1, st[4]), (2, None), (3, None), (4, None), (5, None), (6, st[4]), (7, st[0])],
        12: [(0, st[0]), (1, st[4]), (2, None), (3, None), (4, None), (5, None), (6, st[3]), (7, st[0])],
        13: [(0, st[0]), (1, st[3]), (2, None), (3, None), (4, None), (5, None), (6, st[2]), (7, st[0])],
        14: [(0, st[0]), (1, st[4]), (2, st[5]), (3, None), (4, None), (5, st[5]), (6, st[2]), (7, st[0])],
        15: [(0, st[0]), (1, st[3]), (2, st[5]), (3, st[6]), (4, st[5]), (5, st[4]), (6, st[2]), (7, st[0])],
        16: [(0, st[0]), (1, st[2]), (2, st[4]), (3, st[4]), (4, st[3]), (5, st[2]), (6, st[1]), (7, st[0])],
        17: [(0, st[0]), (1, st[1]), (2, st[3]), (3, st[3]), (4, st[2]), (5, st[1]), (6, st[1]), (7, st[0])],
        18: [(1, st[0]), (2, st[1]), (3, st[2]), (4, st[1]), (5, st[1]), (6, st[0])],
    }
    for x0 in (3, 12, 21):
        for y, cols in thimble_rows.items():
            for dx, col in cols:
                put_px(img, x0 + dx, y, col)

    # Low front rail in 3/4 view (top plane y=19..20, front face y=21..26)
    for x in range(3, 29):
        put_px(img, x, 19, dw[4])
    for x in (5, 6, 14, 15, 23, 24):
        put_px(img, x, 19, wd[4])
    for x in (9, 10, 19, 20):
        put_px(img, x, 19, asp[1])

    for x in range(3, 29):
        put_px(img, x, 20, dw[5] if x < 21 else dw[4])
    for x in (4, 5, 6, 13, 14):
        put_px(img, x, 20, wd[5])
    put_px(img, 10, 20, asp[2])
    put_px(img, 20, 20, asp[1])

    for y in range(21, 26):
        base = dw[3] if y in (21, 22, 24) else dw[2]
        for x in range(4, 28):
            put_px(img, x, y, base if x < 22 else dw[2])

    hline(img, 4, 16, 21, dw[4])
    hline(img, 5, 26, 23, dw[1])
    for tx, ty in [(8, 21), (9, 21), (9, 22), (9, 23), (17, 21), (17, 22), (25, 21), (25, 22), (25, 23)]:
        put_px(img, tx, ty, asp[0] if ty >= 22 else asp[1])
    put_px(img, 10, 22, asp[2])
    for rx in (11, 20):
        put_px(img, rx, 22, st[4])
        put_px(img, rx, 23, st[1])
    hline(img, 4, 27, 25, dw[1])
    hline(img, 5, 26, 26, dw[0])

    return img


def draw_cabin_washstand() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    tl = PAL["tile"]
    bl = PAL["blue"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    yl = PAL["yellow"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    st = PAL["steel"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Ground contact shadow under cabinet feet
    fill_box(img, 9, 44, 22, 45, pav[0])
    hline(img, 9, 22, 45, ink[0])
    hline(img, 6, 25, 46, ink[0])

    # Narrow blue teak cabinet top plane (y=2..11, x=4..27)
    hline(img, 5, 26, 2, bl[0])
    put_px(img, 4, 3, bl[0])
    hline(img, 5, 26, 3, tl[5])
    put_px(img, 27, 3, bl[0])

    for y in range(4, 10):
        put_px(img, 4, y, bl[0])
        put_px(img, 5, y, tl[6] if y < 8 else tl[5])
        for x in range(6, 26):
            shade = tl[4] if (x + y < 26) else tl[3]
            if x < 14 and y in (4, 5):
                shade = bl[4]
            put_px(img, x, y, shade)
        put_px(img, 26, y, tl[3])
        put_px(img, 27, y, bl[0])
    hline(img, 6, 25, 6, tl[2])
    hline(img, 6, 25, 8, tl[2])

    put_px(img, 4, 10, bl[0])
    hline(img, 5, 17, 10, tl[6])
    hline(img, 18, 26, 10, tl[5])
    put_px(img, 27, 10, bl[0])
    put_px(img, 4, 11, bl[0])
    hline(img, 5, 17, 11, bl[3])
    hline(img, 18, 26, 11, tl[2])
    put_px(img, 27, 11, bl[0])

    # Cabinet stiles and frame (x=5..26, y=12..45)
    hline(img, 5, 26, 12, bl[0])
    for y in range(13, 45):
        put_px(img, 5, y, bl[0])
        put_px(img, 26, y, bl[0])
        put_px(img, 6, y, tl[4] if y > 32 or y < 18 else tl[2])
        put_px(img, 7, y, bl[2] if y > 32 or y < 18 else tl[1])
        put_px(img, 24, y, tl[2] if y > 32 or y < 18 else tl[1])
        put_px(img, 25, y, bl[1])

    # Recessed teak alcove above folded-down basin (x=8..23, y=12..17)
    hline(img, 8, 23, 12, dw[0])
    for y in range(13, 18):
        for x in range(8, 24):
            if x <= 9 or y == 13:
                col = dw[1]
            elif x in (12, 16, 20):
                col = dw[2]
            else:
                col = wd[2] if x < 18 else dw[3]
            put_px(img, x, y, col)

    # Brass water spigot on back alcove panel
    hline(img, 14, 17, 12, yl[0])
    put_px(img, 13, 13, yl[0])
    put_px(img, 14, 13, yl[5])
    put_px(img, 15, 13, yl[4])
    put_px(img, 16, 13, yl[3])
    put_px(img, 17, 13, yl[0])
    put_px(img, 14, 14, yl[0])
    put_px(img, 15, 14, yl[5])
    put_px(img, 16, 14, yl[2])
    put_px(img, 17, 14, yl[0])
    put_px(img, 14, 15, yl[0])
    put_px(img, 15, 15, yl[4])
    put_px(img, 16, 15, yl[1])
    put_px(img, 17, 15, yl[0])

    # Lower cabinet slatted door (x=8..23, y=31..42)
    fill_box(img, 8, 28, 23, 31, tl[1])
    hline(img, 8, 23, 32, bl[0])
    for y in range(33, 42):
        put_px(img, 8, y, bl[1])
        put_px(img, 23, y, bl[0])
        for x in range(9, 23):
            if y <= 34:
                col = tl[2] if x not in (11, 14, 17, 20) else tl[1]
            else:
                if x in (11, 14, 17, 20):
                    col = tl[2]
                else:
                    col = tl[4] if x < 17 else bl[2]
            put_px(img, x, y, col)
    hline(img, 8, 23, 41, bl[1])

    # Brass door latch knob
    fill_box(img, 19, 37, 21, 38, yl[0])
    put_px(img, 20, 37, yl[5])
    put_px(img, 20, 38, yl[3])

    # Lower cabinet apron and short corner feet
    hline(img, 6, 25, 42, tl[3])
    hline(img, 9, 22, 43, bl[0])
    for y in (43, 44):
        put_px(img, 5, y, bl[0])
        put_px(img, 6, y, tl[4])
        put_px(img, 7, y, tl[2])
        put_px(img, 8, y, bl[0])
    hline(img, 5, 8, 45, bl[0])
    for y in (43, 44):
        put_px(img, 23, y, bl[0])
        put_px(img, 24, y, tl[3])
        put_px(img, 25, y, bl[1])
        put_px(img, 26, y, bl[0])
    hline(img, 23, 26, 45, bl[0])

    # Lower curved enamel bowl underside visible between the two brass arms
    for y in range(26, 32):
        for x in range(9, 23):
            dx = (x - 15.5) / 7.2
            dy = (y - 24.5) / 6.8
            if dx * dx + dy * dy <= 1.0:
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, 1)):
                    ndx = (x + ox - 15.5) / 7.2
                    ndy = (y + oy - 24.5) / 6.8
                    if ndx * ndx + ndy * ndy > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    put_px(img, x, y, cw[0])
                elif x < 14:
                    put_px(img, x, y, cw[3])
                elif x < 18:
                    put_px(img, x, y, cw[2])
                else:
                    put_px(img, x, y, cw[1])

    # Round white enamel basin top plane and rolled front lip
    cx_b, cy_b = 15.5, 21.0
    rx_out, ry_out = 12.3, 5.8
    rx_in, ry_in = 8.6, 3.6

    lip_bottom = {}
    col_spans = {}
    for x in range(3, 29):
        nx = abs(x - cx_b) / rx_out
        if nx <= 1.0:
            half_h = ry_out * math.sqrt(max(0.0, 1.0 - nx * nx))
            y_back = int(math.ceil(cy_b - half_h))
            y_front_top = int(math.floor(cy_b + half_h))
            y_lip_bot = y_front_top + 2
            col_spans[x] = (y_back, y_front_top, y_lip_bot)
            lip_bottom[x] = y_lip_bot

    for x, (y_back, y_front_top, y_lip_bot) in col_spans.items():
        left_span = col_spans.get(x - 1)
        right_span = col_spans.get(x + 1)
        for y in range(y_back, y_lip_bot + 1):
            is_outline = (
                y == y_back
                or y == y_lip_bot
                or left_span is None
                or y < left_span[0]
                or y > left_span[2]
                or right_span is None
                or y < right_span[0]
                or y > right_span[2]
            )
            if is_outline:
                put_px(img, x, y, cw[0])
                continue

            if y == y_lip_bot - 1:
                if x <= 11:
                    put_px(img, x, y, wh[5])
                elif x <= 19:
                    put_px(img, x, y, wh[4])
                elif x <= 24:
                    put_px(img, x, y, cw[3])
                else:
                    put_px(img, x, y, cw[2])
                continue

            if y == y_front_top:
                put_px(img, x, y, wh[6] if x <= 20 else wh[5])
                continue

            inx = (x - cx_b) / rx_in
            iny = (y - 20.6) / ry_in
            id2 = inx * inx + iny * iny
            if id2 <= 1.0:
                if id2 >= 0.76:
                    put_px(img, x, y, cw[2] if (inx + iny < 0.0) else wh[4])
                else:
                    lit = inx * 0.5 + iny * 0.8
                    if lit < -0.30:
                        put_px(img, x, y, cw[2])
                    elif lit < 0.05:
                        put_px(img, x, y, cw[3])
                    elif lit < 0.38:
                        put_px(img, x, y, wh[4])
                    elif lit < 0.68:
                        put_px(img, x, y, wh[5])
                    else:
                        put_px(img, x, y, wh[6])
            else:
                if x + y < 37:
                    put_px(img, x, y, wh[6])
                elif x < 22:
                    put_px(img, x, y, wh[5])
                else:
                    put_px(img, x, y, cw[4])

    # Center basin drain plug
    put_px(img, 15, 21, st[0])
    put_px(img, 16, 21, st[1])
    put_px(img, 15, 22, st[2])
    put_px(img, 16, 22, st[4])

    # Two chunky brass support arms directly beneath the rolled front lip
    for x in range(6, 11):
        y0 = lip_bottom[x] + 1
        y1 = 33 if x == 6 else 36
        for y in range(y0, y1 + 1):
            if x == 6 or x == 10 or y == y1 or (x == 7 and y >= 34):
                put_px(img, x, y, yl[0])
            elif y == y0:
                put_px(img, x, y, yl[2] if x < 9 else yl[1])
            elif x == 7:
                put_px(img, x, y, yl[5] if y <= 31 else yl[4])
            elif x == 8:
                put_px(img, x, y, yl[4] if y <= 32 else yl[3])
            else:
                put_px(img, x, y, yl[2] if y <= 32 else yl[1])
    put_px(img, 8, 34, yl[4])
    put_px(img, 9, 34, yl[5])
    vline(img, 11, 31, 36, bl[0])

    for x in range(21, 26):
        y0 = lip_bottom[x] + 1
        y1 = 33 if x == 25 else 36
        for y in range(y0, y1 + 1):
            if x == 21 or x == 25 or y == y1 or (x == 24 and y >= 34):
                put_px(img, x, y, yl[0])
            elif y == y0:
                put_px(img, x, y, yl[2] if x < 24 else yl[1])
            elif x == 22:
                put_px(img, x, y, yl[5] if y <= 31 else yl[4])
            elif x == 23:
                put_px(img, x, y, yl[3] if y <= 32 else yl[2])
            else:
                put_px(img, x, y, yl[1])
    put_px(img, 22, 34, yl[5])
    put_px(img, 23, 34, yl[3])
    vline(img, 25, 34, 36, bl[0])

    return img


def draw_octopus_jar_sled() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    br = PAL["brick"]
    rd = PAL["red"]
    sw = PAL["straw"]
    ink = PAL["ink"]
    sl = PAL["soil"]

    # Ground contact shadow under flat sled runner span (front curls lift clear above sand)
    hline(img, 3, 37, 30, ink[0])
    put_px(img, 2, 30, sl[0])
    put_px(img, 38, 30, sl[0])
    put_px(img, 39, 30, sl[0])

    # Far oak runner (rear tip at x=1..2 and upward front curl at x=37..43)
    put_px(img, 1, 16, wd[0])
    put_px(img, 1, 17, wd[0])
    put_px(img, 2, 16, wd[0])
    put_px(img, 2, 17, wd[4])
    put_px(img, 2, 18, wd[0])

    far_curl = {
        37: [(15, wd[0]), (16, wd[4]), (17, wd[3]), (18, wd[0])],
        38: [(15, wd[0]), (16, wd[5]), (17, wd[3]), (18, wd[0])],
        39: [(14, wd[0]), (15, wd[5]), (16, wd[3]), (17, wd[0])],
        40: [(6, wd[0]), (7, wd[0]), (12, wd[0]), (13, wd[5]), (14, wd[4]), (15, wd[2]), (16, wd[0])],
        41: [(5, wd[0]), (6, wd[6]), (7, wd[0]), (10, wd[0]), (11, wd[5]), (12, wd[4]), (13, wd[2]), (14, wd[0])],
        42: [(5, wd[0]), (6, wd[5]), (7, wd[0]), (8, wd[5]), (9, wd[4]), (10, wd[3]), (11, wd[2]), (12, wd[0])],
        43: [(6, wd[0]), (7, wd[4]), (8, wd[3]), (9, wd[2]), (10, wd[0])],
    }
    for x, pts in far_curl.items():
        for y, col in pts:
            put_px(img, x, y, col)

    # Cross-spreader bar and hemp tow lashing between curled runner tips
    put_px(img, 42, 10, wd[5])
    put_px(img, 42, 11, wd[0])
    put_px(img, 43, 10, wd[0])
    put_px(img, 43, 11, sw[4])
    put_px(img, 43, 12, sw[2])
    put_px(img, 43, 13, sw[0])
    put_px(img, 44, 11, sw[0])

    # Oak sled deck top plane with two separate recessed sockets (x=2..38, y=11..20)
    hline(img, 2, 38, 11, wd[0])
    hline(img, 3, 37, 12, wd[5])
    hline(img, 3, 37, 13, wd[4])
    for gx in (4, 5, 19, 20, 35, 36):
        put_px(img, gx, 12, wd[6])

    for y in range(12, 21):
        put_px(img, 2, y, wd[0])
        put_px(img, 3, y, wd[6] if y <= 15 else wd[5])
        put_px(img, 4, y, wd[4])

        put_px(img, 19, y, wd[5])
        put_px(img, 20, y, wd[6])
        put_px(img, 21, y, wd[4])

        put_px(img, 36, y, wd[5])
        put_px(img, 37, y, wd[4])
        put_px(img, 38, y, wd[0])

    for sx1, sx2 in ((5, 18), (22, 35)):
        hline(img, sx1 + 1, sx2 - 1, 13, wd[0])
        fill_box(img, sx1, 14, sx2, 18, wd[0])
        fill_box(img, sx1 + 1, 15, sx2 - 1, 18, wd[1])
        for cx_g in (sx1, sx2):
            put_px(img, cx_g, 13, wd[4])
            put_px(img, cx_g, 14, wd[3])
            put_px(img, cx_g, 18, wd[3])

    # Two squat red clay fishing pots seated mouth-up in the separate sockets
    for cx in (11, 29):
        hline(img, cx - 4, cx + 4, 4, br[0])

        put_px(img, cx - 5, 5, br[0])
        hline(img, cx - 4, cx - 1, 5, br[6])
        hline(img, cx, cx + 2, 5, br[5])
        hline(img, cx + 3, cx + 4, 5, br[4])
        put_px(img, cx + 5, 5, br[0])

        # Wide 3/4 dark pot mouth facing upward (y=6..8)
        put_px(img, cx - 5, 6, br[0])
        put_px(img, cx - 4, 6, br[6])
        put_px(img, cx - 3, 6, br[5])
        put_px(img, cx - 2, 6, br[0])
        put_px(img, cx - 1, 6, br[0])
        put_px(img, cx, 6, br[1])
        put_px(img, cx + 1, 6, br[1])
        put_px(img, cx + 2, 6, br[2])
        put_px(img, cx + 3, 6, br[4])
        put_px(img, cx + 4, 6, br[4])
        put_px(img, cx + 5, 6, br[0])

        put_px(img, cx - 5, 7, br[0])
        put_px(img, cx - 4, 7, br[6])
        put_px(img, cx - 3, 7, br[0])
        put_px(img, cx - 2, 7, br[0])
        put_px(img, cx - 1, 7, br[1])
        put_px(img, cx, 7, br[1])
        put_px(img, cx + 1, 7, br[2])
        put_px(img, cx + 2, 7, br[2])
        put_px(img, cx + 3, 7, br[3])
        put_px(img, cx + 4, 7, br[4])
        put_px(img, cx + 5, 7, br[0])

        put_px(img, cx - 5, 8, br[0])
        put_px(img, cx - 4, 8, br[6])
        put_px(img, cx - 3, 8, br[6])
        put_px(img, cx - 2, 8, br[0])
        put_px(img, cx - 1, 8, br[1])
        put_px(img, cx, 8, br[1])
        put_px(img, cx + 1, 8, br[2])
        put_px(img, cx + 2, 8, br[3])
        put_px(img, cx + 3, 8, br[4])
        put_px(img, cx + 4, 8, br[3])
        put_px(img, cx + 5, 8, br[0])

        # Front rolled clay lip and pinched neck
        put_px(img, cx - 5, 9, br[0])
        hline(img, cx - 4, cx - 1, 9, br[6])
        hline(img, cx, cx + 2, 9, br[5])
        hline(img, cx + 3, cx + 4, 9, br[3])
        put_px(img, cx + 5, 9, br[0])

        put_px(img, cx - 5, 10, br[0])
        put_px(img, cx - 4, 10, br[4])
        hline(img, cx - 3, cx - 1, 10, br[3])
        hline(img, cx, cx + 2, 10, br[2])
        hline(img, cx + 3, cx + 4, 10, br[1])
        put_px(img, cx + 5, 10, br[0])

        shoulder_11 = [br[0], br[5], br[6], br[6], br[6], br[5], br[5], br[5], br[4], br[4], br[3], br[2], br[0]]
        for i, col in enumerate(shoulder_11):
            put_px(img, cx - 6 + i, 11, col)

        belly_rows = {
            12: [br[0], br[4], br[6], br[6], br[6], br[5], br[5], br[5], br[4], br[4], rd[3], rd[3], br[2], br[1], br[0]],
            13: [br[0], br[4], br[6], br[6], br[5], br[5], br[5], rd[3], rd[3], rd[3], br[3], br[3], br[2], br[1], br[0]],
            14: [br[0], br[3], br[5], br[5], br[5], br[4], br[4], br[4], br[3], br[3], br[3], br[2], br[2], br[1], br[0]],
            15: [br[0], br[3], br[5], br[5], br[5], rd[3], rd[3], rd[3], br[3], br[3], br[3], br[2], br[2], br[1], br[0]],
        }
        for y, cols in belly_rows.items():
            for i, col in enumerate(cols):
                put_px(img, cx - 7 + i, y, col)

        row_16 = [br[0], br[3], br[4], br[4], br[4], br[3], br[3], br[3], br[2], br[2], br[2], br[1], br[0]]
        row_17 = [br[0], br[2], br[3], br[3], br[3], br[2], br[2], br[2], br[1], br[1], br[1], br[1], br[0]]
        for i, col in enumerate(row_16):
            put_px(img, cx - 6 + i, 16, col)
        for i, col in enumerate(row_17):
            put_px(img, cx - 6 + i, 17, col)

        row_18 = [br[0], br[2], br[2], br[2], br[1], br[1], br[1], br[1], br[0], br[0], br[0]]
        for i, col in enumerate(row_18):
            put_px(img, cx - 5 + i, 18, col)

    # Front rail of sled deck wrapping across both sockets (y=19..23)
    put_px(img, 2, 19, wd[0])
    hline(img, 3, 5, 19, wd[5])
    hline(img, 6, 16, 19, wd[0])
    hline(img, 17, 23, 19, wd[5])
    put_px(img, 20, 19, wd[6])
    hline(img, 24, 34, 19, wd[0])
    hline(img, 35, 37, 19, wd[5])
    put_px(img, 38, 19, wd[0])

    put_px(img, 2, 20, wd[0])
    for x in range(3, 38):
        put_px(img, x, 20, wd[6] if x < 14 or x in (19, 20) else wd[5])
    hline(img, 32, 37, 20, wd[4])
    put_px(img, 38, 20, wd[0])

    put_px(img, 2, 21, wd[0])
    for x in range(3, 38):
        put_px(img, x, 21, wd[4] if x < 28 else wd[3])
    for tx in (5, 20, 35):
        put_px(img, tx, 21, wd[2])
    put_px(img, 38, 21, wd[0])

    put_px(img, 2, 22, wd[0])
    for x in range(3, 38):
        put_px(img, x, 22, wd[3] if x < 26 else wd[2])
    put_px(img, 38, 22, wd[0])
    hline(img, 2, 38, 23, wd[0])

    # Three short oak sled stanchion blocks
    for sx in (4, 19, 33):
        for y in range(24, 27):
            put_px(img, sx, y, wd[0])
            put_px(img, sx + 1, y, wd[4])
            put_px(img, sx + 2, y, wd[2])
            put_px(img, sx + 3, y, wd[0])

    # Near oak runner with upward curled front tip (x=37..46)
    put_px(img, 1, 26, wd[0])
    put_px(img, 1, 27, wd[0])
    put_px(img, 2, 26, wd[0])
    put_px(img, 2, 27, wd[5])
    put_px(img, 2, 28, wd[0])
    put_px(img, 3, 27, wd[0])
    put_px(img, 3, 28, wd[4])
    put_px(img, 3, 29, wd[0])

    for x in range(4, 37):
        put_px(img, x, 27, wd[0])
        put_px(img, x, 28, wd[5] if x < 22 else wd[4])
        put_px(img, x, 29, wd[0])
    for sx in (4, 19, 33):
        put_px(img, sx + 1, 27, wd[3])
        put_px(img, sx + 2, 27, wd[2])

    near_curl = {
        37: [(26, wd[0]), (27, wd[5]), (28, wd[3]), (29, wd[0])],
        38: [(26, wd[0]), (27, wd[5]), (28, wd[3]), (29, wd[0])],
        39: [(25, wd[0]), (26, wd[5]), (27, wd[3]), (28, wd[0])],
        40: [(24, wd[0]), (25, wd[5]), (26, wd[3]), (27, wd[0])],
        41: [(22, wd[0]), (23, wd[5]), (24, wd[4]), (25, wd[2]), (26, wd[0])],
        42: [(20, wd[0]), (21, wd[6]), (22, wd[4]), (23, wd[3]), (24, wd[2]), (25, wd[0])],
        43: [(13, wd[0]), (14, wd[0]), (18, wd[0]), (19, wd[6]), (20, wd[4]), (21, wd[3]), (22, wd[2]), (23, wd[0])],
        44: [(12, wd[0]), (13, wd[6]), (14, wd[4]), (15, wd[0]), (16, wd[5]), (17, wd[4]), (18, wd[3]), (19, wd[2]), (20, wd[0])],
        45: [(12, wd[0]), (13, wd[5]), (14, wd[4]), (15, wd[3]), (16, wd[2]), (17, wd[2]), (18, wd[0])],
        46: [(13, wd[0]), (14, wd[3]), (15, wd[2]), (16, wd[0])],
    }
    for x, pts in near_curl.items():
        for y, col in pts:
            put_px(img, x, y, col)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = expected_size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: forbidden #000000 at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-thimble-rack", (32, 32), draw_thimble_rack()),
        ("fa-harbor-cabin-washstand", (32, 48), draw_cabin_washstand()),
        ("fa-harbor-octopus-jar-sled", (48, 32), draw_octopus_jar_sled()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()