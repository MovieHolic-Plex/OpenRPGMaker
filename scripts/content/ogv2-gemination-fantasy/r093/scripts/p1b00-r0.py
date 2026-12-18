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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_coffee_grinder():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(101)

    stone = PAL["stone"]
    steel = PAL["steel"]
    copper = PAL["orange"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Soft opaque contact shadow under the 4 feet and mill body
    rect(img, 3, 22, 28, 24, asphalt[0])
    rect(img, 5, 27, 26, 29, asphalt[0])
    rect(img, 4, 28, 10, 30, asphalt[0])
    rect(img, 21, 28, 27, 30, asphalt[0])
    rect(img, 6, 27, 25, 28, ink[0])
    rect(img, 5, 28, 9, 29, ink[0])
    rect(img, 22, 28, 26, 29, ink[0])

    # Back two granite block feet (peeking out in 3/4 view at left and right back corners)
    # Back-left foot (x=2..4, y=19..23)
    rect(img, 2, 19, 4, 23, stone[0])
    px(img, 3, 20, stone[4])
    px(img, 3, 21, stone[3])
    px(img, 3, 22, stone[2])

    # Back-right foot (x=27..29, y=19..23)
    rect(img, 27, 19, 29, 23, stone[0])
    px(img, 28, 20, stone[3])
    px(img, 28, 21, stone[2])
    px(img, 28, 22, stone[1])

    # Front two granite block feet
    # Front-left foot (x=3..9, y=25..29)
    rect(img, 3, 25, 9, 29, stone[0])
    px(img, 4, 25, stone[5])
    for fy in range(26, 29):
        px(img, 4, fy, stone[5] if fy == 26 else stone[4])
        px(img, 5, fy, stone[4])
        px(img, 6, fy, stone[3])
        px(img, 7, fy, stone[3] if fy == 26 else stone[2])
        px(img, 8, fy, stone[2])

    # Front-right foot (x=22..28, y=25..29)
    rect(img, 22, 25, 28, 29, stone[0])
    px(img, 27, 25, stone[2])
    for fy in range(26, 29):
        px(img, 23, fy, stone[3])
        px(img, 24, fy, stone[3] if fy == 26 else stone[2])
        px(img, 25, fy, stone[2])
        px(img, 26, fy, stone[1])
        px(img, 27, fy, stone[1])

    # Square granite mill main body (x=4..27, y=8..25)
    rect(img, 4, 8, 27, 25, stone[0])
    px(img, 4, 8, (0, 0, 0, 0))
    px(img, 27, 8, (0, 0, 0, 0))
    px(img, 5, 8, stone[0])
    px(img, 26, 8, stone[0])

    # Top plane of granite mill (y=9..14, x=5..26) - ~35% of mill body height
    for y in range(9, 15):
        for x in range(5, 27):
            if y == 9 and x < 24:
                c = stone[6] if x < 14 else stone[5]
            elif x == 5:
                c = stone[5]
            elif x > 22 or y == 14:
                c = stone[3]
            else:
                c = stone[4]
            px(img, x, y, c)

    # Granite speckles on top plane
    for _ in range(14):
        sx = rng.randint(6, 25)
        sy = rng.randint(10, 13)
        px(img, sx, sy, stone[5] if (sx + sy) % 2 == 0 else stone[3])

    # Riveted iron corner plates on granite top-front corners
    for cx0, shade_hi, shade_lo in [(5, steel[5], steel[3]), (24, steel[4], steel[2])]:
        rect(img, cx0, 13, cx0 + 2, 14, shade_lo)
        px(img, cx0 + 1, 13, shade_hi)

    # Front ridge highlight between top plane and front face (y=15)
    for x in range(5, 27):
        if x < 12:
            px(img, x, 15, stone[6])
        elif x < 21:
            px(img, x, 15, stone[5])
        else:
            px(img, x, 15, stone[4])

    # Front face of granite mill (y=16..24, x=5..26)
    for y in range(16, 25):
        for x in range(5, 27):
            if x in (5, 6):
                c = stone[4] if x == 5 else stone[3]
            elif x in (25, 26):
                c = stone[2] if x == 25 else stone[1]
            elif x < 15:
                c = stone[3]
            elif x < 22:
                c = stone[2]
            else:
                c = stone[1] if y > 21 else stone[2]
            px(img, x, y, c)

    # Granite mineral texture speckles on front face
    speckles = [
        (6, 17, stone[5]), (8, 16, stone[4]), (14, 16, stone[4]), (19, 16, stone[3]),
        (7, 19, stone[2]), (6, 22, stone[4]), (23, 21, stone[1]), (25, 18, stone[3]),
        (16, 20, stone[3]), (20, 20, stone[1]), (5, 20, stone[5]), (24, 23, stone[1]),
    ]
    for sx, sy, sc in speckles:
        px(img, sx, sy, sc)

    # Hopper shadow cast onto granite top plane
    hline(img, 10, 23, 13, stone[2])
    px(img, 23, 12, stone[2])

    # Flared iron hopper on top (y=1..12)
    # Base collar bolted into granite top (x=9..22, y=10..12)
    rect(img, 9, 10, 22, 12, steel[0])
    for x in range(10, 22):
        c = steel[4] if x < 14 else (steel[3] if x < 19 else steel[2])
        px(img, x, 11, c)
    for rx in (11, 15, 16, 20):
        px(img, rx, 11, steel[6] if rx < 16 else steel[5])

    # Flared hopper walls widening upward (y=6..10)
    flare_rows = [
        (10, 9, 22),
        (9, 9, 22),
        (8, 8, 23),
        (7, 8, 23),
        (6, 7, 24),
    ]
    for y, x0, x1 in flare_rows:
        px(img, x0, y, steel[0])
        px(img, x1, y, steel[0])
        span = x1 - x0 - 1
        for i, x in enumerate(range(x0 + 1, x1)):
            t = i / max(1, span - 1)
            if t < 0.18:
                c = steel[5]
            elif t < 0.45:
                c = steel[4]
            elif t < 0.72:
                c = steel[3]
            elif t < 0.88:
                c = steel[2]
            else:
                c = steel[1]
            px(img, x, y, c)

    # Dwarven rivets on flared hopper front wall
    for rx, rc in [(10, steel[6]), (14, steel[6]), (17, steel[5]), (21, steel[4])]:
        px(img, rx, 8, rc)
        px(img, rx, 9, steel[1])

    # Hopper 3/4 top mouth rim (x=7..24, y=1..6)
    hline(img, 8, 23, 1, steel[0])
    hline(img, 8, 23, 6, steel[0])
    for y in range(2, 6):
        px(img, 7, y, steel[0])
        px(img, 24, y, steel[0])

    # Beveled iron rim around open top mouth
    for x in range(8, 24):
        px(img, x, 2, steel[5] if x < 17 else steel[4])
        px(img, x, 5, steel[6] if x < 14 else (steel[5] if x < 19 else steel[3]))
    for y in range(2, 6):
        px(img, 8, y, steel[6])
        px(img, 9, y, steel[5])
        px(img, 22, y, steel[3])
        px(img, 23, y, steel[2])

    # Open hopper interior funnel with roasted coffee beans/grain (x=10..21, y=3..4)
    for y in (3, 4):
        for x in range(10, 22):
            px(img, x, y, steel[1] if x < 14 else steel[0])
    beans = [
        (12, 3, wood[3]), (13, 3, cedar[4]), (14, 3, wood[4]), (15, 3, wood[2]),
        (16, 3, cedar[3]), (17, 3, wood[3]), (18, 3, wood[2]),
        (11, 4, wood[2]), (13, 4, wood[4]), (14, 4, cedar[4]), (15, 4, wood[3]),
        (16, 4, wood[4]), (17, 4, cedar[3]), (18, 4, wood[3]), (19, 4, wood[2]),
    ]
    for bx, by, bc in beans:
        px(img, bx, by, bc)

    # Front trough (x=7..24, y=21..26) jutting from lower front face
    # Dark chute opening at back of trough
    rect(img, 9, 20, 22, 22, stone[0])
    # Trough outer iron-rimmed basin
    rect(img, 7, 21, 24, 26, steel[0])
    px(img, 7, 26, (0, 0, 0, 0))
    px(img, 24, 26, (0, 0, 0, 0))
    px(img, 8, 26, steel[0])
    px(img, 23, 26, steel[0])

    # Trough side lips (3/4 perspective bevel)
    px(img, 8, 21, steel[5])
    px(img, 8, 22, steel[5])
    px(img, 23, 21, steel[3])
    px(img, 23, 22, steel[3])

    # Ground grain / coffee mound inside open front trough (x=9..22, y=21..22)
    for x in range(9, 23):
        px(img, x, 21, wood[2] if x % 2 == 0 else wood[1])
        px(img, x, 22, wood[4] if x < 17 else wood[3])
    for gx in (11, 13, 15, 18):
        px(img, gx, 22, cedar[4])
    px(img, 14, 21, wood[4])
    px(img, 16, 21, cedar[3])

    # Front wall of trough with bright lip and dwarven rivets (y=23..25)
    for x in range(8, 24):
        px(img, x, 23, steel[5] if x < 15 else (steel[4] if x < 20 else steel[3]))
        px(img, x, 24, steel[3] if x < 16 else steel[2])
        if 9 <= x <= 22:
            px(img, x, 25, steel[2] if x < 16 else steel[1])
    for rx in (10, 14, 17, 21):
        px(img, rx, 24, steel[6] if rx < 16 else steel[5])

    # Thick horizontal crank above the front trough, ending in a copper knob
    # Cast shadow of crank on granite face
    hline(img, 10, 22, 20, stone[1])

    # Left-center iron axle boss on upper front face (x=8..12, y=16..19)
    rect(img, 8, 16, 12, 19, steel[0])
    rect(img, 9, 17, 11, 18, steel[3])
    px(img, 9, 17, steel[6])
    px(img, 10, 17, steel[5])

    # Thick horizontal crank arm extending right (x=11..22, y=16..19)
    hline(img, 11, 22, 16, steel[0])
    hline(img, 11, 21, 17, steel[6])
    px(img, 19, 17, steel[5])
    px(img, 20, 17, steel[5])
    px(img, 21, 17, steel[4])
    hline(img, 11, 21, 18, steel[3])
    px(img, 11, 18, steel[4])
    px(img, 12, 18, steel[4])
    hline(img, 11, 22, 19, steel[0])

    # Bulbous 3D copper knob at the right end of the crank (x=21..26, y=15..20)
    knob_mask = [
        (22, 15), (23, 15), (24, 15), (25, 15),
        (21, 16), (22, 16), (23, 16), (24, 16), (25, 16), (26, 16),
        (21, 17), (22, 17), (23, 17), (24, 17), (25, 17), (26, 17),
        (21, 18), (22, 18), (23, 18), (24, 18), (25, 18), (26, 18),
        (21, 19), (22, 19), (23, 19), (24, 19), (25, 19), (26, 19),
        (22, 20), (23, 20), (24, 20), (25, 20),
    ]
    for kx, ky in knob_mask:
        px(img, kx, ky, copper[0])

    # Copper knob shading (top-left bright specular -> bottom-right deep copper)
    knob_fill = {
        (22, 16): copper[5], (23, 16): copper[5], (24, 16): copper[4], (25, 16): copper[3],
        (22, 17): copper[5], (23, 17): copper[4], (24, 17): copper[3], (25, 17): copper[2],
        (22, 18): copper[4], (23, 18): copper[3], (24, 18): copper[2], (25, 18): copper[1],
        (22, 19): copper[2], (23, 19): copper[2], (24, 19): copper[1], (25, 19): copper[1],
    }
    for (kx, ky), kc in knob_fill.items():
        px(img, kx, ky, kc)

    return img


def draw_linen_press():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    steel = PAL["steel"]
    copper = PAL["orange"]
    linen = PAL["white"]
    bellows = PAL["darkwood"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Contact shadow under squat iron cabinet
    rect(img, 2, 44, 29, 46, asphalt[0])
    rect(img, 3, 44, 28, 45, ink[0])
    px(img, 2, 46, (0, 0, 0, 0))
    px(img, 29, 46, (0, 0, 0, 0))

    # Squat cabinet feet (left x=2..7, right x=24..29, y=42..45)
    rect(img, 2, 42, 7, 45, steel[0])
    rect(img, 3, 43, 6, 44, steel[3])
    px(img, 3, 43, steel[4])
    px(img, 4, 43, steel[4])

    rect(img, 24, 42, 29, 45, steel[0])
    rect(img, 25, 43, 28, 44, steel[2])
    px(img, 28, 44, steel[1])

    # Squat iron cabinet outer hull (x=1..30, y=13..43)
    # Top plane: y=13..22 (10px), Front face: y=23..43 (21px, width 30px -> squat proportions)
    rect(img, 1, 13, 30, 43, steel[0])
    px(img, 1, 13, (0, 0, 0, 0))
    px(img, 30, 13, (0, 0, 0, 0))
    px(img, 2, 13, steel[0])
    px(img, 29, 13, steel[0])

    # Cabinet top plane (y=14..22, x=2..29)
    for y in range(14, 23):
        for x in range(2, 30):
            if y == 14:
                c = steel[5] if x < 20 else steel[4]
            elif y == 22:
                # Front bevel ridge of top plane
                c = steel[6] if x < 14 else (steel[5] if x < 23 else steel[4])
            elif x in (2, 3):
                c = steel[5] if x == 2 else steel[4]
            elif x in (28, 29):
                c = steel[3] if x == 28 else steel[2]
            else:
                # Recessed inner top plate (x=4..27, y=15..21)
                if y == 15 or x == 4:
                    c = steel[2]
                elif x + y < 34:
                    c = steel[4]
                else:
                    c = steel[3]
            px(img, x, y, c)

    # Corner rivets on cabinet top plane
    for rx, ry in [(3, 15), (28, 15), (3, 21), (28, 21), (6, 16), (25, 16), (6, 20), (25, 20)]:
        px(img, rx, ry, steel[6] if rx < 16 else steel[5])

    # Cabinet front frame (y=23..42, x=2..29)
    for y in range(23, 43):
        for x in range(2, 30):
            if x == 2:
                c = steel[5] if y < 36 else steel[4]
            elif x == 29:
                c = steel[1]
            elif x < 12:
                c = steel[3]
            elif x < 22:
                c = steel[2] if y > 39 else steel[3]
            else:
                c = steel[2]
            px(img, x, y, c)

    # Top front lintel details & rivets (y=23..25)
    hline(img, 3, 28, 23, steel[4])
    hline(img, 3, 14, 23, steel[5])
    for rx in (3, 8, 13, 18, 23, 28):
        px(img, rx, 24, steel[6] if rx < 16 else steel[5])
        px(img, rx, 25, steel[1])

    # Side pillar rivets (x=3 and x=28)
    for ry in (28, 33, 38):
        px(img, 3, ry, steel[6])
        px(img, 3, ry + 1, steel[1])
        px(img, 28, ry, steel[4])
        px(img, 28, ry + 1, steel[1])

    # Bottom base apron details & rivets (y=41..42)
    for rx in (3, 9, 15, 16, 22, 28):
        px(img, rx, 42, steel[5] if rx < 16 else steel[4])

    # Open front chamber frame outline (x=4..27, y=25..41)
    rect(img, 4, 25, 27, 41, steel[0])
    # Dark interior recess (x=5..26, y=26..40)
    rect(img, 5, 26, 26, 40, ink[0])

    # Visible 3/4 bottom iron floor sill inside open front (y=40, x=5..26)
    for x in range(5, 27):
        px(img, x, 40, steel[4] if x < 16 else steel[3])

    # Iron press platen plate at top of open cavity pushing down onto linen (x=9..22, y=26..27)
    hline(img, 9, 22, 26, steel[4])
    hline(img, 10, 16, 26, steel[5])
    hline(img, 9, 22, 27, steel[0])
    px(img, 15, 26, copper[3])
    px(img, 16, 26, copper[2])

    # Dark accordion bellows sides inside the open front (left x=5..9, right x=22..26, y=26..39)
    # Four sharp bellows pleats at vertical cycles of 3-4px
    # Pleat ridges at y = 27, 31, 35, 38; deep inward creases at y = 29, 33, 37
    left_pleat_rows = {
        26: [bellows[0], bellows[3], bellows[4], bellows[3], bellows[0]],
        27: [bellows[1], bellows[4], bellows[5], bellows[5], bellows[4]],
        28: [bellows[0], bellows[2], bellows[3], bellows[2], bellows[0]],
        29: [bellows[0], bellows[0], bellows[1], bellows[0], ink[0]],
        30: [bellows[0], bellows[3], bellows[5], bellows[4], bellows[0]],
        31: [bellows[1], bellows[4], bellows[5], bellows[5], bellows[3]],
        32: [bellows[0], bellows[2], bellows[3], bellows[2], bellows[0]],
        33: [bellows[0], bellows[0], bellows[1], bellows[0], ink[0]],
        34: [bellows[0], bellows[3], bellows[5], bellows[4], bellows[0]],
        35: [bellows[1], bellows[4], bellows[5], bellows[5], bellows[3]],
        36: [bellows[0], bellows[2], bellows[3], bellows[2], bellows[0]],
        37: [bellows[0], bellows[0], bellows[1], bellows[0], ink[0]],
        38: [bellows[1], bellows[3], bellows[5], bellows[4], bellows[3]],
        39: [bellows[0], bellows[1], bellows[2], bellows[1], bellows[0]],
    }
    for y, cols in left_pleat_rows.items():
        for dx, c in enumerate(cols):
            px(img, 5 + dx, y, c)

    right_pleat_rows = {
        26: [bellows[0], bellows[3], bellows[3], bellows[2], bellows[0]],
        27: [bellows[3], bellows[4], bellows[4], bellows[3], bellows[1]],
        28: [bellows[0], bellows[2], bellows[2], bellows[1], bellows[0]],
        29: [ink[0], bellows[0], bellows[1], bellows[0], bellows[0]],
        30: [bellows[0], bellows[3], bellows[4], bellows[2], bellows[0]],
        31: [bellows[3], bellows[4], bellows[4], bellows[3], bellows[1]],
        32: [bellows[0], bellows[2], bellows[2], bellows[1], bellows[0]],
        33: [ink[0], bellows[0], bellows[1], bellows[0], bellows[0]],
        34: [bellows[0], bellows[3], bellows[4], bellows[2], bellows[0]],
        35: [bellows[3], bellows[4], bellows[4], bellows[3], bellows[1]],
        36: [bellows[0], bellows[2], bellows[2], bellows[1], bellows[0]],
        37: [ink[0], bellows[0], bellows[1], bellows[0], bellows[0]],
        38: [bellows[2], bellows[3], bellows[4], bellows[3], bellows[1]],
        39: [bellows[0], bellows[1], bellows[1], bellows[0], bellows[0]],
    }
    for y, cols in right_pleat_rows.items():
        for dx, c in enumerate(cols):
            px(img, 22 + dx, y, c)

    # Three thick pale linen folds compressed between the dark accordion sides (x=10..21, y=28..39)
    # Each fold is 4px tall: Fold 1 (y=28..31), Fold 2 (y=32..35), Fold 3 (y=36..39)
    fold_starts = [28, 32, 36]
    for idx, fy in enumerate(fold_starts):
        # Top row of fold: rounded upper shoulder
        px(img, 10, fy, linen[0])
        px(img, 21, fy, linen[0])
        for x in range(11, 21):
            if idx == 0:
                # Top fold slightly shaded right under iron press plate
                c = linen[5] if x < 16 else linen[4]
            else:
                c = linen[6] if x < 16 else linen[5]
            px(img, x, fy, c)

        # Second row of fold: plump bright pale linen highlight belly
        px(img, 10, fy + 1, linen[0])
        px(img, 11, fy + 1, linen[5])
        for x in range(12, 20):
            px(img, x, fy + 1, linen[6] if x < 17 else linen[5])
        px(img, 20, fy + 1, linen[4])
        px(img, 21, fy + 1, linen[0])

        # Third row of fold: lower rounded cloth volume + subtle S-fold tuck hint on alternating sides
        px(img, 10, fy + 2, linen[0])
        for x in range(11, 21):
            px(img, x, fy + 2, linen[4] if x < 16 else linen[3])
        if idx % 2 == 0:
            # Fold loops on left, tucked seam hint on right
            px(img, 11, fy + 2, linen[5])
            px(img, 18, fy + 2, linen[2])
            px(img, 19, fy + 2, linen[1])
            px(img, 20, fy + 2, linen[1])
        else:
            # Fold loops on right, tucked seam hint on left
            px(img, 11, fy + 2, linen[1])
            px(img, 12, fy + 2, linen[2])
            px(img, 13, fy + 2, linen[2])
            px(img, 20, fy + 2, linen[4])
        px(img, 21, fy + 2, linen[0])

        # Fourth row of fold: deep compressed crease outline between folds
        for x in range(10, 22):
            px(img, x, fy + 3, linen[0])
        px(img, 12, fy + 3, linen[1])
        px(img, 13, fy + 3, linen[1])

    # Threaded iron boss collar in center of cabinet top plane (x=11..20, y=16..20)
    # Shadow to right of collar
    rect(img, 21, 18, 22, 20, steel[2])
    rect(img, 11, 16, 20, 20, steel[0])
    px(img, 11, 16, steel[3])
    px(img, 20, 16, steel[3])
    for x in range(12, 20):
        px(img, x, 17, steel[6] if x < 16 else steel[4])
        px(img, x, 18, steel[4] if x < 16 else steel[3])
        px(img, x, 19, steel[3] if x < 16 else steel[2])
    px(img, 12, 18, steel[6])
    px(img, 19, 18, steel[5])

    # Vertical threaded copper screw above collar (x=13..18, y=7..17)
    for y in range(7, 18):
        is_crest = (y % 2 == 0)
        if is_crest:
            px(img, 13, y, copper[0])
            px(img, 14, y, copper[5])
            px(img, 15, y, copper[4])
            px(img, 16, y, copper[3])
            px(img, 17, y, copper[2])
            px(img, 18, y, copper[0])
        else:
            # Indented helical groove between copper threads
            px(img, 13, y, copper[0] if y > 15 else (0, 0, 0, 0))
            if y >= 15:
                px(img, 13, y, steel[3])
            px(img, 14, y, copper[0])
            px(img, 15, y, copper[2])
            px(img, 16, y, copper[1])
            px(img, 17, y, copper[0])
            if y >= 15:
                px(img, 18, y, steel[3])

    # Wide iron T-handle at the top above the copper screw (x=3..28, y=2..7)
    # Horizontal cross-bar (x=8..23, y=3..6)
    hline(img, 8, 23, 3, steel[0])
    for x in range(8, 24):
        px(img, x, 4, steel[6] if x < 16 else steel[5])
        px(img, x, 5, steel[3] if x < 17 else steel[2])
    hline(img, 8, 23, 6, steel[0])

    # Heavy forged end-grips of wide T-handle (left x=3..8, right x=23..28, y=2..7)
    for gx0, is_left in [(3, True), (23, False)]:
        rect(img, gx0, 2, gx0 + 5, 7, steel[0])
        px(img, gx0, 2, (0, 0, 0, 0))
        px(img, gx0 + 5, 2, (0, 0, 0, 0))
        px(img, gx0, 7, (0, 0, 0, 0))
        px(img, gx0 + 5, 7, (0, 0, 0, 0))
        for gy in range(3, 7):
            for gx in range(gx0 + 1, gx0 + 5):
                if gy == 3:
                    c = steel[6] if is_left else steel[5]
                elif gy == 4:
                    c = steel[5] if gx < gx0 + 3 else steel[4]
                elif gy == 5:
                    c = steel[3] if is_left else steel[2]
                else:
                    c = steel[2] if is_left else steel[1]
                px(img, gx, gy, c)

    # Central T-handle hub collar joining copper screw (x=13..18, y=2..7)
    rect(img, 13, 2, 18, 7, steel[0])
    for x in range(14, 18):
        px(img, x, 3, steel[6] if x < 16 else steel[5])
        px(img, x, 4, steel[5] if x < 16 else steel[4])
        px(img, x, 5, steel[4] if x < 16 else steel[3])
        px(img, x, 6, steel[2])
    # Top cap of copper screw seated flush in T-handle boss
    px(img, 15, 3, copper[5])
    px(img, 16, 3, copper[3])

    return img


def draw_pickled_egg_keg():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    amber = PAL["orange"]
    gold = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Contact shadow under barrel base (y=27..30, x=4..27)
    for y in range(27, 31):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.8
            dy = (y - 28.0) / 2.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                px(img, x, y, ink[0] if d2 < 0.68 else asphalt[0])

    # Low coopered half-barrel front geometry
    # Top opening ellipse: center=(15.5, 14.3), rx=13.0, ry=5.5 -> y spans ~9..20
    cx = 15.5
    cy_top = 14.3
    rx_top = 13.0
    ry_top = 5.5

    front_rim_y = {}
    bottom_y = {}
    for x in range(2, 30):
        dx = (x - cx) / 13.6
        val = max(0.0, 1.0 - dx * dx)
        y_rim = int(round(cy_top + ry_top * math.sqrt(val)))
        front_rim_y[x] = y_rim

        # Slightly tapered bottom curve of low half-barrel
        dx_b = (x - cx) / 12.6
        if abs(dx_b) <= 1.0:
            y_bot = int(round(23.8 + 4.4 * math.sqrt(max(0.0, 1.0 - dx_b * dx_b))))
        else:
            y_bot = y_rim + 4
        bottom_y[x] = y_bot

    # Draw barrel exterior wooden staves (from front rim down to bottom curve)
    stave_seams = {6, 10, 15, 20, 25}
    for x in range(2, 30):
        y0 = front_rim_y[x]
        y1 = bottom_y[x]
        if x in (2, 29):
            y0 = 14
            y1 = 20
        elif x in (3, 28):
            y0 = 13
            y1 = 24

        for y in range(y0, y1 + 1):
            is_border = (
                x == 2
                or x == 29
                or (x in (3, 28) and (y <= 13 or y >= 23))
                or y == y1
            )
            if is_border:
                px(img, x, y, wood[0])
            elif x in stave_seams:
                px(img, x, y, wood[1] if x < 18 else wood[0])
            else:
                # Cylindrical top-left lighting across wooden staves
                if x <= 5:
                    c = wood[4]
                elif x <= 9:
                    c = wood[6] if y < y1 - 2 else wood[5]
                elif x <= 14:
                    c = wood[5]
                elif x <= 19:
                    c = wood[4]
                elif x <= 24:
                    c = wood[3]
                else:
                    c = wood[2] if x == 26 else wood[1]
                px(img, x, y, c)

    # Two curved iron bands wrapping the low half-barrel
    # Upper band: 2px thick just below top rim; Lower band: 2px thick near bottom base
    for x in range(2, 30):
        # Curve profile matching barrel ellipse
        dx = (x - cx) / 13.6
        curve = int(round(4.6 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        band1_y = 16 + curve  # ~16 at sides, ~21 at center
        band2_y = 21 + curve  # ~21 at sides, ~26 at center

        for by in (band1_y, band2_y):
            for dy_b in (0, 1):
                yy = by + dy_b
                if yy > bottom_y[x]:
                    continue
                if x in (2, 29) or (x in (3, 28) and yy >= 23):
                    px(img, x, yy, steel[0])
                else:
                    if x <= 5:
                        sc = steel[3]
                    elif x <= 11:
                        sc = steel[5] if dy_b == 0 else steel[4]
                    elif x <= 17:
                        sc = steel[4] if dy_b == 0 else steel[3]
                    elif x <= 22:
                        sc = steel[3] if dy_b == 0 else steel[2]
                    else:
                        sc = steel[2] if dy_b == 0 else steel[1]
                    px(img, x, yy, sc)
            # Crisp dark shadow line under upper iron hoop
            if by == band1_y and by + 2 < bottom_y[x] and 4 <= x <= 27:
                px(img, x, by + 2, wood[0] if x > 18 else wood[1])

        # Gleaming iron rivets on both hoops
        if x in (8, 13, 18, 23):
            if band1_y <= bottom_y[x]:
                px(img, x, band1_y, steel[6] if x < 16 else steel[5])
            if band2_y <= bottom_y[x]:
                px(img, x, band2_y, steel[6] if x < 16 else steel[5])

    # Open barrel top plane (wooden rim + amber brine pool)
    for y in range(9, 21):
        for x in range(2, 30):
            dx = (x - cx) / rx_top
            dy = (y - cy_top) / ry_top
            d = dx * dx + dy * dy
            if d <= 1.04:
                # Outer contour of barrel top rim
                dx_in = (x - cx) / (rx_top - 1.7)
                dy_in = (y - cy_top) / (ry_top - 1.3)
                d_in = dx_in * dx_in + dy_in * dy_in
                if d > 0.88:
                    px(img, x, y, wood[0])
                elif d_in > 1.0:
                    # Cut wooden rim thickness
                    if x + y < 28:
                        px(img, x, y, cedar[6])
                    elif x < 18:
                        px(img, x, y, cedar[5])
                    elif x < 24:
                        px(img, x, y, cedar[4])
                    else:
                        px(img, x, y, cedar[3])
                else:
                    # Amber brine pool inside the half-barrel
                    if y <= 11:
                        # Deep amber shaded behind/under the upright lid groove
                        px(img, x, y, amber[1])
                    elif d_in > 0.78:
                        px(img, x, y, amber[2] if x < 20 else amber[1])
                    elif x < 13 and y < 16:
                        px(img, x, y, gold[4])
                    elif x < 19 and y < 17:
                        px(img, x, y, amber[4])
                    else:
                        px(img, x, y, amber[3])

    # Groove across the back of the barrel (x=4..27, y=10..11) holding the upright lid
    # Notched side groove blocks on left and right barrel rim
    rect(img, 4, 9, 6, 11, wood[0])
    px(img, 5, 9, cedar[5])
    px(img, 5, 11, cedar[4])

    rect(img, 25, 9, 27, 11, wood[0])
    px(img, 26, 9, cedar[3])
    px(img, 26, 11, cedar[2])

    # Dark horizontal slot groove at y=10 and raised wooden groove front rail at y=11
    hline(img, 5, 26, 10, wood[0])
    for x in range(6, 26):
        c = cedar[5] if x < 12 else (cedar[4] if x < 19 else cedar[3])
        px(img, x, 11, c)
    # Shadow of groove rail onto back of amber brine at y=12
    for x in range(6, 26):
        px(img, x, 12, amber[1] if x > 15 else amber[2])

    # Half-moon lid propped upright in the back groove (x=5..26, y=1..10)
    # Semicircle centered at (15.5, 10.2) with rx=10.5, ry=9.2
    lid_seams = {10, 15, 20}
    for y in range(1, 11):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.6
            dy = (10.3 - y) / 9.3
            if dy < 0:
                continue
            d = dx * dx + dy * dy
            if d <= 1.0:
                # Outer dark wood outline
                dx_inner = (x - 15.5) / 9.5
                dy_inner = (10.3 - y) / 8.2
                d_inner = dx_inner * dx_inner + dy_inner * dy_inner

                # 3D top-left thickness rim bevel on the semicircular arch
                dx_face = (x - 16.0) / 9.1
                dy_face = (10.4 - y) / 7.6
                d_face = dx_face * dx_face + dy_face * dy_face

                if d_inner > 1.0:
                    px(img, x, y, wood[0])
                elif d_face > 1.0:
                    # Plank thickness rim lit from top-left
                    px(img, x, y, cedar[6] if x < 16 else (cedar[4] if x < 22 else cedar[3]))
                elif y == 10:
                    # Bottom straight chord seated cleanly into the dark groove slot
                    px(img, x, y, wood[0])
                elif x in lid_seams:
                    px(img, x, y, cedar[1] if y < 9 else wood[0])
                else:
                    # Upright wooden planks of half-moon lid face
                    if x < 10:
                        c = cedar[5] if y < 6 else cedar[4]
                    elif x < 15:
                        c = cedar[4] if y < 7 else cedar[3]
                    elif x < 20:
                        c = cedar[3]
                    else:
                        c = cedar[2]
                    px(img, x, y, c)

    # Small riveted iron grip bracket on the upright half-moon lid (x=14..17, y=4..6)
    rect(img, 14, 4, 17, 6, steel[0])
    px(img, 15, 5, steel[5])
    px(img, 16, 5, steel[4])

    # Three large cream eggs bobbing in the amber brine
    # Left egg: x=5..10, y=11..16 | Front-center egg: x=13..18, y=12..17 | Right egg: x=21..26, y=11..16
    def draw_pickled_egg(ex, ey):
        # 6x6 plump ovoid egg half-submerged in amber brine
        # Row 0: top dome contour (4px)
        for dx in range(1, 5):
            px(img, ex + dx, ey, cream[0])

        # Row 1: bright cream upper crown (6px)
        px(img, ex, ey + 1, cream[0])
        px(img, ex + 1, ey + 1, cream[6])
        px(img, ex + 2, ey + 1, cream[6])
        px(img, ex + 3, ey + 1, cream[5])
        px(img, ex + 4, ey + 1, cream[4])
        px(img, ex + 5, ey + 1, cream[0])

        # Row 2: plump upper-mid egg body (6px)
        px(img, ex, ey + 2, cream[0])
        px(img, ex + 1, ey + 2, cream[6])
        px(img, ex + 2, ey + 2, cream[5])
        px(img, ex + 3, ey + 2, cream[5])
        px(img, ex + 4, ey + 2, cream[3])
        px(img, ex + 5, ey + 2, cream[0])

        # Row 3: mid-lower egg curving toward brine surface (6px)
        px(img, ex, ey + 3, cream[0])
        px(img, ex + 1, ey + 3, cream[5])
        px(img, ex + 2, ey + 3, cream[4])
        px(img, ex + 3, ey + 3, cream[3])
        px(img, ex + 4, ey + 3, cream[2])
        px(img, ex + 5, ey + 3, cream[0])

        # Row 4: dipping below the amber brine waterline (warm amber-tinted cream)
        px(img, ex, ey + 4, amber[2])
        px(img, ex + 1, ey + 4, cream[3])
        px(img, ex + 2, ey + 4, cream[3])
        px(img, ex + 3, ey + 4, cream[2])
        px(img, ex + 4, ey + 4, gold[2])
        px(img, ex + 5, ey + 4, amber[1])

        # Row 5: submerged bottom contour in deep amber
        for dx in range(1, 5):
            px(img, ex + dx, ey + 5, amber[1] if dx >= 3 else amber[2])

    draw_pickled_egg(5, 11)
    draw_pickled_egg(21, 11)
    draw_pickled_egg(13, 12)

    # Glossy golden-amber brine meniscus highlights around the eggs
    sparkles = [
        (11, 14, gold[5]), (12, 15, amber[5]),
        (19, 15, gold[5]), (20, 14, gold[4]),
        (7, 17, gold[5]), (8, 17, amber[4]),
        (11, 17, gold[4]), (15, 18, gold[5]),
        (22, 17, amber[4]), (23, 17, gold[4]),
    ]
    for sx, sy, sc in sparkles:
        px(img, sx, sy, sc)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-rivet-coffee-grinder", (32, 32), draw_coffee_grinder()),
        ("fa-dwarven-bellows-linen-press", (32, 48), draw_linen_press()),
        ("fa-dwarven-pickled-egg-keg", (32, 32), draw_pickled_egg_keg()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()