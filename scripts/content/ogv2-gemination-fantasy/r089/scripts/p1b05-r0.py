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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def apply_outlined_layer(img, interior, outline_color, skip_outline_fn=None):
    for (x, y) in interior:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in interior:
                if skip_outline_fn is None or not skip_outline_fn(nx, ny):
                    put_px(img, nx, ny, outline_color)
    for (x, y), col in interior.items():
        put_px(img, x, y, col)


def draw_contact_shadow(img, ellipses):
    outer_col = PAL["pavement"][0]
    inner_col = PAL["asphalt"][0]
    w, h = img.size
    for y in range(h):
        for x in range(w):
            min_d = 999.0
            for cx, cy, rx, ry in ellipses:
                d = math.hypot((x - cx) / rx, (y - cy) / ry)
                if d < min_d:
                    min_d = d
            if min_d <= 0.68:
                put_px(img, x, y, inner_col)
            elif min_d <= 1.0:
                put_px(img, x, y, outer_col)


def draw_wooden_wheel_11(img, cx, cy, far=False):
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    hi = wood[5] if far else cedar[5]
    mid_hi = wood[4] if far else wood[6]
    mid = wood[3] if far else wood[4]
    lo = wood[2] if far else wood[3]
    deep = wood[1] if far else wood[2]
    hub_pin = cedar[4] if far else cedar[6]

    for dy in range(-5, 6):
        for dx in range(-5, 6):
            ax, ay = abs(dx), abs(dy)
            x, y = cx + dx, cy + dy
            if (ax == 5 and ay <= 2) or (ay == 5 and ax <= 2) or (ax == 4 and ay == 3) or (ax == 3 and ay == 4):
                put_px(img, x, y, wood[0])
            elif (ax == 4 and ay <= 2) or (ay == 4 and ax <= 2) or (ax == 3 and ay == 3):
                lit = (-dx - dy)
                if lit >= 4:
                    put_px(img, x, y, hi)
                elif lit >= 1:
                    put_px(img, x, y, mid_hi)
                elif lit >= -2:
                    put_px(img, x, y, mid)
                else:
                    put_px(img, x, y, lo)
            elif ax == 2 and ay == 2:
                if far:
                    put_px(img, x, y, wood[1])
                continue
            elif (ax == 3 and ay == 2) or (ax == 2 and ay == 3) or (ax == 1 and ay == 2) or (ax == 2 and ay == 1):
                put_px(img, x, y, wood[0])
            elif (ax == 3 and ay == 1) or (ax == 1 and ay == 3):
                put_px(img, x, y, wood[0])
            elif dx == 0 and ay in (2, 3):
                put_px(img, x, y, mid_hi if dy < 0 else lo)
            elif dy == 0 and ax in (2, 3):
                put_px(img, x, y, mid_hi if dx < 0 else lo)
            elif ax <= 1 and ay <= 1:
                if dx == 0 and dy == 0:
                    put_px(img, x, y, hub_pin)
                elif dx + dy < 0:
                    put_px(img, x, y, mid_hi)
                elif dx + dy == 0:
                    put_px(img, x, y, mid)
                else:
                    put_px(img, x, y, deep)


def make_bluebell_handcart():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    navy = PAL["navy"]
    coolwhite = PAL["coolwhite"]
    foliage = PAL["foliage"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]

    # Soft opaque ground contact shadows under wheels and resting stalk
    draw_contact_shadow(
        img,
        [
            (19.0, 27.5, 6.8, 1.9),
            (4.0, 26.6, 2.8, 1.3),
        ],
    )

    # Far wooden wheel peeking behind upper scalloped cart bed
    draw_wooden_wheel_11(img, 20, 6, far=True)

    # Bluebell cup exterior (upturned mouth at top, curving into narrow base at left)
    bell_ext = {}
    lobe_xs = (13.0, 17.5, 22.0, 26.5)
    for y in range(10, 23):
        t = (y - 10.0) / 12.0
        x_left = 11.2 - 1.4 * math.sin(t * math.pi * 0.75) + 3.2 * (t ** 2.4)
        x_right = 28.0 - 0.8 * t - 3.6 * (t ** 2.1)
        if y == 22:
            x_left, x_right = 14.5, 22.5
        for x in range(int(math.ceil(x_left)), int(math.floor(x_right)) + 1):
            nx = (x - 19.5) / 9.0
            ny = (y - 13.5) / 9.0
            light = -0.58 * nx - 0.55 * ny + 0.35

            # Curved petal ribs converging toward left flower base (10, 17)
            u = (22.0 - y) / 11.0
            rib_boost = 0.0
            for lx in lobe_xs:
                rx_curve = 10.5 + (lx - 10.5) * (u ** 0.75)
                dist_rib = abs(x - rx_curve)
                if dist_rib < 0.55:
                    rib_boost = 0.16
                elif abs(x - (rx_curve + 2.1)) < 0.45:
                    rib_boost = -0.14

            val = light + rib_boost
            if val > 0.55:
                col = blue[4]
            elif val > 0.24:
                col = blue[3]
            elif val > -0.05:
                col = blue[2]
            elif val > -0.28:
                col = blue[1]
            else:
                col = navy[2]
            bell_ext[(x, y)] = col

    apply_outlined_layer(img, bell_ext, blue[0])

    # Open scalloped mouth forming the top-plane cart bed
    mouth_layer = {}
    for x in range(11, 29):
        # 4 scalloped lobes across the width
        wave = 0.95 * math.cos((x - 13.0) * (2.0 * math.pi / 4.5))
        dx_norm = (x - 19.5) / 9.2
        arch = 3.2 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
        y_back = int(round(9.8 - arch - 0.65 * wave))
        y_front = int(round(10.6 + 0.92 * arch + 0.85 * wave))

        for y in range(y_back, y_front + 1):
            # Back scalloped petal rim
            if y <= y_back + 1:
                if x < 21 and y == y_back:
                    mouth_layer[(x, y)] = blue[5]
                elif x < 25:
                    mouth_layer[(x, y)] = blue[4]
                else:
                    mouth_layer[(x, y)] = blue[3]
            # Front scalloped overhanging petal lip
            elif y >= y_front - 1:
                if y == y_front - 1:
                    if wave > 0.3 and x < 23:
                        mouth_layer[(x, y)] = coolwhite[4] if x < 16 else blue[5]
                    else:
                        mouth_layer[(x, y)] = blue[4] if x < 25 else blue[3]
                else:
                    mouth_layer[(x, y)] = blue[3] if wave > 0 else blue[2]
            # Deep hollow cart-bed flower interior
            else:
                in_light = (x - 18.0) * 0.08 + (y - 9.5) * 0.12
                if x <= 14:
                    mouth_layer[(x, y)] = navy[1]
                elif in_light < -0.15:
                    mouth_layer[(x, y)] = navy[2]
                elif in_light < 0.22:
                    mouth_layer[(x, y)] = blue[1]
                else:
                    mouth_layer[(x, y)] = blue[2]

    # Outline back/sides of scalloped mouth and crisp shadow crease under front lip
    for (x, y) in mouth_layer:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in mouth_layer:
                if dy == 1 and (nx, ny) in bell_ext:
                    put_px(img, nx, ny, blue[0] if nx >= 18 else navy[1])
                else:
                    put_px(img, nx, ny, blue[0])
    for (x, y), col in mouth_layer.items():
        put_px(img, x, y, col)

    # Delicate golden flower stamen filaments inside the bell basin
    put_px(img, 14, 11, yellow[3])
    put_px(img, 15, 11, yellow[4])
    put_px(img, 16, 10, yellow[5])
    put_px(img, 16, 12, yellow[4])
    put_px(img, 17, 12, yellow[5])

    # Wooden axle cradle / frame strut supporting the bell bed
    cradle = {}
    for x in range(11, 24):
        cradle[(x, 21)] = wood[4] if x < 17 else wood[3]
        cradle[(x, 22)] = wood[2] if x < 18 else wood[1]
    cradle[(10, 20)] = wood[4]
    cradle[(11, 20)] = wood[5]
    apply_outlined_layer(img, cradle, wood[0])

    # Green sepal calyx clasping left base of bluebell + bent green stalk resting forward
    green_parts = {}
    # Calyx cup and 3 pointed sepal fingers gripping the bluebell base
    for y in range(14, 20):
        for x in range(9, 13):
            if (x == 9 and y in (14, 19)):
                continue
            green_parts[(x, y)] = foliage[5] if y <= 16 else foliage[3]
    # Pointed sepal tips extending onto bluebell
    green_parts[(13, 14)] = foliage[5]
    green_parts[(14, 14)] = foliage[6]
    green_parts[(13, 16)] = foliage[4]
    green_parts[(14, 16)] = foliage[5]
    green_parts[(15, 17)] = foliage[4]
    green_parts[(13, 19)] = foliage[3]

    # Bent green stalk arching forward-left and curving down to rest on the ground
    stalk_pts = [
        (8, 16, foliage[5]), (8, 17, foliage[4]),
        (7, 16, foliage[6]), (7, 17, foliage[4]),
        (6, 17, foliage[5]), (6, 18, foliage[3]),
        (5, 18, foliage[5]), (5, 19, foliage[3]),
        (4, 19, foliage[5]), (4, 20, foliage[4]),
        (3, 20, foliage[5]), (4, 21, foliage[3]),
        (3, 21, foliage[5]), (3, 22, foliage[4]),
        (3, 23, foliage[4]), (4, 23, foliage[3]),
        (3, 24, foliage[4]), (4, 24, foliage[3]),
        (3, 25, foliage[5]), (4, 25, foliage[3]),
        (2, 25, foliage[5]), (2, 26, foliage[4]),
        (3, 26, foliage[3]), (4, 26, foliage[2]),
        # Small leaf bract at upper bend
        (5, 15, foliage[6]), (6, 15, foliage[5]), (4, 15, foliage[5]),
    ]
    for sx, sy, scol in stalk_pts:
        green_parts[(sx, sy)] = scol

    apply_outlined_layer(img, green_parts, foliage[0])

    # Near wooden wheel with open spoke windows in front of the cart bed
    draw_wooden_wheel_11(img, 19, 22, far=False)

    return img


def make_lady_slipper_sofa():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    foliage = PAL["foliage"]
    pink = PAL["pink"]
    kinari = PAL["kinari"]
    yellow = PAL["yellow"]

    # Opaque ground contact shadow under the two broad leaves and blossom pouch
    draw_contact_shadow(
        img,
        [
            (13.5, 28.5, 10.5, 1.8),
            (33.5, 28.5, 10.5, 1.8),
            (23.5, 28.2, 9.5, 2.1),
        ],
    )

    # Two broad veined orchid leaves forming the base (left and right)
    left_leaf = {}
    for x in range(3, 24):
        t = (x - 3.0) / 20.0
        ym = 22.8 - 1.3 * math.sin(math.pi * t)
        hw = 5.4 * (math.sin(math.pi * (t ** 0.72)))
        if t > 0.85:
            hw = max(hw, 3.2 * (1.0 - (t - 0.85) * 2.0))
        y_top = int(round(ym - hw * 0.85))
        y_bot = int(round(ym + hw * 1.05))
        for y in range(y_top, y_bot + 1):
            dy = y - ym
            vein = math.cos(dy * 1.35)
            if y >= y_bot - 1 and y > 24:
                col = foliage[2] if x < 14 else foliage[1]
            elif abs(dy) < 0.65:
                col = foliage[6] if x < 15 else foliage[5]
            elif dy < 0:
                col = foliage[5] if (vein > 0.4 or x < 11) else foliage[4]
            else:
                col = foliage[4] if (vein > 0.5 and x < 14) else foliage[3]
            left_leaf[(x, y)] = col

    right_leaf = {}
    for x in range(24, 45):
        t = (44.0 - x) / 20.0
        ym = 22.8 - 1.3 * math.sin(math.pi * t)
        hw = 5.4 * (math.sin(math.pi * (t ** 0.72)))
        if t > 0.85:
            hw = max(hw, 3.2 * (1.0 - (t - 0.85) * 2.0))
        y_top = int(round(ym - hw * 0.85))
        y_bot = int(round(ym + hw * 1.05))
        for y in range(y_top, y_bot + 1):
            dy = y - ym
            vein = math.cos(dy * 1.35)
            if y >= y_bot - 1 and y > 24:
                col = foliage[1]
            elif abs(dy) < 0.65:
                col = foliage[5] if x < 34 else foliage[4]
            elif dy < 0:
                col = foliage[4] if vein > 0.35 else foliage[3]
            else:
                col = foliage[3] if (vein > 0.5 and x < 33) else foliage[2]
            right_leaf[(x, y)] = col

    apply_outlined_layer(img, left_leaf, foliage[0])
    apply_outlined_layer(img, right_leaf, foliage[0])

    # Lateral flaring orchid petals (left and right upper floral ribbons)
    side_petals = {}
    for x in range(4, 14):
        t = (x - 4.0) / 9.0
        yc = 9.0 + 1.4 * math.sin(t * math.pi)
        hw = 0.6 + 1.9 * math.sin(math.pi * (t ** 0.75))
        for y in range(int(round(yc - hw)), int(round(yc + hw)) + 1):
            side_petals[(x, y)] = pink[5] if y <= yc else pink[3]

    for x in range(34, 44):
        t = (43.0 - x) / 9.0
        yc = 9.0 + 1.4 * math.sin(t * math.pi)
        hw = 0.6 + 1.9 * math.sin(math.pi * (t ** 0.75))
        for y in range(int(round(yc - hw)), int(round(yc + hw)) + 1):
            side_petals[(x, y)] = pink[4] if y <= yc else pink[2]

    apply_outlined_layer(img, side_petals, pink[0])

    # Dorsal arched hood petal rising behind the sofa backrest
    hood = {}
    for y in range(2, 9):
        for x in range(16, 32):
            nx = (x - 23.5) / 7.6
            ny = (y - 6.2) / 4.6
            if nx * nx + ny * ny <= 1.0:
                stripe = abs(math.sin((x - 23.5) * 0.9))
                if y <= 3 and x <= 25:
                    col = kinari[5]
                elif nx < -0.15 and y <= 5:
                    col = pink[5]
                elif y >= 7:
                    col = pink[2]
                elif stripe > 0.65:
                    col = pink[4] if nx < 0.3 else pink[3]
                else:
                    col = kinari[4] if (y <= 5 and abs(nx) < 0.45) else pink[3]
                hood[(x, y)] = col
    apply_outlined_layer(img, hood, pink[0])

    # Large cupped pink slipper pouch (sofa backrest, side bolsters, hollow interior)
    pouch = {}
    for y in range(6, 27):
        for x in range(7, 41):
            nx = (x - 23.5) / 16.8
            # Plump slipper-pouch shape wider across lower cheeks
            widen = 1.0 + 0.12 * math.sin(((y - 6.0) / 20.0) * math.pi)
            ny = (y - 16.2) / 10.5
            d = math.hypot(nx / widen, ny)

            # Subtle central cleft indent at bottom center of slipper
            cleft = 0.08 * math.exp(-((x - 23.5) ** 2) / 3.5) if y >= 23 else 0.0
            if d > 1.0 - cleft:
                continue

            # Cut top contour into cozy wrapped backrest + side bolsters
            back_arch = 6.2 + 3.0 * (nx * nx)
            if y < back_arch:
                continue

            # Determine if inside the cupped hollow pouch cavity
            in_x = abs(x - 23.5) <= 10.5
            in_y = 9.5 + 1.6 * (nx * nx) <= y <= 23.0
            if in_x and in_y:
                # Deep shaded inner wall of the hollow pouch behind the cushions
                if y <= 11:
                    pouch[(x, y)] = pink[1] if x >= 20 else pink[2]
                else:
                    pouch[(x, y)] = pink[1]
            else:
                # Rolled top collar and plump rounded outer cheeks of slipper
                light = -0.6 * nx - 0.55 * ny + 0.32
                # Rolled rim highlight along upper backrest and bolster tops
                if y <= back_arch + 2.2:
                    col = pink[5] if x < 27 else pink[4]
                elif light > 0.56:
                    col = pink[5]
                elif light > 0.22:
                    col = pink[4]
                elif light > -0.10:
                    col = pink[3]
                elif light > -0.38:
                    col = pink[2]
                else:
                    col = pink[1]

                # Delicate orchid mottling spots on plump side cheeks
                if ((x * 7 + y * 13) % 19 == 0) and 13 <= y <= 22 and (x <= 12 or x >= 35):
                    col = pink[2] if col in (pink[4], pink[5]) else pink[1]
                pouch[(x, y)] = col

    apply_outlined_layer(img, pouch, pink[0])
    # Crisp inner collar shadow line separating rolled backrest from pouch hollow
    for x in range(13, 35):
        yc = int(round(9.3 + 1.4 * (((x - 23.5) / 11.0) ** 2)))
        put_px(img, x, yc, pink[0] if x >= 22 else pink[1])

    # Pair of plump yellow seat cushions sitting side-by-side inside the pouch
    def build_cushion(x0, x1, right_side=False):
        cush = {}
        for y in range(13, 23):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (13, 22)):
                    continue
                # Top plane of cushion (y = 13..18) vs plump front face (y = 19..22)
                if y <= 17:
                    if not right_side and x <= x0 + 3 and y <= 15:
                        col = yellow[5]
                    elif right_side and x <= x0 + 2 and y <= 14:
                        col = yellow[5]
                    elif x >= x1 - 1 and right_side:
                        col = yellow[3]
                    else:
                        col = yellow[4]
                elif y == 18:
                    col = yellow[4] if x <= (x0 + x1) // 2 else yellow[3]
                elif y == 19:
                    col = yellow[3] if (not right_side or x <= x0 + 4) else yellow[2]
                elif y in (20, 21):
                    col = yellow[2] if (not right_side or x <= x0 + 3) else yellow[1]
                else:
                    col = yellow[1]
                cush[(x, y)] = col

        # Cute pillow tuft dimple in center of each cushion's top plane
        tx = (x0 + x1) // 2
        cush[(tx, 15)] = yellow[2]
        cush[(tx + 1, 15)] = yellow[3]
        cush[(tx + 1, 16)] = yellow[5] if not right_side else yellow[4]
        return cush

    left_cushion = build_cushion(15, 22, right_side=False)
    right_cushion = build_cushion(25, 32, right_side=True)
    apply_outlined_layer(img, left_cushion, yellow[0])
    apply_outlined_layer(img, right_cushion, yellow[0])

    # Low-split front lip of the cupped pink pouch wrapping beneath and parting at center
    front_lip = {}
    for x in range(12, 36):
        dist_center = abs(x - 23.5)
        # Split cleft right at the front center (x = 23..24) dips low to expose the cushions
        if dist_center < 1.0:
            continue
        elif dist_center < 2.2:
            y_top = 24
        elif dist_center < 4.0:
            y_top = 23
        elif dist_center < 9.5:
            y_top = 22
        else:
            y_top = 20

        y_bot = 26 if dist_center < 9.0 else 25
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                col = pink[5] if x < 21 else (pink[4] if x < 30 else pink[3])
            elif y == y_top + 1:
                col = pink[3] if x < 24 else pink[2]
            else:
                col = pink[2] if x < 21 else pink[1]
            front_lip[(x, y)] = col

    def skip_lip_side_outline(nx, ny):
        # Blend smoothly into the pink side cheeks at x <= 12 and x >= 35
        return (nx <= 12 or nx >= 35) and 18 <= ny <= 25

    apply_outlined_layer(img, front_lip, pink[0], skip_outline_fn=skip_lip_side_outline)

    return img


def make_pear_bulb_lantern():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    cream = PAL["cream"]
    white = PAL["white"]
    wood = PAL["wood"]

    # Soft opaque ground contact shadow under the broad golden pear base
    draw_contact_shadow(img, [(15.5, 28.3, 9.8, 2.0)])

    # Upright golden pear profile resting on its broad base
    hw_table = {
        7: 4.2,
        8: 5.3,
        9: 5.8,
        10: 6.0,
        11: 6.2,
        12: 6.5,
        13: 6.9,
        14: 7.5,
        15: 8.2,
        16: 8.9,
        17: 9.5,
        18: 10.0,
        19: 10.4,
        20: 10.6,
        21: 10.6,
        22: 10.5,
        23: 10.1,
        24: 9.4,
        25: 8.5,
        26: 7.0,
        27: 4.8,
    }

    pear_body = {}
    for y, hw in hw_table.items():
        x0 = int(math.ceil(15.5 - hw))
        x1 = int(math.floor(15.5 + hw))
        for x in range(x0, x1 + 1):
            nx = (x - 15.5) / (hw + 0.5)
            ny = (y - 17.5) / 11.0
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx * 0.85 + ny * ny * 0.55)))

            # Extra upward-facing top crown plane in 3/4 view (y = 7..10)
            crown_boost = 0.22 if y <= 10 else 0.0
            light = -0.62 * nx - 0.52 * ny + 0.55 * nz + crown_boost

            # Recessed stem dimple on the top plane around (15.5, 8.0)
            dimple_d = math.hypot((x - 15.5) / 2.6, (y - 8.2) / 1.3)
            if dimple_d <= 1.0:
                col = yellow[2] if x <= 15 else yellow[3]
            elif light > 0.82:
                col = yellow[5]
            elif light > 0.54:
                col = yellow[4]
            elif light > 0.24:
                col = yellow[3]
            elif light > -0.02:
                col = orange[3]
            elif light > -0.24:
                col = orange[2]
            else:
                col = yellow[1]

            pear_body[(x, y)] = col

    # Natural pear russet speckles on golden skin
    for sx, sy, scol in [
        (9, 16, yellow[3]),
        (7, 21, yellow[3]),
        (8, 24, orange[3]),
        (22, 16, orange[2]),
        (24, 20, yellow[1]),
        (22, 24, yellow[1]),
    ]:
        if (sx, sy) in pear_body:
            pear_body[(sx, sy)] = scol

    apply_outlined_layer(img, pear_body, yellow[0])

    # Deep 3D wedge cut from the front (y = 11..25) exposing core & upward-facing floor
    for y in range(11, 26):
        if y == 11:
            xl, xr = 13, 18
        elif y in (12, 13):
            xl, xr = 12, 19
        elif y in (14, 15, 16):
            xl, xr = 11, 20
        elif y in (17, 18, 19, 20, 21, 22, 23):
            xl, xr = 10, 21
        elif y == 24:
            xl, xr = 11, 20
        else:
            xl, xr = 13, 18

        # Back V-line of the upward-facing bottom wedge shelf
        for x in range(xl, xr + 1):
            dist_mid = abs(x - 15.5)
            shelf_back_y = 20.8 + 0.42 * dist_mid

            # Outer 1px sliced skin rind border
            if x == xl or x == xr or y == 11 or (y == 25) or (y == 24 and x in (11, 12, 19, 20)):
                rind_col = yellow[1] if x <= 15 else orange[1]
                if y >= 24 and 13 <= x <= 18:
                    rind_col = yellow[2]
                put_px(img, x, y, rind_col)
            # Upward-facing sliced creamy pear-flesh bottom floor (3/4 top-down depth cue)
            elif y >= shelf_back_y:
                seed_glow = math.hypot((x - 15.5) / 3.2, (y - 21.2) / 2.2)
                if seed_glow < 0.75:
                    put_px(img, x, y, yellow[5])
                elif seed_glow < 1.25:
                    put_px(img, x, y, cream[6])
                elif seed_glow < 1.85:
                    put_px(img, x, y, cream[5])
                else:
                    put_px(img, x, y, cream[4])
            # Left and right sliced creamy pear-flesh walls (2px thick)
            elif x <= xl + 2 or x >= xr - 2:
                inner_edge = (x == xl + 2) or (x == xr - 2)
                near_seed = 15 <= y <= 19
                if inner_edge and near_seed:
                    put_px(img, x, y, cream[6])
                elif y <= 13:
                    put_px(img, x, y, cream[4] if x < 16 else cream[3])
                else:
                    put_px(img, x, y, cream[5] if x < 16 else cream[4])
            # Deep recessed glowing core chamber
            else:
                gd = math.hypot((x - 15.5) / 2.8, (y - 17.2) / 3.4)
                if gd < 1.05:
                    put_px(img, x, y, orange[4])
                elif gd < 1.45:
                    put_px(img, x, y, orange[3])
                elif gd < 1.85:
                    put_px(img, x, y, orange[2])
                else:
                    put_px(img, x, y, orange[1])

    # Tiny dark core socket pedestal anchoring the single seed
    put_px(img, 15, 21, orange[1])
    put_px(img, 16, 21, wood[2])

    # Subtle warm diagonal glow rays inside the core chamber
    for gx, gy in [(13, 15), (18, 15), (13, 19), (18, 19)]:
        put_px(img, gx, gy, orange[4])

    # One glowing teardrop seed exposed right beneath the curved stalk
    seed_pixels = {
        (15, 14): yellow[5], (16, 14): yellow[5],
        (15, 15): white[6],  (16, 15): yellow[5],
        (14, 16): yellow[5], (15, 16): white[6], (16, 16): white[6], (17, 16): yellow[5],
        (14, 17): yellow[5], (15, 17): white[6], (16, 17): white[6], (17, 17): yellow[5],
        (14, 18): yellow[5], (15, 18): white[6], (16, 18): white[6], (17, 18): yellow[4],
        (14, 19): orange[5], (15, 19): yellow[5], (16, 19): yellow[5], (17, 19): orange[5],
        (15, 20): yellow[4], (16, 20): yellow[4],
    }
    for (sx, sy), scol in seed_pixels.items():
        put_px(img, sx, sy, scol)

    # Curved woody stalk emerging from the top dimple and arching right
    stalk = {
        (15, 8): wood[4], (16, 8): wood[2],
        (15, 7): wood[5], (16, 7): wood[3],
        (15, 6): wood[5], (16, 6): wood[3],
        (15, 5): wood[6], (16, 5): wood[4],
        (16, 4): wood[6], (17, 4): wood[4],
        (17, 3): wood[6], (18, 3): wood[5], (19, 3): wood[4],
        (19, 4): wood[5], (20, 4): wood[3],
    }

    def skip_stalk_base_outline(nx, ny):
        return ny == 9 and nx in (15, 16)

    apply_outlined_layer(img, stalk, wood[0], skip_outline_fn=skip_stalk_base_outline)
    put_px(img, 15, 9, yellow[1])
    put_px(img, 16, 9, orange[1])

    return img


def validate_sprite(sprite_id, img, expected_size):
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
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    # Confirm ImageDraw is importable/usable per Pillow contract
    _ = ImageDraw

    sprites = [
        ("fa-fairy-bluebell-handcart", (32, 32), make_bluebell_handcart()),
        ("fa-fairy-lady-slipper-sofa", (48, 32), make_lady_slipper_sofa()),
        ("fa-fairy-pear-bulb-lantern", (32, 32), make_pear_bulb_lantern()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()