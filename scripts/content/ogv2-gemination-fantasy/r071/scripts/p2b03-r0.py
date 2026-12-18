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


P = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in P.values() for c in cols}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h and color is not None:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        hline(img, x0, x1, y, color)


def in_ellipse(x, y, cx, cy, rx, ry):
    dx = (x - cx) / rx
    dy = (y - cy) / ry
    return (dx * dx + dy * dy) <= 1.0


def validate_sprite(img, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"Expected size {(expected_w, expected_h)}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_w
            y = idx // expected_w
            raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_w
            y = idx // expected_w
            raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in palette")


def draw_hazel_stick_seat():
    """32x32: Triangular rawhide seat spanning three thick hazel forks,
    with the rear pair meeting above it to form an open pointed back."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = P["wood"]
    cedar = P["cedar"]
    cream = P["cream"]
    ink = P["ink"]
    pave = P["pavement"]

    # 1. Opaque contact shadow pools under the three feet + subtle center drop shadow
    # Rear-left foot shadow
    hline(img, 4, 9, 25, pave[0])
    hline(img, 5, 9, 26, pave[0])
    hline(img, 5, 8, 25, ink[0])
    hline(img, 6, 8, 26, ink[0])
    # Rear-right foot shadow
    hline(img, 22, 27, 25, pave[0])
    hline(img, 23, 28, 26, pave[0])
    hline(img, 23, 26, 25, ink[0])
    hline(img, 24, 27, 26, ink[0])
    # Front-center foot & center drop shadow
    hline(img, 12, 19, 28, pave[0])
    hline(img, 12, 20, 29, pave[0])
    hline(img, 13, 19, 30, pave[0])
    hline(img, 14, 18, 29, ink[0])
    hline(img, 15, 18, 30, ink[0])

    # 2. Lower triangular hazel cross-stretchers bracing the three legs
    # Rear horizontal stretcher (y=20..22)
    hline(img, 8, 23, 20, wood[0])
    for x in range(8, 24):
        put(img, x, 21, wood[4] if x < 16 else wood[3])
    put(img, 11, 21, wood[5])
    put(img, 19, 21, wood[4])
    hline(img, 8, 23, 22, wood[0])

    # Left-front diagonal stretcher
    for i in range(9):
        sx = 7 + i
        sy = 22 + (i // 2)
        put(img, sx, sy - 1, wood[0])
        put(img, sx, sy, wood[4] if i < 5 else wood[3])
        put(img, sx, sy + 1, wood[2])
        put(img, sx, sy + 2, wood[0])

    # Right-front diagonal stretcher
    for i in range(9):
        sx = 24 - i
        sy = 22 + (i // 2)
        put(img, sx, sy - 1, wood[0])
        put(img, sx, sy, wood[3] if i > 4 else wood[2])
        put(img, sx, sy + 1, wood[1])
        put(img, sx, sy + 2, wood[0])

    # 3. Rear-left thick hazel fork (lower leg + side fork notch + upper back pole)
    for y in range(15, 25):
        xl = 6 if y < 20 else 5
        put(img, xl, y, wood[0])
        if y in (16, 17):
            put(img, xl + 1, y, wood[3])
            put(img, xl + 2, y, wood[2])
        else:
            put(img, xl + 1, y, wood[5])
            put(img, xl + 2, y, wood[3])
        put(img, xl + 3, y, wood[0])
    put(img, 6, 20, wood[6])  # hazel bark lenticel fleck
    put(img, 6, 23, wood[6])
    hline(img, 5, 8, 25, wood[0])

    # Outer fork crotch stub cradling left seat corner (lopped pale wood end)
    for x, y, c in [
        (4, 16, wood[0]), (5, 16, wood[4]), (6, 16, wood[3]),
        (3, 15, wood[0]), (4, 15, wood[5]), (5, 15, wood[3]),
        (3, 14, wood[0]), (4, 14, cedar[5]), (5, 14, cedar[4]), (6, 14, wood[0]),
        (4, 13, wood[0]), (5, 13, wood[0]),
    ]:
        put(img, x, y, c)

    # 4. Rear-right thick hazel fork (lower leg + side fork notch + upper back pole)
    for y in range(15, 25):
        xl = 22 if y < 20 else 23
        put(img, xl, y, wood[0])
        if y in (16, 17):
            put(img, xl + 1, y, wood[2])
            put(img, xl + 2, y, wood[1])
        else:
            put(img, xl + 1, y, wood[4])
            put(img, xl + 2, y, wood[2])
        put(img, xl + 3, y, wood[0])
    put(img, 24, 21, wood[5])  # hazel bark lenticel fleck
    hline(img, 23, 26, 25, wood[0])

    # Outer fork crotch stub cradling right seat corner
    for x, y, c in [
        (25, 16, wood[3]), (26, 16, wood[2]), (27, 16, wood[0]),
        (26, 15, wood[3]), (27, 15, wood[1]), (28, 15, wood[0]),
        (25, 14, wood[0]), (26, 14, cedar[4]), (27, 14, cedar[3]), (28, 14, wood[0]),
        (26, 13, wood[0]), (27, 13, wood[0]),
    ]:
        put(img, x, y, c)

    # 5. Converging rear pair forming the open pointed back above the seat (y=1..14)
    for y in range(3, 15):
        xl = int(round(13 - (y - 3) * 7.0 / 11.0))
        # Left diagonal pole
        put(img, xl, y, wood[0])
        put(img, xl + 1, y, wood[5])
        put(img, xl + 2, y, wood[3])
        put(img, xl + 3, y, wood[0])
        if y in (7, 11):
            put(img, xl + 1, y, wood[6])

        # Right diagonal pole (leaves clear transparent triangle in between)
        xr = 28 - xl
        put(img, xr, y, wood[0])
        put(img, xr + 1, y, wood[4])
        put(img, xr + 2, y, wood[2])
        put(img, xr + 3, y, wood[0])
        if y in (6, 12):
            put(img, xr + 1, y, wood[5])

    # Small trimmed fork stubs along the upper hazel poles
    for x, y, c in [
        (8, 9, wood[0]), (9, 9, wood[4]),
        (7, 8, wood[0]), (8, 8, cedar[5]), (9, 8, wood[4]),
        (7, 7, wood[0]), (8, 7, wood[0]), (9, 7, wood[0]),
        (22, 10, wood[2]), (23, 10, wood[0]),
        (22, 9, wood[3]), (23, 9, cedar[4]), (24, 9, wood[0]),
        (22, 8, wood[0]), (23, 8, wood[0]), (24, 8, wood[0]),
    ]:
        put(img, x, y, c)

    # Interlocked pointed fork peak & rawhide binding at apex (y=1..5)
    for x, y, c in [
        (15, 1, wood[0]), (16, 1, wood[0]),
        (14, 2, wood[0]), (15, 2, cedar[5]), (16, 2, wood[4]), (17, 2, wood[0]),
        (13, 3, cream[0]), (14, 3, cream[5]), (15, 3, cream[4]), (16, 3, cream[3]), (17, 3, cream[2]), (18, 3, cream[0]),
        (13, 4, cream[0]), (14, 4, cream[4]), (15, 4, cream[2]), (16, 4, cream[4]), (17, 4, cream[1]), (18, 4, cream[0]),
        (14, 5, cream[0]), (15, 5, cream[3]), (16, 5, cream[2]), (17, 5, cream[0]),
    ]:
        put(img, x, y, c)

    # 6. Front-center thick hazel fork leg (y=21..29) cradling the front point of seat
    for y in range(23, 29):
        put(img, 14, y, wood[0])
        if y == 24:
            put(img, 15, y, wood[3])
            put(img, 16, y, wood[1])
        else:
            put(img, 15, y, wood[5])
            put(img, 16, y, wood[3])
        put(img, 17, y, wood[0])
    put(img, 15, 26, wood[6])
    hline(img, 14, 17, 29, wood[0])

    # Front Y-fork prongs hugging left & right of seat vertex
    for x, y, c in [
        (13, 23, wood[0]), (14, 23, wood[4]),
        (12, 22, wood[0]), (13, 22, wood[5]), (14, 22, wood[3]),
        (12, 21, wood[0]), (13, 21, cedar[5]), (14, 21, wood[0]),
        (17, 23, wood[2]), (18, 23, wood[0]),
        (17, 22, wood[2]), (18, 22, wood[3]), (19, 22, wood[0]),
        (17, 21, wood[0]), (18, 21, cedar[4]), (19, 21, wood[0]),
    ]:
        put(img, x, y, c)

    # 7. Triangular taut rawhide seat (top plane y=14..22 + laced front skirts y=16..24)
    # Rear outline with 1px natural tension sag in center
    hline(img, 7, 10, 14, cream[0])
    hline(img, 21, 24, 14, cream[0])
    hline(img, 11, 20, 15, cream[0])

    # Fill triangular top plane
    for dy in range(8):
        y = 15 + dy
        lx = 7 + dy
        rx = 24 - dy
        for x in range(lx, rx + 1):
            if y == 15 and 11 <= x <= 20:
                continue  # keep rear tension outline
            # Top-left lit stretched hide with shallow sunken center dish
            if x <= lx + 1:
                col = cream[6] if dy < 5 else cream[5]
            elif x >= rx - 1:
                col = cream[4] if dy < 4 else cream[3]
            elif 16 <= y <= 19 and 12 <= x <= 19:
                if x >= 16 and y <= 17:
                    col = cream[2]
                elif x >= 15:
                    col = cream[3]
                else:
                    col = cream[4]
            else:
                col = cream[5] if x < 16 else cream[4]
            put(img, x, y, col)

        # Rolled rawhide front-left & front-right apron thickness with lacing stitches
        put(img, lx, y + 1, cream[1] if (dy % 2 == 1) else cream[3])
        put(img, lx, y + 2, cream[0])
        put(img, rx, y + 1, cream[1] if (dy % 2 == 1) else cream[2])
        put(img, rx, y + 2, cream[0])

    # Outer corner outlines and front point rawhide wrap
    put(img, 6, 15, cream[0])
    put(img, 6, 16, cream[0])
    put(img, 25, 15, cream[0])
    put(img, 25, 16, cream[0])
    for x, c in [(14, cream[3]), (15, cream[4]), (16, cream[2]), (17, cream[1])]:
        put(img, x, 23, c)
        put(img, x, 24, cream[0])

    return img


def draw_oatcake_press():
    """32x32: Round wooden oatcake press standing on a low block,
    its hinged upper disk tilted back to expose a pale flat cake on the lower disk."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = P["wood"]
    cedar = P["cedar"]
    cream = P["cream"]
    straw = P["straw"]
    steel = P["steel"]
    ink = P["ink"]
    pave = P["pavement"]

    # 1. Contact shadow under the low wooden block
    hline(img, 5, 29, 28, pave[0])
    hline(img, 4, 29, 29, pave[0])
    hline(img, 5, 10, 30, pave[0])
    hline(img, 22, 28, 30, pave[0])
    hline(img, 5, 28, 28, ink[0])
    hline(img, 5, 9, 29, ink[0])
    hline(img, 23, 27, 29, ink[0])

    # 2. Low wooden block (heavy timber plinth, x=3..28, y=16..28)
    # Top plane (y=16..23) with 1px chamfered outer corners
    hline(img, 4, 27, 16, wood[0])
    for y in range(17, 24):
        put(img, 3, y, wood[0])
        put(img, 28, y, wood[0])
        for x in range(4, 28):
            if y == 17 and x < 16:
                col = wood[5]
            elif x < 14:
                col = wood[4]
            else:
                col = wood[3]
            if y in (19, 22) and (x + y) % 5 == 0:
                col = wood[2]
            put(img, x, y, col)

    # Cast shadow of round lower disk onto right/rear of block top
    for y in range(17, 24):
        for x in range(4, 28):
            if in_ellipse(x, y, 16.5, 19.3, 9.2, 4.5):
                put(img, x, y, wood[1])

    # Front chamfer bevel of block (y=24)
    put(img, 3, 24, wood[0])
    for x in range(4, 28):
        if x < 10:
            col = wood[6] if 5 <= x <= 8 else wood[5]
        elif x < 18:
            col = wood[5]
        elif x < 23:
            col = wood[4]
        else:
            col = wood[3]
        put(img, x, 24, col)
    put(img, 28, 24, wood[0])

    # Front vertical face of block (y=25..26) + integrated corner feet (y=27..28)
    for y in (25, 26):
        put(img, 3, y, wood[0])
        put(img, 28, y, wood[0])
        for x in range(4, 28):
            if x < 12:
                col = wood[3]
            elif x < 21:
                col = wood[2]
            else:
                col = wood[1]
            put(img, x, y, col)
    # Subtle timber grain checks on block front
    hline(img, 6, 9, 25, wood[4])
    hline(img, 14, 17, 26, wood[1])
    hline(img, 22, 25, 25, wood[2])

    # Recessed center span at y=27 & corner block feet at x=3..9 and x=22..28
    hline(img, 10, 21, 27, wood[0])
    put(img, 3, 27, wood[0])
    hline(img, 4, 8, 27, wood[2])
    put(img, 9, 27, wood[0])
    hline(img, 4, 8, 28, wood[0])

    put(img, 22, 27, wood[0])
    hline(img, 23, 27, 27, wood[1])
    put(img, 28, 27, wood[0])
    hline(img, 23, 27, 28, wood[0])

    # 3. Round lower wooden disk of the oatcake press (cedar ramp)
    cx, cy, rx, ry = 15.5, 18.2, 9.2, 4.3

    def in_lower_cyl(px, py):
        return (
            in_ellipse(px, py, cx, cy, rx, ry)
            or in_ellipse(px, py, cx, cy + 1.0, rx, ry)
            or in_ellipse(px, py, cx, cy + 2.0, rx, ry)
        )

    for y in range(13, 26):
        for x in range(5, 27):
            if not in_lower_cyl(x, y):
                continue
            is_outer = not (
                in_lower_cyl(x - 1, y)
                and in_lower_cyl(x + 1, y)
                and in_lower_cyl(x, y - 1)
                and in_lower_cyl(x, y + 1)
            )
            if is_outer:
                put(img, x, y, cedar[0])
            elif in_ellipse(x, y, cx, cy, rx, ry):
                # Check front bevel separating top face from cylinder wall
                if not in_ellipse(x, y + 1, cx, cy, rx, ry):
                    put(img, x, y, cedar[5] if x < 16 else cedar[3])
                else:
                    dx = (x - cx) / rx
                    dy = (y - cy) / ry
                    lit = -0.55 * dx - 0.45 * dy
                    if lit > 0.32:
                        col = cedar[6] if lit > 0.52 else cedar[5]
                    elif lit > -0.15:
                        col = cedar[4]
                    else:
                        col = cedar[3]
                    if y in (16, 20) and (x + y) % 4 == 0 and col != cedar[3]:
                        col = cedar[3]
                    put(img, x, y, col)
            else:
                # Vertical front rim of lower disk
                if x < 10:
                    col = cedar[3]
                elif x < 16:
                    col = cedar[4]
                elif x < 21:
                    col = cedar[2]
                else:
                    col = cedar[1]
                put(img, x, y, col)

    # 4. Pale flat oatcake resting on the center of the lower disk (cream + straw)
    ocx, ocy, orx, ory = 15.5, 18.0, 5.7, 2.5

    def in_cake(px, py):
        return in_ellipse(px, py, ocx, ocy, orx, ory) or in_ellipse(px, py, ocx, ocy + 0.7, orx, ory)

    for y in range(15, 22):
        for x in range(9, 23):
            if not in_cake(x, y):
                continue
            is_outer = not (
                in_cake(x - 1, y)
                and in_cake(x + 1, y)
                and in_cake(x, y - 1)
                and in_cake(x, y + 1)
            )
            if is_outer:
                put(img, x, y, cream[0])
            elif not in_ellipse(x, y, ocx, ocy, orx, ory):
                put(img, x, y, cream[3] if x < 16 else cream[2])
            else:
                dx = (x - ocx) / orx
                dy = (y - ocy) / ory
                lit = -0.5 * dx - 0.5 * dy
                if lit > 0.15:
                    col = cream[6]
                elif lit > -0.35:
                    col = cream[5]
                else:
                    col = cream[4]
                put(img, x, y, col)

    # Toasted oat speckles & subtle traditional cross-score on flat oatcake
    for x, y, c in [
        (13, 17, straw[4]), (17, 17, cream[3]),
        (15, 18, cream[4]), (16, 18, cream[4]),
        (12, 18, cream[4]), (18, 19, straw[4]),
        (14, 19, cream[3]),
    ]:
        put(img, x, y, c)

    # 5. Hinged upper wooden disk tilted back + top press handle + rear iron hinges
    # Short wooden lever handle grip protruding above tilted upper disk (y=1..3)
    hline(img, 14, 17, 1, cedar[0])
    for y, c_left, c_mid in [(2, cedar[6], cedar[5]), (3, cedar[5], cedar[4])]:
        put(img, 13, y, cedar[0])
        put(img, 14, y, c_left)
        put(img, 15, y, c_mid)
        put(img, 16, y, cedar[3])
        put(img, 17, y, cedar[2])
        put(img, 18, y, cedar[0])

    # Combined 3D tilted upper disk (pressing underside face + 2px rear/top rim)
    ucx, ucy, urx, ury = 15.5, 8.7, 8.6, 5.2
    bcx, bcy = 15.9, 7.5

    def in_upper_all(px, py):
        return in_ellipse(px, py, ucx, ucy, urx, ury) or in_ellipse(px, py, bcx, bcy, urx, ury)

    for y in range(2, 15):
        for x in range(6, 26):
            if not in_upper_all(x, y):
                continue
            is_outer = not (
                in_upper_all(x - 1, y)
                and in_upper_all(x + 1, y)
                and in_upper_all(x, y - 1)
                and in_upper_all(x, y + 1)
            )
            if is_outer:
                put(img, x, y, cedar[0])
            elif not in_ellipse(x, y, ucx, ucy, urx, ury):
                # Exposed upper/right curved wooden rim thickness
                if x < 14:
                    col = cedar[6] if x < 11 else cedar[5]
                elif x < 19:
                    col = cedar[4]
                else:
                    col = cedar[2]
                put(img, x, y, col)
            else:
                # Inner bevel between rim thickness and flat pressing face
                is_face_top_edge = not in_ellipse(x, y - 1, ucx, ucy, urx, ury) or not in_ellipse(x + 1, y, ucx, ucy, urx, ury)
                if is_face_top_edge and in_ellipse(x, y - 1, bcx, bcy, urx, ury):
                    put(img, x, y, cedar[2] if x >= 15 else cedar[3])
                else:
                    dx = (x - ucx) / urx
                    dy = (y - ucy) / ury
                    lit = -0.5 * dx - 0.55 * dy
                    if lit > 0.35:
                        col = cedar[5]
                    elif lit > -0.15:
                        col = cedar[4]
                    elif lit > -0.55:
                        col = cedar[3]
                    else:
                        col = cedar[2]
                    # Subtle wood grain across the pressing face
                    if y in (6, 9, 11) and (x + y) % 5 != 0 and col in (cedar[5], cedar[4]):
                        col = cedar[4] if col == cedar[5] else cedar[3]
                    put(img, x, y, col)

    # Two wrought-iron rear hinges joining upper and lower disks (x=10..13 & x=18..21, y=12..15)
    for hx, hi_col, mid_col, sh_col in [
        (10, steel[5], steel[3], steel[2]),
        (18, steel[4], steel[3], steel[1]),
    ]:
        hline(img, hx + 1, hx + 2, 12, steel[0])
        put(img, hx, 13, steel[0])
        put(img, hx + 1, 13, hi_col)
        put(img, hx + 2, 13, mid_col)
        put(img, hx + 3, 13, steel[0])
        put(img, hx, 14, steel[0])
        put(img, hx + 1, 14, mid_col)
        put(img, hx + 2, 14, sh_col)
        put(img, hx + 3, 14, steel[0])
        hline(img, hx + 1, hx + 2, 15, steel[0])

    return img


def draw_split_log(img, x0, y0, x1, y1, split_up=True, end_left=True):
    """Draws an individual split firewood billet with dark bark, pale split heartwood,
    and a triangular/half-round cut end-grain face."""
    wood = P["wood"]
    cedar = P["cedar"]
    cream = P["cream"]

    w = x1 - x0 + 1
    h = y1 - y0 + 1
    if w < 4 or h < 3:
        return

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            # Rounded corner trim at top corners for organic billet silhouette
            if (x == x0 and y == y0) or (x == x1 and y == y0):
                continue
            is_border = (
                x == x0
                or x == x1
                or y == y0
                or y == y1
                or (x == x0 + 1 and y == y0)
                or (x == x1 - 1 and y == y0)
            )
            if is_border:
                put(img, x, y, cedar[0] if split_up else wood[0])
                continue

            # End-grain wedge face on one side (2-3 px wide)
            in_end = (x <= x0 + 2) if end_left else (x >= x1 - 2)
            if in_end and y >= y0 + 1:
                if (x + y) % 2 == 0:
                    put(img, x, y, cream[4])
                else:
                    put(img, x, y, cedar[6] if y < y1 - 1 else cedar[4])
                continue

            # Lengthwise body of billet: split pale flat wood vs rough dark bark
            rel_y = (y - y0) / float(max(1, h - 1))
            if split_up:
                if y == y0 + 1:
                    col = cream[5] if x < (x0 + x1) // 2 else cedar[6]
                elif rel_y < 0.65:
                    col = cedar[5] if (x + y) % 4 != 0 else cedar[4]
                else:
                    col = wood[3] if x < (x0 + x1) // 2 else wood[2]
            else:
                # Bark-up half-round billet with pale split bottom edge
                if y == y0 + 1:
                    col = wood[4] if (x % 3 != 0) else wood[3]
                elif rel_y < 0.65:
                    col = wood[3] if (x + y) % 3 != 0 else wood[2]
                else:
                    col = cedar[4]
            put(img, x, y, col)


def draw_bow_front_woodbox():
    """48x32: Split firewood fills a low crescent-shaped bin whose
    curved outer plank and straight front rail meet in pointed ends."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cha = P["cha"]
    wood = P["wood"]
    darkwood = P["darkwood"]
    cedar = P["cedar"]
    cream = P["cream"]
    steel = P["steel"]
    ink = P["ink"]
    pave = P["pavement"]

    # 1. Opaque contact shadow beneath the bin & skid feet
    hline(img, 4, 45, 26, pave[0])
    hline(img, 5, 45, 27, pave[0])
    hline(img, 8, 41, 28, pave[0])
    hline(img, 9, 17, 29, pave[0])
    hline(img, 32, 40, 29, pave[0])

    hline(img, 6, 43, 26, ink[0])
    hline(img, 8, 40, 27, ink[0])
    hline(img, 10, 16, 28, ink[0])
    hline(img, 33, 39, 28, ink[0])

    # 2. Curved outer plank arcing from left pointed end (x=2, y=16)
    #    over rear center (x=23..24, y=6) to right pointed end (x=45, y=16)
    def y_outer_curve(px):
        u = (px - 23.5) / 21.5
        return int(round(6.0 + 10.0 * (u * u)))

    for x in range(2, 46):
        yo = y_outer_curve(x)
        # Outer dark contour of the curved plank
        put(img, x, yo, cha[0])
        if 3 <= x <= 44:
            # Top rim thickness of curved outer plank (lit from top-left)
            if x < 16:
                rim_col = cha[6]
            elif x < 31:
                rim_col = cha[5]
            else:
                rim_col = cha[4]
            if yo + 1 <= 16:
                put(img, x, yo + 1, rim_col)
            if yo + 2 <= 16:
                put(img, x, yo + 2, cha[1] if x < 24 else cha[2])
            # Concave inner wall of the curved plank down to y=16
            for y in range(yo + 3, 17):
                # Concave left interior faces away from top-left light; right interior catches it
                put(img, x, y, cha[2] if x < 20 else cha[3])

    # Connect steep outer slope steps smoothly with cha[0] so the curved outline has no gaps
    for x in range(2, 45):
        y_curr = y_outer_curve(x)
        y_next = y_outer_curve(x + 1)
        if y_next > y_curr + 1:
            vline(img, x + 1, y_curr + 1, y_next, cha[0])
        elif y_curr > y_next + 1:
            vline(img, x, y_next + 1, y_curr, cha[0])

    # 3. Deep woodpile bed inside the crescent bowl (keeping pointed tips x=2..6 & x=41..45 crisp)
    for x in range(7, 41):
        yo = y_outer_curve(x)
        top_bed = max(yo + 2, 9)
        for y in range(top_bed, 16):
            put(img, x, y, darkwood[0] if (x + y) % 2 == 0 else wood[1])

    # 4. Layered split firewood billets filling the crescent-shaped bin
    # Back tier of split billets (central pair peeks 1px above rear rim for natural fullness)
    draw_split_log(img, 9, 8, 16, 13, split_up=True, end_left=True)
    draw_split_log(img, 16, 5, 23, 11, split_up=True, end_left=True)
    draw_split_log(img, 24, 5, 31, 11, split_up=False, end_left=False)
    draw_split_log(img, 31, 8, 38, 13, split_up=True, end_left=False)

    # Front tier of split wedges & half-rounds tucked behind the straight front rail
    draw_split_log(img, 6, 12, 12, 16, split_up=True, end_left=True)
    draw_split_log(img, 11, 11, 18, 16, split_up=True, end_left=True)
    draw_split_log(img, 17, 10, 24, 16, split_up=False, end_left=True)
    draw_split_log(img, 23, 10, 30, 16, split_up=True, end_left=False)
    draw_split_log(img, 29, 11, 36, 16, split_up=True, end_left=False)
    draw_split_log(img, 35, 12, 41, 16, split_up=True, end_left=False)

    # Crisp hand-tuned split heartwood ridge highlights & heartwood rings for 1x clarity
    for x, y, c in [
        (18, 6, cream[5]), (19, 6, cream[5]),
        (13, 12, cream[5]), (14, 12, cream[5]),
        (19, 14, cedar[3]), (25, 11, cream[5]), (26, 11, cream[5]),
        (28, 14, cedar[3]), (32, 12, cream[5]),
    ]:
        put(img, x, y, c)

    # 5. Straight front rail meeting the curved outer plank in pointed ends (x=2..45, y=16..25)
    # Inner edge of straight front rail (y=16) & lit top plane of straight rail (y=17)
    put(img, 2, 16, cha[0])
    put(img, 45, 16, cha[0])
    hline(img, 3, 44, 16, cha[0])

    put(img, 2, 17, cha[0])
    put(img, 45, 17, cha[0])
    for x in range(3, 45):
        if x < 18:
            col = cha[6] if x > 4 else cha[5]
        elif x < 34:
            col = cha[5]
        else:
            col = cha[4]
        put(img, x, 17, col)

    # Re-sharpen the acute V-junctions at both pointed ends (x=2..6 and x=41..45)
    put(img, 3, 15, cha[0])
    put(img, 4, 15, cha[5])
    put(img, 5, 15, cha[2])
    put(img, 44, 15, cha[0])
    put(img, 43, 15, cha[4])
    put(img, 42, 15, cha[2])

    # Straight front rail vertical board face (y=18..25)
    for y in range(18, 25):
        put(img, 2, y, cha[0])
        put(img, 45, y, cha[0])
        for x in range(3, 45):
            if y == 18:
                col = cha[4] if x < 20 else (cha[3] if x < 35 else cha[2])
            elif y == 21:
                # Horizontal plank seam / groove along the front rail
                col = cha[1]
            elif y == 22:
                col = cha[4] if x < 18 else (cha[3] if x < 33 else cha[2])
            elif y == 24:
                col = cha[2] if x < 24 else cha[1]
            else:
                if x < 16:
                    col = cha[4] if y == 19 else cha[3]
                elif x < 32:
                    col = cha[3]
                else:
                    col = cha[2]
            put(img, x, y, col)

    # Subtle wood-grain streaks & knots on the straight front rail face
    hline(img, 9, 13, 19, cha[5])
    hline(img, 21, 25, 20, cha[2])
    hline(img, 14, 18, 23, cha[2])
    hline(img, 29, 34, 19, cha[2])
    hline(img, 35, 39, 23, cha[1])

    # Iron corner bindings clasping the pointed prow ends (x=2..4 & x=43..45, y=18..24)
    for y in range(18, 25):
        put(img, 2, y, steel[0])
        put(img, 3, y, steel[4] if y in (19, 22) else steel[3])
        put(img, 4, y, steel[0])

        put(img, 43, y, steel[0])
        put(img, 44, y, steel[3] if y in (19, 22) else steel[2])
        put(img, 45, y, steel[0])

    # Bottom outline of the front rail (tapered 1px inward at y=25 under pointed tips)
    hline(img, 3, 44, 25, cha[0])

    # Low wooden skid feet under the bin (y=26..27)
    put(img, 9, 26, cha[0])
    hline(img, 10, 12, 26, cha[3])
    hline(img, 13, 14, 26, cha[2])
    put(img, 15, 26, cha[0])
    hline(img, 9, 15, 27, cha[0])

    put(img, 32, 26, cha[0])
    hline(img, 33, 35, 26, cha[2])
    hline(img, 36, 37, 26, cha[1])
    put(img, 38, 26, cha[0])
    hline(img, 32, 38, 27, cha[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-hazel-stick-seat", 32, 32, draw_hazel_stick_seat()),
        ("fa-lodge-oatcake-press", 32, 32, draw_oatcake_press()),
        ("fa-lodge-bow-front-woodbox", 48, 32, draw_bow_front_woodbox()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()