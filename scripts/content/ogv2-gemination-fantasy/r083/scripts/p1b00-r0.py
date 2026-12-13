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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in palette"
                )


def draw_thick_wheel(img, wx, wy, st):
    # 7x9 thick iron wheel in 3/4 view: round face (wx..wx+4) + 2px thick tread (wx+5..wx+6)
    hline(img, wx + 1, wx + 5, wy, st[0])
    hline(img, wx + 1, wx + 5, wy + 8, st[0])
    for y in range(wy + 1, wy + 8):
        hline(img, wx, wx + 6, y, st[0])

    # Wheel round side face (wx+1..wx+3, wy+1..wy+7)
    for y in range(wy + 2, wy + 7):
        hline(img, wx + 1, wx + 3, y, st[2])
    hline(img, wx + 1, wx + 3, wy + 1, st[3])
    hline(img, wx + 1, wx + 3, wy + 7, st[1])
    vline(img, wx + 1, wy + 2, wy + 5, st[4])
    put(img, wx + 2, wy + 1, st[4])

    # Inner recessed disk & bright axle hub
    rect(img, wx + 2, wy + 3, wx + 3, wy + 5, st[1])
    put(img, wx + 2, wy + 4, st[5])
    put(img, wx + 3, wy + 4, st[3])

    # Thick outer iron tread (wx+4..wx+5)
    vline(img, wx + 4, wy + 2, wy + 6, st[0])
    vline(img, wx + 5, wy + 1, wy + 7, st[2])
    put(img, wx + 5, wy + 1, st[3])
    put(img, wx + 5, wy + 3, st[1])
    put(img, wx + 5, wy + 5, st[1])
    put(img, wx + 5, wy + 7, st[1])


def draw_tea_trolley():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    st = RAMPS["steel"]
    cp = RAMPS["orange"]
    kr = RAMPS["kuro"]
    sh = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow
    hline(img, 14, 41, 27, sh[1])
    hline(img, 13, 42, 28, sh[1])
    hline(img, 15, 40, 29, sh[1])
    hline(img, 16, 39, 27, sh[0])
    hline(img, 15, 40, 28, sh[0])
    hline(img, 18, 25, 29, sh[0])
    hline(img, 30, 37, 29, sh[0])

    # 2. Rear support caster shadows & undercarriage axle bar beneath cutaway
    rect(img, 13, 20, 16, 24, st[0])
    vline(img, 14, 21, 23, st[1])
    rect(img, 39, 20, 42, 24, st[0])
    vline(img, 40, 21, 23, st[1])

    rect(img, 23, 19, 32, 24, st[0])
    hline(img, 24, 31, 22, st[2])
    hline(img, 24, 31, 23, st[1])

    # 3. Two thick wheels beneath the cutaway front
    draw_thick_wheel(img, 18, 20, st)
    draw_thick_wheel(img, 30, 20, st)

    # 4. Square push handle extending from left angled facet (x=2..11, y=6..13)
    # Back arm (y=6..8)
    hline(img, 3, 12, 6, st[0])
    hline(img, 3, 12, 7, st[4])
    hline(img, 4, 8, 7, st[5])
    hline(img, 4, 11, 8, st[0])
    # Front arm (y=11..13)
    hline(img, 3, 10, 11, st[0])
    hline(img, 2, 10, 12, st[4])
    hline(img, 3, 7, 12, st[5])
    hline(img, 2, 10, 13, st[0])
    # Outer grip bar connecting the square loop (x=2..4, y=6..13)
    vline(img, 2, 7, 12, st[0])
    vline(img, 3, 7, 12, st[5])
    put(img, 3, 11, st[4])
    vline(img, 4, 8, 11, st[0])

    # 5. Hexagonal trolley top & vertical faces geometry (x=10..45)
    y_back = {}
    y_front = {}
    for x in range(10, 46):
        if 18 <= x <= 37:
            k = 0
        elif x < 18:
            k = 18 - x
        else:
            k = x - 37
        d = (k + 1) // 2  # 0..4 clean 2:1 pixel steps
        y_back[x] = 4 + d
        y_front[x] = 14 - d

    # Cutaway bottom curve for front & side panels
    y_bot = {}
    for x in range(10, 46):
        if x <= 18 or x >= 37:
            y_bot[x] = y_front[x] + 9
        elif x in (19, 36):
            y_bot[x] = 23
        elif x in (20, 35):
            y_bot[x] = 22
        elif x in (21, 34):
            y_bot[x] = 20
        elif x in (22, 33):
            y_bot[x] = 19
        else:
            y_bot[x] = 18

    # Draw vertical faces (x=10..45)
    for x in range(10, 46):
        yt = y_front[x]
        yb = y_bot[x]
        if x == 10 or x == 45:
            vline(img, x, y_back[x], yb, st[0])
            continue

        if x < 18:
            # Front-left angled iron face (catching top-left light)
            for y in range(yt + 1, yb):
                col = st[3] if y < yb - 2 else st[2]
                if y == yt + 1:
                    col = st[4]
                put(img, x, y, col)
            put(img, x, yb, st[0])
        elif x == 18:
            # Front-left vertical corner seam
            vline(img, x, yt + 1, yb - 1, st[1])
            put(img, x, yt + 1, st[3])
            put(img, x, yb, st[0])
        elif x < 37:
            # Cutaway front apron face
            for y in range(yt + 1, yb):
                col = st[2] if x < 30 else st[1]
                if y == yt + 1 and x < 28:
                    col = st[3]
                put(img, x, y, col)
            put(img, x, yb, st[0])
        elif x == 37:
            # Front-right vertical corner seam
            vline(img, x, yt + 1, yb - 1, st[0])
            put(img, x, yb, st[0])
        else:
            # Front-right angled iron face (in shadow)
            for y in range(yt + 1, yb):
                col = st[1] if y > yt + 2 else st[2]
                put(img, x, y, col)
            put(img, x, yb, st[0])

    # Rivet details on front and angled panels
    for rx, ry, rcol in [
        (13, 14, st[4]),
        (16, 16, st[4]),
        (20, 16, st[4]),
        (25, 16, st[3]),
        (30, 16, st[3]),
        (35, 16, st[3]),
        (39, 16, st[2]),
        (42, 14, st[2]),
    ]:
        put(img, rx, ry, rcol)

    # 6. Hexagonal 3/4 top plane & rim (y=4..14)
    for x in range(11, 45):
        ybk = y_back[x]
        yfr = y_front[x]
        for y in range(ybk + 1, yfr):
            if x < 26:
                col = st[4]
            elif x < 36:
                col = st[3]
            else:
                col = st[2]
            put(img, x, y, col)
        put(img, x, ybk, st[0])
        # Front bevel ridge between top plane and vertical faces
        if x < 18:
            put(img, x, yfr, st[5])
        elif x <= 36:
            put(img, x, yfr, st[5] if x < 28 else st[4])
        else:
            put(img, x, yfr, st[3])
        if x < 26:
            put(img, x, ybk + 1, st[5])

    # Re-affirm push-handle attachment rivets on left side
    put(img, 11, 7, st[4])
    put(img, 10, 12, st[4])

    # 7. Deep hexagonal top recess (x=14..41)
    for x in range(14, 42):
        if 20 <= x <= 35:
            ik = 0
        elif x < 20:
            ik = 20 - x
        else:
            ik = x - 35
        idrop = (ik + 1) // 2  # 0..3
        in_top = 6 + idrop
        in_bot = 12 - idrop

        if x in (14, 41):
            vline(img, x, in_top, in_bot, st[0])
            continue

        put(img, x, in_top, st[0])
        # Visible deep inner back wall (3px tall inside recess)
        for y in range(in_top + 1, in_bot + 1):
            wall_dy = y - in_top
            if wall_dy <= 2:
                # Inner vertical rim wall shaded top-left to right
                col = st[2] if x < 26 else st[1]
            else:
                # Deep dark recess floor
                col = st[0] if x > 24 else sh[1]
            put(img, x, y, col)
        # Bright catchlight on front inner lip of recess
        if in_bot + 1 < y_front[x]:
            put(img, x, in_bot + 1, st[5] if x < 33 else st[4])

    # 8. Plump copper kettle nested inside the deep top recess (x=21..37, y=1..12)
    # Gooseneck copper spout on right (x=33..37, y=5..10)
    put(img, 36, 5, cp[0])
    put(img, 37, 5, cp[0])
    put(img, 35, 6, cp[0])
    put(img, 36, 6, cp[4])
    put(img, 37, 6, cp[0])
    put(img, 34, 7, cp[0])
    put(img, 35, 7, cp[4])
    put(img, 36, 7, cp[2])
    put(img, 37, 7, cp[0])
    put(img, 33, 8, cp[0])
    put(img, 34, 8, cp[3])
    put(img, 35, 8, cp[1])
    put(img, 36, 8, cp[0])
    put(img, 33, 9, cp[3])
    put(img, 34, 9, cp[1])
    put(img, 35, 9, cp[0])
    put(img, 33, 10, cp[1])
    put(img, 34, 10, cp[0])

    # Kettle copper body (x=22..33, y=6..12; bottom clipped cleanly by recess floor at y=12)
    hline(img, 24, 31, 5, cp[0])
    for y, span in [
        (6, (23, 32)),
        (7, (22, 33)),
        (8, (21, 33)),
        (9, (21, 33)),
        (10, (21, 33)),
        (11, (22, 32)),
        (12, (23, 31)),
    ]:
        x0, x1 = span
        put(img, x0, y, cp[0])
        put(img, x1, y, cp[0])
        for x in range(x0 + 1, x1):
            if x <= 24:
                col = cp[3] if y > 9 else cp[4]
            elif x <= 27:
                col = cp[4] if y < 10 else cp[3]
            elif x <= 30:
                col = cp[3] if y < 9 else cp[2]
            else:
                col = cp[1]
            if y == 12:
                col = cp[1] if x > 26 else cp[2]
            put(img, x, y, col)

    # Specular copper sheen on upper-left belly
    put(img, 24, 7, cp[5])
    put(img, 25, 7, cp[5])
    put(img, 23, 8, cp[5])
    put(img, 24, 8, cp[5])

    # Kettle inset lid & knob (x=24..31, y=4..6)
    hline(img, 25, 30, 5, cp[0])
    hline(img, 25, 30, 6, cp[4])
    put(img, 29, 6, cp[3])
    put(img, 30, 6, cp[2])
    hline(img, 24, 31, 7, cp[1])
    put(img, 25, 7, cp[2])
    # Lid knob
    hline(img, 27, 28, 4, cp[0])
    put(img, 27, 5, cp[5])
    put(img, 28, 5, cp[3])

    # Arched forged iron kettle handle (x=23..31, y=1..5)
    hline(img, 25, 29, 1, kr[0])
    hline(img, 25, 29, 2, kr[4])
    put(img, 28, 2, kr[3])
    put(img, 29, 2, kr[2])
    hline(img, 25, 29, 3, kr[0])
    put(img, 24, 2, kr[0])
    put(img, 24, 3, kr[3])
    put(img, 24, 4, kr[2])
    put(img, 23, 3, kr[0])
    put(img, 23, 4, kr[0])
    put(img, 23, 5, kr[0])
    put(img, 30, 2, kr[0])
    put(img, 30, 3, kr[2])
    put(img, 30, 4, kr[1])
    put(img, 31, 3, kr[0])
    put(img, 31, 4, kr[0])
    put(img, 31, 5, kr[0])

    return img


def draw_anvil_sofa():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    st = RAMPS["steel"]
    ox = RAMPS["maple"]
    kr = RAMPS["kuro"]
    sh = RAMPS["asphalt"]

    # 1. Ground contact shadow (opaque pixels only)
    hline(img, 7, 40, 27, sh[1])
    hline(img, 6, 41, 28, sh[1])
    hline(img, 7, 40, 29, sh[1])
    hline(img, 8, 39, 27, sh[0])
    hline(img, 7, 40, 28, sh[0])
    hline(img, 7, 13, 29, sh[0])
    hline(img, 34, 40, 29, sh[0])

    # 2. Single anvil-shaped forged iron back extending past both cushions (x=1..46)
    # Left overhanging anvil horn (x=1..7), center table (x=8..39), right overhanging anvil heel (x=40..46)
    top_y0 = {}
    top_y1 = {}
    bot_y = {}
    for x in range(1, 47):
        if x == 1:
            top_y0[x], top_y1[x], bot_y[x] = 6, 7, 8
        elif x in (2, 3):
            top_y0[x], top_y1[x], bot_y[x] = 5, 8, 10
        elif x in (4, 5):
            top_y0[x], top_y1[x], bot_y[x] = 5, 8, 12
        elif x in (6, 7):
            top_y0[x], top_y1[x], bot_y[x] = 4, 9, 14
        elif 8 <= x <= 39:
            top_y0[x], top_y1[x], bot_y[x] = 4, 9, 16
        elif x in (40, 41):
            top_y0[x], top_y1[x], bot_y[x] = 4, 9, 14
        elif x in (42, 43):
            top_y0[x], top_y1[x], bot_y[x] = 4, 9, 11
        elif x == 44:
            top_y0[x], top_y1[x], bot_y[x] = 4, 9, 10
        else:  # x in (45, 46): squared anvil heel overhang
            top_y0[x], top_y1[x], bot_y[x] = 5, 8, 10

    for x in range(1, 47):
        y0 = top_y0[x]
        y1 = top_y1[x]
        yb = bot_y[x]
        if x in (1, 46):
            vline(img, x, y0, yb, st[0])
            continue

        # Top plane of anvil back
        put(img, x, y0, st[0])
        for y in range(y0 + 1, y1):
            if x < 14:
                col = st[4]
            elif x < 33:
                col = st[4] if y < y1 - 1 else st[3]
            else:
                col = st[3]
            if y == y0 + 1 and 7 <= x <= 28:
                col = st[5]
            put(img, x, y, col)

        # Crisp front-top anvil table ridge highlight
        if x < 32:
            put(img, x, y1, st[5] if x >= 4 else st[4])
        else:
            put(img, x, y1, st[4] if x < 42 else st[3])

        # Vertical front face & swept anvil horn/heel undercuts
        for y in range(y1 + 1, yb):
            if x < 8:
                col = st[2] if y < yb - 1 else st[1]
            elif x <= 39:
                col = st[2] if x < 28 else st[1]
                if y >= 12:
                    col = st[1]
            else:
                col = st[1]
            put(img, x, y, col)
        put(img, x, yb, st[0])

    # Specular glint on top-left anvil table & horn shoulder
    hline(img, 7, 13, 9, st[6])
    # Anvil hardy hole & pritchel hole on the overhanging right heel
    rect(img, 41, 6, 42, 7, st[0])
    put(img, 42, 7, st[2])
    put(img, 44, 6, st[0])
    # Forged waist vertical outline steps on horn & heel throats
    vline(img, 7, 14, 16, st[0])
    vline(img, 40, 12, 15, st[0])

    # 3. Low sofa oxblood deck / base rail (x=7..40, y=22..24)
    rect(img, 7, 22, 40, 24, ox[0])
    hline(img, 8, 23, 23, ox[2])
    hline(img, 24, 39, 23, ox[1])

    # 4. Broad square feet under the front corners (x=7..13 and x=34..40, y=24..28)
    # Left broad square foot
    rect(img, 7, 24, 13, 28, kr[0])
    rect(img, 8, 25, 11, 27, kr[3])
    hline(img, 8, 10, 25, kr[4])
    vline(img, 12, 25, 27, kr[1])

    # Right broad square foot
    rect(img, 34, 24, 40, 28, kr[0])
    rect(img, 35, 25, 38, 27, kr[2])
    hline(img, 35, 37, 25, kr[3])
    vline(img, 39, 25, 27, kr[1])

    # 5. Two low oxblood leather cushions (left: x=7..23, right: x=24..40, y=12..22)
    for cx0, cx1, is_left in [(7, 23, True), (24, 40, False)]:
        # Outer cushion silhouette with slightly rounded outer corners
        hline(img, cx0 + 1, cx1 - 1, 12, ox[0])
        hline(img, cx0 + 1, cx1 - 1, 22, ox[0])
        vline(img, cx0, 13, 21, ox[0])
        vline(img, cx1, 13, 21, ox[0])

        # 3/4 Top plane of cushion (y=13..18)
        for y in range(13, 19):
            for x in range(cx0 + 1, cx1):
                if y == 13:
                    # Cast shadow from iron anvil back
                    col = ox[1]
                elif y == 14:
                    col = ox[3] if x < cx1 - 2 else ox[2]
                elif y in (15, 16, 17):
                    if is_left:
                        col = ox[4] if x < cx0 + 11 else ox[3]
                    else:
                        col = ox[4] if x < cx0 + 8 else ox[3]
                    if x == cx1 - 1:
                        col = ox[2]
                else:  # y == 18: rolled front top leather edge
                    col = ox[4] if x < cx1 - 2 else ox[3]
                put(img, x, y, col)

        # Specular oxblood leather highlight along rolled front edge
        if is_left:
            hline(img, cx0 + 3, cx0 + 11, 18, ox[5])
            hline(img, cx0 + 2, cx0 + 7, 14, ox[4])
        else:
            hline(img, cx0 + 2, cx0 + 9, 18, ox[5])

        # Tufted leather button dimples on top plane
        for tx in (cx0 + 5, cx0 + 11):
            put(img, tx, 15, ox[1])
            put(img, tx + 1, 15, ox[2])
            put(img, tx, 16, ox[4])

        # Front vertical cushion face (y=19..21)
        for y in range(19, 22):
            for x in range(cx0 + 1, cx1):
                if y == 19:
                    col = ox[3] if (is_left and x < cx0 + 9) else ox[2]
                elif y == 20:
                    col = ox[2] if x < cx1 - 3 else ox[1]
                else:
                    col = ox[1]
                put(img, x, y, col)

        # Subtle vertical leather pleat shadows under tufts
        for tx in (cx0 + 5, cx0 + 11):
            put(img, tx, 19, ox[1])
            put(img, tx + 1, 19, ox[3])

    return img


def draw_cream_bowl_stack(img, x0, x1, y_rim, y_bot, count, cr):
    # Draws a stack of 1-3 nested cream ceramic bowls in 3/4 view
    w = x1 - x0 + 1
    # Lower body & nested bowl bands
    for y in range(y_rim + 2, y_bot + 1):
        inset = 1 if y == y_bot else 0
        lx = x0 + inset
        rx = x1 - inset
        put(img, lx, y, cr[0])
        put(img, rx, y, cr[0])
        for x in range(lx + 1, rx):
            rel = (x - x0) / max(1, w - 1)
            if rel < 0.35:
                col = cr[5]
            elif rel < 0.65:
                col = cr[4]
            else:
                col = cr[2]
            if y == y_bot:
                col = cr[0] if rel > 0.5 else cr[1]
            put(img, x, y, col)

    # Nested bowl rim horizontal divisions
    if count >= 2 and y_rim + 3 < y_bot - 1:
        ry1 = y_rim + 3
        hline(img, x0 + 1, x1 - 1, ry1, cr[1])
        hline(img, x0 + 1, x1 - 2, ry1 + 1, cr[6])
        put(img, x1 - 1, ry1 + 1, cr[3])
    if count >= 3 and y_rim + 5 < y_bot:
        ry2 = y_rim + 5
        hline(img, x0 + 1, x1 - 1, ry2, cr[1])
        hline(img, x0 + 1, x1 - 2, ry2 + 1, cr[5])

    # Top bowl 3/4 elliptical open mouth (y_rim .. y_rim+1)
    hline(img, x0 + 1, x1 - 1, y_rim, cr[1])
    for x in range(x0 + 1, x1):
        put(img, x, y_rim, cr[3] if x < x0 + 3 else cr[2])
    put(img, x0, y_rim + 1, cr[0])
    put(img, x1, y_rim + 1, cr[0])
    # Dark concave bowl hollow
    for x in range(x0 + 1, x1):
        put(img, x, y_rim + 1, cr[1] if x > x0 + 2 else cr[2])
    # Front elliptical cream lip catching top-left light
    hline(img, x0 + 1, x1 - 1, y_rim + 2, cr[5])
    hline(img, x0 + 1, x0 + max(2, w // 2), y_rim + 2, cr[6])
    put(img, x1 - 1, y_rim + 2, cr[3])


def draw_concertina_cabinet():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    kr = RAMPS["kuro"]
    cp = RAMPS["orange"]
    cr = RAMPS["cream"]
    dw = RAMPS["darkwood"]
    sh = RAMPS["asphalt"]
    ink = RAMPS["ink"]

    # 1. Soft opaque contact shadow on ground (y=42..45)
    hline(img, 4, 27, 43, sh[1])
    hline(img, 3, 28, 44, sh[1])
    hline(img, 4, 27, 45, sh[1])
    hline(img, 5, 26, 43, ink[0])
    hline(img, 4, 27, 44, ink[0])
    hline(img, 4, 9, 45, sh[0])
    hline(img, 22, 27, 45, sh[0])

    # 2. Heavy black block feet (x=4..9 and x=22..27, y=39..44)
    # Left block foot
    rect(img, 4, 39, 9, 44, kr[0])
    rect(img, 5, 40, 7, 43, kr[3])
    hline(img, 5, 7, 40, kr[4])
    vline(img, 8, 40, 43, kr[1])

    # Right block foot
    rect(img, 22, 39, 27, 44, kr[0])
    rect(img, 23, 40, 25, 43, kr[2])
    hline(img, 23, 24, 40, kr[3])
    vline(img, 26, 40, 43, kr[1])

    # 3. Squat black cupboard body (x=4..27, y=5..39)
    # Deep 3/4 top plane (y=5..16 -> 12px deep = 31% of 39px cabinet height)
    rect(img, 4, 5, 27, 16, kr[0])
    for y in range(6, 16):
        for x in range(5, 27):
            if x + y < 27:
                col = kr[4]
            elif x < 21:
                col = kr[3]
            else:
                col = kr[2]
            put(img, x, y, col)

    # Top-left rim highlight & recessed wood panel groove on top plane
    hline(img, 5, 20, 6, kr[5])
    vline(img, 5, 6, 14, kr[5])
    hline(img, 7, 24, 8, kr[2])
    vline(img, 7, 8, 13, kr[2])
    hline(img, 8, 24, 13, kr[4])
    vline(img, 24, 9, 13, kr[4])

    # Bright front-top bevel edge separating top plane from front face
    hline(img, 5, 18, 16, kr[5])
    hline(img, 19, 26, 16, kr[4])

    # Upper cornice / header rail (y=17..18)
    rect(img, 4, 17, 27, 18, kr[0])
    hline(img, 5, 18, 17, kr[2])
    hline(img, 19, 26, 17, kr[1])

    # Cupboard side stiles & lower solid black base (y=19..39)
    rect(img, 4, 19, 27, 39, kr[0])
    # Lower black base apron / drawer panel (y=33..39)
    for y in range(33, 39):
        for x in range(5, 27):
            col = kr[2] if x < 19 else kr[1]
            if y == 33 and x < 21:
                col = kr[3]
            put(img, x, y, col)
    # Recessed lower molding groove & small copper pull accent
    hline(img, 7, 24, 35, kr[0])
    vline(img, 7, 35, 37, kr[0])
    hline(img, 8, 24, 37, kr[3])
    put(img, 15, 36, cp[4])
    put(img, 16, 36, cp[2])

    # 4. Open interior recess & broad shelf of cream bowls (x=7..24, y=19..32)
    rect(img, 7, 19, 24, 32, kr[0])
    rect(img, 7, 20, 24, 28, dw[0])
    rect(img, 8, 21, 21, 28, dw[1])

    # Broad horizontal shelf plank (x=7..24, y=29..30) with dark recess gap beneath (y=31..32)
    hline(img, 7, 19, 29, kr[4])
    hline(img, 20, 24, 29, kr[3])
    hline(img, 7, 18, 30, kr[2])
    hline(img, 19, 24, 30, kr[1])
    rect(img, 7, 31, 24, 32, kr[0])

    # Three stacks of cream ceramic bowls across the broad shelf (x=8..23, y=20..28)
    draw_cream_bowl_stack(img, 8, 12, 22, 28, 2, cr)
    draw_cream_bowl_stack(img, 13, 18, 20, 28, 3, cr)
    draw_cream_bowl_stack(img, 19, 23, 23, 28, 1, cr)

    # 5. Two pleated copper shutters folded outward (left: x=1..7, right: x=24..30)
    # Left accordion shutter: 3 angled vertical pleats with zig-zag 3/4 top & bottom edges
    vline(img, 1, 19, 33, cp[0])

    # Left Pleat 1: outer outward-angled lit copper wing (x=2..3)
    put(img, 2, 18, cp[0])
    put(img, 2, 19, cp[5])
    vline(img, 2, 20, 31, cp[4])
    put(img, 2, 32, cp[3])
    put(img, 2, 33, cp[0])

    put(img, 3, 18, cp[0])
    put(img, 3, 19, cp[5])
    vline(img, 3, 20, 30, cp[3])
    put(img, 3, 31, cp[2])
    put(img, 3, 32, cp[0])

    # Left Pleat 2: inward-angled shaded copper fold (x=4)
    put(img, 4, 18, cp[0])
    vline(img, 4, 19, 31, cp[1])
    put(img, 4, 32, cp[0])

    # Left Pleat 3: second forward-projecting copper ridge (x=5..6)
    put(img, 5, 19, cp[0])
    put(img, 5, 20, cp[5])
    vline(img, 5, 21, 32, cp[4])
    put(img, 5, 33, cp[3])
    put(img, 5, 34, cp[0])

    put(img, 6, 19, cp[0])
    vline(img, 6, 20, 32, cp[2])
    put(img, 6, 33, cp[0])

    # Left inner hinge stile (x=7)
    vline(img, 7, 19, 32, cp[0])
    vline(img, 7, 21, 29, cp[1])
    put(img, 7, 22, cp[0])
    put(img, 7, 27, cp[0])

    # Right accordion shutter: mirrored pleats folded outward (x=24..30), lit from top-left
    vline(img, 24, 19, 32, cp[0])
    vline(img, 24, 21, 29, cp[1])
    put(img, 24, 22, cp[0])
    put(img, 24, 27, cp[0])

    # Right Pleat 1: forward-projecting facet catching top-left light (x=25..26)
    put(img, 25, 19, cp[0])
    put(img, 25, 20, cp[4])
    vline(img, 25, 21, 32, cp[3])
    put(img, 25, 33, cp[0])

    put(img, 26, 19, cp[0])
    put(img, 26, 20, cp[5])
    vline(img, 26, 21, 32, cp[4])
    put(img, 26, 33, cp[2])
    put(img, 26, 34, cp[0])

    # Right Pleat 2: shaded right-facing return fold (x=27)
    put(img, 27, 18, cp[0])
    vline(img, 27, 19, 31, cp[1])
    put(img, 27, 32, cp[0])

    # Right Pleat 3: outermost wing folding outward to x=30 (x=28..30)
    put(img, 28, 18, cp[0])
    put(img, 28, 19, cp[4])
    vline(img, 28, 20, 31, cp[3])
    put(img, 28, 32, cp[0])

    put(img, 29, 18, cp[0])
    put(img, 29, 19, cp[3])
    vline(img, 29, 20, 31, cp[2])
    put(img, 29, 32, cp[1])
    put(img, 29, 33, cp[0])

    vline(img, 30, 19, 33, cp[0])

    # Subtle horizontal copper louver / rib texture across both pleated shutters
    for sy in (24, 29):
        put(img, 2, sy, cp[3])
        put(img, 3, sy, cp[2])
        put(img, 5, sy + 1, cp[3])
        put(img, 25, sy + 1, cp[2])
        put(img, 26, sy + 1, cp[3])
        put(img, 28, sy, cp[2])
        put(img, 29, sy, cp[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-hexagonal-iron-tea-trolley", (48, 32), draw_tea_trolley()),
        ("fa-anvil-back-sofa", (48, 32), draw_anvil_sofa()),
        ("fa-copper-concertina-cabinet", (32, 48), draw_concertina_cabinet()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()