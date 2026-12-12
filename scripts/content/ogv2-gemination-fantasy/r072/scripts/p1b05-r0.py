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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PALETTE = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PALETTE.values() for c in cols}


def C(ramp, idx):
    return PALETTE[ramp][idx]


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


def rect(img, x1, y1, x2, y2, color):
    ImageDraw.Draw(img).rectangle([x1, y1, x2, y2], fill=color)


def outline_rect(img, x1, y1, x2, y2, color):
    ImageDraw.Draw(img).rectangle([x1, y1, x2, y2], outline=color)


def draw_picture_book(img, x1, x2, y_top, y_bot, ramp, motif):
    hline(img, x1, x2, y_top, C(ramp, 0))
    vline(img, x1, y_top, y_bot, C(ramp, 0))
    vline(img, x2, y_top, y_bot, C(ramp, 0))

    # 3/4 top plane: spine edge + cream page block
    px(img, x1 + 1, y_top + 1, C(ramp, 3))
    px(img, x1 + 1, y_top + 2, C(ramp, 4))
    mid_x = (x1 + x2) // 2
    for bx in range(x1 + 2, x2):
        c1 = C("cream", 6) if bx <= mid_x else C("cream", 5)
        c2 = C("cream", 5) if bx <= mid_x else C("cream", 4)
        px(img, bx, y_top + 1, c1)
        px(img, bx, y_top + 2, c2)
    px(img, x2 - 1, y_top + 1, C("cream", 3))

    # Front cover top lip catching top-left light
    px(img, x1 + 1, y_top + 3, C(ramp, 4))
    for bx in range(x1 + 2, x2):
        px(img, bx, y_top + 3, C(ramp, 5) if bx <= mid_x else C(ramp, 4))

    # Broad front cover face
    for by in range(y_top + 4, y_bot + 1):
        px(img, x1 + 1, by, C(ramp, 2))
        for bx in range(x1 + 2, x2):
            if by <= y_top + 5 and bx <= x1 + 4:
                sh = 4
            elif bx >= x2 - 1 or by >= y_top + 10:
                sh = 2
            else:
                sh = 3
            px(img, bx, by, C(ramp, sh))

    # Illustrated picture-book cover motifs
    cx = (x1 + 2 + x2 - 1) // 2
    my = y_top + 6
    if motif == "sun":
        if x2 - x1 >= 8:
            hline(img, x1 + 3, x2 - 2, my - 1, C("cream", 5))
        px(img, cx, my + 1, C("yellow", 5))
        px(img, cx + 1, my + 1, C("yellow", 4))
        px(img, cx, my + 2, C("yellow", 4))
        px(img, cx + 1, my + 2, C("yellow", 3))
    elif motif == "moon":
        px(img, cx, my, C("yellow", 5))
        px(img, cx - 1, my + 1, C("yellow", 5))
        px(img, cx - 1, my + 2, C("yellow", 4))
        px(img, cx, my + 3, C("yellow", 4))
        px(img, cx + 1, my + 1, C("cream", 6))
    elif motif == "mountain":
        rect(img, x1 + 3, my - 1, x2 - 2, my + 3, C("cream", 5))
        px(img, cx, my, C("teal", 3))
        hline(img, cx - 1, cx + 1, my + 1, C("teal", 2))
        hline(img, x1 + 3, x2 - 2, my + 2, C("moss", 3))
        px(img, x2 - 3, my, C("yellow", 4))
    elif motif == "tree":
        px(img, cx, my - 1, C("foliage", 5))
        hline(img, cx - 1, cx + 1, my, C("foliage", 4))
        hline(img, cx - 1, cx + 1, my + 1, C("foliage", 3))
        px(img, cx, my + 2, C("cha", 3))


def draw_book_hammock():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow on floor
    rect(img, 2, 28, 9, 29, C("pavement", 0))
    hline(img, 3, 8, 30, C("pavement", 0))
    rect(img, 3, 28, 8, 29, C("ink", 0))

    rect(img, 38, 28, 45, 29, C("pavement", 0))
    hline(img, 39, 44, 30, C("pavement", 0))
    rect(img, 39, 28, 44, 29, C("ink", 0))

    hline(img, 10, 37, 27, C("pavement", 0))
    hline(img, 14, 33, 27, C("ink", 1))
    hline(img, 9, 38, 28, C("pavement", 0))
    hline(img, 12, 35, 28, C("ink", 0))
    hline(img, 11, 36, 29, C("pavement", 0))
    hline(img, 16, 31, 29, C("ink", 1))
    hline(img, 16, 31, 30, C("pavement", 0))

    # 2. Low bottom oak cross-stretcher bar connecting end frames
    hline(img, 7, 40, 24, C("cha", 0))
    hline(img, 7, 23, 25, C("cha", 4))
    hline(img, 24, 40, 25, C("cha", 3))
    hline(img, 7, 40, 26, C("cha", 0))

    # 3. Back dowel & deep indigo rear canvas pocket
    hline(img, 7, 40, 5, C("navy", 0))
    hline(img, 8, 24, 6, C("navy", 3))
    hline(img, 25, 39, 6, C("navy", 2))
    rect(img, 8, 7, 39, 20, C("navy", 1))
    vline(img, 8, 6, 14, C("navy", 0))
    vline(img, 39, 6, 14, C("navy", 0))

    # 4. Upright picture books (staggered back & front rows with broad covers)
    draw_picture_book(img, 9, 16, 4, 16, "red", "sun")
    draw_picture_book(img, 16, 24, 3, 16, "teal", "moon")
    draw_picture_book(img, 24, 31, 4, 16, "yellow", "tree")
    draw_picture_book(img, 31, 38, 4, 16, "pink", "sun")

    draw_picture_book(img, 10, 19, 8, 20, "green", "sun")
    draw_picture_book(img, 19, 29, 7, 20, "orange", "mountain")
    draw_picture_book(img, 29, 37, 8, 20, "brick", "moon")

    # 5. Deep indigo canvas sling dipping across the front
    for x in range(8, 40):
        u = (x - 23.5) / 15.5
        y_top = int(round(14.0 + 4.2 * (1.0 - u * u)))
        y_bot = int(round(23.0 + 3.2 * (1.0 - u * u)))

        px(img, x, y_top, C("navy", 0))
        px(img, x, y_top + 1, C("navy", 5) if x <= 26 else C("navy", 4))
        stitch = C("navy", 3) if (x % 2 == 0 and x < 34) else C("navy", 2)
        px(img, x, y_top + 2, stitch)

        denom = max(1, (y_bot - 1) - (y_top + 3))
        for y in range(y_top + 3, y_bot):
            rel = (y - (y_top + 3)) / denom
            if rel < 0.35:
                sh = 4 if x < 24 else 3
            elif rel < 0.72:
                sh = 3 if x < 27 else 2
            else:
                sh = 1

            # Soft fabric tension creases
            if x - y == -6 and 11 <= x <= 18:
                sh = min(5, sh + 1)
            elif x - y == -7 and 11 <= x <= 18:
                sh = max(1, sh - 1)
            if x + y == 52 and 29 <= x <= 36:
                sh = max(1, sh - 1)
            elif x + y == 51 and 29 <= x <= 36:
                sh = min(4, sh + 1)

            px(img, x, y, C("navy", sh))

        px(img, x, y_bot, C("navy", 0))

    # 6. Low oak end frames (left & right) in 3/4 view
    # Left end frame
    vline(img, 8, 15, 25, C("cha", 0))
    vline(img, 7, 15, 25, C("cha", 2))
    outline_rect(img, 3, 4, 7, 14, C("cha", 0))
    vline(img, 4, 5, 13, C("cha", 7))
    vline(img, 5, 5, 13, C("cha", 6))
    vline(img, 6, 5, 13, C("cha", 5))
    px(img, 5, 8, C("cha", 4))
    px(img, 6, 11, C("cha", 4))
    px(img, 5, 6, C("yellow", 4))

    outline_rect(img, 2, 13, 8, 15, C("cha", 0))
    hline(img, 3, 6, 14, C("cha", 7))
    px(img, 7, 14, C("cha", 5))
    px(img, 5, 14, C("yellow", 5))

    vline(img, 3, 16, 25, C("cha", 0))
    vline(img, 4, 16, 25, C("cha", 6))
    vline(img, 5, 16, 25, C("cha", 5))
    vline(img, 6, 16, 25, C("cha", 3))
    vline(img, 7, 16, 25, C("cha", 0))
    px(img, 5, 19, C("cha", 4))
    px(img, 5, 22, C("cha", 4))

    hline(img, 2, 8, 28, C("cha", 0))
    vline(img, 2, 26, 28, C("cha", 0))
    vline(img, 8, 26, 28, C("cha", 0))
    hline(img, 3, 5, 26, C("cha", 6))
    hline(img, 6, 7, 26, C("cha", 4))
    hline(img, 3, 4, 27, C("cha", 5))
    px(img, 5, 27, C("cha", 4))
    hline(img, 6, 7, 27, C("cha", 2))

    # Right end frame
    vline(img, 39, 15, 25, C("cha", 0))
    vline(img, 40, 15, 25, C("cha", 2))
    outline_rect(img, 40, 4, 44, 14, C("cha", 0))
    vline(img, 41, 5, 13, C("cha", 6))
    vline(img, 42, 5, 13, C("cha", 5))
    vline(img, 43, 5, 13, C("cha", 4))
    px(img, 42, 9, C("cha", 3))
    px(img, 42, 6, C("yellow", 4))

    outline_rect(img, 39, 13, 45, 15, C("cha", 0))
    hline(img, 40, 42, 14, C("cha", 6))
    hline(img, 43, 44, 14, C("cha", 4))
    px(img, 42, 14, C("yellow", 4))

    vline(img, 40, 16, 25, C("cha", 0))
    vline(img, 41, 16, 25, C("cha", 5))
    vline(img, 42, 16, 25, C("cha", 4))
    vline(img, 43, 16, 25, C("cha", 2))
    vline(img, 44, 16, 25, C("cha", 0))
    px(img, 42, 20, C("cha", 3))
    px(img, 42, 23, C("cha", 3))

    hline(img, 39, 45, 28, C("cha", 0))
    vline(img, 39, 26, 28, C("cha", 0))
    vline(img, 45, 26, 28, C("cha", 0))
    hline(img, 40, 42, 26, C("cha", 5))
    hline(img, 43, 44, 26, C("cha", 3))
    hline(img, 40, 41, 27, C("cha", 4))
    px(img, 42, 27, C("cha", 3))
    hline(img, 43, 44, 27, C("cha", 2))

    return img


def draw_seal_press_stool():
    W, H = 32, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # 1. Soft contact shadow around planted base
    for y in range(25, 31):
        for x in range(3, 30):
            dx = (x - 16.0) / 12.2
            dy = (y - 27.6) / 2.6
            d2 = dx * dx + dy * dy
            if d2 <= 0.62:
                px(img, x, y, C("ink", 0))
            elif d2 <= 1.0:
                px(img, x, y, C("pavement", 0))

    # 2. Turned dark wooden waist & flared planted grip via stacked 3/4 ellipses
    wood_slices = [
        (25.2, 10.6, 3.1),
        (24.3, 10.6, 2.9),
        (23.3, 9.8, 2.6),
        (22.3, 8.4, 2.2),
        (21.3, 6.6, 1.8),
        (20.3, 5.1, 1.5),
        (19.3, 4.4, 1.4),
        (18.3, 4.9, 1.5),
        (17.3, 6.0, 1.7),
        (16.3, 7.0, 1.9),
    ]
    wood_mask = [[False] * W for _ in range(H)]
    for y in range(14, H):
        for x in range(W):
            for cy, rx, ry in wood_slices:
                if ((x - 15.5) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    wood_mask[y][x] = True
                    break

    row_spans = {}
    for y in range(14, H):
        xs = [x for x in range(W) if wood_mask[y][x]]
        if xs:
            row_spans[y] = (min(xs), max(xs))

    for y in range(15, H):
        if y not in row_spans:
            continue
        x_min, x_max = row_spans[y]
        hw = max(1.0, (x_max - x_min) / 2.0)
        cx_row = (x_min + x_max) / 2.0
        for x in range(x_min, x_max + 1):
            if not wood_mask[y][x]:
                continue
            is_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1), (x, y - 1)):
                if ny >= 15 and (nx < 0 or nx >= W or ny >= H or not wood_mask[ny][nx]):
                    is_border = True
                    break
            if is_border:
                px(img, x, y, C("darkwood", 0))
                continue

            nx_norm = (x - cx_row) / hw
            if y <= 17:
                sh = 2 if nx_norm < -0.2 else 1
            elif y <= 20:
                # Pinched dark wooden waist
                if -0.65 <= nx_norm <= -0.15:
                    sh = 4
                elif nx_norm < 0.25:
                    sh = 3
                elif nx_norm < 0.72:
                    sh = 1
                else:
                    sh = 2
            else:
                # Flared grip planted on the floor (catches top-left light on upper swell)
                if -0.65 <= nx_norm <= -0.20 and y <= 25:
                    sh = 5
                elif -0.82 <= nx_norm <= 0.05:
                    sh = 4
                elif nx_norm < 0.38:
                    sh = 3
                elif nx_norm < 0.76:
                    sh = 1
                else:
                    sh = 2

                # Turned base molding groove just above floor lip
                if y + 2 < H and not wood_mask[y + 2][x] and wood_mask[y + 1][x]:
                    sh = max(1, sh - 1) if nx_norm > 0 else min(4, sh)
                elif y + 3 < H and not wood_mask[y + 3][x] and wood_mask[y + 2][x]:
                    sh = max(1, sh - 2)

            px(img, x, y, C("darkwood", sh))

    # 3. Lower stepped brass collar under the broad seat
    collar_mask = [[False] * W for _ in range(H)]
    for y in range(10, 19):
        for x in range(W):
            for cy in (13.2, 13.8, 14.3):
                if ((x - 15.5) / 8.8) ** 2 + ((y - cy) / 2.9) ** 2 <= 1.0:
                    collar_mask[y][x] = True
                    break

    for y in range(11, 19):
        for x in range(W):
            if not collar_mask[y][x]:
                continue
            is_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1), (x, y - 1)):
                if nx < 0 or nx >= W or ny < 0 or ny >= H or not collar_mask[ny][nx]:
                    is_border = True
                    break
            if is_border:
                px(img, x, y, C("yellow", 0))
            else:
                if x <= 10:
                    sh = 3
                elif x <= 13:
                    sh = 4
                elif x <= 17:
                    sh = 2
                else:
                    sh = 1
                px(img, x, y, C("yellow", sh))

    # 4. Broad upturned brass stamp seat (cylindrical rim + 3/4 flat top face)
    rx_seat, ry_seat = 12.3, 4.9
    seat_body = [[False] * W for _ in range(H)]
    seat_top = [[False] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if ((x - 15.5) / rx_seat) ** 2 + ((y - 8.0) / ry_seat) ** 2 <= 1.0:
                seat_top[y][x] = True
                seat_body[y][x] = True
            else:
                for cy in (8.6, 9.2, 9.8, 10.4, 11.0, 11.4):
                    if ((x - 15.5) / rx_seat) ** 2 + ((y - cy) / ry_seat) ** 2 <= 1.0:
                        seat_body[y][x] = True
                        break

    for y in range(H):
        for x in range(W):
            if not seat_body[y][x]:
                continue
            is_outer = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= W or ny < 0 or ny >= H or not seat_body[ny][nx]:
                    is_outer = True
                    break
            if is_outer:
                px(img, x, y, C("yellow", 0))
            elif not seat_top[y][x]:
                # Metallic brass NMM vertical cylinder reflection
                if x in (4, 5):
                    sh = 3
                elif x in (6, 7):
                    sh = 4
                elif x in (8, 9, 10):
                    sh = 5
                elif x in (11, 12, 13):
                    sh = 4
                elif x in (14, 15, 16, 17):
                    sh = 3
                elif x in (18, 19, 20):
                    sh = 2
                elif x in (21, 22, 23, 24):
                    sh = 1
                elif x in (25, 26):
                    sh = 2
                else:
                    sh = 1
                px(img, x, y, C("yellow", sh))
            else:
                # 3/4 Top plane of the broad brass seat
                if y + 1 < H and not seat_top[y + 1][x]:
                    # Front-top bevel gleam
                    if x <= 14:
                        sh = 5
                    elif x <= 21:
                        sh = 4
                    else:
                        sh = 3
                else:
                    val = (x - 15.5) * 0.06 + (y - 8.0) * 0.12
                    if val < -0.58:
                        sh = 5
                    elif val < -0.02:
                        sh = 4
                    elif val < 0.48:
                        sh = 3
                    else:
                        sh = 2

                    # Engraved concentric seal die groove on top plane
                    d_ring = math.hypot((x - 15.5) / 8.8, (y - 8.0) / 3.3)
                    if 0.86 <= d_ring <= 1.03:
                        if (x - 15.5) + (y - 8.0) * 2.0 < 0:
                            sh = 2
                        else:
                            sh = 5 if x < 21 else 4

                px(img, x, y, C("yellow", sh))

    # Central intaglio seal emblem on the flat brass top face
    hline(img, 13, 18, 8, C("yellow", 2))
    vline(img, 15, 6, 9, C("yellow", 2))
    vline(img, 16, 6, 9, C("yellow", 4))
    px(img, 14, 7, C("yellow", 1))
    px(img, 17, 7, C("yellow", 5))
    px(img, 14, 9, C("yellow", 4))
    px(img, 17, 9, C("yellow", 2))

    return img


def draw_pullout_map_cabinet():
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))

    # 1. Contact shadow beneath cabinet & pulled-out map panel
    rect(img, 2, 43, 26, 45, C("pavement", 0))
    hline(img, 4, 25, 46, C("pavement", 0))
    rect(img, 4, 43, 24, 45, C("ink", 0))

    rect(img, 25, 42, 46, 44, C("pavement", 0))
    rect(img, 25, 42, 44, 43, C("ink", 1))
    hline(img, 25, 30, 43, C("ink", 0))

    # 2. Wide pulled-out map panel extending sideways to the right (x=25..46)
    # Upper thick wooden rail: 3/4 top plane (y=11..14) + front face (y=15..19)
    hline(img, 25, 44, 11, C("wood", 0))
    hline(img, 25, 36, 12, C("wood", 6))
    hline(img, 37, 43, 12, C("wood", 5))
    hline(img, 25, 43, 13, C("wood", 3))
    hline(img, 27, 36, 13, C("wood", 2))
    hline(img, 25, 38, 14, C("wood", 6))
    hline(img, 39, 43, 14, C("wood", 5))

    hline(img, 25, 36, 15, C("wood", 5))
    hline(img, 37, 43, 15, C("wood", 4))
    hline(img, 25, 34, 16, C("wood", 4))
    hline(img, 35, 43, 16, C("wood", 3))
    px(img, 29, 16, C("wood", 5))
    px(img, 30, 16, C("wood", 5))
    px(img, 38, 15, C("wood", 3))
    hline(img, 25, 35, 17, C("wood", 4))
    hline(img, 36, 43, 17, C("wood", 3))
    hline(img, 25, 43, 18, C("wood", 2))
    hline(img, 25, 41, 19, C("wood", 0))

    vline(img, 25, 12, 18, C("wood", 1))
    vline(img, 26, 15, 18, C("wood", 2))

    # Lower thick wooden rail: 3/4 top ledge (y=36..37) + front face (y=38..42)
    hline(img, 25, 40, 36, C("wood", 5))
    hline(img, 25, 34, 37, C("wood", 6))
    hline(img, 35, 40, 37, C("wood", 5))

    hline(img, 25, 35, 38, C("wood", 4))
    hline(img, 36, 43, 38, C("wood", 3))
    hline(img, 25, 33, 39, C("wood", 4))
    hline(img, 34, 43, 39, C("wood", 3))
    px(img, 31, 39, C("wood", 5))
    px(img, 32, 39, C("wood", 5))
    px(img, 39, 38, C("wood", 2))
    hline(img, 25, 34, 40, C("wood", 3))
    hline(img, 35, 43, 40, C("wood", 2))
    hline(img, 25, 43, 41, C("wood", 1))
    hline(img, 25, 44, 42, C("wood", 0))

    vline(img, 25, 36, 41, C("wood", 1))
    vline(img, 26, 38, 41, C("wood", 2))

    # Outer right wooden vertical stile & brass pull handle
    vline(img, 41, 19, 37, C("wood", 0))
    vline(img, 42, 15, 30, C("wood", 5))
    vline(img, 42, 31, 40, C("wood", 4))
    vline(img, 43, 15, 28, C("wood", 4))
    vline(img, 43, 29, 40, C("wood", 3))
    vline(img, 44, 11, 42, C("wood", 0))
    px(img, 42, 16, C("yellow", 4))
    px(img, 42, 39, C("yellow", 4))

    px(img, 45, 23, C("yellow", 0))
    px(img, 46, 23, C("yellow", 0))
    vline(img, 45, 24, 26, C("yellow", 5))
    vline(img, 45, 27, 29, C("yellow", 3))
    vline(img, 46, 24, 29, C("yellow", 0))
    px(img, 45, 30, C("yellow", 0))
    px(img, 46, 30, C("yellow", 0))

    # Exposed cream map sheet between the thick wooden rails (x=25..40, y=20..35)
    rect(img, 25, 20, 40, 35, C("cream", 5))
    rect(img, 27, 21, 34, 27, C("cream", 6))
    rect(img, 34, 29, 40, 35, C("cream", 4))
    hline(img, 25, 40, 20, C("cream", 2))
    hline(img, 27, 39, 21, C("cream", 4))
    vline(img, 25, 20, 35, C("cream", 1))
    vline(img, 26, 20, 35, C("cream", 3))
    hline(img, 26, 40, 35, C("cream", 3))

    # Subtle cartographic border & map illustration on the cream parchment
    hline(img, 28, 39, 22, C("cream", 3))
    hline(img, 28, 39, 33, C("cream", 3))
    vline(img, 39, 22, 33, C("cream", 3))

    hline(img, 30, 33, 24, C("moss", 4))
    hline(img, 29, 34, 25, C("moss", 4))
    hline(img, 29, 33, 26, C("moss", 3))
    hline(img, 30, 34, 27, C("moss", 4))
    hline(img, 31, 33, 28, C("moss", 3))
    hline(img, 31, 32, 29, C("moss", 3))
    px(img, 34, 26, C("cream", 2))
    px(img, 34, 28, C("cream", 2))
    px(img, 30, 28, C("cream", 2))

    px(img, 36, 29, C("moss", 4))
    px(img, 37, 29, C("moss", 3))
    px(img, 36, 30, C("moss", 3))

    px(img, 35, 25, C("tile", 5))
    px(img, 35, 26, C("tile", 5))
    px(img, 34, 29, C("tile", 5))
    px(img, 35, 31, C("tile", 5))

    px(img, 37, 24, C("red", 3))
    px(img, 37, 23, C("cream", 2))
    px(img, 37, 25, C("cream", 2))
    px(img, 36, 24, C("cream", 2))
    px(img, 38, 24, C("cream", 2))

    # 3. Tall blue cabinet against the wall (x=2..25, y=2..44)
    # 3/4 Top plane (y=2..13)
    outline_rect(img, 2, 2, 25, 14, C("blue", 0))
    rect(img, 3, 3, 24, 13, C("blue", 4))
    vline(img, 24, 4, 12, C("blue", 3))
    hline(img, 3, 16, 13, C("blue", 5))
    hline(img, 17, 23, 13, C("blue", 4))

    hline(img, 5, 22, 5, C("blue", 2))
    vline(img, 5, 5, 11, C("blue", 2))
    rect(img, 6, 6, 21, 10, C("blue", 3))
    hline(img, 6, 22, 11, C("blue", 4))
    vline(img, 22, 6, 11, C("blue", 4))

    # Overhanging crown cornice (y=14..16)
    vline(img, 2, 14, 16, C("blue", 0))
    vline(img, 25, 14, 16, C("blue", 0))
    hline(img, 3, 15, 14, C("blue", 5))
    hline(img, 16, 24, 14, C("blue", 4))
    hline(img, 3, 14, 15, C("blue", 3))
    hline(img, 15, 24, 15, C("blue", 2))
    hline(img, 2, 25, 16, C("blue", 0))

    # Cabinet front body (x=3..24, y=17..40)
    vline(img, 3, 17, 40, C("blue", 0))
    vline(img, 24, 17, 40, C("blue", 0))
    rect(img, 4, 17, 23, 40, C("blue", 3))
    hline(img, 4, 23, 17, C("blue", 1))
    vline(img, 4, 18, 40, C("blue", 4))
    vline(img, 22, 18, 40, C("blue", 2))
    vline(img, 23, 18, 40, C("blue", 1))

    # Upper archival index panel with brass card frame
    hline(img, 6, 21, 19, C("blue", 1))
    vline(img, 6, 19, 23, C("blue", 1))
    rect(img, 7, 20, 20, 22, C("blue", 2))
    hline(img, 7, 21, 23, C("blue", 4))
    vline(img, 21, 20, 23, C("blue", 4))

    rect(img, 11, 20, 16, 22, C("yellow", 3))
    hline(img, 11, 15, 20, C("yellow", 5))
    hline(img, 11, 16, 22, C("yellow", 1))
    hline(img, 12, 15, 21, C("cream", 5))

    hline(img, 5, 21, 24, C("blue", 3))
    hline(img, 6, 21, 25, C("blue", 1))

    # Lower twin recessed cabinet doors & brass knobs
    vline(img, 13, 26, 39, C("blue", 1))
    vline(img, 14, 26, 39, C("blue", 0))
    vline(img, 15, 26, 39, C("blue", 4))

    hline(img, 7, 11, 27, C("blue", 1))
    vline(img, 7, 27, 38, C("blue", 1))
    rect(img, 8, 28, 10, 37, C("blue", 2))
    hline(img, 8, 11, 38, C("blue", 4))
    vline(img, 11, 28, 38, C("blue", 3))

    hline(img, 16, 20, 27, C("blue", 1))
    vline(img, 16, 27, 38, C("blue", 1))
    rect(img, 17, 28, 19, 37, C("blue", 2))
    hline(img, 17, 20, 38, C("blue", 3))
    vline(img, 20, 28, 38, C("blue", 3))

    px(img, 12, 32, C("yellow", 5))
    px(img, 12, 33, C("yellow", 2))
    px(img, 15, 32, C("yellow", 4))
    px(img, 15, 33, C("yellow", 1))

    # Plinth base & bracket feet (y=41..44)
    vline(img, 2, 41, 44, C("blue", 0))
    vline(img, 25, 41, 44, C("blue", 0))
    hline(img, 3, 24, 40, C("blue", 1))
    hline(img, 3, 15, 41, C("blue", 4))
    hline(img, 16, 24, 41, C("blue", 3))
    hline(img, 3, 14, 42, C("blue", 3))
    hline(img, 15, 22, 42, C("blue", 2))
    hline(img, 23, 24, 42, C("blue", 1))

    hline(img, 3, 6, 43, C("blue", 2))
    px(img, 7, 43, C("blue", 0))
    hline(img, 8, 19, 43, C("blue", 0))
    px(img, 20, 43, C("blue", 0))
    hline(img, 21, 24, 43, C("blue", 1))

    hline(img, 2, 7, 44, C("blue", 0))
    hline(img, 20, 25, 44, C("blue", 0))

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-book-hammock", (48, 32), draw_book_hammock()),
        ("fa-library-seal-press-stool", (32, 32), draw_seal_press_stool()),
        ("fa-library-pullout-map-cabinet", (48, 48), draw_pullout_map_cabinet()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()