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
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def get(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: out-of-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_pie_peel_barrow():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    INK = PAL["ink"]
    RED = PAL["red"]
    STEEL = PAL["steel"]
    WOOD = PAL["wood"]
    DARKWOOD = PAL["darkwood"]
    ORANGE = PAL["orange"]
    YELLOW = PAL["yellow"]

    # 1. Ground contact shadows (under red wheel and sloping handle floor tip)
    for y in range(28, 31):
        for x in range(9, 25):
            d2 = ((x - 16.8) / 7.4) ** 2 + ((y - 29.0) / 1.55) ** 2
            if d2 <= 1.0:
                put(img, x, y, INK[0] if d2 <= 0.45 else INK[1])
        for x in range(40, 47):
            d2 = ((x - 43.6) / 3.1) ** 2 + ((y - 29.0) / 1.45) ** 2
            if d2 <= 1.0:
                put(img, x, y, INK[0] if d2 <= 0.45 else INK[1])

    # 2. Rear wooden axle bracket behind wheel
    draw.rectangle([18, 19, 20, 23], fill=DARKWOOD[1], outline=DARKWOOD[0])

    # 3. Red wooden wheel under peel (3/4 depth rim on right + spoked front face)
    for y in range(17, 30):
        for x in range(11, 25):
            d = math.hypot(x - 17.6, y - 23.0)
            if d <= 6.15:
                put(img, x, y, RED[0] if d >= 5.15 else RED[1])

    for y in range(17, 30):
        for x in range(10, 23):
            dx = x - 16.0
            dy = y - 23.0
            d = math.hypot(dx, dy)
            if d <= 6.15:
                if d >= 5.15:
                    put(img, x, y, RED[0])
                elif d >= 3.55:
                    lit = -dx - dy
                    if lit > 3.5:
                        col = RED[5]
                    elif lit > 1.0:
                        col = RED[4]
                    elif lit > -2.0:
                        col = RED[3]
                    else:
                        col = RED[2]
                    if y <= 22:
                        col = RED[1] if col in (RED[2], RED[3]) else RED[2]
                    put(img, x, y, col)
                elif d <= 1.55:
                    if d >= 1.15:
                        put(img, x, y, STEEL[0])
                    else:
                        put(img, x, y, STEEL[5] if (dx <= 0 and dy <= 0) else STEEL[3])
                else:
                    # 4 cardinal wooden spokes + recessed dark wheel cutouts
                    if abs(dx) < 0.5 or abs(dy) < 0.5:
                        spoke_col = RED[4] if (dx + dy <= 0) else RED[3]
                        if y <= 21:
                            spoke_col = RED[2]
                        put(img, x, y, spoke_col)
                    elif d >= 2.95:
                        put(img, x, y, RED[0])
                    else:
                        put(img, x, y, DARKWOOD[0])

    # Front wooden fork strut attaching peel underside to wheel axle
    fork_pts = [(12, 20), (13, 20), (15, 22), (14, 23), (12, 21)]
    draw.polygon(fork_pts, fill=WOOD[3], outline=WOOD[0])
    put(img, 13, 21, WOOD[4])
    put(img, 14, 22, WOOD[3])
    put(img, 16, 23, STEEL[5])

    # 4. Broad baker's peel blade (x = 2..28)
    def peel_half_h(x):
        if x == 2:
            return 2.0
        if x == 3:
            return 3.2
        if x == 4:
            return 4.1
        if x == 5:
            return 4.7
        if 6 <= x <= 23:
            return 5.0
        if x == 24:
            return 4.6
        if x == 25:
            return 4.0
        if x == 26:
            return 3.3
        if x == 27:
            return 2.6
        return 2.0

    for x in range(2, 29):
        hh = peel_half_h(x)
        yt = int(round(15.0 - hh))
        yb = int(round(15.0 + hh))
        thick = 1 if x <= 3 else 2

        if x == 2:
            for y in range(yt, yb + thick + 1):
                put(img, x, y, WOOD[0])
            for y in range(yt + 1, yb):
                put(img, x, y, WOOD[5])
            continue

        put(img, x, yt, WOOD[0])
        for y in range(yt + 1, yb):
            if x <= 5:
                col = WOOD[6] if y <= 16 else WOOD[5]
            else:
                col = WOOD[5] if y <= 14 else WOOD[4]
            # Subtle horizontal paddle wood grain
            if y == 11 and 7 <= x <= 14:
                col = WOOD[6]
            elif y == 18 and 7 <= x <= 23:
                col = WOOD[3]
            elif y == 14 and 22 <= x <= 27:
                col = WOOD[3]
            put(img, x, y, col)

        if thick == 1:
            put(img, x, yb, WOOD[3])
            put(img, x, yb + 1, WOOD[0])
        else:
            put(img, x, yb, WOOD[3] if x < 21 else WOOD[2])
            put(img, x, yb + 1, WOOD[2] if x < 20 else WOOD[1])
            put(img, x, yb + 2, WOOD[0])

    # Seal curved shoulder outlines on peel blade
    for x in range(3, 28):
        hh = peel_half_h(x)
        yt = int(round(15.0 - hh))
        hh_prev = peel_half_h(x - 1)
        yt_prev = int(round(15.0 - hh_prev))
        for y in range(min(yt, yt_prev), max(yt, yt_prev) + 1):
            if y < max(yt, yt_prev):
                put(img, x if yt < yt_prev else x - 1, y, WOOD[0])

    # 5. Long peel handle sloping back down to the floor (x = 28..45)
    for x in range(28, 46):
        t = (x - 28) / 17.0
        yc = 15.0 + t * 11.4
        y0 = int(round(yc - 2.0))
        if x == 45:
            for dy in range(1, 4):
                put(img, x, y0 + dy, WOOD[0])
        else:
            put(img, x, y0, WOOD[0])
            put(img, x, y0 + 1, WOOD[6] if x < 36 else WOOD[5])
            put(img, x, y0 + 2, WOOD[4] if x < 41 else WOOD[3])
            put(img, x, y0 + 3, WOOD[2] if x < 41 else WOOD[1])
            put(img, x, y0 + 4, WOOD[0])

    # Cast shadow of deep pie onto peel top surface
    for y in range(11, 20):
        for x in range(7, 27):
            d2 = ((x - 16.6) / 9.0) ** 2 + ((y - 15.4) / 3.9) ** 2
            if d2 <= 1.0 and get(img, x, y)[3] == 255:
                cur = get(img, x, y)
                if cur in (WOOD[4], WOOD[5], WOOD[6]):
                    put(img, x, y, WOOD[2] if d2 > 0.72 else WOOD[1])

    # 6. Deep oval pie: fluted vertical golden-brown pastry side walls
    for x in range(8, 25):
        nx = (x - 16.0) / 8.3
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_bot = int(round(14.7 + 3.4 * arc))
        y_top_wall = int(round(9.2 + 3.3 * arc))
        for y in range(y_top_wall, y_bot + 1):
            if x in (8, 24) or y == y_bot:
                put(img, x, y, ORANGE[0])
            else:
                flute = (x % 2 == 0)
                if x < 13:
                    col = ORANGE[4] if flute else ORANGE[3]
                elif x < 19:
                    col = ORANGE[3] if flute else ORANGE[2]
                else:
                    col = ORANGE[2] if flute else ORANGE[1]
                if y == y_bot - 1:
                    col = ORANGE[2] if col in (ORANGE[3], ORANGE[4]) else ORANGE[1]
                put(img, x, y, col)

    # 7. Deep oval pie: crimped top rim and golden domed crust
    for y in range(5, 14):
        for x in range(7, 26):
            nx = (x - 16.0) / 8.6
            ny = (y - 9.1) / 4.0
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                if r2 >= 0.78:
                    put(img, x, y, ORANGE[0])
                elif r2 >= 0.48:
                    crimp = ((x + y) % 2 == 0)
                    if nx + ny < -0.2:
                        col = YELLOW[4] if crimp else ORANGE[4]
                    elif nx + ny < 0.35:
                        col = ORANGE[4] if crimp else ORANGE[3]
                    else:
                        col = ORANGE[3] if crimp else ORANGE[2]
                    put(img, x, y, col)
                elif r2 >= 0.38:
                    put(img, x, y, ORANGE[2] if (nx + ny < 0.2) else ORANGE[1])
                else:
                    if nx + ny < -0.15:
                        col = ORANGE[4]
                    elif nx + ny < 0.25:
                        col = ORANGE[3]
                    else:
                        col = ORANGE[2]
                    put(img, x, y, col)

    # Steam vents in top crust
    put(img, 10, 9, ORANGE[0])
    put(img, 10, 10, ORANGE[4])
    put(img, 21, 7, ORANGE[0])
    put(img, 21, 8, ORANGE[4])

    # 8. Raised leaf of pastry crust on top of the pie
    leaf_shadow = [
        (13, 10), (14, 11), (15, 11), (16, 11), (17, 11), (18, 10), (19, 10), (20, 10)
    ]
    for lx, ly in leaf_shadow:
        put(img, lx, ly, ORANGE[1])

    leaf_pixels = [
        # Upper scalloped leaf lobes
        (14, 7, YELLOW[5]), (15, 7, YELLOW[4]), (16, 7, YELLOW[5]), (17, 7, YELLOW[4]),
        # Pointed tip, upper body, and central vein
        (12, 8, YELLOW[5]), (13, 8, YELLOW[5]), (14, 8, ORANGE[3]), (15, 8, YELLOW[5]),
        (16, 8, ORANGE[3]), (17, 8, YELLOW[4]), (18, 8, YELLOW[4]),
        # Lower body, vein, and stem
        (13, 9, YELLOW[4]), (14, 9, YELLOW[4]), (15, 9, ORANGE[5]), (16, 9, YELLOW[4]),
        (17, 9, ORANGE[3]), (18, 9, ORANGE[4]), (19, 9, ORANGE[3]), (20, 9, ORANGE[2]),
        # Lower scalloped leaf lobes
        (14, 10, ORANGE[4]), (15, 10, YELLOW[4]), (16, 10, ORANGE[4]), (17, 10, YELLOW[4]),
    ]
    for lx, ly, lcol in leaf_pixels:
        put(img, lx, ly, lcol)

    return img


def draw_onion_braid_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    INK = PAL["ink"]
    WOOD = PAL["wood"]
    CEDAR = PAL["cedar"]
    GREEN = PAL["green"]
    CREAM = PAL["cream"]

    # 1. Soft opaque tripod contact shadow under the three legs
    for y in range(25, 31):
        for x in range(4, 27):
            d2 = ((x - 15.0) / 11.2) ** 2 + ((y - 27.8) / 2.4) ** 2
            if d2 <= 1.0:
                put(img, x, y, INK[1])
    for fx, fy in [(7, 27), (15, 29), (23, 27)]:
        for dx in range(-2, 3):
            put(img, fx + dx, fy, INK[0])
            if abs(dx) <= 1:
                put(img, fx + dx, fy + 1, INK[0])

    # 2. Three turned oak legs carved into stacked onion bulbs
    def draw_onion_leg(cx, y_start, darker=False):
        w0 = WOOD[0]
        w1 = WOOD[1]
        w2 = WOOD[1] if darker else WOOD[2]
        w3 = WOOD[2] if darker else WOOD[3]
        w4 = WOOD[3] if darker else WOOD[4]
        w5 = WOOD[4] if darker else WOOD[5]
        glint = WOOD[6] if darker else CEDAR[5]

        rows = [
            [-1, [w0, w1, w0]],                          # dy=0: tucked neck
            [-2, [w0, w4, w3, w2, w0]],                  # dy=1: bulb 1 upper taper
            [-3, [w0, w5, glint, w5, w3, w2, w0]],       # dy=2: bulb 1 plump upper belly
            [-3, [w0, w4, w5, w4, w3, w1, w0]],          # dy=3: bulb 1 plump lower belly
            [-2, [w0, w3, w4, w2, w0]],                  # dy=4: bulb 1 lower taper
            [-1, [w0, w1, w0]],                          # dy=5: pinched lathe collar
            [-2, [w0, w5, w4, w2, w0]],                  # dy=6: bulb 2 upper taper
            [-3, [w0, w5, glint, w5, w3, w2, w0]],       # dy=7: bulb 2 plump upper belly
            [-3, [w0, w4, w5, w4, w3, w1, w0]],          # dy=8: bulb 2 plump lower belly
            [-2, [w0, w3, w4, w2, w0]],                  # dy=9: bulb 2 lower taper
            [-1, [w0, w1, w0]],                          # dy=10: pinched lathe collar
            [-2, [w0, w5, w4, w2, w0]],                  # dy=11: bulb 3 turned foot upper
            [-2, [w0, w3, w3, w1, w0]],                  # dy=12: bulb 3 turned foot lower
            [-1, [w0, w0, w0]],                          # dy=13: floor tip
        ]
        for dy, (ox, cols) in enumerate(rows):
            for i, c in enumerate(cols):
                put(img, cx + ox + i, y_start + dy, c)

    draw_onion_leg(7, 14, darker=False)
    draw_onion_leg(23, 14, darker=True)
    draw_onion_leg(15, 16, darker=False)

    # 3. Deep green curved apron beneath the round seat
    for x in range(5, 26):
        nx = (x - 15.0) / 10.2
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_bot = int(round(13.1 + 3.0 * arc))
        y_top = int(round(8.8 + 2.8 * arc))
        for y in range(y_top, y_bot + 1):
            if x in (5, 25) or y == y_bot:
                put(img, x, y, GREEN[0])
            else:
                if x <= 8:
                    col = GREEN[3]
                elif x <= 13:
                    col = GREEN[4] if (y == y_bot - 2 and x % 2 == 1) else GREEN[3]
                elif x <= 18:
                    col = GREEN[3] if (y == y_bot - 2 and x % 2 == 1) else GREEN[2]
                else:
                    col = GREEN[1]
                if y == y_bot - 1 and 6 < x < 24:
                    col = GREEN[2] if x < 14 else GREEN[1]
                put(img, x, y, col)

    # Cast shadow under overhanging pale seat onto top of green apron
    for x in range(6, 25):
        nx = (x - 15.0) / 12.0
        y_rim_bot = int(round(8.3 + 4.3 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        if get(img, x, y_rim_bot + 1)[3] == 255:
            put(img, x, y_rim_bot + 1, GREEN[0])
        if get(img, x, y_rim_bot + 2)[3] == 255 and x > 14:
            put(img, x, y_rim_bot + 2, GREEN[1])

    # 4. Molded overhanging rim of pale oak seat (2px front thickness)
    for y in range(4, 14):
        for x in range(3, 28):
            nx = (x - 15.0) / 12.0
            ny = (y - 8.3) / 4.3
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                if r2 >= 0.82 or x in (3, 27):
                    put(img, x, y, CREAM[0])
                else:
                    if x < 10:
                        col = CREAM[3]
                    elif x < 18:
                        col = CREAM[2]
                    else:
                        col = CREAM[1]
                    put(img, x, y, col)

    # 5. Pale round oak seat top plane (y = 2..11, ~36% of stool height)
    for y in range(2, 12):
        for x in range(3, 28):
            nx = (x - 15.0) / 12.0
            ny = (y - 6.4) / 4.2
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                if r2 >= 0.81 or x in (3, 27):
                    if ny > 0.35 and 4 < x < 26 and get(img, x, y + 1)[3] == 255:
                        put(img, x, y, CREAM[2] if x < 16 else CREAM[1])
                    else:
                        put(img, x, y, CREAM[0])
                else:
                    lit = -nx * 0.65 - ny * 0.9
                    if lit > 0.55:
                        col = CREAM[6]
                    elif lit > 0.12:
                        col = CREAM[5]
                    elif lit > -0.38:
                        col = CREAM[4]
                    else:
                        col = CREAM[3]
                    # Subtle scrubbed oak plank grain on pale seat top
                    if y == 5 and 7 <= x <= 21 and (x % 5 != 0):
                        col = CREAM[4] if col in (CREAM[5], CREAM[6]) else CREAM[3]
                    elif y == 8 and 6 <= x <= 23 and (x % 6 != 2):
                        col = CREAM[3] if col == CREAM[4] else CREAM[2]
                    put(img, x, y, col)

    return img


def draw_bottle_tilt_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    INK = PAL["ink"]
    CEDAR = PAL["cedar"]
    DARKWOOD = PAL["darkwood"]
    FLOORWOOD = PAL["floorwood"]
    YELLOW = PAL["yellow"]
    STEEL = PAL["steel"]

    # 1. Opaque ground contact shadow under front and wedge right base
    for x in range(3, 26):
        put(img, x, 29, INK[0] if 4 <= x <= 24 else INK[1])
        if 4 <= x <= 24:
            put(img, x, 30, INK[1])
    for sx, sy in [(25, 28), (26, 28), (26, 27), (27, 27), (27, 26), (28, 26)]:
        put(img, sx, sy, INK[0] if sx <= 26 else INK[1])

    # 2. High back oak rim and dark open high interior cavity (y = 4..15)
    for x in range(6, 28):
        put(img, x, 4, CEDAR[0])
        if 7 <= x <= 26:
            put(img, x, 5, CEDAR[5] if x < 20 else CEDAR[4])
        else:
            put(img, x, 5, CEDAR[0])

    for y in range(6, 16):
        for x in range(4, 26):
            if y <= 7:
                col = DARKWOOD[2]
            elif y == 8:
                col = DARKWOOD[1]
            else:
                col = DARKWOOD[0]
            # Angled inner cradle dividers between bottles
            if y >= 9 and x in (11, 17):
                col = DARKWOOD[1]
            put(img, x, y, col)

    # 3. Three empty brown glass bottles nestled at the same angle,
    #    broad necks and hollow open mouths protruding above the low front lip (y=15)
    fw0, fw1, fw2, fw3, fw4 = (
        FLOORWOOD[0],
        FLOORWOOD[1],
        FLOORWOOD[2],
        FLOORWOOD[3],
        FLOORWOOD[4],
    )
    dw0 = DARKWOOD[0]
    spec = YELLOW[5]

    for bx in (7, 13, 19):
        bottle_rows = [
            # (y, x_offset, pixel_colors)
            (6, 1, [fw0, fw3, fw2, fw0]),                  # open mouth upper rim
            (7, 1, [fw0, dw0, dw0, fw0]),                  # empty dark hollow mouth
            (8, 0, [fw0, spec, fw4, fw3, fw0]),            # flared broad lip collar
            (9, 1, [fw0, fw4, fw2, fw0]),                  # broad neck upper
            (10, 0, [fw0, spec, fw3, fw0]),                # broad neck mid
            (11, 0, [fw0, fw4, fw2, fw0]),                 # broad neck lower
            (12, -1, [fw0, spec, fw4, fw2, fw0]),          # rounded bottle shoulder
            (13, -2, [fw0, fw4, spec, fw3, fw1, fw0]),     # plump brown body upper
            (14, -2, [fw0, fw3, spec, fw4, fw2, fw0]),     # plump brown body lower
            (15, -2, [fw0, fw3, fw4, fw3, fw1, fw0]),      # tucked behind front lip
        ]
        for by, ox, cols in bottle_rows:
            for i, c in enumerate(cols):
                put(img, bx + ox + i, by, c)

    # 4. Left sloped oak wedge side rail (sloping from (6,4) down-left to (3,15))
    left_rail = [
        (4, 6, [CEDAR[0]]),
        (5, 6, [CEDAR[0], CEDAR[5]]),
        (6, 5, [CEDAR[0], CEDAR[6], CEDAR[3]]),
        (7, 5, [CEDAR[0], CEDAR[6], CEDAR[3]]),
        (8, 4, [CEDAR[0], CEDAR[6], CEDAR[3]]),
        (9, 4, [CEDAR[0], CEDAR[6], CEDAR[3]]),
        (10, 4, [CEDAR[0], CEDAR[6], CEDAR[3]]),
        (11, 3, [CEDAR[0], CEDAR[6], CEDAR[0]]),
        (12, 3, [CEDAR[0], CEDAR[6]]),
        (13, 3, [CEDAR[0], CEDAR[6]]),
        (14, 3, [CEDAR[0], CEDAR[6]]),
    ]
    for ry, rx0, cols in left_rail:
        for i, c in enumerate(cols):
            put(img, rx0 + i, ry, c)

    # 5. Right wedge-shaped oak side panel (tall 22px high back sloping down to 14px front)
    right_top_rail = [
        (5, 25, [CEDAR[0], CEDAR[4], CEDAR[0]]),
        (6, 25, [CEDAR[0], CEDAR[4], CEDAR[0]]),
        (7, 25, [CEDAR[0], CEDAR[4], CEDAR[0]]),
        (8, 24, [CEDAR[0], CEDAR[4], CEDAR[2], CEDAR[0]]),
        (9, 24, [CEDAR[0], CEDAR[4], CEDAR[2], CEDAR[0]]),
        (10, 24, [CEDAR[0], CEDAR[4], CEDAR[2], CEDAR[0]]),
        (11, 24, [CEDAR[0], CEDAR[4], CEDAR[2], CEDAR[0]]),
        (12, 23, [CEDAR[0], CEDAR[4], CEDAR[2], CEDAR[2], CEDAR[0]]),
        (13, 23, [CEDAR[0], CEDAR[4], CEDAR[2], CEDAR[2], CEDAR[0]]),
        (14, 23, [CEDAR[0], CEDAR[4], CEDAR[2], CEDAR[2], CEDAR[0]]),
    ]
    for ry, rx0, cols in right_top_rail:
        for i, c in enumerate(cols):
            put(img, rx0 + i, ry, c)

    for y in range(15, 29):
        put(img, 24, y, CEDAR[0])
        if y <= 27:
            put(img, 25, y, CEDAR[0] if y == 27 else (CEDAR[1] if y == 21 else CEDAR[2]))
        if y <= 26:
            put(img, 26, y, CEDAR[0] if y == 26 else (CEDAR[1] if y in (20, 14) else CEDAR[2]))
        if y <= 25:
            put(img, 27, y, CEDAR[0])

    # 6. Low front oak lip (y = 15..16) and planked front oak face (y = 17..28)
    for x in range(3, 25):
        if x in (3, 24):
            put(img, x, 15, CEDAR[0])
            put(img, x, 16, CEDAR[0])
        else:
            put(img, x, 15, CEDAR[6] if x < 14 else CEDAR[5])
            put(img, x, 16, CEDAR[2] if x < 17 else CEDAR[1])

    for y in range(17, 29):
        for x in range(3, 25):
            if x in (3, 24) or y == 28:
                put(img, x, y, CEDAR[0])
            elif y == 22:
                put(img, x, y, CEDAR[1])
            elif y in (17, 23):
                put(img, x, y, CEDAR[5] if x < 15 else CEDAR[4])
            else:
                col = CEDAR[4] if x < 16 else CEDAR[3]
                # Oak wood grain streaks
                if (y == 19 and x in (9, 10, 11, 19, 20)) or (
                    y == 25 and x in (7, 8, 15, 16, 17)
                ):
                    col = CEDAR[3] if col == CEDAR[4] else CEDAR[2]
                put(img, x, y, col)

    # 7. Wrought-iron corner straps reinforcing the cellar oak bin
    for by in (18, 25):
        # Front-left strap
        for bx in (4, 5, 6):
            put(img, bx, by, STEEL[3] if bx == 4 else STEEL[2])
            put(img, bx, by + 1, STEEL[0])
        put(img, 6, by, STEEL[0])
        put(img, 5, by, STEEL[5])
        # Front-right strap wrapping onto right wedge panel
        for bx in (21, 22, 23):
            put(img, bx, by, STEEL[2])
            put(img, bx, by + 1, STEEL[0])
        put(img, 21, by, STEEL[0])
        put(img, 22, by, STEEL[4])
        put(img, 25, by - 1, STEEL[1])
        put(img, 25, by, STEEL[0])

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tavern-pie-peel-barrow", (48, 32), draw_pie_peel_barrow()),
        ("fa-tavern-onion-braid-stool", (32, 32), draw_onion_braid_stool()),
        ("fa-cellar-bottle-tilt-bin", (32, 32), draw_bottle_tilt_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()