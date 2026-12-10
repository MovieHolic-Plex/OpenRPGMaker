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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PALETTE = {
    ramp: [hex_to_rgba(c) for c in shades]
    for ramp, shades in PALETTE_HEX.items()
}

ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for shades in PALETTE.values()
    for rgba in shades
}


def put_px(img, x, y, rgba):
    if not (0 <= x < img.width and 0 <= y < img.height):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for {img.size}")
    img.putpixel((x, y), rgba)


def hspan(img, x0, x1, y, rgba):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, rgba)


def draw_split_shield_sled():
    random.seed(42)
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    asphalt = PALETTE["asphalt"]
    steel = PALETTE["steel"]
    wood = PALETTE["wood"]
    cedar = PALETTE["cedar"]
    cream = PALETTE["cream"]
    straw = PALETTE["straw"]
    red = PALETTE["red"]
    brick = PALETTE["brick"]

    # 1. Ground contact shadows (opaque dark shades under runners and ground rope loop)
    hspan(img, 4, 6, 15, asphalt[2])
    hspan(img, 7, 28, 15, asphalt[1])
    hspan(img, 29, 31, 15, asphalt[2])
    hspan(img, 32, 34, 14, asphalt[2])

    hspan(img, 3, 4, 6, asphalt[2])
    hspan(img, 32, 33, 6, asphalt[2])

    put_px(img, 40, 13, asphalt[2])
    hspan(img, 41, 44, 14, asphalt[1])
    put_px(img, 45, 13, asphalt[2])

    # 2. Far pale wooden curved runner (peeking behind upper-left and curling up at upper-right)
    # Rear short tail (x=2..6)
    put_px(img, 2, 4, cedar[0])
    put_px(img, 2, 5, cedar[0])
    put_px(img, 3, 3, cedar[0])
    put_px(img, 3, 4, cedar[5])
    put_px(img, 3, 5, cedar[0])
    for x in range(4, 7):
        put_px(img, x, 3, cedar[0])
        put_px(img, x, 4, cedar[4])
        put_px(img, x, 5, cedar[0] if x == 4 else cedar[2])
    put_px(img, 5, 6, cedar[0])
    put_px(img, 6, 6, cedar[0])

    # Front curved nose curling upward (x=31..37)
    for x in range(31, 34):
        put_px(img, x, 3, cedar[0])
        put_px(img, x, 4, cedar[5])
        put_px(img, x, 5, cedar[0] if x == 33 else cedar[2])
    put_px(img, 31, 6, cedar[0])
    put_px(img, 32, 6, cedar[0])

    put_px(img, 34, 2, cedar[0])
    put_px(img, 34, 3, cedar[5])
    put_px(img, 34, 4, cedar[3])
    put_px(img, 34, 5, cedar[0])

    put_px(img, 35, 2, cedar[0])
    put_px(img, 35, 3, cedar[6])
    put_px(img, 35, 4, cedar[3])
    put_px(img, 35, 5, cedar[0])

    put_px(img, 36, 1, cedar[0])
    put_px(img, 36, 2, cedar[6])
    put_px(img, 36, 3, cedar[4])
    put_px(img, 36, 4, cedar[0])

    put_px(img, 37, 1, cedar[0])
    put_px(img, 37, 2, cedar[5])
    put_px(img, 37, 3, cedar[0])

    # 3. Near pale wooden curved runner (continuous rail under front of shield, curling up right)
    # Rear short tail (x=2..10)
    put_px(img, 2, 11, cedar[0])
    put_px(img, 2, 12, cedar[0])
    put_px(img, 3, 10, cedar[0])
    put_px(img, 3, 11, cedar[5])
    put_px(img, 3, 12, cedar[3])
    put_px(img, 3, 13, cedar[0])
    for x in range(4, 11):
        put_px(img, x, 11, cedar[0])
        put_px(img, x, 12, cedar[5] if x <= 6 else cedar[4])
        put_px(img, x, 13, cedar[3] if x <= 6 else cedar[2])
        put_px(img, x, 14, cedar[0])

    # Middle section visible beneath the round shield (x=11..28)
    for x in range(11, 14):
        put_px(img, x, 12, cedar[2] if x == 12 else cedar[4])
        put_px(img, x, 13, cedar[2])
        put_px(img, x, 14, cedar[0])
    for x in range(14, 24):
        shade = cedar[4] if x <= 18 else cedar[3]
        if x in (15, 22):
            shade = cedar[2]
        put_px(img, x, 13, shade)
        put_px(img, x, 14, cedar[0])
    for x in range(24, 27):
        put_px(img, x, 12, cedar[2] if x == 25 else cedar[4])
        put_px(img, x, 13, cedar[2])
        put_px(img, x, 14, cedar[0])
    for x in range(27, 29):
        put_px(img, x, 11, cedar[0])
        put_px(img, x, 12, cedar[4])
        put_px(img, x, 13, cedar[2])
        put_px(img, x, 14, cedar[0])

    # Front upward curve (x=29..37)
    for x in range(29, 31):
        put_px(img, x, 10, cedar[0])
        put_px(img, x, 11, cedar[5])
        put_px(img, x, 12, cedar[3])
        put_px(img, x, 13, cedar[2])
        put_px(img, x, 14, cedar[0])
    for x in range(31, 33):
        put_px(img, x, 10, cedar[0])
        put_px(img, x, 11, cedar[5])
        put_px(img, x, 12, cedar[3])
        put_px(img, x, 13, cedar[0])
    for x in range(33, 35):
        put_px(img, x, 9, cedar[0])
        put_px(img, x, 10, cedar[5])
        put_px(img, x, 11, cedar[3])
        put_px(img, x, 12, cedar[0])

    put_px(img, 35, 8, cedar[0])
    put_px(img, 35, 9, cedar[6])
    put_px(img, 35, 10, cedar[3])
    put_px(img, 35, 11, cedar[0])

    put_px(img, 36, 7, cedar[0])
    put_px(img, 36, 8, cedar[6])
    put_px(img, 36, 9, cedar[4])
    put_px(img, 36, 10, cedar[0])

    put_px(img, 37, 7, cedar[0])
    put_px(img, 37, 8, cedar[5])
    put_px(img, 37, 9, cedar[0])

    # 4. Big round wooden shield lying face up (foreshortened 28x13 px 3/4 circle, x=5..32, y=0..12)
    shield_span = {
        0: (14, 23),
        1: (11, 26),
        2: (9, 28),
        3: (7, 30),
        4: (6, 31),
        5: (5, 32),
        6: (5, 32),
        7: (6, 31),
        8: (7, 30),
        9: (9, 28),
        10: (11, 26),
        11: (14, 23),
    }
    wood_span = {
        2: (12, 25),
        3: (10, 27),
        4: (8, 29),
        5: (7, 30),
        6: (7, 30),
        7: (8, 29),
        8: (10, 27),
        9: (12, 25),
    }

    # 3D front steel rim thickness along lower half (y+1 outline, y front edge)
    for y in range(6, 12):
        x0, x1 = shield_span[y]
        for x in range(x0, x1 + 1):
            put_px(img, x, y + 1, steel[0])

    # Top-plane steel rim and 3D lower rim wall
    for y, (x0, x1) in shield_span.items():
        for x in range(x0, x1 + 1):
            is_top_outer = (
                y == 0
                or (y <= 6 and (x == x0 or x == x1))
                or (y > 0 and y <= 6 and (x < shield_span[y - 1][0] or x > shield_span[y - 1][1]))
            )
            is_lower_front_wall = (
                y == 11
                or (y >= 7 and (x < shield_span[y + 1][0] or x > shield_span[y + 1][1]))
            )
            if is_top_outer:
                put_px(img, x, y, steel[0])
            elif is_lower_front_wall:
                put_px(img, x, y, steel[2] if x < 18 else steel[1])
            else:
                if y <= 3 and x <= 20:
                    c = steel[5] if x <= 16 else steel[4]
                elif y <= 6 and x <= 14:
                    c = steel[4]
                elif y >= 9 and x >= 20:
                    c = steel[2]
                else:
                    c = steel[3]
                put_px(img, x, y, c)

    # Rivets along the steel rim
    rivets = [
        (15, 1, steel[6]),
        (22, 1, steel[5]),
        (10, 2, steel[6]),
        (27, 2, steel[4]),
        (6, 5, steel[6]),
        (31, 5, steel[4]),
        (10, 9, steel[4]),
        (27, 9, steel[3]),
        (15, 10, steel[4]),
        (22, 10, steel[3]),
    ]
    for rx, ry, rc in rivets:
        put_px(img, rx, ry, rc)

    # Warm wooden planks filling the round shield face
    for y, (wx0, wx1) in wood_span.items():
        for x in range(wx0, wx1 + 1):
            # Directional top-left to bottom-right wood lighting
            light_score = (18.5 - x) * 0.45 + (5.5 - y) * 0.9
            if light_score > 4.2:
                c = wood[5]
            elif light_score > -1.0:
                c = wood[4]
            elif light_score > -5.5:
                c = wood[3]
            else:
                c = wood[2]

            # Horizontal plank seams at y=4 and y=7, with top-edge plank catchlights at y=5 and y=8
            if y in (4, 7):
                c = wood[2] if x < 23 else wood[1]
            elif y == 5:
                c = wood[6] if x < 16 else (wood[5] if x < 25 else wood[4])
            elif y == 8:
                c = wood[5] if x < 18 else (wood[4] if x < 25 else wood[3])

            # Subtle wood grain texture streaks
            if y == 3 and x in (13, 14, 23, 24):
                c = wood[6] if x < 18 else wood[5]
            elif y == 6 and x in (24, 25, 26):
                c = wood[5] if x == 24 else wood[3]
            elif y == 9 and x in (15, 16):
                c = wood[4]

            # Subtle recessed shadow under top-left inner steel rim
            if y == 2 and x <= 20:
                c = wood[2]
            elif x == wx0 and y <= 6:
                c = wood[2]

            put_px(img, x, y, c)

    # 5. Raised central iron boss (8x5 foreshortened dome dead-center at x=15..22, y=3..7)
    # Cast shadow on wood planks to bottom-right
    for sx, sy in [(22, 6), (21, 7), (18, 8), (19, 8), (20, 8)]:
        put_px(img, sx, sy, wood[1])

    boss_rows = {
        3: (17, 20),
        4: (16, 21),
        5: (15, 22),
        6: (16, 21),
        7: (17, 20),
    }
    for y, (bx0, bx1) in boss_rows.items():
        for x in range(bx0, bx1 + 1):
            if y in (3, 7) or x in (bx0, bx1):
                put_px(img, x, y, steel[0])
            else:
                put_px(img, x, y, steel[3])

    # Flange rivet wings and spherical specular dome shading
    put_px(img, 16, 5, steel[5])
    put_px(img, 21, 5, steel[2])

    put_px(img, 17, 4, steel[6])
    put_px(img, 18, 4, steel[6])
    put_px(img, 19, 4, steel[5])
    put_px(img, 20, 4, steel[3])

    put_px(img, 17, 5, steel[5])
    put_px(img, 18, 5, steel[5])
    put_px(img, 19, 5, steel[4])
    put_px(img, 20, 5, steel[2])

    put_px(img, 17, 6, steel[4])
    put_px(img, 18, 6, steel[3])
    put_px(img, 19, 6, steel[2])
    put_px(img, 20, 6, steel[1])

    # 6. Single small sack tied onto the left-rear quadrant of the shield (x=8..13, y=3..8)
    # Cast shadow onto wooden planks
    for sx, sy in [(14, 6), (14, 7), (13, 8), (10, 9), (11, 9), (12, 9)]:
        put_px(img, sx, sy, wood[1])

    # Gathered cloth mouth at y=3
    put_px(img, 9, 3, cream[0])
    put_px(img, 10, 3, cream[5])
    put_px(img, 11, 3, cream[4])
    put_px(img, 12, 3, cream[0])

    # Cinched red cord neck at y=4
    put_px(img, 9, 4, brick[1])
    put_px(img, 10, 4, red[4])
    put_px(img, 11, 4, red[2])
    put_px(img, 12, 4, brick[1])

    # Plump rounded linen sack belly (y=5..8)
    sack_belly = {
        5: [cream[0], cream[6], cream[5], cream[4], cream[3], cream[0]],
        6: [cream[0], cream[5], cream[4], cream[3], cream[2], cream[0]],
        7: [cream[0], cream[4], cream[3], cream[2], cream[1], cream[0]],
    }
    for y, cols in sack_belly.items():
        for idx, c in enumerate(cols):
            put_px(img, 8 + idx, y, c)
    hspan(img, 9, 12, 8, cream[0])

    # Taut lashing rope strapping the small sack onto the shield rim
    put_px(img, 11, 2, straw[3])
    put_px(img, 7, 7, straw[2])
    put_px(img, 9, 7, straw[4])
    put_px(img, 10, 6, straw[3])
    put_px(img, 11, 6, straw[3])
    put_px(img, 12, 5, straw[2])
    put_px(img, 10, 9, straw[2])

    # 7. Tow rope V-bridle from both runner tips and braided pull-loop on the ground (x=38..46)
    # Upper bridle line from far runner tip (37, 2..3) to knot (40, 6)
    put_px(img, 38, 2, straw[0])
    put_px(img, 38, 3, straw[4])
    put_px(img, 38, 4, straw[0])

    put_px(img, 39, 3, straw[0])
    put_px(img, 39, 4, straw[5])
    put_px(img, 39, 5, straw[0])

    put_px(img, 40, 4, straw[0])
    put_px(img, 40, 5, straw[4])
    put_px(img, 40, 6, straw[3])

    # Lower bridle line from near runner tip (37, 7..9) to knot (40, 7)
    put_px(img, 38, 7, straw[0])
    put_px(img, 38, 8, straw[4])
    put_px(img, 38, 9, straw[0])

    put_px(img, 39, 6, straw[0])
    put_px(img, 39, 7, straw[4])
    put_px(img, 39, 8, straw[0])

    put_px(img, 40, 7, straw[4])

    # Ground tow rope loop (x=40..46, y=7..13) with 2x1 transparent center eye at (42..43, 10)
    hspan(img, 41, 44, 7, straw[0])

    put_px(img, 40, 8, straw[0])
    put_px(img, 41, 8, straw[5])
    put_px(img, 42, 8, straw[4])
    put_px(img, 43, 8, straw[5])
    put_px(img, 44, 8, straw[3])
    put_px(img, 45, 8, straw[0])

    put_px(img, 39, 9, straw[0])
    put_px(img, 40, 9, straw[4])
    put_px(img, 41, 9, straw[3])
    put_px(img, 42, 9, straw[0])
    put_px(img, 43, 9, straw[0])
    put_px(img, 44, 9, straw[4])
    put_px(img, 45, 9, straw[3])
    put_px(img, 46, 9, straw[0])

    put_px(img, 39, 10, straw[0])
    put_px(img, 40, 10, straw[3])
    put_px(img, 41, 10, straw[0])
    # (42, 10) and (43, 10) intentionally stay (0, 0, 0, 0) for the open tow loop hole
    put_px(img, 44, 10, straw[0])
    put_px(img, 45, 10, straw[4])
    put_px(img, 46, 10, straw[0])

    put_px(img, 40, 11, straw[0])
    put_px(img, 41, 11, straw[3])
    put_px(img, 42, 11, straw[0])
    put_px(img, 43, 11, straw[0])
    put_px(img, 44, 11, straw[2])
    put_px(img, 45, 11, straw[3])
    put_px(img, 46, 11, straw[0])

    put_px(img, 40, 12, straw[0])
    put_px(img, 41, 12, straw[3])
    put_px(img, 42, 12, straw[4])
    put_px(img, 43, 12, straw[2])
    put_px(img, 44, 12, straw[3])
    put_px(img, 45, 12, straw[0])

    hspan(img, 41, 44, 13, straw[0])

    return img


def verify_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-split-shield-sled": (draw_split_shield_sled(), (48, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        verify_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()