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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {ramp: [hex_to_rgba(h) for h in shades] for ramp, shades in PALETTE.items()}
VALID_RGBS = {
    (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
    for shades in PALETTE.values()
    for h in shades
}


def new_img(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def pset(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def pget(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def rect_fill(img, x1, y1, x2, y2, rgba):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=rgba)


def hline(img, x1, x2, y, rgba):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        pset(img, x, y, rgba)


def vline(img, x, y1, y2, rgba):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        pset(img, x, y, rgba)


def composite(dst, src):
    w, h = dst.size
    sp = src.load()
    dp = dst.load()
    for y in range(h):
        for x in range(w):
            px = sp[x, y]
            if px[3] == 255:
                dp[x, y] = px


def outline_4conn(img, outline_rgba):
    w, h = img.size
    px = img.load()
    to_set = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                if (
                    (x > 0 and px[x - 1, y][3] == 255)
                    or (x + 1 < w and px[x + 1, y][3] == 255)
                    or (y > 0 and px[x, y - 1][3] == 255)
                    or (y + 1 < h and px[x, y + 1][3] == 255)
                ):
                    to_set.append((x, y))
    for x, y in to_set:
        px[x, y] = outline_rgba


def draw_ellipse_shaded(img, cx, cy, rx, ry, shade_fn):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                col = shade_fn(x, y, nx, ny, d2)
                if col is not None:
                    pset(img, x, y, col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    px = img.load()
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def make_cedar_biscuit_caddy():
    img = new_img(32, 32)
    cedar = C["cedar"]
    straw = C["straw"]
    cream = C["cream"]
    earth = C["earth"]
    red = C["red"]
    yellow = C["yellow"]
    orange = C["orange"]
    foliage = C["foliage"]
    wood = C["wood"]
    asphalt = C["asphalt"]
    pavement = C["pavement"]

    # 1. Opaque soft contact shadow under two feet and raised carrier body
    hline(img, 3, 28, 29, pavement[0])
    hline(img, 4, 10, 30, pavement[0])
    hline(img, 21, 27, 30, pavement[0])
    rect_fill(img, 11, 27, 20, 28, asphalt[0])
    hline(img, 4, 10, 29, asphalt[0])
    hline(img, 21, 27, 29, asphalt[0])

    # 2. Two flat cedar feet (left and right wide runner pads)
    feet = new_img(32, 32)
    # Left flat foot
    hline(feet, 3, 10, 27, cedar[4])
    pset(feet, 3, 27, cedar[5])
    pset(feet, 10, 27, cedar[2])
    hline(feet, 3, 10, 28, cedar[2])
    pset(feet, 3, 28, cedar[3])
    hline(feet, 2, 10, 29, cedar[0])
    pset(feet, 2, 27, cedar[0])
    pset(feet, 2, 28, cedar[0])
    pset(feet, 11, 27, cedar[0])
    pset(feet, 11, 28, cedar[0])

    # Right flat foot (darker right-side lighting)
    hline(feet, 21, 28, 27, cedar[3])
    pset(feet, 21, 27, cedar[4])
    pset(feet, 28, 27, cedar[1])
    hline(feet, 21, 28, 28, cedar[1])
    hline(feet, 21, 29, 29, cedar[0])
    pset(feet, 20, 27, cedar[0])
    pset(feet, 20, 28, cedar[0])
    pset(feet, 29, 27, cedar[0])
    pset(feet, 29, 28, cedar[0])
    composite(img, feet)

    # 3. Carrier open tray back & side walls + deep interior shadow
    tray_back = new_img(32, 32)
    # Outer back & side outlines
    hline(tray_back, 3, 28, 8, cedar[0])
    vline(tray_back, 2, 9, 25, cedar[0])
    vline(tray_back, 29, 9, 25, cedar[0])
    # Top edge of back wall (y=9) and inner back face (y=10..11)
    hline(tray_back, 3, 14, 9, cedar[5])
    hline(tray_back, 17, 28, 9, cedar[4])
    hline(tray_back, 4, 14, 10, cedar[2])
    hline(tray_back, 17, 27, 10, cedar[1])
    # Top plane of left wall (x=3..4) and right wall (x=27..28)
    vline(tray_back, 3, 9, 14, cedar[5])
    vline(tray_back, 3, 15, 19, cedar[6])
    vline(tray_back, 4, 10, 18, cedar[3])
    vline(tray_back, 27, 10, 18, cedar[4])
    vline(tray_back, 28, 9, 19, cedar[3])
    # Interior cavity floor
    rect_fill(tray_back, 5, 11, 14, 18, cedar[0])
    rect_fill(tray_back, 17, 11, 26, 18, cedar[0])
    composite(img, tray_back)

    # Helper to draw a plump round baked oatcake
    def add_oatcake(target, cx, cy, rx, ry, seed_off):
        cake = new_img(32, 32)

        def shade_cake(x, y, nx, ny, d2):
            if nx + ny > 0.55:
                return straw[2] if (x + y) % 2 == 0 else earth[2]
            if nx + ny < -0.45:
                return cream[5]
            h = (x * 7 + y * 13 + seed_off) % 7
            if h == 0:
                return straw[2]
            if h in (1, 2):
                return cream[4]
            if h == 3:
                return straw[4]
            return cream[3]

        draw_ellipse_shaded(cake, cx, cy, rx, ry, shade_cake)
        outline_4conn(cake, straw[0])
        composite(target, cake)

    # Helper to draw a round striped orchard apple
    def add_striped_apple(target, cx, cy, rx, ry, phase, with_leaf=False):
        app = new_img(32, 32)

        def shade_apple(x, y, nx, ny, d2):
            # Vertical curved stripe coordinate
            curve_x = (x - cx) + 0.35 * (y - cy) * nx
            stripe = int(math.floor(curve_x * 1.35 + phase)) % 2 == 0
            lit = nx * 0.65 + ny * 0.65
            if lit < -0.55:
                return yellow[5] if not stripe else red[4]
            if stripe:
                if lit < -0.1:
                    return red[4]
                if lit < 0.45:
                    return red[3]
                return red[2]
            else:
                if lit < -0.05:
                    return yellow[4]
                if lit < 0.45:
                    return yellow[3]
                return orange[2]

        draw_ellipse_shaded(app, cx, cy, rx, ry, shade_apple)
        outline_4conn(app, red[0])
        # Stem dimple and shine
        sx, sy = int(round(cx)), int(round(cy - ry + 1))
        pset(app, sx, sy, wood[0])
        pset(app, sx - 1, sy, yellow[5])
        if with_leaf:
            pset(app, sx + 1, sy - 1, foliage[4])
            pset(app, sx + 2, sy - 1, foliage[2])
        composite(target, app)

    # 4. Back row of oatcakes (left) and striped apples (right)
    back_food = new_img(32, 32)
    add_oatcake(back_food, 7.0, 10.5, 2.3, 1.8, 1)
    add_oatcake(back_food, 11.8, 10.5, 2.3, 1.8, 4)
    add_striped_apple(back_food, 19.3, 10.5, 2.2, 2.1, 0, with_leaf=True)
    add_striped_apple(back_food, 24.0, 10.5, 2.3, 2.1, 1, with_leaf=False)
    composite(img, back_food)

    # 5. Tall center handhold divider splitting the open top
    divider = new_img(32, 32)
    # Lower front-to-back divider plank (x=14..17 including inner outlines)
    vline(divider, 14, 10, 18, cedar[0])
    vline(divider, 15, 9, 18, cedar[5])
    vline(divider, 16, 9, 18, cedar[3])
    vline(divider, 17, 10, 18, cedar[0])

    # Arched tall handhold crest rising above tray (y=2..11, x=11..20) with 4x2 cutout
    hline(divider, 13, 18, 2, cedar[0])
    pset(divider, 12, 3, cedar[0])
    hline(divider, 13, 15, 3, cedar[6])
    hline(divider, 16, 18, 3, cedar[4])
    pset(divider, 19, 3, cedar[0])

    pset(divider, 11, 4, cedar[0])
    hline(divider, 12, 13, 4, cedar[5])
    hline(divider, 14, 17, 4, cedar[0])  # top inner rim of handhold hole
    pset(divider, 18, 4, cedar[4])
    pset(divider, 19, 4, cedar[3])
    pset(divider, 20, 4, cedar[0])

    for yy in (5, 6):
        pset(divider, 11, yy, cedar[0])
        pset(divider, 12, yy, cedar[5])
        pset(divider, 13, yy, cedar[0])
        # x=14..17 stays transparent (alpha 0) for open handhold cutout
        pset(divider, 18, yy, cedar[0])
        pset(divider, 19, yy, cedar[3] if yy == 5 else cedar[2])
        pset(divider, 20, yy, cedar[0])

    pset(divider, 11, 7, cedar[0])
    hline(divider, 12, 13, 7, cedar[4])
    hline(divider, 14, 17, 7, cedar[0])  # bottom inner rim of handhold hole
    pset(divider, 18, 7, cedar[3])
    pset(divider, 19, 7, cedar[2])
    pset(divider, 20, 7, cedar[0])

    pset(divider, 12, 8, cedar[0])
    hline(divider, 13, 15, 8, cedar[5])
    hline(divider, 16, 18, 8, cedar[3])
    pset(divider, 19, 8, cedar[0])

    pset(divider, 13, 9, cedar[0])
    hline(divider, 14, 15, 9, cedar[5])
    hline(divider, 16, 17, 9, cedar[3])
    pset(divider, 18, 9, cedar[0])

    pset(divider, 13, 10, cedar[0])
    pset(divider, 14, 10, cedar[4])
    pset(divider, 15, 10, cedar[5])
    pset(divider, 16, 10, cedar[3])
    pset(divider, 17, 10, cedar[2])
    pset(divider, 18, 10, cedar[0])
    composite(img, divider)

    # 6. Mid & front oatcakes (left) and striped apples (right), clipped to compartments
    front_food = new_img(32, 32)
    add_oatcake(front_food, 9.5, 13.3, 2.5, 1.9, 2)
    add_oatcake(front_food, 7.2, 16.0, 2.5, 2.0, 5)
    add_oatcake(front_food, 11.8, 16.2, 2.4, 1.9, 6)

    add_striped_apple(front_food, 21.8, 13.0, 2.3, 2.1, 1, with_leaf=False)
    add_striped_apple(front_food, 19.4, 15.8, 2.3, 2.2, 0, with_leaf=False)
    add_striped_apple(front_food, 24.2, 15.8, 2.3, 2.2, 1, with_leaf=True)

    # Keep contents neatly bounded within outer walls and center divider
    ff_px = front_food.load()
    for y in range(32):
        for x in range(32):
            if x <= 3 or x >= 28 or (15 <= x <= 16):
                ff_px[x, y] = (0, 0, 0, 0)
    composite(img, front_food)

    # Re-assert crisp center divider spine top & front walls over nestled food
    vline(img, 15, 10, 18, cedar[5])
    vline(img, 16, 10, 18, cedar[3])

    # 7. Front cedar carrier wall (y=19..26) showing woodgrain, depth & joinery
    front_wall = new_img(32, 32)
    # Top lip of front wall (y=19)
    hline(front_wall, 3, 14, 19, cedar[6])
    hline(front_wall, 15, 16, 19, cedar[5])
    hline(front_wall, 17, 28, 19, cedar[5])
    pset(front_wall, 28, 19, cedar[4])

    # Front cedar plank face (y=20..25)
    for y in range(20, 26):
        for x in range(3, 29):
            if x < 11:
                col = cedar[4]
            elif x < 21:
                col = cedar[3]
            elif x < 27:
                col = cedar[2]
            else:
                col = cedar[1]
            if y == 20 and x < 18:
                col = cedar[5] if x < 10 else cedar[4]
            elif y == 25:
                col = cedar[2] if x < 14 else cedar[1]
            pset(front_wall, x, y, col)

    # Subtle cedar woodgrain streaks & finger-joint pegs
    hline(front_wall, 5, 12, 22, cedar[5])
    hline(front_wall, 11, 19, 23, cedar[2])
    hline(front_wall, 18, 25, 21, cedar[2])
    hline(front_wall, 6, 13, 24, cedar[3])
    # Box-joint corner dovetails and center divider mortise tenon
    for yy in (21, 23, 25):
        pset(front_wall, 3, yy, cedar[2])
        pset(front_wall, 4, yy, cedar[2])
        pset(front_wall, 27, yy, cedar[1])
        pset(front_wall, 28, yy, cedar[0])
    rect_fill(front_wall, 15, 22, 16, 23, cedar[1])
    pset(front_wall, 15, 22, cedar[2])

    # Outer outline of front wall
    vline(front_wall, 2, 19, 25, cedar[0])
    vline(front_wall, 29, 19, 25, cedar[0])
    hline(front_wall, 3, 28, 26, cedar[0])
    composite(img, front_wall)

    return img


def make_hound_water_cask():
    img = new_img(32, 32)
    darkwood = C["darkwood"]
    floorwood = C["floorwood"]
    cedar = C["cedar"]
    steel = C["steel"]
    yellow = C["yellow"]
    glass = C["glass"]
    asphalt = C["asphalt"]
    pavement = C["pavement"]

    # 1. Opaque soft contact shadow
    hline(img, 4, 27, 29, pavement[0])
    hline(img, 7, 24, 30, pavement[0])
    hline(img, 5, 26, 29, asphalt[0])
    hline(img, 9, 22, 30, asphalt[0])

    # 2. Forked timber block cradle & notched lower base
    cradle_back = new_img(32, 32)
    # Left fork horn (x=5..8, y=9..20)
    rect_fill(cradle_back, 5, 9, 7, 10, darkwood[5])
    pset(cradle_back, 7, 10, darkwood[4])
    for y in range(11, 20):
        for x in range(5, 9):
            pset(cradle_back, x, y, darkwood[4] if x <= 6 else darkwood[3])
    # Right fork horn (x=23..26, y=9..20)
    rect_fill(cradle_back, 24, 9, 26, 10, darkwood[4])
    pset(cradle_back, 26, 10, darkwood[3])
    for y in range(11, 20):
        for x in range(23, 27):
            pset(cradle_back, x, y, darkwood[2] if x <= 24 else darkwood[1])

    # V-fork crossbeam block under cask belly
    rect_fill(cradle_back, 8, 15, 23, 20, darkwood[2])
    rect_fill(cradle_back, 8, 15, 14, 19, darkwood[3])
    # Forward base cheeks & recessed base sill holding the wide bowl
    for y in range(19, 28):
        for x in range(4, 8):
            col = darkwood[5] if y <= 20 else (darkwood[4] if x == 4 else darkwood[3])
            pset(cradle_back, x, y, col)
        for x in range(24, 28):
            col = darkwood[3] if y <= 20 else (darkwood[2] if x <= 25 else darkwood[1])
            pset(cradle_back, x, y, col)
    rect_fill(cradle_back, 7, 27, 24, 28, darkwood[2])
    hline(cradle_back, 16, 24, 28, darkwood[1])
    outline_4conn(cradle_back, darkwood[0])
    composite(img, cradle_back)

    # 3. Small horizontal oak cask (3/4 view: curved top staves + iron hoops + front head)
    cask = new_img(32, 32)
    # Top plane curved barrel dome (y=3..11, x=8..23)
    for y in range(3, 12):
        half_w = 6.5 if y == 3 else (7.3 if y == 4 else 7.8)
        for x in range(8, 24):
            if abs(x - 15.5) <= half_w:
                nx = (x - 15.5) / 8.0
                if nx < -0.35:
                    col = floorwood[5] if y in (4, 5) else floorwood[4]
                elif nx < 0.15:
                    col = floorwood[4]
                elif nx < 0.55:
                    col = floorwood[3]
                else:
                    col = floorwood[2]
                # Stave seam lines running front-to-back
                if x in (11, 15, 19) and y <= 8:
                    col = floorwood[2] if nx < 0.2 else floorwood[1]
                pset(cask, x, y, col)

    # Two wrought-iron barrel hoops wrapping over the top plane
    for y_hoop, span in ((4, (9, 22)), (7, (8, 23))):
        for x in range(span[0], span[1] + 1):
            yc = y_hoop + (1 if (x <= span[0] + 1 or x >= span[1] - 1) else 0)
            nx = (x - 15.5) / 8.0
            if nx < -0.3:
                sc = steel[5]
            elif nx < 0.25:
                sc = steel[4]
            elif nx < 0.6:
                sc = steel[2]
            else:
                sc = steel[1]
            pset(cask, x, yc, sc)
            if x in (12, 19):
                pset(cask, x, yc, steel[6] if nx < 0 else steel[4])
            pset(cask, x, yc + 1, steel[0])

    # Circular/elliptical oak front cask head (cx=15.5, cy=12.2, rx=7.3, ry=4.8)
    def shade_head(x, y, nx, ny, d2):
        # Outer wooden chime rim
        if d2 >= 0.66:
            if nx + ny < -0.2:
                return floorwood[5]
            if nx + ny < 0.35:
                return floorwood[4]
            return floorwood[2] if nx < 0.5 else floorwood[1]
        # Inner dark bevel ring of recessed head
        if d2 >= 0.48 and (nx < 0.2 and ny < 0.2):
            return floorwood[1]
        # Flat recessed oak head planks
        if x in (12, 16, 19):
            return floorwood[2]
        if nx + ny < -0.15:
            return floorwood[2]
        if nx + ny < 0.35:
            return floorwood[3]
        return floorwood[4]

    draw_ellipse_shaded(cask, 15.5, 12.2, 7.3, 4.8, shade_head)
    outline_4conn(cask, floorwood[0])
    composite(img, cask)

    # Front overlap of the V-fork horns visibly gripping the lower flanks of the oak cask
    fork_grip = new_img(32, 32)
    # Left fork tip gripping barrel side
    rect_fill(fork_grip, 5, 11, 7, 16, darkwood[4])
    vline(fork_grip, 8, 14, 17, darkwood[3])
    pset(fork_grip, 8, 13, darkwood[0])
    vline(fork_grip, 9, 14, 17, darkwood[0])
    vline(fork_grip, 4, 11, 16, darkwood[0])
    # Right fork tip gripping barrel side
    rect_fill(fork_grip, 24, 11, 26, 16, darkwood[2])
    vline(fork_grip, 23, 14, 17, darkwood[2])
    pset(fork_grip, 23, 13, darkwood[0])
    vline(fork_grip, 22, 14, 17, darkwood[0])
    vline(fork_grip, 27, 11, 16, darkwood[0])
    composite(img, fork_grip)

    # 4. Wide wooden drinking bowl fitting snugly into the front base
    bowl = new_img(32, 32)
    # Curved bowl front wall (y=21..27, x=7..24)
    for y in range(21, 28):
        shrink = 0 if y <= 24 else (1 if y <= 26 else 2)
        for x in range(7 + shrink, 25 - shrink):
            nx = (x - 15.5) / 9.0
            if nx < -0.4:
                col = cedar[5] if y <= 24 else cedar[4]
            elif nx < 0.15:
                col = cedar[4] if y <= 25 else cedar[3]
            elif nx < 0.55:
                col = cedar[3] if y <= 25 else cedar[2]
            else:
                col = cedar[2] if y <= 24 else cedar[1]
            pset(bowl, x, y, col)

    # Top elliptical wooden rim + cool clear water surface (cx=15.5, cy=21.2, rx=9.0, ry=3.2)
    def shade_bowl_top(x, y, nx, ny, d2):
        if d2 >= 0.58:
            # Wooden bowl rim top plane
            if nx + ny < -0.2:
                return cedar[6]
            if nx < 0.25:
                return cedar[5]
            return cedar[3]
        # Water inside bowl
        if ny < -0.25:
            return glass[1] if nx > 0 else glass[2]
        if ny < 0.2:
            return glass[3]
        return glass[4]

    draw_ellipse_shaded(bowl, 15.5, 21.2, 9.0, 3.2, shade_bowl_top)
    # Concentric water ripple & sheen right beneath the spout
    hline(bowl, 13, 18, 21, glass[5])
    hline(bowl, 14, 17, 22, glass[5])
    pset(bowl, 15, 21, glass[6])
    pset(bowl, 16, 21, glass[4])
    pset(bowl, 11, 22, glass[5])
    outline_4conn(bowl, cedar[0])
    composite(img, bowl)

    # 5. Short brass spout projecting from lower cask head over the water bowl
    spout = new_img(32, 32)
    # T-handle tap key at top (y=12)
    hline(spout, 14, 17, 12, yellow[4])
    pset(spout, 14, 12, yellow[5])
    pset(spout, 17, 12, yellow[3])
    # Spout collar, barrel & downward nozzle tip overhanging bowl rim (y=13..18)
    rect_fill(spout, 15, 13, 16, 17, yellow[4])
    pset(spout, 15, 14, yellow[5])
    pset(spout, 15, 15, yellow[5])
    vline(spout, 16, 14, 17, yellow[3])
    pset(spout, 15, 18, yellow[4])
    pset(spout, 16, 18, yellow[2])
    outline_4conn(spout, yellow[0])
    composite(img, spout)

    # Gleaming water droplet falling from brass spout tip into bowl
    pset(img, 15, 20, glass[6])

    return img


def draw_pine_fan(target, collar_x, collar_y, fronds):
    foliage = C["foliage"]
    green = C["green"]
    fan = new_img(target.width, target.height)

    for x0, y0, x1, y1, max_w, is_top, phase in fronds:
        dx = x1 - x0
        dy = y1 - y0
        length = math.hypot(dx, dy)
        if length == 0:
            continue
        ux, uy = dx / length, dy / length
        # Perpendicular vector pointing toward bottom-right (shadow side)
        px_v, py_v = -uy, ux
        if px_v + py_v < 0:
            px_v, py_v = -px_v, -py_v

        min_x = max(1, int(math.floor(min(x0, x1) - max_w - 2)))
        max_x = min(target.width - 2, int(math.ceil(max(x0, x1) + max_w + 2)))
        min_y = max(2, int(math.floor(min(y0, y1) - max_w - 2)))
        max_y = min(target.height - 3, int(math.ceil(max(y0, y1) + max_w + 2)))

        for y in range(min_y, max_y + 1):
            for x in range(min_x, max_x + 1):
                rx = x - x0
                ry = y - y0
                t = (rx * ux + ry * uy) / length
                if t < -0.05 or t > 1.04:
                    continue
                d = rx * px_v + ry * py_v
                # Fan width flares toward upper-middle and tapers into serrated needle tips
                profile = math.sin(min(1.0, max(0.05, t)) * math.pi * 0.88)
                serr = 0.42 * math.sin(t * 15.0 + phase)
                half_w = max(0.75, max_w * (0.35 + 0.75 * profile) + serr)
                if abs(d) <= half_w:
                    needle_tick = (x * 3 + y * 5 + int(phase * 3)) % 4
                    if d > half_w * 0.45:
                        col = foliage[1] if needle_tick != 0 else foliage[0]
                    elif d > -half_w * 0.18:
                        col = green[1] if needle_tick in (0, 1) else foliage[2]
                    else:
                        if is_top and t > 0.35 and needle_tick == 0:
                            col = foliage[4]
                        else:
                            col = foliage[3] if needle_tick in (0, 2) else green[2]
                    pset(fan, x, y, col)

    # Extra crisp feathered pine needle tips around collar & crown
    outline_4conn(fan, foliage[0])
    composite(target, fan)


def make_snowbrush_bundle_basket():
    img = new_img(32, 48)
    straw = C["straw"]
    cedar = C["cedar"]
    soil = C["soil"]
    wood = C["wood"]
    floorwood = C["floorwood"]
    darkwood = C["darkwood"]
    cream = C["cream"]
    asphalt = C["asphalt"]
    pavement = C["pavement"]

    # 1. Opaque soft contact shadow under squat wicker basket
    hline(img, 6, 25, 45, pavement[0])
    hline(img, 8, 23, 46, pavement[0])
    hline(img, 7, 24, 45, asphalt[0])
    hline(img, 10, 21, 46, asphalt[0])

    # 2. Squat wicker basket back rim & dark interior cavity (y=27..39, x=4..27)
    basket_back = new_img(32, 48)

    def shade_back_opening(x, y, nx, ny, d2):
        # Braided wicker back & side rim
        if d2 >= 0.64:
            braid = (x + y) % 3 == 0
            if nx < -0.25:
                return straw[5] if not braid else straw[3]
            if nx < 0.3:
                return straw[4] if not braid else straw[2]
            return straw[3] if not braid else straw[1]
        # Dark shaded interior wicker wall visible above cutaway rim
        if (y % 2 == 0) and nx > 0.1:
            return straw[1]
        return soil[0] if ny < 0.1 else soil[1]

    draw_ellipse_shaded(basket_back, 15.5, 32.0, 10.8, 4.5, shade_back_opening)
    rect_fill(basket_back, 7, 32, 24, 38, soil[0])
    for yy in (33, 35, 37):
        hline(basket_back, 16, 23, yy, soil[1])
    outline_4conn(basket_back, straw[0])
    composite(img, basket_back)

    # Helper to draw angled wooden broom shaft + woody bough twigs + cord collar
    def draw_handle_and_twigs(target, x_bot, y_bot, x_top, y_top):
        h_img = new_img(32, 48)
        steps = 24
        for i in range(steps + 1):
            t = i / steps
            cx = x_bot + (x_top - x_bot) * t
            cy = y_bot + (y_top - y_bot) * t
            ix, iy = int(round(cx)), int(round(cy))
            pset(h_img, ix - 1, iy, floorwood[4])
            pset(h_img, ix, iy, wood[4])
            pset(h_img, ix + 1, iy, wood[2])
        # Short bundled woody pine stems fanning just above collar
        for dx_t in (-2, 0, 2):
            pset(h_img, int(round(x_top)) + dx_t, int(round(y_top)) - 2, wood[3])
            pset(h_img, int(round(x_top)) + dx_t, int(round(y_top)) - 3, darkwood[4])
        outline_4conn(h_img, wood[0])
        composite(target, h_img)

    def draw_twine_collar(target, cx, cy):
        c_img = new_img(32, 48)
        for dy in (-1, 0, 1):
            y = cy + dy
            for dx in range(-2, 3):
                x = cx + dx
                if dx <= -1:
                    col = cream[5] if dy != 0 else cream[3]
                elif dx <= 0:
                    col = cream[4] if dy != 0 else cream[2]
                elif dx == 1:
                    col = cream[3] if dy != 0 else cream[1]
                else:
                    col = cream[2]
                pset(c_img, x, y, col)
        outline_4conn(c_img, cream[0])
        composite(target, c_img)

    # 3. Right pine-bough broom (brush-end up, spreading up-right)
    draw_handle_and_twigs(img, 17.5, 38.0, 20.5, 23.0)
    right_fronds = [
        (21.0, 22.0, 29.0, 14.0, 2.2, False, 0.5),
        (21.0, 22.0, 29.5, 9.5, 2.5, False, 1.7),
        (20.0, 22.0, 17.5, 8.0, 2.1, False, 2.9),
        (21.0, 21.0, 27.5, 5.5, 2.6, True, 0.9),
        (20.5, 21.0, 24.0, 3.8, 2.8, True, 2.1),
        (20.0, 21.0, 20.2, 4.8, 2.4, True, 3.4),
    ]
    draw_pine_fan(img, 20, 22, right_fronds)
    draw_twine_collar(img, 20, 23)

    # 4. Left pine-bough broom (brush-end up, spreading up-left)
    draw_handle_and_twigs(img, 14.0, 38.0, 11.0, 22.0)
    left_fronds = [
        (11.5, 21.0, 13.8, 7.5, 2.1, False, 1.1),
        (10.5, 21.0, 2.5, 13.0, 2.2, False, 2.3),
        (10.5, 21.0, 2.0, 8.5, 2.5, False, 0.4),
        (11.0, 20.0, 10.8, 3.8, 2.5, True, 1.8),
        (10.5, 20.0, 7.0, 2.8, 2.8, True, 3.0),
        (10.0, 20.0, 3.8, 4.8, 2.6, True, 4.2),
    ]
    draw_pine_fan(img, 11, 21, left_fronds)
    draw_twine_collar(img, 11, 22)

    # 5. Squat wicker basket front wall with low cutaway rim (y=31..44, x=4..27)
    basket_front = new_img(32, 48)

    # Low U-shaped cutaway rim height per X column
    def cutaway_top_y(x):
        dx = abs(x - 15.5)
        if dx >= 9.5:
            return 31
        if dx >= 8.0:
            return 32
        if dx >= 6.8:
            return 34
        if dx >= 5.2:
            return 36
        return 37

    for x in range(5, 27):
        y_top = cutaway_top_y(x)
        for y in range(y_top, 44):
            # Rounded squat basket side taper near base
            if y == 41 and (x <= 5 or x >= 26):
                continue
            if y == 42 and (x <= 5 or x >= 26):
                continue
            if y == 43 and (x <= 6 or x >= 25):
                continue

            nx = (x - 15.5) / 11.0
            # Rolled braided wicker border along the cutaway rim (top 2px)
            if y <= y_top + 1:
                braid = (x + y) % 2 == 0
                if nx < -0.25:
                    col = straw[5] if braid else straw[4]
                elif nx < 0.35:
                    col = straw[4] if braid else straw[3]
                else:
                    col = straw[3] if braid else straw[2]
                pset(basket_front, x, y, col)
                continue

            # Braided foot ring at y=43
            if y == 43:
                col = straw[3] if (nx < 0 and x % 2 == 0) else (straw[2] if nx < 0.35 else straw[1])
                pset(basket_front, x, y, col)
                continue

            # Woven plaited wicker checker pattern across squat belly
            rib_y = (y - 32) % 2
            stake_x = (x + rib_y * 2) % 4
            is_over = stake_x in (0, 1)
            warm_reed = ((y // 2) + (x // 4)) % 3 == 0

            if nx < -0.35:
                if is_over:
                    col = straw[5] if stake_x == 0 else (cedar[5] if warm_reed else straw[4])
                else:
                    col = straw[2]
            elif nx < 0.2:
                if is_over:
                    col = straw[4] if not warm_reed else cedar[4]
                else:
                    col = straw[2] if stake_x == 2 else straw[1]
            elif nx < 0.6:
                if is_over:
                    col = straw[3] if not warm_reed else cedar[3]
                else:
                    col = straw[1]
            else:
                if is_over:
                    col = straw[2]
                else:
                    col = straw[0] if y >= 39 else straw[1]

            if y == 42 and col in (straw[4], straw[5]):
                col = straw[3]
            pset(basket_front, x, y, col)

    outline_4conn(basket_front, straw[0])
    # Smoothly blend upper-left and upper-right rim shoulders into back rim without dark seam
    pset(basket_front, 5, 30, straw[4])
    pset(basket_front, 6, 30, straw[5])
    pset(basket_front, 25, 30, straw[2])
    pset(basket_front, 26, 30, straw[2])
    composite(img, basket_front)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-cedar-biscuit-caddy", (32, 32), make_cedar_biscuit_caddy()),
        ("fa-lodge-hound-water-cask", (32, 32), make_hound_water_cask()),
        ("fa-lodge-snowbrush-bundle-basket", (32, 48), make_snowbrush_bundle_basket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()