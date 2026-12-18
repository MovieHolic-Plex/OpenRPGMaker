import os
import random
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        set_px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        set_px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"{sprite_id}: color {(r, g, b)} not in locked palette at pixel index {idx}")


def draw_delvers_kneeling_sled():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    CEDAR = RAMPS["cedar"]
    CREAM = RAMPS["cream"]
    BRICK = RAMPS["brick"]
    STEEL = RAMPS["steel"]
    DARKWOOD = RAMPS["darkwood"]
    STRAW = RAMPS["straw"]
    KURO = RAMPS["kuro"]
    INK = RAMPS["ink"]

    # 1. Ground contact shadow and under-sled clearance shadow
    hline(img, 4, 25, 15, KURO[0])
    set_px(img, 3, 15, INK[1])
    hline(img, 26, 27, 15, INK[1])
    hline(img, 7, 12, 12, KURO[0])
    hline(img, 16, 21, 12, KURO[0])

    # 2. Far pale runner (rear heel & upturned front scroll showing beyond oak deck)
    set_px(img, 1, 4, CREAM[0])
    set_px(img, 2, 4, CREAM[0])
    set_px(img, 1, 5, CREAM[0])
    set_px(img, 2, 5, CREAM[3])
    set_px(img, 1, 6, CREAM[0])

    set_px(img, 27, 1, CREAM[0])
    set_px(img, 28, 1, CREAM[0])
    set_px(img, 26, 2, CREAM[0])
    set_px(img, 27, 2, CREAM[5])
    set_px(img, 28, 2, CREAM[3])
    set_px(img, 29, 2, CREAM[0])
    set_px(img, 24, 3, CREAM[0])
    set_px(img, 25, 3, CREAM[0])
    set_px(img, 26, 3, CREAM[5])
    set_px(img, 27, 3, CREAM[3])
    set_px(img, 28, 3, CREAM[0])
    set_px(img, 24, 4, CREAM[4])
    set_px(img, 25, 4, CREAM[4])
    set_px(img, 26, 4, CREAM[2])
    set_px(img, 27, 4, CREAM[0])
    set_px(img, 25, 5, CREAM[2])

    # Front cross-dowel linking far and near upturned runners
    set_px(img, 26, 5, CEDAR[0])
    set_px(img, 27, 5, CEDAR[4])
    set_px(img, 28, 5, CEDAR[0])
    set_px(img, 27, 6, CEDAR[0])
    set_px(img, 28, 6, CEDAR[3])

    # 3. Oak sled deck in 3/4 top-down perspective (top plane y=4..9, apron y=10..11)
    hline(img, 2, 23, 3, CEDAR[0])
    vline(img, 2, 4, 10, CEDAR[0])
    set_px(img, 24, 4, CEDAR[0])
    set_px(img, 24, 5, CEDAR[0])
    vline(img, 25, 6, 11, CEDAR[0])
    hline(img, 3, 25, 11, CEDAR[0])

    # Oak plank top plane
    hline(img, 3, 20, 4, CEDAR[5])
    hline(img, 14, 17, 4, CEDAR[6])
    hline(img, 21, 23, 4, CEDAR[4])

    hline(img, 3, 20, 5, CEDAR[4])
    hline(img, 21, 23, 5, CEDAR[3])
    set_px(img, 16, 5, CEDAR[2])
    set_px(img, 20, 5, CEDAR[2])

    hline(img, 3, 23, 6, CEDAR[4])
    hline(img, 14, 16, 6, CEDAR[2])
    hline(img, 19, 22, 6, CEDAR[2])
    set_px(img, 24, 6, CEDAR[2])

    hline(img, 3, 18, 7, CEDAR[5])
    hline(img, 19, 23, 7, CEDAR[4])
    set_px(img, 24, 7, CEDAR[2])

    hline(img, 3, 19, 8, CEDAR[4])
    hline(img, 20, 23, 8, CEDAR[3])
    set_px(img, 15, 8, CEDAR[2])
    set_px(img, 16, 8, CEDAR[2])
    set_px(img, 24, 8, CEDAR[2])

    hline(img, 3, 21, 9, CEDAR[4])
    hline(img, 15, 19, 9, CEDAR[5])
    hline(img, 22, 23, 9, CEDAR[3])
    set_px(img, 24, 9, CEDAR[1])

    # Front/side thickness apron of oak deck
    hline(img, 3, 24, 10, CEDAR[2])
    hline(img, 5, 13, 10, CEDAR[1])
    set_px(img, 16, 10, CEDAR[1])
    set_px(img, 21, 10, CEDAR[1])
    set_px(img, 24, 10, CEDAR[1])

    # 4. Skid struts & near pale upturned runner
    for sx in (4, 13, 22):
        set_px(img, sx, 12, CEDAR[0])
        set_px(img, sx + 1, 12, CEDAR[2])
        set_px(img, sx + 2, 12, CEDAR[0])

    # Near runner rear heel
    set_px(img, 2, 11, CREAM[0])
    set_px(img, 1, 12, CREAM[0])
    set_px(img, 2, 12, CREAM[5])
    set_px(img, 3, 12, CREAM[0])
    set_px(img, 1, 13, CREAM[0])
    set_px(img, 2, 13, CREAM[4])
    set_px(img, 3, 13, CREAM[5])
    set_px(img, 2, 14, CREAM[0])
    set_px(img, 3, 14, CREAM[0])

    # Near runner bottom rail
    hline(img, 4, 16, 13, CREAM[5])
    hline(img, 7, 11, 13, CREAM[6])
    hline(img, 17, 24, 13, CREAM[4])
    for sx in (5, 14, 23):
        set_px(img, sx, 13, CREAM[3])
    hline(img, 4, 26, 14, CREAM[0])

    # Near runner front upturned curve projecting beyond sled front
    set_px(img, 25, 13, CREAM[4])
    set_px(img, 26, 13, CREAM[3])
    set_px(img, 27, 13, CREAM[0])

    set_px(img, 25, 12, CREAM[0])
    set_px(img, 26, 12, CREAM[5])
    set_px(img, 27, 12, CREAM[3])
    set_px(img, 28, 12, CREAM[0])

    set_px(img, 26, 11, CREAM[0])
    set_px(img, 27, 11, CREAM[5])
    set_px(img, 28, 11, CREAM[3])
    set_px(img, 29, 11, CREAM[0])

    set_px(img, 27, 10, CREAM[0])
    set_px(img, 28, 10, CREAM[5])
    set_px(img, 29, 10, CREAM[3])
    set_px(img, 30, 10, CREAM[0])

    set_px(img, 28, 9, CREAM[0])
    set_px(img, 29, 9, CREAM[5])
    set_px(img, 30, 9, CREAM[2])
    set_px(img, 31, 9, CREAM[0])

    set_px(img, 28, 8, CREAM[0])
    set_px(img, 29, 8, CREAM[6])
    set_px(img, 30, 8, CREAM[3])
    set_px(img, 31, 8, CREAM[0])

    set_px(img, 28, 7, CREAM[0])
    set_px(img, 29, 7, CREAM[6])
    set_px(img, 30, 7, CREAM[0])
    set_px(img, 29, 6, CREAM[0])

    # 5. Two thick padded leather knee cups side-by-side on deck
    vline(img, 14, 4, 5, CEDAR[2])
    vline(img, 15, 7, 9, CEDAR[2])

    # Far (upper) knee cup (x=3..13, y=1..5)
    hline(img, 4, 12, 1, BRICK[0])
    set_px(img, 3, 2, BRICK[0])
    set_px(img, 4, 2, BRICK[5])
    hline(img, 5, 9, 2, BRICK[6])
    hline(img, 10, 11, 2, BRICK[5])
    set_px(img, 12, 2, BRICK[4])
    set_px(img, 13, 2, BRICK[0])

    set_px(img, 3, 3, BRICK[0])
    set_px(img, 4, 3, BRICK[5])
    hline(img, 5, 7, 3, BRICK[1])
    hline(img, 8, 10, 3, BRICK[2])
    hline(img, 11, 12, 3, BRICK[5])
    set_px(img, 13, 3, BRICK[0])

    set_px(img, 3, 4, BRICK[0])
    set_px(img, 4, 4, BRICK[4])
    hline(img, 5, 6, 4, BRICK[2])
    hline(img, 7, 10, 4, BRICK[3])
    set_px(img, 11, 4, BRICK[4])
    set_px(img, 12, 4, BRICK[3])
    set_px(img, 13, 4, BRICK[0])
    hline(img, 4, 12, 5, BRICK[0])

    # Near (lower) knee cup (x=4..14, y=5..10)
    hline(img, 5, 13, 5, BRICK[0])
    set_px(img, 4, 6, BRICK[0])
    set_px(img, 5, 6, BRICK[5])
    hline(img, 6, 10, 6, BRICK[6])
    hline(img, 11, 12, 6, BRICK[5])
    set_px(img, 13, 6, BRICK[4])
    set_px(img, 14, 6, BRICK[0])

    set_px(img, 4, 7, BRICK[0])
    set_px(img, 5, 7, BRICK[5])
    hline(img, 6, 8, 7, BRICK[1])
    hline(img, 9, 11, 7, BRICK[2])
    hline(img, 12, 13, 7, BRICK[5])
    set_px(img, 14, 7, BRICK[0])

    set_px(img, 4, 8, BRICK[0])
    set_px(img, 5, 8, BRICK[4])
    hline(img, 6, 7, 8, BRICK[2])
    hline(img, 8, 11, 8, BRICK[3])
    set_px(img, 12, 8, BRICK[4])
    set_px(img, 13, 8, BRICK[3])
    set_px(img, 14, 8, BRICK[0])

    set_px(img, 4, 9, BRICK[0])
    hline(img, 5, 8, 9, BRICK[4])
    hline(img, 9, 12, 9, BRICK[3])
    set_px(img, 13, 9, BRICK[2])
    set_px(img, 14, 9, BRICK[0])
    hline(img, 5, 13, 10, BRICK[0])

    # 6. Miner's pickaxe tied on top of front deck
    hline(img, 16, 20, 7, CEDAR[2])

    # Wooden pickaxe shaft
    set_px(img, 15, 5, DARKWOOD[3])
    set_px(img, 15, 6, DARKWOOD[0])
    hline(img, 16, 20, 5, DARKWOOD[5])
    hline(img, 16, 20, 6, DARKWOOD[2])
    set_px(img, 23, 5, DARKWOOD[4])
    set_px(img, 24, 5, DARKWOOD[0])
    set_px(img, 23, 6, DARKWOOD[0])

    # Curved steel pickaxe head
    set_px(img, 20, 0, STEEL[0])
    set_px(img, 19, 1, STEEL[0])
    set_px(img, 20, 1, STEEL[6])
    set_px(img, 21, 1, STEEL[0])

    set_px(img, 19, 2, STEEL[0])
    set_px(img, 20, 2, STEEL[6])
    set_px(img, 21, 2, STEEL[4])
    set_px(img, 22, 2, STEEL[0])

    set_px(img, 20, 3, STEEL[0])
    set_px(img, 21, 3, STEEL[5])
    set_px(img, 22, 3, STEEL[3])
    set_px(img, 23, 3, STEEL[0])

    set_px(img, 21, 4, STEEL[0])
    set_px(img, 22, 4, STEEL[6])
    set_px(img, 23, 4, STEEL[0])

    set_px(img, 21, 5, STEEL[5])
    set_px(img, 22, 5, STEEL[6])
    set_px(img, 21, 6, STEEL[3])
    set_px(img, 22, 6, STEEL[4])

    set_px(img, 20, 7, STEEL[0])
    set_px(img, 21, 7, STEEL[5])
    set_px(img, 22, 7, STEEL[3])
    set_px(img, 23, 7, STEEL[0])

    set_px(img, 20, 8, STEEL[0])
    set_px(img, 21, 8, STEEL[5])
    set_px(img, 22, 8, STEEL[2])
    set_px(img, 23, 8, STEEL[0])

    set_px(img, 19, 9, STEEL[0])
    set_px(img, 20, 9, STEEL[5])
    set_px(img, 21, 9, STEEL[3])
    set_px(img, 22, 9, STEEL[0])

    set_px(img, 19, 10, STEEL[0])
    set_px(img, 20, 10, STEEL[4])
    set_px(img, 21, 10, STEEL[0])
    set_px(img, 20, 11, STEEL[0])

    # Straw rope lashing
    set_px(img, 17, 3, STRAW[0])
    set_px(img, 18, 3, STRAW[0])
    set_px(img, 17, 4, STRAW[5])
    set_px(img, 18, 4, STRAW[2])
    set_px(img, 17, 5, STRAW[5])
    set_px(img, 18, 5, STRAW[4])
    set_px(img, 17, 6, STRAW[4])
    set_px(img, 18, 6, STRAW[2])
    set_px(img, 17, 7, STRAW[5])
    set_px(img, 18, 7, STRAW[2])
    set_px(img, 17, 8, STRAW[4])
    set_px(img, 18, 8, STRAW[2])
    set_px(img, 17, 9, STRAW[4])
    set_px(img, 18, 9, STRAW[0])
    set_px(img, 17, 10, STRAW[2])
    set_px(img, 18, 10, STRAW[0])

    return img


def draw_basalt_boot_bath():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    IBUSHI = RAMPS["ibushi"]
    KURO = RAMPS["kuro"]
    GLASS = RAMPS["glass"]
    MOSS = RAMPS["moss"]

    # 1. Build stone boot-tub body mask row by row (L-shaped boot tub standing heel-down,
    # wide open water basin top y=2..13, projecting chipped square toe x=18..29, y=14..29)
    row_spans = {
        2: [(6, 11), (13, 16)],  # chipped notch at x=12 on back rim
        3: [(4, 18)],
        4: [(3, 19)],
        5: [(2, 20)],
        6: [(2, 20)],
        7: [(2, 20)],
        8: [(2, 20)],
        9: [(2, 20)],
        10: [(2, 20)],
        11: [(3, 20)],
        12: [(3, 20)],
        13: [(3, 22)],
        14: [(4, 25)],
        15: [(4, 26)],  # chipped square-toe upper-front corner cutout at x=27..29
        16: [(4, 26)],
        17: [(4, 28)],
        18: [(4, 29)],
        19: [(4, 29)],
        20: [(4, 29)],
        21: [(3, 29)],  # heel counter flare on left
        22: [(3, 28)],  # second small stone chip notch on square front toe edge at x=29
        23: [(3, 29)],
        24: [(3, 29)],
        25: [(3, 29)],
        26: [(3, 12), (13, 16), (17, 29)],  # heel block + arch ceiling + forefoot sole
        27: [(3, 12), (17, 29)],            # open arch undercut at x=13..16
        28: [(4, 12), (17, 29)],
        29: [(24, 28)],                     # 3/4 projecting front square-toe sole drop
    }

    body_mask = set()
    for y, spans in row_spans.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                body_mask.add((x, y))
                set_px(img, x, y, IBUSHI[2])

    # 2. Shade interior 3D planes (light from top-left, darker right/bottom)
    # A. Wide open basalt tub rim top plane (y=3..12)
    hline(img, 4, 17, 3, IBUSHI[5])
    hline(img, 5, 10, 3, IBUSHI[6])
    hline(img, 13, 14, 3, IBUSHI[6])

    hline(img, 4, 18, 4, IBUSHI[5])
    for y in range(5, 11):
        set_px(img, 3, y, IBUSHI[6] if y <= 8 else IBUSHI[5])
        set_px(img, 4, y, IBUSHI[5] if y <= 9 else IBUSHI[4])
        set_px(img, 18, y, IBUSHI[4])
        set_px(img, 19, y, IBUSHI[3])

    hline(img, 4, 19, 11, IBUSHI[4])
    hline(img, 7, 15, 11, IBUSHI[5])
    hline(img, 4, 19, 12, IBUSHI[3])

    # Recessed wet inner basalt wall inside open cuff (y=4..8)
    hline(img, 6, 13, 4, IBUSHI[1])
    hline(img, 14, 16, 4, IBUSHI[2])
    hline(img, 5, 11, 5, KURO[1])
    hline(img, 12, 17, 5, IBUSHI[1])
    set_px(img, 10, 5, KURO[0])
    vline(img, 5, 6, 8, KURO[1])

    # B. Sparkling bath water filling the open boot cuff (x=5..17, y=6..10)
    hline(img, 6, 9, 6, GLASS[2])
    hline(img, 10, 14, 6, GLASS[3])
    hline(img, 15, 16, 6, GLASS[4])

    hline(img, 6, 8, 7, GLASS[3])
    hline(img, 9, 17, 7, GLASS[4])
    set_px(img, 9, 7, GLASS[5])
    hline(img, 10, 12, 7, GLASS[6])
    set_px(img, 13, 7, GLASS[5])

    hline(img, 5, 6, 8, GLASS[3])
    hline(img, 7, 17, 8, GLASS[4])
    hline(img, 7, 8, 8, GLASS[5])
    hline(img, 14, 15, 8, GLASS[6])
    set_px(img, 16, 8, GLASS[5])

    hline(img, 5, 12, 9, GLASS[4])
    hline(img, 13, 17, 9, GLASS[5])
    hline(img, 8, 9, 9, GLASS[6])
    set_px(img, 10, 9, GLASS[5])

    hline(img, 6, 16, 10, GLASS[5])
    set_px(img, 6, 10, GLASS[4])
    set_px(img, 16, 10, GLASS[4])

    # Overhanging chiseled stone collar & shadow line (y=13..14)
    hline(img, 4, 9, 13, IBUSHI[4])
    hline(img, 10, 14, 13, IBUSHI[3])
    hline(img, 15, 18, 13, IBUSHI[2])
    hline(img, 5, 17, 14, IBUSHI[1])
    set_px(img, 11, 14, IBUSHI[0])

    # C. Boot shaft, carved heel counter, and basalt cracks (y=15..24)
    for y in range(15, 25):
        lx = 5 if y <= 20 else 4
        set_px(img, lx, y, IBUSHI[5] if y in (15, 16, 21, 22) else IBUSHI[4])
        hline(img, lx + 1, 10, y, IBUSHI[3])
        hline(img, 11, 15, y, IBUSHI[2])
        hline(img, 16, 17, y, IBUSHI[1] if y <= 19 else IBUSHI[2])

    # Carved stone heel-counter seam and upper bevel
    hline(img, 5, 8, 20, IBUSHI[1])
    hline(img, 9, 10, 21, IBUSHI[1])
    set_px(img, 11, 22, IBUSHI[1])
    vline(img, 12, 23, 24, IBUSHI[1])

    hline(img, 5, 8, 21, IBUSHI[4])
    hline(img, 9, 10, 22, IBUSHI[3])
    set_px(img, 11, 23, IBUSHI[3])

    # Weathered vertical stone crack on shaft
    set_px(img, 8, 15, IBUSHI[1])
    set_px(img, 8, 16, IBUSHI[1])
    set_px(img, 9, 17, IBUSHI[1])
    set_px(img, 9, 18, IBUSHI[1])
    set_px(img, 9, 15, IBUSHI[4])
    set_px(img, 9, 16, IBUSHI[4])
    set_px(img, 10, 17, IBUSHI[3])

    # D. Sloping instep with carved boot-ribs & projecting chipped square toe
    hline(img, 18, 21, 13, IBUSHI[4])
    hline(img, 19, 24, 14, IBUSHI[4])

    # Two chiseled instep ridges
    set_px(img, 18, 13, IBUSHI[5])
    set_px(img, 19, 13, IBUSHI[5])
    set_px(img, 17, 14, IBUSHI[4])
    set_px(img, 18, 14, IBUSHI[1])
    set_px(img, 19, 14, IBUSHI[1])

    set_px(img, 20, 15, IBUSHI[5])
    set_px(img, 21, 15, IBUSHI[5])
    set_px(img, 19, 16, IBUSHI[4])
    set_px(img, 20, 16, IBUSHI[1])
    set_px(img, 21, 16, IBUSHI[1])

    # Flat rectangular top plane of the projecting square toe (y=15..19, x=21..27)
    rect(img, 21, 15, 25, 18, IBUSHI[4])
    rect(img, 22, 15, 24, 17, IBUSHI[5])
    hline(img, 19, 24, 19, IBUSHI[4])
    hline(img, 20, 23, 19, IBUSHI[5])

    # Prominent chipped upper-front corner facets on the square toe
    set_px(img, 25, 15, IBUSHI[6])
    set_px(img, 25, 16, IBUSHI[6])
    set_px(img, 24, 16, IBUSHI[1])
    set_px(img, 26, 17, IBUSHI[6])
    set_px(img, 27, 17, IBUSHI[5])
    set_px(img, 25, 17, IBUSHI[1])
    set_px(img, 26, 18, IBUSHI[1])
    set_px(img, 27, 18, IBUSHI[5])
    set_px(img, 28, 18, IBUSHI[5])

    # Near side wall of square toe vs. darker flat squared front face (3/4 depth)
    rect(img, 18, 20, 23, 22, IBUSHI[3])
    rect(img, 18, 23, 23, 24, IBUSHI[2])
    vline(img, 24, 19, 24, IBUSHI[4])  # 3D front-near vertical corner highlight
    rect(img, 25, 19, 26, 23, IBUSHI[2])
    rect(img, 27, 19, 28, 23, IBUSHI[1])

    # Second small chip facet on the squared front toe edge (y=22)
    set_px(img, 27, 22, IBUSHI[5])
    set_px(img, 26, 22, IBUSHI[4])
    set_px(img, 27, 23, KURO[1])

    # E. Carved stone welt, heel block, arch undercut, and forefoot sole (y=24..28)
    hline(img, 4, 12, 24, IBUSHI[1])
    hline(img, 17, 24, 24, IBUSHI[1])
    hline(img, 25, 28, 24, KURO[1])

    hline(img, 4, 8, 25, IBUSHI[4])
    hline(img, 9, 11, 25, IBUSHI[3])
    set_px(img, 12, 25, IBUSHI[2])
    hline(img, 13, 14, 25, IBUSHI[2])
    hline(img, 15, 16, 25, IBUSHI[1])
    hline(img, 17, 22, 25, IBUSHI[3])
    hline(img, 23, 24, 25, IBUSHI[4])
    hline(img, 25, 28, 25, IBUSHI[2])

    # Heel block side & subtle damp bathhouse moss specks
    hline(img, 4, 6, 26, IBUSHI[3])
    hline(img, 7, 11, 26, IBUSHI[2])
    hline(img, 4, 6, 27, IBUSHI[2])
    hline(img, 7, 11, 27, IBUSHI[1])
    set_px(img, 5, 26, MOSS[3])
    set_px(img, 6, 26, MOSS[2])
    set_px(img, 6, 27, MOSS[1])
    set_px(img, 7, 27, MOSS[2])

    # Forefoot & square-toe sole side and front faces
    hline(img, 18, 23, 26, IBUSHI[3])
    set_px(img, 24, 26, IBUSHI[4])
    hline(img, 25, 28, 26, IBUSHI[2])

    hline(img, 18, 23, 27, IBUSHI[2])
    set_px(img, 24, 27, IBUSHI[3])
    hline(img, 25, 28, 27, IBUSHI[1])

    set_px(img, 24, 28, IBUSHI[2])
    hline(img, 25, 28, 28, IBUSHI[1])

    # 3. Apply clean 1px material-matched outer contour (IBUSHI[0]) around stone body mask
    for (x, y) in body_mask:
        if (
            (x - 1, y) not in body_mask
            or (x + 1, y) not in body_mask
            or (x, y - 1) not in body_mask
            or (x, y + 1) not in body_mask
        ):
            set_px(img, x, y, IBUSHI[0])

    # 4. Soft opaque contact shadow on transparent ground pixels under heel, arch, and sole
    shadow_core = [
        (4, 29), (5, 29), (6, 29), (7, 29), (8, 29), (9, 29), (10, 29), (11, 29), (12, 29),
        (13, 27), (14, 27), (15, 27), (16, 27),
        (13, 28), (14, 28), (15, 28), (16, 28),
        (17, 29), (18, 29), (19, 29), (20, 29), (21, 29), (22, 29), (23, 29),
        (24, 30), (25, 30), (26, 30), (27, 30), (28, 30),
    ]
    shadow_soft = [
        (3, 28), (3, 29), (13, 29), (14, 29), (15, 29), (16, 29),
        (23, 30), (29, 29), (29, 30), (30, 29),
    ]
    for sx, sy in shadow_core:
        if (sx, sy) not in body_mask:
            set_px(img, sx, sy, KURO[0])
    for sx, sy in shadow_soft:
        if (sx, sy) not in body_mask and img.getpixel((sx, sy))[3] == 0:
            set_px(img, sx, sy, KURO[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-delvers-kneeling-sled", (32, 16), draw_delvers_kneeling_sled()),
        ("fa-basalt-boot-bath", (32, 32), draw_basalt_boot_bath()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()