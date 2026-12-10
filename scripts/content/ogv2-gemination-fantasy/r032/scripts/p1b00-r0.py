import math
import os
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
ALLOWED_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def put_points(img, coords, color):
    for x, y in coords:
        px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_blistered_fire_log():
    """16x16 px: Single blackened log resting on its flat side, forked tip, deep orange split across near end."""
    img = Image.new("RGBA", (16, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    dwood = PAL["darkwood"]
    ora = PAL["orange"]
    sh_dark = PAL["ink"][0]
    sh_soft = PAL["pavement"][0]

    # Opaque contact shadow underneath flat side and lower fork prong
    draw.line([(3, 14), (9, 14)], fill=sh_dark)
    put_points(img, [(2, 14), (10, 14)], sh_soft)
    put_points(img, [(11, 13), (11, 12), (12, 12), (13, 12), (14, 11)], sh_dark)

    # Structural polygons for trunk, upper fork prong, and lower fork prong
    draw.polygon([(10, 4), (12, 1), (13, 1), (14, 2), (14, 4), (12, 5), (10, 5)], fill=kuro[2])
    draw.polygon([(10, 7), (13, 7), (14, 8), (14, 10), (13, 11), (11, 11), (10, 10)], fill=kuro[2])
    draw.polygon([(3, 4), (10, 4), (11, 6), (11, 12), (10, 13), (2, 13), (1, 12), (1, 6), (2, 5)], fill=kuro[1])

    # Clear V-notch between the two fork prongs so fork silhouette reads cleanly at 1x
    for vx in range(12, 16):
        for vy in (6, 7):
            px(img, vx, vy, TRANSPARENT)

    # Charred wood outlines (kuro[0])
    draw.line([(3, 4), (9, 4)], fill=kuro[0])
    draw.line([(2, 13), (10, 13)], fill=kuro[0])
    put_points(
        img,
        [
            (2, 5), (1, 6), (1, 7), (1, 8), (1, 9), (1, 10),
            (12, 1), (13, 1), (11, 2), (14, 2), (10, 3), (14, 3), (14, 4),
            (12, 5), (13, 5), (11, 6), (11, 7), (12, 7), (13, 7),
            (14, 8), (14, 9), (14, 10), (11, 11), (12, 11), (13, 11), (10, 12),
        ],
        kuro[0],
    )
    # Ember split outline where fissure breaks the lower-left edge of the near end
    put_points(img, [(1, 11), (1, 12)], ora[0])

    # 3/4 Top plane (~35% height) with top-left lighting and blistered ash texture
    draw.rectangle([3, 5, 10, 6], fill=kuro[4])
    put_points(img, [(4, 5), (8, 5), (9, 6), (13, 2), (12, 3), (12, 8)], kuro[5])
    px(img, 6, 5, kuro[6])  # bright blister ash peak
    put_points(img, [(9, 5), (5, 6), (7, 6), (10, 6), (9, 7), (11, 4), (13, 8), (11, 9)], kuro[3])
    put_points(img, [(12, 2), (11, 3), (10, 4), (11, 8), (12, 9)], kuro[4])

    # Shaded front face and fork undersides with raised char blisters
    put_points(img, [(13, 3), (12, 4), (11, 5), (10, 7), (9, 8), (10, 9), (13, 9), (12, 10)], kuro[2])
    put_points(img, [(13, 4), (11, 10), (13, 10)], kuro[1])
    put_points(img, [(10, 8), (9, 9), (7, 11)], kuro[3])  # dark front blisters
    put_points(img, [(7, 10), (6, 11), (10, 11), (4, 12), (8, 12)], kuro[2])
    put_points(img, [(6, 10), (8, 10), (9, 10), (5, 11), (8, 11), (9, 11), (3, 12), (5, 12), (6, 12), (7, 12), (9, 12)], kuro[1])

    # Near-end D-shaped face framing & warm scorched char around split
    put_points(img, [(2, 6), (5, 6)], kuro[3])
    px(img, 3, 6, kuro[2])
    px(img, 4, 6, kuro[1])
    put_points(img, [(2, 7), (2, 9)], kuro[1])
    put_points(img, [(3, 7), (2, 8), (7, 9), (4, 11)], dwood[1])
    px(img, 8, 7, dwood[2])

    # Deep orange glowing split tearing across the near end and cracking into front-top rim
    put_points(img, [(4, 7), (3, 8), (8, 8), (5, 10), (2, 12)], ora[0])
    put_points(img, [(7, 7), (6, 9), (4, 10), (3, 11)], ora[1])
    put_points(img, [(5, 7), (7, 8), (3, 9), (2, 10)], ora[2])
    put_points(img, [(6, 7), (5, 9), (2, 11)], ora[3])
    put_points(img, [(4, 8), (6, 8), (3, 10)], ora[4])
    put_points(img, [(5, 8), (4, 9)], ora[5])

    return img


def draw_wedge_pillow():
    """32x16 px: Rust-red canvas pillow sloping from thick stuffed end to flat nose, cream patch folded over triangular side."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    brick = PAL["brick"]
    cream = PAL["cream"]
    sh_dark = PAL["ink"][0]
    sh_soft = PAL["pavement"][0]

    # Opaque contact shadow along ground base
    draw.line([(4, 14), (26, 14)], fill=sh_dark)
    put_points(img, [(3, 14), (27, 14), (28, 13)], sh_soft)

    def y_top_fn(x):
        if x == 1:
            return 5
        if x == 2:
            return 3
        if x == 3:
            return 2
        if x <= 6:
            return 1
        if x <= 10:
            return 2
        if x <= 13:
            return 3
        if x <= 17:
            return 4
        if x <= 20:
            return 5
        if x <= 23:
            return 6
        if x <= 26:
            return 7
        if x <= 28:
            return 8
        if x == 29:
            return 9
        return 10

    def y_bot_fn(x):
        if x == 1:
            return 11
        if x == 2:
            return 12
        if x <= 27:
            return 13
        if x == 28:
            return 12
        if x == 29:
            return 11
        return 10

    def y_ridge_fn(x):
        if x <= 3:
            return 5
        if x <= 6:
            return 6
        if x <= 9:
            return 7
        if x <= 13:
            return 8
        if x <= 17:
            return 9
        if x <= 21:
            return 10
        if x <= 25:
            return 11
        return 12

    # Base polygon fill for pillow body
    top_pts = [(x, y_top_fn(x)) for x in range(1, 31)]
    bot_pts = [(x, y_bot_fn(x)) for x in range(30, 0, -1)]
    draw.polygon(top_pts + bot_pts, fill=brick[4])

    # Shade sloping top plane, front piping seam ridge, and triangular front side
    for x in range(1, 31):
        yt = y_top_fn(x)
        yb = y_bot_fn(x)
        yr = y_ridge_fn(x)

        for y in range(yt, yb + 1):
            # Outer material outline
            if x == 1 or x == 30 or y == yt or y == yb:
                px(img, x, y, brick[0])
                continue
            if x == 2 and (y <= 4 or y >= 12):
                px(img, x, y, brick[0])
                continue

            if y < yr:
                # Sloping top plane (~40% height), lit from top-left
                if x <= 8 and y <= yt + 2:
                    col = brick[6]
                elif x <= 17:
                    col = brick[5] if (x + y * 2) % 6 != 0 else brick[4]
                elif x <= 23:
                    col = brick[5] if y <= yt + 2 else brick[4]
                else:
                    col = brick[4] if y <= yt + 1 else brick[3]
                px(img, x, y, col)
            elif y == yr:
                # Front seam ridge sloping down into flat pinched nose
                if x <= 20:
                    col = brick[6]
                elif x <= 26:
                    col = brick[5]
                else:
                    col = brick[4]
                px(img, x, y, col)
            else:
                # Triangular front/side face (thick on left, tapering to 1px nose on right)
                if y == 12:
                    col = brick[2]
                elif x <= 5 and y <= 9:
                    col = brick[4]
                elif x >= 20:
                    col = brick[2]
                else:
                    col = brick[3] if (x + y) % 5 != 0 else brick[2]
                px(img, x, y, col)

    # Pinched flat nose edge details on right (x=27..29)
    px(img, 28, 11, brick[4])
    px(img, 29, 10, brick[3])

    # Thick stuffed bolster gusset & tension creases on left end
    put_points(img, [(3, 6), (3, 7), (4, 8), (4, 9), (3, 10), (3, 11)], brick[2])
    put_points(img, [(5, 7), (6, 8), (5, 11), (6, 10)], brick[2])
    put_points(img, [(2, 6), (2, 7), (2, 8)], brick[5])

    # Cream patch folded over from sloping top plane onto triangular front side (x=8..16)
    for x in range(8, 17):
        yr = y_ridge_fn(x)

        # 1) Upper flap lying on sloping top plane (shifted +1px right at back edge for 3/4 perspective)
        for dy in (3, 2, 1):
            y = yr - dy
            px_x = x + (1 if dy >= 2 else 0)
            if px_x < 9 and dy >= 2:
                continue
            x_min = 9 if dy >= 2 else 8
            x_max = 17 if dy >= 2 else 16
            if dy == 3 or px_x == x_min:
                px(img, px_x, y, cream[1])
            elif px_x == x_max:
                px(img, px_x, y, cream[0])
            else:
                px(img, px_x, y, cream[5] if px_x <= 14 else cream[4])

        # 2) Crisp fold highlight right across the sloping front seam ridge
        if x == 8:
            px(img, x, yr, cream[1])
        elif x == 16:
            px(img, x, yr, cream[0])
        else:
            px(img, x, yr, cream[6] if x <= 13 else cream[5])

        # 3) Lower flap hanging vertically across the triangular front side down to y=11
        for y in range(yr + 1, 12):
            if y == 11 or x == 16:
                px(img, x, y, cream[0])
            elif x == 8:
                px(img, x, y, cream[1])
            else:
                if x == 9 and y == yr + 1:
                    col = cream[4]
                elif x <= 12:
                    col = cream[3]
                else:
                    col = cream[2]
                px(img, x, y, col)

        # Cast shadow directly below the patch on the rust-red triangular side
        px(img, x, 12, brick[1])

    # Corner tack stitches on the hanging cream patch
    put_points(img, [(9, 10), (15, 10)], cream[1])

    return img


def draw_bread_bell():
    """32x32 px: Domed wicker food cover askew on a round board, broad loop at crown, brown loaf under raised front rim."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    straw = PAL["straw"]
    loaf = PAL["floorwood"]
    soil = PAL["soil"]
    dwood = PAL["darkwood"]
    cream = PAL["cream"]
    sh_dark = PAL["ink"][0]
    sh_soft = PAL["pavement"][0]

    # --- 1. Round wooden board (3/4 ellipse top + 2px front rim thickness + contact shadow) ---
    board_bounds = {}
    for x in range(2, 30):
        dx = (x - 15.5) / 13.6
        half_h = 5.0 * math.sqrt(max(0.0, 1.0 - dx * dx))
        y_top = int(round(22.0 - half_h))
        y_lip = int(round(22.0 + half_h))
        y_bot = y_lip + 2
        board_bounds[x] = (y_top, y_lip, y_bot)

    # Opaque contact shadow below board rim
    for x in range(5, 27):
        _, _, y_bot = board_bounds[x]
        px(img, x, y_bot + 1, sh_dark if 8 <= x <= 23 else sh_soft)

    # Draw round board
    for x in range(2, 30):
        y_top, y_lip, y_bot = board_bounds[x]
        for y in range(y_top, y_bot + 1):
            if x in (2, 29) or y == y_top or y == y_bot:
                px(img, x, y, soil[0])
            elif y > y_lip:
                # Front vertical wooden edge thickness
                if x < 10:
                    col = soil[3]
                elif x < 19:
                    col = soil[2]
                else:
                    col = soil[1]
                if x in (8, 15, 22):
                    col = soil[1] if x >= 15 else soil[2]
                px(img, x, y, col)
            elif y == y_lip:
                # Bevel lip between top surface and front thickness
                col = soil[5] if x < 12 else (soil[4] if x < 21 else soil[2])
                px(img, x, y, col)
            else:
                # Top surface of round board with horizontal wood plank seams
                if x < 7 and y <= y_top + 1:
                    idx = 5
                elif x < 13:
                    idx = 4
                elif x < 24:
                    idx = 3
                else:
                    idx = 2
                if y in (21, 24):
                    idx = max(1, idx - 1)
                elif y == 25 and idx < 5:
                    idx = min(5, idx + 1)

                # Cast shadow on board under raised wicker bell and loaf
                sd1 = ((x - 15.0) / 11.2) ** 2 + ((y - 21.8) / 3.4) ** 2
                sd0 = ((x - 15.0) / 8.6) ** 2 + ((y - 21.6) / 2.2) ** 2
                if sd0 <= 1.0:
                    idx = 0
                elif sd1 <= 1.0:
                    idx = 1
                px(img, x, y, soil[idx])

    # --- 2. Raised front rim curve & dark hollow interior cavity of the askew bell ---
    def y_rim_fn(x):
        t = max(0.0, min(1.0, (x - 3.0) / 23.0))
        return int(round(20.0 - 4.0 * t - 2.5 * math.sin(math.pi * t)))

    for x in range(5, 26):
        t = (x - 3.0) / 23.0
        yr = y_rim_fn(x)
        y_back = int(round(20.2 - 0.6 * t + 0.8 * math.sin(math.pi * t)))
        for y in range(yr, y_back + 1):
            if x == 25:
                px(img, x, y, straw[0])
            elif y <= yr + 1 or x >= 23:
                px(img, x, y, dwood[1] if x == 24 and y == yr + 1 else dwood[0])
            else:
                px(img, x, y, dwood[0])

    # --- 3. Brown loaf resting on the board and showing under the raised front rim ---
    for x in range(8, 23):
        u_l = (x - 15.0) / 7.3
        y_ltop = int(round(22.4 - 6.3 * math.sqrt(max(0.0, 1.0 - u_l * u_l))))
        y_lbot = 23 if x in (8, 22) else 24
        yr = y_rim_fn(x)

        for y in range(max(y_ltop, yr), y_lbot + 1):
            if x in (8, 22) or y == y_lbot:
                px(img, x, y, loaf[0])
                continue

            # Base 3/4 bread crust shading
            if y <= 20:
                idx = 4 if x <= 17 else 3
            elif y <= 22:
                idx = 3 if x <= 15 else 2
            else:
                idx = 2 if x <= 14 else 1

            # Overhanging bell rim cast shadow across top of loaf
            if y == yr + 1:
                idx = 1 if x <= 15 else 0
            elif y == yr + 2:
                idx = max(1, idx - 2)

            px(img, x, y, loaf[idx])

    # Baker's score slashes on visible golden-brown front-top crust
    put_points(img, [(11, 19), (12, 20), (15, 18), (16, 19)], loaf[5])
    put_points(img, [(12, 19), (13, 20), (16, 18), (17, 19)], cream[4])

    # --- 4. Askew domed wicker food cover (tilted ~10 deg CCW, resting left, raised front/right) ---
    cos_a = math.cos(math.radians(10.0))
    sin_a = math.sin(math.radians(10.0))
    dome_mask = set()

    for y in range(4, 22):
        for x in range(2, 28):
            if x < 3 or x > 26:
                continue
            yr = y_rim_fn(x)
            if y > yr:
                continue
            dx = x - 14.5
            dy = y - 18.0
            u = dx * cos_a - dy * sin_a
            v = -dx * sin_a - dy * cos_a
            if (u / 11.6) ** 2 + (v / 13.5) ** 2 <= 1.0:
                dome_mask.add((x, y))

    for x, y in dome_mask:
        yr = y_rim_fn(x)
        is_outline = (
            y == yr
            or (x - 1, y) not in dome_mask
            or (x + 1, y) not in dome_mask
            or (x, y - 1) not in dome_mask
        )
        if is_outline:
            px(img, x, y, straw[0])
            continue

        dx = x - 14.5
        dy = y - 18.0
        u = dx * cos_a - dy * sin_a
        v = -dx * sin_a - dy * cos_a

        # Thick braided raised front rim lip (2px band above bottom rim outline)
        if y >= yr - 2:
            twist = (x + y) % 3
            if u < 3.0:
                col = straw[5] if twist == 0 else (straw[4] if twist == 1 else straw[2])
            else:
                col = straw[3] if twist == 0 else (straw[2] if twist == 1 else straw[1])
            px(img, x, y, col)
            continue

        if y == yr - 3:
            # Structural crease just above rolled rim
            px(img, x, y, straw[2] if u < 2.0 else straw[1])
            continue

        # Base top-left directional lighting across 3D dome
        light = (-u / 11.6) * 0.65 + (v / 13.5) * 0.55
        if light > 0.48:
            idx = 4
        elif light > 0.12:
            idx = 3
        elif light > -0.22:
            idx = 2
        else:
            idx = 1

        if v >= 8.3:
            # Clearly visible 3/4 top plane of dome: concentric woven reed rings
            ring = int(round(math.hypot(u * 0.85, (v - 10.6) * 1.35)))
            if ring % 2 == 0:
                idx = min(5, idx + 1)
        else:
            # Curved front/side dome wall: staggered basketweave texture
            r_idx = int(v) // 2
            c_phase = (int(round(u + 14.0)) + r_idx * 2) % 4
            if c_phase == 0:
                idx = max(1, idx - 1)
            elif int(v) % 2 == 0 and c_phase in (1, 2):
                idx = min(5, idx + 1)

        px(img, x, y, straw[idx])

    # --- 5. Broad woven wicker loop at the tilted crown (with clear open hole through loop) ---
    # Clear transparent window inside the broad loop
    for hx in (10, 11, 12):
        px(img, hx, 3, TRANSPARENT)
    for hx in (9, 10, 11):
        px(img, hx, 4, TRANSPARENT)

    # Broad loop outlines (straw[0])
    put_points(
        img,
        [
            (8, 1), (9, 1), (10, 1), (11, 1), (12, 1), (13, 1), (14, 1),
            (7, 2), (15, 2),
            (6, 3), (9, 3), (13, 3), (16, 3),
            (6, 4), (8, 4), (12, 4), (13, 4), (16, 4),
            (6, 5), (9, 5), (10, 5), (11, 5), (16, 5),
        ],
        straw[0],
    )

    # Lit braided wicker body of the broad crown loop & lashing feet anchored onto top plane
    put_points(img, [(8, 2), (9, 2), (11, 2), (7, 3), (7, 4), (12, 5)], straw[5])
    put_points(img, [(10, 2), (12, 2), (8, 3), (14, 3), (7, 5), (13, 5)], straw[4])
    put_points(img, [(13, 2), (14, 2), (15, 3), (14, 4), (8, 5), (7, 6)], straw[3])
    put_points(img, [(15, 4), (14, 5), (8, 6)], straw[2])
    put_points(img, [(15, 5), (7, 7), (8, 7), (14, 6), (15, 6)], straw[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-blistered-fire-log", (16, 16), draw_blistered_fire_log()),
        ("fa-camp-wedge-pillow", (32, 16), draw_wedge_pillow()),
        ("fa-camp-bread-bell", (32, 32), draw_bread_bell()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()