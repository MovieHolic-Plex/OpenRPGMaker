import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


P = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in P.values() for c in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_saddleblock():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    maple = P["maple"]
    wood = P["wood"]
    ink = P["ink"]

    # Contact shadows under the two splayed slab feet
    hline(img, 2, 5, 14, ink[0])
    px(img, 1, 14, ink[1])
    hline(img, 10, 13, 14, ink[0])
    px(img, 14, 14, ink[1])

    # Broad oval burgundy leather tread (3/4 top plane: y=2..6, x=1..14)
    hline(img, 4, 11, 2, maple[0])

    hline(img, 2, 3, 3, maple[0])
    hline(img, 4, 5, 3, maple[5])
    hline(img, 6, 7, 3, maple[4])
    hline(img, 8, 10, 3, maple[3])
    px(img, 11, 3, maple[2])
    hline(img, 12, 13, 3, maple[0])

    px(img, 1, 4, maple[0])
    px(img, 2, 4, maple[3])
    hline(img, 3, 6, 4, maple[4])
    hline(img, 7, 10, 4, maple[3])
    hline(img, 11, 12, 4, maple[2])
    px(img, 13, 4, maple[1])
    px(img, 14, 4, maple[0])

    px(img, 1, 5, maple[0])
    hline(img, 2, 3, 5, maple[3])
    hline(img, 4, 7, 5, maple[2])
    hline(img, 8, 12, 5, maple[1])
    px(img, 13, 5, maple[1])
    px(img, 14, 5, maple[0])

    # Front lip of oval leather cushion resting on oak rim (y=6..7)
    px(img, 1, 6, wood[0])
    px(img, 2, 6, wood[6])
    px(img, 3, 6, maple[0])
    hline(img, 4, 11, 6, maple[0])
    px(img, 12, 6, maple[0])
    px(img, 13, 6, wood[3])
    px(img, 14, 6, wood[0])

    px(img, 1, 7, wood[0])
    px(img, 2, 7, wood[5])
    hline(img, 3, 5, 7, wood[6])
    hline(img, 6, 9, 7, wood[5])
    hline(img, 10, 12, 7, wood[4])
    px(img, 13, 7, wood[2])
    px(img, 14, 7, wood[0])

    # Squat oak body waist (y=8) framing the top of the deep front notch
    px(img, 2, 8, wood[0])
    hline(img, 3, 5, 8, wood[5])
    px(img, 6, 8, wood[4])
    hline(img, 7, 8, 8, wood[0])
    px(img, 9, 8, wood[3])
    hline(img, 10, 12, 8, wood[3])
    px(img, 13, 8, wood[0])

    # Two splayed oak slab feet framing the deep front notch (y=9..13)
    # y=9: feet at x=2..6 and x=9..13, deep recessed arch shadow at x=7..8
    px(img, 2, 9, wood[0])
    px(img, 3, 9, wood[6])
    hline(img, 4, 5, 9, wood[5])
    px(img, 6, 9, wood[0])
    hline(img, 7, 8, 9, ink[0])
    px(img, 9, 9, wood[0])
    px(img, 10, 9, wood[2])
    px(img, 11, 9, wood[4])
    px(img, 12, 9, wood[3])
    px(img, 13, 9, wood[0])

    # y=10: feet splay wider to x=1..5 and x=10..14, notch opens to x=6..9
    px(img, 1, 10, wood[0])
    px(img, 2, 10, wood[6])
    hline(img, 3, 4, 10, wood[5])
    px(img, 5, 10, wood[0])
    px(img, 6, 10, ink[0])
    hline(img, 7, 8, 10, ink[1])
    px(img, 9, 10, ink[0])
    px(img, 10, 10, wood[0])
    px(img, 11, 10, wood[2])
    px(img, 12, 10, wood[4])
    px(img, 13, 10, wood[3])
    px(img, 14, 10, wood[0])

    # y=11: splayed slab feet with wood grain texture and open front notch
    px(img, 1, 11, wood[0])
    px(img, 2, 11, wood[5])
    px(img, 3, 11, wood[4])
    px(img, 4, 11, wood[5])
    px(img, 5, 11, wood[0])
    px(img, 6, 11, ink[1])
    px(img, 9, 11, ink[1])
    px(img, 10, 11, wood[0])
    px(img, 11, 11, wood[2])
    px(img, 12, 11, wood[3])
    px(img, 13, 11, wood[2])
    px(img, 14, 11, wood[0])

    # y=12: feet flare outward at base (x=1..4 and x=11..14), wide notch x=5..10
    draw.rectangle([1, 12, 4, 13], fill=wood[0])
    px(img, 2, 12, wood[5])
    px(img, 3, 12, wood[4])
    px(img, 4, 12, wood[0])
    px(img, 5, 12, wood[0])

    draw.rectangle([11, 12, 14, 13], fill=wood[0])
    px(img, 10, 12, wood[0])
    px(img, 11, 12, wood[2])
    px(img, 12, 12, wood[3])
    px(img, 13, 12, wood[2])

    # y=13: grounded slab foot bases
    px(img, 2, 13, wood[3])
    px(img, 3, 13, wood[2])
    px(img, 12, 13, wood[2])
    px(img, 13, 13, wood[1])

    return img


def draw_nursery_soldier():
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    red = P["red"]
    cream = P["cream"]
    blue = P["blue"]
    white = P["white"]
    yellow = P["yellow"]
    kuro = P["kuro"]
    green = P["green"]
    ink = P["ink"]

    # Soft ground contact shadow under the broad green disk (y=30..31)
    px(img, 2, 30, ink[1])
    hline(img, 13, 14, 30, ink[0])
    hline(img, 4, 5, 31, ink[1])
    hline(img, 6, 12, 31, ink[0])

    # Broad green wooden disk in 3/4 top-down perspective (y=23..30, x=1..14)
    hline(img, 3, 12, 23, green[0])

    px(img, 2, 24, green[0])
    hline(img, 3, 4, 24, green[5])
    hline(img, 11, 12, 24, green[3])
    px(img, 13, 24, green[0])

    px(img, 1, 25, green[0])
    hline(img, 2, 4, 25, green[5])
    px(img, 11, 25, green[1])
    hline(img, 12, 13, 25, green[3])
    px(img, 14, 25, green[0])

    px(img, 1, 26, green[0])
    hline(img, 2, 3, 26, green[5])
    px(img, 4, 26, green[4])
    hline(img, 11, 12, 26, green[1])
    px(img, 13, 26, green[3])
    px(img, 14, 26, green[0])

    px(img, 1, 27, green[0])
    hline(img, 2, 4, 27, green[4])
    px(img, 11, 27, green[1])
    hline(img, 12, 13, 27, green[2])
    px(img, 14, 27, green[0])

    px(img, 1, 28, green[0])
    px(img, 2, 28, green[3])
    hline(img, 3, 6, 28, green[4])
    hline(img, 7, 10, 28, green[3])
    hline(img, 11, 13, 28, green[2])
    px(img, 14, 28, green[0])

    # Front rim thickness of green wooden disk
    px(img, 1, 29, green[0])
    px(img, 2, 29, green[1])
    hline(img, 3, 5, 29, green[3])
    hline(img, 6, 9, 29, green[2])
    hline(img, 10, 13, 29, green[1])
    px(img, 14, 29, green[0])

    hline(img, 3, 12, 30, green[0])

    # Painted black wooden legs & boots planted at center of disk (y=22..27)
    for y in (22, 23):
        px(img, 5, y, kuro[0])
        px(img, 6, y, kuro[4])
        px(img, 7, y, kuro[2])
        px(img, 8, y, kuro[0])
        px(img, 9, y, kuro[3])
        px(img, 10, y, kuro[0])

    for y in (24, 25):
        px(img, 5, y, kuro[0])
        px(img, 6, y, kuro[3])
        px(img, 7, y, kuro[2])
        px(img, 8, y, kuro[0])
        px(img, 9, y, kuro[2])
        px(img, 10, y, kuro[0])

    px(img, 5, 26, kuro[0])
    px(img, 6, 26, kuro[5])
    px(img, 7, 26, kuro[3])
    px(img, 8, 26, kuro[0])
    px(img, 9, 26, kuro[3])
    px(img, 10, 26, kuro[0])

    hline(img, 5, 10, 27, kuro[0])

    # Blue painted wooden chest, white crossbelt, and peg arms (y=14..21)
    # y=14: 3/4 shoulder top plane with white crossbelt wrapping over left shoulder
    px(img, 3, 14, blue[0])
    px(img, 4, 14, blue[5])
    hline(img, 5, 6, 14, white[6])
    hline(img, 7, 8, 14, red[2])
    hline(img, 9, 11, 14, blue[4])
    px(img, 12, 14, blue[0])

    # y=15
    px(img, 2, 15, blue[0])
    px(img, 3, 15, blue[5])
    px(img, 4, 15, blue[4])
    px(img, 5, 15, white[6])
    px(img, 6, 15, white[5])
    hline(img, 7, 9, 15, blue[4])
    px(img, 10, 15, blue[3])
    px(img, 11, 15, blue[2])
    px(img, 12, 15, blue[3])
    px(img, 13, 15, blue[0])

    # y=16
    px(img, 2, 16, blue[0])
    px(img, 3, 16, blue[4])
    px(img, 4, 16, blue[0])
    px(img, 5, 16, blue[4])
    px(img, 6, 16, white[6])
    px(img, 7, 16, white[5])
    hline(img, 8, 9, 16, blue[3])
    px(img, 10, 16, blue[2])
    px(img, 11, 16, blue[0])
    px(img, 12, 16, blue[2])
    px(img, 13, 16, blue[0])

    # y=17
    px(img, 2, 17, blue[0])
    px(img, 3, 17, blue[4])
    px(img, 4, 17, blue[0])
    hline(img, 5, 6, 17, blue[3])
    px(img, 7, 17, white[6])
    px(img, 8, 17, white[4])
    px(img, 9, 17, blue[3])
    px(img, 10, 17, blue[2])
    px(img, 11, 17, blue[0])
    px(img, 12, 17, blue[2])
    px(img, 13, 17, blue[0])

    # y=18
    px(img, 2, 18, blue[0])
    px(img, 3, 18, blue[3])
    px(img, 4, 18, blue[0])
    px(img, 5, 18, blue[4])
    hline(img, 6, 7, 18, blue[3])
    px(img, 8, 18, white[5])
    px(img, 9, 18, white[4])
    px(img, 10, 18, blue[2])
    px(img, 11, 18, blue[0])
    px(img, 12, 18, blue[1])
    px(img, 13, 18, blue[0])

    # y=19: wooden peg hands + crossbelt reaching right hip
    px(img, 2, 19, cream[0])
    px(img, 3, 19, cream[5])
    px(img, 4, 19, blue[0])
    hline(img, 5, 7, 19, blue[3])
    px(img, 8, 19, blue[2])
    px(img, 9, 19, white[4])
    px(img, 10, 19, white[2])
    px(img, 11, 19, blue[0])
    px(img, 12, 19, cream[3])
    px(img, 13, 19, cream[0])

    # y=20..21: tunic hem
    hline(img, 2, 3, 20, cream[0])
    px(img, 4, 20, blue[0])
    hline(img, 5, 6, 20, blue[3])
    hline(img, 7, 9, 20, blue[2])
    px(img, 10, 20, white[0])
    px(img, 11, 20, blue[0])
    hline(img, 12, 13, 20, cream[0])

    px(img, 4, 21, blue[0])
    hline(img, 5, 7, 21, blue[2])
    hline(img, 8, 10, 21, blue[1])
    px(img, 11, 21, blue[0])

    # Square wooden block head in 3/4 view (x=4..11, y=6..13)
    hline(img, 4, 5, 6, cream[0])
    hline(img, 10, 11, 6, cream[0])

    # y=7..8: square top plane of head with brass plume ferrule in center
    px(img, 4, 7, cream[0])
    hline(img, 5, 6, 7, cream[6])
    px(img, 7, 7, yellow[4])
    px(img, 8, 7, yellow[2])
    hline(img, 9, 10, 7, cream[5])
    px(img, 11, 7, cream[0])

    px(img, 4, 8, cream[0])
    hline(img, 5, 8, 8, cream[6])
    hline(img, 9, 10, 8, cream[5])
    px(img, 11, 8, cream[0])

    # y=9..13: painted square wooden face
    px(img, 4, 9, cream[0])
    hline(img, 5, 7, 9, cream[4])
    hline(img, 8, 9, 9, cream[3])
    px(img, 10, 9, cream[2])
    px(img, 11, 9, cream[0])

    px(img, 4, 10, cream[0])
    px(img, 5, 10, cream[4])
    px(img, 6, 10, kuro[0])
    hline(img, 7, 8, 10, cream[4])
    px(img, 9, 10, kuro[0])
    px(img, 10, 10, cream[2])
    px(img, 11, 10, cream[0])

    px(img, 4, 11, cream[0])
    px(img, 5, 11, red[4])
    px(img, 6, 11, cream[4])
    px(img, 7, 11, cream[5])
    px(img, 8, 11, cream[3])
    px(img, 9, 11, red[3])
    px(img, 10, 11, cream[2])
    px(img, 11, 11, cream[0])

    px(img, 4, 12, cream[0])
    hline(img, 5, 6, 12, cream[3])
    hline(img, 7, 8, 12, cream[2])
    hline(img, 9, 10, 12, cream[2])
    px(img, 11, 12, cream[0])

    hline(img, 4, 11, 13, cream[0])

    # Tall sculpted red plume rising above the square head (y=1..6)
    hline(img, 7, 8, 1, red[0])

    px(img, 6, 2, red[0])
    px(img, 7, 2, red[5])
    px(img, 8, 2, red[4])
    px(img, 9, 2, red[0])

    px(img, 5, 3, red[0])
    px(img, 6, 3, red[5])
    px(img, 7, 3, red[4])
    px(img, 8, 3, red[3])
    px(img, 9, 3, red[2])
    px(img, 10, 3, red[0])

    px(img, 5, 4, red[0])
    px(img, 6, 4, red[4])
    px(img, 7, 4, red[3])
    px(img, 8, 4, red[3])
    px(img, 9, 4, red[2])
    px(img, 10, 4, red[0])

    px(img, 5, 5, red[0])
    px(img, 6, 5, red[3])
    px(img, 7, 5, red[3])
    px(img, 8, 5, red[2])
    px(img, 9, 5, red[1])
    px(img, 10, 5, red[0])

    px(img, 6, 6, red[0])
    px(img, 7, 6, red[2])
    px(img, 8, 6, red[1])
    px(img, 9, 6, red[0])
    px(img, 7, 7, yellow[4])
    px(img, 8, 7, yellow[0])

    return img


def draw_single_skittle(img, ox, oy, back_row=False):
    red = P["red"]
    cream = P["cream"]

    # Bulbous red cap (6px wide x 4px tall dome in 3/4 view: dy=0..3)
    hline(img, ox + 2, ox + 5, oy + 0, red[0])

    px(img, ox + 1, oy + 1, red[0])
    hline(img, ox + 2, ox + 3, oy + 1, red[5])
    px(img, ox + 4, oy + 1, red[4])
    px(img, ox + 5, oy + 1, red[3])
    px(img, ox + 6, oy + 1, red[0])

    px(img, ox + 1, oy + 2, red[0])
    px(img, ox + 2, oy + 2, red[4])
    px(img, ox + 3, oy + 2, red[3])
    px(img, ox + 4, oy + 2, red[2])
    px(img, ox + 5, oy + 2, red[1])
    px(img, ox + 6, oy + 2, red[0])

    px(img, ox + 2, oy + 3, red[0])
    px(img, ox + 3, oy + 3, red[2])
    px(img, ox + 4, oy + 3, red[1])
    px(img, ox + 5, oy + 3, red[0])

    # Cinched ivory neck (4px wide: dy=4)
    px(img, ox + 2, oy + 4, cream[0])
    px(img, ox + 3, oy + 4, cream[5])
    px(img, ox + 4, oy + 4, cream[3])
    px(img, ox + 5, oy + 4, cream[0])

    # Upward-facing 3/4 shoulder & stout 8px-wide ivory body (dy=5..11)
    c_hi = cream[5] if back_row else cream[6]
    c_m1 = cream[4] if back_row else cream[5]
    c_m2 = cream[3] if back_row else cream[4]
    c_sh = cream[2] if back_row else cream[3]

    px(img, ox + 1, oy + 5, cream[0])
    hline(img, ox + 2, ox + 3, oy + 5, cream[6])
    px(img, ox + 4, oy + 5, c_m1)
    px(img, ox + 5, oy + 5, cream[3])
    px(img, ox + 6, oy + 5, cream[0])

    px(img, ox + 0, oy + 6, cream[0])
    hline(img, ox + 1, ox + 2, oy + 6, c_hi)
    hline(img, ox + 3, ox + 4, oy + 6, c_m1)
    px(img, ox + 5, oy + 6, c_sh)
    px(img, ox + 6, oy + 6, cream[2])
    px(img, ox + 7, oy + 6, cream[0])

    px(img, ox + 0, oy + 7, cream[0])
    hline(img, ox + 1, ox + 3, oy + 7, c_m1)
    px(img, ox + 4, oy + 7, c_m2)
    px(img, ox + 5, oy + 7, cream[3])
    px(img, ox + 6, oy + 7, cream[2])
    px(img, ox + 7, oy + 7, cream[0])

    px(img, ox + 0, oy + 8, cream[0])
    hline(img, ox + 1, ox + 3, oy + 8, c_m2)
    px(img, ox + 4, oy + 8, cream[3])
    px(img, ox + 5, oy + 8, cream[2])
    px(img, ox + 6, oy + 8, cream[1])
    px(img, ox + 7, oy + 8, cream[0])

    px(img, ox + 0, oy + 9, cream[0])
    hline(img, ox + 1, ox + 2, oy + 9, cream[3])
    hline(img, ox + 3, ox + 4, oy + 9, cream[2])
    hline(img, ox + 5, ox + 6, oy + 9, cream[1])
    px(img, ox + 7, oy + 9, cream[0])

    px(img, ox + 1, oy + 10, cream[0])
    px(img, ox + 2, oy + 10, cream[2])
    hline(img, ox + 3, ox + 5, oy + 10, cream[1])
    px(img, ox + 6, oy + 10, cream[0])

    hline(img, ox + 2, ox + 5, oy + 11, cream[0])


def draw_polished_black_ball(img, bx, by):
    kuro = P["kuro"]

    hline(img, bx + 2, bx + 4, by + 0, kuro[0])

    px(img, bx + 1, by + 1, kuro[0])
    px(img, bx + 2, by + 1, kuro[7])
    px(img, bx + 3, by + 1, kuro[5])
    px(img, bx + 4, by + 1, kuro[3])
    px(img, bx + 5, by + 1, kuro[0])

    px(img, bx + 0, by + 2, kuro[0])
    px(img, bx + 1, by + 2, kuro[5])
    px(img, bx + 2, by + 2, kuro[6])
    px(img, bx + 3, by + 2, kuro[4])
    px(img, bx + 4, by + 2, kuro[2])
    px(img, bx + 5, by + 2, kuro[1])
    px(img, bx + 6, by + 2, kuro[0])

    px(img, bx + 0, by + 3, kuro[0])
    hline(img, bx + 1, bx + 2, by + 3, kuro[3])
    px(img, bx + 3, by + 3, kuro[2])
    hline(img, bx + 4, bx + 5, by + 3, kuro[1])
    px(img, bx + 6, by + 3, kuro[0])

    px(img, bx + 0, by + 4, kuro[0])
    hline(img, bx + 1, bx + 2, by + 4, kuro[2])
    hline(img, bx + 3, bx + 4, by + 4, kuro[1])
    px(img, bx + 5, by + 4, kuro[2])
    px(img, bx + 6, by + 4, kuro[0])

    px(img, bx + 1, by + 5, kuro[0])
    hline(img, bx + 2, bx + 4, by + 5, kuro[1])
    px(img, bx + 5, by + 5, kuro[0])

    hline(img, bx + 2, bx + 4, by + 6, kuro[0])


def draw_court_skittles():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = P["ink"]

    # Ground contact shadow pass under the staggered skittle cluster and ball
    hline(img, 2, 8, 12, ink[0])
    hline(img, 3, 6, 13, ink[1])
    hline(img, 19, 25, 12, ink[0])
    hline(img, 20, 23, 13, ink[1])

    hline(img, 7, 13, 14, ink[0])
    hline(img, 8, 12, 15, ink[0])
    px(img, 7, 15, ink[1])

    hline(img, 15, 21, 14, ink[0])
    hline(img, 16, 20, 15, ink[0])
    px(img, 21, 15, ink[1])

    hline(img, 24, 30, 14, ink[0])
    hline(img, 25, 29, 15, ink[0])
    px(img, 30, 15, ink[1])

    # Five stout ivory skittles in back-to-front staggered cluster order
    draw_single_skittle(img, 11, 0, back_row=True)
    draw_single_skittle(img, 1, 1, back_row=False)
    draw_single_skittle(img, 18, 1, back_row=False)
    draw_single_skittle(img, 6, 3, back_row=False)
    draw_single_skittle(img, 23, 3, back_row=False)

    # Polished black ball resting at the front
    draw_polished_black_ball(img, 14, 8)

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tilt-yard-saddleblock", (16, 16), draw_saddleblock()),
        ("fa-nursery-soldier", (16, 32), draw_nursery_soldier()),
        ("fa-court-skittles", (32, 16), draw_court_skittles()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()