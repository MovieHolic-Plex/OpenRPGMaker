import sys
import os
import math
import random
import pathlib
from PIL import Image, ImageDraw

PALETTE_RAW = {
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            dx = (x - cx) / rx if rx > 0 else 0.0
            dy = (y - cy) / ry if ry > 0 else 0.0
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, color)


def outline_mask(img, mask_fn, outline_color):
    w, h = img.size
    inside = [[mask_fn(x, y) for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            if inside[y][x]:
                edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if nx < 0 or nx >= w or ny < 0 or ny >= h or not inside[ny][nx]:
                        edge = True
                        break
                if edge:
                    put(img, x, y, outline_color)


def validate_sprite(img, sprite_id):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_pomegranate_halves():
    # 32x16 px: Two scarlet pomegranates flank a split half on a low oval board,
    # with crown-shaped calyxes above and four bold ruby seed pockets exposed toward the front.
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    maple = PAL["maple"]
    cream = PAL["cream"]
    pink = PAL["pink"]
    ink = PAL["ink"]

    # 1. Opaque soft contact shadow under the oval wooden board
    for y in range(9, 16):
        for x in range(1, 31):
            dx = (x - 15.5) / 14.8
            dy = (y - 12.2) / 3.3
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, ink[0])

    # 2. Low oval board (3/4 top-down: visible flat top surface + 2px front rim thickness)
    def board_rim_mask(x, y):
        dx = (x - 15.5) / 14.2
        dy1 = (y - 10.5) / 3.8
        dy2 = (y - 11.8) / 3.6
        return (dx * dx + dy1 * dy1 <= 1.0) or (dx * dx + dy2 * dy2 <= 1.0 and y >= 10)

    for y in range(6, 16):
        for x in range(1, 31):
            if board_rim_mask(x, y):
                dx = (x - 15.5) / 14.2
                dy_top = (y - 10.2) / 3.5
                if dx * dx + dy_top * dy_top <= 1.0:
                    if x < 11 and y < 10:
                        c = cedar[5]
                    elif x < 21 and y < 12:
                        c = cedar[4]
                    else:
                        c = cedar[3]
                    if y in (9, 11) and (x + y) % 5 == 0:
                        c = cedar[2]
                    put(img, x, y, c)
                else:
                    c = wood[3] if x < 14 else (wood[2] if x < 23 else wood[1])
                    put(img, x, y, c)

    outline_mask(img, board_rim_mask, wood[0])
    for x in range(4, 18):
        y_rim = int(round(10.2 + 3.1 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 13.5) ** 2))))
        if 8 <= y_rim <= 13:
            put(img, x, y_rim, cedar[5] if x < 12 else cedar[4])

    # Contact shadows under the three pomegranates on the board
    fill_ellipse(img, 7.2, 11.2, 4.5, 1.6, wood[1])
    fill_ellipse(img, 24.2, 11.2, 4.5, 1.6, wood[1])
    fill_ellipse(img, 15.5, 12.2, 5.2, 1.7, wood[1])

    def draw_whole_pomegranate(cx, cy, rx, ry, crown_dx):
        def pom_mask(x, y):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            return dx * dx + dy * dy <= 1.0

        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if pom_mask(x, y):
                    lx = (x - (cx - rx * 0.35)) / rx
                    ly = (y - (cy - ry * 0.40)) / ry
                    dist = math.sqrt(lx * lx + ly * ly)
                    if dist < 0.42:
                        c = red[4]
                    elif dist < 0.78:
                        c = red[3]
                    elif dist < 1.15:
                        c = red[2]
                    else:
                        c = red[1]
                    if y <= cy - 1 and abs(x - cx) <= 2 and dist < 0.9:
                        c = red[4] if x <= cx else red[3]
                    put(img, x, y, c)

        outline_mask(img, pom_mask, red[0])
        put(img, int(cx - 2), int(cy - 2), red[5])
        put(img, int(cx - 1), int(cy - 2), red[4])

        # Crown-shaped calyx on top
        kx = int(round(cx + crown_dx))
        ky = int(round(cy - ry))
        for dx in (-2, -1, 0, 1, 2):
            put(img, kx + dx, ky, red[0] if abs(dx) == 2 else red[2])
        put(img, kx - 2, ky - 1, red[0])
        put(img, kx - 1, ky - 2, red[0])
        put(img, kx - 1, ky - 1, red[3])

        put(img, kx, ky - 2, red[0])
        put(img, kx, ky - 1, red[4])

        put(img, kx + 1, ky - 2, red[0])
        put(img, kx + 2, ky - 1, red[0])
        put(img, kx + 1, ky - 1, red[2])
        put(img, kx, ky, maple[1])

    # 3. Left and right whole scarlet pomegranates
    draw_whole_pomegranate(6.8, 7.2, 4.6, 4.2, -0.5)
    draw_whole_pomegranate(24.8, 7.2, 4.6, 4.2, 0.5)

    # 4. Center split pomegranate half tilted toward front in 3/4 view
    put(img, 14, 2, red[0])
    put(img, 15, 1, red[0])
    put(img, 16, 1, red[0])
    put(img, 17, 2, red[0])
    put(img, 14, 3, red[0])
    put(img, 15, 2, red[4])
    put(img, 16, 2, red[3])
    put(img, 17, 3, red[0])
    put(img, 15, 3, cream[3])
    put(img, 16, 3, cream[2])

    def half_outer_mask(x, y):
        dx = (x - 15.5) / 5.6
        dy = (y - 8.8) / 4.7
        return dx * dx + dy * dy <= 1.0 and y >= 4

    for y in range(4, 15):
        for x in range(9, 23):
            if half_outer_mask(x, y):
                if y >= 11:
                    c = red[2] if x < 15 else red[1]
                else:
                    c = red[3] if x < 15 else red[2]
                put(img, x, y, c)

    outline_mask(img, half_outer_mask, red[0])

    # Cream/pith cut face tilted toward viewer
    for y in range(5, 12):
        for x in range(11, 21):
            dx = (x - 15.5) / 4.6
            dy = (y - 8.1) / 3.4
            if dx * dx + dy * dy <= 1.0:
                c = cream[5] if (x + y < 23) else (cream[4] if x < 17 else cream[3])
                put(img, x, y, c)

    # Four bold ruby seed pockets exposed toward the front
    pockets = [
        [(12, 6), (13, 6), (14, 6), (12, 7), (13, 7), (14, 7)],
        [(17, 6), (18, 6), (19, 6), (17, 7), (18, 7), (19, 7)],
        [(12, 9), (13, 9), (14, 9), (12, 10), (13, 10), (14, 10)],
        [(17, 9), (18, 9), (19, 9), (17, 10), (18, 10), (19, 10)],
    ]

    for idx, pts in enumerate(pockets):
        for i, (px, py) in enumerate(pts):
            if i == 0:
                col = pink[4]
            elif i in (1, 3):
                col = red[3]
            elif i == 2:
                col = maple[3]
            else:
                col = maple[1] if idx in (1, 3) else maple[2]
            put(img, px, py, col)

    # Creamy pith septum cross dividing the 4 seed pockets
    for y in range(6, 11):
        put(img, 15, y, cream[5] if y < 9 else cream[4])
        put(img, 16, y, cream[4] if y < 9 else cream[3])
    for x in range(12, 20):
        put(img, x, 8, cream[5] if x < 16 else cream[4])
    put(img, 15, 8, cream[6])

    # Scarlet rind front lip below the cut face
    for x in range(12, 20):
        put(img, x, 12, red[3] if x < 15 else (red[2] if x < 18 else red[1]))
        put(img, x, 13, red[0])

    # Loose ruby seeds on board
    put(img, 9, 12, maple[1])
    put(img, 10, 12, red[4])
    put(img, 21, 12, red[3])

    return img


def draw_cone_sugar_break():
    # 32x32 px: A dark brown sugarloaf stands on its opened blue wrapper
    # with a large wedge broken away and the matching chunk lying against its pale granular front.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    navy = PAL["navy"]
    cha = PAL["cha"]
    darkwood = PAL["darkwood"]
    cream = PAL["cream"]
    kinari = PAL["kinari"]
    ink = PAL["ink"]

    rng = random.Random(4201)

    # 1. Ground contact shadow under opened blue wrapper
    for y in range(21, 31):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.8
            dy = (y - 25.8) / 4.6
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, ink[0])

    # 2. Opened blue paper wrapper spread beneath the sugarloaf
    draw = ImageDraw.Draw(img)
    wrapper_pts = [
        (15, 17), (23, 18), (29, 21), (27, 25), (30, 27),
        (23, 29), (16, 30), (8, 29), (2, 27), (4, 23), (2, 20), (8, 18)
    ]
    draw.polygon(wrapper_pts, fill=blue[3])

    def wrapper_mask(x, y):
        return img.getpixel((x, y))[3] == 255 and y >= 17 and img.getpixel((x, y)) != ink[0]

    for y in range(17, 31):
        for x in range(1, 31):
            if wrapper_mask(x, y):
                if x + y < 34:
                    c = blue[4]
                elif x < 16 and y < 26:
                    c = blue[3]
                elif x < 23 and y < 28:
                    c = blue[2]
                else:
                    c = blue[1]
                if (x - y == 2 and x > 20) or (x + y == 29 and x < 10):
                    c = blue[5]
                elif (x == 16 and y >= 27) or (y == 24 and x >= 23):
                    c = navy[2]
                put(img, x, y, c)

    left_cuff = [(5, 19), (8, 16), (9, 23), (5, 24)]
    right_cuff = [(22, 17), (26, 20), (25, 25), (21, 24)]
    draw.polygon(left_cuff, fill=blue[4])
    draw.polygon(right_cuff, fill=blue[2])

    def all_wrapper_mask(x, y):
        c = img.getpixel((x, y))
        return c in blue or c in navy

    outline_mask(img, all_wrapper_mask, blue[0])
    for px, py in [(4, 20), (5, 20), (6, 19), (4, 26), (5, 27), (9, 28)]:
        put(img, px, py, blue[5])

    fill_ellipse(img, 15.5, 24.5, 8.2, 3.0, navy[1])
    fill_ellipse(img, 19.5, 26.5, 5.2, 2.0, navy[0])

    # 3. Standing dark brown sugarloaf cone
    cone_cx = 14.5
    top_y = 3
    bot_y = 24

    def in_cone(x, y):
        if y < top_y or y > bot_y + 2:
            return False
        t = max(0.0, min(1.0, (y - top_y) / float(bot_y - top_y)))
        rx = 2.0 + 5.8 * (t ** 0.86)
        if y <= bot_y:
            if abs(x - cone_cx) <= rx:
                if 11 <= y <= 22 and x > cone_cx + rx - 1.6 and y < 18:
                    return False
                return True
        dx = (x - cone_cx) / 7.8
        dy = (y - (bot_y - 0.5)) / 2.6
        return dx * dx + dy * dy <= 1.0

    for y in range(2, 28):
        for x in range(5, 25):
            if in_cone(x, y):
                t = max(0.0, min(1.0, (y - top_y) / float(bot_y - top_y)))
                rx = 2.0 + 5.8 * (t ** 0.86)
                rel_x = (x - cone_cx) / max(1.0, rx)

                if y <= 6 and ((x - cone_cx) / 2.8) ** 2 + ((y - 4.8) / 1.8) ** 2 <= 1.0:
                    c = cha[5] if x <= cone_cx else cha[4]
                else:
                    if rel_x < -0.45:
                        c = cha[4]
                    elif rel_x < -0.05:
                        c = cha[5] if (x + y) % 3 != 0 else cha[4]
                    elif rel_x < 0.40:
                        c = cha[3]
                    elif rel_x < 0.72:
                        c = cha[2]
                    else:
                        c = cha[1]
                    if rng.random() < 0.18:
                        c = cha[4] if rel_x < 0 else darkwood[3]
                put(img, x, y, c)

    # 4. Large broken-away wedge cavity exposing pale granular front
    def in_cavity(x, y):
        if y < 10 or y > 25:
            return False
        if not in_cone(x, y):
            return False
        left_edge = 13 - int((y - 10) * 0.22) + ((y * 7) % 2)
        right_edge = 21
        top_edge = 10 + (1 if x > 16 else 0) + (1 if x == 14 else 0)
        return left_edge <= x <= right_edge and y >= top_edge

    for y in range(10, 26):
        for x in range(10, 23):
            if in_cavity(x, y):
                if y <= 12:
                    c = cream[2] if x > 16 else cream[3]
                elif x <= 13:
                    c = kinari[2] if (x + y) % 2 == 0 else cream[2]
                else:
                    n = (x * 13 + y * 29) % 7
                    if n in (0, 1):
                        c = cream[6]
                    elif n in (2, 3, 4):
                        c = cream[5]
                    else:
                        c = cream[4]
                    if x >= 19:
                        c = cream[3] if n < 4 else cream[4]
                put(img, x, y, c)

    for y in range(9, 26):
        for x in range(9, 23):
            if in_cone(x, y) and not in_cavity(x, y):
                adj = any(in_cavity(nx, ny) for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
                if adj:
                    put(img, x, y, cha[5] if y < 12 else darkwood[2])

    outline_mask(img, in_cone, darkwood[0])
    put(img, 13, 4, cha[6])
    put(img, 14, 4, cha[5])
    put(img, 13, 5, cha[5])

    # 5. Matching broken chunk lying against the pale granular front
    def chunk_top_mask(x, y):
        return (16 <= x <= 23) and (19 <= y <= 23) and (y >= 19 + abs(x - 19) // 2) and (x + y <= 44)

    def chunk_front_pale_mask(x, y):
        return (15 <= x <= 20) and (22 <= y <= 27) and (y - x <= 10) and (x + y >= 38)

    def chunk_crust_mask(x, y):
        return (20 <= x <= 25) and (21 <= y <= 27) and ((x - 20.5) / 4.8) ** 2 + ((y - 24.0) / 3.6) ** 2 <= 1.0

    def chunk_all_mask(x, y):
        return chunk_top_mask(x, y) or chunk_front_pale_mask(x, y) or chunk_crust_mask(x, y)

    for y in range(20, 27):
        put(img, 14, y, cream[1] if in_cavity(14, y) else darkwood[1])

    for y in range(18, 29):
        for x in range(14, 27):
            if chunk_crust_mask(x, y) and not chunk_top_mask(x, y):
                c = cha[3] if y < 24 else (cha[2] if x < 23 else cha[1])
                put(img, x, y, c)
            if chunk_front_pale_mask(x, y) and not chunk_top_mask(x, y):
                c = cream[4] if (x + y) % 2 == 0 else cream[3]
                if x == 16:
                    c = cream[5]
                put(img, x, y, c)
            if chunk_top_mask(x, y):
                c = cream[6] if (x * 3 + y) % 3 != 0 else cream[5]
                put(img, x, y, c)

    outline_mask(img, chunk_all_mask, darkwood[0])
    for x in range(17, 22):
        put(img, x, 22, cream[6])

    for cx, cy, cc in [(11, 26, cream[5]), (13, 27, cream[6]), (25, 27, cream[4]), (27, 24, cream[5])]:
        put(img, cx, cy, cc)

    return img


def draw_pretzel_pole():
    # 32x32 px: Three thick golden ring loaves encircle a stout upright dowel
    # on a square wooden foot, with the top loaf tilted to show its open center.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    floorwood = PAL["floorwood"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    ink = PAL["ink"]

    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow beneath square wooden foot
    shadow_poly = [(5, 26), (27, 26), (29, 30), (4, 30)]
    draw.polygon(shadow_poly, fill=ink[0])

    # 2. Square wooden foot in strict 3/4 top-down view
    top_face = [(8, 22), (23, 22), (26, 26), (5, 26)]
    front_face = [(5, 26), (26, 26), (26, 29), (5, 29)]
    draw.polygon(top_face, fill=cedar[4])
    draw.polygon(front_face, fill=wood[3])

    def base_mask(x, y):
        c = img.getpixel((x, y))
        return c in cedar or c in wood

    for y in range(22, 30):
        for x in range(5, 27):
            if base_mask(x, y):
                if y < 26:
                    c = cedar[5] if x < 14 and y < 25 else (cedar[4] if x < 21 else cedar[3])
                    if y == 24 and x % 4 == 0:
                        c = cedar[3]
                    put(img, x, y, c)
                elif y == 26:
                    put(img, x, y, cedar[5] if x < 18 else cedar[4])
                else:
                    c = wood[3] if x < 15 else (wood[2] if x < 22 else wood[1])
                    if y == 28 and x % 5 == 1:
                        c = wood[1]
                    put(img, x, y, c)

    outline_mask(img, base_mask, wood[0])
    fill_ellipse(img, 16.0, 24.4, 6.8, 1.4, wood[2])

    def draw_dowel_segment(y0, y1, cast_shadow_below=False):
        for y in range(y0, y1 + 1):
            put(img, 13, y, wood[0])
            put(img, 14, y, cedar[5])
            put(img, 15, y, cedar[4])
            put(img, 16, y, cedar[3])
            put(img, 17, y, wood[2])
            put(img, 18, y, wood[0])
            if cast_shadow_below and y >= y1 - 1:
                put(img, 14, y, wood[3])
                put(img, 15, y, wood[2])
                put(img, 16, y, wood[1])

    def ring_loaf_color(x, y, cx, cy, rx, ry, tube_r, seed_offset=0):
        ang = math.atan2((y - cy) / max(1.0, ry), (x - cx) / max(1.0, rx))
        ex = cx + rx * math.cos(ang)
        ey = cy + ry * math.sin(ang)
        nx = (x - ex) / max(1.0, tube_r)
        ny = (y - ey) / max(1.0, tube_r)
        light = -0.55 * nx - 0.78 * ny
        light += -0.18 * ((x - cx) / max(1.0, rx)) - 0.12 * ((y - cy) / max(1.0, ry))

        score = ((x + seed_offset) * 5 + y * 3) % 19 == 0 and ny < 0.1

        if score and light > -0.1:
            return cream[5]
        if light > 0.48:
            return yellow[4]
        elif light > 0.18:
            return orange[4]
        elif light > -0.15:
            return orange[3]
        elif light > -0.45:
            return floorwood[3]
        else:
            return orange[1]

    def paint_torus_half(cx, cy, rx, ry, tube_rx, tube_ry, back_half, seed_offset=0):
        pts = set()
        y_min = int(math.floor(cy - ry - tube_ry - 2))
        y_max = int(math.ceil(cy + ry + tube_ry + 2))
        x_min = int(math.floor(cx - rx - tube_rx - 2))
        x_max = int(math.ceil(cx + rx + tube_rx + 2))

        for y in range(max(0, y_min), min(32, y_max + 1)):
            for x in range(max(0, x_min), min(32, x_max + 1)):
                best_d = 999.0
                steps = 40
                for s in range(steps):
                    th = (2.0 * math.pi * s) / steps
                    if back_half and math.sin(th) > 0.12:
                        continue
                    if (not back_half) and math.sin(th) < -0.12:
                        continue
                    ex = cx + rx * math.cos(th)
                    ey = cy + ry * math.sin(th)
                    d = ((x - ex) / tube_rx) ** 2 + ((y - ey) / tube_ry) ** 2
                    if d < best_d:
                        best_d = d
                if best_d <= 1.0:
                    pts.add((x, y))

        for (x, y) in pts:
            is_edge = any((nx, ny) not in pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
            if is_edge:
                put(img, x, y, floorwood[0])
            else:
                col = ring_loaf_color(x, y, cx, cy, rx, ry, (tube_rx + tube_ry) * 0.5, seed_offset)
                if back_half and col == yellow[4]:
                    col = orange[4]
                elif back_half and col == orange[4] and x > cx:
                    col = orange[3]
                put(img, x, y, col)

        for (x, y) in pts:
            is_edge = any((nx, ny) not in pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
            if not is_edge and not back_half:
                if (x + y + seed_offset) % 6 == 0 and y <= cy + ry:
                    if x < cx + 4:
                        put(img, x, y, cream[4] if x < cx else yellow[4])

    # Base dowel socket on wooden foot
    draw_dowel_segment(21, 24)
    for x in range(14, 18):
        put(img, x, 24, wood[0])

    # Loaf 1 (Bottom golden ring loaf)
    paint_torus_half(15.5, 19.8, 7.2, 2.3, 2.6, 2.5, back_half=True, seed_offset=1)
    draw_dowel_segment(16, 21, cast_shadow_below=True)
    paint_torus_half(15.5, 19.8, 7.2, 2.3, 2.6, 2.5, back_half=False, seed_offset=1)

    # Loaf 2 (Middle golden ring loaf)
    paint_torus_half(15.8, 14.8, 7.0, 2.3, 2.6, 2.4, back_half=True, seed_offset=4)
    draw_dowel_segment(10, 16, cast_shadow_below=True)
    paint_torus_half(15.8, 14.8, 7.0, 2.3, 2.6, 2.4, back_half=False, seed_offset=4)

    # Loaf 3 (Top golden ring loaf tilted forward to expose its open center)
    def draw_tilted_top_loaf_half(back_half):
        pts = set()
        cx, cy = 15.5, 9.6
        rx, ry = 6.6, 3.7
        tube_rx, tube_ry = 2.4, 2.2
        steps = 48
        for y in range(2, 18):
            for x in range(4, 28):
                best_d = 999.0
                for s in range(steps):
                    th = (2.0 * math.pi * s) / steps
                    if back_half and math.sin(th) > 0.10:
                        continue
                    if (not back_half) and math.sin(th) < -0.10:
                        continue
                    ex = cx + rx * math.cos(th)
                    ey = cy + ry * math.sin(th) + 0.9 * math.cos(th)
                    d = ((x - ex) / tube_rx) ** 2 + ((y - ey) / tube_ry) ** 2
                    if d < best_d:
                        best_d = d
                if best_d <= 1.0:
                    pts.add((x, y))

        for (x, y) in pts:
            is_edge = any((nx, ny) not in pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
            if is_edge:
                put(img, x, y, floorwood[0])
            else:
                ang = math.atan2((y - cy) / ry, (x - cx) / rx)
                ex = cx + rx * math.cos(ang)
                ey = cy + ry * math.sin(ang) + 0.9 * math.cos(ang)
                nx = (x - ex) / tube_rx
                ny = (y - ey) / tube_ry
                light = -0.55 * nx - 0.80 * ny - 0.15 * ((x - cx) / rx)
                if light > 0.45:
                    col = yellow[4]
                elif light > 0.15:
                    col = orange[4]
                elif light > -0.18:
                    col = orange[3]
                elif light > -0.48:
                    col = floorwood[3]
                else:
                    col = orange[1]
                put(img, x, y, col)

        for (x, y) in pts:
            is_edge = any((nx, ny) not in pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
            if not is_edge:
                if (x * 3 + y * 5) % 13 == 0 and y < 12:
                    put(img, x, y, yellow[5] if x < 16 else yellow[4])

    draw_tilted_top_loaf_half(back_half=True)

    # Stout upright dowel rising through open center of top loaf
    draw_dowel_segment(2, 11)
    for x in range(14, 18):
        put(img, x, 1, wood[0])
        put(img, x, 2, cedar[6] if x <= 15 else cedar[5])
        put(img, x, 3, cedar[4] if x <= 15 else cedar[3])
    put(img, 13, 2, wood[0])
    put(img, 18, 2, wood[0])
    put(img, 14, 3, cedar[5])

    draw_tilted_top_loaf_half(back_half=False)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-pomegranate-halves": (draw_pomegranate_halves(), (32, 16)),
        "fa-market-cone-sugar-break": (draw_cone_sugar_break(), (32, 32)),
        "fa-market-pretzel-pole": (draw_pretzel_pole(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_sprite(img, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()