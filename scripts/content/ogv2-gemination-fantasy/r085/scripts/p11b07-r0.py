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


VALID_RGBS = set()
C = {}
for ramp_name, shades in PALETTE.items():
    C[ramp_name] = [hex_to_rgba(s) for s in shades]
    for rgba in C[ramp_name]:
        VALID_RGBS.add(rgba[:3])


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_apple(img, ax, ay, leaf_dir=0):
    red = C["red"]
    maple = C["maple"]
    wood = C["wood"]
    fol = C["foliage"]

    # 6x6 glossy red apple in 3/4 top-down view
    rows = [
        [(1, red[0]), (2, wood[0]), (3, wood[2]), (4, red[0])],
        [(0, red[0]), (1, red[4]), (2, red[5]), (3, red[3]), (4, red[2]), (5, red[0])],
        [(0, red[0]), (1, red[5]), (2, red[4]), (3, red[3]), (4, red[2]), (5, red[0])],
        [(0, red[0]), (1, red[4]), (2, red[3]), (3, red[2]), (4, red[1]), (5, red[0])],
        [(0, red[0]), (1, red[2]), (2, red[2]), (3, red[1]), (4, maple[1]), (5, red[0])],
        [(1, red[0]), (2, red[0]), (3, red[0]), (4, red[0])],
    ]
    for dy, row in enumerate(rows):
        for dx, col in row:
            put(img, ax + dx, ay + dy, col)

    if leaf_dir == 1:
        put(img, ax + 4, ay - 1, fol[0])
        put(img, ax + 5, ay - 1, fol[0])
        put(img, ax + 4, ay, fol[5])
        put(img, ax + 5, ay, fol[4])
        put(img, ax + 6, ay, fol[0])
    elif leaf_dir == -1:
        put(img, ax, ay - 1, fol[0])
        put(img, ax + 1, ay - 1, fol[5])
        put(img, ax, ay, fol[4])


def build_cider_press():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = C["wood"]
    cedar = C["cedar"]
    fw = C["floorwood"]
    steel = C["steel"]
    yel = C["yellow"]
    org = C["orange"]
    red = C["red"]
    asph = C["asphalt"]

    # 1. Ground contact shadows (opaque dark ramp pixels only)
    fill_rect(draw, 1, 27, 5, 28, asph[1])
    fill_rect(draw, 2, 27, 4, 27, asph[0])
    fill_rect(draw, 4, 29, 16, 30, asph[1])
    fill_rect(draw, 6, 29, 14, 30, asph[0])
    fill_rect(draw, 16, 28, 30, 30, asph[1])
    fill_rect(draw, 18, 29, 29, 29, asph[0])

    # 2. Wooden cider press upright posts
    # Left timber post (x=2..4, y=6..27)
    for y in range(6, 28):
        put(img, 2, y, wood[0])
        if y == 27:
            put(img, 3, y, wood[0])
            put(img, 4, y, wood[0])
        else:
            put(img, 3, y, wood[4] if y < 18 else wood[3])
            put(img, 4, y, wood[2] if y < 21 else wood[0])

    # Right timber post (x=16..18, y=6..26)
    for y in range(6, 27):
        put(img, 18, y, wood[0])
        if y == 26:
            put(img, 16, y, wood[0])
            put(img, 17, y, wood[0])
        else:
            put(img, 16, y, wood[0])
            put(img, 17, y, wood[3] if y < 17 else wood[2])

    # 3. Heavy top wooden crossbeam (x=1..19, y=5..9) with visible 3/4 top plane
    for x in range(2, 19):
        put(img, x, 5, wood[0])
    for y in (6, 7, 8):
        put(img, 1, y, wood[0])
        put(img, 19, y, wood[0])
    for x in range(2, 19):
        put(img, x, 6, wood[6] if x < 11 else wood[5])
        put(img, x, 7, wood[5] if x < 10 else wood[4])
        put(img, x, 8, wood[3] if x < 10 else wood[2])
        put(img, x, 9, wood[0])
    # Iron frame bolts on front of crossbeam
    put(img, 3, 8, steel[5])
    put(img, 17, 8, steel[4])

    # 4. Big T-bar screw handle on top & threaded steel press screw
    # Collar nut seated on crossbeam top plane
    for x in range(9, 12):
        put(img, x, 5, steel[0])
    put(img, 8, 6, steel[0])
    put(img, 9, 6, steel[6])
    put(img, 10, 6, steel[5])
    put(img, 11, 6, steel[3])
    put(img, 12, 6, steel[0])
    put(img, 8, 7, steel[0])
    put(img, 9, 7, steel[4])
    put(img, 10, 7, steel[3])
    put(img, 11, 7, steel[2])
    put(img, 12, 7, steel[0])

    # Threaded vertical screw shaft above and below crossbeam
    for y in [3, 4, 5, 9, 10, 11]:
        put(img, 9, y, steel[1])
        put(img, 10, y, steel[6] if y % 2 == 1 else steel[3])
        put(img, 11, y, steel[0])

    # Horizontal T-bar rod (x=5..15, y=1..3)
    for x in range(6, 15):
        put(img, x, 1, steel[0])
        put(img, x, 2, steel[6] if x <= 11 else steel[5])
        put(img, x, 3, steel[2] if x <= 10 else steel[1])
    put(img, 9, 1, steel[0])
    put(img, 10, 1, steel[5])
    put(img, 11, 1, steel[0])

    # Brass end knobs on T-bar handle (left x=3..5, right x=15..17)
    for x in (4, 5):
        put(img, x, 1, yel[0])
        put(img, x, 4, yel[0])
    put(img, 3, 2, yel[0])
    put(img, 3, 3, yel[0])
    put(img, 4, 2, yel[5])
    put(img, 5, 2, yel[4])
    put(img, 4, 3, yel[3])
    put(img, 5, 3, yel[1])

    for x in (15, 16):
        put(img, x, 1, yel[0])
        put(img, x, 4, yel[0])
    put(img, 17, 2, yel[0])
    put(img, 17, 3, yel[0])
    put(img, 15, 2, yel[5])
    put(img, 16, 2, yel[3])
    put(img, 15, 3, yel[2])
    put(img, 16, 3, yel[1])

    # 5. Slatted wooden press basket (x=5..15, y=10..18)
    # 3/4 elliptical top opening with crushed red apples and wooden press disc
    for x in (7, 8, 12, 13):
        put(img, x, 10, cedar[0])
    put(img, 6, 10, cedar[0])
    put(img, 14, 10, cedar[0])
    for y in (11, 12):
        put(img, 5, y, cedar[0])
        put(img, 15, y, cedar[0])
    # Crushed apples inside hopper rim
    put(img, 6, 11, red[4])
    put(img, 6, 12, red[3])
    put(img, 7, 12, yel[4])
    put(img, 13, 12, red[3])
    put(img, 14, 11, red[3])
    put(img, 14, 12, red[2])
    # Wooden press plate & iron screw foot pushing down
    for x in range(7, 14):
        put(img, x, 11, wood[5] if x < 10 else wood[3])
    for x in range(8, 13):
        put(img, x, 12, wood[4] if x < 11 else wood[2])
    put(img, 9, 11, steel[5])
    put(img, 10, 11, steel[4])
    put(img, 11, 11, steel[1])

    # Front rim and vertical cedar slats
    for x in range(6, 15):
        put(img, x, 13, cedar[5] if x < 11 else cedar[3])
    for y in range(13, 19):
        put(img, 5, y, cedar[0])
        put(img, 15, y, cedar[0])
        if y > 13:
            put(img, 6, y, cedar[5])
            put(img, 7, y, cedar[4])
            put(img, 8, y, org[4] if y == 18 else red[1])
            put(img, 9, y, cedar[6])
            put(img, 10, y, cedar[5])
            put(img, 11, y, org[3] if y == 18 else red[1])
            put(img, 12, y, cedar[4])
            put(img, 13, y, cedar[3])
            put(img, 14, y, cedar[2])

    # Two iron hoops strapping the press slats
    for hy in (14, 17):
        put(img, 5, hy, steel[0])
        put(img, 6, hy, steel[5])
        put(img, 7, hy, steel[5])
        put(img, 8, hy, steel[6])
        put(img, 9, hy, steel[6])
        put(img, 10, hy, steel[5])
        put(img, 11, hy, steel[4])
        put(img, 12, hy, steel[4])
        put(img, 13, hy, steel[3])
        put(img, 14, hy, steel[2])
        put(img, 15, hy, steel[0])

    # 6. Wooden press collection bed & pouring juice spout (x=3..17, y=18..20)
    put(img, 4, 18, wood[5])
    put(img, 16, 18, wood[3])
    put(img, 3, 19, wood[0])
    put(img, 17, 19, wood[0])
    for x in range(4, 17):
        put(img, x, 19, wood[5] if x < 10 else wood[4])
        put(img, x, 20, wood[0])
    # Forward spout channel at center
    put(img, 9, 19, wood[3])
    put(img, 10, 19, yel[5])
    put(img, 11, 19, org[4])
    put(img, 12, 19, wood[2])
    put(img, 9, 20, wood[1])
    put(img, 12, 20, wood[0])

    # 7. Wooden barrel below catching golden cider juice (x=5..15, y=21..30)
    # 3/4 open elliptical barrel top filled with golden juice
    for x in range(6, 15):
        put(img, x, 21, fw[0])
    for y in (22, 23):
        put(img, 5, y, fw[0])
        put(img, 15, y, fw[0])
    put(img, 6, 22, fw[3])
    put(img, 14, 22, fw[2])
    # Shimmering golden cider pool inside barrel
    cider_row22 = {7: org[3], 8: org[4], 9: yel[5], 10: yel[5], 11: yel[4], 12: org[4], 13: org[3]}
    cider_row23 = {6: org[3], 7: org[4], 8: yel[4], 9: yel[5], 10: yel[5], 11: yel[5], 12: yel[4], 13: org[4], 14: org[2]}
    for x, col in cider_row22.items():
        put(img, x, 22, col)
    for x, col in cider_row23.items():
        put(img, x, 23, col)

    # Pouring golden cider stream from press spout into barrel pool
    for y in (20, 21, 22):
        put(img, 10, y, yel[5])
        put(img, 11, y, org[4])

    # Front wooden barrel rim (y=24)
    put(img, 5, 24, fw[0])
    put(img, 6, 24, fw[4])
    for x in range(7, 11):
        put(img, x, 24, fw[5])
    for x in range(11, 14):
        put(img, x, 24, fw[4])
    put(img, 14, 24, fw[2])
    put(img, 15, 24, fw[0])

    # Curved barrel staves (y=25..28)
    stave_cols = {
        6: fw[3],
        7: fw[5],
        8: fw[4],
        9: fw[2],
        10: fw[4],
        11: fw[4],
        12: fw[2],
        13: fw[3],
        14: fw[1],
    }
    for y in range(25, 29):
        put(img, 5, y, fw[0])
        put(img, 15, y, fw[0])
        for x, col in stave_cols.items():
            put(img, x, y, col)

    # Curved iron barrel hoops (upper y=26, lower y=29)
    put(img, 5, 25, steel[0])
    put(img, 15, 25, steel[0])
    for x, col in [(6, steel[4]), (7, steel[5]), (8, steel[6]), (9, steel[6]), (10, steel[5]), (11, steel[4]), (12, steel[3]), (13, steel[2]), (14, steel[1])]:
        put(img, x, 26, col)

    put(img, 6, 29, steel[0])
    put(img, 14, 29, steel[0])
    for x, col in [(7, steel[5]), (8, steel[6]), (9, steel[6]), (10, steel[5]), (11, steel[4]), (12, steel[3]), (13, steel[2])]:
        put(img, x, 29, col)

    for x in range(7, 14):
        put(img, x, 30, fw[0])

    # 8. Pile of glossy red apples beside the press (x=17..30, y=16..30)
    draw_apple(img, 18, 21, leaf_dir=0)
    draw_apple(img, 24, 21, leaf_dir=0)
    draw_apple(img, 21, 17, leaf_dir=1)
    draw_apple(img, 17, 24, leaf_dir=0)
    draw_apple(img, 25, 24, leaf_dir=1)
    draw_apple(img, 21, 25, leaf_dir=-1)

    return img


def draw_golden_onion(img, ox, oy):
    org = C["orange"]
    yel = C["yellow"]
    straw = C["straw"]
    wood = C["wood"]

    # 8x9 plump golden onion bulb in 3/4 top-down view with papery ribs & root tuft
    rows = [
        [(2, straw[0]), (3, straw[5]), (4, straw[3]), (5, straw[0])],
        [(2, straw[0]), (3, straw[4]), (4, org[4]), (5, org[0])],
        [(1, org[0]), (2, org[5]), (3, yel[5]), (4, org[4]), (5, org[3]), (6, org[0])],
        [(0, org[0]), (1, org[5]), (2, yel[5]), (3, yel[4]), (4, org[3]), (5, org[4]), (6, org[2]), (7, org[0])],
        [(0, org[0]), (1, org[4]), (2, org[5]), (3, org[4]), (4, org[2]), (5, org[3]), (6, org[1]), (7, org[0])],
        [(0, org[0]), (1, org[3]), (2, org[4]), (3, org[3]), (4, org[2]), (5, org[2]), (6, org[1]), (7, org[0])],
        [(1, org[0]), (2, org[2]), (3, org[3]), (4, org[1]), (5, org[1]), (6, org[0])],
        [(2, org[0]), (3, wood[0]), (4, wood[1]), (5, org[0])],
        [(3, straw[3]), (4, straw[1])],
    ]
    for dy, row in enumerate(rows):
        for dx, col in row:
            put(img, ox + dx, oy + dy, col)


def build_onion_braid_doorstop():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    straw = C["straw"]
    moss = C["moss"]
    wood = C["wood"]
    asph = C["asphalt"]

    # 1. Soft opaque floor contact shadow following the flat braid and 4 bulbs
    fill_rect(draw, 2, 10, 6, 11, asph[1])
    fill_rect(draw, 3, 10, 5, 10, asph[0])
    fill_rect(draw, 6, 11, 12, 12, asph[1])
    fill_rect(draw, 7, 11, 11, 11, asph[0])
    fill_rect(draw, 10, 13, 17, 14, asph[1])
    fill_rect(draw, 11, 14, 16, 14, asph[0])
    fill_rect(draw, 12, 15, 15, 15, asph[1])
    fill_rect(draw, 17, 11, 23, 12, asph[1])
    fill_rect(draw, 18, 11, 22, 11, asph[0])
    fill_rect(draw, 21, 13, 28, 14, asph[1])
    fill_rect(draw, 22, 14, 27, 14, asph[0])
    fill_rect(draw, 23, 15, 26, 15, asph[1])

    # 2. Braided dried-stem carrying loop on the left (x=1..6, y=3..10)
    for x in range(2, 5):
        put(img, x, 3, straw[0])
        put(img, x, 10, straw[0])
    for y in range(4, 10):
        put(img, 1, y, straw[0])
    put(img, 2, 4, straw[5])
    put(img, 3, 4, straw[5])
    put(img, 4, 4, straw[4])
    put(img, 2, 5, straw[5])
    put(img, 3, 5, straw[0])
    put(img, 4, 5, straw[0])
    put(img, 2, 6, straw[4])
    put(img, 2, 7, straw[3])
    put(img, 5, 6, straw[0])
    put(img, 5, 7, straw[0])
    put(img, 2, 8, straw[3])
    put(img, 3, 8, straw[0])
    put(img, 4, 8, straw[0])
    put(img, 2, 9, straw[3])
    put(img, 3, 9, straw[2])
    put(img, 4, 9, straw[2])
    put(img, 5, 8, straw[0])
    put(img, 5, 9, straw[0])

    # Twine collar knot binding the loop (x=5..6, y=3..6)
    put(img, 5, 3, wood[0])
    put(img, 6, 3, wood[0])
    put(img, 5, 4, wood[5])
    put(img, 6, 4, wood[4])
    put(img, 5, 5, wood[3])
    put(img, 6, 5, wood[2])
    put(img, 6, 6, wood[0])

    # 3. Thick woven dried-stem spine across the top-back (x=7..26, y=1..5)
    upper_plait = [straw[5], straw[5], straw[3], straw[1], straw[5], moss[4], straw[3], straw[1]]
    lower_plait = [straw[2], straw[4], straw[5], straw[3], straw[1], straw[4], moss[3], straw[2]]
    for x in range(7, 27):
        idx = (x - 7) % len(upper_plait)
        if (x - 7) % 4 == 3:
            put(img, x, 2, straw[0])
        else:
            put(img, x, 1, straw[0])
            put(img, x, 2, upper_plait[idx])
        put(img, x, 3, lower_plait[idx])
        put(img, x, 4, straw[2] if x % 2 == 0 else straw[1])
        put(img, x, 5, straw[0])

    # Right twine tie & splayed dried stem tassel (x=27..30, y=2..7)
    put(img, 27, 2, wood[0])
    put(img, 28, 2, wood[0])
    put(img, 27, 3, wood[5])
    put(img, 28, 3, wood[3])
    put(img, 27, 4, wood[3])
    put(img, 28, 4, wood[1])
    put(img, 27, 5, wood[0])

    put(img, 29, 2, straw[0])
    put(img, 30, 2, straw[0])
    put(img, 29, 3, straw[5])
    put(img, 30, 3, straw[4])
    put(img, 30, 4, straw[0])
    put(img, 28, 5, straw[4])
    put(img, 29, 5, straw[3])
    put(img, 30, 5, straw[0])
    put(img, 28, 6, straw[0])
    put(img, 29, 6, straw[4])
    put(img, 30, 6, straw[2])
    put(img, 29, 7, straw[0])
    put(img, 30, 7, straw[0])

    # 4. Four plump golden onions tied together into the braid (staggered flat on floor)
    # Back pair (Onions 1 and 3)
    draw_golden_onion(img, 5, 3)
    draw_golden_onion(img, 16, 3)

    # Braided stem necks reaching forward to Onions 2 and 4
    for nx in (13, 24):
        put(img, nx - 1, 4, straw[0])
        put(img, nx, 3, straw[5])
        put(img, nx + 1, 3, straw[4])
        put(img, nx, 4, straw[4])
        put(img, nx + 1, 4, straw[3])
        put(img, nx + 2, 4, straw[0])

    # Front pair (Onions 2 and 4) lying slightly forward on the floor
    draw_golden_onion(img, 10, 5)
    draw_golden_onion(img, 21, 5)

    return img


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
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cider-apple-foot-pump", (32, 32), build_cider_press()),
        ("fa-onion-braid-doorstop", (32, 16), build_onion_braid_doorstop()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()