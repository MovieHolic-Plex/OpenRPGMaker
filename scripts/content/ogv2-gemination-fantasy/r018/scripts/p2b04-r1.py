import sys
import os
import math
import random
from pathlib import Path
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            put(img, x, y, color)


def line(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx if rx > 0 else 0
            dy = (y - cy) / ry if ry > 0 else 0
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, color)


def validate_image(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: Image mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: Image size must be (32, 32), got {img.size}")
    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_reel_mower():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cr = PAL["cream"]
    rd = PAL["red"]
    gn = PAL["green"]
    fl = PAL["foliage"]
    st = PAL["steel"]
    wd = PAL["wood"]
    asph = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow on ground (bottom-right bias, top-left light)
    fill_ellipse(img, 16, 28, 12.5, 2.8, pav[1])
    fill_ellipse(img, 16, 28, 10.5, 2.0, asph[1])
    fill_ellipse(img, 16, 28, 7.5, 1.3, asph[0])

    # 2. Rear grass-roller behind the cutting cylinder (seen through & under frame)
    rect(img, 8, 22, 23, 25, wd[1])
    hline(img, 8, 23, 23, wd[3])
    hline(img, 9, 21, 22, wd[4])
    hline(img, 8, 23, 25, wd[0])

    # 3. Cream push bar rising in 3/4 view behind the wheels
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        line(img, 10 + dx, 19 + dy, 15 + dx, 12 + dy, cr[0])
        line(img, 21 + dx, 19 + dy, 16 + dx, 12 + dy, cr[0])
        line(img, 15 + dx, 12 + dy, 15 + dx, 4 + dy, cr[0])
        line(img, 16 + dx, 12 + dy, 16 + dx, 4 + dy, cr[0])

    # Yoke / fork shading (top-left light -> left fork brighter, right fork shaded)
    line(img, 10, 19, 15, 12, cr[5])
    line(img, 11, 19, 15, 13, cr[3])
    line(img, 21, 19, 16, 12, cr[3])
    line(img, 20, 19, 16, 13, cr[4])

    # Central cream stem rising to T-bar
    vline(img, 15, 4, 12, cr[5])
    vline(img, 16, 4, 12, cr[3])
    put(img, 15, 5, cr[6])
    put(img, 15, 6, cr[6])

    # Stem collar clamp
    rect(img, 14, 11, 17, 13, st[1])
    put(img, 15, 11, st[5])
    put(img, 16, 11, st[3])
    put(img, 15, 12, st[4])
    put(img, 16, 12, st[2])

    # Top T-handlebar (cream center bar + red grips at ends)
    rect(img, 8, 2, 23, 5, cr[0])
    hline(img, 11, 20, 3, cr[6])
    hline(img, 11, 20, 4, cr[3])
    put(img, 15, 3, cr[6])
    put(img, 16, 3, cr[5])

    # Left and right grips
    rect(img, 6, 2, 11, 5, rd[0])
    hline(img, 7, 10, 3, rd[4])
    put(img, 7, 3, rd[5])
    hline(img, 7, 10, 4, rd[2])

    rect(img, 20, 2, 25, 5, rd[0])
    hline(img, 21, 24, 3, rd[3])
    put(img, 21, 3, rd[4])
    hline(img, 21, 24, 4, rd[1])

    # 4. Mower chassis / top hood bridge & side cheek plates (3/4 top plane clearly visible)
    rect(img, 7, 15, 24, 18, gn[0])
    hline(img, 8, 23, 16, gn[4])
    hline(img, 8, 16, 16, gn[5])
    hline(img, 8, 23, 17, gn[3])
    hline(img, 18, 23, 17, gn[2])

    # Open cylinder cavity behind spiral blades
    rect(img, 7, 18, 24, 27, gn[0])
    rect(img, 8, 19, 23, 25, fl[0])

    # Center steel axle shaft running through the reel
    hline(img, 8, 23, 22, st[1])
    hline(img, 8, 18, 21, st[3])
    put(img, 10, 21, st[5])
    put(img, 15, 21, st[5])
    put(img, 20, 21, st[4])

    # Bottom stationary bed-knife / cutter bar along open front bottom
    rect(img, 7, 26, 24, 28, st[0])
    hline(img, 8, 23, 26, st[5])
    hline(img, 8, 15, 26, st[6])
    hline(img, 8, 23, 27, st[3])
    hline(img, 18, 23, 27, st[2])

    # 5. Broad spiral of dark green cutting blades across the open front
    vline(img, 8, 19, 25, gn[2])
    vline(img, 23, 19, 25, gn[1])

    spirals = [
        [(8, 19), (9, 19), (10, 20), (11, 21), (12, 22), (13, 23), (14, 24), (15, 25)],
        [(12, 18), (13, 19), (14, 20), (15, 21), (16, 22), (17, 23), (18, 24), (19, 25)],
        [(17, 18), (18, 19), (19, 20), (20, 21), (21, 22), (22, 23), (23, 24)],
    ]

    for bx, by in [(9, 24), (10, 23), (14, 24), (15, 23), (20, 24), (21, 23)]:
        put(img, bx, by, gn[1])

    for ribbon in spirals:
        for idx, (bx, by) in enumerate(ribbon):
            if by + 1 <= 25:
                put(img, bx, by + 1, gn[0])
            shade = gn[3] if bx < 18 else gn[2]
            if idx <= 2:
                shade = gn[4]
            put(img, bx, by, shade)
            if bx + 1 <= 23:
                put(img, bx + 1, by, gn[2] if bx < 19 else gn[1])
            if idx in (1, 2, 3) and bx < 20:
                put(img, bx, max(18, by - 1), gn[4] if bx < 15 else gn[3])

    for x, y in [(9, 18), (13, 18), (18, 18)]:
        put(img, x, y, gn[4])
    for x, y in [(11, 20), (15, 20), (20, 20)]:
        put(img, x, y, gn[5])

    # 6. Two red iron wheels flanking the reel in 3/4 view
    def draw_red_wheel(x_left, is_left_wheel):
        for dy, (x0, x1) in enumerate([
            (1, 4),
            (0, 5),
            (0, 5),
            (0, 5),
            (0, 5),
            (0, 5),
            (0, 5),
            (0, 5),
            (0, 5),
            (0, 5),
            (0, 5),
            (0, 5),
            (0, 5),
            (1, 4),
        ]):
            y = 15 + dy
            for dx in range(x0, x1 + 1):
                put(img, x_left + dx, y, rd[0])

        # Top plane of wheel tire clearly lit from top-left
        hline(img, x_left + 1, x_left + 4, 16, rd[5] if is_left_wheel else rd[4])
        hline(img, x_left + 1, x_left + 4, 17, rd[4] if is_left_wheel else rd[3])
        put(img, x_left + 1, 16, rd[5])

        # Wheel front/side face & iron rim
        for y in range(18, 28):
            for dx in range(1, 5):
                if y in (18, 27) or dx in (1, 4):
                    c = rd[3] if (y < 23 and dx <= 2) else rd[2]
                    if y >= 25 or dx == 4:
                        c = rd[1]
                else:
                    c = rd[1] if y >= 23 else rd[2]
                put(img, x_left + dx, y, c)

        # Iron spokes & central steel hubcap
        put(img, x_left + 2, 20, rd[4])
        put(img, x_left + 3, 24, rd[2])
        rect(img, x_left + 2, 21, x_left + 3, 23, st[1])
        put(img, x_left + 2, 21, st[5])
        put(img, x_left + 3, 21, st[3])
        put(img, x_left + 2, 22, st[4])

        # Tread notches along top/front edge
        put(img, x_left + 2, 15, rd[1])
        put(img, x_left + 1, 18, rd[4])
        put(img, x_left + 1, 21, rd[4] if is_left_wheel else rd[3])
        put(img, x_left + 1, 24, rd[3] if is_left_wheel else rd[2])

    draw_red_wheel(2, True)
    draw_red_wheel(24, False)

    # Axle bracket nuts tying wheels to green side plates
    vline(img, 8, 17, 25, gn[0])
    vline(img, 23, 17, 25, gn[0])
    put(img, 8, 20, st[4])
    put(img, 23, 20, st[3])

    return img


def draw_soil_sieve():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    oak = PAL["cedar"]
    wd = PAL["wood"]
    st = PAL["steel"]
    ib = PAL["ibushi"]
    stn = PAL["stone"]
    cr = PAL["cream"]
    pav = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Ground contact shadow under sieve legs and gravel pile
    fill_ellipse(img, 16, 26, 12.5, 3.8, pav[1])
    fill_ellipse(img, 16, 26, 10.0, 2.6, asph[1])
    fill_ellipse(img, 17, 27, 8.5, 2.2, pav[1])

    # 2. Back splayed oak legs
    rect(img, 5, 14, 7, 22, wd[0])
    vline(img, 6, 15, 21, oak[3])
    put(img, 6, 15, oak[4])

    rect(img, 24, 14, 26, 22, wd[0])
    vline(img, 25, 15, 21, wd[4])

    # Sifted dark fine soil beneath the mesh between the legs
    fill_ellipse(img, 16, 24, 7.5, 2.2, PAL["soil"][1])
    fill_ellipse(img, 15, 24, 5.5, 1.5, PAL["soil"][2])
    for sx, sy in [(13, 24), (16, 23), (18, 24), (15, 25)]:
        put(img, sx, sy, PAL["soil"][3])

    # 3. Tilted square oak sieve box in strict 3/4 top-down view
    draw = ImageDraw.Draw(img)

    # Outer oak top frame polygon (trapezoid in 3/4 perspective)
    draw.polygon([(6, 5), (25, 5), (28, 19), (3, 19)], fill=oak[4], outline=wd[0])

    # Inner recessed bed for the coarse dark mesh
    draw.polygon([(8, 7), (23, 7), (25, 17), (6, 17)], fill=st[0])

    # Shade the 4 top oak frame rails according to top-left light
    hline(img, 7, 24, 6, oak[5])
    hline(img, 7, 16, 6, oak[6])
    hline(img, 8, 23, 7, wd[1])
    hline(img, 8, 23, 8, wd[3])

    # Left sloping oak rail (lit from top-left)
    for y in range(6, 19):
        t = (y - 5) / 14.0
        xl_out = int(round(6 - 3 * t))
        xl_in = int(round(8 - 2 * t))
        put(img, xl_out, y, wd[0])
        for x in range(xl_out + 1, xl_in):
            put(img, x, y, oak[5] if y < 14 else oak[4])
        put(img, xl_in, y, wd[1])

    # Right sloping oak rail (shaded right side)
    for y in range(6, 19):
        t = (y - 5) / 14.0
        xr_in = int(round(23 + 2 * t))
        xr_out = int(round(25 + 3 * t))
        put(img, xr_in, y, oak[5])
        for x in range(xr_in + 1, xr_out):
            put(img, x, y, oak[3] if y < 13 else oak[2])
        put(img, xr_out, y, wd[0])

    # 4. Coarse dark wire mesh across the tilted top plane
    for y in range(9, 18):
        t = (y - 7) / 10.0
        x_start = int(round(8 - 2 * t)) + 1
        x_end = int(round(23 + 2 * t)) - 1
        for x in range(x_start, x_end + 1):
            on_v = (x % 3 == 0)
            on_h = (y % 2 == 1)
            if on_v and on_h:
                c = st[4] if (x + y < 28) else st[3]
            elif on_v or on_h:
                c = st[2] if (x < 18) else st[1]
            else:
                c = st[0] if ((x + y) % 2 == 0) else ib[0]
            put(img, x, y, c)

    # Subtle steel corner brackets on the oak frame corners
    for bx, by in [(7, 6), (24, 6), (5, 18), (26, 18)]:
        put(img, bx, by, st[3])

    # 5. Wedge of pale gravel resting against the sieve's lower front lip
    random.seed(42)
    for y in range(13, 19):
        if y == 13:
            xs, xe = 13, 18
        elif y == 14:
            xs, xe = 10, 21
        elif y == 15:
            xs, xe = 9, 22
        elif y == 16:
            xs, xe = 8, 24
        else:
            xs, xe = 7, 24
        for x in range(xs, xe + 1):
            if y == 13 and x in (13, 18):
                continue
            if y == 13 or (y == 14 and x in (10, 11, 20, 21)) or x in (xs, xe):
                put(img, x, y, stn[1])
            else:
                key = ((x // 2) * 7 + y * 13) % 7
                if y <= 15 and x < 18:
                    col = cr[6] if key in (0, 3) else (stn[6] if key in (1, 4) else stn[5])
                elif x > 20 or y == 18:
                    col = stn[3] if key % 2 == 0 else stn[4]
                else:
                    col = stn[5] if key % 3 != 0 else cr[5]
                put(img, x, y, col)

    # Hand-placed distinct chunky pale pebbles on the gravel wedge
    pebbles = [
        (11, 15, cr[6], stn[2]),
        (14, 14, cr[6], stn[3]),
        (17, 15, stn[6], stn[2]),
        (13, 16, cr[5], stn[2]),
        (16, 17, cr[6], stn[3]),
        (19, 16, stn[6], stn[2]),
        (21, 17, stn[5], stn[1]),
        (9, 17, cr[5], stn[2]),
    ]
    for px_x, px_y, hi, sh in pebbles:
        put(img, px_x, px_y, hi)
        put(img, px_x + 1, px_y, stn[5])
        put(img, px_x + 1, px_y + 1, sh)

    # 6. Lower oak lip & front plank face of the sieve box
    hline(img, 4, 27, 18, wd[1])
    hline(img, 4, 27, 19, oak[5])
    hline(img, 4, 16, 19, oak[6])
    put(img, 3, 19, wd[0])
    put(img, 28, 19, wd[0])

    # Front vertical face of the oak frame showing wood grain & depth
    rect(img, 3, 20, 28, 23, wd[0])
    for y in range(20, 23):
        for x in range(4, 28):
            if y == 20:
                c = oak[4] if x < 19 else oak[3]
            elif y == 21:
                c = oak[3] if x < 18 else oak[2]
            else:
                c = oak[2] if x < 16 else wd[3]
            if x in (4, 5, 26, 27) and y % 2 == 0:
                c = wd[3]
            elif (x + y * 3) % 7 == 0 and 6 < x < 24:
                c = oak[4] if y == 21 else wd[3]
            put(img, x, y, c)

    # 7. Short splayed front oak legs at bottom corners
    draw.polygon([(4, 22), (7, 22), (5, 28), (2, 28)], fill=oak[3], outline=wd[0])
    line(img, 4, 23, 3, 27, oak[5])
    line(img, 5, 23, 4, 27, oak[3])
    line(img, 6, 23, 5, 27, wd[3])

    draw.polygon([(24, 22), (27, 22), (29, 28), (26, 28)], fill=oak[2], outline=wd[0])
    line(img, 25, 23, 27, 27, oak[3])
    line(img, 26, 23, 28, 27, wd[3])

    # Stray pale gravel pebbles spilled onto the ground in front of the lower lip
    for gx, gy, gc in [(12, 27, stn[5]), (13, 27, stn[2]), (16, 28, cr[5]), (17, 28, stn[2]), (20, 27, stn[4])]:
        put(img, gx, gy, gc)

    return img


def draw_rhubarb_crown():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fl = PAL["foliage"]
    ms = PAL["moss"]
    pk = PAL["pink"]
    mp = PAL["maple"]
    sl = PAL["soil"]
    wd = PAL["wood"]
    pav = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Ground contact shadow & earthy crown mound at bottom center
    fill_ellipse(img, 16, 28, 11.5, 2.8, pav[1])
    fill_ellipse(img, 16, 28, 9.0, 2.0, asph[1])

    # Soil / woody crown base mound
    fill_ellipse(img, 16, 27, 7.5, 2.3, sl[0])
    fill_ellipse(img, 16, 27, 6.5, 1.7, sl[2])
    for x, y, c in [
        (11, 26, sl[4]), (12, 26, sl[3]), (14, 27, sl[3]), (15, 26, sl[4]),
        (17, 27, sl[2]), (19, 26, sl[3]), (20, 27, sl[1]), (13, 28, sl[1]),
        (10, 27, sl[3]), (16, 28, sl[2]), (18, 28, sl[1])
    ]:
        put(img, x, y, c)
    for x, y in [(12, 25), (13, 26), (16, 26), (19, 25), (18, 26)]:
        put(img, x, y, sl[4] if x < 16 else sl[3])
    put(img, 11, 25, wd[1])
    put(img, 20, 25, wd[1])

    # Helper to draw a huge crinkled rhubarb leaf
    def draw_leaf(poly_pts, vein_root, vein_tip, side_veins, light_bias):
        mask = Image.new("L", (32, 32), 0)
        mdraw = ImageDraw.Draw(mask)
        mdraw.polygon(poly_pts, fill=255)
        mpx = mask.load()

        for y in range(32):
            for x in range(32):
                if mpx[x, y] == 0:
                    continue
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if nx < 0 or nx >= 32 or ny < 0 or ny >= 32 or mpx[nx, ny] == 0:
                        is_edge = True
                        break
                if is_edge:
                    put(img, x, y, fl[0])
                else:
                    wave = math.sin(x * 0.85 + y * 0.65) + 0.6 * math.cos(x * 0.5 - y * 1.1)
                    illum = light_bias - (x - 10) * 0.045 - (y - 6) * 0.055 + wave * 0.55
                    if illum > 1.05:
                        c = fl[6]
                    elif illum > 0.55:
                        c = fl[5]
                    elif illum > 0.10:
                        c = fl[4]
                    elif illum > -0.35:
                        c = fl[3]
                    else:
                        c = fl[2]
                    if wave < -0.85:
                        c = fl[1] if illum < 0.2 else fl[2]
                    put(img, x, y, c)

        # Main central vein
        vx0, vy0 = vein_root
        vx1, vy1 = vein_tip
        steps = max(abs(vx1 - vx0), abs(vy1 - vy0), 1)
        for i in range(steps + 1):
            t = i / steps
            vx = int(round(vx0 + (vx1 - vx0) * t))
            vy = int(round(vy0 + (vy1 - vy0) * t))
            if 0 <= vx < 32 and 0 <= vy < 32 and mpx[vx, vy] > 0:
                if t < 0.35:
                    vc = pk[3] if light_bias >= 0.4 else pk[2]
                elif t < 0.65:
                    vc = ms[4]
                else:
                    vc = fl[6]
                put(img, vx, vy, vc)
                if vx + 1 < 32 and mpx[vx + 1, vy] > 0 and t < 0.8:
                    put(img, vx + 1, vy, fl[2])

        # Branching side veins
        for (sx0, sy0), (sx1, sy1) in side_veins:
            ssteps = max(abs(sx1 - sx0), abs(sy1 - sy0), 1)
            for i in range(1, ssteps + 1):
                st_t = i / ssteps
                sx = int(round(sx0 + (sx1 - sx0) * st_t))
                sy = int(round(sy0 + (sy1 - sy0) * st_t))
                if 0 <= sx < 32 and 0 <= sy < 32 and mpx[sx, sy] > 0:
                    put(img, sx, sy, ms[4] if st_t < 0.6 else fl[5])

    # 2. Three huge crinkled green leaves fanning outward
    center_leaf_pts = [
        (15, 15), (12, 13), (9, 10), (8, 7), (9, 4), (11, 2),
        (14, 1), (16, 2), (18, 1), (21, 2), (23, 5), (23, 8),
        (21, 11), (18, 13), (17, 15)
    ]
    draw_leaf(
        center_leaf_pts,
        vein_root=(16, 14),
        vein_tip=(16, 3),
        side_veins=[((16, 11), (11, 7)), ((16, 8), (11, 4)), ((16, 11), (21, 7)), ((16, 8), (21, 4))],
        light_bias=0.55,
    )

    left_leaf_pts = [
        (13, 18), (11, 14), (10, 10), (8, 7), (5, 6), (2, 7),
        (1, 10), (2, 13), (1, 16), (3, 19), (6, 21), (9, 21), (12, 20)
    ]
    draw_leaf(
        left_leaf_pts,
        vein_root=(12, 18),
        vein_tip=(3, 10),
        side_veins=[((10, 16), (5, 18)), ((8, 14), (3, 15)), ((9, 14), (7, 8)), ((6, 12), (4, 7))],
        light_bias=0.75,
    )

    right_leaf_pts = [
        (19, 18), (20, 14), (22, 10), (24, 7), (27, 6), (30, 8),
        (30, 11), (29, 14), (30, 17), (28, 20), (25, 21), (22, 21), (19, 20)
    ]
    draw_leaf(
        right_leaf_pts,
        vein_root=(19, 18),
        vein_tip=(28, 10),
        side_veins=[((21, 16), (26, 19)), ((23, 14), (28, 16)), ((22, 14), (25, 8)), ((25, 12), (27, 8))],
        light_bias=0.30,
    )

    # Deep shadow pocket behind the V of stalks
    for y in range(14, 25):
        half = max(1, (25 - y) // 3 + 1)
        for x in range(15 - half, 17 + half):
            if 11 <= x <= 20:
                put(img, x, y, fl[0] if y < 18 else mp[0])

    # 3. Thick raspberry-red stalks exposed in a deep V at the front
    # Stalk A: Rear-center stalk going straight up from crown
    for y in range(13, 25):
        put(img, 14, y, mp[0])
        put(img, 15, y, pk[3] if y < 19 else mp[3])
        put(img, 16, y, mp[2] if y < 20 else mp[1])
        put(img, 17, y, mp[0])

    # Stalk B: Thick Front-Left raspberry-red stalk forming the left arm of the deep V
    for step in range(12):
        t = step / 11.0
        cx = int(round(14.5 - 4.5 * t))
        cy = int(round(25 - 9 * t))
        put(img, cx - 2, cy, mp[0])
        put(img, cx - 1, cy, pk[4] if t > 0.3 else pk[3])
        put(img, cx, cy, mp[4] if t > 0.4 else pk[2])
        put(img, cx + 1, cy, mp[2])
        put(img, cx + 2, cy, mp[0])

    # Stalk C: Thick Front-Right raspberry-red stalk forming the right arm of the deep V
    for step in range(12):
        t = step / 11.0
        cx = int(round(16.8 + 4.5 * t))
        cy = int(round(25 - 9 * t))
        put(img, cx - 2, cy, mp[0])
        put(img, cx - 1, cy, pk[3] if t > 0.35 else mp[4])
        put(img, cx, cy, mp[3] if t > 0.3 else mp[2])
        put(img, cx + 1, cy, mp[1])
        put(img, cx + 2, cy, mp[0])

    # Crisp crown convergence V-junction at bottom front
    put(img, 15, 22, mp[0])
    put(img, 16, 22, mp[0])
    put(img, 15, 23, mp[0])
    put(img, 14, 25, pk[3])
    put(img, 15, 25, mp[3])
    put(img, 16, 25, mp[2])
    put(img, 17, 25, mp[1])
    put(img, 13, 26, mp[0])
    put(img, 14, 26, mp[3])
    put(img, 15, 26, mp[2])
    put(img, 16, 26, mp[2])
    put(img, 17, 26, mp[1])
    put(img, 18, 26, mp[0])

    # Leaf overhang curl highlights where the crinkled blades meet the raspberry stalks
    for x, y, c in [
        (8, 15, fl[5]), (9, 15, fl[4]), (10, 15, fl[1]),
        (22, 15, fl[4]), (23, 15, fl[3]), (21, 15, fl[1]),
        (15, 12, pk[3]), (16, 12, mp[3]),
    ]:
        put(img, x, y, c)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-garden-reel-mower": draw_reel_mower(),
        "fa-garden-soil-sieve": draw_soil_sieve(),
        "fa-garden-rhubarb-crown": draw_rhubarb_crown(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()