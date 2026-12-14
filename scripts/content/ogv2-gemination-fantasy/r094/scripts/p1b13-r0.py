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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def put_px(img, x, y, hex_color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def fill_rect(img, x0, y0, x1, y1, hex_color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=hex_to_rgba(hex_color))


def draw_line(img, x0, y0, x1, y1, hex_color):
    draw = ImageDraw.Draw(img)
    draw.line([x0, y0, x1, y1], fill=hex_to_rgba(hex_color), width=1)


def fill_poly(img, pts, hex_color):
    m = Image.new("1", img.size, 0)
    md = ImageDraw.Draw(m)
    md.polygon(pts, fill=1, outline=1)
    rgba = hex_to_rgba(hex_color)
    w, h = img.size
    for y in range(h):
        for x in range(w):
            if m.getpixel((x, y)):
                img.putpixel((x, y), rgba)


def draw_icicle_marimba():
    """48x32 px: Five broad blue ice bars decrease in length across a dark spruce trestle,
    forming a sloping front edge above the two splayed feet."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    dw = PALETTE["darkwood"]
    gl = PALETTE["glass"]
    bl = PALETTE["blue"]
    cw = PALETTE["coolwhite"]
    st = PALETTE["straw"]
    asp = PALETTE["asphalt"]
    pav = PALETTE["pavement"]

    # 1. Ground contact shadows under the two splayed feet (opaque dark ramp shades)
    # Left splayed foot shadow
    fill_rect(img, 2, 24, 6, 25, pav[0])
    fill_rect(img, 3, 25, 8, 28, pav[0])
    fill_rect(img, 1, 29, 10, 30, pav[0])
    fill_rect(img, 2, 29, 9, 29, asp[0])
    fill_rect(img, 3, 30, 8, 30, asp[0])
    put_px(img, 1, 30, (0, 0, 0, 0) if False else pav[0])
    img.putpixel((1, 30), (0, 0, 0, 0))
    img.putpixel((10, 30), (0, 0, 0, 0))

    # Right splayed foot shadow
    fill_rect(img, 41, 24, 45, 25, pav[0])
    fill_rect(img, 39, 25, 44, 28, pav[0])
    fill_rect(img, 37, 29, 46, 30, pav[0])
    fill_rect(img, 38, 29, 45, 29, asp[0])
    fill_rect(img, 39, 30, 44, 30, asp[0])
    img.putpixel((37, 30), (0, 0, 0, 0))
    img.putpixel((46, 30), (0, 0, 0, 0))

    # 2. Rear splayed legs & rear foot pads (dark spruce)
    # Left rear leg & back-left splayed toe
    fill_poly(img, [(4, 8), (7, 8), (5, 23), (2, 23)], dw[0])
    fill_poly(img, [(5, 9), (6, 9), (4, 22), (3, 22)], dw[2])
    fill_rect(img, 1, 22, 5, 24, dw[0])
    fill_rect(img, 2, 22, 4, 22, dw[4])
    fill_rect(img, 2, 23, 4, 23, dw[2])

    # Right rear leg & back-right splayed toe
    fill_poly(img, [(40, 8), (43, 8), (45, 23), (42, 23)], dw[0])
    fill_poly(img, [(41, 9), (42, 9), (44, 22), (43, 22)], dw[1])
    fill_rect(img, 42, 22, 46, 24, dw[0])
    fill_rect(img, 43, 22, 45, 22, dw[3])
    fill_rect(img, 43, 23, 45, 23, dw[1])

    # 3. Horizontal lower stretcher rail & trestle joinery braces
    fill_rect(img, 7, 21, 40, 24, dw[0])
    fill_rect(img, 8, 22, 25, 22, dw[4])
    fill_rect(img, 26, 22, 39, 22, dw[3])
    fill_rect(img, 10, 22, 16, 22, dw[5])
    fill_rect(img, 8, 23, 39, 23, dw[2])
    fill_rect(img, 8, 23, 10, 23, dw[1])
    fill_rect(img, 36, 23, 39, 23, dw[1])

    # Center trestle vertical support & right diagonal brace under sloping rail
    fill_rect(img, 23, 16, 26, 21, dw[0])
    fill_rect(img, 24, 16, 24, 21, dw[3])
    fill_rect(img, 25, 16, 25, 21, dw[2])

    # Diagonal knee brace on tall right side
    for i in range(6):
        bx = 34 + i
        by = 15 + i
        put_px(img, bx - 1, by, dw[0])
        put_px(img, bx, by, dw[3])
        put_px(img, bx + 1, by, dw[1])
        put_px(img, bx + 2, by, dw[0])

    # 4. Back horizontal spruce rail & side end-cheeks
    fill_rect(img, 2, 4, 46, 8, dw[0])
    fill_rect(img, 3, 5, 24, 5, dw[5])
    fill_rect(img, 25, 5, 45, 5, dw[4])
    fill_rect(img, 3, 6, 30, 6, dw[4])
    fill_rect(img, 31, 6, 45, 6, dw[3])
    fill_rect(img, 3, 7, 45, 7, dw[2])

    # Left side end-cheek
    fill_rect(img, 2, 5, 5, 21, dw[0])
    fill_rect(img, 3, 5, 3, 19, dw[5])
    fill_rect(img, 4, 5, 4, 19, dw[4])
    fill_rect(img, 3, 20, 4, 20, dw[2])

    # Right side end-cheek
    fill_rect(img, 43, 5, 46, 13, dw[0])
    fill_rect(img, 44, 5, 44, 11, dw[4])
    fill_rect(img, 45, 5, 45, 11, dw[3])
    fill_rect(img, 44, 12, 45, 12, dw[1])

    # 5. Two main outward-splayed front legs & sculpted splayed feet
    # Left front splayed leg (angles outward-left down to y=29)
    for dy in range(0, 8):
        ly = 20 + dy
        lx = 6 - (dy // 2)
        fill_rect(img, lx - 1, ly, lx + 3, ly, dw[0])
        put_px(img, lx, ly, dw[4])
        put_px(img, lx + 1, ly, dw[3])
        put_px(img, lx + 2, ly, dw[2])

    # Left splayed foot pad (broad grounded foot x=2..9, y=26..29)
    fill_rect(img, 2, 26, 9, 29, dw[0])
    fill_rect(img, 3, 26, 7, 26, dw[5])
    put_px(img, 8, 26, dw[4])
    fill_rect(img, 3, 27, 6, 27, dw[4])
    fill_rect(img, 7, 27, 8, 27, dw[3])
    fill_rect(img, 3, 28, 6, 28, dw[2])
    fill_rect(img, 7, 28, 8, 28, dw[1])
    # Side runner linking back-left and front-left splayed toes
    fill_rect(img, 2, 24, 4, 25, dw[3])
    put_px(img, 1, 24, dw[0])
    put_px(img, 1, 25, dw[0])

    # Right front splayed leg (angles outward-right from y=13 down to y=29)
    for dy in range(0, 15):
        ry = 13 + dy
        rx = 39 + (dy // 4)
        fill_rect(img, rx - 1, ry, rx + 3, ry, dw[0])
        put_px(img, rx, ry, dw[4] if dy < 6 else dw[3])
        put_px(img, rx + 1, ry, dw[3] if dy < 6 else dw[2])
        put_px(img, rx + 2, ry, dw[1])

    # Right splayed foot pad (broad grounded foot x=38..45, y=26..29)
    fill_rect(img, 38, 26, 45, 29, dw[0])
    fill_rect(img, 39, 26, 42, 26, dw[4])
    fill_rect(img, 43, 26, 44, 26, dw[3])
    fill_rect(img, 39, 27, 42, 27, dw[3])
    fill_rect(img, 43, 27, 44, 27, dw[2])
    fill_rect(img, 39, 28, 41, 28, dw[2])
    fill_rect(img, 42, 28, 44, 28, dw[1])
    # Side runner linking back-right and front-right splayed toes
    fill_rect(img, 43, 24, 45, 25, dw[2])
    put_px(img, 46, 24, dw[0])
    put_px(img, 46, 25, dw[0])

    # 6. Sloping front spruce rail supporting the front overhang of the 5 bars
    for x in range(3, 45):
        ry = int(round(20.0 - (x - 3) * (8.5 / 41.0)))
        put_px(img, x, ry - 2, dw[0])
        put_px(img, x, ry - 1, dw[4] if x < 26 else dw[3])
        put_px(img, x, ry, dw[3] if x < 22 else dw[2])
        put_px(img, x, ry + 1, dw[1])
        put_px(img, x, ry + 2, dw[0])

    # Cord stretched across the gaps on back & sloping front rails
    for gx, front_cy in [(4, 18), (12, 17), (20, 15), (28, 13), (36, 11), (44, 10)]:
        put_px(img, gx, 5, st[3])
        put_px(img, gx, 6, st[0])
        put_px(img, gx, front_cy, st[3])
        put_px(img, gx, front_cy + 1, st[0])

    # 7. Five broad blue ice bars decreasing in length from left to right
    bars = [
        (5, 18, 22),   # Bar 1: x=5..11, bend=18, bot=22
        (13, 16, 20),  # Bar 2: x=13..19, bend=16, bot=20
        (21, 14, 18),  # Bar 3: x=21..27, bend=14, bot=18
        (29, 12, 16),  # Bar 4: x=29..35, bend=12, bot=16
        (37, 10, 14),  # Bar 5: x=37..43, bend=10, bot=14
    ]

    for idx, (x0, y_bend, y_bot) in enumerate(bars):
        y_top = 2
        x1 = x0 + 6  # 7px wide broad bar

        # Outer outline in darkest ice ramp shade glass[0] (chamfered 1px corners)
        for x in range(x0 + 1, x1):
            put_px(img, x, y_top, gl[0])
            put_px(img, x, y_bot, gl[0])
        for y in range(y_top + 1, y_bot):
            put_px(img, x0, y, gl[0])
            put_px(img, x1, y, gl[0])

        # Top plane of broad blue ice bar (y_top+1 .. y_bend-1)
        top_h = max(1, y_bend - (y_top + 1))
        for y in range(y_top + 1, y_bend):
            t = (y - (y_top + 1)) / float(top_h)
            for dx in range(1, 6):
                x = x0 + dx
                if y == y_top + 1:
                    c = cw[5] if dx <= 2 else (gl[6] if dx <= 4 else gl[5])
                elif dx == 1:
                    c = gl[6] if t < 0.55 else gl[5]
                elif dx == 5:
                    c = gl[4] if t < 0.45 else bl[3]
                else:
                    if t < 0.35:
                        c = gl[5]
                    elif t < 0.72:
                        c = bl[4]
                    else:
                        c = gl[4]
                put_px(img, x, y, c)

        # Crystalline specular diagonal refraction streak across top plane
        sy = y_top + 3 + (idx % 2)
        if sy + 2 < y_bend:
            put_px(img, x0 + 2, sy, cw[5])
            put_px(img, x0 + 3, sy + 1, gl[6])
            put_px(img, x0 + 4, sy + 2, gl[6])
        if y_bend - 3 > sy + 2:
            put_px(img, x0 + 2, y_bend - 3, gl[6])
            put_px(img, x0 + 3, y_bend - 2, gl[5])

        # Small cord mounting pin near back rail (y=5)
        put_px(img, x0 + 3, 5, st[4])
        put_px(img, x0 + 3, 6, st[1])

        # Bright horizontal 3/4 bevel ridge separating top plane from front vertical face
        put_px(img, x0 + 1, y_bend, cw[5])
        put_px(img, x0 + 2, y_bend, cw[5])
        put_px(img, x0 + 3, y_bend, gl[6])
        put_px(img, x0 + 4, y_bend, gl[6])
        put_px(img, x0 + 5, y_bend, gl[5])

        # Front vertical crystalline thickness face (y_bend+1 .. y_bot-1 = 3 rows)
        front_rows = [
            [gl[4], bl[3], gl[3], gl[3], gl[2]],
            [bl[3], gl[5], gl[3], gl[2], gl[1]],
            [gl[3], gl[2], bl[1], gl[1], gl[1]],
        ]
        for r_i, row_cols in enumerate(front_rows):
            fy = y_bend + 1 + r_i
            if fy < y_bot:
                for dx, col in enumerate(row_cols, start=1):
                    put_px(img, x0 + dx, fy, col)

        # Subtle sculpted icicle tooth drip on front-bottom edge
        drip_x = x0 + 2 + (idx % 2)
        put_px(img, drip_x, y_bot, gl[3])
        put_px(img, drip_x + 1, y_bot, gl[2])
        put_px(img, drip_x - 1, y_bot, gl[0])
        put_px(img, drip_x + 2, y_bot, gl[0])
        put_px(img, drip_x, y_bot + 1, gl[0])
        put_px(img, drip_x + 1, y_bot + 1, gl[0])

    return img


def draw_wool_muff_tunnel_bed():
    """32x32 px: A barrel-sized knitted hand muff lies on a flat felt pad,
    with a deep oval entrance framed by a thick ring of white fleece."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    pv = PALETTE["pavement"]
    asp = PALETTE["asphalt"]
    br = PALETTE["brick"]
    wh = PALETTE["white"]
    ink = PALETTE["ink"]

    # 1. Ground contact shadow under flat felt pad
    for x in range(3, 29):
        put_px(img, x, 30, asp[0] if 5 <= x <= 26 else pv[0])
    for y in range(16, 30):
        put_px(img, 30, y, pv[0])
    put_px(img, 29, 29, asp[0])
    put_px(img, 29, 30, pv[0])

    # 2. Flat felt pad (x=1..29, y=13..29) with 2px front thickness edge
    def in_felt_pad(x, y):
        if x < 1 or x > 29 or y < 13 or y > 29:
            return False
        # Rounded corners
        for cx, cy in [(3, 15), (27, 15), (3, 27), (27, 27)]:
            if (x < 3 and cx == 3 or x > 27 and cx == 27) and (
                y < 15 and cy == 15 or y > 27 and cy == 27
            ):
                if (x - cx) ** 2 + (y - cy) ** 2 > 5:
                    return False
        return True

    for y in range(13, 30):
        for x in range(1, 30):
            if not in_felt_pad(x, y):
                continue
            is_edge = not (
                in_felt_pad(x - 1, y)
                and in_felt_pad(x + 1, y)
                and in_felt_pad(x, y - 1)
                and in_felt_pad(x, y + 1)
            )
            if is_edge:
                put_px(img, x, y, pv[0])
            elif y == 28:
                # Front thickness face of felt pad
                if 8 <= x <= 23:
                    put_px(img, x, y, pv[1])
                elif x < 8:
                    put_px(img, x, y, pv[3])
                else:
                    put_px(img, x, y, pv[2])
            elif y == 27:
                # Front bevel crease of flat felt pad
                put_px(img, x, y, pv[5] if x < 10 else (pv[3] if x > 22 else pv[2]))
            else:
                # Top surface of flat felt pad
                if x >= 24 and y >= 17:
                    # Cast shadow from barrel onto right side of felt pad
                    c = pv[1] if x <= 26 and y <= 25 else pv[2]
                elif x + y < 24:
                    c = pv[5] if (x == 2 or y == 14) else pv[4]
                elif x < 15:
                    c = pv[4]
                else:
                    c = pv[3]
                # Subtle felt blanket-stitch detail 1px inside exposed left/right borders
                if (x == 3 or x == 27) and y % 2 == 0 and 16 <= y <= 25:
                    c = pv[5] if x == 3 else pv[2]
                put_px(img, x, y, c)

    # 3. Rear white fleece cuff rim peeking at far back end of barrel (y=2..5)
    for y in range(2, 6):
        for x in range(8, 24):
            nx = (x - 15.5) / 7.8
            ny = (y - 4.5) / 2.6
            if nx * nx + ny * ny <= 1.0:
                is_out = False
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    onx = (x + dx - 15.5) / 7.8
                    ony = (y + dy - 4.5) / 2.6
                    if onx * onx + ony * ony > 1.0:
                        is_out = True
                        break
                if is_out:
                    put_px(img, x, y, wh[0])
                else:
                    put_px(img, x, y, wh[6] if x < 13 else (wh[5] if x < 17 else wh[3]))

    # 4. Barrel-sized knitted hand muff body (x=4..27, y=3..24)
    def in_barrel(x, y):
        if y < 3 or y > 24 or x < 4 or x > 27:
            return False
        # Plump barrel profile: wide curved back top edge, bulging middle, tucked front
        if y <= 11:
            t = (11.0 - y) / 8.0  # 0 at y=11, 1 at y=3
            half_w = 11.7 - 3.6 * (t ** 1.7)
        else:
            t = (y - 11.0) / 13.0  # 0 at y=11, 1 at y=24
            half_w = 11.7 - 3.2 * (t ** 1.8)
        # Arch top edge slightly in Y
        top_arch = 3.2 + 1.6 * (((x - 15.5) / 10.0) ** 2)
        if y < top_arch:
            return False
        return abs(x - 15.5) <= half_w

    for y in range(3, 25):
        for x in range(4, 28):
            if not in_barrel(x, y):
                continue
            is_edge = not (
                in_barrel(x - 1, y)
                and in_barrel(x + 1, y)
                and in_barrel(x, y - 1)
                and in_barrel(x, y + 1)
            )
            if is_edge:
                put_px(img, x, y, br[0])
                continue

            # Cylindrical top-left lighting across the barrel
            nx = (x - 15.5) / 11.5
            ny = (y - 11.5) / 10.5
            light = -0.55 * nx - 0.55 * ny + 0.52 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx * 0.85)))

            if light > 0.62:
                base_idx = 5
            elif light > 0.35:
                base_idx = 4
            elif light > 0.06:
                base_idx = 3
            elif light > -0.22:
                base_idx = 2
            else:
                base_idx = 1

            # Longitudinal cable-knit rib & arched V-stitch pattern
            y_arch = y + int(round(((x - 15.5) / 5.2) ** 2))
            rib_col = (x - 5) // 3
            rib_dx = (x - 5) % 3
            if rib_dx == 0:
                delta = 1 if (y_arch + rib_col) % 2 == 0 else 0
            elif rib_dx == 1:
                delta = -1 if (y_arch + rib_col) % 2 == 0 else 0
            else:
                delta = 0 if (y_arch + rib_col) % 2 == 0 else -1

            shade_idx = max(1, min(6, base_idx + delta))
            put_px(img, x, y, br[shade_idx])

    # 5. Thick ring of white fleece framing the front entrance (x=6..25, y=10..27)
    def fleece_outer_val(x, y):
        dx = (x - 15.5) / 9.8
        dy = (y - 18.8) / 8.0
        angle = math.atan2(dy, dx)
        # Gentle 10-lobe shearling fluffiness
        bump = 0.045 * math.cos(10.0 * angle)
        return dx * dx + dy * dy - (1.0 + bump) ** 2

    def entrance_inner_val(x, y):
        dx = (x - 15.5) / 6.1
        dy = (y - 19.3) / 4.2
        return dx * dx + dy * dy

    for y in range(10, 28):
        for x in range(5, 27):
            if fleece_outer_val(x, y) <= 0.0 and entrance_inner_val(x, y) > 1.0:
                out_edge = any(
                    fleece_outer_val(x + ox, y + oy) > 0.0
                    for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
                )
                in_edge = any(
                    entrance_inner_val(x + ox, y + oy) <= 1.0
                    for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
                )
                if out_edge:
                    put_px(img, x, y, wh[0])
                elif in_edge:
                    # Upper inner rim casts undercut shadow; lower inner cushion catches top-left light
                    if y <= 17:
                        put_px(img, x, y, wh[0])
                    elif y >= 22 and x <= 18:
                        put_px(img, x, y, wh[4])
                    else:
                        put_px(img, x, y, wh[1])
                else:
                    nx = (x - 15.5) / 9.5
                    ny = (y - 18.8) / 8.0
                    l_val = -0.58 * nx - 0.62 * ny
                    # Curly fleece tuft dimples
                    tuft_dimple = ((x * 3 + y * 5) % 7 == 0)
                    if l_val > 0.35:
                        idx = 4 if tuft_dimple else 6
                    elif l_val > 0.08:
                        idx = 3 if tuft_dimple else 5
                    elif l_val > -0.22:
                        idx = 2 if tuft_dimple else 4
                    elif l_val > -0.48:
                        idx = 2 if tuft_dimple else 3
                    else:
                        idx = 1 if tuft_dimple else 2
                    put_px(img, x, y, wh[idx])

    # 6. Deep oval tunnel entrance receding back into shadow
    for y in range(15, 25):
        for x in range(9, 23):
            if entrance_inner_val(x, y) <= 1.0:
                # Depth gradient: deep dark roof/back at y=15..18, plush lit inner floor threshold at y=21..23
                if y <= 17:
                    c = ink[0]
                elif y == 18:
                    c = ink[1] if 11 <= x <= 15 else ink[0]
                elif y == 19:
                    c = ink[1] if 10 <= x <= 17 else ink[0]
                elif y == 20:
                    c = ink[2] if 11 <= x <= 16 else ink[1]
                elif y == 21:
                    c = wh[0] if 11 <= x <= 16 else ink[2]
                elif y == 22:
                    c = wh[2] if 12 <= x <= 15 else (wh[1] if x <= 18 else wh[0])
                else:
                    c = wh[3] if 12 <= x <= 15 else wh[1]
                put_px(img, x, y, c)

    return img


def draw_solstice_orange_pomander():
    """32x32 px: A giant clove-studded orange sits in a low spruce ring,
    with two broad red ribbon loops rising above the fruit and their tails spread in front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    fo = PALETTE["foliage"]
    gr = PALETTE["green"]
    orng = PALETTE["orange"]
    dw = PALETTE["darkwood"]
    rd = PALETTE["red"]
    asp = PALETTE["asphalt"]
    pav = PALETTE["pavement"]

    # 1. Ground contact shadow under low spruce ring & front ribbon tails
    for y in range(26, 31):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.8
            dy = (y - 27.6) / 2.5
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put_px(img, x, y, asp[0] if d2 < 0.62 else pav[0])
    fill_rect(img, 5, 30, 11, 30, pav[0])
    fill_rect(img, 20, 30, 26, 30, pav[0])

    # 2. Back half of low spruce ring (y=14..22) cradling the fruit
    def spruce_ring_val(x, y):
        dx = (x - 15.5) / 13.6
        dy = (y - 21.8) / 5.8
        ang = math.atan2(dy, dx)
        # Spiky evergreen sprig silhouette
        spig = 0.08 * math.cos(14.0 * ang) + 0.04 * math.sin(9.0 * ang)
        return dx * dx + dy * dy - (1.0 + spig) ** 2

    def draw_spruce_region(y_min, y_max, inner_cut_fn=None):
        for y in range(y_min, y_max + 1):
            for x in range(1, 31):
                if spruce_ring_val(x, y) > 0.0:
                    continue
                if inner_cut_fn is not None and inner_cut_fn(x, y):
                    continue
                is_out = any(
                    spruce_ring_val(x + ox, y + oy) > 0.0
                    for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
                )
                if is_out:
                    put_px(img, x, y, fo[0])
                else:
                    nx = (x - 15.5) / 13.5
                    ny = (y - 21.8) / 5.8
                    lv = -0.6 * nx - 0.5 * ny
                    needle = ((x * 5 + y * 3) % 4)
                    if lv > 0.35:
                        c = fo[5] if needle == 0 else (fo[4] if needle < 3 else gr[2])
                    elif lv > 0.05:
                        c = fo[4] if needle == 0 else (fo[3] if needle < 3 else fo[2])
                    elif lv > -0.25:
                        c = fo[3] if needle == 0 else (gr[2] if needle == 1 else fo[2])
                    else:
                        c = fo[2] if needle == 0 else (fo[1] if needle < 3 else fo[0])
                    put_px(img, x, y, c)

    draw_spruce_region(14, 22)

    # 3. Two broad red ribbon loops rising above the fruit (y=1..8)
    # Left broad loop (x=4..14, y=1..8)
    left_loop_rows = {
        1: (7, 11),
        2: (5, 13),
        3: (4, 13),
        4: (4, 14),
        5: (4, 14),
        6: (5, 14),
        7: (6, 14),
        8: (8, 14),
    }
    for y, (xa, xb) in left_loop_rows.items():
        for x in range(xa, xb + 1):
            is_border = (
                x == xa
                or x == xb
                or (y - 1 not in left_loop_rows or not (left_loop_rows[y - 1][0] <= x <= left_loop_rows[y - 1][1]))
                or (y + 1 not in left_loop_rows or not (left_loop_rows[y + 1][0] <= x <= left_loop_rows[y + 1][1]))
            )
            if is_border and y < 8:
                put_px(img, x, y, rd[0])
            elif 8 <= x <= 11 and 4 <= y <= 5:
                # Shaded hollow interior of the broad folded loop
                put_px(img, x, y, rd[0] if y == 4 else rd[1])
            elif y == 2:
                put_px(img, x, y, rd[5] if x <= 10 else rd[4])
            elif y == 3:
                put_px(img, x, y, rd[4] if x <= 10 else rd[3])
            elif x <= 7 and y <= 6:
                put_px(img, x, y, rd[4] if x == 5 else rd[3])
            else:
                put_px(img, x, y, rd[3] if y <= 6 else rd[2])

    # Right broad loop (x=17..27, y=1..8)
    for y, (xa, xb) in left_loop_rows.items():
        rxa = 31 - xb
        rxb = 31 - xa
        for x in range(rxa, rxb + 1):
            is_border = (
                x == rxa
                or x == rxb
                or (y - 1 not in left_loop_rows or not (31 - left_loop_rows[y - 1][1] <= x <= 31 - left_loop_rows[y - 1][0]))
                or (y + 1 not in left_loop_rows or not (31 - left_loop_rows[y + 1][1] <= x <= 31 - left_loop_rows[y + 1][0]))
            )
            if is_border and y < 8:
                put_px(img, x, y, rd[0])
            elif 20 <= x <= 23 and 4 <= y <= 5:
                put_px(img, x, y, rd[0] if y == 4 else rd[1])
            elif y == 2:
                put_px(img, x, y, rd[4] if x <= 22 else rd[3])
            elif y == 3:
                put_px(img, x, y, rd[3] if x <= 23 else rd[2])
            elif x >= 24 and y <= 6:
                put_px(img, x, y, rd[3] if x == 24 else rd[2])
            else:
                put_px(img, x, y, rd[2] if y <= 6 else rd[1])

    # 4. Giant clove-studded orange (x=6..25, y=7..23)
    def orange_val(x, y):
        dx = (x - 15.5) / 9.8
        dy = (y - 15.3) / 8.7
        return dx * dx + dy * dy

    for y in range(6, 25):
        for x in range(5, 27):
            if orange_val(x, y) > 1.0:
                continue
            is_edge = any(
                orange_val(x + ox, y + oy) > 1.0
                for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
            )
            if is_edge:
                put_px(img, x, y, orng[0])
                continue

            nx = (x - 15.5) / 9.8
            ny = (y - 15.3) / 8.7
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
            dot = -0.46 * nx - 0.56 * ny + 0.68 * nz

            # Subtle citrus peel pore texture on transitions
            pore = ((x * 7 + y * 11) % 9 == 0)
            if dot > 0.86:
                c = orng[4] if pore else orng[5]
            elif dot > 0.62:
                c = orng[3] if pore and dot < 0.68 else orng[4]
            elif dot > 0.28:
                c = orng[2] if pore and dot < 0.34 else orng[3]
            elif dot > -0.04:
                c = orng[2]
            else:
                c = orng[1]
            put_px(img, x, y, c)

    # Vertical red pomander ribbon wrap (x=14..17) & central bow knot at crown (y=5..9)
    for y in range(9, 23):
        if orange_val(15, y) <= 1.0:
            put_px(img, 14, y, rd[0])
            put_px(img, 17, y, rd[0])
            if y <= 13:
                put_px(img, 15, y, rd[4])
                put_px(img, 16, y, rd[3])
            elif y <= 18:
                put_px(img, 15, y, rd[3])
                put_px(img, 16, y, rd[2])
            else:
                put_px(img, 15, y, rd[2])
                put_px(img, 16, y, rd[1])

    # Plump central bow knot at top crown of the orange (x=13..18, y=5..8)
    fill_rect(img, 13, 5, 18, 8, rd[0])
    fill_rect(img, 14, 6, 17, 7, rd[3])
    put_px(img, 14, 6, rd[5])
    put_px(img, 15, 6, rd[4])
    put_px(img, 17, 7, rd[2])

    # Cloves studding both broad hemispheres of the giant orange
    left_cloves = [
        (10, 9), (12, 11),
        (8, 12), (11, 14),
        (9, 16), (12, 17),
        (10, 19),
    ]
    right_cloves = [
        (21, 9), (19, 11),
        (23, 12), (20, 14),
        (22, 16), (19, 17),
        (21, 19),
    ]
    for is_right, clove_list in [(False, left_cloves), (True, right_cloves)]:
        for cx, cy in clove_list:
            # Indented peel dimple shadow next to clove
            put_px(img, cx + 1 if not is_right else cx - 1, cy + 1, orng[2] if not is_right else orng[1])
            # Clove crown & dark stem bud
            put_px(img, cx, cy, dw[4] if not is_right else dw[3])
            put_px(img, cx, cy + 1, dw[0])

    # 5. Front half of low spruce ring cradling bottom of the giant orange (y=19..28)
    def front_spruce_cut(x, y):
        # Cut out upper bowl where the orange sits, with jagged evergreen needle overlap
        jag = ((x * 3) % 3) * 0.55
        if y < 21.8 + jag and orange_val(x, y + 0.8) < 0.90:
            return True
        return False

    draw_spruce_region(19, 28, inner_cut_fn=front_spruce_cut)
    # Extra crisp jagged spruce needle tips poking up in front of lower orange curve
    for sx, sy, sc in [
        (8, 20, fo[3]), (9, 21, fo[4]), (11, 21, fo[3]), (12, 22, fo[0]),
        (19, 22, fo[0]), (20, 21, fo[2]), (22, 21, fo[2]), (23, 20, fo[1]),
    ]:
        put_px(img, sx, sy, sc)

    # 6. Two broad red ribbon tails draping over the spruce ring and spread in front (y=21..29)
    left_tail = {
        21: (12, 15),
        22: (11, 15),
        23: (10, 14),
        24: (9, 14),
        25: (8, 13),
        26: (7, 13),
        27: (6, 12),
        28: (5, 12),
        29: (5, 11),
    }
    # Cast shadow of tails onto spruce needles
    for y in range(23, 28):
        put_px(img, left_tail[y][1] + 1, y, fo[0])
        put_px(img, 31 - left_tail[y][0] + 1, y, fo[0])

    for y, (xa, xb) in left_tail.items():
        for x in range(xa, xb + 1):
            # Swallowtail V-notch cutout at front tip
            if y == 29 and 8 <= x <= 9:
                continue
            if y == 28 and x == 8:
                put_px(img, x, y, rd[0])
                continue
            is_border = (
                x == xa
                or x == xb
                or (y == 29)
                or (y == 28 and x == 9)
                or (y - 1 in left_tail and not (left_tail[y - 1][0] <= x <= left_tail[y - 1][1]))
                or (y + 1 in left_tail and not (left_tail[y + 1][0] <= x <= left_tail[y + 1][1]))
            )
            if is_border:
                put_px(img, x, y, rd[0])
            elif 23 <= y <= 25 and x <= xb - 2:
                # Satin highlight where broad tail crests over the spruce ring
                put_px(img, x, y, rd[5] if x == xa + 1 else rd[4])
            elif y <= 22:
                put_px(img, x, y, rd[3] if x < xb - 1 else rd[2])
            else:
                put_px(img, x, y, rd[4] if x <= xa + 2 else rd[3])

    # Right broad ribbon tail spread in front
    for y, (xa, xb) in left_tail.items():
        rxa = 31 - xb
        rxb = 31 - xa
        for x in range(rxa, rxb + 1):
            if y == 29 and 22 <= x <= 23:
                continue
            if y == 28 and x == 23:
                put_px(img, x, y, rd[0])
                continue
            is_border = (
                x == rxa
                or x == rxb
                or (y == 29)
                or (y == 28 and x == 22)
                or (y - 1 in left_tail and not (31 - left_tail[y - 1][1] <= x <= 31 - left_tail[y - 1][0]))
                or (y + 1 in left_tail and not (31 - left_tail[y + 1][1] <= x <= 31 - left_tail[y + 1][0]))
            )
            if is_border:
                put_px(img, x, y, rd[0])
            elif 23 <= y <= 25 and x <= rxb - 2:
                put_px(img, x, y, rd[4] if x == rxa + 1 else rd[3])
            elif y <= 22:
                put_px(img, x, y, rd[2] if x < rxb - 1 else rd[1])
            else:
                put_px(img, x, y, rd[3] if x <= rxa + 2 else rd[2])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-icicle-marimba", (48, 32), draw_icicle_marimba()),
        ("fa-wool-muff-tunnel-bed", (32, 32), draw_wool_muff_tunnel_bed()),
        ("fa-solstice-orange-pomander", (32, 32), draw_solstice_orange_pomander()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()