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
ALLOWED_RGBS = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}
TRANSPARENT = (0, 0, 0, 0)


def C(ramp, idx):
    return RAMPS[ramp][idx]


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, col)


def draw_berry_leather_rolls():
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    # Soft opaque contact shadow under birch tray and hanging leather strip
    hline(img, 3, 28, 14, C("asphalt", 0))
    hline(img, 5, 26, 14, C("ink", 0))
    px(img, 2, 13, C("asphalt", 0))
    px(img, 29, 13, C("asphalt", 0))
    hline(img, 12, 19, 15, C("asphalt", 0))
    hline(img, 13, 18, 15, C("ink", 0))

    # Shallow birch tray (x=2..29, y=4..13): top plane y=4..10, front lip y=11..13
    hline(img, 4, 27, 4, C("cream", 0))
    px(img, 3, 5, C("cream", 0))
    px(img, 28, 5, C("cream", 0))
    vline(img, 2, 6, 12, C("cream", 0))
    vline(img, 29, 6, 12, C("cream", 0))
    hline(img, 3, 28, 13, C("cream", 0))

    # Birch tray interior floor & raised rims
    draw.rectangle([3, 6, 28, 9], fill=C("cream", 3))
    hline(img, 4, 27, 5, C("cream", 5))
    hline(img, 16, 27, 5, C("cream", 4))
    vline(img, 3, 6, 9, C("cream", 6))
    vline(img, 28, 6, 9, C("cream", 4))
    # Interior depth shading around roll seats
    rect(img, 4, 7, 27, 9, C("cream", 2))
    vline(img, 11, 6, 9, C("cream", 1))
    vline(img, 20, 6, 9, C("cream", 1))

    # Tray front rim top bevel (y=10) and front birch bark lip (y=11..12)
    hline(img, 3, 15, 10, C("cream", 6))
    hline(img, 16, 26, 10, C("cream", 5))
    hline(img, 27, 28, 10, C("cream", 4))

    hline(img, 3, 11, 11, C("cream", 5))
    hline(img, 12, 22, 11, C("cream", 4))
    hline(img, 23, 28, 11, C("cream", 3))

    hline(img, 3, 11, 12, C("cream", 3))
    hline(img, 12, 22, 12, C("cream", 2))
    hline(img, 23, 28, 12, C("cream", 1))

    # Characteristic birch-bark lenticel dashes on front/side rim
    hline(img, 5, 6, 11, C("cream", 1))
    px(img, 9, 12, C("cream", 0))
    hline(img, 22, 23, 11, C("cream", 0))
    hline(img, 25, 26, 12, C("cream", 1))
    px(img, 3, 8, C("cream", 3))

    # Plum-red fruit-leather palette shorthand
    M0 = C("maple", 0)  # darkest plum outline & spiral gap
    M1 = C("maple", 1)  # deep plum shadow
    M2 = C("maple", 2)  # rich dark berry-plum
    M3 = C("maple", 3)  # mid berry-plum red
    P1 = C("pink", 1)   # muted plum mid-shadow
    P2 = C("pink", 2)   # plum-rose midlight
    P3 = C("pink", 3)   # glossy berry highlight
    P4 = C("pink", 4)   # high gloss sheen
    P5 = C("pink", 5)   # pinpoint wet specular

    def draw_side_roll(x0):
        # 7px wide roll (x0..x0+6), y=1..10: top barrel y=1..5, curled front face y=5..10
        rows = [
            (1, [None, M0, M0, M0, M0, M0, None]),
            (2, [M0, P3, P5, P4, P3, P2, M0]),
            (3, [M0, P2, P3, M3, P2, M2, M0]),
            (4, [M0, M3, M3, P1, M2, M1, M0]),
            (5, [M0, P3, P4, P3, M3, M2, M0]),
            (6, [M0, P3, M0, M0, M1, P2, M0]),
            (7, [M0, P2, M0, P4, P3, M0, M0]),
            (8, [M0, M3, M1, M0, M2, P2, M0]),
            (9, [M0, M2, M3, P2, M2, M1, M0]),
            (10, [None, M0, M0, M0, M0, M0, None]),
        ]
        for y, cols in rows:
            for dx, col in enumerate(cols):
                if col is not None:
                    px(img, x0 + dx, y, col)

    draw_side_roll(4)
    draw_side_roll(21)

    # Center roll (x=12..19, 8px wide) with glossy strip unrolling forward over the front lip (y=9..14)
    center_rows = [
        (1, [None, M0, M0, M0, M0, M0, M0, None]),
        (2, [M0, P3, P5, P4, P4, P3, P2, M0]),
        (3, [M0, P2, P3, M3, M3, P2, M2, M0]),
        (4, [M0, M3, M3, P1, P1, M2, M1, M0]),
        (5, [M0, P3, P4, P3, P3, M3, M2, M0]),
        (6, [M0, P3, M0, M0, M0, M1, P2, M0]),
        (7, [M0, P2, M0, P4, P3, P2, M0, M0]),
        (8, [M0, M3, M1, M0, M0, M2, P2, M0]),
        # Unrolling bottom layer feeds seamlessly forward onto the lip
        (9, [M0, M2, M3, P2, P2, M3, M2, M0]),
        # Bright glossy specular bar across convex bend over tray lip
        (10, [M0, P3, P4, P5, P4, P3, P2, M0]),
        # Vertical glossy strip draping down front lip
        (11, [M0, M3, P3, P4, P3, M3, M2, M0]),
        (12, [M0, M2, M3, P2, M3, M2, M1, M0]),
        # Slight outward curl at free bottom edge catching light
        (13, [M0, M3, P2, P3, P2, M3, M2, M0]),
        (14, [None, M0, M0, M0, M0, M0, M0, None]),
    ]
    for y, cols in center_rows:
        for dx, col in enumerate(cols):
            if col is not None:
                px(img, 12 + dx, y, col)

    # Cast shadow from unrolled strip onto right side of birch front lip
    px(img, 20, 10, C("cream", 3))
    px(img, 20, 11, C("cream", 1))
    px(img, 20, 12, C("cream", 0))

    return img


def draw_pine_bough_mattress():
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)
    rng = random.Random(107)

    # Opaque contact shadow under posts and low sagging rope bed
    draw.rectangle([4, 26, 43, 28], fill=C("asphalt", 0))
    draw.rectangle([6, 26, 41, 27], fill=C("ink", 0))
    rect(img, 1, 28, 7, 30, C("asphalt", 0))
    rect(img, 2, 28, 6, 29, C("ink", 0))
    rect(img, 40, 28, 46, 30, C("asphalt", 0))
    rect(img, 41, 28, 45, 29, C("ink", 0))

    W = [C("wood", i) for i in range(7)]
    S = [C("straw", i) for i in range(6)]
    F = [C("foliage", i) for i in range(7)]
    L = [C("lawn", i) for i in range(6)]
    MD = [C("midori", i) for i in range(8)]

    def draw_post(x0, y0, y_end, is_left):
        # 5px wide short wooden bed post with chamfered 3/4 top cap and turned neck
        top_hi = W[6] if is_left else W[5]
        top_mid = W[5] if is_left else W[4]
        hline(img, x0 + 1, x0 + 3, y0, W[0])
        px(img, x0, y0 + 1, W[0])
        px(img, x0 + 1, y0 + 1, top_hi)
        px(img, x0 + 2, y0 + 1, top_hi)
        px(img, x0 + 3, y0 + 1, top_mid)
        px(img, x0 + 4, y0 + 1, W[0])

        px(img, x0, y0 + 2, W[0])
        px(img, x0 + 1, y0 + 2, top_mid)
        px(img, x0 + 2, y0 + 2, W[4])
        px(img, x0 + 3, y0 + 2, W[3])
        px(img, x0 + 4, y0 + 2, W[0])

        # Lathed neck groove
        px(img, x0, y0 + 3, W[0])
        px(img, x0 + 1, y0 + 3, W[2])
        px(img, x0 + 2, y0 + 3, W[1])
        px(img, x0 + 3, y0 + 3, W[1])
        px(img, x0 + 4, y0 + 3, W[0])

        for y in range(y0 + 4, y_end):
            shade_shift = 1 if y >= y_end - 2 else 0
            px(img, x0, y, W[0])
            px(img, x0 + 1, y, W[5 - shade_shift])
            px(img, x0 + 2, y, W[4 - shade_shift])
            px(img, x0 + 3, y, W[3 - shade_shift])
            px(img, x0 + 4, y, W[0])
        hline(img, x0 + 1, x0 + 3, y_end, W[0])

    # Back short posts
    draw_post(2, 2, 13, True)
    draw_post(41, 2, 13, False)

    # Back wooden rail (visible near right corner) and side rails
    hline(img, 7, 40, 5, W[0])
    hline(img, 7, 40, 6, W[5])
    rect(img, 7, 7, 40, 8, W[3])
    hline(img, 7, 40, 9, W[0])

    # Left side rail
    for y in range(11, 17):
        px(img, 2, y, W[0])
        px(img, 3, y, W[5])
        px(img, 4, y, W[3])
        px(img, 5, y, W[0])

    # Right side rail (exposed by turned-up mattress corner)
    for y in range(10, 17):
        px(img, 41, y, W[0])
        px(img, 42, y, W[5])
        px(img, 43, y, W[4])
        px(img, 44, y, W[2])
        px(img, 45, y, W[0])

    # Exposed interior recess & thick crisscross rope webbing (x=22..41, y=8..21)
    rect(img, 22, 8, 41, 21, C("ink", 0))
    # Outline rope holes with straw[0] around 2px thick ropes
    h_ropes = [10, 14, 18]  # each 2px tall: y, y+1
    v_ropes = [27, 31, 35, 39]  # each 2px wide: x, x+1

    for ry in h_ropes:
        hline(img, 22, 41, ry - 1, S[0])
        hline(img, 22, 41, ry, S[4])
        hline(img, 22, 41, ry + 1, S[2])
        hline(img, 22, 41, ry + 2, S[0])
        # Wrap horizontal rope over the exposed right wooden rail
        px(img, 42, ry, S[5])
        px(img, 43, ry, S[4])
        px(img, 44, ry, S[2])
        px(img, 42, ry + 1, S[3])
        px(img, 43, ry + 1, S[2])
        px(img, 44, ry + 1, S[1])

    for ix, rx in enumerate(v_ropes):
        for y in range(8, 22):
            if img.getpixel((rx - 1, y)) == C("ink", 0):
                px(img, rx - 1, y, S[0])
            if img.getpixel((rx + 2, y)) == C("ink", 0):
                px(img, rx + 2, y, S[0])
        # Vertical rope base pass
        vline(img, rx, 8, 21, S[4])
        vline(img, rx + 1, 8, 21, S[2])
        # Wrap over back rail if visible
        if rx >= 35:
            px(img, rx, 6, S[5])
            px(img, rx + 1, 6, S[3])
            px(img, rx, 7, S[4])
            px(img, rx + 1, 7, S[2])

    # True over/under basketweave shading at rope intersections
    for ix, rx in enumerate(v_ropes):
        for iy, ry in enumerate(h_ropes):
            if (ix + iy) % 2 == 0:
                # Vertical rope passes OVER horizontal rope
                px(img, rx, ry, S[5])
                px(img, rx + 1, ry, S[3])
                px(img, rx, ry + 1, S[4])
                px(img, rx + 1, ry + 1, S[2])
                px(img, rx - 1, ry, S[1])
                px(img, rx - 1, ry + 1, S[0])
                px(img, rx + 2, ry, S[1])
                px(img, rx + 2, ry + 1, S[0])
            else:
                # Horizontal rope passes OVER vertical rope
                px(img, rx, ry, S[5])
                px(img, rx + 1, ry, S[4])
                px(img, rx, ry + 1, S[3])
                px(img, rx + 1, ry + 1, S[2])
                px(img, rx, ry - 1, S[1])
                px(img, rx + 1, ry - 1, S[0])
                px(img, rx, ry + 2, S[1])
                px(img, rx + 1, ry + 2, S[0])

    # Front wooden rail (x=7..40, y=21..25) with rope bindings wrapped around exposed right half
    hline(img, 7, 40, 21, W[0])
    hline(img, 7, 40, 22, W[5])
    hline(img, 7, 40, 23, W[4])
    hline(img, 7, 40, 24, W[2])
    hline(img, 7, 40, 25, W[0])
    for rx in v_ropes:
        px(img, rx, 21, S[4])
        px(img, rx + 1, 21, S[3])
        px(img, rx, 22, S[5])
        px(img, rx + 1, 22, S[4])
        px(img, rx, 23, S[4])
        px(img, rx + 1, 23, S[2])
        px(img, rx, 24, S[2])
        px(img, rx + 1, 24, S[1])
        px(img, rx - 1, 22, W[3])
        px(img, rx + 2, 23, W[2])

    # Cast shadow on webbing right next to the lifted mattress fold (x + y == 48..49)
    for y in range(8, 22):
        for x in range(24, 41):
            if 48 <= x + y <= 49:
                cur = img.getpixel((x, y))
                if cur in (S[5], S[4], S[3], S[2]):
                    px(img, x, y, S[1])
                elif cur == S[1]:
                    px(img, x, y, S[0])

    # Bulging green mattress sagging between the four posts (cut diagonally at x + y <= 47)
    def top_back_y(x):
        # Puffs up near outer posts (y=3), sags gently down in middle span (y=5)
        if x <= 12:
            return 3
        if x <= 16:
            return 4
        if x <= 27:
            return 5
        if x <= 31:
            return 4
        return 3

    def front_crease_y(x):
        # Crease between top surface and front belly sags downward in center
        if x <= 9:
            return 15
        if x <= 13:
            return 16
        if x <= 21:
            return 17
        return 16

    def front_bot_y(x):
        # Heavy front belly droops over upper edge of front rail in center
        if x <= 8:
            return 21
        if x <= 11:
            return 22
        if x <= 14:
            return 23
        if x <= 21:
            return 24
        return 23

    mattress_pixels = set()
    for x in range(5, 41):
        yb0 = top_back_y(x)
        yb1 = front_bot_y(x)
        for y in range(yb0, yb1 + 1):
            # Left rounded bolster contour
            if x == 5 and (y < 6 or y > 19):
                continue
            if x == 6 and (y < 4 or y > 20):
                continue
            # Cut off front-right corner along diagonal fold hinge (x + y <= 47)
            if x + y <= 47:
                mattress_pixels.add((x, y))

    for x, y in mattress_pixels:
        # Check if boundary pixel of mattress
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in mattress_pixels:
                is_edge = True
                break
        if is_edge:
            px(img, x, y, F[0])
            continue

        yc = front_crease_y(x)
        yb = front_bot_y(x)
        yt = top_back_y(x)

        if y < yc:
            # 3/4 Top plane of bulging, center-sagging mattress
            if x <= 13:
                # High left bolster dome catching top-left light
                col = F[6] if (7 <= x <= 11 and yt + 1 <= y <= yt + 4) else F[5]
                if y >= yc - 2:
                    col = F[4]
            elif x <= 20:
                # Left slope dipping into center sag trough
                col = F[3] if y >= yt + 3 else F[4]
                if 15 <= x <= 18 and 9 <= y <= 13:
                    col = F[2]
            elif x <= 30:
                # Right slope rising out of center sag back toward right puff
                col = L[4] if y <= yt + 4 else F[4]
                if x >= 27 and y <= yt + 3:
                    col = F[5]
            else:
                # Upper-right corner puff
                col = F[5] if y <= yt + 3 else F[4]
            px(img, x, y, col)
        elif y == yc:
            # Rounded upper ridge of sagging front bolster
            px(img, x, y, F[5] if x <= 15 else F[4])
        else:
            # Front bulging face of mattress with vertical sag pleats
            rel = y - yc
            span = max(1, yb - yc)
            if rel >= span - 1:
                col = F[1]
            elif rel >= span - 2:
                col = F[2]
            else:
                col = F[4] if x <= 11 else F[3]
            # Heavy fabric sag pleats along front belly
            if x in (12, 17, 22) and rel < span - 1:
                col = F[2]
            elif x in (13, 18) and rel <= 2:
                col = F[4]
            px(img, x, y, col)

    # Tufted dimples & subtle pine-bough texture clusters on mattress top plane
    for tx, ty in ((10, 9), (17, 11), (24, 11), (32, 7)):
        px(img, tx, ty, F[1])
        px(img, tx + 1, ty, F[2])
        px(img, tx + 1, ty + 1, F[5])
        px(img, tx, ty - 1, F[5])

    for _ in range(14):
        nx = rng.randint(8, 35)
        ny = rng.randint(5, 15)
        if (nx, ny) in mattress_pixels and nx + ny <= 43 and ny < front_crease_y(nx) - 1:
            px(img, nx, ny, F[2] if (nx + ny) % 2 == 0 else F[5])

    # Turned-up front-right corner flap folding up-left from hinge (24,23)-(39,8) to tip (27,7)
    # Barycentric fill of triangle A=(24,23), B=(39,8), C=(27,7)
    ax, ay = 24.0, 23.0
    bx, by = 39.0, 8.0
    cx, cy = 27.0, 7.0

    def in_flap(px_x, px_y):
        v0x, v0y = cx - ax, cy - ay
        v1x, v1y = bx - ax, by - ay
        v2x, v2y = px_x - ax, px_y - ay
        dot00 = v0x * v0x + v0y * v0y
        dot01 = v0x * v1x + v0y * v1y
        dot02 = v0x * v2x + v0y * v2y
        dot11 = v1x * v1x + v1y * v1y
        dot12 = v1x * v2x + v1y * v2y
        inv = 1.0 / (dot00 * dot11 - dot01 * dot01)
        u = (dot11 * dot02 - dot01 * dot12) * inv
        v = (dot00 * dot12 - dot01 * dot02) * inv
        return u >= -0.03 and v >= -0.03 and (u + v) <= 1.04

    flap_pixels = set()
    for y in range(7, 24):
        for x in range(24, 40):
            if x + y <= 47 and in_flap(x, y):
                flap_pixels.add((x, y))

    # Soft cast shadow from upturned flap onto top of mattress along left edge
    for x, y in flap_pixels:
        if (x - 1, y) in mattress_pixels and (x - 1, y) not in flap_pixels:
            px(img, x - 1, y, F[1])
        if (x - 2, y + 1) in mattress_pixels and (x - 2, y + 1) not in flap_pixels:
            px(img, x - 2, y + 1, F[2])

    for x, y in flap_pixels:
        is_border = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in flap_pixels:
                is_border = True
                break
        if is_border:
            # Hinge fold line gets smooth dark-green crease, lifted edges get midori[0]/foliage[0]
            if x + y >= 46:
                px(img, x, y, MD[2])
            else:
                px(img, x, y, MD[0])
        else:
            # Rolled green piping near lifted outer edge, sage underside ticking inside
            near_outer = ((x - 1, y) not in flap_pixels) or ((x, y - 1) not in flap_pixels)
            if near_outer and x + y <= 45:
                px(img, x, y, F[6] if y <= 13 else F[5])
            else:
                d_fold = 47 - (x + y)
                if d_fold >= 9:
                    px(img, x, y, MD[6])
                elif d_fold >= 6:
                    px(img, x, y, MD[5])
                elif d_fold >= 3:
                    px(img, x, y, MD[4])
                else:
                    px(img, x, y, MD[3])

    # Tiny green pine-bough needle sprig peeking from corner seam over the fold
    px(img, 26, 21, F[4])
    px(img, 27, 22, F[5])
    px(img, 37, 10, F[4])
    px(img, 38, 10, F[5])

    # Foreground short posts drawn last for clean 3/4 depth overlap
    draw_post(2, 16, 29, True)
    draw_post(41, 16, 29, False)

    return img


def draw_wicker_pack_chair():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    CD = [C("cedar", i) for i in range(7)]   # woven wicker pack basket
    ST = [C("stone", i) for i in range(7)]   # pale ash wood runners
    WD = [C("wood", i) for i in range(7)]    # fold-out plank seat
    BR = [C("brick", i) for i in range(7)]   # pair of leather shoulder loops
    MT = [C("steel", i) for i in range(7)]   # metal folding hinges

    # Contact shadows under the two ash runners and basket base (gap left open between runners)
    rect(img, 3, 27, 8, 30, C("asphalt", 0))
    rect(img, 4, 28, 7, 29, C("ink", 0))
    rect(img, 18, 27, 23, 30, C("asphalt", 0))
    rect(img, 19, 28, 22, 29, C("ink", 0))
    rect(img, 7, 25, 18, 26, C("asphalt", 0))
    hline(img, 8, 17, 25, C("ink", 0))
    rect(img, 23, 21, 27, 22, C("asphalt", 0))  # subtle ground shadow or keep clean? Remove airborne shadow!
    rect(img, 23, 21, 27, 22, TRANSPARENT)

    # Rear tail of left ash runner peeking out behind basket base
    px(img, 3, 21, ST[0])
    px(img, 4, 21, ST[0])
    px(img, 3, 22, ST[0])
    px(img, 4, 22, ST[5])
    px(img, 3, 23, ST[0])
    px(img, 4, 23, ST[3])
    px(img, 3, 24, ST[0])
    px(img, 4, 24, ST[0])

    # Pair of leather shoulder loops visible at right side (x=21..29, y=5..21)
    # Loop 1 (inner/upper back strap: x=21..26, y=5..16)
    hline(img, 22, 24, 5, BR[0])
    hline(img, 22, 24, 6, BR[4])
    px(img, 25, 6, BR[0])
    hline(img, 22, 24, 7, BR[0])
    px(img, 25, 7, BR[3])
    px(img, 26, 7, BR[0])
    for y in range(8, 14):
        px(img, 24, y, BR[0])
        px(img, 25, y, BR[3] if y < 11 else BR[2])
        px(img, 26, y, BR[0])
    px(img, 25, 14, BR[2])
    px(img, 26, 14, BR[0])
    hline(img, 22, 24, 14, BR[0])
    hline(img, 22, 24, 15, BR[2])
    px(img, 25, 15, BR[0])
    hline(img, 22, 24, 16, BR[0])

    # Loop 2 (outer/lower front strap: x=21..29, y=9..21, overlapping with open center)
    hline(img, 22, 26, 9, BR[0])
    px(img, 27, 10, BR[0])
    hline(img, 22, 26, 10, BR[5])
    px(img, 26, 10, BR[4])
    hline(img, 22, 25, 11, BR[0])
    px(img, 26, 11, BR[3])
    px(img, 27, 11, BR[4])
    px(img, 28, 11, BR[0])
    for y in range(12, 19):
        px(img, 26, y, BR[0])
        px(img, 27, y, BR[4] if y < 15 else BR[3])
        px(img, 28, y, BR[3] if y < 16 else BR[2])
        px(img, 29, y, BR[0])
    # Brass adjustment buckle glint on outer shoulder strap
    px(img, 27, 15, C("yellow", 4))
    px(img, 28, 15, C("yellow", 3))
    hline(img, 22, 25, 19, BR[0])
    px(img, 26, 19, BR[3])
    px(img, 27, 19, BR[2])
    px(img, 28, 19, BR[0])
    hline(img, 22, 26, 20, BR[2])
    px(img, 27, 20, BR[0])
    hline(img, 22, 26, 21, BR[0])

    # Tall wicker pack basket (x=5..21, y=1..24)
    # 1. Top plane (y=1..8): open 3/4 basket mouth with braided wicker rim
    hline(img, 7, 19, 1, CD[0])
    px(img, 6, 2, CD[0])
    px(img, 20, 2, CD[0])
    for x in range(7, 20):
        px(img, x, 2, CD[6] if (x % 2 == 0 and x < 16) else CD[5])

    for y in range(3, 7):
        px(img, 5, y, CD[0])
        px(img, 6, y, CD[6] if y % 2 == 1 else CD[5])
        px(img, 7, y, CD[5] if y % 2 == 1 else CD[4])
        px(img, 19, y, CD[4] if y % 2 == 0 else CD[3])
        px(img, 20, y, CD[3] if y % 2 == 0 else CD[2])
        px(img, 21, y, CD[0])

    # Dark shaded woven interior back wall visible inside 3/4 basket opening
    hline(img, 8, 18, 3, CD[0])
    for y in (4, 5):
        for x in range(8, 19):
            px(img, x, y, CD[2] if ((x + y) % 2 == 0 and x < 15) else CD[1])
    hline(img, 8, 18, 6, CD[0])

    # Front braided rim top bevel (y=7) and collar shadow (y=8)
    px(img, 5, 7, CD[0])
    px(img, 21, 7, CD[0])
    for x in range(6, 21):
        if x < 13:
            col = CD[6] if x % 2 == 1 else CD[5]
        elif x < 18:
            col = CD[5] if x % 2 == 1 else CD[4]
        else:
            col = CD[4] if x % 2 == 1 else CD[3]
        px(img, x, 7, col)

    px(img, 5, 8, CD[0])
    px(img, 21, 8, CD[0])
    for x in range(6, 21):
        px(img, x, 8, CD[2] if x < 14 else CD[1])

    # 2. Tall woven wicker basket front body (y=9..24)
    for y in range(9, 24):
        px(img, 5, y, CD[0])
        px(img, 21, y, CD[0])
        for x in range(6, 21):
            weave_hi = ((x - 6 + (y % 2)) // 2) % 2 == 0
            if y == 12:
                # Horizontal woven structural hoop
                col = CD[6] if x < 10 else (CD[5] if x < 16 else CD[3])
            elif y == 13:
                col = CD[2] if x < 14 else CD[1]
            elif y >= 22:
                # Shadowed lower basket base under overhanging plank seat
                col = CD[2] if (weave_hi and x < 15) else CD[1]
            else:
                if x <= 9:
                    col = CD[5] if weave_hi else CD[3]
                    if x == 7 and weave_hi and y < 15:
                        col = CD[6]
                elif x <= 15:
                    col = CD[4] if weave_hi else CD[2]
                else:
                    col = CD[3] if weave_hi else CD[1]
            px(img, x, y, col)
    hline(img, 6, 20, 24, CD[0])
    # Brass strap anchor rivets on right side of basket
    px(img, 21, 10, C("yellow", 4))
    px(img, 21, 20, C("yellow", 3))

    # Two pale ash wood runners extending forward under basket & folded-out seat
    def draw_ash_runner(x0):
        # Runner beam (x0..x0+3) from y=24 forward to upturned sled tip at y=25..29
        for y in range(24, 28):
            px(img, x0, y, ST[0])
            px(img, x0 + 1, y, ST[5])
            px(img, x0 + 2, y, ST[4])
            px(img, x0 + 3, y, ST[0])
        # Upturned front runner prow (curls upward at front toe)
        px(img, x0, 28, ST[0])
        px(img, x0 + 1, 28, ST[3])
        px(img, x0 + 2, 28, ST[2])
        px(img, x0 + 3, 28, ST[0])
        hline(img, x0 + 1, x0 + 2, 29, ST[0])

        # Raised curved tip cap at front end (y=25..27) catching top-left light
        hline(img, x0 + 1, x0 + 2, 25, ST[0])
        px(img, x0 + 1, 26, ST[6])
        px(img, x0 + 2, 26, ST[5])
        px(img, x0 + 1, 27, ST[5])
        px(img, x0 + 2, 27, ST[3])

    draw_ash_runner(4)
    draw_ash_runner(19)

    # Folded-out plank seat from the front of the basket (x=3..23, y=15..22)
    # Two metal folding hinges joining plank seat to basket front
    for hx in (7, 18):
        px(img, hx, 14, MT[0])
        px(img, hx + 1, 14, MT[0])
        px(img, hx, 15, MT[5])
        px(img, hx + 1, 15, MT[3])

    hline(img, 4, 6, 15, WD[0])
    hline(img, 9, 17, 15, WD[0])
    hline(img, 20, 22, 15, WD[0])

    # Top plane of plank seat (two wide boards: y=16..17 and y=19..20, seam at y=18)
    for y in range(16, 21):
        px(img, 3, y, WD[0])
        px(img, 23, y, WD[0])
        for x in range(4, 23):
            if y == 18:
                col = WD[2] if x < 14 else WD[1]
            elif y in (16, 19):
                col = WD[6] if x < 10 else (WD[5] if x < 18 else WD[4])
            else:
                col = WD[5] if x < 12 else (WD[4] if x < 19 else WD[3])
            px(img, x, y, col)
    # Subtle wood grain & nail heads on seat planks
    hline(img, 11, 14, 17, WD[4])
    hline(img, 7, 10, 20, WD[4])
    px(img, 5, 17, MT[2])
    px(img, 21, 17, MT[2])
    px(img, 5, 19, MT[2])
    px(img, 21, 19, MT[2])

    # Front vertical edge thickness of plank seat (y=21..22)
    px(img, 3, 21, WD[0])
    px(img, 23, 21, WD[0])
    for x in range(4, 23):
        px(img, x, 21, WD[3] if x < 14 else WD[2])
    hline(img, 4, 22, 22, WD[0])

    # Folding wooden support struts resting down onto the two ash runners (y=23..25)
    for y in range(23, 25):
        px(img, 4, y, WD[0])
        px(img, 5, y, WD[4])
        px(img, 6, y, WD[2])
        px(img, 7, y, WD[0])

        px(img, 19, y, WD[0])
        px(img, 20, y, WD[4])
        px(img, 21, y, WD[2])
        px(img, 22, y, WD[0])

    # Cross-brace bar under seat connecting the two struts
    hline(img, 8, 18, 23, WD[1])
    hline(img, 8, 18, 24, WD[0])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-berry-leather-rolls", (32, 16), draw_berry_leather_rolls()),
        ("fa-pine-bough-mattress", (48, 32), draw_pine_bough_mattress()),
        ("fa-wicker-pack-chair", (32, 32), draw_wicker_pack_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()