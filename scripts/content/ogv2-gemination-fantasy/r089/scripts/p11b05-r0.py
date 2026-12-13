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
ALLOWED_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def rect_fill(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def verify_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_spyglass_back_chair():
    """
    32x48 px 3/4 top-down RPG wooden chair with a green leather seat,
    low teak crossbar joining the front legs, and a backrest made of
    two brass spyglasses laid horizontally across the teak uprights.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    W = PAL["wood"]
    Y = PAL["yellow"]
    G = PAL["green"]
    GL = PAL["glass"]
    SH = PAL["asphalt"]

    # 1. Opaque contact shadows under rear and front legs
    hline(img, 7, 11, 39, SH[1])
    hline(img, 8, 11, 40, SH[0])
    put(img, 12, 40, SH[1])

    hline(img, 20, 24, 39, SH[1])
    hline(img, 21, 24, 40, SH[0])
    put(img, 25, 40, SH[1])

    hline(img, 4, 9, 44, SH[1])
    hline(img, 22, 27, 44, SH[1])
    hline(img, 4, 28, 45, SH[1])
    hline(img, 5, 9, 45, SH[0])
    hline(img, 23, 27, 45, SH[0])

    # 2. Rear legs (receding behind seat apron in 3/4 view)
    for y in range(36, 39):
        put(img, 8, y, W[0])
        put(img, 9, y, W[2] if y < 38 else W[1])
        put(img, 10, y, W[0])

        put(img, 21, y, W[0])
        put(img, 22, y, W[1])
        put(img, 23, y, W[0])
    hline(img, 8, 10, 39, W[0])
    hline(img, 21, 23, 39, W[0])

    # 3. Backrest teak uprights (left: x=6..9, right: x=22..25, y=2..22)
    # Finials
    hline(img, 7, 8, 2, W[0])
    put(img, 6, 3, W[0])
    put(img, 7, 3, W[6])
    put(img, 8, 3, W[5])
    put(img, 9, 3, W[0])
    put(img, 6, 4, W[0])
    put(img, 7, 4, W[4])
    put(img, 8, 4, W[2])
    put(img, 9, 4, W[0])

    hline(img, 23, 24, 2, W[0])
    put(img, 22, 3, W[0])
    put(img, 23, 3, W[5])
    put(img, 24, 3, W[4])
    put(img, 25, 3, W[0])
    put(img, 22, 4, W[0])
    put(img, 23, 4, W[3])
    put(img, 24, 4, W[1])
    put(img, 25, 4, W[0])

    # Upright shafts
    for y in range(5, 22):
        put(img, 6, y, W[0])
        put(img, 7, y, W[5] if y < 15 else W[4])
        put(img, 8, y, W[3] if y < 15 else W[2])
        put(img, 9, y, W[0])

        put(img, 22, y, W[0])
        put(img, 23, y, W[4] if y < 15 else W[3])
        put(img, 24, y, W[2] if y < 15 else W[1])
        put(img, 25, y, W[0])

    # Drop shadows from horizontal spyglasses onto uprights
    for sy in (11, 19):
        put(img, 7, sy, W[2])
        put(img, 8, sy, W[1])
        put(img, 23, sy, W[1])
        put(img, 24, sy, W[1])

    # 4. Two horizontal stepped brass spyglasses serving as backrest slats
    # Upper spyglass (y=5..10): wide objective hood on left (x=3..13) tapering right (x=14..28)
    vline(img, 3, 6, 9, Y[0])
    # Sideways objective glass sliver at x=4 (facing left, never facing viewer)
    put(img, 4, 5, Y[0])
    put(img, 4, 6, GL[6])
    put(img, 4, 7, GL[4])
    put(img, 4, 8, GL[2])
    put(img, 4, 9, GL[1])
    put(img, 4, 10, Y[0])

    # Sunshade & main brass barrel (x=5..13, 6px tall)
    for x in range(5, 14):
        put(img, x, 5, Y[0])
        put(img, x, 10, Y[0])
        if x in (5, 13):
            col = (Y[5], Y[4], Y[2], Y[1])
        elif x == 7:
            col = (Y[3], Y[2], Y[1], Y[0])
        else:
            col = (Y[4], Y[3], Y[2], Y[1])
        put(img, x, 6, col[0])
        put(img, x, 7, col[1])
        put(img, x, 8, col[2])
        put(img, x, 9, col[3])

    # Middle drawtube (x=14..20, 4px tall: y=6..9)
    for x in range(14, 21):
        put(img, x, 6, Y[0])
        put(img, x, 9, Y[0])
        if x == 14:
            put(img, x, 7, Y[3])
            put(img, x, 8, Y[1])
        elif x == 20:
            put(img, x, 7, Y[5])
            put(img, x, 8, Y[3])
        else:
            put(img, x, 7, Y[4])
            put(img, x, 8, Y[2])

    # Thin inner drawtube (x=21..26, 3px tall: y=7..9)
    for x in range(21, 27):
        put(img, x, 7, Y[0])
        put(img, x, 8, Y[3] if x == 21 else Y[4])
        put(img, x, 9, Y[0])

    # Brass mounting saddle clamping thin tube to right upright (x=23..24)
    for x in (23, 24):
        put(img, x, 6, Y[0])
        put(img, x, 7, Y[3])
        put(img, x, 8, Y[5] if x == 23 else Y[4])
        put(img, x, 9, Y[1])
        put(img, x, 10, Y[0])
    # Brass clamp strap on left upright (x=8)
    put(img, 8, 6, Y[2])
    put(img, 8, 7, Y[5])
    put(img, 8, 8, Y[1])
    put(img, 8, 9, Y[0])

    # Eyepiece flare on right end (x=27..28, y=6..9)
    put(img, 27, 6, Y[0])
    put(img, 27, 7, Y[5])
    put(img, 27, 8, Y[2])
    put(img, 27, 9, Y[0])
    vline(img, 28, 7, 8, Y[0])

    # Lower spyglass (y=13..18): reversed horizontally (eyepiece left x=3..4, wide bell right x=18..28)
    vline(img, 3, 15, 16, Y[0])
    put(img, 4, 14, Y[0])
    put(img, 4, 15, Y[5])
    put(img, 4, 16, Y[2])
    put(img, 4, 17, Y[0])

    # Thin inner drawtube (x=5..10, y=15..17)
    for x in range(5, 11):
        put(img, x, 15, Y[0])
        put(img, x, 16, Y[3] if x == 10 else Y[4])
        put(img, x, 17, Y[0])

    # Brass mounting saddle on left upright (x=7..8)
    for x in (7, 8):
        put(img, x, 14, Y[0])
        put(img, x, 15, Y[3])
        put(img, x, 16, Y[5] if x == 7 else Y[4])
        put(img, x, 17, Y[1])
        put(img, x, 18, Y[0])

    # Middle drawtube (x=11..17, y=14..17)
    for x in range(11, 18):
        put(img, x, 14, Y[0])
        put(img, x, 17, Y[0])
        if x == 11:
            put(img, x, 15, Y[5])
            put(img, x, 16, Y[3])
        elif x == 17:
            put(img, x, 15, Y[3])
            put(img, x, 16, Y[1])
        else:
            put(img, x, 15, Y[4])
            put(img, x, 16, Y[2])

    # Main brass barrel & sunshade on right (x=18..26, y=13..18)
    for x in range(18, 27):
        put(img, x, 13, Y[0])
        put(img, x, 18, Y[0])
        if x == 18:
            col = (Y[5], Y[4], Y[2], Y[1])
        elif x == 24:
            col = (Y[3], Y[2], Y[1], Y[0])
        else:
            col = (Y[4], Y[3], Y[2], Y[1])
        put(img, x, 14, col[0])
        put(img, x, 15, col[1])
        put(img, x, 16, col[2])
        put(img, x, 17, col[3])

    # Brass clamp strap on right upright (x=23)
    put(img, 23, 14, Y[2])
    put(img, 23, 15, Y[5])
    put(img, 23, 16, Y[1])
    put(img, 23, 17, Y[0])

    # Sideways objective glass sliver at x=27 (facing right)
    put(img, 27, 13, Y[0])
    put(img, 27, 14, GL[5])
    put(img, 27, 15, GL[3])
    put(img, 27, 16, GL[2])
    put(img, 27, 17, GL[1])
    put(img, 27, 18, Y[0])
    vline(img, 28, 14, 17, Y[0])

    # 5. Square green leather seat in 3/4 top-down perspective (y=21..33, x=5..26)
    # Back outline & corner post sockets at y=21
    hline(img, 9, 22, 21, G[0])
    put(img, 6, 21, W[0])
    put(img, 7, 21, W[4])
    put(img, 8, 21, W[2])
    put(img, 9, 21, W[0])
    put(img, 22, 21, W[0])
    put(img, 23, 21, W[3])
    put(img, 24, 21, W[1])
    put(img, 25, 21, W[0])

    # Side outlines of green seat cushion
    vline(img, 5, 22, 32, G[0])
    vline(img, 26, 22, 32, G[0])

    # Top plane of green leather seat (y=22..30, x=6..25)
    for y in range(22, 30):
        for x in range(6, 26):
            if x + y <= 43:
                c = G[3]
            elif x >= 25 and y >= 25:
                c = G[1]
            else:
                c = G[2]
            put(img, x, y, c)

    # Top-left leather sheen highlights
    hline(img, 7, 15, 22, G[4])
    hline(img, 6, 10, 23, G[4])
    vline(img, 6, 24, 27, G[4])
    put(img, 7, 23, G[5])
    put(img, 8, 23, G[5])

    # Tailored inset welt seam on leather cushion top (clean square border, no eye-like dots)
    for x in range(8, 24):
        put(img, x, 24, G[2] if x < 17 else G[1])
        put(img, x, 28, G[1])
    for y in range(25, 28):
        put(img, 8, y, G[2])
        put(img, 23, y, G[1])
    hline(img, 9, 16, 25, G[4])
    hline(img, 9, 13, 26, G[3])

    # Rounded front bolster highlight & vertical front thickness of cushion (y=30..33)
    for x in range(6, 26):
        if x < 15:
            put(img, x, 30, G[4])
        elif x < 23:
            put(img, x, 30, G[3])
        else:
            put(img, x, 30, G[2])
        put(img, x, 31, G[2] if x < 15 else G[1])
        put(img, x, 32, G[2] if x < 8 else G[1])

    # Brass-tacked upholstery seam at y=33
    hline(img, 5, 26, 33, G[0])
    for tx in (7, 10, 13, 16, 19, 22, 24):
        tack_col = Y[4] if tx <= 13 else (Y[3] if tx <= 19 else Y[2])
        put(img, tx, 33, tack_col)

    # 6. Teak wooden seat apron (y=34..36), front legs (y=35..44), and low teak crossbar (y=39..42)
    put(img, 5, 34, W[0])
    put(img, 26, 34, W[0])
    for x in range(6, 26):
        put(img, x, 34, W[4] if x < 16 else (W[3] if x < 24 else W[2]))

    put(img, 5, 35, W[0])
    put(img, 26, 35, W[0])
    for x in range(6, 26):
        put(img, x, 35, W[3] if x < 16 else W[2])
    put(img, 6, 35, W[5])
    put(img, 7, 35, W[4])
    put(img, 24, 35, W[4])
    put(img, 25, 35, W[2])

    hline(img, 8, 23, 36, W[0])

    # Front-left leg (x=5..8, y=36..44)
    for y in range(36, 44):
        put(img, 5, y, W[0])
        put(img, 6, y, W[5] if y < 42 else W[4])
        put(img, 7, y, W[3] if y < 43 else W[2])
        put(img, 8, y, W[0])
    hline(img, 5, 8, 44, W[0])

    # Front-right leg (x=23..26, y=36..44)
    for y in range(36, 44):
        put(img, 23, y, W[0])
        put(img, 24, y, W[4] if y < 42 else W[3])
        put(img, 25, y, W[2] if y < 43 else W[1])
        put(img, 26, y, W[0])
    hline(img, 23, 26, 44, W[0])

    # Low teak crossbar joining front legs (x=8..23, y=39..42)
    hline(img, 9, 22, 39, W[0])
    put(img, 8, 40, W[3])
    for x in range(9, 23):
        put(img, x, 40, W[5] if x < 17 else W[4])
    put(img, 23, 40, W[2])

    put(img, 8, 41, W[2])
    for x in range(9, 23):
        put(img, x, 41, W[3] if x < 16 else W[2])
    put(img, 23, 41, W[1])
    hline(img, 9, 22, 42, W[0])

    return img


def draw_pirate_ruffled_shirt_hamper():
    """
    32x32 px 3/4 top-down woven wicker laundry hamper with its lid off
    (showing dark open top interior on the left), and an asymmetric white
    ruffled pirate shirt draped over the right side with one puffy sleeve
    and flared ruffled cuff hanging down.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    C = PAL["cedar"]
    W = PAL["wood"]
    DW = PAL["darkwood"]
    WH = PAL["white"]
    CR = PAL["cream"]
    YL = PAL["yellow"]
    SH = PAL["asphalt"]

    # 1. Opaque ground contact shadow (shifted slightly right for top-left light & hanging sleeve)
    hline(img, 4, 27, 28, SH[1])
    hline(img, 6, 25, 28, SH[0])
    hline(img, 4, 27, 29, SH[1])
    hline(img, 5, 24, 29, SH[0])

    # 2. Lidless woven wicker laundry hamper (x=3..25, y=5..28)
    # Open top plane & braided rim (y=5..13, 37.5% of hamper height)
    hline(img, 5, 15, 5, C[0])
    hline(img, 16, 23, 5, W[0])

    put(img, 4, 6, C[0])
    for x in range(5, 24):
        twist = (x - 5) % 3
        if x < 16:
            col = C[6] if twist == 1 else (C[5] if twist == 0 else C[4])
        else:
            col = C[5] if twist == 1 else (C[4] if twist == 0 else C[3])
        put(img, x, 6, col)
    put(img, 24, 6, W[0])

    # Rim side walls & open dark hollow interior (y=7..11)
    for y in range(7, 12):
        put(img, 3, y, C[0])
        put(img, 4, y, C[6] if y % 2 == 1 else C[5])
        put(img, 5, y, C[5] if y % 2 == 0 else C[4])
        put(img, 6, y, W[0])

        put(img, 22, y, W[0])
        put(img, 23, y, C[4] if y % 2 == 1 else C[3])
        put(img, 24, y, C[3] if y % 2 == 0 else C[2])
        put(img, 25, y, W[0])

        for x in range(7, 22):
            if y == 7:
                put(img, x, y, W[0])
            elif y in (8, 9):
                # Shaded inner wicker back wall inside open hamper cavity
                brick = ((x + (y % 2) * 2) % 4)
                if x < 9:
                    put(img, x, y, W[0] if brick == 0 else DW[1])
                else:
                    put(img, x, y, W[1] if brick in (1, 2) else C[0])
            elif y == 10:
                put(img, x, y, DW[1] if x > 9 else DW[0])
            else:
                put(img, x, y, DW[0])

    # Braided front rim lip (y=12..13) & under-rim shadow groove (y=14)
    put(img, 4, 12, C[0])
    for x in range(5, 24):
        twist = (x - 5) % 3
        if x < 16:
            col = C[6] if twist in (0, 1) else C[4]
        else:
            col = C[5] if twist in (0, 1) else C[3]
        put(img, x, 12, col)
    put(img, 24, 12, W[0])

    put(img, 3, 13, C[0])
    for x in range(4, 25):
        twist = (x - 4) % 3
        if x < 15:
            col = C[5] if twist == 0 else (C[4] if twist == 1 else C[2])
        else:
            col = C[4] if twist == 0 else (C[3] if twist == 1 else C[1])
        put(img, x, 13, col)
    put(img, 25, 13, W[0])

    put(img, 4, 14, C[0])
    for x in range(5, 24):
        put(img, x, 14, C[1] if x < 9 else (C[0] if x < 17 else W[0]))
    put(img, 24, 14, W[0])

    # Woven wicker front face (y=15..26, x=4..24)
    for y in range(15, 27):
        put(img, 4, y, C[0] if y < 23 else W[0])
        put(img, 24, y, W[0])
        band = (y - 15) // 2
        sub = (y - 15) % 2
        for x in range(5, 24):
            phase = (x - 5 + (band % 2) * 2) % 4
            if x <= 12:
                hi, mid, lo, gap = C[5], C[4], C[3], C[2]
            elif x <= 17:
                hi, mid, lo, gap = C[4], C[3], C[2], C[1]
            else:
                hi, mid, lo, gap = C[3], C[2], C[1], C[0]

            if x == 5:
                col = C[5] if sub == 0 else C[4]
            elif phase in (0, 1, 2):
                if sub == 0:
                    col = hi if phase == 1 else mid
                else:
                    col = mid if phase == 1 else lo
            else:
                col = gap if sub == 0 else lo
            put(img, x, y, col)

    # Braided wicker base trim (y=27..28)
    put(img, 4, 27, W[0])
    for x in range(5, 24):
        even = (x % 2 == 0)
        if x < 14:
            col = C[4] if even else C[3]
        elif x < 19:
            col = C[3] if even else C[2]
        else:
            col = C[2] if even else C[1]
        put(img, x, 27, col)
    put(img, 24, 27, W[0])
    hline(img, 5, 23, 28, W[0])

    # 3. Asymmetric white ruffled pirate shirt overlay (x=12..29, y=4..26)
    # Draped over right half of open hamper with collar/jabot on upper-right front
    # and ONE puffy sleeve + cinched wrist + broad flared ruffled cuff hanging down right side.
    shirt_map = {
        4: (16, "WWWWWW"),
        5: (15, "WffededW"),
        6: (14, "WffecefedcW"),
        7: (14, "WfedadffedcbW"),
        8: (13, "Wffevledbffe" "dcbW"),
        9: (13, "Wfeclvfeae" "ffedcW"),
        10: (13, "WedavlecW" "efedcbW"),
        11: (12, "Wfebf" "ecfd" "aefdecbW"),
        12: (12, "Wffce" "fbec" "Wdec" "dcbW"),
        13: (12, "Wedaf" "e" "adb" "Wefe" "cdbW"),
        14: (12, "Wfebe" "db" "cW" "Wffe" "bdcbW"),
        15: (13, "Wfdaf" "dbW" "Wfec" "edcbW"),
        16: (13, "WecW" "ecW." "Wfeb" "edbaW"),
        17: (14, "WW.WW..." "Wedb" "dcbaW"),
        18: (21, "Weda" "dcabW"),
        19: (21, "Wdcb" "cbaW"),
        20: (22, "WfgdbW"),
        21: (22, "WdbcaW"),
        22: (21, "Wfeb" "edbW"),
        23: (20, "Wfea" "fdadbW"),
        24: (20, "Wfda" "edacbW"),
        25: (20, "WecW" "ecWcaW"),
        26: (21, "WW.WW.WW"),
    }

    token_color = {
        "W": WH[0],
        "a": WH[1],
        "b": WH[2],
        "c": WH[3],
        "d": WH[4],
        "e": WH[5],
        "f": WH[6],
        "l": CR[5],
        "v": CR[0],
        "g": YL[3],
    }

    shirt_coords = set()
    for y, (sx, row_str) in shirt_map.items():
        for i, ch in enumerate(row_str):
            if ch != ".":
                shirt_coords.add((sx + i, y))

    # Darken wicker directly adjacent/under the draped shirt for crisp 3D cast shadow
    px = img.load()
    wicker_rgb = {c[:3] for c in C} | {c[:3] for c in W}
    for y in range(13, 28):
        for x in range(11, 24):
            if (x, y) in shirt_coords:
                continue
            r, g, b, a = px[x, y]
            if a == 255 and (r, g, b) in wicker_rgb:
                near_shirt = (
                    (x + 1, y) in shirt_coords
                    or (x, y - 1) in shirt_coords
                    or (x - 1, y - 1) in shirt_coords
                    or (x + 1, y - 1) in shirt_coords
                )
                if near_shirt:
                    put(img, x, y, W[0] if x >= 19 else C[0])
                elif (x + 2, y) in shirt_coords or (x, y - 2) in shirt_coords:
                    put(img, x, y, C[0] if x >= 18 else C[1])

    # Paint the white pirate shirt pixels
    for y, (sx, row_str) in shirt_map.items():
        for i, ch in enumerate(row_str):
            if ch != ".":
                put(img, sx + i, y, token_color[ch])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-spyglass-back-chair", (32, 48), draw_spyglass_back_chair),
        ("fa-pirate-ruffled-shirt-hamper", (32, 32), draw_pirate_ruffled_shirt_hamper),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        verify_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()