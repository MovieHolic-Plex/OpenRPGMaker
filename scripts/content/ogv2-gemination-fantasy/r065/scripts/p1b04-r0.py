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


def C(ramp, idx):
    return PAL[ramp][idx]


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


def fill_rect(img, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, col)


def build_dungeon_supply_pannier():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow (offset slightly down-right)
    hline(img, 5, 28, 29, C("kuro", 0))
    hline(img, 7, 27, 30, C("asphalt", 0))
    px(img, 29, 28, C("asphalt", 0))
    px(img, 28, 27, C("kuro", 0))

    # 2. Flat iron base (3/4 top-down forged iron plate + front slab edge)
    hline(img, 5, 26, 21, C("steel", 0))
    hline(img, 4, 27, 22, C("steel", 0))
    hline(img, 5, 15, 22, C("steel", 4))
    hline(img, 16, 26, 22, C("steel", 3))

    for y in range(23, 26):
        px(img, 3, y, C("steel", 0))
        px(img, 4, y, C("steel", 5))
        hline(img, 5, 15, y, C("steel", 4))
        hline(img, 16, 24, y, C("steel", 3))
        hline(img, 25, 27, y, C("steel", 2))
        px(img, 28, y, C("steel", 0))

    # Pack cast shadow onto right side of iron base
    fill_rect(img, 25, 23, 26, 25, C("steel", 1))

    # Iron base top corner rivets
    px(img, 5, 22, C("steel", 5))
    px(img, 26, 22, C("steel", 4))
    px(img, 5, 24, C("steel", 6))
    px(img, 5, 25, C("steel", 2))
    px(img, 26, 24, C("steel", 5))
    px(img, 26, 25, C("steel", 1))

    # Front thickness bevel and vertical iron edge of the flat base
    px(img, 3, 26, C("steel", 0))
    hline(img, 4, 13, 26, C("steel", 5))
    hline(img, 14, 21, 26, C("steel", 4))
    hline(img, 22, 27, 26, C("steel", 3))
    px(img, 28, 26, C("steel", 0))

    px(img, 4, 27, C("steel", 0))
    hline(img, 5, 12, 27, C("steel", 3))
    hline(img, 13, 20, 27, C("steel", 2))
    hline(img, 21, 26, 27, C("steel", 1))
    px(img, 27, 27, C("steel", 0))

    hline(img, 5, 26, 28, C("steel", 0))

    # 3. Rigid leather pack body standing on the iron base
    # Open mouth interior cavity
    hline(img, 7, 24, 7, C("cha", 0))
    fill_rect(img, 7, 8, 24, 10, C("wood", 0))

    # Left and right rigid leather walls of open top collar
    for y in range(8, 12):
        px(img, 6, y, C("cha", 0))
        px(img, 7, y, C("cha", 6 if y <= 9 else 5))
        px(img, 24, y, C("cha", 4 if y <= 9 else 3))
        px(img, 25, y, C("cha", 0))

    # Lower rigid leather pack box (x: 6..25, y: 11..24)
    for y in range(11, 25):
        px(img, 6, y, C("cha", 0))
        # Left receding side panel
        px(img, 7, y, C("cha", 5 if y < 19 else 4))
        # Left stitched corner welt
        px(img, 8, y, C("cha", 6 if y < 18 else 5))
        # Front leather body left & right halves
        hline(img, 9, 15, y, C("cha", 4 if y < 19 else 3))
        hline(img, 16, 22, y, C("cha", 3 if y < 19 else 2))
        # Right stitched corner welt
        px(img, 23, y, C("cha", 3 if y < 19 else 2))
        # Right receding side panel
        px(img, 24, y, C("cha", 2 if y < 18 else 1))
        px(img, 25, y, C("cha", 0))

    # Leather stitch pips along rigid corner welts
    for sy in (13, 16, 19, 22):
        px(img, 8, sy, C("cha", 3))
        px(img, 23, sy, C("cha", 1))

    # Side rigid leather stiffener gussets/loops
    vline(img, 5, 15, 21, C("cha", 0))
    vline(img, 6, 16, 20, C("cha", 4))
    px(img, 6, 15, C("cha", 0))
    px(img, 6, 21, C("cha", 0))
    px(img, 6, 18, C("yellow", 4))

    vline(img, 26, 15, 21, C("cha", 0))
    vline(img, 25, 16, 20, C("cha", 1))
    px(img, 25, 15, C("cha", 0))
    px(img, 25, 21, C("cha", 0))
    px(img, 25, 18, C("yellow", 2))

    # Pack bottom seam on iron base + corner iron hold-down brackets
    hline(img, 7, 24, 25, C("cha", 0))
    px(img, 7, 23, C("steel", 5))
    px(img, 8, 23, C("steel", 4))
    px(img, 7, 24, C("steel", 3))
    px(img, 8, 24, C("steel", 2))
    hline(img, 7, 8, 25, C("steel", 0))

    px(img, 23, 23, C("steel", 3))
    px(img, 24, 23, C("steel", 2))
    px(img, 23, 24, C("steel", 2))
    px(img, 24, 24, C("steel", 1))
    hline(img, 23, 24, 25, C("steel", 0))

    # 4. Thick red bedroll protruding from the pack's open top
    # Main cylindrical body
    hline(img, 7, 24, 2, C("red", 0))

    px(img, 6, 3, C("red", 0))
    hline(img, 10, 17, 3, C("red", 5))
    hline(img, 18, 24, 3, C("red", 4))
    px(img, 25, 3, C("red", 0))

    hline(img, 10, 19, 4, C("red", 4))
    hline(img, 20, 24, 4, C("red", 3))
    px(img, 25, 4, C("red", 2))
    px(img, 26, 4, C("red", 0))
    px(img, 11, 4, C("red", 5))
    px(img, 16, 4, C("red", 5))

    for y in (5, 6):
        hline(img, 10, 18, y, C("red", 3))
        hline(img, 19, 24, y, C("red", 2))
        px(img, 25, y, C("red", 1))
        px(img, 26, y, C("red", 0))

    px(img, 15, 5, C("red", 4))
    px(img, 16, 6, C("red", 2))

    for y in (7, 8):
        hline(img, 10, 17, y, C("red", 2))
        hline(img, 18, 24, y, C("red", 1))
        px(img, 25, y, C("red", 0))

    hline(img, 9, 23, 9, C("red", 1))
    px(img, 24, 9, C("red", 0))

    # Rolled spiral end face on left of bedroll (x: 5..10, y: 3..9)
    hline(img, 6, 9, 3, C("red", 0))
    vline(img, 5, 4, 8, C("red", 0))
    hline(img, 6, 9, 9, C("red", 0))
    vline(img, 10, 4, 8, C("red", 1))
    px(img, 10, 3, C("red", 3))

    # Spiral interior with red wool & cream blanket lining curl
    px(img, 6, 4, C("red", 4))
    px(img, 7, 4, C("red", 5))
    px(img, 8, 4, C("red", 4))
    px(img, 9, 4, C("red", 3))

    px(img, 6, 5, C("red", 4))
    px(img, 7, 5, C("cream", 5))
    px(img, 8, 5, C("cream", 4))
    px(img, 9, 5, C("red", 2))

    px(img, 6, 6, C("cream", 4))
    px(img, 7, 6, C("red", 0))
    px(img, 8, 6, C("red", 3))
    px(img, 9, 6, C("red", 2))

    px(img, 6, 7, C("cream", 3))
    px(img, 7, 7, C("cream", 4))
    px(img, 8, 7, C("cream", 3))
    px(img, 9, 7, C("red", 1))

    px(img, 6, 8, C("red", 2))
    hline(img, 7, 9, 8, C("red", 1))

    # Dark open corners of the rigid pack mouth beside the bedroll
    px(img, 8, 9, C("wood", 0))
    px(img, 23, 9, C("wood", 0))

    # Front leather rim of the open pack top wrapping under the protruding bedroll
    hline(img, 8, 23, 9, C("cha", 0))
    hline(img, 7, 16, 10, C("cha", 6))
    hline(img, 17, 24, 10, C("cha", 4))

    # Two vertical leather cinch straps + brass buckles over the bedroll
    for sx, lit in ((12, True), (19, False)):
        hline(img, sx, sx + 1, 2, C("wood", 0))
        px(img, sx, 3, C("floorwood", 5 if lit else 4))
        px(img, sx + 1, 3, C("floorwood", 4 if lit else 3))
        px(img, sx, 4, C("floorwood", 5 if lit else 4))
        px(img, sx + 1, 4, C("floorwood", 3 if lit else 2))
        px(img, sx, 5, C("floorwood", 4 if lit else 3))
        px(img, sx + 1, 5, C("floorwood", 3 if lit else 2))
        px(img, sx, 6, C("floorwood", 3 if lit else 2))
        px(img, sx + 1, 6, C("floorwood", 2 if lit else 1))
        # Brass buckle
        px(img, sx, 7, C("yellow", 5 if lit else 4))
        px(img, sx + 1, 7, C("yellow", 3 if lit else 2))
        px(img, sx, 8, C("yellow", 3 if lit else 2))
        px(img, sx + 1, 8, C("yellow", 1))
        hline(img, sx, sx + 1, 9, C("wood", 0))

    # 5. Triangular shield forming the pack's pointed front (x: 9..22, y: 11..26)
    shield_spans = {
        11: (9, 22),
        12: (9, 22),
        13: (9, 22),
        14: (9, 22),
        15: (10, 21),
        16: (10, 21),
        17: (10, 21),
        18: (11, 20),
        19: (11, 20),
        20: (12, 19),
        21: (12, 19),
        22: (13, 18),
        23: (13, 18),
        24: (14, 17),
        25: (14, 17),
        26: (15, 16),
    }

    # Cast shadow of pointed shield onto right leather cheek
    for y, (_, xr) in shield_spans.items():
        if 12 <= y <= 24 and xr + 1 <= 24:
            px(img, xr + 1, y, C("cha", 1))

    # Back top seam against pack
    hline(img, 9, 22, 11, C("steel", 0))
    # 3/4 upward-facing V-prow thickness plane of the pointed shield
    px(img, 9, 12, C("steel", 0))
    hline(img, 10, 15, 12, C("steel", 6))
    hline(img, 16, 21, 12, C("steel", 4))
    px(img, 22, 12, C("steel", 0))

    # Upper front steel rim bevel
    px(img, 9, 13, C("steel", 0))
    hline(img, 10, 14, 13, C("steel", 5))
    px(img, 15, 13, C("steel", 6))
    px(img, 16, 13, C("steel", 3))
    hline(img, 17, 21, 13, C("steel", 3))
    px(img, 22, 13, C("steel", 0))

    # Tapered triangular shield body with central prow ridge
    for y in range(14, 26):
        xl, xr = shield_spans[y]
        px(img, xl, y, C("steel", 0))
        px(img, xr, y, C("steel", 0))
        if xr - xl >= 3:
            # Left lit steel rim & right shaded steel rim
            px(img, xl + 1, y, C("steel", 5 if y < 21 else 4))
            px(img, xr - 1, y, C("steel", 2 if y < 20 else 1))
            # Left lit facet and right shaded facet
            for x in range(xl + 2, 15):
                px(img, x, y, C("kawara", 4 if y < 17 else 3))
            for x in range(17, xr - 1):
                px(img, x, y, C("kawara", 2 if y < 17 else 1))
            # Central vertical pointed front ridge
            if xl + 1 <= 15:
                px(img, 15, y, C("steel", 6 if y < 17 else 5))
            if xr - 1 >= 16:
                px(img, 16, y, C("steel", 2))
        else:
            px(img, 15, y, C("steel", 5 if y == 24 else 4))
            px(img, 16, y, C("steel", 2 if y == 24 else 1))

    # Sharp bottom shield tip resting above front of iron base
    hline(img, 15, 16, 26, C("steel", 0))

    # Central riveted brass boss on the shield prow
    px(img, 14, 16, C("yellow", 5))
    px(img, 15, 16, C("yellow", 5))
    px(img, 16, 16, C("yellow", 3))
    px(img, 17, 16, C("yellow", 2))
    px(img, 14, 17, C("yellow", 4))
    px(img, 15, 17, C("yellow", 3))
    px(img, 16, 17, C("yellow", 2))
    px(img, 17, 17, C("yellow", 1))

    _ = draw
    return img


def draw_side_helmet(img, cx, right_side=False):
    # Empty iron helmet sitting brim-down on the rail (dome width 7, brim width 9)
    # Top rounded dome crown (y: 12..16)
    hline(img, cx - 1, cx + 1, 12, C("steel", 0))

    px(img, cx - 2, 13, C("steel", 0))
    px(img, cx - 1, 13, C("steel", 5 if right_side else 6))
    px(img, cx, 13, C("steel", 5))
    px(img, cx + 1, 13, C("steel", 3 if right_side else 4))
    px(img, cx + 2, 13, C("steel", 0))

    px(img, cx - 3, 14, C("steel", 0))
    px(img, cx - 2, 14, C("steel", 6))
    px(img, cx - 1, 14, C("steel", 5))
    px(img, cx, 14, C("steel", 4))
    px(img, cx + 1, 14, C("steel", 3))
    px(img, cx + 2, 14, C("steel", 2))
    px(img, cx + 3, 14, C("steel", 0))

    px(img, cx - 3, 15, C("steel", 0))
    px(img, cx - 2, 15, C("steel", 5))
    px(img, cx - 1, 15, C("steel", 4))
    px(img, cx, 15, C("steel", 4 if not right_side else 3))
    px(img, cx + 1, 15, C("steel", 3 if not right_side else 2))
    px(img, cx + 2, 15, C("steel", 2 if not right_side else 1))
    px(img, cx + 3, 15, C("steel", 0))

    # Brow band with subtle rivets (y: 16)
    px(img, cx - 3, 16, C("steel", 0))
    px(img, cx - 2, 16, C("steel", 4))
    px(img, cx - 1, 16, C("steel", 5))
    px(img, cx, 16, C("steel", 3))
    px(img, cx + 1, 16, C("steel", 4))
    px(img, cx + 2, 16, C("steel", 1))
    px(img, cx + 3, 16, C("steel", 0))

    # Hollow empty visor/eye cutouts flanking nasal guard (y: 17..18)
    for y in (17, 18):
        px(img, cx - 3, y, C("steel", 0))
        px(img, cx - 2, y, C("kuro", 0))
        px(img, cx - 1, y, C("kuro", 0))
        px(img, cx, y, C("steel", 4 if y == 17 else 3))
        px(img, cx + 1, y, C("kuro", 0))
        px(img, cx + 2, y, C("kuro", 0))
        px(img, cx + 3, y, C("steel", 0))

    # Flared bottom brim resting flat on wooden rail top plane (y: 19..21)
    px(img, cx - 4, 19, C("steel", 0))
    px(img, cx - 3, 19, C("steel", 5))
    px(img, cx - 2, 19, C("steel", 5))
    px(img, cx - 1, 19, C("steel", 4))
    px(img, cx, 19, C("steel", 4))
    px(img, cx + 1, 19, C("steel", 3))
    px(img, cx + 2, 19, C("steel", 2))
    px(img, cx + 3, 19, C("steel", 1))
    px(img, cx + 4, 19, C("steel", 0))

    px(img, cx - 4, 20, C("steel", 0))
    px(img, cx - 3, 20, C("steel", 0))
    hline(img, cx - 2, cx, 20, C("steel", 3))
    hline(img, cx + 1, cx + 2, 20, C("steel", 2))
    px(img, cx + 3, 20, C("steel", 0))
    px(img, cx + 4, 20, C("steel", 0))

    hline(img, cx - 2, cx + 2, 21, C("steel", 0))


def build_cave_drip_helmet_rack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Contact shadows under low trestle feet + drip puddle under middle
    hline(img, 2, 7, 29, C("kuro", 0))
    hline(img, 25, 30, 29, C("kuro", 0))
    px(img, 3, 30, C("asphalt", 0))
    px(img, 27, 30, C("asphalt", 0))

    # Cave drip splash puddle on floor beneath middle of rail (x: 10..21, y: 28..30)
    hline(img, 11, 14, 28, C("glass", 0))
    hline(img, 17, 20, 28, C("glass", 0))
    px(img, 10, 29, C("glass", 0))
    px(img, 11, 29, C("glass", 4))
    px(img, 12, 29, C("white", 6))
    px(img, 13, 29, C("glass", 5))
    hline(img, 14, 17, 29, C("glass", 2))
    px(img, 18, 29, C("glass", 5))
    px(img, 19, 29, C("coolwhite", 5))
    px(img, 20, 29, C("glass", 3))
    px(img, 21, 29, C("glass", 0))
    hline(img, 11, 20, 30, C("glass", 0))

    # 2. Low wooden rail (x: 1..30, y: 18..28)
    # Short sturdy wooden trestle legs at ends (leaving open gap underneath rail)
    for lx in (2, 25):
        fill_rect(img, lx, 25, lx + 4, 28, C("wood", 0))
        px(img, lx + 1, 26, C("wood", 4 if lx == 2 else 3))
        px(img, lx + 2, 26, C("wood", 3 if lx == 2 else 2))
        px(img, lx + 3, 26, C("wood", 2 if lx == 2 else 1))
        px(img, lx + 1, 27, C("wood", 3 if lx == 2 else 2))
        px(img, lx + 2, 27, C("wood", 2))
        px(img, lx + 3, 27, C("wood", 1))

    # Horizontal wooden rail beam (top plane y: 19..21, front face y: 22..24)
    hline(img, 1, 30, 18, C("wood", 0))
    for y in range(19, 25):
        px(img, 1, y, C("wood", 0))
        px(img, 30, y, C("wood", 0))

    # Top plane of wooden rail
    hline(img, 2, 18, 19, C("wood", 5))
    hline(img, 19, 29, 19, C("wood", 4))
    hline(img, 2, 16, 20, C("wood", 5))
    hline(img, 17, 29, 20, C("wood", 4))
    hline(img, 2, 20, 21, C("wood", 4))
    hline(img, 21, 29, 21, C("wood", 3))

    # Front top bevel & vertical front face of wooden rail
    hline(img, 2, 17, 22, C("wood", 6))
    hline(img, 18, 29, 22, C("wood", 5))
    hline(img, 2, 18, 23, C("wood", 3))
    hline(img, 19, 29, 23, C("wood", 2))
    hline(img, 2, 15, 24, C("wood", 2))
    hline(img, 16, 29, 24, C("wood", 1))
    hline(img, 1, 30, 25, C("wood", 0))

    # Wood grain accents and iron nail studs over legs
    px(img, 7, 23, C("wood", 4))
    px(img, 8, 23, C("wood", 4))
    px(img, 22, 23, C("wood", 3))
    px(img, 4, 23, C("steel", 4))
    px(img, 4, 24, C("steel", 1))
    px(img, 27, 23, C("steel", 3))
    px(img, 27, 24, C("steel", 1))

    # Cast shadows of helmets on wooden rail top
    for sx in (9, 10, 19, 20, 28, 29):
        px(img, sx, 21, C("wood", 2))

    # 3. Left and Right empty iron helmets sitting brim-down
    draw_side_helmet(img, 6, right_side=False)
    draw_side_helmet(img, 25, right_side=True)

    # 4. Middle empty iron helmet with tall central ridge (x: 11..20, y: 7..21)
    # Dome crown (y: 10..16)
    px(img, 14, 10, C("steel", 0))
    px(img, 15, 10, C("steel", 6))
    px(img, 16, 10, C("steel", 3))
    px(img, 17, 10, C("steel", 0))

    px(img, 13, 11, C("steel", 0))
    px(img, 14, 11, C("steel", 5))
    px(img, 15, 11, C("steel", 6))
    px(img, 16, 11, C("steel", 3))
    px(img, 17, 11, C("steel", 3))
    px(img, 18, 11, C("steel", 0))

    for y in range(12, 16):
        px(img, 12, y, C("steel", 0))
        px(img, 13, y, C("steel", 5 if y <= 13 else 4))
        px(img, 14, y, C("steel", 4))
        # Tall prominent central ridge dividing dome
        px(img, 15, y, C("steel", 6))
        px(img, 16, y, C("steel", 2))
        px(img, 17, y, C("steel", 3 if y <= 13 else 2))
        px(img, 18, y, C("steel", 2 if y <= 13 else 1))
        px(img, 19, y, C("steel", 0))

    # Brow band (y: 16)
    px(img, 12, 16, C("steel", 0))
    px(img, 13, 16, C("steel", 4))
    px(img, 14, 16, C("steel", 4))
    px(img, 15, 16, C("steel", 5))
    px(img, 16, 16, C("steel", 2))
    px(img, 17, 16, C("steel", 2))
    px(img, 18, 16, C("steel", 1))
    px(img, 19, 16, C("steel", 0))

    # Hollow empty visor openings + central ridge nasal bar (y: 17..18)
    for y in (17, 18):
        px(img, 12, y, C("steel", 0))
        px(img, 13, y, C("kuro", 0))
        px(img, 14, y, C("kuro", 0))
        px(img, 15, y, C("steel", 5 if y == 17 else 4))
        px(img, 16, y, C("steel", 2))
        px(img, 17, y, C("kuro", 0))
        px(img, 18, y, C("kuro", 0))
        px(img, 19, y, C("steel", 0))

    # Flared bottom brim on rail (y: 19..21)
    px(img, 11, 19, C("steel", 0))
    hline(img, 12, 15, 19, C("steel", 4))
    hline(img, 16, 19, 19, C("steel", 2))
    px(img, 20, 19, C("steel", 0))

    px(img, 11, 20, C("steel", 0))
    px(img, 12, 20, C("steel", 0))
    hline(img, 13, 15, 20, C("steel", 3))
    hline(img, 16, 18, 20, C("steel", 2))
    px(img, 19, 20, C("steel", 0))
    px(img, 20, 20, C("steel", 0))

    hline(img, 13, 18, 21, C("steel", 0))

    # Tall crest/ridge rising above middle dome (y: 7..10, x: 15..16)
    px(img, 15, 7, C("steel", 6))
    px(img, 16, 7, C("steel", 4))
    for y in (8, 9):
        px(img, 15, y, C("steel", 6))
        px(img, 16, y, C("steel", 3))

    # 5. Pale streak of cave water falling onto and split by the tall ridge
    # Falling single vertical pale water streak above the ridge (y: 1..6)
    hline(img, 15, 16, 1, C("glass", 0))
    for y in range(2, 7):
        px(img, 14, y, C("glass", 0))
        px(img, 15, y, C("white", 6) if y in (2, 5, 6) else C("coolwhite", 5))
        px(img, 16, y, C("glass", 6) if y in (2, 4, 6) else C("coolwhite", 5))
        px(img, 17, y, C("glass", 0))

    # Impact & split around the tall central steel ridge (y: 7..9)
    px(img, 13, 7, C("glass", 0))
    px(img, 14, 7, C("white", 6))
    # (15, 7) and (16, 7) remain steel[6]/steel[4] ridge crest splitting the stream
    px(img, 17, 7, C("white", 6))
    px(img, 18, 7, C("glass", 0))

    for y in (8, 9):
        px(img, 13, y, C("glass", 0))
        px(img, 14, y, C("white", 6) if y == 8 else C("coolwhite", 5))
        px(img, 17, y, C("coolwhite", 5) if y == 8 else C("glass", 6))
        px(img, 18, y, C("glass", 0))

    # Split twin pale streaks running down left and right sides of the dome
    px(img, 13, 10, C("glass", 0))
    px(img, 14, 10, C("white", 6))
    px(img, 17, 10, C("coolwhite", 5))
    px(img, 18, 10, C("glass", 0))

    px(img, 14, 11, C("coolwhite", 5))
    px(img, 13, 11, C("glass", 5))
    px(img, 17, 11, C("glass", 6))
    px(img, 18, 11, C("glass", 4))

    for y in (12, 13):
        px(img, 13, y, C("white", 6) if y == 12 else C("coolwhite", 5))
        px(img, 14, y, C("glass", 5))
        px(img, 18, y, C("coolwhite", 5) if y == 12 else C("glass", 6))
        px(img, 17, y, C("glass", 4))

    for y in (14, 15):
        px(img, 13, y, C("coolwhite", 5) if y == 14 else C("white", 6))
        px(img, 18, y, C("glass", 6))

    # Spilling outward down cheeks & over flared brim onto the wooden rail
    # (leaves hollow eye openings at x=13..14 and x=17..18 uncovered)
    for y in range(16, 21):
        px(img, 12, y, C("white", 6) if y in (16, 19) else C("coolwhite", 5))
        px(img, 19, y, C("coolwhite", 5) if y == 19 else C("glass", 6))

    # Dampened wood flanking the two drip trails across the rail
    for y in range(21, 25):
        px(img, 11, y, C("wood", 2))
        px(img, 13, y, C("wood", 2))
        px(img, 18, y, C("wood", 1))
        px(img, 20, y, C("wood", 1))
        px(img, 12, y, C("white", 6) if y == 22 else C("glass", 6))
        px(img, 19, y, C("coolwhite", 5) if y == 22 else C("glass", 5))

    # Hanging water droplets below the rail beam
    px(img, 11, 26, C("glass", 0))
    px(img, 12, 25, C("coolwhite", 5))
    px(img, 12, 26, C("white", 6))
    px(img, 13, 26, C("glass", 0))
    px(img, 12, 27, C("glass", 0))

    px(img, 18, 26, C("glass", 0))
    px(img, 19, 25, C("glass", 5))
    px(img, 19, 26, C("glass", 6))
    px(img, 20, 26, C("glass", 0))
    px(img, 19, 27, C("glass", 0))

    return img


def build_slate_wedge_bookends():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow along bottom row (y = 15)
    hline(img, 2, 11, 15, C("kuro", 0))
    hline(img, 12, 21, 15, C("ink", 0))
    hline(img, 22, 30, 15, C("kuro", 0))

    # 2. Left chunky 3D triangular slate wedge (x: 1..10, y: 5..14)
    # 2:1 sloping stone shoulder from inner high wall (x=10) down to outer toe (x=1)
    left_back_y = {10: 5, 9: 5, 8: 6, 7: 6, 6: 7, 5: 7, 4: 8, 3: 8, 2: 9, 1: 10}
    left_ridge_y = {10: 8, 9: 8, 8: 9, 7: 9, 6: 10, 5: 10, 4: 11, 3: 11, 2: 12, 1: 13}

    for x in range(1, 11):
        yb = left_back_y[x]
        yr = left_ridge_y[x]
        # Back sloping outline
        px(img, x, yb, C("kawara", 0))
        if x == 1:
            vline(img, 1, yb, 14, C("kawara", 0))
        else:
            # Sloping 3/4 top stone plane facing directly into top-left light
            for y in range(yb + 1, yr):
                px(img, x, y, C("kawara", 5))
            # Bright sunlit front arris of sloping stone shoulder
            px(img, x, yr, C("kawara", 6))
            # Triangular front vertical slate face
            for y in range(yr + 1, 14):
                px(img, x, y, C("kawara", 3 if y <= 11 else 2))
            # Flat resting base outline
            px(img, x, 14, C("kawara", 0))

    # Natural cleaved slate strata & highlights on left wedge
    px(img, 8, 7, C("kawara", 6))
    px(img, 9, 7, C("kawara", 6))
    px(img, 6, 8, C("kawara", 4))
    px(img, 4, 9, C("kawara", 6))
    px(img, 7, 11, C("kawara", 4))
    px(img, 8, 11, C("kawara", 4))
    px(img, 9, 12, C("kawara", 1))
    px(img, 10, 12, C("kawara", 1))
    px(img, 5, 12, C("kawara", 2))

    # 3. Right chunky 3D triangular slate wedge (x: 21..30, y: 5..14)
    right_back_y = {21: 5, 22: 5, 23: 6, 24: 6, 25: 7, 26: 7, 27: 8, 28: 8, 29: 9, 30: 10}
    right_ridge_y = {21: 8, 22: 8, 23: 9, 24: 9, 25: 10, 26: 10, 27: 11, 28: 11, 29: 12, 30: 13}

    for x in range(21, 31):
        yb = right_back_y[x]
        yr = right_ridge_y[x]
        px(img, x, yb, C("kawara", 0))
        if x == 30:
            vline(img, 30, yb, 14, C("kawara", 0))
        else:
            # Sloping 3/4 top stone plane (tilted away from top-left light)
            for y in range(yb + 1, yr):
                px(img, x, y, C("kawara", 4 if x < 26 else 3))
            # Front sloping arris
            px(img, x, yr, C("kawara", 5 if x < 25 else 4))
            # Shaded front vertical triangular slate face
            for y in range(yr + 1, 14):
                px(img, x, y, C("kawara", 2 if y <= 10 and x < 25 else 1))
            px(img, x, 14, C("kawara", 0))

    # Cast shadow of upright book onto right wedge's inner shoulder + slate strata
    vline(img, 21, 6, 8, C("kawara", 2))
    vline(img, 21, 9, 13, C("kawara", 1))
    px(img, 23, 7, C("kawara", 5))
    px(img, 24, 8, C("kawara", 3))
    px(img, 27, 9, C("kawara", 4))
    px(img, 23, 11, C("kawara", 3))
    px(img, 24, 11, C("kawara", 2))
    px(img, 25, 12, C("kawara", 2))

    # 4. Single thick red survey book held upright (x: 11..20, y: 0..14)
    # Top outlines: red hardcover boards on sides, cream page block in middle
    hline(img, 11, 12, 0, C("red", 0))
    hline(img, 13, 18, 0, C("cream", 0))
    hline(img, 19, 20, 0, C("red", 0))

    # Top 3/4 plane (y: 1..4) — proudly visible ABOVE the y=5..10 sloping stone shoulders
    for y in range(1, 5):
        px(img, 11, y, C("red", 0))
        # Left thick red cover board top edge
        px(img, 12, y, C("red", 5 if y <= 2 else 4))
        # Cream page block with fine leaf striations
        for x in range(13, 19):
            if y == 1:
                col = C("cream", 6 if x <= 16 else 5)
            elif y == 2:
                col = C("cream", 4 if x in (14, 17) else 5)
            elif y == 3:
                col = C("cream", 6 if x <= 15 else 5)
            else:
                col = C("cream", 4 if x <= 16 else 3)
            if x == 18 and y >= 2:
                col = C("cream", 3)
            px(img, x, y, col)
        # Right thick red cover board top edge
        px(img, 19, y, C("red", 3 if y <= 2 else 2))
        px(img, 20, y, C("red", 0))

    # Front upper headband / curved spine ridge (y: 5)
    px(img, 11, 5, C("red", 0))
    hline(img, 12, 15, 5, C("red", 5))
    hline(img, 16, 18, 5, C("red", 4))
    px(img, 19, 5, C("red", 3))
    px(img, 20, 5, C("red", 0))

    # Front upright thick red spine and hardcover board edges (y: 6..13)
    for y in range(6, 14):
        px(img, 11, y, C("red", 0))
        # Left board front edge
        px(img, 12, y, C("red", 4 if y < 11 else 3))
        # Left board-to-spine hinge crease
        px(img, 13, y, C("red", 2 if y < 11 else 1))
        # Rounded thick spine (lit left, mid center, shaded right)
        px(img, 14, y, C("red", 5 if y < 10 else 4))
        px(img, 15, y, C("red", 4 if y < 9 else 3))
        px(img, 16, y, C("red", 3))
        px(img, 17, y, C("red", 2))
        # Right board-to-spine hinge crease
        px(img, 18, y, C("red", 1))
        # Right board front edge
        px(img, 19, y, C("red", 2 if y < 10 else 1))
        px(img, 20, y, C("red", 0))

    # Gold/brass survey spine ribs & center survey diamond pip
    for by in (7, 11):
        px(img, 13, by, C("yellow", 3))
        px(img, 14, by, C("yellow", 5))
        px(img, 15, by, C("yellow", 4))
        px(img, 16, by, C("yellow", 4))
        px(img, 17, by, C("yellow", 2))
        px(img, 18, by, C("yellow", 1))

    px(img, 15, 9, C("yellow", 5))
    px(img, 16, 9, C("yellow", 3))

    # Bottom outline of upright red book
    hline(img, 11, 20, 14, C("red", 0))

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, _ = img.size
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % w, idx // w
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % w, idx // w
            raise ValueError(
                f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
            )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-dungeon-supply-pannier", (32, 32), build_dungeon_supply_pannier()),
        ("fa-cave-drip-helmet-rack", (32, 32), build_cave_drip_helmet_rack()),
        ("fa-slate-wedge-bookends", (32, 16), build_slate_wedge_bookends()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")
        _ = math.hypot(*expected_size)


if __name__ == "__main__":
    main()