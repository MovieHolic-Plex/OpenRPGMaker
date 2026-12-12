import math
import os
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
ALLOWED_RGBS = {rgba[:3] for ramp in RAMPS.values() for rgba in ramp}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"Non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_smiths_wedge_bin():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)
    rng = random.Random(101)

    kuro = RAMPS["kuro"]
    steel = RAMPS["steel"]
    ibushi = RAMPS["ibushi"]
    kawara = RAMPS["kawara"]
    cha = RAMPS["cha"]
    wood = RAMPS["wood"]
    cedar = RAMPS["cedar"]
    asphalt = RAMPS["asphalt"]
    pavement = RAMPS["pavement"]

    # 1. Ground contact shadow (opaque dark ramp shades)
    hline(img, 7, 33, 26, pavement[0])
    hline(img, 6, 35, 27, pavement[0])
    hline(img, 7, 35, 28, pavement[0])
    hline(img, 8, 23, 29, pavement[0])
    hline(img, 27, 34, 29, pavement[0])
    hline(img, 11, 19, 30, pavement[0])

    hline(img, 8, 32, 27, asphalt[0])
    hline(img, 9, 22, 28, asphalt[0])
    hline(img, 28, 33, 28, asphalt[0])
    hline(img, 11, 19, 29, asphalt[0])
    hline(img, 29, 32, 29, asphalt[0])

    # 2. Far (back) wheel peeking above the back rim of the box bed
    # Centered at (17, 9), radius ~6 (upper half y=4..9 visible)
    fcx, fcy = 17, 9
    far_mask = set()
    for dy in range(-5, 2):
        for dx in range(-6, 7):
            if dx * dx + int(dy * 1.15 * dy * 1.15) <= 37:
                far_mask.add((fcx + dx, fcy + dy))

    for (wx, wy) in far_mask:
        if wy > 9:
            continue
        is_edge = any(
            (wx + nx, wy + ny) not in far_mask
            for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        dx, dy = wx - fcx, wy - fcy
        d2 = dx * dx + dy * dy
        if is_edge:
            px(img, wx, wy, kuro[0])
        elif d2 >= 18:
            px(img, wx, wy, ibushi[4] if dx <= 1 else ibushi[3])
        elif d2 >= 11:
            px(img, wx, wy, kuro[2])
        else:
            # Spokes and recessed gaps
            if dx == 0 or abs(dx) == abs(dy):
                px(img, wx, wy, ibushi[4] if dx <= 0 else ibushi[3])
            else:
                px(img, wx, wy, kuro[1])

    # 3. Open rectangular iron box bed (top plane y=9..15)
    # Back-Left (8,9), Back-Right (34,9), Front-Left (4,15), Front-Right (30,15)
    def box_xl(y):
        return int(round(8 - (y - 9) * 4.0 / 6.0))

    def box_xr(y):
        return int(round(34 - (y - 9) * 4.0 / 6.0))

    # Back rim & recessed dark interior
    hline(img, 8, 34, 9, kuro[0])
    for x in range(9, 34):
        px(img, x, 10, ibushi[4] if x < 25 else ibushi[3])
    px(img, 8, 10, kuro[0])
    px(img, 34, 10, kuro[0])

    for y in range(11, 16):
        xl, xr = box_xl(y), box_xr(y)
        hline(img, xl + 2, xr - 2, y, kuro[0] if y <= 12 else kuro[1])
        px(img, xl, y, kuro[0])
        px(img, xl + 1, y, ibushi[5] if y < 14 else steel[5])

    # 4. Wedges and scrap bars sticking UP out of the open box bed
    # Piece 1: Upright smith's splitting wedge on left (x=6..10, y=5..14), clear of far wheel
    hline(img, 7, 9, 5, steel[0])
    px(img, 6, 6, steel[0])
    px(img, 7, 6, steel[6])
    px(img, 8, 6, steel[6])
    px(img, 9, 6, steel[5])
    px(img, 10, 6, steel[0])
    for y in range(7, 14):
        px(img, 6, y, steel[0])
        px(img, 7, y, steel[5])
        px(img, 8, y, steel[4] if y < 11 else steel[3])
        px(img, 9, y, steel[2])
        px(img, 10, y, steel[0])
    px(img, 7, 14, steel[4])
    px(img, 8, 14, steel[3])
    px(img, 9, 14, steel[2])

    # Piece 2: Chunky blue-steel triangular wedge in front-left of bin (x=9..15, y=10..14)
    hline(img, 11, 13, 10, kawara[0])
    px(img, 10, 11, kawara[0])
    px(img, 11, 11, kawara[6])
    px(img, 12, 11, kawara[6])
    px(img, 13, 11, kawara[4])
    px(img, 14, 11, kawara[0])
    for y, c_lit, c_mid in ((12, kawara[5], kawara[3]), (13, kawara[4], kawara[2]), (14, kawara[3], kawara[2])):
        xl_w = 10 if y == 12 else 9
        px(img, xl_w, y, kawara[0])
        hline(img, xl_w + 1, 12, y, c_lit)
        hline(img, 13, 14, y, c_mid)
        px(img, 15, y, kawara[0])

    # Piece 3: Rusted oxidized iron scrap wedge in center of bin (x=15..20, y=10..14)
    hline(img, 17, 19, 10, cha[0])
    px(img, 16, 11, cha[0])
    px(img, 17, 11, cha[6])
    px(img, 18, 11, cha[5])
    px(img, 19, 11, cha[4])
    px(img, 20, 11, cha[0])
    for y, c1, c2 in ((12, cha[5], cha[3]), (13, cha[4], cha[2]), (14, cha[3], cha[2])):
        px(img, 15, y, cha[0])
        hline(img, 16, 17, y, c1)
        hline(img, 18, 19, y, c2)
        px(img, 20, y, cha[0])

    # Piece 4: Tall square steel scrap bar sticking high up (x=22..28, y=2..14)
    hline(img, 24, 27, 2, steel[0])
    px(img, 24, 3, steel[0])
    px(img, 25, 3, steel[6])
    px(img, 26, 3, steel[6])
    px(img, 27, 3, steel[5])
    px(img, 28, 3, steel[0])
    px(img, 24, 4, steel[0])
    px(img, 25, 4, steel[5])
    px(img, 26, 4, steel[4])
    px(img, 27, 4, steel[2])
    px(img, 28, 4, steel[0])
    for y in range(5, 11):
        px(img, 23, y, steel[0])
        px(img, 24, y, steel[5])
        px(img, 25, y, steel[4] if y < 8 else steel[3])
        px(img, 26, y, steel[2])
        px(img, 27, y, steel[0])
    for y in range(11, 15):
        px(img, 22, y, steel[0])
        px(img, 23, y, steel[4])
        px(img, 24, y, steel[3])
        px(img, 25, y, steel[2])
        px(img, 26, y, steel[0])

    # Piece 5: Rusted iron scrap rod tucked in back-right corner (x=30..33, y=7..12)
    hline(img, 31, 32, 7, cha[0])
    for y in range(8, 13):
        px(img, 30, y, cha[0])
        px(img, 31, y, cha[5] if y < 10 else cha[4])
        px(img, 32, y, cha[3])
        px(img, 33, y, cha[0])

    # Piece 6: Broad heavy blacksmith's wedge on right (x=26..31, y=5..14)
    hline(img, 27, 30, 5, kawara[0])
    px(img, 26, 6, kawara[0])
    px(img, 27, 6, kawara[7])
    px(img, 28, 6, kawara[6])
    px(img, 29, 6, kawara[6])
    px(img, 30, 6, kawara[5])
    px(img, 31, 6, kawara[0])
    for y in range(7, 15):
        px(img, 26, y, kawara[0])
        px(img, 27, y, kawara[5] if y < 10 else kawara[4])
        px(img, 28, y, kawara[4] if y < 11 else kawara[3])
        px(img, 29, y, kawara[3] if y < 12 else kawara[2])
        px(img, 30, y, kawara[2])
        px(img, 31, y, kawara[0])

    # Piece 7: Foreground beveled steel wedge overlapping center pile (x=19..23, y=9..14)
    hline(img, 20, 22, 9, steel[0])
    px(img, 19, 10, steel[0])
    px(img, 20, 10, steel[6])
    px(img, 21, 10, steel[5])
    px(img, 22, 10, steel[4])
    px(img, 23, 10, steel[0])
    for y in range(11, 15):
        px(img, 19, y, steel[0])
        px(img, 20, y, steel[5])
        px(img, 21, y, steel[4])
        px(img, 22, y, steel[3])
        px(img, 23, y, steel[0])

    # 5. Front rim, front wall, and 3/4 right end wall of the iron handcart
    # Front rolled rim (occludes bottom of interior wedges)
    px(img, 4, 15, kuro[0])
    hline(img, 5, 18, 15, steel[5])
    hline(img, 19, 29, 15, ibushi[4])
    px(img, 30, 15, kuro[0])

    px(img, 4, 16, kuro[0])
    hline(img, 5, 29, 16, kuro[1])
    px(img, 30, 16, kuro[0])

    # Front iron panel (y=17..24)
    for y in range(17, 24):
        fl = 4 if y < 20 else 5
        fr = 30 if y < 20 else 29
        px(img, fl, y, kuro[0])
        px(img, fr, y, kuro[0])
        for x in range(fl + 1, fr):
            if x <= fl + 2:
                col = kuro[5] if y < 20 else kuro[4]
            elif x >= fr - 2:
                col = kuro[3] if y < 20 else kuro[2]
            elif x == 17:
                col = kuro[2]
            elif x < 17:
                col = kuro[4] if y < 20 else (kuro[3] if y < 23 else kuro[2])
            else:
                col = kuro[3] if y < 20 else kuro[2]
            # Wheel cast shadow on front panel
            if (x - 16) ** 2 + (y - 23) ** 2 <= 44 and x >= 15:
                col = kuro[1]
            px(img, x, y, col)

    hline(img, 5, 29, 24, kuro[0])

    # Corner rivets & center seam rivets on front panel
    px(img, 6, 18, steel[5])
    px(img, 6, 22, steel[4])
    px(img, 17, 17, steel[4])
    px(img, 28, 18, ibushi[4])
    px(img, 27, 22, ibushi[3])

    # Subtle deterministic iron plate wear flecks
    for _ in range(4):
        rx = rng.randint(7, 12)
        ry = rng.randint(18, 22)
        px(img, rx, ry, kuro[3])

    # Right receding end wall of the cart box (3/4 perspective side plane)
    for y in range(9, 25):
        if y <= 15:
            x_left_edge = box_xr(y)
        elif y < 20:
            x_left_edge = 30
        else:
            x_left_edge = 29

        if y <= 13:
            x_right_edge = 34
        elif y <= 18:
            x_right_edge = 33
        else:
            x_right_edge = int(round(33 - (y - 18) * 4.0 / 6.0))

        for x in range(x_left_edge, x_right_edge + 1):
            if y == 9 or x == x_right_edge or y == 24:
                px(img, x, y, kuro[0])
            elif x == x_left_edge and y <= 15:
                px(img, x, y, ibushi[4])
            elif x == x_left_edge:
                px(img, x, y, kuro[0])
            else:
                px(img, x, y, kuro[2] if y < 17 else kuro[1])

    # 6. Rear iron support leg under back-right of cart (x=28..32, y=24..28)
    px(img, 28, 24, kuro[0])
    px(img, 29, 24, kuro[4])
    px(img, 30, 24, kuro[2])
    px(img, 31, 24, kuro[3])
    px(img, 32, 24, kuro[0])

    px(img, 28, 25, kuro[0])
    px(img, 29, 25, kuro[3])
    px(img, 30, 25, kuro[0])
    px(img, 31, 25, kuro[2])
    px(img, 32, 25, kuro[0])

    for y in (26, 27):
        px(img, 29, y, kuro[0])
        px(img, 30, y, kuro[4] if y == 27 else kuro[3])
        px(img, 31, y, kuro[1] if y == 27 else kuro[2])
        px(img, 32, y, kuro[0])
    hline(img, 29, 32, 28, kuro[0])

    # 7. Two-arm U-shaped pull handle on the back (right end, x=29..45, y=6..19)
    # Far handle strut from (34, 10) to (43, 7)
    for x in range(34, 44):
        yc = int(round(10 - (x - 34) * 3.0 / 9.0))
        px(img, x, yc - 1, kuro[0])
        px(img, x, yc, ibushi[4] if x < 40 else ibushi[5])
        px(img, x, yc + 1, kuro[0])

    # Turned wooden crossbar pull grip from (43, 7) down-left to (40, 14)
    for y in range(7, 15):
        xc = int(round(43 - (y - 7) * 3.0 / 7.0))
        if y == 7:
            hline(img, xc, xc + 2, 6, kuro[0])
            px(img, xc - 1, 7, kuro[0])
            px(img, xc, 7, steel[5])
            px(img, xc + 1, 7, ibushi[4])
            px(img, xc + 2, 7, kuro[2])
            px(img, xc + 3, 7, kuro[0])
        else:
            px(img, xc - 1, y, wood[0])
            px(img, xc, y, cedar[5])
            px(img, xc + 1, y, wood[5])
            px(img, xc + 2, y, wood[3])
            px(img, xc + 3, y, wood[0])

    # Near handle strut from front-right corner (30, 17) to (40, 14)
    for x in range(30, 41):
        yc = int(round(17 - (x - 30) * 3.0 / 10.0))
        px(img, x, yc - 1, kuro[0])
        px(img, x, yc, steel[5] if x < 37 else ibushi[5])
        px(img, x, yc + 1, kuro[2])
        px(img, x, yc + 2, kuro[0])

    # Near handle iron end-cap at (40, 14..15) and corner bracket at (29..31, 16..18)
    hline(img, 39, 42, 13, kuro[0])
    px(img, 39, 14, kuro[0])
    px(img, 40, 14, steel[6])
    px(img, 41, 14, ibushi[4])
    px(img, 42, 14, kuro[0])
    hline(img, 39, 42, 15, kuro[0])

    px(img, 29, 16, kuro[0])
    px(img, 30, 16, kuro[4])
    px(img, 29, 17, kuro[0])
    px(img, 30, 17, steel[6])
    px(img, 29, 18, kuro[0])
    px(img, 30, 18, kuro[2])
    px(img, 30, 19, kuro[0])

    # 8. Foreground spoked iron wheel centered at (15, 24), radius 6 (13x13 circle)
    wcx, wcy = 15, 24
    wheel_mask = set()
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            if dx * dx + dy * dy <= 42:
                wheel_mask.add((wcx + dx, wcy + dy))

    for (wx, wy) in wheel_mask:
        is_edge = any(
            (wx + nx, wy + ny) not in wheel_mask
            for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        dx, dy = wx - wcx, wy - wcy
        d2 = dx * dx + dy * dy
        if is_edge:
            px(img, wx, wy, kuro[0])
        elif d2 > 15:
            # Outer iron tire & rim bevel shaded top-left to bottom-right
            if dx + dy <= -3:
                px(img, wx, wy, steel[5])
            elif dx + dy <= 1:
                px(img, wx, wy, ibushi[4])
            elif dx + dy <= 5:
                px(img, wx, wy, kuro[3])
            else:
                px(img, wx, wy, kuro[2])
        elif d2 > 4:
            # 4 cross spokes (+) with dark recessed quadrants
            if dx == 0 or dy == 0:
                px(img, wx, wy, ibushi[4] if (dx + dy) <= 0 else ibushi[3])
            else:
                px(img, wx, wy, kuro[1] if (dx + dy) < 0 else kuro[0])
        else:
            # Center steel axle hub
            if dx <= 0 and dy <= 0:
                px(img, wx, wy, steel[6] if (dx == -1 and dy == -1) else steel[5])
            elif dx + dy <= 1:
                px(img, wx, wy, steel[4])
            else:
                px(img, wx, wy, kuro[2])

    return img


def draw_giants_bell_shaped_weight():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)
    rng = random.Random(202)

    kuro = RAMPS["kuro"]
    steel = RAMPS["steel"]
    asphalt = RAMPS["asphalt"]
    pavement = RAMPS["pavement"]

    # 1. Ground contact shadow under the flat bell base
    hline(img, 3, 28, 27, pavement[0])
    hline(img, 3, 28, 28, pavement[0])
    hline(img, 5, 26, 29, pavement[0])
    hline(img, 9, 22, 30, pavement[0])

    hline(img, 5, 26, 28, asphalt[0])
    hline(img, 8, 23, 29, asphalt[0])

    # 2. Construct unified cast-iron mask for thick top ring handle + flared flat-bottom bell body
    row_spans = {
        1: [(13, 18)],
        2: [(11, 20)],
        3: [(10, 21)],
        4: [(10, 13), (18, 21)],  # 4x3 transparent hole at x=14..17, y=4..6
        5: [(10, 13), (18, 21)],
        6: [(10, 13), (18, 21)],
        7: [(10, 21)],
        8: [(11, 20)],
        9: [(12, 19)],            # Forged neck pinch between ring and bell shoulder
        10: [(8, 23)],            # Back curve of 3/4 elliptical top shoulder dome
        11: [(7, 24)],
        12: [(7, 24)],
        13: [(7, 24)],
        14: [(7, 24)],            # Front edge of 3/4 top shoulder dome
        15: [(7, 24)],            # Upper bell waist
        16: [(7, 24)],
        17: [(6, 25)],            # Bell waist beginning flare
        18: [(6, 25)],
        19: [(5, 26)],            # Mid bell flare
        20: [(5, 26)],
        21: [(4, 27)],            # Lower bell skirt flaring outward
        22: [(3, 28)],            # Wide flared bell base flange
        23: [(3, 28)],
        24: [(3, 28)],            # Heavy flat-seated bottom flange
        25: [(3, 28)],
        26: [(5, 26)],            # Gentle 2px 3/4 base turn for flat bottom
        27: [(8, 23)],            # Flat horizontal bottom edge
    }

    iron_mask = set()
    for y, spans in row_spans.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                iron_mask.add((x, y))

    # 3. Shade the cast-iron ring handle and bell body with 3/4 top-down volume
    for (x, y) in iron_mask:
        is_outline = any(
            (x + nx, y + ny) not in iron_mask
            for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        if is_outline:
            px(img, x, y, kuro[0])
            continue

        if y <= 8:
            # Thick forged iron ring handle
            if y == 2:
                col = kuro[7] if x <= 15 else (kuro[6] if x <= 17 else kuro[4])
            elif y == 3:
                col = kuro[6] if x <= 13 else (kuro[5] if x <= 17 else kuro[3])
            elif 4 <= y <= 6:
                if x < 14:
                    col = kuro[6] if x == 11 else kuro[4]
                else:
                    # Inner right wall of ring hole catches top-left light (x=19)
                    col = kuro[4] if x == 19 else kuro[2]
            elif y == 7:
                # Bottom inner saddle of ring catches top-left light
                if 14 <= x <= 17:
                    col = kuro[5] if x <= 15 else kuro[4]
                elif x < 14:
                    col = kuro[5] if x == 11 else kuro[4]
                else:
                    col = kuro[2]
            else:
                col = kuro[4] if x <= 14 else (kuro[3] if x <= 17 else kuro[2])
            px(img, x, y, col)

        elif y == 9:
            # Neck collar pinch
            col = kuro[4] if x <= 14 else (kuro[3] if x <= 16 else kuro[1])
            px(img, x, y, col)

        elif 10 <= y <= 15:
            # Broad 3/4 elliptical top shoulder plane of the bell
            # Front shoulder boundary curve drops from y=13 at sides to y=15 at center
            dist_center = abs(x - 15.5)
            shoulder_ridge_y = int(round(15.2 - (dist_center / 8.0) ** 2 * 2.2))

            # Ring collar boss planted inside the center of the top dome (x=12..19, y=10..12)
            if 12 <= x <= 19 and 10 <= y <= 12:
                if y == 10:
                    col = kuro[5] if x <= 14 else (kuro[4] if x <= 16 else kuro[2])
                elif y == 11:
                    col = kuro[4] if x <= 14 else (kuro[3] if x <= 16 else kuro[1])
                else:
                    # Collar base crease and contact shadow on right
                    col = kuro[2] if x <= 14 else kuro[1]
            elif y == shoulder_ridge_y:
                # Bright 3/4 front highlight rim separating top shoulder plane from front wall
                if x <= 14:
                    col = kuro[7] if 10 <= x <= 13 else kuro[6]
                elif x <= 19:
                    col = kuro[5]
                else:
                    col = kuro[4]
            elif y < shoulder_ridge_y:
                # Upward-facing top dome surface (lit from top-left)
                if x <= 12:
                    col = kuro[6]
                elif x <= 16:
                    col = kuro[5]
                elif x <= 20:
                    col = kuro[4]
                else:
                    col = kuro[3]
                # Cast shadow from collar boss onto top-right shoulder
                if 18 <= x <= 21 and 11 <= y <= 12:
                    col = kuro[2]
            else:
                # Just below shoulder ridge at left/right outer curves
                col = kuro[5] if x <= 11 else (kuro[3] if x <= 19 else kuro[2])
            px(img, x, y, col)

        else:
            # Front vertical waist, outward bell flare, and heavy flat-seated base flange (y=16..26)
            x1, x2 = row_spans[y][0]
            rel = (x - x1) / max(1.0, float(x2 - x1))

            # Cylindrical shading with subtle left reflected rim light and top-left highlight band
            if x == x1 + 1:
                col = kuro[3]
            elif rel < 0.26:
                col = kuro[5]
            elif rel < 0.44:
                col = kuro[4]
            elif rel < 0.68:
                col = kuro[3]
            elif rel < 0.85:
                col = kuro[2]
            else:
                col = kuro[1]

            # Highlight along the outward-flaring bell base flange at y=22..24
            if y in (22, 23) and 0.12 <= rel <= 0.42:
                col = kuro[6] if rel < 0.28 else kuro[5]
            elif y == 24:
                # Machined horizontal step of the flat-bottom base ring
                if x == x1 + 1:
                    col = kuro[3]
                elif rel < 0.35:
                    col = kuro[5]
                elif rel < 0.65:
                    col = kuro[4]
                elif rel < 0.84:
                    col = kuro[2]
                else:
                    col = kuro[1]
            elif y >= 25:
                # Lower vertical face of flat base ring
                if x == x1 + 1:
                    col = kuro[2]
                elif rel < 0.32:
                    col = kuro[4]
                elif rel < 0.60:
                    col = kuro[3]
                elif rel < 0.80:
                    col = kuro[2]
                else:
                    col = kuro[1]

            px(img, x, y, col)

    # Subtle cast-iron surface pits away from the center stamp plate
    for _ in range(5):
        tx = rng.choice([7, 8, 22, 23])
        ty = rng.randint(18, 23)
        if (tx, ty) in iron_mask:
            px(img, tx, ty, kuro[2] if tx < 15 else kuro[1])

    # 4. Indented foundry stamp plate & crisp stamped number "50" on the front face (y=16..23)
    hline(img, 10, 21, 16, kuro[1])
    for y in range(17, 23):
        px(img, 9, y, kuro[1])
        hline(img, 10, 21, y, kuro[2])
        px(img, 22, y, kuro[3])
    hline(img, 10, 16, 23, kuro[4])
    hline(img, 17, 21, 23, kuro[3])

    # Digit '5' at x=11..14, y=17..22
    five_coords = [
        (11, 17), (12, 17), (13, 17), (14, 17),
        (11, 18),
        (11, 19), (12, 19), (13, 19),
        (14, 20),
        (14, 21),
        (11, 22), (12, 22), (13, 22),
    ]
    # Digit '0' at x=17..20, y=17..22
    zero_coords = [
        (18, 17), (19, 17),
        (17, 18), (20, 18),
        (17, 19), (20, 19),
        (17, 20), (20, 20),
        (17, 21), (20, 21),
        (18, 22), (19, 22),
    ]

    for (dx, dy) in five_coords:
        if dy <= 18 and dx <= 13:
            px(img, dx, dy, steel[6])
        elif dy <= 20:
            px(img, dx, dy, steel[5])
        else:
            px(img, dx, dy, steel[4])

    for (dx, dy) in zero_coords:
        if dy <= 18 and dx <= 18:
            px(img, dx, dy, steel[5])
        elif dx == 17 or dy == 17:
            px(img, dx, dy, steel[5])
        else:
            px(img, dx, dy, steel[4])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-smiths-wedge-bin", (48, 32), draw_smiths_wedge_bin()),
        ("fa-giants-bell-shaped-weight", (32, 32), draw_giants_bell_shaped_weight()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()