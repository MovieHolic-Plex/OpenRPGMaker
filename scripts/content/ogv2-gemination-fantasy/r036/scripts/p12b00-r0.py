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


def hex_to_rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


PAL = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def put(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def put_row(px, x0, y, colors):
    for i, c in enumerate(colors):
        if c is not None:
            put(px, x0 + i, y, c)


def draw_side_bell(px, cx, ty):
    cp = PAL["orange"]
    st = PAL["steel"]
    dk = PAL["ink"][0]

    # Iron suspension loop at top of dome
    put_row(px, cx - 1, ty - 1, [st[0], st[4], st[0]])

    # Dome crown and 3/4 top lit plane
    put_row(px, cx - 2, ty, [cp[0], st[0], st[3], st[0], cp[0]])
    put_row(px, cx - 3, ty + 1, [cp[0], cp[4], cp[5], cp[4], cp[3], cp[2], cp[0]])
    put_row(px, cx - 3, ty + 2, [cp[0], cp[4], cp[5], cp[4], cp[3], cp[2], cp[0]])

    # 3/4 curved embossed band across upper dome
    put_row(px, cx - 3, ty + 3, [cp[0], cp[2], cp[4], cp[4], cp[3], cp[1], cp[0]])
    put_row(px, cx - 3, ty + 4, [cp[0], cp[3], cp[2], cp[2], cp[1], cp[1], cp[0]])

    # Cylindrical mid dome
    put_row(px, cx - 3, ty + 5, [cp[0], cp[3], cp[4], cp[3], cp[2], cp[1], cp[0]])
    put_row(px, cx - 3, ty + 6, [cp[0], cp[3], cp[4], cp[3], cp[2], cp[1], cp[0]])

    # Flaring lower skirt and wide round mouth lip
    put_row(px, cx - 4, ty + 7, [cp[0], cp[3], cp[4], cp[4], cp[3], cp[2], cp[1], cp[1], cp[0]])
    put_row(px, cx - 4, ty + 8, [cp[0], cp[4], cp[5], cp[4], cp[3], cp[3], cp[2], cp[1], cp[0]])

    # Flared outer corners + recessed dark mouth + top of round steel clapper
    put_row(px, cx - 4, ty + 9, [cp[0], cp[3], dk, st[3], st[5], st[2], dk, cp[1], cp[0]])
    put_row(px, cx - 3, ty + 10, [cp[0], st[0], st[4], st[3], st[1], st[0], cp[0]])

    # Round steel clapper ball hanging below rim
    put_row(px, cx - 2, ty + 11, [st[0], st[2], st[1], st[1], st[0]])
    put_row(px, cx - 1, ty + 12, [st[0], st[0], st[0]])


def draw_center_bell(px, cx, ty):
    cp = PAL["orange"]
    st = PAL["steel"]
    dk = PAL["ink"][0]

    # Iron suspension loop
    put_row(px, cx - 1, ty - 1, [st[0], st[4], st[0]])

    # Dome crown and broad 3/4 lit top plane
    put_row(px, cx - 2, ty, [cp[0], st[0], st[3], st[0], cp[0]])
    put_row(px, cx - 3, ty + 1, [cp[0], cp[4], cp[5], cp[5], cp[4], cp[3], cp[0]])
    put_row(px, cx - 4, ty + 2, [cp[0], cp[3], cp[4], cp[5], cp[4], cp[3], cp[2], cp[1], cp[0]])
    put_row(px, cx - 4, ty + 3, [cp[0], cp[3], cp[4], cp[5], cp[4], cp[3], cp[2], cp[1], cp[0]])

    # 3/4 curved embossed band
    put_row(px, cx - 4, ty + 4, [cp[0], cp[2], cp[3], cp[4], cp[4], cp[3], cp[2], cp[1], cp[0]])
    put_row(px, cx - 4, ty + 5, [cp[0], cp[3], cp[2], cp[2], cp[2], cp[1], cp[1], cp[1], cp[0]])

    # Mid dome body
    put_row(px, cx - 4, ty + 6, [cp[0], cp[3], cp[4], cp[4], cp[3], cp[2], cp[2], cp[1], cp[0]])
    put_row(px, cx - 4, ty + 7, [cp[0], cp[3], cp[4], cp[4], cp[3], cp[2], cp[2], cp[1], cp[0]])

    # Wide 11px flared bottom skirt and round mouth rim
    put_row(px, cx - 5, ty + 8, [cp[0], cp[3], cp[4], cp[4], cp[4], cp[3], cp[2], cp[2], cp[1], cp[1], cp[0]])
    put_row(px, cx - 5, ty + 9, [cp[0], cp[4], cp[5], cp[5], cp[4], cp[3], cp[3], cp[2], cp[2], cp[1], cp[0]])

    # Flared outer rim + dark mouth recess + round steel clapper
    put_row(px, cx - 5, ty + 10, [cp[0], cp[3], dk, dk, st[3], st[5], st[2], dk, dk, cp[1], cp[0]])
    put_row(px, cx - 4, ty + 11, [cp[0], cp[0], st[0], st[4], st[3], st[1], st[0], cp[0], cp[0]])
    put_row(px, cx - 2, ty + 12, [st[0], st[2], st[1], st[1], st[0]])
    put_row(px, cx - 1, ty + 13, [st[0], st[0], st[0]])


def make_copper_cowbells():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    st = PAL["steel"]
    pv = PAL["pavement"]
    ap = PAL["asphalt"]

    # Ground contact shadows beneath the three hanging bells
    draw.rectangle([2, 28, 8, 28], fill=pv[1])
    draw.rectangle([3, 28, 7, 28], fill=pv[0])
    draw.rectangle([3, 29, 7, 29], fill=pv[1])

    draw.rectangle([12, 29, 20, 29], fill=pv[1])
    draw.rectangle([13, 29, 19, 29], fill=pv[0])
    draw.rectangle([15, 29, 17, 29], fill=ap[0])
    draw.rectangle([13, 30, 19, 30], fill=pv[1])
    draw.rectangle([15, 30, 17, 30], fill=pv[0])

    draw.rectangle([23, 28, 29, 28], fill=pv[1])
    draw.rectangle([24, 28, 28, 28], fill=pv[0])
    draw.rectangle([24, 29, 28, 29], fill=pv[1])

    # Short horizontal wooden beam in 3/4 top-down perspective (y=2..8, x=1..30)
    draw.rectangle([2, 2, 29, 2], fill=cd[0])
    draw.rectangle([2, 8, 29, 8], fill=cd[0])
    for y in range(3, 8):
        put(px, 1, y, cd[0])
        put(px, 30, y, cd[0])

    # Beam 3/4 lit top plane (y=3..5)
    for x in range(2, 29):
        put(px, x, 3, cd[6] if x < 14 else cd[5])
        put(px, x, 4, cd[4])
        put(px, x, 5, cd[5])
    for gx in (8, 9, 10, 20, 21, 22):
        put(px, gx, 4, cd[3])
    # Right chamfer / end-bevel shading on beam
    put(px, 29, 3, cd[3])
    put(px, 29, 4, cd[3])
    put(px, 28, 5, cd[4])
    put(px, 29, 5, cd[3])

    # Beam shaded front face (y=6..7)
    for x in range(2, 29):
        put(px, x, 6, cd[2])
        put(px, x, 7, cd[2] if x < 11 else cd[1])
    for gx in (9, 10, 21, 22):
        put(px, gx, 6, cd[3])
    put(px, 29, 6, cd[1])
    put(px, 29, 7, cd[1])

    # Iron mounting studs on beam ends
    put(px, 2, 6, st[2])
    put(px, 28, 6, st[1])

    # Three leather straps looping over the top plane and hanging down
    bell_specs = [
        (5, 13),   # left bell: cx=5, dome_top=13
        (16, 14),  # center bell: cx=16, dome_top=14
        (26, 12),  # right bell: cx=26, dome_top=12
    ]
    for cx, ty in bell_specs:
        # Strap wrapping over top of beam (y=2..5)
        put_row(px, cx - 1, 2, [dw[0], dw[0], dw[0]])
        for y in (3, 4):
            put_row(px, cx - 1, y, [dw[0], dw[5], dw[0]])
            put(px, cx + 2, y, cd[3])
        put_row(px, cx - 1, 5, [dw[0], wd[5], dw[0]])
        put(px, cx + 2, 5, cd[3])

        # Strap down front face of beam (y=6..8) with metal rivet
        put_row(px, cx - 1, 6, [dw[0], st[4], dw[0]])
        put(px, cx + 2, 6, cd[1])
        put_row(px, cx - 1, 7, [dw[0], dw[3], dw[0]])
        put(px, cx + 2, 7, cd[1])
        put_row(px, cx - 1, 8, [dw[0], dw[2], dw[0]])

        # Hanging leather strap segment below beam
        for y in range(9, ty - 1):
            shade = dw[4] if y == 9 else dw[3]
            put_row(px, cx - 1, y, [dw[0], shade, dw[0]])

    # Draw the three round-mouthed copper bells with round clappers
    draw_side_bell(px, 5, 13)
    draw_side_bell(px, 26, 12)
    draw_center_bell(px, 16, 14)

    return img


def draw_plough_blade(px, top_map, bot_map, hole_xy, hole_through_color):
    st = PAL["steel"]
    xs = sorted(top_map.keys())
    x_min, x_max = xs[0], xs[-1]

    inside = set()
    for x in xs:
        for y in range(top_map[x], bot_map[x] + 1):
            inside.add((x, y))

    for x, y in inside:
        t = top_map[x]
        b = bot_map[x]
        is_outline = (
            (x - 1, y) not in inside
            or (x + 1, y) not in inside
            or (x, y - 1) not in inside
            or (x, y + 1) not in inside
        )
        if is_outline:
            put(px, x, y, st[0])
            continue

        # Sharp point highlight near left nose
        if x <= x_min + 3:
            put(px, x, y, st[6] if y >= b - 1 else st[5])
            continue

        # 3/4 top forged spine plane (lit top bevel + subtle inner crease)
        if y == t + 1 and x < x_max - 1:
            put(px, x, y, st[5] if x < x_min + 13 else st[4])
            continue
        if y == t + 2 and (b - t) >= 6 and x < x_max - 1:
            put(px, x, y, st[2])
            continue

        # Bright honed bottom cutting edge bevel
        if y == b - 1:
            put(px, x, y, st[6] if x < x_max - 2 else st[5])
            continue
        if y == b - 2 and (b - t) >= 5:
            put(px, x, y, st[5] if x < x_max - 3 else st[4])
            continue

        # Broad curved iron face with diagonal metallic reflection bands
        diag = (x - x_min) * 0.65 + (y - t) * 0.85
        if diag < 6.2:
            c = st[4]
        elif diag < 9.2:
            c = st[5]
        elif diag < 12.8:
            c = st[4]
        elif diag < 16.5:
            c = st[3]
        else:
            c = st[2]
        put(px, x, y, c)

    # Punch crisp square bolt hole with inner wall thickness and L-bevel rim highlight
    hx, hy = hole_xy
    for dx in range(3):
        for dy in range(3):
            if dx == 0 or dy == 0:
                put(px, hx + dx, hy + dy, st[0])
            else:
                put(px, hx + dx, hy + dy, hole_through_color)
    for dx in range(3):
        if (hx + dx, hy + 3) in inside:
            put(px, hx + dx, hy + 3, st[5])
    for dy in range(3):
        if (hx + 3, hy + dy) in inside:
            put(px, hx + 3, hy + dy, st[5])
    if (hx + 3, hy + 3) in inside:
        put(px, hx + 3, hy + 3, st[4])

    return inside


def make_steel_ploughshare_stack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    wd = PAL["wood"]
    st = PAL["steel"]
    pv = PAL["pavement"]
    ap = PAL["asphalt"]
    dk = PAL["ink"][0]

    # Ground contact shadows under post and both leaning blades
    draw.rectangle([19, 23, 30, 24], fill=pv[1])
    draw.rectangle([20, 23, 29, 23], fill=ap[0])

    for x in range(2, 20):
        sy = 21 if x < 7 else 22
        put(px, x, sy, ap[0])
        put(px, x, sy + 1, pv[1])

    for x in range(6, 29):
        if x < 14:
            sy = 29
        elif x <= 20:
            sy = 30
        elif x <= 24:
            sy = 29
        else:
            sy = 28
        put(px, x, sy - 1, ap[0])
        put(px, x, sy, pv[0] if 10 <= x <= 23 else pv[1])
    put(px, 29, 27, pv[1])

    # Short vertical wooden post in 3/4 top-down view (x=20..29, y=2..23)
    draw.rectangle([21, 2, 28, 2], fill=wd[0])
    for y in range(3, 23):
        put(px, 20, y, wd[0])
        put(px, 29, y, wd[0])
    draw.rectangle([21, 23, 28, 23], fill=wd[0])

    # Wooden post 3/4 top end-grain plane (y=3..7, ~27% of post height)
    put_row(px, 21, 3, [wd[6], wd[6], wd[6], wd[6], wd[5], wd[5], wd[5], wd[4]])
    put_row(px, 21, 4, [wd[6], wd[5], wd[4], wd[4], wd[4], wd[4], wd[5], wd[4]])
    put_row(px, 21, 5, [wd[6], wd[4], wd[5], wd[3], wd[3], wd[4], wd[5], wd[4]])
    put_row(px, 21, 6, [wd[6], wd[6], wd[6], wd[5], wd[5], wd[5], wd[4], wd[3]])
    put_row(px, 21, 7, [wd[2], wd[2], wd[2], wd[2], wd[2], wd[2], wd[1], wd[1]])

    # Wooden post front and shaded right shaft faces (y=8..22)
    for y in range(8, 23):
        put(px, 21, y, wd[5])
        put(px, 22, y, wd[4])
        put(px, 23, y, wd[4])
        put(px, 24, y, wd[3])
        put(px, 25, y, wd[3])
        put(px, 26, y, wd[2])
        put(px, 27, y, wd[2] if y < 15 else wd[1])
        put(px, 28, y, wd[1])
    # Vertical wood grain cracks on post
    for y in range(9, 13):
        put(px, 23, y, wd[2])
    for y in range(14, 21):
        put(px, 27, y, wd[1])

    # Blade 1 (rear/left curved triangular iron plough blade leaning against post)
    b1_top = {
        1: 20, 2: 19, 3: 19, 4: 18, 5: 18, 6: 17, 7: 16, 8: 15, 9: 14, 10: 13,
        11: 12, 12: 11, 13: 10, 14: 9, 15: 8, 16: 7, 17: 7, 18: 7, 19: 7, 20: 8,
    }
    b1_bot = {
        1: 20, 2: 21, 3: 21, 4: 21, 5: 21, 6: 21, 7: 22, 8: 22, 9: 22, 10: 22,
        11: 22, 12: 22, 13: 22, 14: 22, 15: 22, 16: 22, 17: 21, 18: 21, 19: 21, 20: 20,
    }
    b1_inside = draw_plough_blade(px, b1_top, b1_bot, (14, 12), dk)

    # Contact shadow of Blade 1 resting against the wooden post
    for y in range(8, 14):
        put(px, 21, y, wd[1])

    # Blade 2 (foreground curved triangular iron plough blade leaning against post)
    b2_top = {
        5: 27, 6: 26, 7: 26, 8: 25, 9: 25, 10: 24, 11: 24, 12: 23, 13: 22,
        14: 21, 15: 20, 16: 19, 17: 18, 18: 17, 19: 16, 20: 15, 21: 14,
        22: 13, 23: 12, 24: 12, 25: 12, 26: 15, 27: 19,
    }
    b2_bot = {
        5: 27, 6: 28, 7: 28, 8: 28, 9: 28, 10: 28, 11: 28, 12: 28, 13: 28,
        14: 29, 15: 29, 16: 29, 17: 29, 18: 29, 19: 29, 20: 29, 21: 28,
        22: 28, 23: 28, 24: 28, 25: 27, 26: 27, 27: 26,
    }

    # Occlusion shadow cast by Blade 2 onto Blade 1 and onto the wooden post face
    for x, ty in b2_top.items():
        for dy in (1, 2):
            sy = ty - dy
            if (x, sy) in b1_inside and px[x, sy] != st[0]:
                put(px, x, sy, st[1])
        if 21 <= x <= 26 and ty - 1 >= 8:
            put(px, x, ty - 1, wd[1])
    for y in range(13, 20):
        put(px, 27, y, wd[1])

    draw_plough_blade(px, b2_top, b2_bot, (20, 17), wd[1])

    return img


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: non-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-copper-cowbells": make_copper_cowbells(),
        "fa-steel-ploughshare-stack": make_steel_ploughshare_stack(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()