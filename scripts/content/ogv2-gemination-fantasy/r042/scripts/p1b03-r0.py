import math
import os
from pathlib import Path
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


P = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for cols in P.values() for rgb in cols}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        if len(col) == 4:
            img.putpixel((x, y), col)
        else:
            img.putpixel((x, y), (col[0], col[1], col[2], 255))


def hline(img, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(y0, y1 + 1):
        px(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    draw = ImageDraw.Draw(img)
    rgba = col if len(col) == 4 else (col[0], col[1], col[2], 255)
    draw.rectangle([x0, y0, x1, y1], fill=rgba)


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x},{y})")


def draw_firewood_saddlebag():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cedar = P["cedar"]
    wood = P["wood"]
    white = P["white"]
    cream = P["cream"]
    kinari = P["kinari"]
    steel = P["steel"]
    asphalt = P["asphalt"]

    # Ground contact shadow
    hline(img, 4, 28, 29, asphalt[0])
    px(img, 3, 29, asphalt[1])
    px(img, 29, 29, asphalt[1])
    hline(img, 6, 27, 30, asphalt[1])

    # Back rim and interior cavity of pine kindling box
    hline(img, 3, 28, 9, cedar[0])
    hline(img, 3, 11, 10, cedar[6])
    hline(img, 12, 20, 10, cedar[5])
    hline(img, 21, 28, 10, cedar[4])
    rect(img, 5, 11, 26, 17, wood[1])
    hline(img, 5, 26, 14, wood[0])

    # Left and right box side rims (3/4 top planes)
    vline(img, 2, 10, 27, cedar[0])
    vline(img, 3, 10, 17, cedar[6])
    vline(img, 4, 10, 17, cedar[5])

    vline(img, 27, 10, 17, cedar[4])
    vline(img, 28, 10, 17, cedar[3])
    vline(img, 29, 10, 27, cedar[0])

    # --- LEFT OPEN SIDE (x=5..13): Curled white birch bark ---
    # Curl 1 (back-left tall scroll, x=5..8, y=5..14)
    hline(img, 6, 7, 5, white[0])
    px(img, 5, 6, white[0])
    px(img, 6, 6, white[6])
    px(img, 7, 6, white[5])
    px(img, 8, 6, white[0])
    px(img, 5, 7, white[0])
    px(img, 6, 7, wood[2])
    px(img, 7, 7, cedar[4])
    px(img, 8, 7, white[3])
    px(img, 9, 7, white[0])
    px(img, 5, 8, white[0])
    px(img, 6, 8, white[6])
    px(img, 7, 8, white[5])
    px(img, 8, 8, white[3])
    for y in range(9, 14):
        px(img, 5, y, white[5])
        px(img, 6, y, white[6])
        px(img, 7, y, white[4])
        px(img, 8, y, white[2])
    px(img, 5, 9, white[0])
    px(img, 6, 10, white[1])
    px(img, 7, 10, white[1])

    # Curl 2 (back-mid scroll, x=9..12, y=6..15)
    hline(img, 10, 11, 6, white[0])
    px(img, 9, 7, white[0])
    px(img, 10, 7, white[6])
    px(img, 11, 7, white[4])
    px(img, 12, 7, white[0])
    px(img, 9, 8, white[5])
    px(img, 10, 8, cedar[4])
    px(img, 11, 8, wood[2])
    px(img, 12, 8, white[0])
    px(img, 9, 9, white[6])
    px(img, 10, 9, white[5])
    px(img, 11, 9, white[4])
    px(img, 12, 9, white[2])
    for y in range(10, 15):
        px(img, 9, y, white[2])
        px(img, 10, y, white[6])
        px(img, 11, y, white[4])
        px(img, 12, y, white[2])

    # Curl 3 (front-left wide curled bark sheet, x=5..9, y=11..17)
    hline(img, 6, 8, 11, white[6])
    px(img, 5, 12, white[5])
    px(img, 6, 12, cedar[4])
    px(img, 7, 12, wood[2])
    px(img, 8, 12, kinari[3])
    px(img, 9, 12, white[3])
    for y in range(13, 18):
        px(img, 5, y, white[4])
        px(img, 6, y, white[6])
        px(img, 7, y, white[5])
        px(img, 8, y, white[3])
        px(img, 9, y, white[1])
    px(img, 6, 15, white[1])
    px(img, 7, 15, white[1])
    px(img, 7, 13, white[6])

    # Curl 4 (front-mid bark scroll leaning on central board, x=10..13, y=10..17)
    hline(img, 10, 12, 10, white[5])
    px(img, 10, 11, white[6])
    px(img, 11, 11, wood[2])
    px(img, 12, 11, cedar[4])
    px(img, 13, 11, white[3])
    for y in range(12, 18):
        px(img, 10, y, white[6])
        px(img, 11, y, white[5])
        px(img, 12, y, white[4])
        px(img, 13, y, white[2])
    px(img, 11, 14, white[1])
    px(img, 12, 14, white[1])
    px(img, 10, 16, white[4])

    # --- RIGHT OPEN SIDE (x=18..26): Upright split kindling sticks ---
    # Stick 1 (back-left upright stick, x=18..20, y=5..15)
    hline(img, 19, 20, 4, cedar[0])
    px(img, 18, 5, cedar[0])
    px(img, 19, 5, cream[6])
    px(img, 20, 5, cream[4])
    px(img, 21, 5, cedar[0])
    px(img, 18, 6, cedar[0])
    px(img, 19, 6, cream[5])
    px(img, 20, 6, cedar[5])
    for y in range(7, 15):
        px(img, 18, y, cedar[0] if y <= 9 else wood[1])
        px(img, 19, y, cream[4])
        px(img, 20, y, cedar[4])

    # Stick 2 (tallest center-back split stick, x=21..24, y=3..15)
    hline(img, 22, 23, 3, wood[0])
    px(img, 21, 4, wood[0])
    px(img, 22, 4, cream[6])
    px(img, 23, 4, cream[5])
    px(img, 24, 4, wood[0])
    px(img, 21, 5, wood[0])
    px(img, 22, 5, cream[5])
    px(img, 23, 5, cedar[5])
    px(img, 24, 5, wood[0])
    for y in range(6, 15):
        px(img, 21, y, cedar[0] if y <= 9 else wood[1])
        px(img, 22, y, cream[5] if y < 10 else cream[4])
        px(img, 23, y, cedar[4])
        px(img, 24, y, wood[0] if y <= 9 else wood[2])

    # Stick 3 (back-right split stick, x=24..26, y=5..16)
    hline(img, 25, 26, 5, wood[0])
    px(img, 24, 6, wood[0])
    px(img, 25, 6, cream[5])
    px(img, 26, 6, cedar[5])
    px(img, 27, 6, wood[0])
    px(img, 25, 7, cedar[5])
    px(img, 26, 7, wood[3])
    px(img, 27, 7, wood[0])
    for y in range(8, 16):
        px(img, 24, y, wood[1])
        px(img, 25, y, cedar[4])
        px(img, 26, y, wood[2])
        if y <= 9:
            px(img, 27, y, wood[0])

    # Stick 4 (front-left shorter upright stick, x=18..21, y=8..17)
    hline(img, 19, 20, 8, cedar[0])
    px(img, 18, 9, wood[1])
    px(img, 19, 9, cream[6])
    px(img, 20, 9, cream[4])
    px(img, 21, 9, wood[0])
    px(img, 19, 10, cream[5])
    px(img, 20, 10, cedar[5])
    px(img, 21, 10, wood[1])
    for y in range(11, 18):
        px(img, 18, y, wood[2])
        px(img, 19, y, cream[4])
        px(img, 20, y, cedar[5] if y < 15 else cedar[4])
        px(img, 21, y, wood[1])

    # Stick 5 (front-right upright stick, x=22..26, y=7..17)
    hline(img, 23, 25, 7, wood[0])
    px(img, 22, 8, wood[0])
    px(img, 23, 8, cream[6])
    px(img, 24, 8, cream[4])
    px(img, 25, 8, wood[3])
    px(img, 26, 8, wood[0])
    px(img, 22, 9, wood[1])
    px(img, 23, 9, cream[5])
    px(img, 24, 9, cedar[5])
    px(img, 25, 9, wood[3])
    for y in range(10, 18):
        px(img, 22, y, wood[0] if y < 14 else wood[1])
        px(img, 23, y, cream[4])
        px(img, 24, y, cedar[4])
        px(img, 25, y, wood[3])
        px(img, 26, y, wood[2])

    # --- TALL CENTRAL BOARD WITH OVAL HANDHOLE (x=11..20, y=2..18) ---
    hline(img, 13, 18, 2, cedar[0])
    px(img, 12, 3, cedar[0])
    hline(img, 13, 16, 3, cedar[6])
    hline(img, 17, 18, 3, cedar[5])
    px(img, 19, 3, cedar[0])

    for y in range(4, 12):
        px(img, 11, y, cedar[0])
        hline(img, 12, 15, y, cedar[5])
        hline(img, 16, 18, y, cedar[4])
        px(img, 19, y, cedar[2])
        px(img, 20, y, cedar[0])

    # Corner-clipped 6x4 oval handhole (x=13..18, y=5..8)
    hline(img, 14, 17, 5, cedar[0])
    for y in (6, 7):
        px(img, 13, y, cedar[0])
        for x in range(14, 18):
            px(img, x, y, (0, 0, 0, 0))
        px(img, 18, y, cedar[0])
    hline(img, 14, 17, 8, cedar[0])
    hline(img, 14, 17, 9, cedar[6])

    # Taper of central board into front-to-back center partition
    for y in (12, 13):
        px(img, 12, y, cedar[0])
        hline(img, 13, 15, y, cedar[5])
        hline(img, 16, 17, y, cedar[4])
        px(img, 18, y, cedar[2])
        px(img, 19, y, cedar[0])

    for y in range(14, 18):
        px(img, 13, y, cedar[0])
        px(img, 14, y, cedar[6])
        px(img, 15, y, cedar[5])
        px(img, 16, y, cedar[4])
        px(img, 17, y, cedar[2])
        px(img, 18, y, cedar[0])

    # --- FRONT WALL AND RIM OF PINE BOX (x=2..29, y=17..28) ---
    hline(img, 4, 13, 17, cedar[0])
    hline(img, 18, 27, 17, cedar[0])

    # Front rim top plane
    px(img, 2, 18, cedar[0])
    hline(img, 3, 15, 18, cedar[6])
    hline(img, 16, 26, 18, cedar[5])
    hline(img, 27, 28, 18, cedar[4])
    px(img, 29, 18, cedar[0])

    # Upper front pine plank (y=19..22)
    for y in range(19, 23):
        px(img, 2, y, cedar[0])
        hline(img, 3, 4, y, cedar[5])
        hline(img, 5, 13, y, cedar[5] if y == 19 else cedar[4])
        px(img, 14, y, cedar[2])
        hline(img, 15, 16, y, cedar[3])
        px(img, 17, y, cedar[1])
        hline(img, 18, 26, y, cedar[4] if y == 19 else cedar[3])
        hline(img, 27, 28, y, cedar[2])
        px(img, 29, y, cedar[0])
    hline(img, 7, 11, 20, cedar[5])
    hline(img, 20, 24, 21, cedar[2])
    px(img, 4, 21, steel[3])
    px(img, 27, 21, steel[2])

    # Plank seam (y=23)
    px(img, 2, 23, cedar[0])
    hline(img, 3, 14, 23, cedar[2])
    hline(img, 15, 28, 23, cedar[1])
    px(img, 29, 23, cedar[0])

    # Lower front pine plank (y=24..27)
    for y in range(24, 28):
        px(img, 2, y, cedar[0])
        hline(img, 3, 4, y, cedar[4])
        hline(img, 5, 13, y, cedar[4] if y < 27 else cedar[3])
        px(img, 14, y, cedar[2])
        hline(img, 15, 16, y, cedar[3] if y < 27 else cedar[2])
        px(img, 17, y, cedar[1])
        hline(img, 18, 26, y, cedar[3] if y < 27 else cedar[2])
        hline(img, 27, 28, y, cedar[2] if y < 26 else cedar[1])
        px(img, 29, y, cedar[0])
    hline(img, 5, 12, 24, cedar[5])
    hline(img, 19, 24, 24, cedar[4])
    hline(img, 8, 12, 26, cedar[3])
    px(img, 4, 26, steel[3])
    px(img, 27, 26, steel[2])

    # Bottom outline
    hline(img, 3, 28, 28, cedar[0])
    return img


def draw_corked_flask(img, x0, top_y, rim_bottom_y, left_shadow=False):
    floorwood = P["floorwood"]
    cedar = P["cedar"]
    glass = P["glass"]
    blue = P["blue"]

    # Cork stopper (4px top, 6px cylinder with outline)
    hline(img, x0 + 4, x0 + 7, top_y, floorwood[0])
    px(img, x0 + 3, top_y + 1, floorwood[0])
    px(img, x0 + 4, top_y + 1, floorwood[5])
    px(img, x0 + 5, top_y + 1, floorwood[5])
    px(img, x0 + 6, top_y + 1, cedar[5])
    px(img, x0 + 7, top_y + 1, floorwood[4])
    px(img, x0 + 8, top_y + 1, floorwood[0])

    px(img, x0 + 3, top_y + 2, floorwood[0])
    px(img, x0 + 4, top_y + 2, floorwood[4])
    px(img, x0 + 5, top_y + 2, floorwood[3])
    px(img, x0 + 6, top_y + 2, floorwood[2])
    px(img, x0 + 7, top_y + 2, floorwood[3])
    px(img, x0 + 8, top_y + 2, floorwood[0])

    # Flared glass mouth lip & neck
    gy = top_y + 3
    px(img, x0 + 2, gy, glass[0])
    px(img, x0 + 3, gy, glass[6])
    px(img, x0 + 4, gy, glass[6])
    px(img, x0 + 5, gy, glass[5])
    px(img, x0 + 6, gy, glass[4])
    px(img, x0 + 7, gy, glass[3])
    px(img, x0 + 8, gy, glass[2])
    px(img, x0 + 9, gy, glass[0])

    px(img, x0 + 2, gy + 1, glass[0])
    px(img, x0 + 3, gy + 1, glass[5])
    px(img, x0 + 4, gy + 1, glass[4])
    px(img, x0 + 5, gy + 1, glass[4])
    px(img, x0 + 6, gy + 1, glass[3])
    px(img, x0 + 7, gy + 1, glass[2])
    px(img, x0 + 8, gy + 1, glass[1])
    px(img, x0 + 9, gy + 1, glass[0])

    px(img, x0 + 3, gy + 2, glass[0])
    px(img, x0 + 4, gy + 2, glass[5])
    px(img, x0 + 5, gy + 2, glass[3])
    px(img, x0 + 6, gy + 2, glass[2])
    px(img, x0 + 7, gy + 2, glass[1])
    px(img, x0 + 8, gy + 2, glass[0])

    # Thick blue wool wrap starting at neck collar over broad shoulders
    wy = top_y + 6
    # Rolled wool collar
    px(img, x0 + 2, wy, blue[0])
    px(img, x0 + 3, wy, blue[5])
    px(img, x0 + 4, wy, blue[5])
    px(img, x0 + 5, wy, blue[4])
    px(img, x0 + 6, wy, blue[4])
    px(img, x0 + 7, wy, blue[3])
    px(img, x0 + 8, wy, blue[2])
    px(img, x0 + 9, wy, blue[0])

    # Collar seam crease + upper shoulder flare
    px(img, x0 + 1, wy + 1, blue[0])
    px(img, x0 + 2, wy + 1, blue[4])
    px(img, x0 + 3, wy + 1, blue[3])
    px(img, x0 + 4, wy + 1, blue[3])
    px(img, x0 + 5, wy + 1, blue[2])
    px(img, x0 + 6, wy + 1, blue[2])
    px(img, x0 + 7, wy + 1, blue[2])
    px(img, x0 + 8, wy + 1, blue[1])
    px(img, x0 + 9, wy + 1, blue[1])
    px(img, x0 + 10, wy + 1, blue[0])

    # Rounded top-lit wool shoulder plane
    px(img, x0 + 1, wy + 2, blue[0])
    px(img, x0 + 2, wy + 2, blue[5])
    px(img, x0 + 3, wy + 2, blue[5])
    px(img, x0 + 4, wy + 2, blue[5])
    px(img, x0 + 5, wy + 2, blue[4])
    px(img, x0 + 6, wy + 2, blue[4])
    px(img, x0 + 7, wy + 2, blue[3])
    px(img, x0 + 8, wy + 2, blue[2])
    px(img, x0 + 9, wy + 2, blue[1])
    px(img, x0 + 10, wy + 2, blue[0])

    # Full 12px broad flask body wrapped in knitted blue wool
    base_shades = [3, 4, 5, 4, 4, 3, 3, 2, 2, 1]
    for y in range(wy + 3, rim_bottom_y + 1):
        px(img, x0, y, blue[0])
        px(img, x0 + 11, y, blue[0])
        rel_y = y - (wy + 3)
        for dx in range(1, 11):
            s = base_shades[dx - 1]
            if rel_y == 0 and 2 <= dx <= 5:
                s = min(5, s + 1)
            # Curved horizontal wool knit ribs
            curve_y = rel_y - (1 if 3 <= dx <= 8 else 0)
            if curve_y % 3 == 1:
                if (dx + curve_y) % 2 == 0:
                    s = min(5, s + 1)
                else:
                    s = max(1, s - 1)
            if left_shadow and dx == 1:
                s = 2
            px(img, x0 + dx, y, blue[s])


def draw_wool_wrapped_flasks():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    straw = P["straw"]
    wood = P["wood"]
    asphalt = P["asphalt"]

    # Ground contact shadow
    hline(img, 5, 27, 29, asphalt[0])
    hline(img, 7, 25, 30, asphalt[1])

    # Back rim and interior shadow of low wicker carrier
    hline(img, 4, 27, 15, straw[0])
    rect(img, 4, 16, 27, 20, wood[0])
    for x in (3, 28):
        px(img, x, 16, straw[0])
        px(img, x, 17, straw[3] if x == 3 else straw[2])
        px(img, x, 18, straw[4] if x == 3 else straw[1])

    # Left taller flask (x=4..15, cork top at y=2)
    draw_corked_flask(img, 4, 2, 21, left_shadow=False)
    # Right shorter flask (x=16..27, cork top at y=6 -> uneven heights)
    draw_corked_flask(img, 16, 6, 21, left_shadow=True)

    # Woven side-ear loop handles on low wicker carrier
    for y in range(19, 22):
        px(img, 1, y, straw[0])
        px(img, 30, y, straw[0])
    px(img, 2, 18, straw[0])
    px(img, 2, 19, straw[5])
    px(img, 2, 20, straw[0])
    px(img, 2, 21, straw[4])
    px(img, 2, 22, straw[0])

    px(img, 29, 18, straw[0])
    px(img, 29, 19, straw[3])
    px(img, 29, 20, straw[0])
    px(img, 29, 21, straw[2])
    px(img, 29, 22, straw[0])

    # Curved 3/4 braided front rim of low wicker carrier (y=19..21)
    for x in range(3, 29):
        rim_y = 19 if (x < 7 or x > 24) else 20
        px(img, x, rim_y - 1, straw[0])
        # Braided reed twist
        twist = (x // 2) % 2
        if x < 12:
            c_top = straw[5] if twist == 0 else straw[4]
            c_bot = straw[4] if twist == 0 else straw[3]
        elif x < 21:
            c_top = straw[4] if twist == 0 else straw[3]
            c_bot = straw[3] if twist == 0 else straw[2]
        else:
            c_top = straw[3] if twist == 0 else straw[2]
            c_bot = straw[2] if twist == 0 else straw[1]
        px(img, x, rim_y, c_top)
        px(img, x, rim_y + 1, c_bot)
        px(img, x, rim_y + 2, straw[1] if x < 18 else straw[0])
    vline(img, 2, 17, 25, straw[0])
    vline(img, 29, 17, 25, straw[0])

    # Low woven wicker carrier body (y=22..28)
    for y in range(22, 28):
        x_left = 3 if y < 26 else 4
        x_right = 28 if y < 26 else 27
        px(img, x_left - 1, y, straw[0])
        px(img, x_right + 1, y, straw[0])
        for x in range(x_left, x_right + 1):
            # Keep braided rim recess row intact where rim dips in center
            if y == 22 and 7 <= x <= 24:
                continue
            cell = ((x + (y % 2) * 2) // 3) % 2
            is_gap = (x + y * 2) % 3 == 0
            if x < 11:
                col = straw[2] if is_gap else (straw[5] if cell == 0 else straw[4])
            elif x < 21:
                col = straw[1] if is_gap else (straw[4] if cell == 0 else straw[3])
            else:
                col = straw[0] if is_gap else (straw[3] if cell == 0 else straw[2])
            if y == 27:
                col = straw[2] if x < 14 and not is_gap else straw[1]
            px(img, x, y, col)

    hline(img, 5, 26, 28, straw[0])
    px(img, 4, 27, straw[0])
    px(img, 27, 27, straw[0])
    return img


def draw_rain_cape_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    yellow = P["yellow"]
    wood = P["wood"]
    cedar = P["cedar"]
    cream = P["cream"]
    steel = P["steel"]
    asphalt = P["asphalt"]

    # Ground contact shadow under parted pointed hems and stump roots
    hline(img, 7, 24, 29, asphalt[0])
    hline(img, 8, 11, 30, asphalt[1])
    hline(img, 13, 18, 30, asphalt[1])
    hline(img, 20, 23, 30, asphalt[1])

    # Stump bark body & flared root base exposed in front center
    for y in range(14, 28):
        for x in range(10, 22):
            if x in (13, 15):
                col = wood[4] if y < 26 else wood[3]
            elif x in (14, 17):
                col = wood[1]
            elif x < 16:
                col = wood[3]
            elif x < 19:
                col = wood[2]
            else:
                col = wood[1]
            px(img, x, y, col)
    # Root flare base at y=28
    hline(img, 11, 14, 28, wood[0])
    hline(img, 17, 20, 28, wood[0])
    px(img, 15, 27, wood[0])
    px(img, 16, 27, wood[0])
    px(img, 15, 28, asphalt[0])
    px(img, 16, 28, asphalt[0])

    # Left half of yellow waxcloth cape (y -> (x_min, x_max)), ending in pointed hem at (9, 28)
    left_spans = {
        7: (5, 7),
        8: (5, 7),
        9: (4, 7),
        10: (4, 8),
        11: (4, 9),
        12: (3, 11),
        13: (3, 13),
        14: (3, 15),
        15: (3, 15),
        16: (3, 15),
        17: (2, 14),
        18: (2, 14),
        19: (2, 13),
        20: (2, 13),
        21: (2, 12),
        22: (3, 12),
        23: (4, 11),
        24: (5, 11),
        25: (6, 11),
        26: (7, 10),
        27: (8, 10),
        28: (9, 9),
    }

    # Cast overhang shadow from parted cape edges onto exposed stump bark
    for y in range(16, 28):
        lx1 = left_spans[y][1]
        rx0 = 31 - lx1
        px(img, lx1 + 1, y, wood[0])
        if lx1 + 2 < rx0:
            px(img, lx1 + 2, y, wood[1])
        px(img, rx0 - 1, y, wood[0])

    # Draw left and right yellow waxcloth cape halves
    all_ys = sorted(left_spans.keys())
    for side in (0, 1):
        spans = (
            left_spans
            if side == 0
            else {y: (31 - x1, 31 - x0) for y, (x0, x1) in left_spans.items()}
        )
        for y in all_ys:
            x0, x1 = spans[y]
            for x in range(x0, x1 + 1):
                # Boundary check for dark ochre self-outline
                is_edge = (
                    x == x0
                    or x == x1
                    or (y - 1 not in spans)
                    or not (spans[y - 1][0] <= x <= spans[y - 1][1])
                    or (y + 1 not in spans)
                    or not (spans[y + 1][0] <= x <= spans[y + 1][1])
                )
                if is_edge:
                    px(img, x, y, yellow[0])
                    continue

                if side == 0:
                    # Top-left lit waxcloth with glossy fold crests
                    col = yellow[4]
                    if x <= x0 + 2 and y <= 20:
                        col = yellow[5]
                    # Diagonal drape fold valley & waxcloth sheen crest
                    fold_d = (x - 8) * 3 + (y - 16)
                    if -2 <= fold_d <= 0:
                        col = yellow[2] if y > 18 else yellow[3]
                    elif 2 <= fold_d <= 4:
                        col = yellow[5]
                    elif x == x1 - 1 and y >= 16:
                        col = yellow[5] if y < 23 else yellow[4]
                else:
                    # Right shaded waxcloth side with one sheen pleat
                    col = yellow[3] if x < x1 - 2 else yellow[2]
                    if x == x1 - 1 and y >= 14:
                        col = yellow[1]
                    fold_d = (23 - x) * 3 + (y - 16)
                    if -2 <= fold_d <= 0:
                        col = yellow[1] if y > 18 else yellow[2]
                    elif 2 <= fold_d <= 4:
                        col = yellow[5] if y < 19 else yellow[4]
                    elif x == x0 + 1 and y >= 16:
                        col = yellow[3]
                px(img, x, y, col)

    # Small metal toggle clasp where the cape fastens before parting
    px(img, 15, 15, steel[5])
    px(img, 16, 15, steel[2])
    px(img, 15, 16, yellow[0])
    px(img, 16, 16, yellow[0])

    # Exposed round sawn wood top of the stump seat (3/4 ellipse: x=6..25, y=3..13)
    cx, cy = 15.5, 8.0
    rx_out, ry_out = 9.8, 5.3
    for y in range(3, 14):
        for x in range(6, 26):
            rn = math.hypot((x - cx) / rx_out, (y - cy) / ry_out)
            if rn > 1.0:
                continue
            if rn >= 0.89:
                # Outer bark rim of exposed stump top
                px(img, x, y, wood[0])
            elif rn >= 0.79:
                px(img, x, y, wood[3] if (x + y < 23) else wood[2])
            else:
                # Sawn wood face with concentric growth rings
                lit = (x - cx) + (y - cy) * 1.4 < 1.8
                col = cream[5] if (x - cx) + (y - cy) < -3.0 else (cream[4] if lit else cedar[6])
                if (x - cx) + (y - cy) > 4.5:
                    col = cedar[5]
                if rn < 0.14:
                    col = cedar[3]
                elif 0.33 <= rn <= 0.43 or 0.59 <= rn <= 0.68:
                    col = cedar[4] if lit else cedar[3]
                px(img, x, y, col)

    # Tiny natural radial check crack on exposed sawn wood top
    px(img, 20, 10, wood[2])
    px(img, 21, 11, wood[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-camp-firewood-saddlebag": draw_firewood_saddlebag(),
        "fa-camp-wool-wrapped-flasks": draw_wool_wrapped_flasks(),
        "fa-camp-rain-cape-seat": draw_rain_cape_seat(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()