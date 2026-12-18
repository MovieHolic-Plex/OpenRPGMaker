import os
import sys
from PIL import Image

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


def hex_to_rgba(hex_code):
    h = hex_code.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def stamp_grid(img, ox, oy, rows, cmap):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, ox + dx, oy + dy, cmap[ch])


def draw_walnut_cobblers_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fw = RAMPS["floorwood"]
    cha = RAMPS["cha"]
    cr = RAMPS["cream"]
    st = RAMPS["steel"]
    dw = RAMPS["darkwood"]
    asp = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under the cobbler's bench
    hline(img, 3, 27, 27, asp[1])
    hline(img, 2, 28, 28, asp[1])
    hline(img, 2, 28, 29, asp[1])
    hline(img, 3, 9, 30, asp[1])
    hline(img, 22, 27, 30, asp[1])

    hline(img, 5, 25, 27, asp[0])
    hline(img, 3, 27, 28, asp[0])
    hline(img, 3, 8, 29, asp[0])
    hline(img, 23, 27, 29, asp[0])

    # 2. Short sturdy wooden legs (back legs first for 3/4 depth)
    # Back-left leg
    rect(img, 7, 24, 8, 26, fw[1])
    vline(img, 9, 24, 26, fw[0])
    hline(img, 7, 9, 27, fw[0])

    # Back-right leg
    vline(img, 19, 24, 26, fw[0])
    rect(img, 20, 24, 21, 26, fw[1])
    hline(img, 19, 21, 27, fw[0])

    # Front-left leg
    vline(img, 3, 24, 28, fw[0])
    vline(img, 4, 25, 28, fw[3])
    px(img, 4, 24, fw[2])
    vline(img, 5, 25, 28, fw[2])
    px(img, 5, 24, fw[1])
    vline(img, 6, 24, 28, fw[0])
    hline(img, 3, 6, 29, fw[0])

    # Front-right leg
    vline(img, 23, 24, 28, fw[0])
    vline(img, 24, 25, 28, fw[3])
    px(img, 24, 24, fw[2])
    vline(img, 25, 24, 28, fw[1])
    vline(img, 26, 24, 28, fw[0])
    hline(img, 23, 26, 29, fw[0])

    # 3. Low wooden cobbler's bench top plane (y=11..20) & front apron (y=21..24)
    hline(img, 2, 17, 10, fw[0])
    vline(img, 1, 11, 23, fw[0])
    vline(img, 29, 12, 23, fw[0])
    hline(img, 2, 28, 24, fw[0])

    # Bench top surface
    rect(img, 2, 11, 28, 20, fw[4])
    rect(img, 25, 12, 28, 20, fw[3])
    hline(img, 2, 16, 11, fw[5])
    vline(img, 2, 11, 19, fw[5])

    # Wood plank seams & grain highlights on top plane
    for x in (3, 4, 5, 6, 8, 9, 10, 11, 12, 14, 15):
        px(img, x, 14, fw[3])
    for x in (3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 17):
        px(img, x, 17, fw[3])
    for gx, gy in ((4, 13), (5, 13), (11, 12), (12, 12), (4, 18), (5, 18)):
        px(img, gx, gy, fw[5])

    # Front lip highlight of bench top
    hline(img, 2, 17, 20, fw[5])
    hline(img, 18, 25, 20, fw[4])
    hline(img, 26, 28, 20, fw[3])

    # Bench front vertical apron face
    hline(img, 2, 18, 21, fw[3])
    hline(img, 19, 28, 21, fw[2])
    hline(img, 2, 16, 22, fw[2])
    hline(img, 17, 28, 22, fw[1])
    hline(img, 2, 5, 23, fw[2])
    hline(img, 6, 28, 23, fw[1])

    # Carpenter joinery pegs on front apron
    px(img, 4, 22, fw[0])
    px(img, 5, 22, fw[4])
    px(img, 24, 22, fw[0])
    px(img, 25, 22, fw[3])

    # 4. Half-walnut shell seat mounted on right side of bench (x=16..30, y=5..18)
    px(img, 18, 18, fw[2])
    hline(img, 26, 27, 18, fw[1])
    px(img, 18, 19, fw[2])
    hline(img, 19, 26, 19, fw[1])
    px(img, 27, 19, fw[2])

    walnut_cmap = {str(i): cha[i] for i in range(8)}
    walnut_rows = [
        "....000000.....",
        "..0077776600...",
        ".077111223660..",
        "07112223344660.",
        "062233544456760",
        "052334554456770",
        "07333444555660.",
        ".077445555660..",
        ".057777766630..",
        ".045255244230..",
        ".044324413320..",
        "..0433233210...",
        "..032122110....",
        "...0000000.....",
    ]
    stamp_grid(img, 16, 5, walnut_rows, walnut_cmap)

    # 5. Carved wooden shoe last resting on back-left of bench (x=2..10, y=5..12)
    hline(img, 6, 7, 12, fw[2])
    hline(img, 3, 5, 13, fw[2])
    hline(img, 8, 9, 13, fw[2])

    last_cmap = {str(i): cr[i] for i in range(7)}
    last_cmap["P"] = st[2]
    last_rows = [
        ".....000.",
        "....06P40",
        "....06530",
        "..0065430",
        "006654320",
        "065432310",
        "032200210",
        ".000..00.",
    ]
    stamp_grid(img, 2, 5, last_rows, last_cmap)

    # 6. Small cobbler's hammer resting on front-left of bench beside seat (x=4..14, y=13..19)
    hline(img, 5, 10, 18, fw[2])
    px(img, 14, 19, fw[2])

    hammer_cmap = {
        "0": st[0],
        "1": st[1],
        "2": st[2],
        "3": st[3],
        "4": st[4],
        "5": st[5],
        "6": st[6],
        "h": dw[0],
        "L": dw[5],
        "M": dw[4],
    }
    hammer_rows = [
        "......0000.",
        "......06530",
        ".hhhhhh0530",
        "hLLMMMM5420",
        ".hhhhhh0420",
        ".......0520",
        "........00.",
    ]
    stamp_grid(img, 4, 13, hammer_rows, hammer_cmap)

    return img


def draw_leaf_cradle_balance():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    w = RAMPS["wood"]
    st = RAMPS["steel"]
    sw = RAMPS["straw"]
    gr = RAMPS["green"]
    asp = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under the central wooden base
    hline(img, 15, 32, 28, asp[1])
    hline(img, 14, 33, 29, asp[1])
    hline(img, 15, 32, 30, asp[1])

    hline(img, 16, 31, 28, asp[0])
    hline(img, 15, 32, 29, asp[0])
    hline(img, 16, 19, 30, asp[0])
    hline(img, 28, 31, 30, asp[0])

    # 2. Wooden scale base in 3/4 top-down view (x=15..32, y=22..29)
    hline(img, 16, 31, 22, w[0])
    vline(img, 15, 23, 28, w[0])
    vline(img, 32, 23, 28, w[0])

    # Top plane of base
    hline(img, 16, 20, 23, w[6])
    hline(img, 27, 31, 23, w[5])
    hline(img, 16, 19, 24, w[5])
    hline(img, 28, 31, 24, w[4])
    hline(img, 16, 22, 25, w[6])
    hline(img, 23, 28, 25, w[5])
    hline(img, 29, 31, 25, w[4])

    # Front face of base with carved foot arch
    hline(img, 16, 23, 26, w[4])
    hline(img, 24, 31, 26, w[3])

    hline(img, 16, 20, 27, w[3])
    hline(img, 21, 26, 27, w[0])
    hline(img, 27, 30, 27, w[2])
    px(img, 31, 27, w[1])

    hline(img, 16, 19, 28, w[2])
    px(img, 20, 28, w[0])
    px(img, 27, 28, w[0])
    hline(img, 28, 31, 28, w[1])

    hline(img, 15, 20, 29, w[0])
    hline(img, 27, 32, 29, w[0])

    # Stepped wooden plinth collar anchoring the post to the base
    px(img, 20, 21, w[0])
    px(img, 27, 21, w[0])
    px(img, 20, 22, w[0])
    px(img, 21, 22, w[6])
    px(img, 26, 22, w[4])
    px(img, 27, 22, w[0])
    px(img, 20, 23, w[0])
    hline(img, 21, 23, 23, w[4])
    hline(img, 24, 26, 23, w[3])
    px(img, 27, 23, w[0])
    hline(img, 20, 23, 24, w[3])
    hline(img, 24, 27, 24, w[2])
    px(img, 28, 24, w[3])

    # 3. Straight vertical wooden post (x=21..26, y=1..22)
    hline(img, 22, 25, 1, w[0])
    px(img, 21, 2, w[0])
    px(img, 22, 2, w[6])
    px(img, 23, 2, w[5])
    px(img, 24, 2, w[4])
    px(img, 25, 2, w[2])
    px(img, 26, 2, w[0])

    px(img, 21, 3, w[0])
    px(img, 22, 3, w[5])
    px(img, 23, 3, w[4])
    px(img, 24, 3, w[3])
    px(img, 25, 3, w[1])
    px(img, 26, 3, w[0])

    for y in range(9, 23):
        px(img, 21, y, w[0])
        px(img, 22, y, w[6])
        px(img, 23, y, w[5])
        px(img, 24, y, w[4])
        px(img, 25, y, w[1] if y <= 10 else w[2])
        px(img, 26, y, w[0])

    vline(img, 23, 14, 16, w[4])
    vline(img, 24, 18, 20, w[3])

    # 4. Horizontal wooden beam on top (x=6..41, y=4..8)
    hline(img, 7, 40, 4, w[0])
    vline(img, 6, 5, 7, w[0])
    vline(img, 41, 5, 7, w[0])
    hline(img, 7, 40, 8, w[0])

    # Beam top plane (y=5..6) & front face (y=7)
    hline(img, 7, 20, 5, w[6])
    px(img, 13, 5, w[5])
    px(img, 14, 5, w[5])
    hline(img, 27, 40, 5, w[5])
    px(img, 28, 5, w[6])
    px(img, 29, 5, w[6])

    hline(img, 7, 20, 6, w[5])
    hline(img, 27, 40, 6, w[4])

    hline(img, 7, 20, 7, w[3])
    hline(img, 27, 35, 7, w[3])
    hline(img, 36, 40, 7, w[2])

    # Steel end ferrules on beam tips (x=8..10 and x=37..39)
    for bx in (8, 37):
        hline(img, bx, bx + 2, 4, st[0])
        px(img, bx, 5, st[6])
        px(img, bx + 1, 5, st[5])
        px(img, bx + 2, 5, st[4])
        px(img, bx, 6, st[5])
        px(img, bx + 1, 6, st[4])
        px(img, bx + 2, 6, st[3])
        px(img, bx, 7, st[3])
        px(img, bx + 1, 7, st[2])
        px(img, bx + 2, 7, st[1])
        px(img, bx, 8, st[0])
        px(img, bx + 1, 8, st[4])
        px(img, bx + 2, 8, st[0])

    # Central steel pivot bracket & vertical pointer needle (x=21..26, y=4..10)
    hline(img, 21, 26, 4, st[0])
    px(img, 21, 5, st[0])
    px(img, 22, 5, st[5])
    px(img, 23, 5, st[6])
    px(img, 24, 5, st[5])
    px(img, 25, 5, st[3])
    px(img, 26, 5, st[0])

    px(img, 21, 6, st[0])
    px(img, 22, 6, st[4])
    px(img, 23, 6, st[5])
    px(img, 24, 6, st[3])
    px(img, 25, 6, st[2])
    px(img, 26, 6, st[0])

    px(img, 21, 7, st[0])
    px(img, 22, 7, st[3])
    px(img, 23, 7, st[1])
    px(img, 24, 7, st[1])
    px(img, 25, 7, st[2])
    px(img, 26, 7, st[0])

    px(img, 21, 8, st[0])
    px(img, 22, 8, st[0])
    px(img, 23, 8, st[5])
    px(img, 24, 8, st[3])
    px(img, 25, 8, st[0])
    px(img, 26, 8, st[0])

    px(img, 23, 9, st[6])
    px(img, 24, 9, st[2])
    px(img, 23, 10, st[5])
    px(img, 24, 10, st[0])

    # 5. Two pale green leaf-shaped pans (left x=1..17, right x=30..46, y=18..25)
    leaf_cmap = {str(i): gr[i] for i in range(6)}
    left_leaf_rows = [
        "....0000000000...",
        ".00433334444540..",
        "0544353445445540.",
        ".0555555555554310",
        "..04445444544300.",
        "..0355555554420..",
        "...03322221110...",
        "....000000000....",
    ]
    right_leaf_rows = [
        "...0000000000....",
        "..04333344445400.",
        ".0433454445445550",
        "0134555555555550.",
        ".00344544454440..",
        "..0355555554420..",
        "...03322221110...",
        "....000000000....",
    ]
    stamp_grid(img, 1, 18, left_leaf_rows, leaf_cmap)
    stamp_grid(img, 30, 18, right_leaf_rows, leaf_cmap)

    # 6. Thin taut suspension cords from each end of the beam to each leaf pan
    left_outer_cord = [
        (8, 9, sw[1]), (8, 10, sw[3]),
        (7, 11, sw[3]), (7, 12, sw[2]),
        (6, 13, sw[3]), (6, 14, sw[2]),
        (5, 15, sw[3]), (5, 16, sw[2]),
        (4, 17, sw[3]), (4, 18, sw[1]),
        (3, 19, sw[0]),
    ]
    left_inner_cord = [
        (10, 9, sw[1]), (10, 10, sw[2]),
        (11, 11, sw[3]), (11, 12, sw[2]),
        (12, 13, sw[2]), (12, 14, sw[1]),
        (13, 15, sw[2]), (13, 16, sw[1]),
        (14, 17, sw[2]), (14, 18, sw[1]),
        (15, 19, sw[0]),
    ]
    right_inner_cord = [
        (37, 9, sw[1]), (37, 10, sw[3]),
        (36, 11, sw[3]), (36, 12, sw[2]),
        (35, 13, sw[3]), (35, 14, sw[2]),
        (34, 15, sw[3]), (34, 16, sw[2]),
        (33, 17, sw[3]), (33, 18, sw[1]),
        (32, 19, sw[0]),
    ]
    right_outer_cord = [
        (39, 9, sw[1]), (39, 10, sw[2]),
        (40, 11, sw[3]), (40, 12, sw[2]),
        (41, 13, sw[2]), (41, 14, sw[1]),
        (42, 15, sw[2]), (42, 16, sw[1]),
        (43, 17, sw[2]), (43, 18, sw[1]),
        (44, 19, sw[0]),
    ]
    for cord in (left_outer_cord, left_inner_cord, right_inner_cord, right_outer_cord):
        for cx, cy, col in cord:
            px(img, cx, cy, col)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-walnut-cobblers-chair", (32, 32), draw_walnut_cobblers_chair()),
        ("fa-leaf-cradle-balance", (48, 32), draw_leaf_cradle_balance()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()