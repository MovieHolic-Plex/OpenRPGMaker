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


def hex_to_rgba(h: str) -> tuple:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(px, x: int, y: int, color: tuple) -> None:
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def dist_to_segment(px_x: float, px_y: float, ax: float, ay: float, bx: float, by: float) -> float:
    vx, vy = bx - ax, by - ay
    wx, wy = px_x - ax, px_y - ay
    seg_len2 = vx * vx + vy * vy
    if seg_len2 == 0.0:
        return math.hypot(px_x - ax, px_y - ay)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / seg_len2))
    proj_x = ax + t * vx
    proj_y = ay + t * vy
    return math.hypot(px_x - proj_x, px_y - proj_y)


def validate_sprite(img: Image.Image, expected_size: tuple = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette")


def draw_tavern_soup_flight() -> Image.Image:
    """32x32 broad iron serving pot on three stubby feet, thick Y-divider, 3 stews, 2 square grips."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    red = PAL["red"]
    orange = PAL["orange"]
    brick = PAL["brick"]
    foliage = PAL["foliage"]
    moss = PAL["moss"]

    # 1. Soft opaque contact shadow on ground under pot and three feet
    for y in range(25, 31):
        for x in range(4, 28):
            d_main = ((x - 15.5) / 11.2) ** 2 + ((y - 27.2) / 2.4) ** 2
            d_fl = ((x - 7.5) / 2.8) ** 2 + ((y - 27.5) / 1.6) ** 2
            d_fc = ((x - 15.5) / 3.0) ** 2 + ((y - 29.2) / 1.5) ** 2
            d_fr = ((x - 23.5) / 2.8) ** 2 + ((y - 27.5) / 1.6) ** 2
            d = min(d_main, d_fl, d_fc, d_fr)
            if d <= 0.58:
                put(px, x, y, asphalt[0])
            elif d <= 1.0:
                put(px, x, y, asphalt[1])

    # 2. Broad rounded cast-iron pot front face / lower bowl (y=10..25)
    for y in range(10, 26):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.8
            ny = (y - 10.5) / 15.0
            d = nx * nx + ny * ny
            if d <= 1.0:
                # Check if on outer 1px edge of pot belly
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, 1)):
                    nnx = (x + ox - 15.5) / 11.8
                    nny = (y + oy - 10.5) / 15.0
                    if (y + oy >= 10) and (nnx * nnx + nny * nny > 1.0):
                        is_edge = True
                        break
                if is_edge:
                    put(px, x, y, kuro[0])
                else:
                    # Top-left cylindrical cast-iron shading
                    if -0.68 <= nx <= -0.35 and ny < 0.72:
                        col = kuro[5] if (-0.56 <= nx <= -0.44 and 0.25 <= ny <= 0.58) else kuro[4]
                    elif nx < -0.68:
                        col = kuro[3]
                    elif nx <= 0.15 and ny < 0.75:
                        col = kuro[3]
                    elif nx <= 0.52 and ny < 0.84:
                        col = kuro[2]
                    elif nx > 0.78 and ny < 0.65:
                        col = kuro[2]  # subtle right-edge rim bounce
                    else:
                        col = kuro[1]

                    # Decorative raised horizontal cast-iron waist band
                    band_d = ((x - 15.5) / 11.6) ** 2 + ((y - 12.6) / 5.7) ** 2
                    if y >= 14 and 0.86 <= band_d <= 1.04:
                        if nx < -0.2:
                            col = kuro[5]
                        elif nx < 0.35:
                            col = kuro[3]
                        else:
                            col = kuro[2]
                    elif y >= 15 and 1.04 < band_d <= 1.20:
                        col = kuro[1]

                    put(px, x, y, col)

    # Specular glint & rivets on pot front belly
    put(px, 9, 16, kuro[6])
    put(px, 9, 17, kuro[6])
    for rx, ry in ((9, 17), (15, 18), (22, 17)):
        put(px, rx, ry, kuro[5] if rx < 20 else kuro[3])
        put(px, rx, ry + 1, kuro[1])

    # 3. Three stubby iron feet (left, front-center, right)
    # Left foot: x=6..9, y=22..27
    for y in range(22, 28):
        for x in range(6, 10):
            if y == 27 or x == 6 or (x == 9 and y >= 24):
                put(px, x, y, kuro[0])
            elif x == 9 and y < 24:
                put(px, x, y, kuro[1])
            elif x == 7:
                put(px, x, y, kuro[4] if y < 26 else kuro[3])
            else:
                put(px, x, y, kuro[2])
    put(px, 7, 22, kuro[1])

    # Right foot: x=22..25, y=22..27
    for y in range(22, 28):
        for x in range(22, 26):
            if y == 27 or x == 25 or (x == 22 and y >= 24):
                put(px, x, y, kuro[0])
            elif x == 22 and y < 24:
                put(px, x, y, kuro[1])
            elif x == 23:
                put(px, x, y, kuro[3] if y == 23 else kuro[2])
            else:
                put(px, x, y, kuro[1])

    # Center-front stubby foot: x=14..17, y=24..29
    for y in range(24, 30):
        for x in range(14, 18):
            if y == 29 or x in (14, 17):
                if y == 24 and x == 14:
                    put(px, x, y, kuro[1])
                else:
                    put(px, x, y, kuro[0])
            elif y == 24:
                put(px, x, y, kuro[1] if x == 16 else kuro[2])
            elif x == 15:
                put(px, x, y, kuro[4] if y < 28 else kuro[3])
            else:
                put(px, x, y, kuro[2])

    # 4. Two square grips projecting from left and right of the rim
    # Left square grip: x=1..4, y=7..12
    for x in range(1, 5):
        put(px, x, 7, kuro[0])
        put(px, x, 12, kuro[0])
    for y in range(8, 12):
        put(px, 1, y, kuro[0])
    put(px, 2, 8, kuro[6])
    put(px, 3, 8, kuro[5])
    put(px, 4, 8, kuro[5])
    put(px, 2, 9, kuro[5])
    put(px, 2, 10, kuro[4])
    put(px, 3, 9, kuro[0])   # square loop opening
    put(px, 3, 10, kuro[1])
    put(px, 2, 11, kuro[4])
    put(px, 3, 11, kuro[4])
    put(px, 4, 11, kuro[3])

    # Right square grip: x=27..30, y=7..12
    for x in range(27, 31):
        put(px, x, 7, kuro[0])
        put(px, x, 12, kuro[0])
    for y in range(8, 12):
        put(px, 30, y, kuro[0])
    put(px, 27, 8, kuro[4])
    put(px, 28, 8, kuro[4])
    put(px, 29, 8, kuro[5])
    put(px, 29, 9, kuro[3])
    put(px, 29, 10, kuro[3])
    put(px, 28, 9, kuro[0])  # square loop opening
    put(px, 28, 10, kuro[1])
    put(px, 27, 11, kuro[2])
    put(px, 28, 11, kuro[3])
    put(px, 29, 11, kuro[2])

    # 5. Cast-iron top rim ellipse (center 15.5, 9.5; rx=12.0, ry=5.7)
    for y in range(3, 17):
        for x in range(3, 29):
            d_under = ((x - 15.5) / 12.0) ** 2 + ((y - 10.3) / 5.7) ** 2
            d_outer = ((x - 15.5) / 12.0) ** 2 + ((y - 9.5) / 5.7) ** 2
            if d_outer <= 1.0:
                # Check 1px outer perimeter of the rim ellipse
                edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if ((x + ox - 15.5) / 12.0) ** 2 + ((y + oy - 9.5) / 5.7) ** 2 > 1.0:
                        edge = True
                        break
                if edge:
                    # Blend seamlessly where square grips attach at y=8..11
                    if y in (8, 9, 10, 11) and x in (4, 27):
                        put(px, x, y, kuro[5] if x == 4 else kuro[3])
                    elif y >= 12:
                        put(px, x, y, kuro[0])
                    else:
                        put(px, x, y, kuro[0])
                else:
                    ang = math.atan2(y - 9.5, x - 15.5)
                    if -2.8 <= ang <= -0.9:
                        put(px, x, y, kuro[6] if -2.4 <= ang <= -1.6 else kuro[5])
                    elif ang < -2.8 or (0.8 <= ang <= 2.6):
                        put(px, x, y, kuro[5] if x < 14 else kuro[4])
                    else:
                        put(px, x, y, kuro[3])
            elif y >= 11 and d_under <= 1.02:
                # Dark shadow cast onto pot front right under overhanging rim
                if px[x, y][3] == 255:
                    put(px, x, y, kuro[0] if x >= 15 else kuro[1])

    # 6. Inner bowl wall, three stew wedges, and thick Y-shaped iron divider
    hx, hy = 15.5, 9.7
    ul_x, ul_y = 7.2, 6.3
    ur_x, ur_y = 23.8, 6.3
    dn_x, dn_y = 15.5, 14.3

    for y in range(5, 15):
        for x in range(5, 27):
            d_inner = ((x - 15.5) / 9.9) ** 2 + ((y - 9.6) / 4.4) ** 2
            if d_inner <= 1.0:
                # Inner 1px dark rim wall ring
                inner_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if ((x + ox - 15.5) / 9.9) ** 2 + ((y + oy - 9.6) / 4.4) ** 2 > 1.0:
                        inner_edge = True
                        break

                d_ul = dist_to_segment(x, y, hx, hy, ul_x, ul_y)
                d_ur = dist_to_segment(x, y, hx, hy, ur_x, ur_y)
                d_dn = dist_to_segment(x, y, hx, hy, dn_x, dn_y)
                d_y = min(d_ul, d_ur, d_dn)

                if d_y <= 0.72:
                    # Top ridge of the thick Y-shaped iron divider
                    put(px, x, y, kuro[6] if math.hypot(x - hx, y - hy) < 1.6 else kuro[5])
                elif inner_edge:
                    put(px, x, y, kuro[1])
                elif d_y <= 1.25:
                    # Dark vertical side walls of the thick Y-shaped divider
                    put(px, x, y, kuro[1] if y >= 9 else kuro[2])
                else:
                    # Back inner iron pot wall visible 1px above stew surface
                    d_stew = ((x - 15.5) / 9.6) ** 2 + ((y - 10.1) / 4.1) ** 2
                    if d_stew > 1.0 and y <= 7:
                        put(px, x, y, kuro[1] if x < 16 else kuro[2])
                        continue

                    # Classify pixel into one of the three stew wedges
                    ang = math.degrees(math.atan2(y - hy, x - hx))
                    # Ray angles: UL ~ -157.7 deg, UR ~ -22.3 deg, DN = +90.0 deg
                    if -157.7 <= ang <= -22.3:
                        # Top wedge: creamy golden chowder
                        if y <= 6 or d_y <= 1.8:
                            put(px, x, y, yellow[2])
                        elif (x + y) % 5 == 0:
                            put(px, x, y, yellow[4])
                        else:
                            put(px, x, y, yellow[3])
                    elif ang > 90.0 or ang < -157.7:
                        # Bottom-left wedge: rich crimson tomato-beef stew
                        if x <= 7 or d_y <= 1.8:
                            put(px, x, y, red[2])
                        elif (x * 3 + y) % 5 == 0:
                            put(px, x, y, red[4])
                        else:
                            put(px, x, y, red[3])
                    else:
                        # Bottom-right wedge: vibrant green herb-pea stew
                        if d_y <= 1.8 or x >= 24:
                            put(px, x, y, foliage[2])
                        elif (x + y * 2) % 5 == 0:
                            put(px, x, y, foliage[4])
                        else:
                            put(px, x, y, foliage[3])

    # Crisp hand-placed chunks & highlights inside each of the three stew wedges
    # Top wedge (golden chowder: cream potato chunks + herb fleck)
    put(px, 13, 7, cream[5])
    put(px, 14, 7, yellow[5])
    put(px, 18, 7, cream[4])
    put(px, 16, 7, foliage[3])
    put(px, 15, 8, yellow[4])

    # Bottom-left wedge (red beef stew: meat chunk, carrot, broth glint)
    put(px, 9, 10, orange[4])
    put(px, 10, 11, brick[2])
    put(px, 11, 11, brick[3])
    put(px, 12, 10, red[5])
    put(px, 12, 12, orange[3])

    # Bottom-right wedge (green herb stew: peas, dumpling chunks, highlight)
    put(px, 19, 10, moss[5])
    put(px, 21, 10, foliage[5])
    put(px, 20, 11, cream[4])
    put(px, 18, 12, foliage[5])
    put(px, 22, 11, moss[4])

    return img


def draw_spoon_bowl(px, cx: float, cy: float, rx: float, ry: float) -> None:
    """Draws an oversized carved oak spoon bowl with bright rim and concave scoop shading."""
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
    y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d = nx * nx + ny * ny
            if d <= 1.0:
                edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    enx = (x + ox - cx) / rx
                    eny = (y + oy - cy) / ry
                    if enx * enx + eny * eny > 1.0:
                        edge = True
                        break
                if edge:
                    put(px, x, y, wood[0])
                else:
                    # Inner concave scoop vs outer wooden spoon rim
                    inx = (x - cx) / max(1.2, rx - 1.5)
                    iny = (y - (cy + 0.35)) / max(1.2, ry - 1.5)
                    id2 = inx * inx + iny * iny
                    if id2 <= 1.0:
                        # Concave interior: top-left shaded by rim, bottom-right lit
                        light = inx * 0.65 + iny * 0.75
                        if light < -0.35:
                            put(px, x, y, cedar[1])
                        elif light < 0.08:
                            put(px, x, y, cedar[2])
                        elif light < 0.48:
                            put(px, x, y, cedar[3])
                        else:
                            put(px, x, y, cedar[5] if light > 0.78 else cedar[4])
                    else:
                        # Convex rounded rim of spoon bowl: top-left bright
                        rim_light = -nx * 0.7 - ny * 0.7
                        if rim_light > 0.45:
                            put(px, x, y, cedar[6])
                        elif rim_light > 0.0:
                            put(px, x, y, cedar[5])
                        elif rim_light > -0.45:
                            put(px, x, y, cedar[4])
                        else:
                            put(px, x, y, cedar[2])


def draw_bakers_sheaf_of_spoons() -> Image.Image:
    """32x32 chair: 3 oversized oak spoon bowls back, square seat, dark crossbar on handles behind front legs."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under front legs and rear spoon-handle base
    for y in range(27, 31):
        for x in range(4, 28):
            d_rear = ((x - 15.5) / 8.5) ** 2 + ((y - 28.0) / 1.6) ** 2
            d_fl = ((x - 6.5) / 2.8) ** 2 + ((y - 29.5) / 1.4) ** 2
            d_fr = ((x - 24.5) / 2.8) ** 2 + ((y - 29.5) / 1.4) ** 2
            d = min(d_rear, d_fl, d_fr)
            if d <= 0.58:
                put(px, x, y, asphalt[0])
            elif d <= 1.0:
                put(px, x, y, asphalt[1])

    # 2. Broad spoon handles descending below the seat in the rear (behind front legs)
    # Left broad handle shaft (x=9..12, y=22..28), Center (x=14..17, y=22..28), Right (x=19..22, y=22..28)
    handle_specs = [
        (9, 12, [wood[0], wood[4], wood[3], wood[0]]),
        (14, 17, [wood[0], wood[4], wood[3], wood[0]]),
        (19, 22, [wood[0], wood[3], wood[2], wood[0]]),
    ]
    for x_start, x_end, cols in handle_specs:
        for y in range(22, 29):
            for i, x in enumerate(range(x_start, x_end + 1)):
                if y == 28:
                    put(px, x, y, wood[0])
                elif y == 22:
                    put(px, x, y, wood[0] if i in (0, 3) else wood[1])
                else:
                    put(px, x, y, cols[i])

    # 3. Dark crossbar joining the three broad handles behind the front legs (x=8..23, y=24..26)
    for x in range(8, 24):
        put(px, x, 24, darkwood[0])
        put(px, x, 25, darkwood[4] if x < 18 else darkwood[3])
        put(px, x, 26, darkwood[2] if x < 18 else darkwood[1])
        put(px, x, 27, darkwood[0])
    # Visible oak joinery pegs pinning the crossbar to each broad handle
    for peg_x in (10, 15, 16, 20):
        put(px, peg_x, 25, cedar[5])
        put(px, peg_x, 26, darkwood[4])

    # 4. Upper spoon necks & three oversized oak spoon bowls forming scalloped chair back
    # Necks connecting bowls down to back of square seat (y=10..14)
    # Left spoon neck (x=7..10)
    for y in range(10, 15):
        put(px, 7, y, wood[0])
        put(px, 8, y, cedar[4])
        put(px, 9, y, cedar[3])
        put(px, 10, y, wood[0])
    # Right spoon neck (x=21..24)
    for y in range(10, 15):
        put(px, 21, y, wood[0])
        put(px, 22, y, cedar[3])
        put(px, 23, y, cedar[2])
        put(px, 24, y, wood[0])
    # Center spoon neck (x=14..17)
    for y in range(9, 15):
        put(px, 14, y, wood[0])
        put(px, 15, y, cedar[5] if y < 13 else cedar[4])
        put(px, 16, y, cedar[3])
        put(px, 17, y, wood[0])

    # Draw outer left and right spoon bowls first, then taller center spoon bowl overlapping by 1px
    draw_spoon_bowl(px, 8.0, 6.6, 4.1, 4.6)
    draw_spoon_bowl(px, 23.0, 6.6, 4.1, 4.6)
    draw_spoon_bowl(px, 15.5, 5.4, 4.5, 4.6)

    # Blend neck-to-bowl throat smoothly on each spoon so bowl flows into handle
    put(px, 8, 11, cedar[4])
    put(px, 9, 11, cedar[3])
    put(px, 22, 11, cedar[3])
    put(px, 23, 11, cedar[2])
    put(px, 15, 10, cedar[4])
    put(px, 16, 10, cedar[3])

    # 5. Square oak seat in 3/4 top-down view (top plane y=14..20, front thickness y=20..22)
    for y in range(14, 21):
        # Slight 3/4 perspective widening from x=6..25 at back (y=14) to x=5..26 at front (y=20)
        pad = 6 if y < 17 else 5
        left_x, right_x = pad, 31 - pad
        for x in range(left_x, right_x + 1):
            if y == 14:
                put(px, x, y, wood[0])
            elif x in (left_x, right_x):
                put(px, x, y, wood[0])
            elif y == 20:
                # Bright top-front bevel edge of the square seat
                put(px, x, y, cedar[6] if x < 17 else cedar[5])
            elif x == left_x + 1:
                put(px, x, y, cedar[5])
            elif y == 15:
                # Subtle contact shadow along back of seat below the spoon sheaf
                put(px, x, y, cedar[2] if x in (8, 9, 15, 16, 22, 23) else cedar[3])
            elif y == 17:
                # Crisp oak plank seam across the square seat
                put(px, x, y, cedar[3] if x < 20 else cedar[2])
            else:
                if x < 14:
                    put(px, x, y, cedar[5] if (x + y) % 5 == 0 else cedar[4])
                elif x < 21:
                    put(px, x, y, cedar[4])
                else:
                    put(px, x, y, cedar[3])

    # Front thickness apron of the square seat (y=21..22, x=5..26)
    for x in range(5, 27):
        if x in (5, 26):
            put(px, x, 21, wood[0])
        elif x < 14:
            put(px, x, 21, cedar[3])
        elif x < 21:
            put(px, x, 21, cedar[2])
        else:
            put(px, x, 21, cedar[1])
        put(px, x, 22, wood[0])

    # 6. Sturdy square oak front legs in foreground (left x=5..8, right x=23..26, y=22..30)
    for y in range(23, 31):
        # Left front leg
        if y == 30:
            for x in range(5, 9):
                put(px, x, y, wood[0])
        else:
            put(px, 5, y, wood[0])
            put(px, 6, y, cedar[5] if y < 27 else cedar[4])
            put(px, 7, y, cedar[3] if y < 28 else cedar[2])
            put(px, 8, y, wood[0])

        # Right front leg
        if y == 30:
            for x in range(23, 27):
                put(px, x, y, wood[0])
        else:
            put(px, 23, y, wood[0])
            put(px, 24, y, cedar[4] if y < 26 else cedar[3])
            put(px, 25, y, cedar[2] if y < 28 else cedar[1])
            put(px, 26, y, wood[0])

    return img


def draw_cider_bottle_candle_log() -> Image.Image:
    """32x32 broad green cider bottle inside split oak block, protruding neck, candlelit belly in wide notch."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    green = PAL["green"]
    foliage = PAL["foliage"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    glass = PAL["glass"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the split oak block
    for y in range(26, 31):
        for x in range(3, 29):
            d = ((x - 15.5) / 12.2) ** 2 + ((y - 28.0) / 2.5) ** 2
            if d <= 0.62:
                put(px, x, y, asphalt[0])
            elif d <= 1.0:
                put(px, x, y, asphalt[1])

    # 2. Split oak block body (outer bark cylinder + lower base cradle y=11..29, x=4..27)
    for y in range(11, 30):
        # Bottom curve of stump centered at (15.5, 25.6), rx=11.6, ry=3.8
        for x in range(4, 28):
            in_cyl = True
            if y > 25:
                if ((x - 15.5) / 11.6) ** 2 + ((y - 25.6) / 3.8) ** 2 > 1.0:
                    in_cyl = False
            if not in_cyl:
                continue

            # Wide front notch carved open at x=10..21, y=12..25
            if 10 <= x <= 21 and 12 <= y <= 25:
                continue

            # Check outer silhouette outline of the oak stump
            is_outer_edge = (x == 4 or x == 27)
            if y > 25:
                for ox, oy in ((-1, 0), (1, 0), (0, 1)):
                    if (x + ox < 4) or (x + ox > 27) or (
                        ((x + ox - 15.5) / 11.6) ** 2 + ((y + oy - 25.6) / 3.8) ** 2 > 1.0
                    ):
                        is_outer_edge = True
                        break

            if is_outer_edge:
                put(px, x, y, darkwood[0])
            elif y == 26 and 9 <= x <= 22:
                # Cut oak floor shelf of the front notch supporting the bottle
                if x == 15:
                    put(px, x, y, darkwood[0])  # central split seam
                elif x < 15:
                    put(px, x, y, cedar[4])
                else:
                    put(px, x, y, cedar[5] if x == 16 else cedar[3])
            elif y >= 27 and x == 15:
                # Vertical cleft/split seam down the bottom center of the split oak block
                put(px, x, y, darkwood[0])
            elif y >= 27 and x == 16:
                put(px, x, y, wood[4])
            elif x in (8, 9) and 13 <= y <= 25:
                # Left inner split-wood wall of the wide front notch, warmed by candlelight
                if x == 9:
                    if 16 <= y <= 22:
                        put(px, x, y, orange[4] if 18 <= y <= 20 else cedar[6])
                    else:
                        put(px, x, y, cedar[4])
                else:
                    put(px, x, y, cedar[4] if 16 <= y <= 22 else cedar[3])
            elif x in (22, 23) and 13 <= y <= 25:
                # Right inner split-wood wall facing top-left light and candlelight
                if x == 22:
                    if 16 <= y <= 22:
                        put(px, x, y, cedar[6] if 17 <= y <= 20 else orange[4])
                    else:
                        put(px, x, y, cedar[5])
                else:
                    put(px, x, y, cedar[4] if 15 <= y <= 23 else cedar[3])
            else:
                # Rough vertical oak bark texture on left (lit) and right (shaded) flanks
                if x < 10:
                    ridge = (x * 3 + y // 3) % 4
                    if ridge == 0:
                        put(px, x, y, darkwood[2])
                    elif ridge == 1:
                        put(px, x, y, wood[4])
                    else:
                        put(px, x, y, wood[3])
                elif x > 21:
                    ridge = (x * 2 + y // 3) % 4
                    if ridge == 0:
                        put(px, x, y, darkwood[1])
                    elif ridge == 1:
                        put(px, x, y, wood[2])
                    else:
                        put(px, x, y, darkwood[2])
                else:
                    # Lower front bark below the notch (y=27..28)
                    put(px, x, y, wood[3] if x < 15 else darkwood[2])

    # 3. 3/4 Top cut end-grain plane of the split oak block (center 15.5, 11.2; rx=11.5, ry=4.1)
    for y in range(7, 16):
        for x in range(4, 28):
            # Front center of top ellipse opens into the wide front notch
            if 10 <= x <= 21 and y >= 12:
                continue
            d_top = ((x - 15.5) / 11.5) ** 2 + ((y - 11.2) / 4.1) ** 2
            if d_top <= 1.0:
                edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if ((x + ox - 15.5) / 11.5) ** 2 + ((y + oy - 11.2) / 4.1) ** 2 > 1.0:
                        edge = True
                        break
                d_hole = ((x - 15.5) / 6.3) ** 2 + ((y - 11.3) / 2.4) ** 2
                if edge:
                    put(px, x, y, darkwood[0] if y <= 11 else wood[1])
                elif d_hole <= 1.0:
                    # Hollowed interior cavity around the bottle shoulders
                    put(px, x, y, darkwood[1] if x < 16 else darkwood[2])
                elif d_top >= 0.78:
                    # Outer bark bevel around top plane
                    put(px, x, y, wood[3] if x < 16 else wood[2])
                else:
                    # Split crack at rear center (x=15, y=8) + cut oak growth rings
                    if x == 15 and y <= 9:
                        put(px, x, y, wood[2])
                    elif 0.36 <= d_top <= 0.50:
                        put(px, x, y, cedar[4] if x < 17 else cedar[3])
                    else:
                        if x < 13 and y <= 12:
                            put(px, x, y, cedar[6])
                        elif x < 19:
                            put(px, x, y, cedar[5])
                        else:
                            put(px, x, y, cedar[4])

    # Crisp split-edge outlines framing the front notch jaws
    for y in range(13, 26):
        put(px, 7, y, wood[1] if y % 3 else darkwood[1])
        put(px, 24, y, darkwood[1])

    # 4. Broad green cider bottle sitting inside the oak block, neck protruding above stump
    # Bottle profile half-widths from y=1 (rolled mouth) down to y=25 (bottle base in notch)
    bottle_spans = {
        1: (14, 17),
        2: (12, 19),
        3: (12, 19),
        4: (13, 18),
        5: (13, 18),
        6: (13, 18),
        7: (13, 18),
        8: (12, 19),
        9: (11, 20),
        10: (10, 21),
        11: (10, 21),
        12: (10, 21),
        13: (10, 21),
        14: (10, 21),
        15: (10, 21),
        16: (10, 21),
        17: (10, 21),
        18: (10, 21),
        19: (10, 21),
        20: (10, 21),
        21: (10, 21),
        22: (10, 21),
        23: (10, 21),
        24: (10, 21),
        25: (11, 20),
    }

    flame_cx, flame_cy = 15.5, 18.0

    for y, (lx, rx) in bottle_spans.items():
        for x in range(lx, rx + 1):
            # Bottle outline in darkest green ramp shade green[0]
            if y == 1 or y == 25 or x in (lx, rx):
                put(px, x, y, green[0])
                continue

            # Rolled lip / mouth opening at top of protruding neck (y=2..3)
            if y == 2:
                if 14 <= x <= 17:
                    # Open bottle bore with warm upward candle glow hint
                    put(px, x, y, orange[1] if x in (15, 16) else green[1])
                elif x == 13:
                    put(px, x, y, green[5])
                else:
                    put(px, x, y, green[3])
                continue
            if y == 3:
                if x <= 14:
                    put(px, x, y, green[5])
                elif x <= 16:
                    put(px, x, y, green[4])
                else:
                    put(px, x, y, green[2])
                continue

            # Protruding neck (y=4..7) & upper shoulders (y=8..11)
            if y <= 11:
                rel = (x - lx) / float(rx - lx)
                if rel <= 0.25:
                    put(px, x, y, green[5] if y in (5, 9, 10) else green[4])
                elif rel <= 0.52:
                    put(px, x, y, green[3])
                elif rel <= 0.78:
                    put(px, x, y, green[2])
                else:
                    put(px, x, y, green[1])
                continue

            # Exposed broad glass belly (y=12..24) lit from within by the candle
            df = math.hypot(x - flame_cx, (y - flame_cy) * 0.92)
            if df <= 2.3:
                col = foliage[6]
            elif df <= 3.5:
                col = foliage[5]
            elif df <= 4.7:
                col = green[3]
            elif x <= 13:
                col = green[2]
            elif x >= 19:
                col = green[1] if x == 20 else green[2]
            else:
                col = green[2]
            put(px, x, y, col)

    # 5. Interior wax candle stub, wick, flame, and crisp exterior glass highlights
    # Wax candle stub resting at bottom inside the green glass belly (x=14..17, y=21..24)
    for y in range(21, 25):
        for x in range(14, 18):
            if y == 24:
                put(px, x, y, foliage[3] if x < 17 else green[2])
            elif y == 21:
                put(px, x, y, cream[4] if x in (15, 16) else yellow[3])
            elif x == 14:
                put(px, x, y, yellow[3])
            elif x in (15, 16):
                put(px, x, y, cream[4] if y == 22 else yellow[3])
            else:
                put(px, x, y, straw[3])

    # Candle wick & bright teardrop candle flame inside belly
    put(px, 15, 20, orange[2])
    put(px, 15, 16, orange[4])
    put(px, 15, 17, yellow[4])
    put(px, 16, 17, orange[4])
    put(px, 15, 18, yellow[5])
    put(px, 16, 18, yellow[5])
    put(px, 15, 19, yellow[5])
    put(px, 16, 19, yellow[4])

    # Specular glass highlights along top-left shoulder and curved bottle belly
    put(px, 12, 10, green[5])
    put(px, 11, 11, green[5])
    put(px, 11, 12, glass[6])
    put(px, 11, 13, glass[6])
    for y in range(14, 20):
        put(px, 11, y, green[5] if y < 18 else green[4])
    # Subtle glass rim reflection on lower-right belly interior
    put(px, 19, 19, green[3])
    put(px, 19, 20, green[3])
    put(px, 19, 21, green[3])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-tavern-soup-flight": draw_tavern_soup_flight(),
        "fa-bakers-sheaf-of-spoons": draw_bakers_sheaf_of_spoons(),
        "fa-cider-bottle-candle-log": draw_cider_bottle_candle_log(),
    }

    # Verify draw operations compatibility (ImageDraw imported & supported)
    _ = ImageDraw

    for sprite_id, sprite_img in sprites.items():
        validate_sprite(sprite_img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()