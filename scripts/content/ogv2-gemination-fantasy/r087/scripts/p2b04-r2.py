import math
import os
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

PAL = {}
ALLOWED_RGB = []
for _name in PALETTE_HEX:
    _ramp = []
    for _hex in PALETTE_HEX[_name]:
        _r = int(_hex[1:3], 16)
        _g = int(_hex[3:5], 16)
        _b = int(_hex[5:7], 16)
        _ramp.append((_r, _g, _b, 255))
        if (_r, _g, _b) not in ALLOWED_RGB:
            ALLOWED_RGB.append((_r, _g, _b))
    PAL[_name] = _ramp


def make_canvas(width, height):
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    return img, draw


def set_pixel(img, width, height, x, y, color):
    if 0 <= x < width and 0 <= y < height:
        img.putpixel((x, y), color)


def fill_span(draw, width, height, y, x1, x2, color):
    if 0 <= y < height:
        lo = max(0, x1)
        hi = min(width - 1, x2)
        if lo <= hi:
            draw.rectangle([lo, y, hi, y], fill=color)


def paint_row(img, width, height, y, x_start, colors):
    if 0 <= y < height:
        for i in range(len(colors)):
            col = colors[i]
            x = x_start + i
            if 0 <= x < width and col is not None:
                img.putpixel((x, y), col)


def fill_rect(draw, x1, y1, x2, y2, color):
    draw.rectangle([x1, y1, x2, y2], fill=color)


def check_sprite(img, expected_w, expected_h):
    assert img.mode == "RGBA", "Sprite mode must be RGBA"
    assert img.size == (expected_w, expected_h), "Unexpected sprite dimensions"
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            assert a == 0 or a == 255, "Pixel alpha must be 0 or 255"
            if a == 255:
                assert (r, g, b) in ALLOWED_RGB, "Opaque pixel RGB not in locked palette"


def draw_rice_scoop_chair():
    w, h = 32, 32
    img, draw = make_canvas(w, h)
    m = PAL["maple"]   # 0..5 deep red wooden scoop & broad handle
    cr = PAL["cream"]  # 0..6 cream cushion
    wd = PAL["wood"]   # 0..6 wooden block feet
    sh_outer = PAL["pavement"][0]
    sh_core = PAL["ink"][0]

    # 1. Soft stepped opaque contact shadow under feet
    fill_span(draw, w, h, 27, 8, 23, sh_outer)
    fill_span(draw, w, h, 28, 5, 26, sh_outer)
    fill_span(draw, w, h, 29, 5, 12, sh_outer)
    fill_span(draw, w, h, 29, 19, 26, sh_outer)
    fill_span(draw, w, h, 30, 6, 11, sh_outer)
    fill_span(draw, w, h, 30, 20, 25, sh_outer)

    fill_span(draw, w, h, 28, 10, 21, sh_core)
    fill_span(draw, w, h, 29, 6, 11, sh_core)
    fill_span(draw, w, h, 29, 20, 25, sh_core)

    # 2. Rear block feet tucked beneath curved sides of scoop
    fill_rect(draw, 5, 21, 8, 24, wd[0])
    paint_row(img, w, h, 22, 6, [wd[3], wd[1]])
    paint_row(img, w, h, 23, 6, [wd[2], wd[1]])

    fill_rect(draw, 23, 21, 26, 24, wd[0])
    paint_row(img, w, h, 22, 24, [wd[2], wd[1]])
    paint_row(img, w, h, 23, 24, [wd[1], wd[1]])

    # 3. Front block feet (sturdy 3D timber blocks)
    fill_rect(draw, 6, 23, 11, 29, wd[0])
    for y in range(24, 29):
        if y == 24:
            paint_row(img, w, h, y, 7, [wd[2], wd[1], wd[1], wd[1]])
        elif y == 25:
            paint_row(img, w, h, y, 7, [wd[5], wd[4], wd[3], wd[2]])
        elif y == 27:
            paint_row(img, w, h, y, 7, [wd[3], wd[2], wd[3], wd[1]])
        else:
            paint_row(img, w, h, y, 7, [wd[4], wd[3], wd[3], wd[1]])

    fill_rect(draw, 20, 23, 25, 29, wd[0])
    for y in range(24, 29):
        if y == 24:
            paint_row(img, w, h, y, 21, [wd[1], wd[1], wd[1], wd[1]])
        elif y == 25:
            paint_row(img, w, h, y, 21, [wd[3], wd[3], wd[2], wd[1]])
        elif y == 27:
            paint_row(img, w, h, y, 21, [wd[2], wd[3], wd[1], wd[1]])
        else:
            paint_row(img, w, h, y, 21, [wd[3], wd[2], wd[2], wd[1]])

    # 4. Deep red wooden scoop seat (3/4 top bowl plane + curved front belly)
    top_spans = {
        11: (10, 21),
        12: (7, 24),
        13: (5, 26),
        14: (4, 27),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (4, 27),
        20: (5, 26),
        21: (6, 25),
        22: (8, 23),
        23: (11, 20),
    }
    full_spans = {
        11: (10, 21),
        12: (7, 24),
        13: (5, 26),
        14: (4, 27),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (4, 27),
        21: (4, 27),
        22: (5, 26),
        23: (6, 25),
        24: (8, 23),
        25: (10, 21),
        26: (12, 19),
    }

    scoop_mask = {}
    for y in full_spans:
        x1, x2 = full_spans[y]
        for x in range(x1, x2 + 1):
            scoop_mask[(x, y)] = True

    top_mask = {}
    for y in top_spans:
        x1, x2 = top_spans[y]
        for x in range(x1, x2 + 1):
            top_mask[(x, y)] = True

    for y in range(11, 27):
        for x in range(3, 29):
            if (x, y) not in scoop_mask:
                continue
            is_outline = (
                (x - 1, y) not in scoop_mask
                or (x + 1, y) not in scoop_mask
                or (x, y - 1) not in scoop_mask
                or (x, y + 1) not in scoop_mask
            )
            if is_outline:
                set_pixel(img, w, h, x, y, m[0])
            elif (x, y) not in top_mask:
                if x <= 8:
                    col = m[4] if y <= 21 else m[3]
                elif x <= 14:
                    col = m[3] if (x + y) % 5 != 0 else m[4]
                elif x <= 19:
                    col = m[2] if y < 25 else m[1]
                else:
                    col = m[1]
                if (x, y + 1) not in scoop_mask or ((x + 1, y + 1) not in scoop_mask and x > 18):
                    if x > 15:
                        col = m[1]
                set_pixel(img, w, h, x, y, col)
            else:
                is_front_lip = (x, y + 1) not in top_mask
                if is_front_lip:
                    if x <= 12:
                        col = m[5] if 7 <= x <= 11 else m[4]
                    elif x <= 18:
                        col = m[4] if x <= 15 else m[3]
                    else:
                        col = m[2]
                else:
                    dx_left = x - top_spans[y][0]
                    dx_right = top_spans[y][1] - x
                    if dx_left <= 2:
                        col = m[5] if (14 <= y <= 17 and dx_left == 1) else m[4]
                    elif dx_right <= 2:
                        col = m[3] if y <= 16 else m[2]
                    else:
                        col = m[2] if x < 15 else m[3]
                set_pixel(img, w, h, x, y, col)

    # 5. Broad handle rising behind cushion as single back slat (x=11..20, y=2..13)
    fill_span(draw, w, h, 2, 13, 18, m[0])
    paint_row(img, w, h, 3, 12, [m[0], m[5], m[5], m[5], m[4], m[4], m[3], m[0]])
    paint_row(img, w, h, 4, 11, [m[0], m[5], m[5], m[4], m[4], m[4], m[3], m[2], m[1], m[0]])

    for y in range(5, 10):
        if y == 6:
            paint_row(img, w, h, y, 11, [m[0], m[4], m[5], m[3], m[2], m[2], m[3], m[2], m[1], m[0]])
        elif y == 7:
            paint_row(img, w, h, y, 11, [m[0], m[4], m[5], m[4], m[4], m[3], m[3], m[2], m[1], m[0]])
        else:
            paint_row(img, w, h, y, 11, [m[0], m[4], m[4], m[4], m[3], m[3], m[3], m[2], m[1], m[0]])

    paint_row(img, w, h, 10, 11, [m[0], m[0], m[4], m[4], m[3], m[3], m[2], m[2], m[1], m[0]])
    paint_row(img, w, h, 11, 12, [m[0], m[4], m[3], m[3], m[2], m[2], m[1], m[0]])
    paint_row(img, w, h, 12, 12, [m[2], m[4], m[3], m[3], m[2], m[2], m[1], m[1]])
    paint_row(img, w, h, 13, 13, [m[3], m[3], m[2], m[2], m[2], m[1]])

    # 6. Plump cream cushion nestled inside the curved scoop bowl
    cushion_spans = {
        13: (10, 21),
        14: (8, 23),
        15: (7, 24),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (7, 24),
        20: (9, 22),
        21: (11, 20),
    }
    cush_mask = {}
    for y in cushion_spans:
        x1, x2 = cushion_spans[y]
        for x in range(x1, x2 + 1):
            cush_mask[(x, y)] = True

    for y in range(13, 22):
        for x in range(6, 26):
            if (x, y) not in cush_mask:
                continue
            is_edge = (
                (x - 1, y) not in cush_mask
                or (x + 1, y) not in cush_mask
                or (x, y - 1) not in cush_mask
                or (x, y + 1) not in cush_mask
            )
            if is_edge:
                set_pixel(img, w, h, x, y, cr[0])
            else:
                is_front_face = (x, y + 2) not in cush_mask and y >= 18
                if is_front_face:
                    if x <= 12:
                        col = cr[4] if y == 18 else cr[3]
                    elif x <= 18:
                        col = cr[3] if x <= 15 else cr[2]
                    else:
                        col = cr[1]
                else:
                    if y == 14 and 12 <= x <= 19:
                        col = cr[4] if x <= 15 else cr[3]
                    elif x <= 14 and y <= 16:
                        col = cr[6]
                    elif x <= 19 and y <= 18:
                        col = cr[5]
                    else:
                        col = cr[4]
                set_pixel(img, w, h, x, y, col)

    # Single centered quilted cushion crease
    set_pixel(img, w, h, 15, 16, cr[3])
    set_pixel(img, w, h, 16, 16, cr[2])
    set_pixel(img, w, h, 14, 15, cr[4])
    set_pixel(img, w, h, 17, 17, cr[4])
    set_pixel(img, w, h, 16, 17, cr[6])

    return img


def drum_metrics(px_x, px_y, cx, center_y, rx, ry):
    dx = (px_x - cx) / rx
    dy = (px_y - center_y) / ry
    r = math.sqrt(dx * dx + dy * dy)
    theta = math.atan2(dy, dx)
    lobe = abs(math.cos(6.0 * (theta + 1.5707963267948966)))
    r_outer = 0.885 + 0.125 * lobe
    return dx, dy, r, lobe, r_outer


def draw_mooncake_drum():
    w, h = 32, 32
    img, draw = make_canvas(w, h)
    yl = PAL["yellow"]   # 0..5 scalloped golden mooncake rim & shallow shell
    cr = PAL["cream"]    # 0..6 pale round drumhead
    kr = PAL["kuro"]     # 0..7 black lacquer cradle
    sh_outer = PAL["pavement"][0]
    sh_core = PAL["ink"][0]

    # 1. Soft opaque contact shadow underneath black cradle
    fill_span(draw, w, h, 28, 4, 27, sh_outer)
    fill_span(draw, w, h, 29, 3, 28, sh_outer)
    fill_span(draw, w, h, 30, 5, 10, sh_outer)
    fill_span(draw, w, h, 30, 21, 26, sh_outer)

    fill_span(draw, w, h, 28, 7, 24, sh_core)
    fill_span(draw, w, h, 29, 5, 10, sh_core)
    fill_span(draw, w, h, 29, 21, 26, sh_core)
    fill_span(draw, w, h, 29, 12, 19, sh_core)

    # 2. Black cradle upright horns & lower cross-saddle
    fill_span(draw, w, h, 14, 2, 4, kr[0])
    paint_row(img, w, h, 15, 2, [kr[0], kr[5], kr[4], kr[0]])
    paint_row(img, w, h, 16, 2, [kr[0], kr[4], kr[3], kr[0]])
    for y in range(17, 25):
        paint_row(img, w, h, y, 2, [kr[0], kr[4], kr[3], kr[2], kr[0]])

    fill_span(draw, w, h, 14, 27, 29, kr[0])
    paint_row(img, w, h, 15, 26, [kr[0], kr[4], kr[3], kr[0]])
    paint_row(img, w, h, 16, 26, [kr[0], kr[3], kr[2], kr[0]])
    for y in range(17, 25):
        paint_row(img, w, h, y, 25, [kr[0], kr[3], kr[2], kr[1], kr[0]])

    paint_row(img, w, h, 25, 3, [kr[0], kr[4], kr[4], kr[3], kr[3], kr[2], kr[0]])
    paint_row(img, w, h, 25, 22, [kr[0], kr[3], kr[3], kr[2], kr[2], kr[1], kr[0]])

    fill_span(draw, w, h, 26, 3, 28, kr[0])
    paint_row(img, w, h, 26, 4, [kr[3], kr[3], kr[2], kr[2], kr[2], kr[3], kr[3]])
    fill_span(draw, w, h, 26, 11, 20, kr[2])
    paint_row(img, w, h, 26, 21, [kr[2], kr[2], kr[2], kr[1], kr[1], kr[1], kr[1]])

    fill_span(draw, w, h, 27, 4, 27, kr[0])
    paint_row(img, w, h, 27, 5, [kr[3], kr[2], kr[2], kr[1], kr[0]])
    fill_span(draw, w, h, 27, 10, 21, kr[1])
    paint_row(img, w, h, 27, 22, [kr[0], kr[2], kr[1], kr[1], kr[1]])

    paint_row(img, w, h, 28, 4, [kr[0], kr[2], kr[2], kr[1], kr[1], kr[0]])
    fill_span(draw, w, h, 28, 10, 21, kr[0])
    paint_row(img, w, h, 28, 22, [kr[0], kr[2], kr[1], kr[1], kr[1], kr[0]])
    fill_span(draw, w, h, 29, 5, 9, kr[0])
    fill_span(draw, w, h, 29, 22, 26, kr[0])

    # 3. Shallow tilted drum with 12-scallop golden mooncake rim + pale round head
    cx, cy = 15.5, 13.0
    rx, ry = 11.2, 9.4

    top_face = {}
    all_drum = {}
    for y in range(2, 27):
        for x in range(2, 30):
            dx, dy, r, lobe, r_outer = drum_metrics(x, y, cx, cy, rx, ry)
            if r <= r_outer:
                top_face[(x, y)] = (dx, dy, r, lobe)
                all_drum[(x, y)] = True

    shell_pixels = {}
    for shift in (3, 2, 1):
        for y in range(4, 28):
            for x in range(2, 30):
                if (x, y) in top_face:
                    continue
                dx, dy, r, lobe, r_outer = drum_metrics(x, y, cx, cy + shift, rx, ry)
                if r <= r_outer:
                    shell_pixels[(x, y)] = (dx, dy, r, lobe)
                    all_drum[(x, y)] = True

    # Shallow fluted golden drum cylinder shell
    for y in range(4, 28):
        for x in range(2, 30):
            if (x, y) not in shell_pixels:
                continue
            dx, dy, r, lobe = shell_pixels[(x, y)]
            is_outer = (
                (x - 1, y) not in all_drum
                or (x + 1, y) not in all_drum
                or (x, y - 1) not in all_drum
                or (x, y + 1) not in all_drum
            )
            if is_outer:
                set_pixel(img, w, h, x, y, yl[0])
            else:
                if lobe < 0.24:
                    col = yl[1] if x < 17 else yl[0]
                elif x <= 10:
                    col = yl[4] if lobe > 0.7 else yl[3]
                elif x <= 16:
                    col = yl[3] if lobe > 0.55 else yl[2]
                elif x <= 21:
                    col = yl[2]
                else:
                    col = yl[1]
                set_pixel(img, w, h, x, y, col)

    # Tilted drum face: scalloped golden rim + inner bezel + pale round drumhead
    r_head = 0.61
    r_bezel = 0.66
    for y in range(2, 27):
        for x in range(2, 30):
            if (x, y) not in top_face:
                continue
            dx, dy, r, lobe = top_face[(x, y)]
            is_top_edge = (
                (x - 1, y) not in all_drum
                or (x + 1, y) not in all_drum
                or (x, y - 1) not in all_drum
                or (x, y + 1) not in all_drum
            )
            if is_top_edge:
                set_pixel(img, w, h, x, y, yl[0])
                continue

            is_front_step = (x, y + 1) not in top_face and (x, y + 1) in shell_pixels

            if r > r_bezel:
                light = -0.62 * dx - 0.72 * dy + 0.22 * lobe
                if is_front_step:
                    if lobe < 0.25:
                        col = yl[1]
                    elif x <= 14:
                        col = yl[4]
                    elif x <= 19:
                        col = yl[3]
                    else:
                        col = yl[2]
                elif lobe < 0.20 and r > 0.73:
                    col = yl[2] if light > 0.25 else yl[1]
                else:
                    if light > 0.58:
                        col = yl[5]
                    elif light > 0.22:
                        col = yl[4]
                    elif light > -0.18:
                        col = yl[3]
                    elif light > -0.52:
                        col = yl[2]
                    else:
                        col = yl[1]
                set_pixel(img, w, h, x, y, col)
            elif r > r_head:
                inner_light = 0.6 * dx + 0.7 * dy
                if inner_light < -0.25:
                    col = yl[1]
                elif inner_light < 0.25:
                    col = yl[2]
                else:
                    col = yl[4] if x < 17 else yl[3]
                set_pixel(img, w, h, x, y, col)
            else:
                r_left = drum_metrics(x - 1, y, cx, cy, rx, ry)[2]
                r_right = drum_metrics(x + 1, y, cx, cy, rx, ry)[2]
                r_up = drum_metrics(x, y - 1, cx, cy, rx, ry)[2]
                r_down = drum_metrics(x, y + 1, cx, cy, rx, ry)[2]
                if r_left > r_head or r_right > r_head or r_up > r_head or r_down > r_head:
                    col = cr[0] if (dx + dy < -0.2) else cr[1]
                else:
                    h_light = -0.55 * dx - 0.65 * dy
                    in_ring = 0.22 <= r <= 0.29
                    if h_light > 0.28:
                        col = cr[5] if in_ring else cr[6]
                    elif h_light > -0.08:
                        col = cr[4] if in_ring else cr[5]
                    elif h_light > -0.36:
                        col = cr[3] if in_ring else cr[4]
                    else:
                        col = cr[3]
                set_pixel(img, w, h, x, y, col)

    # 4. Front retaining brackets of the black cradle clasping tilted drum rim
    paint_row(img, w, h, 23, 8, [kr[0], kr[5], kr[0]])
    paint_row(img, w, h, 24, 8, [kr[0], kr[3], kr[0]])
    paint_row(img, w, h, 25, 8, [kr[0], kr[2], kr[0]])

    paint_row(img, w, h, 23, 21, [kr[0], kr[4], kr[0]])
    paint_row(img, w, h, 24, 21, [kr[0], kr[3], kr[0]])
    paint_row(img, w, h, 25, 21, [kr[0], kr[2], kr[0]])

    return img


def paint_wheat_ear(img, w, h, x0, y_top):
    yl = PAL["yellow"]   # 0..5 golden grain head
    og = PAL["orange"]   # 0..5 small flame
    br = PAL["cha"]      # 0..7 bronze stalk calyx

    head_rows = [
        (1, [yl[0], yl[3], yl[4], yl[4], yl[2], yl[0]]),
        (0, [yl[0], yl[4], yl[1], yl[0], yl[0], yl[1], yl[2], yl[0]]),
        (0, [yl[0], yl[5], yl[5], yl[4], yl[4], yl[3], yl[2], yl[0]]),
        (0, [yl[0], yl[4], yl[5], yl[2], yl[4], yl[3], yl[1], yl[0]]),
        (0, [yl[0], yl[3], yl[4], yl[1], yl[3], yl[2], yl[1], yl[0]]),
        (0, [yl[0], yl[5], yl[5], yl[3], yl[1], yl[4], yl[2], yl[0]]),
        (0, [yl[0], yl[3], yl[4], yl[2], yl[1], yl[3], yl[1], yl[0]]),
        (0, [yl[0], yl[4], yl[5], yl[2], yl[4], yl[3], yl[1], yl[0]]),
        (1, [yl[0], yl[3], yl[4], yl[1], yl[2], yl[0]]),
        (1, [br[0], br[5], br[4], br[3], br[1], br[0]]),
        (2, [br[0], br[5], br[3], br[0]]),
    ]
    for dy in range(len(head_rows)):
        dx_off, cols = head_rows[dy]
        paint_row(img, w, h, y_top + dy, x0 + dx_off, cols)

    flame_rows = [
        (-6, 3, [og[0]]),
        (-5, 2, [og[0], og[4], og[0]]),
        (-4, 2, [og[0], og[4], og[3], og[0]]),
        (-3, 1, [og[0], og[4], og[5], og[3], og[2], og[0]]),
        (-2, 1, [og[0], og[4], og[5], og[5], og[3], og[0]]),
        (-1, 1, [og[0], og[3], yl[5], og[5], og[2], og[0]]),
        (0, 2, [og[0], og[4], yl[5], og[0]]),
        (1, 2, [og[2], og[5], og[4], og[1]]),
    ]
    for i in range(len(flame_rows)):
        rel_y, dx_off, cols = flame_rows[i]
        paint_row(img, w, h, y_top + rel_y, x0 + dx_off, cols)


def draw_wheat_sheaf_lamp():
    w, h = 32, 48
    img, draw = make_canvas(w, h)
    br = PAL["cha"]  # 0..7 stout cast bronze
    sh_outer = PAL["pavement"][0]
    sh_core = PAL["ink"][0]

    # 1. Soft opaque contact shadow under common foot (y=41..46)
    for y in range(41, 47):
        for x in range(5, 27):
            dx_s = (x - 15.5) / 10.2
            dy_s = (y - 43.3) / 2.7
            d = math.sqrt(dx_s * dx_s + dy_s * dy_s)
            if d <= 1.0:
                set_pixel(img, w, h, x, y, sh_core if d <= 0.74 else sh_outer)

    # 2. Common bronze stepped foot in strict 3/4 top-down perspective (y=34..45)
    fcx, fcy = 15.5, 39.8
    frx, fry = 8.6, 3.4

    foot_top = {}
    foot_all = {}
    for y in range(35, 45):
        for x in range(6, 26):
            dx = (x - fcx) / frx
            dy = (y - fcy) / fry
            if math.sqrt(dx * dx + dy * dy) <= 1.0:
                foot_top[(x, y)] = True
                foot_all[(x, y)] = True

    foot_wall = {}
    for shift in (1, 2):
        for y in range(37, 46):
            for x in range(6, 26):
                if (x, y) not in foot_top:
                    dx = (x - fcx) / frx
                    dy = (y - (fcy + shift)) / fry
                    if math.sqrt(dx * dx + dy * dy) <= 1.0:
                        foot_wall[(x, y)] = True
                        foot_all[(x, y)] = True

    for y in range(35, 46):
        for x in range(6, 26):
            if (x, y) not in foot_all:
                continue
            is_outline = (
                (x - 1, y) not in foot_all
                or (x + 1, y) not in foot_all
                or (x, y - 1) not in foot_all
                or (x, y + 1) not in foot_all
            )
            if is_outline:
                set_pixel(img, w, h, x, y, br[0])
            elif (x, y) in foot_wall:
                if x <= 11:
                    col = br[4]
                elif x <= 15:
                    col = br[3]
                elif x <= 19:
                    col = br[2]
                else:
                    col = br[1]
                set_pixel(img, w, h, x, y, col)
            else:
                is_front_bevel = (x, y + 1) in foot_wall
                dx = (x - fcx) / frx
                dy = (y - fcy) / fry
                light = -0.6 * dx - 0.7 * dy
                ring_dx = dx * 1.4
                ring_dy = (y - 38.2) / 2.2
                if is_front_bevel:
                    col = br[6] if x <= 13 else (br[4] if x <= 18 else br[2])
                elif math.sqrt(ring_dx * ring_dx + ring_dy * ring_dy) <= 1.05:
                    col = br[2] if x <= 14 else br[1]
                else:
                    if light > 0.42:
                        col = br[6]
                    elif light > 0.08:
                        col = br[5]
                    elif light > -0.28:
                        col = br[4]
                    else:
                        col = br[3] if x < 21 else br[2]
                set_pixel(img, w, h, x, y, col)

    # Upper bronze collar tier on the common foot
    scx, scy = 15.5, 36.6
    srx, sry = 5.3, 2.0
    col_top = {}
    col_wall = {}
    col_all = {}
    for y in range(34, 40):
        for x in range(9, 23):
            dx = (x - scx) / srx
            dy = (y - scy) / sry
            if math.sqrt(dx * dx + dy * dy) <= 1.0:
                col_top[(x, y)] = True
                col_all[(x, y)] = True
    for y in range(35, 41):
        for x in range(9, 23):
            if (x, y) not in col_top:
                dx = (x - scx) / srx
                dy = (y - (scy + 1.5)) / sry
                if math.sqrt(dx * dx + dy * dy) <= 1.0:
                    col_wall[(x, y)] = True
                    col_all[(x, y)] = True

    for y in range(34, 41):
        for x in range(9, 23):
            if (x, y) not in col_all:
                continue
            is_edge = (
                (x - 1, y) not in col_all
                or (x + 1, y) not in col_all
                or (x, y - 1) not in col_all
                or (x, y + 1) not in col_all
            )
            if is_edge:
                set_pixel(img, w, h, x, y, br[0] if y < 38 else br[1])
            elif (x, y) in col_wall:
                set_pixel(img, w, h, x, y, br[4] if x <= 14 else (br[3] if x <= 17 else br[2]))
            else:
                set_pixel(img, w, h, x, y, br[5] if x <= 14 else (br[4] if x <= 17 else br[3]))

    # 3. Bundled stalk base emerging from common foot (y=32..37)
    for y in range(32, 36):
        paint_row(
            img, w, h, y, 11,
            [br[0], br[5], br[3], br[1], br[5], br[3], br[0], br[4], br[2], br[0]]
        )
    paint_row(img, w, h, 36, 12, [br[1], br[4], br[2], br[4], br[3], br[1], br[3], br[1]])
    paint_row(img, w, h, 37, 13, [br[1], br[2], br[1], br[2], br[1], br[1]])

    # Curved 3/4 bronze sheaf binding ring (y=29..33, x=10..21)
    paint_row(img, w, h, 29, 10, [br[0], br[0], br[0]])
    paint_row(img, w, h, 29, 19, [br[0], br[0], br[0]])
    paint_row(
        img, w, h, 30, 10,
        [br[0], br[6], br[5], br[0], br[0], br[0], br[0], br[0], br[0], br[3], br[2], br[0]]
    )
    paint_row(
        img, w, h, 31, 10,
        [br[0], br[4], br[3], br[5], br[6], br[5], br[4], br[3], br[2], br[2], br[1], br[0]]
    )
    paint_row(
        img, w, h, 32, 11,
        [br[0], br[0], br[3], br[4], br[3], br[2], br[2], br[1], br[0], br[0]]
    )
    fill_span(draw, w, h, 33, 13, 18, br[0])

    # Cast-bronze wheat leaves flanking the sheaf band
    paint_row(img, w, h, 28, 5, [br[0], br[5], br[6], br[0]])
    paint_row(img, w, h, 29, 4, [br[0], br[6], br[5], br[4], br[3], br[0]])
    paint_row(img, w, h, 30, 3, [br[0], br[5], br[3], br[0]])
    paint_row(img, w, h, 31, 3, [br[0], br[0]])

    paint_row(img, w, h, 28, 23, [br[0], br[4], br[3], br[0]])
    paint_row(img, w, h, 29, 22, [br[0], br[3], br[4], br[3], br[1], br[0]])
    paint_row(img, w, h, 30, 25, [br[0], br[3], br[1], br[0]])
    paint_row(img, w, h, 31, 27, [br[0], br[0]])

    # 4. Three stout bronze wheat stalks diverging upward
    for y in range(19, 30):
        if y == 24:
            paint_row(img, w, h, y, 13, [br[0], br[5], br[6], br[4], br[2], br[0]])
        elif 20 <= y <= 22:
            paint_row(img, w, h, y, 14, [br[0], br[6], br[3], br[0]])
        else:
            paint_row(img, w, h, y, 14, [br[0], br[5], br[3], br[0]])

    left_stalk = [
        (22, 5, [br[0], br[5], br[3], br[0]]),
        (23, 5, [br[0], br[6], br[4], br[2], br[0]]),
        (24, 6, [br[0], br[6], br[4], br[0]]),
        (25, 6, [br[0], br[5], br[6], br[4], br[2], br[0]]),
        (26, 7, [br[0], br[5], br[4], br[2], br[0]]),
        (27, 8, [br[0], br[5], br[4], br[2], br[0]]),
        (28, 9, [br[0], br[5], br[4], br[2], br[0]]),
        (29, 10, [br[0], br[5], br[3], br[1]]),
    ]
    for i in range(len(left_stalk)):
        sy, sx, cols = left_stalk[i]
        paint_row(img, w, h, sy, sx, cols)

    right_stalk = [
        (22, 23, [br[0], br[4], br[2], br[0]]),
        (23, 22, [br[0], br[4], br[3], br[1], br[0]]),
        (24, 22, [br[0], br[4], br[2], br[0]]),
        (25, 20, [br[0], br[4], br[5], br[3], br[1], br[0]]),
        (26, 20, [br[0], br[4], br[3], br[1], br[0]]),
        (27, 19, [br[0], br[4], br[3], br[1], br[0]]),
        (28, 18, [br[0], br[4], br[2], br[1], br[0]]),
        (29, 18, [br[1], br[3], br[2], br[0]]),
    ]
    for i in range(len(right_stalk)):
        sy, sx, cols = right_stalk[i]
        paint_row(img, w, h, sy, sx, cols)

    # 5. Three golden grain heads with small flames seated in their tips
    paint_wheat_ear(img, w, h, 12, 8)
    paint_wheat_ear(img, w, h, 3, 11)
    paint_wheat_ear(img, w, h, 21, 11)

    return img


def main():
    random.seed(42)
    assert len(sys.argv) >= 2, "Missing output directory argument"

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-rice-scoop-chair", 32, 32, draw_rice_scoop_chair()),
        ("fa-temple-mooncake-drum", 32, 32, draw_mooncake_drum()),
        ("fa-temple-wheat-sheaf-lamp", 32, 48, draw_wheat_sheaf_lamp()),
    ]

    for i in range(len(sprites)):
        sprite_id, exp_w, exp_h, img = sprites[i]
        check_sprite(img, exp_w, exp_h)
        out_path = os.path.join(out_dir, sprite_id + ".png")
        img.save(out_path)


if __name__ == "__main__":
    main()