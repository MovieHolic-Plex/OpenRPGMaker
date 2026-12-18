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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def validate_sprite(img, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid mode {img.mode}, expected RGBA")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"Invalid size {img.size}, expected {(expected_w, expected_h)}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_mailbag():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    blue = PAL["blue"]
    wood = PAL["wood"]
    red = PAL["red"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    ink = PAL["ink"]

    # Soft opaque ground contact shadow
    draw.rectangle([4, 28, 27, 29], fill=ink[1])
    draw.rectangle([5, 29, 26, 29], fill=ink[0])
    draw.rectangle([7, 30, 24, 30], fill=ink[1])

    # Horizontal bounds of the broad mailbag per row (y = 4..28)
    bounds = {
        4: (8, 23),
        5: (6, 25),
        6: (5, 26),
        7: (4, 27),
        8: (4, 27),
        9: (4, 27),
        10: (3, 28),
        11: (3, 28),
        12: (3, 28),
        13: (3, 28),
        14: (4, 27),
        15: (4, 27),
        16: (4, 27),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (3, 28),
        23: (3, 28),
        24: (3, 28),
        25: (3, 28),
        26: (4, 27),
        27: (5, 26),
        28: (7, 24),
    }

    for y, (xl, xr) in bounds.items():
        for x in range(xl, xr + 1):
            dx = (x - 15.5) / 12.5
            y_leather = int(round(23.2 - 1.2 * (dx * dx)))
            is_edge = (
                x == xl
                or x == xr
                or y == 4
                or y == 28
                or (y - 1 in bounds and (x < bounds[y - 1][0] or x > bounds[y - 1][1]))
                or (y + 1 in bounds and (x < bounds[y + 1][0] or x > bounds[y + 1][1]))
            )

            if y < y_leather:
                # Blue sailcloth top plane, rolled flap (y=9..14), and broad front body (y=15..22)
                if is_edge:
                    col = blue[0]
                elif y <= 8:
                    # 3/4 top plane of mailbag above rolled flap
                    if y == 8 and 6 <= x <= 25:
                        col = blue[2] if x < 18 else blue[1]
                    elif x <= 14:
                        col = blue[5] if (y in (5, 6) and 8 <= x <= 13) else blue[4]
                    elif x <= 21:
                        col = blue[3]
                    else:
                        col = blue[2]
                elif y <= 14:
                    # Rolled horizontal flap across upper front
                    if y == 9:
                        col = blue[1] if x > 18 else blue[2]
                    elif y == 10:
                        col = blue[5] if x <= 15 else (blue[4] if x <= 22 else blue[3])
                    elif y == 11:
                        col = blue[4] if x <= 17 else (blue[3] if x <= 23 else blue[2])
                    elif y == 12:
                        col = blue[3] if x <= 15 else (blue[2] if x <= 22 else blue[1])
                    elif y == 13:
                        col = blue[2] if x <= 11 else blue[1]
                    else:
                        col = blue[0]
                else:
                    # Broad front sailcloth pouch
                    if y == 15:
                        # Under-flap occlusion shadow
                        col = blue[2] if x <= 13 else blue[1]
                    else:
                        if x == 4:
                            col = blue[3]
                        elif x <= 11:
                            col = blue[4]
                        elif x <= 19:
                            col = blue[3]
                        elif x <= 24:
                            col = blue[2]
                        else:
                            col = blue[1]
                        # Subtle vertical sailcloth pleat/weave texture
                        if x == 7 and 17 <= y <= 20:
                            col = blue[5]
                        elif x == 16 and 16 <= y <= 21 and (y % 2 == 0):
                            col = blue[2]
                        elif x == 21 and 17 <= y <= 21:
                            col = blue[1]
            else:
                # Flat leather bottom base cupping the mailbag
                if is_edge or y == 28:
                    col = wood[0]
                elif y == y_leather:
                    col = wood[1] if x < 19 else wood[0]
                elif y == y_leather + 1:
                    if x in (6, 9, 12, 15, 18, 21, 24):
                        col = cream[4]
                    elif x <= 11:
                        col = wood[5]
                    elif x <= 19:
                        col = wood[4]
                    elif x <= 24:
                        col = wood[3]
                    else:
                        col = wood[2]
                elif y == 27:
                    col = wood[2] if x <= 13 else wood[1]
                else:
                    if x == 4:
                        col = wood[3]
                    elif x <= 10:
                        col = wood[5] if y == y_leather + 2 else wood[4]
                    elif x <= 18:
                        col = wood[4] if y == y_leather + 2 else wood[3]
                    elif x <= 23:
                        col = wood[2]
                    else:
                        col = wood[1]

            put_px(px, w, h, x, y, col)

    # Spiral end-tuck detail on right end of the rolled sailcloth flap
    put_px(px, w, h, 26, 11, blue[0])
    put_px(px, w, h, 25, 11, blue[1])
    put_px(px, w, h, 25, 12, blue[0])
    put_px(px, w, h, 26, 12, blue[3])

    # Diagonal red strap wrapping from top-left shoulder across rolled flap and front to lower-right
    for y in range(5, 24):
        shift = -0.55 if 9 <= y <= 13 else 0.0
        cx = 7.4 + (y - 5) * 0.69 + shift
        xl, xr = bounds[y]
        for x in range(max(xl + 1, 4), min(xr, 27)):
            d = x - cx
            if -2.15 <= d <= 2.15:
                if d < -1.3 or d > 1.3 or y == 23:
                    scol = red[0]
                elif y == 14:
                    scol = red[1]
                elif y == 15:
                    scol = red[2] if d < 0 else red[1]
                elif d < -0.35:
                    scol = red[5] if (9 <= y <= 11) else red[4]
                elif d <= 0.55:
                    scol = red[4] if (9 <= y <= 10) else red[3]
                else:
                    scol = red[2] if y < 19 else red[1]
                put_px(px, w, h, x, y, scol)

    # Small brass anchor rivet at bottom-right end of diagonal red strap
    put_px(px, w, h, 20, 22, yellow[5])
    put_px(px, w, h, 21, 22, yellow[3])

    # Two vertical cinch straps and brass buckles across the front (symmetric left & right)
    for bx in (6, 22):
        # Vertical leather strap tab emerging from under the rolled flap
        for sy in range(14, 22):
            put_px(px, w, h, bx, sy, wood[0])
            put_px(px, w, h, bx + 3, sy, wood[0])
            if sy == 14:
                put_px(px, w, h, bx + 1, sy, wood[1])
                put_px(px, w, h, bx + 2, sy, wood[1])
            elif sy == 21:
                put_px(px, w, h, bx + 1, sy, wood[0])
                put_px(px, w, h, bx + 2, sy, wood[0])
            else:
                put_px(px, w, h, bx + 1, sy, wood[4] if bx == 6 else wood[3])
                put_px(px, w, h, bx + 2, sy, wood[3] if bx == 6 else wood[2])

        # 4x4 metallic brass buckle at y = 16..19
        by = 16
        put_px(px, w, h, bx, by, yellow[0])
        put_px(px, w, h, bx + 1, by, yellow[5])
        put_px(px, w, h, bx + 2, by, yellow[4])
        put_px(px, w, h, bx + 3, by, yellow[0])

        put_px(px, w, h, bx, by + 1, yellow[5])
        put_px(px, w, h, bx + 1, by + 1, wood[1])
        put_px(px, w, h, bx + 2, by + 1, yellow[4])
        put_px(px, w, h, bx + 3, by + 1, yellow[3])

        put_px(px, w, h, bx, by + 2, yellow[4])
        put_px(px, w, h, bx + 1, by + 2, wood[2])
        put_px(px, w, h, bx + 2, by + 2, wood[1])
        put_px(px, w, h, bx + 3, by + 2, yellow[2])

        put_px(px, w, h, bx, by + 3, yellow[0])
        put_px(px, w, h, bx + 1, by + 3, yellow[3])
        put_px(px, w, h, bx + 2, by + 3, yellow[2])
        put_px(px, w, h, bx + 3, by + 3, yellow[0])

    return img


def draw_copper_bath():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    orange = PAL["orange"]
    floorwood = PAL["floorwood"]
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    white = PAL["white"]
    ink = PAL["ink"]

    # Ground contact shadow beneath feet and tub belly
    draw.rectangle([7, 29, 35, 30], fill=ink[1])
    draw.rectangle([9, 29, 33, 29], fill=ink[0])
    draw.rectangle([15, 28, 27, 28], fill=ink[0])
    draw.rectangle([34, 28, 37, 29], fill=ink[1])

    # Two sturdy timber block feet in 3/4 view (drawn first, hull cradles into top of blocks)
    for bx in (9, 25):
        for y in range(25, 30):
            for x in range(bx, bx + 8):
                dx = x - bx
                if dx == 0 or dx == 7 or y == 29:
                    col = wood[0]
                elif y == 25:
                    col = wood[3] if dx <= 2 else wood[1]
                elif dx in (1, 2):
                    col = wood[5] if (dx == 1 and y == 26) else wood[4]
                elif dx == 3:
                    col = wood[4] if y <= 27 else wood[3]
                elif dx in (4, 5):
                    col = wood[3] if y <= 27 else wood[2]
                else:
                    col = wood[1]
                put_px(px, w, h, x, y, col)

    # Precompute 3/4 top rim oval & upswept boat-like prow geometry across x = 4..45
    top_rim_y = {}
    bot_rim_y = {}
    in_top_y = {}
    in_bot_y = {}
    keel_y = {}

    for x in range(4, 46):
        if x <= 24:
            yc = 11.0
        else:
            u = (x - 24.0) / 21.0
            yc = 11.0 - 7.6 * (u ** 1.65)

        if x < 11:
            v = (11.0 - x) / 7.0
            ry = 5.2 * math.sqrt(max(0.0, 1.0 - (v ** 2.5)))
        elif x <= 22:
            ry = 5.2
        else:
            u2 = (x - 22.0) / 23.0
            ry = 5.2 * ((1.0 - u2) ** 0.88)

        top_rim_y[x] = int(round(yc - ry))
        bot_rim_y[x] = int(round(yc + ry))

        # Inner dark oval opening across x = 7..40
        if 7 <= x <= 40:
            if x < 12:
                vi = (12.0 - x) / 5.5
                ry_i = 3.4 * math.sqrt(max(0.0, 1.0 - (vi ** 2.2)))
            elif x <= 22:
                ry_i = 3.4
            else:
                ui = (x - 22.0) / 18.5
                ry_i = 3.4 * (max(0.0, 1.0 - ui) ** 0.92)
            in_top_y[x] = int(round(yc - ry_i + 0.2))
            in_bot_y[x] = int(round(yc + ry_i - 0.1))

        # Hull lower profile: deep blunt left end, level belly, sweeping up to prow on right
        if x == 4:
            yb = 14
        elif x == 5:
            yb = 21
        elif x == 6:
            yb = 24
        elif x == 7:
            yb = 25
        elif x <= 29:
            yb = 26
        else:
            p = (x - 29.0) / 16.0
            yb = int(round(26.0 - 21.2 * (p ** 1.62)))
        keel_y[x] = max(bot_rim_y[x] + (1 if x < 45 else 0), yb)

    # Track copper body mask for clean copper outline pass
    copper_mask = {}

    # 1. Front copper hull face (below rolled front rim down to keel)
    for x in range(4, 46):
        y0 = bot_rim_y[x]
        y1 = keel_y[x]
        depth = max(1, y1 - y0)
        for y in range(y0 + 1, y1 + 1):
            vf = (y - y0) / float(depth)
            # Base horizontal metallic copper lighting from top-left
            if x <= 9:
                shade = 3
            elif x <= 13:
                shade = 4
            elif x <= 18:
                shade = 5 if (14 <= x <= 16 and 0.22 <= vf <= 0.62) else 4
            elif x <= 27:
                shade = 3
            elif x <= 35:
                shade = 2 if vf > 0.45 else 3
            else:
                shade = 3 if vf < 0.4 else 2

            # Vertical cylindrical curvature & under-rim shadow
            if y == y0 + 1 and x < 42:
                shade = max(1, shade - 2)
            elif vf > 0.82:
                shade = max(1, shade - 2)
            elif vf > 0.65:
                shade = max(1, shade - 1)

            col = orange[shade]
            if vf > 0.86 and x >= 22:
                col = floorwood[1]

            # Hammered copper decorative strake & rivets midway down hull
            mid_y = y0 + int(round(depth * 0.48))
            if depth >= 6 and y == mid_y and 11 <= x <= 40:
                if (x - 13) % 5 == 0:
                    col = orange[5] if x <= 28 else orange[4]
                else:
                    col = orange[max(1, shade - 1)]

            copper_mask[(x, y)] = col

    # 2. Top plane: rolled copper rim and deep dark oval opening
    for x in range(4, 46):
        yt = top_rim_y[x]
        yb = bot_rim_y[x]
        for y in range(yt, yb + 1):
            is_opening = (
                x in in_top_y
                and in_bot_y[x] > in_top_y[x]
                and in_top_y[x] <= y <= in_bot_y[x]
            )
            if is_opening:
                dy_in = y - in_top_y[x]
                if dy_in == 0:
                    # Inner lip edge under back copper rim
                    col = orange[0] if x < 24 else orange[1]
                elif dy_in == 1:
                    col = floorwood[0] if x < 22 else orange[0]
                elif dy_in == 2 and x >= 25:
                    col = floorwood[0]
                else:
                    # Deep dark hollow bath interior
                    col = darkwood[0] if (x < 20 or dy_in >= 3) else darkwood[1]
                copper_mask[(x, y)] = col
            else:
                # Rolled copper rim top surface
                if y == yt:
                    col = orange[0]
                elif y == yb and x < 43:
                    col = orange[3] if x <= 26 else orange[2]
                elif y == yt + 1:
                    col = orange[5] if x <= 27 else orange[4]
                elif x in in_bot_y and y == in_bot_y[x] + 1:
                    col = orange[5] if x <= 25 else orange[4]
                else:
                    col = orange[4] if x <= 28 else orange[3]
                copper_mask[(x, y)] = col

    # Ensure outer copper silhouette has crisp dark-copper outline (orange[0])
    for (x, y), col in list(copper_mask.items()):
        on_silhouette = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in copper_mask:
                # Do not force dark outline where resting directly on wooden feet if interior,
                # except copper tub bottom seam SHOULD have its dark copper edge over wood feet!
                on_silhouette = True
                break
        if on_silhouette:
            # Keep 1px bright core inside narrow prow tip at (44, 4)
            if (x, y) == (44, 4):
                put_px(px, w, h, x, y, orange[4])
            else:
                put_px(px, w, h, x, y, orange[0])
        else:
            put_px(px, w, h, x, y, col)

    # 3. White towel draped over the blunt left end (x = 3..11, y = 8..22)
    towel_pixels = {}
    # Inner portion tucked into dark left end of opening (x = 8..11, y = 8..11)
    for y in range(8, 12):
        for x in range(8, 12):
            if y == 11 and x == 11:
                continue
            towel_pixels[(x, y)] = white[3] if y <= 9 else white[2]

    # Top fold arching over the blunt copper rim and hanging down front-left exterior
    for y in range(8, 23):
        if y == 8:
            xl, xr = 5, 9
        elif y == 9:
            xl, xr = 4, 10
        elif y <= 17:
            xl, xr = 3, 10
        elif y <= 20:
            xl, xr = 4, 10
        elif y == 21:
            xl, xr = 4, 10
        else:
            xl, xr = 5, 9

        for x in range(xl, xr + 1):
            if y <= 12:
                # Top plane fold of towel catching bright top-left light
                col = white[6] if x <= 8 else white[5]
            elif y == 20:
                # Subtle woven decorative band near towel hem
                col = white[3] if x != 7 else white[2]
            else:
                # Hanging draped towel folds
                if x <= 5:
                    col = white[6] if y <= 17 else white[5]
                elif x == 6:
                    col = white[5]
                elif x == 7:
                    col = white[3]  # vertical cloth crease
                elif x == 8:
                    col = white[5] if y <= 18 else white[4]
                else:
                    col = white[4] if y <= 17 else white[3]
            towel_pixels[(x, y)] = col

    # Cast 1px contact shadow from towel onto copper hull
    for y in range(13, 23):
        if (11, y) in copper_mask:
            put_px(px, w, h, 11, y, orange[0] if y >= 15 else orange[1])
    for x in range(5, 11):
        if (x, 23) in copper_mask:
            put_px(px, w, h, x, 23, floorwood[0])

    # Render towel with crisp white[0] material outline
    for (x, y), col in towel_pixels.items():
        is_border = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in towel_pixels:
                is_border = True
                break
        put_px(px, w, h, x, y, white[0] if is_border else col)

    return img


def draw_beehive_chair():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    darkwood = PAL["darkwood"]
    soil = PAL["soil"]
    red = PAL["red"]
    ink = PAL["ink"]

    # Soft opaque ground contact shadow beneath freestanding egg base
    draw.rectangle([4, 44, 27, 45], fill=ink[1])
    draw.rectangle([5, 44, 26, 45], fill=ink[0])
    draw.rectangle([8, 46, 23, 46], fill=ink[1])

    # 3D Beehive / Egg surface of revolution tilted 38 deg for strict 3/4 top-down view
    Y_TOP = 20.5
    Y_MID = -2.0
    Y_BOT = -20.5

    def egg_radius(Y):
        if Y > Y_TOP or Y < Y_BOT:
            return -1.0
        if Y >= Y_MID:
            u = (Y - Y_MID) / (Y_TOP - Y_MID)
            return 12.4 * (max(0.0, 1.0 - (u ** 2.8)) ** 0.48)
        else:
            d = (Y_MID - Y) / (Y_MID - Y_BOT)
            return 12.4 - 2.4 * (d ** 1.5)

    # Precompute meridian arc-length S(Y) from top crown knot so rope coils stay uniform
    steps = 410
    dy_step = (Y_TOP - Y_BOT) / steps
    arc_table = [0.0] * (steps + 1)
    prev_y = Y_TOP
    prev_r = 0.0
    acc_s = 0.0
    for i in range(1, steps + 1):
        cy = Y_TOP - i * dy_step
        cr = max(0.0, egg_radius(cy))
        acc_s += math.hypot(cr - prev_r, cy - prev_y)
        arc_table[i] = acc_s
        prev_y, prev_r = cy, cr

    def meridian_s(Y):
        f = (Y_TOP - Y) / dy_step
        idx = int(max(0, min(steps - 1, f)))
        frac = max(0.0, min(1.0, f - idx))
        return arc_table[idx] * (1.0 - frac) + arc_table[idx + 1] * frac

    def in_doorway_cut(X, Y, Z):
        if Z <= 1.5 or abs(X) >= 7.6:
            return False
        y_arch = 16.0 - 9.5 * ((abs(X) / 7.6) ** 2.0)
        return -7.5 <= Y <= y_arch

    def in_arch_braid(X, Y, Z):
        if Z <= 1.2 or abs(X) >= 9.6:
            return False
        y_arch_outer = 18.1 - 9.8 * ((abs(X) / 9.6) ** 2.0)
        if -7.7 <= Y <= y_arch_outer and not in_doorway_cut(X, Y, Z):
            return True
        return False

    def inside_cushion(X, Y, Z):
        # Plump circular red cushion resting inside lower cavity
        r2 = (X / 8.0) ** 2 + ((Z - 2.2) / 8.2) ** 2
        if r2 > 1.0:
            return False
        puff = 1.15 * math.sqrt(max(0.0, 1.0 - r2))
        # Subtle center button dimple depression
        dimple_d2 = (X / 1.6) ** 2 + ((Z - 3.0) / 1.6) ** 2
        dimple = 0.55 * max(0.0, 1.0 - dimple_d2)
        y_top = -4.7 + puff - dimple
        return -8.2 <= Y <= y_top

    pitch = math.radians(38.0)
    sin_p = math.sin(pitch)
    cos_p = math.cos(pitch)
    cx_scr = 15.5
    cy_scr = 21.6

    mat_grid = {}
    col_grid = {}

    # Top-left directional light vector
    lx, ly, lz = -0.56, 0.62, 0.55

    for y in range(1, h - 1):
        v = cy_scr - y
        for x in range(1, w - 1):
            X = x - cx_scr
            if abs(X) > 13.2:
                continue

            hit_mat = None
            hit_pos = None

            # March view ray from closest to camera (w_cam = +24) to back (-24)
            w_cam = 24.0
            step_w = 0.25
            while w_cam >= -24.0:
                Y = v * cos_p + w_cam * sin_p
                Z = -v * sin_p + w_cam * cos_p
                if Y_BOT <= Y <= Y_TOP:
                    rb = egg_radius(Y)
                    if rb >= 0.0:
                        s_val = meridian_s(Y)
                        coil_f = (s_val / 3.15) % 1.0
                        # Slight rope coil scallop bulge on outer wall
                        r_outer = rb + 0.38 * math.sin(math.pi * coil_f)
                        r_inner = max(0.0, rb - 2.35)
                        rad = math.hypot(X, Z)

                        if rad <= r_outer:
                            if rad >= r_inner:
                                if not in_doorway_cut(X, Y, Z):
                                    hit_mat = "arch" if in_arch_braid(X, Y, Z) else "outer"
                                    hit_pos = (X, Y, Z, s_val, rb, rad)
                                    break
                            else:
                                if inside_cushion(X, Y, Z):
                                    hit_mat = "cushion"
                                    hit_pos = (X, Y, Z, s_val, rb, rad)
                                    break
                w_cam -= step_w

            if hit_mat is None:
                continue

            X, Y, Z, s_val, rb, rad = hit_pos
            mat_grid[(x, y)] = hit_mat

            if hit_mat == "outer":
                # Approximate 3D egg surface normal
                eps = 0.35
                dr_dy = (egg_radius(min(Y_TOP, Y + eps)) - egg_radius(max(Y_BOT, Y - eps))) / (2 * eps)
                nx = X / max(0.5, rad) if rad > 0.2 else 0.0
                nz = Z / max(0.5, rad) if rad > 0.2 else 0.0
                ny = -dr_dy
                n_len = math.sqrt(nx * nx + ny * ny + nz * nz)
                nx, ny, nz = nx / n_len, ny / n_len, nz / n_len
                ndotl = nx * lx + ny * ly + nz * lz

                coil_idx = int(s_val / 3.15)
                coil_phase = (s_val / 3.15) % 1.0

                # Base shade from 3D top-left lighting (1..5 in darkwood)
                if ndotl > 0.58:
                    shade = 4
                elif ndotl > 0.22:
                    shade = 3
                elif ndotl > -0.15:
                    shade = 2
                else:
                    shade = 1

                # Per-coil rounded cross-section + deep groove between tarred coils
                if coil_phase < 0.20 or coil_phase > 0.90:
                    shade = max(0, shade - 2)
                elif 0.22 <= coil_phase <= 0.54:
                    shade = min(5, shade + 1)
                elif coil_phase > 0.72:
                    shade = max(1, shade - 1)

                # Diagonal twisted hawser strand texture along each rope coil
                twist = (x + coil_idx * 2) % 4
                if 0.20 <= coil_phase <= 0.88:
                    if twist == 0 and shade >= 2:
                        shade -= 1
                    elif twist == 2 and ndotl > 0.25 and 0.24 <= coil_phase <= 0.56:
                        shade = min(5, shade + 1)

                if shade == 5 and ndotl > 0.68 and twist == 2 and 0.25 <= coil_phase <= 0.50:
                    col_grid[(x, y)] = soil[4]
                else:
                    col_grid[(x, y)] = darkwood[shade]

            elif hit_mat == "arch":
                # Thick braided rope arch framing the deep opening
                if Z < 3.0:
                    # Inner jamb wall thickness of the arched doorway
                    if X > 2.0:
                        # Right inner jamb grazed by top-left light entering doorway
                        col_grid[(x, y)] = darkwood[3] if ((y + x) % 3 != 0) else darkwood[2]
                    else:
                        col_grid[(x, y)] = darkwood[1]
                else:
                    # Front braided rope arch trim
                    braid_step = (x + y) % 3
                    if X < -8.3 or (Y > 16.5 - 9.0 * ((abs(X) / 9.2) ** 2.0)):
                        # Outer groove separating arch trim from horizontal coils
                        col_grid[(x, y)] = darkwood[0] if X > 1.0 else darkwood[1]
                    elif X < 1.5 and Y > -2.0:
                        if braid_step == 0:
                            col_grid[(x, y)] = darkwood[3]
                        elif braid_step == 1:
                            col_grid[(x, y)] = soil[4] if (X < -1.5 and Y > 6.0) else darkwood[5]
                        else:
                            col_grid[(x, y)] = darkwood[4]
                    elif X < 3.5:
                        col_grid[(x, y)] = darkwood[3] if braid_step != 0 else darkwood[2]
                    else:
                        col_grid[(x, y)] = darkwood[2] if braid_step != 0 else darkwood[1]

                    # Deep interior back wall check: wait - if hit was on back inner shell!
                    if Z < 0.0:
                        col_grid[(x, y)] = darkwood[0]

            elif hit_mat == "cushion":
                # Plump red cushion inside the opening (3/4 top plane + rounded front bolster)
                if y >= 31:
                    # Front rounded bolster tucked behind lower rope sill
                    if y == 31:
                        col_grid[(x, y)] = red[4] if X < 1.5 else red[3]
                    elif y == 32:
                        col_grid[(x, y)] = red[3] if X < 0.0 else red[2]
                    else:
                        col_grid[(x, y)] = red[2] if X < -1.5 else red[1]
                else:
                    # 3/4 cushion top plane with hood shadow and center tufted dimple
                    if y <= 23 or (y == 24 and X > 2.5) or X > 5.2:
                        col_grid[(x, y)] = red[1] if y <= 22 else red[2]
                    elif -4.5 <= X <= 0.5 and 25 <= y <= 28:
                        col_grid[(x, y)] = red[5] if (25 <= y <= 26 and -3.8 <= X <= -0.5) else red[4]
                    elif X <= 3.0:
                        col_grid[(x, y)] = red[4] if y >= 25 else red[3]
                    else:
                        col_grid[(x, y)] = red[3] if y >= 26 else red[2]

    # Fill hollow interior back wall (rays that passed through front doorway and hit back inner wall)
    for y in range(14, 34):
        v = cy_scr - y
        for x in range(7, 25):
            if (x, y) in mat_grid:
                # Reclassify back-wall hits (where Z < 0) as recessed dark interior coils
                pass
            X = x - cx_scr
            # Check if ray passes through front doorway cut into hollow cavity
            w_cam = 20.0
            entered_door = False
            while w_cam >= -20.0:
                Y = v * cos_p + w_cam * sin_p
                Z = -v * sin_p + w_cam * cos_p
                rb = egg_radius(Y)
                if rb > 0:
                    rad = math.hypot(X, Z)
                    if rb - 2.35 <= rad <= rb + 0.35 and in_doorway_cut(X, Y, Z):
                        entered_door = True
                        break
                w_cam -= 0.3

            if entered_door and (x, y) in mat_grid and mat_grid[(x, y)] in ("outer", "arch"):
                # Verify if hit was actually the far back wall behind the cavity
                # Re-evaluate front shell: since doorway was cut, any "outer" hit MUST be back wall!
                if mat_grid[(x, y)] == "outer":
                    mat_grid[(x, y)] = "inner"
                    band = (y + int(round((X * X) / 18.0))) % 3
                    if X > 3.2 and y >= 18:
                        col_grid[(x, y)] = darkwood[2] if band != 0 else darkwood[1]
                    elif band == 0 or y <= 16:
                        col_grid[(x, y)] = darkwood[0]
                    else:
                        col_grid[(x, y)] = darkwood[1]

    # Write pixels with crisp material-specific outlines (darkwood[0] for rope, red[0] for cushion)
    for (x, y), mat in mat_grid.items():
        col = col_grid[(x, y)]
        if mat in ("outer", "arch", "inner"):
            on_outer_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in mat_grid:
                    on_outer_edge = True
                    break
            if on_outer_edge:
                col = darkwood[0]
        elif mat == "cushion":
            on_cush_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if mat_grid.get((nx, ny)) != "cushion":
                    on_cush_edge = True
                    break
            if on_cush_edge:
                col = red[0]
        put_px(px, w, h, x, y, col)

    # Crisp central tufted button dimple & radial puff creases on red cushion top plane
    if mat_grid.get((15, 27)) == "cushion":
        put_px(px, w, h, 15, 27, red[0])
        put_px(px, w, h, 16, 27, red[1])
        put_px(px, w, h, 15, 26, red[2])
        put_px(px, w, h, 16, 28, red[2])
        put_px(px, w, h, 13, 26, red[5])
        put_px(px, w, h, 14, 26, red[5])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-pelican-mailbag", (32, 32), draw_mailbag()),
        ("fa-captains-copper-bath", (48, 32), draw_copper_bath()),
        ("fa-tarred-rope-beehive-chair", (32, 48), draw_beehive_chair()),
    ]

    for sprite_id, (ew, eh), img in sprites:
        validate_sprite(img, ew, eh)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()