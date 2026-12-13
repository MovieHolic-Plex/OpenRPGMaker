import math
import os
import pathlib
import random
import sys
from PIL import Image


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
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def draw_boot_in_cubby(img, bx, y0, leather, copper, sole, buckle_col=None):
    """Draw one 3/4 angled dwarven copper-toed boot sitting inside a cubby and projecting forward."""
    kuro = PAL["kuro"]

    # Rolled top boot cuff (back-right on shelf)
    px(img, bx + 2, y0 + 1, leather[0])
    px(img, bx + 3, y0 + 1, leather[5])
    px(img, bx + 4, y0 + 1, leather[4])
    px(img, bx + 5, y0 + 1, leather[1])

    # Boot upper shaft
    px(img, bx + 2, y0 + 2, leather[0])
    px(img, bx + 3, y0 + 2, leather[4])
    px(img, bx + 4, y0 + 2, leather[2])
    px(img, bx + 5, y0 + 2, leather[0])

    # Ankle & strap
    px(img, bx + 2, y0 + 3, leather[0])
    px(img, bx + 3, y0 + 3, buckle_col if buckle_col is not None else leather[4])
    px(img, bx + 4, y0 + 3, leather[2])
    px(img, bx + 5, y0 + 3, leather[0])

    # Instep curving forward-left
    px(img, bx + 1, y0 + 4, leather[0])
    px(img, bx + 2, y0 + 4, leather[4])
    px(img, bx + 3, y0 + 4, leather[3])
    px(img, bx + 4, y0 + 4, leather[2])
    px(img, bx + 5, y0 + 4, leather[0])

    # Upper copper toe cap + leather heel
    px(img, bx + 0, y0 + 5, copper[0])
    px(img, bx + 1, y0 + 5, copper[4])
    px(img, bx + 2, y0 + 5, copper[3])
    px(img, bx + 3, y0 + 5, leather[2])
    px(img, bx + 4, y0 + 5, leather[1])
    px(img, bx + 5, y0 + 5, sole[0])

    # Projecting copper toe front + heel sole on shelf
    px(img, bx + 0, y0 + 6, copper[0])
    px(img, bx + 1, y0 + 6, copper[3])
    px(img, bx + 2, y0 + 6, copper[2])
    px(img, bx + 3, y0 + 6, sole[1])
    px(img, bx + 4, y0 + 6, sole[0])
    px(img, bx + 5, y0 + 6, kuro[2])

    # Thick forward toe sole projecting to front edge of cubby shelf
    px(img, bx + 0, y0 + 7, sole[0])
    px(img, bx + 1, y0 + 7, copper[1])
    px(img, bx + 2, y0 + 7, sole[1])
    px(img, bx + 3, y0 + 7, sole[0])
    px(img, bx + 4, y0 + 7, kuro[2])

    # Subtle 1px overhang shadow cast onto the front stone shelf lip
    px(img, bx + 0, y0 + 8, kuro[2])
    px(img, bx + 1, y0 + 8, kuro[2])
    px(img, bx + 2, y0 + 8, kuro[3])


def draw_stone_boot_locker():
    """Draw fa-dwarven-stone-boot-locker (32x48): tall dark basalt cabinet, 3 open cubbies, pairs of boots, straight base."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    pave = PAL["pavement"]
    wood = PAL["wood"]
    cha = PAL["cha"]
    darkwood = PAL["darkwood"]
    brick = PAL["brick"]
    cedar = PAL["cedar"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]

    # 1. Soft opaque contact shadow under straight base (light from top-left -> shadow slightly right/bottom)
    hline(img, 5, 27, 46, pave[0])
    hline(img, 7, 25, 46, ink[0])
    px(img, 3, 45, pave[0])
    px(img, 28, 44, pave[0])
    px(img, 28, 45, ink[0])
    px(img, 29, 45, pave[0])

    # 2. Top plane of dark stone cabinet (y=1..12, x=4..27 -> 12px tall, ~27% of 45px height)
    hline(img, 5, 26, 1, kuro[0])
    for y in range(2, 13):
        px(img, 4, y, kuro[0])
        px(img, 27, y, kuro[0])
    rect(img, 5, 2, 26, 11, kuro[4])

    # Top-left directional lighting & stone block shading on top slab
    rect(img, 5, 2, 15, 5, kuro[5])
    hline(img, 5, 21, 2, kuro[5])
    hline(img, 5, 11, 2, kuro[6])
    vline(img, 5, 2, 11, kuro[5])
    rect(img, 23, 3, 26, 11, kuro[3])

    # Recessed dwarven chiselled border & basalt block joints on top surface
    hline(img, 7, 24, 4, kuro[2])
    vline(img, 7, 4, 9, kuro[2])
    hline(img, 8, 24, 9, kuro[5])
    vline(img, 24, 5, 9, kuro[5])
    rect(img, 8, 5, 23, 8, kuro[4])
    rect(img, 8, 5, 14, 6, kuro[5])
    # Stone mortar seams on top plane
    vline(img, 15, 5, 8, kuro[2])
    vline(img, 16, 5, 8, kuro[5])
    vline(img, 11, 2, 3, kuro[3])
    vline(img, 20, 10, 11, kuro[3])

    # Front top bevel & cornice lintel (y=12..14)
    hline(img, 5, 17, 12, kuro[6])
    hline(img, 18, 25, 12, kuro[5])
    px(img, 26, 12, kuro[4])

    px(img, 4, 13, kuro[0])
    hline(img, 5, 15, 13, kuro[3])
    hline(img, 16, 25, 13, kuro[2])
    px(img, 26, 13, kuro[1])
    px(img, 27, 13, kuro[0])

    px(img, 4, 14, kuro[0])
    px(img, 5, 14, kuro[4])
    px(img, 6, 14, kuro[3])
    hline(img, 7, 24, 14, kuro[0])
    px(img, 25, 14, kuro[2])
    px(img, 26, 14, kuro[1])
    px(img, 27, 14, kuro[0])

    # 3. Side vertical stone pillars (y=15..42)
    for y in range(15, 43):
        # Left pillar (lit from top-left)
        px(img, 4, y, kuro[0])
        px(img, 5, y, kuro[4])
        px(img, 6, y, kuro[3])
        # Right pillar (shaded outer right, lit inner cheek)
        px(img, 25, y, kuro[3])
        px(img, 26, y, kuro[2])
        px(img, 27, y, kuro[0])

    # Chiselled masonry block seams along left & right stone pillars
    for jy in (19, 28, 37):
        px(img, 5, jy, kuro[1])
        px(img, 6, jy, kuro[1])
        px(img, 5, jy + 1, kuro[5])
        px(img, 6, jy + 1, kuro[4])
    for jy in (18, 27, 36):
        px(img, 25, jy, kuro[1])
        px(img, 26, jy, kuro[1])
        px(img, 25, jy + 1, kuro[4])
        px(img, 26, jy + 1, kuro[2])

    # 4. Three stacked open cubby interiors (y=15..22, y=25..32, y=35..42) & shelf dividers
    cubby_tops = [15, 25, 35]
    for idx, y0 in enumerate(cubby_tops):
        # Deep back wall
        hline(img, 7, 24, y0, kuro[0])
        rect(img, 8, y0 + 1, 22, y0 + 4, kuro[1])
        # Subtle back-wall stone block joints
        vline(img, 14, y0 + 1, y0 + 4, kuro[0])
        px(img, 15, y0 + 2, kuro[2])
        px(img, 15, y0 + 3, kuro[2])
        px(img, 10, y0 + 3, kuro[2])
        px(img, 20, y0 + 2, kuro[2])

        # Left inner cheek wall (cast in shadow by left pillar)
        vline(img, 7, y0 + 1, y0 + 6, kuro[1])
        vline(img, 8, y0 + 1, y0 + 5, kuro[1])

        # Right inner cheek wall (catches diagonal top-left light)
        vline(img, 23, y0 + 1, y0 + 4, kuro[2])
        px(img, 24, y0 + 1, kuro[2])
        vline(img, 24, y0 + 2, y0 + 6, kuro[3])

        # Horizontal 3/4 stone shelf floor visible inside cubby
        hline(img, 8, 23, y0 + 5, kuro[2])
        px(img, 23, y0 + 5, kuro[3])
        hline(img, 7, 24, y0 + 6, kuro[3])
        px(img, 7, y0 + 6, kuro[2])
        px(img, 24, y0 + 6, kuro[4])
        hline(img, 7, 24, y0 + 7, kuro[4])
        px(img, 7, y0 + 7, kuro[3])

        # Horizontal stone shelf divider below cubbies 1 and 2
        if idx < 2:
            sy = y0 + 8
            px(img, 4, sy, kuro[0])
            hline(img, 5, 17, sy, kuro[4])
            hline(img, 18, 25, sy, kuro[3])
            px(img, 26, sy, kuro[2])
            px(img, 27, sy, kuro[0])

            px(img, 4, sy + 1, kuro[0])
            px(img, 5, sy + 1, kuro[3])
            px(img, 6, sy + 1, kuro[2])
            hline(img, 7, 24, sy + 1, kuro[0])
            px(img, 25, sy + 1, kuro[2])
            px(img, 26, sy + 1, kuro[1])
            px(img, 27, sy + 1, kuro[0])

    # 5. Straight solid stone base plinth (y=43..45, x=4..27 — completely straight, no feet)
    px(img, 4, 43, kuro[0])
    hline(img, 5, 17, 43, kuro[4])
    hline(img, 18, 25, 43, kuro[3])
    px(img, 26, 43, kuro[2])
    px(img, 27, 43, kuro[0])

    px(img, 4, 44, kuro[0])
    hline(img, 5, 15, 44, kuro[3])
    hline(img, 16, 25, 44, kuro[2])
    px(img, 26, 44, kuro[1])
    px(img, 27, 44, kuro[0])

    # Plinth vertical block seams
    for sx in (11, 20):
        px(img, sx, 43, kuro[2])
        px(img, sx, 44, kuro[1])
        px(img, sx + 1, 44, kuro[3])

    hline(img, 4, 27, 45, kuro[0])

    # 6. Pair of copper-toed boots inside each of the 3 open cubbies
    oxblood_leather = [darkwood[0], darkwood[1], brick[2], brick[3], brick[4], cedar[4]]

    # Top cubby pair
    draw_boot_in_cubby(img, 9, 15, wood, orange, darkwood, buckle_col=yellow[3])
    draw_boot_in_cubby(img, 16, 15, wood, orange, darkwood, buckle_col=yellow[3])

    # Middle cubby pair (slightly shifted 1px right for natural hand-stowed look)
    draw_boot_in_cubby(img, 10, 25, cha, orange, darkwood, buckle_col=None)
    draw_boot_in_cubby(img, 17, 25, cha, orange, darkwood, buckle_col=None)

    # Bottom cubby pair
    draw_boot_in_cubby(img, 9, 35, oxblood_leather, orange, darkwood, buckle_col=yellow[3])
    draw_boot_in_cubby(img, 16, 35, oxblood_leather, orange, darkwood, buckle_col=yellow[3])

    return img


def draw_mountain_barber_chair():
    """Draw fa-dwarven-mountain-back-barber-chair (32x48): 3/4 top-down angled wooden barber chair."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wood = PAL["wood"]
    red = PAL["red"]
    kawara = PAL["kawara"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadows under the 4 chair legs and angled footrest
    hline(img, 4, 7, 42, pave[0])
    hline(img, 5, 6, 42, ink[0])

    hline(img, 11, 13, 37, pave[0])

    hline(img, 22, 25, 40, pave[0])
    hline(img, 23, 24, 40, ink[0])

    hline(img, 13, 17, 46, pave[0])
    hline(img, 14, 16, 46, ink[0])
    px(img, 17, 45, pave[0])

    # Shadow under footrest plate
    for x in range(19, 30):
        yf_bot = (41 + round((x - 18) * 3 / 4)) if x <= 22 else (44 - round((x - 22) * 5 / 7))
        px(img, x, yf_bot + 2, pave[0])
        if 20 <= x <= 27:
            px(img, x, yf_bot + 1, ink[0])

    # 2. Far chair legs & wooden cross-stretchers (behind seat)
    # Back-far leg peeking behind apron
    for y in range(31, 37):
        px(img, 11, y, wood[0])
        px(img, 12, y, wood[2])
        px(img, 13, y, wood[0])
    hline(img, 11, 13, 36, wood[0])

    # Front-far leg
    for y in range(29, 40):
        px(img, 22, y, wood[0])
        px(img, 23, y, wood[3] if y not in (34, 37) else wood[4])
        px(img, 24, y, wood[1])
        px(img, 25, y, wood[0])
    hline(img, 22, 25, 39, wood[0])

    # Front cross-stretcher connecting front-near leg to front-far leg
    for x in range(17, 23):
        ys = 40 - round((x - 17) * 3 / 5)
        px(img, x, ys - 1, wood[0])
        px(img, x, ys, wood[2])
        px(img, x, ys + 1, wood[0])

    # 3. Far armrest (upper-right side of chair, behind backrest right edge)
    # Vertical wooden front post of far armrest
    for y in range(18, 25):
        px(img, 21, y, wood[0])
        px(img, 22, y, wood[4])
        px(img, 23, y, wood[2])
        px(img, 24, y, wood[0])

    # Padded red leather top & wooden rail of far armrest
    for x in range(15, 24):
        ya = 14 + round((x - 15) * 4 / 8)
        px(img, x, ya - 1, red[0])
        px(img, x, ya, red[4])
        px(img, x, ya + 1, red[3])
        px(img, x, ya + 2, red[0])
        px(img, x, ya + 3, wood[2])
        px(img, x, ya + 4, wood[0])

    # Small brass bolster cap at front tip of far armrest
    px(img, 23, 17, yellow[4])
    px(img, 24, 17, yellow[0])
    px(img, 23, 18, yellow[3])
    px(img, 24, 18, yellow[2])
    px(img, 25, 18, yellow[0])
    px(img, 23, 19, yellow[0])
    px(img, 24, 19, yellow[0])

    # 4. Tall wooden backrest carved with three jagged mountain peaks at top
    # Column-by-column top & bottom profile (x = 3..15)
    # Peaks at x=5 (y=4), x=10 (y=2, tallest), x=14 (y=3); sharp valleys at x=7 (y=8), x=12 (y=7)
    y_top_map = {
        3: 10,
        4: 7,
        5: 4,
        6: 6,
        7: 8,
        8: 6,
        9: 4,
        10: 2,
        11: 4,
        12: 7,
        13: 5,
        14: 3,
        15: 5,
    }
    y_bot_map = {
        3: 26,
        4: 27,
        5: 27,
        6: 26,
        7: 26,
        8: 25,
        9: 24,
        10: 24,
        11: 23,
        12: 22,
        13: 22,
        14: 21,
        15: 20,
    }

    for x in range(3, 16):
        yt = y_top_map[x]
        yb = y_bot_map[x]
        for y in range(yt, yb + 1):
            if x == 3:
                px(img, x, y, wood[0])
            elif x == 4:
                # 3D top-left lit side thickness of wooden backrest frame
                if y == yt or y == yb:
                    px(img, x, y, wood[0])
                else:
                    px(img, x, y, wood[5] if y < 18 else wood[4])
            elif x == 15:
                # Far right wooden post outline & edge
                if y == yt or y == yb or x == 15:
                    px(img, x, y, wood[0] if (y == yt or y == yb or y > yt + 1) else wood[2])
            else:
                # Top carved wooden mountain peak rim (3px thick carved wood crest)
                y_rail = 15 - (x - 5) // 2
                if y == yt:
                    px(img, x, y, wood[0])
                elif y <= yt + 2:
                    # Lit left slopes vs shaded right slopes on the carved wooden peaks
                    is_left_slope = x in (5, 8, 9, 10, 13, 14)
                    if y == yt + 1 and x in (5, 9, 10, 14):
                        px(img, x, y, wood[6])
                    else:
                        px(img, x, y, wood[5] if is_left_slope else wood[3])
                elif x == 5:
                    # Near wooden backrest post front face
                    px(img, x, y, wood[4] if y < 20 else wood[3])
                elif x == 14 and y > y_rail:
                    # Far wooden backrest inner post
                    px(img, x, y, wood[2])
                elif y < y_rail:
                    # Carved slate mountain relief inlaid below the wooden peak crest
                    if x in (5, 8, 9, 10, 13):
                        px(img, x, y, kawara[5] if y == yt + 3 else kawara[4])
                    elif x in (7, 12):
                        px(img, x, y, kawara[1])
                    else:
                        px(img, x, y, kawara[2])
                elif y == y_rail:
                    px(img, x, y, wood[4] if x < 10 else wood[3])
                elif y == y_rail + 1:
                    px(img, x, y, red[0])
                else:
                    # Plush rust-red leather backrest cushion
                    if x <= 7 and y < yb - 1:
                        px(img, x, y, red[4])
                    elif x >= 12 or y >= yb - 1:
                        px(img, x, y, red[2])
                    else:
                        px(img, x, y, red[3])

    # Backrest far post inner wood line & tufted leather buttons
    vline(img, 14, 5, 11, wood[2])
    vline(img, 15, 5, 20, wood[0])
    px(img, 8, 19, red[0])
    px(img, 9, 19, red[4])
    px(img, 11, 17, red[0])
    px(img, 12, 17, red[4])

    # 5. Plush red leather seat cushion (horizontal 3/4 top plane) & wooden seat apron
    for x in range(5, 25):
        y_min = (27 - round((x - 5) * 6 / 9)) if x <= 14 else (21 + round((x - 14) * 4 / 10))
        y_max = (27 + round((x - 5) * 4 / 10)) if x <= 15 else (31 - round((x - 15) * 6 / 9))

        # Top outline along back-far edge where seat extends past backrest
        if x > 14:
            px(img, x, y_min - 1, red[0])

        for y in range(y_min, y_max + 1):
            if y == y_min and x <= 14:
                px(img, x, y, red[1])
            elif y <= y_min + 2 and x <= 18:
                px(img, x, y, red[4])
            elif y >= y_max - 1 or x >= 21:
                px(img, x, y, red[2])
            else:
                px(img, x, y, red[3])

        # Cushion vertical thickness roll + carved wooden seat apron below y_max
        if x <= 15:
            px(img, x, y_max + 1, red[0] if x == 5 else red[2])
            px(img, x, y_max + 2, red[0])
            tack = x in (8, 11)
            px(img, x, y_max + 3, yellow[3] if tack else wood[4])
            px(img, x, y_max + 4, wood[3])
            px(img, x, y_max + 5, wood[0])
        else:
            px(img, x, y_max + 1, red[2])
            px(img, x, y_max + 2, red[0] if x == 24 else red[1])
            px(img, x, y_max + 3, red[0])
            tack = x in (18, 21)
            px(img, x, y_max + 4, yellow[2] if tack else wood[2])
            px(img, x, y_max + 5, wood[1])
            px(img, x, y_max + 6, wood[0])

    # Specular sheen & tufted dimples on the horizontal red leather seat top plane
    px(img, 11, 24, red[5])
    px(img, 12, 24, red[5])
    px(img, 13, 25, red[1])
    px(img, 14, 25, red[4])
    px(img, 17, 26, red[1])
    px(img, 18, 26, red[4])

    # 6. Near wooden chair legs & near side stretcher bar
    # Back-near leg (x=4..6, y=28..41)
    for y in range(28, 42):
        px(img, 3, y, wood[0])
        px(img, 4, y, wood[5] if y in (34, 38) else wood[4])
        px(img, 5, y, wood[3])
        px(img, 6, y, wood[0])
    hline(img, 3, 6, 41, wood[0])

    # Near wooden side stretcher connecting back-near leg to front-near leg
    for x in range(7, 14):
        ys = 37 + round((x - 7) * 3 / 6)
        px(img, x, ys - 1, wood[0])
        px(img, x, ys, wood[4])
        px(img, x, ys + 1, wood[0])

    # Front-near leg (x=13..16, y=35..45)
    for y in range(35, 46):
        px(img, 13, y, wood[0])
        px(img, 14, y, wood[5] if y in (38, 42) else wood[4])
        px(img, 15, y, wood[2])
        px(img, 16, y, wood[0])
    hline(img, 13, 16, 45, wood[0])

    # 7. Near armrest (foreground overlap showing open space onto red seat below)
    # Front wooden support post of near armrest
    for y in range(24, 31):
        px(img, 13, y, wood[0])
        px(img, 14, y, wood[5])
        px(img, 15, y, wood[3])
        px(img, 16, y, wood[0])

    # Padded red leather top & wooden support rail of near armrest
    for x in range(5, 16):
        ya = 19 + round((x - 5) * 4 / 10)
        if x >= 6:
            px(img, x, ya - 1, red[0])
        px(img, x, ya, red[5] if x in (7, 8) else red[4])
        px(img, x, ya + 1, red[3])
        px(img, x, ya + 2, red[1])
        px(img, x, ya + 3, wood[4] if x > 5 else red[0])
        px(img, x, ya + 4, wood[0])
    vline(img, 4, 19, 22, wood[0])

    # Refined brass bolster cap at front tip of near armrest
    px(img, 15, 22, yellow[5])
    px(img, 16, 22, yellow[3])
    px(img, 17, 22, yellow[0])
    px(img, 15, 23, yellow[3])
    px(img, 16, 23, yellow[2])
    px(img, 17, 23, yellow[0])
    px(img, 15, 24, yellow[0])
    px(img, 16, 24, yellow[0])

    # 8. Barber footrest below (angled brackets + broad slate & brass-trimmed footplate)
    # Support struts extending from lower front legs
    px(img, 17, 41, wood[0])
    px(img, 17, 42, wood[3])
    px(img, 18, 42, wood[3])
    px(img, 17, 43, wood[0])

    px(img, 24, 35, wood[0])
    px(img, 24, 36, wood[2])
    px(img, 25, 35, wood[2])

    # Broad horizontal/tilted footplate top plane (x=18..29)
    for x in range(18, 30):
        y_min = (41 - round((x - 18) * 5 / 7)) if x <= 25 else (36 + round((x - 25) * 3 / 4))
        y_max = (41 + round((x - 18) * 3 / 4)) if x <= 22 else (44 - round((x - 22) * 5 / 7))

        px(img, x, y_min - 1, yellow[0] if x <= 25 else kawara[0])
        for y in range(y_min, y_max + 1):
            if y == y_min:
                px(img, x, y, yellow[4] if x <= 25 else yellow[3])
            elif y == y_max:
                px(img, x, y, yellow[2] if x <= 22 else yellow[1])
            else:
                # Non-slip ridged slate tread top surface
                if (x + y) % 2 == 0:
                    px(img, x, y, kawara[4] if x <= 24 else kawara[3])
                else:
                    px(img, x, y, kawara[2])
        px(img, x, y_max + 1, kawara[0])

    px(img, 17, 41, kawara[0])
    px(img, 30, 39, kawara[0])

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 48):
        raise ValueError(f"{sprite_id}: expected size (32, 48), got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-stone-boot-locker": draw_stone_boot_locker(),
        "fa-dwarven-mountain-back-barber-chair": draw_mountain_barber_chair(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = pathlib.Path(out_dir) / f"{sprite_id}.png"
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()