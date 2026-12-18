import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


def hex_to_rgba(hx):
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    hex_to_rgba(hx)[:3]
    for shades in PALETTE.values()
    for hx in shades
}


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def put(d, x, y, col):
    d.point((x, y), fill=col)


def pts(d, coords, col):
    if coords:
        d.point(coords, fill=col)


def hline(d, x0, x1, y, col):
    if x0 <= x1:
        d.rectangle([x0, y, x1, y], fill=col)


def vline(d, x, y0, y1, col):
    if y0 <= y1:
        d.rectangle([x, y0, x, y1], fill=col)


def rect(d, x0, y0, x1, y1, col):
    if x0 <= x1 and y0 <= y1:
        d.rectangle([x0, y0, x1, y1], fill=col)


def poly(d, coords, col):
    d.polygon(coords, fill=col)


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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_fox_and_grapes_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    AS0, AS1 = c("asphalt", 0), c("asphalt", 1)
    PL0, PL1, PL2, PL3, PL4, PL5, PL6 = [c("stone", i) for i in range(7)]
    VN0, VN2, VN3, VN4, VN5, VN6 = (
        c("concrete", 0),
        c("concrete", 2),
        c("concrete", 3),
        c("concrete", 4),
        c("concrete", 5),
        c("concrete", 6),
    )
    GR0 = c("pavement", 0)
    GR1 = c("pavement", 2)
    GR2 = c("white", 2)
    GR3 = c("white", 4)
    GR4 = c("white", 6)
    FX0, FX1, FX2, FX3, FX4, FX5, FX6 = [c("cream", i) for i in range(7)]

    # Opaque floor contact shadow
    rect(d, 3, 29, 28, 30, AS1)
    rect(d, 6, 31, 25, 31, AS1)
    rect(d, 4, 29, 27, 30, AS0)
    rect(d, 8, 31, 23, 31, AS0)

    # Square plinth: top 3/4 plane (y=18..22)
    rect(d, 5, 18, 26, 22, PL0)
    rect(d, 6, 19, 25, 22, PL5)
    hline(d, 6, 24, 19, PL6)
    vline(d, 6, 19, 22, PL6)
    vline(d, 25, 19, 22, PL4)
    pts(d, [(12, 19), (13, 21), (24, 20)], PL4)
    # Ambient contact shadows on plinth top plane
    rect(d, 6, 20, 10, 21, PL3)
    rect(d, 15, 20, 24, 22, PL3)
    rect(d, 17, 21, 23, 22, PL2)

    # Plinth upper cornice molding (y=23..24)
    rect(d, 4, 23, 27, 24, PL0)
    hline(d, 5, 19, 23, PL6)
    hline(d, 20, 24, 23, PL5)
    hline(d, 25, 26, 23, PL4)
    hline(d, 5, 18, 24, PL3)
    hline(d, 19, 26, 24, PL2)

    # Plinth front vertical shaft with recessed panel (y=25..27)
    rect(d, 5, 25, 26, 27, PL0)
    rect(d, 6, 25, 16, 27, PL4)
    rect(d, 17, 25, 22, 27, PL3)
    rect(d, 23, 25, 25, 27, PL2)
    hline(d, 8, 23, 25, PL2)
    vline(d, 8, 25, 26, PL2)
    hline(d, 9, 22, 26, PL3)
    hline(d, 8, 20, 27, PL5)

    # Plinth base molding (y=28..30)
    rect(d, 4, 28, 27, 29, PL0)
    hline(d, 5, 26, 30, PL0)
    hline(d, 5, 19, 28, PL5)
    hline(d, 20, 26, 28, PL3)
    hline(d, 5, 16, 29, PL4)
    hline(d, 17, 23, 29, PL3)
    hline(d, 24, 26, 29, PL2)

    # Short carved stone vine rising on left of plinth & arching over
    rect(d, 6, 19, 9, 21, VN0)
    pts(d, [(7, 19), (6, 20), (7, 20)], VN5)
    pts(d, [(8, 19), (8, 20)], VN3)
    put(d, 9, 20, VN2)

    for y in range(15, 19):
        put(d, 6, y, VN0)
        put(d, 7, y, VN5)
        put(d, 8, y, VN3)
        put(d, 9, y, VN0)
    put(d, 7, 16, VN3)

    for y in range(9, 15):
        put(d, 5, y, VN0)
        put(d, 6, y, VN5)
        put(d, 7, y, VN4)
        put(d, 8, y, VN0)
    put(d, 6, 12, VN3)
    put(d, 7, 10, VN2)

    for y in range(6, 9):
        put(d, 5, y, VN0)
        put(d, 6, y, VN5)
        put(d, 7, y, VN4)
        put(d, 8, y, VN0)

    # Top arch of vine (x=6..13, y=2..5)
    hline(d, 7, 12, 2, VN0)
    pts(d, [(6, 3), (13, 3), (13, 4), (8, 5), (9, 5), (10, 5), (12, 5)], VN0)
    hline(d, 7, 12, 3, VN6)
    hline(d, 7, 12, 4, VN4)
    put(d, 11, 5, VN3)

    # Carved limestone vine leaf on upper-left of vine arch
    pts(d, [(4, 3), (5, 3), (3, 4), (3, 5), (4, 6), (5, 7), (6, 7), (7, 6)], VN0)
    pts(d, [(4, 4), (5, 4), (4, 5)], VN6)
    pts(d, [(5, 5), (6, 4), (6, 5)], VN5)
    pts(d, [(5, 6), (6, 6)], VN3)

    # Carved grape bunch hanging from vine arch (x=8..14, y=5..12)
    hline(d, 9, 13, 5, GR0)
    rect(d, 8, 6, 14, 8, GR0)
    rect(d, 9, 9, 14, 10, GR0)
    hline(d, 10, 13, 11, GR0)
    hline(d, 11, 12, 12, GR0)

    # Fill cluster interior crevices
    rect(d, 9, 6, 13, 8, GR1)
    rect(d, 10, 9, 13, 10, GR1)
    hline(d, 11, 12, 11, GR1)

    # Individual sculpted round berries (2x2 spheres with specular highlight)
    berries = [(9, 6), (12, 6), (10, 8), (12, 8), (11, 10)]
    for bx, by in berries:
        put(d, bx, by, GR4)
        put(d, bx + 1, by, GR3)
        put(d, bx, by + 1, GR3)
        put(d, bx + 1, by + 1, GR2)
    # Tucked top-center berry
    put(d, 11, 6, GR4)
    put(d, 11, 7, GR2)
    # Separate adjacent mid berries with dark crease pixel
    put(d, 12, 9, GR1)

    # Pale limestone sitting fox on right of plinth, looking up-left at grapes
    # Far/right ear
    pts(d, [(24, 5), (23, 6), (25, 6), (25, 7), (25, 8)], FX0)
    put(d, 24, 6, FX4)
    put(d, 24, 7, FX2)

    # Near/left ear
    pts(d, [(21, 4), (22, 4), (20, 5), (23, 5), (20, 6), (23, 6), (23, 7)], FX0)
    put(d, 21, 5, FX6)
    put(d, 22, 5, FX4)
    put(d, 21, 6, FX5)
    put(d, 22, 6, FX2)
    put(d, 21, 7, FX4)
    put(d, 22, 7, FX3)

    # Upward-tilted head & pointed snout aimed at grapes (air gap at x=15)
    pts(
        d,
        [
            (17, 6), (18, 6), (19, 6),
            (16, 7), (16, 8),
            (17, 9), (18, 10),
            (23, 8), (24, 9), (23, 10),
        ],
        FX0,
    )
    pts(d, [(17, 7), (18, 7), (20, 7)], FX6)
    put(d, 19, 7, FX5)
    pts(d, [(17, 8), (18, 8), (21, 8)], FX4)
    put(d, 22, 8, FX3)
    # Carved limestone eye gazing up-left
    put(d, 19, 8, FX0)
    put(d, 20, 8, FX1)
    # Lower jaw & fluffy fox cheek ruff
    put(d, 18, 9, FX2)
    pts(d, [(19, 9), (20, 9), (20, 10)], FX5)
    pts(d, [(21, 9), (19, 10), (21, 10)], FX4)
    put(d, 22, 9, FX3)
    put(d, 23, 9, FX2)
    put(d, 22, 10, FX2)

    # Upright puffed chest, sloping back, sitting haunch & straight front legs
    vline(d, 18, 11, 11, FX0)
    vline(d, 17, 12, 16, FX0)
    vline(d, 16, 17, 20, FX0)
    put(d, 23, 11, FX0)
    vline(d, 24, 12, 14, FX0)
    vline(d, 25, 15, 20, FX0)

    rect(d, 19, 11, 22, 20, FX4)
    rect(d, 18, 12, 20, 15, FX5)
    vline(d, 19, 11, 14, FX6)
    vline(d, 18, 12, 15, FX6)

    vline(d, 23, 12, 15, FX3)
    vline(d, 24, 15, 16, FX2)

    # Front legs planted on plinth
    vline(d, 17, 17, 20, FX5)
    vline(d, 18, 16, 20, FX3)
    vline(d, 19, 16, 20, FX4)
    vline(d, 20, 17, 20, FX1)

    # Rounded sitting haunch
    vline(d, 21, 16, 19, FX4)
    vline(d, 22, 16, 20, FX3)
    vline(d, 23, 16, 20, FX2)
    vline(d, 24, 17, 20, FX1)

    # Thick limestone tail curled forward across the front edge of the plinth
    hline(d, 12, 16, 20, FX0)
    hline(d, 20, 23, 20, FX0)
    put(d, 24, 20, FX3)
    put(d, 25, 20, FX2)
    put(d, 26, 20, FX0)

    put(d, 11, 21, FX0)
    hline(d, 12, 14, 21, FX6)
    hline(d, 15, 21, 21, FX5)
    hline(d, 22, 24, 21, FX3)
    put(d, 25, 21, FX2)
    put(d, 26, 21, FX0)

    put(d, 10, 22, FX0)
    hline(d, 11, 14, 22, FX6)
    hline(d, 15, 20, 22, FX4)
    hline(d, 21, 24, 22, FX3)
    put(d, 25, 22, FX1)
    put(d, 26, 22, FX0)

    put(d, 10, 23, FX0)
    hline(d, 11, 13, 23, FX5)
    hline(d, 14, 19, 23, FX4)
    hline(d, 20, 23, 23, FX2)
    put(d, 24, 23, FX1)
    put(d, 25, 23, FX0)

    put(d, 11, 24, FX0)
    hline(d, 12, 14, 24, FX3)
    hline(d, 15, 21, 24, FX2)
    hline(d, 22, 23, 24, FX1)
    put(d, 24, 24, FX0)

    hline(d, 12, 23, 25, FX0)
    # Cast shadow of overhanging tail onto plinth shaft
    hline(d, 13, 23, 26, PL1)

    return img


def draw_parquet_dance_shoe_bench():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    AS0, AS1 = c("asphalt", 0), c("asphalt", 1)
    BG0, BG1, BG2, BG3, BG4, BG5 = [c("maple", i) for i in range(6)]
    GD0, GD1, GD2, GD3, GD4, GD5 = [c("yellow", i) for i in range(6)]
    WD0, WD1, WD2, WD3, WD4, WD5, WD6 = [c("cedar", i) for i in range(7)]
    BL0, BL1, BL2, BL3, BL4, BL5 = [c("blue", i) for i in range(6)]
    NV0 = c("navy", 0)
    LIN = c("cream", 5)

    # Opaque floor contact shadows under bench legs & pull-out footboard
    rect(d, 2, 23, 8, 25, AS1)
    rect(d, 3, 23, 7, 24, AS0)
    rect(d, 39, 23, 45, 25, AS1)
    rect(d, 40, 23, 44, 24, AS0)
    rect(d, 7, 21, 40, 23, AS1)

    rect(d, 8, 29, 39, 30, AS1)
    rect(d, 10, 29, 37, 30, AS0)

    # Burgundy upholstered bench seat: top plane (y=4..11) + front bolster (y=12..14)
    hline(d, 6, 41, 3, BG0)
    rect(d, 5, 4, 42, 14, BG0)
    rect(d, 6, 4, 41, 11, BG3)
    hline(d, 6, 38, 4, BG4)
    hline(d, 7, 22, 4, BG5)
    vline(d, 6, 4, 10, BG4)
    vline(d, 40, 5, 11, BG2)
    vline(d, 41, 4, 11, BG2)

    # Diamond button-tufting across burgundy seat top
    for bx in (12, 20, 28, 36):
        put(d, bx, 6, BG0)
        put(d, bx + 1, 6, BG1)
        put(d, bx, 7, BG2)
        put(d, bx - 1, 5, BG5 if bx <= 20 else BG4)
        put(d, bx, 5, BG4)
        put(d, bx - 1, 6, BG4)
        put(d, bx - 2, 5, BG2)
        put(d, bx + 2, 5, BG2)

    for bx in (16, 24, 32):
        put(d, bx, 9, BG0)
        put(d, bx + 1, 9, BG1)
        put(d, bx, 10, BG2)
        put(d, bx - 1, 8, BG4)
        put(d, bx, 8, BG4)
        put(d, bx - 1, 9, BG4)
        put(d, bx - 2, 8, BG2)
        put(d, bx + 2, 8, BG2)

    # Front cushion bolster face
    hline(d, 6, 29, 12, BG4)
    hline(d, 30, 39, 12, BG3)
    hline(d, 40, 41, 12, BG2)
    hline(d, 6, 34, 13, BG2)
    hline(d, 35, 41, 13, BG1)
    hline(d, 6, 41, 14, BG1)
    for px in (12, 16, 20, 24, 28, 32, 36):
        put(d, px, 12, BG3)
        put(d, px, 13, BG1)

    # Gilded low scroll end-rails
    hline(d, 3, 5, 4, GD0)
    rect(d, 2, 5, 5, 7, GD0)
    rect(d, 3, 7, 5, 16, GD0)
    pts(d, [(3, 5), (4, 5), (4, 7)], GD5)
    put(d, 3, 6, GD4)
    put(d, 4, 6, GD3)
    vline(d, 4, 8, 15, GD4)

    hline(d, 42, 44, 4, GD0)
    rect(d, 42, 5, 45, 7, GD0)
    rect(d, 42, 7, 44, 16, GD0)
    put(d, 43, 5, GD4)
    put(d, 44, 5, GD3)
    put(d, 43, 6, GD3)
    put(d, 44, 6, GD2)
    vline(d, 43, 7, 11, GD3)
    vline(d, 43, 12, 15, GD2)

    # Gilded front apron & central medallion
    rect(d, 4, 15, 43, 17, GD0)
    hline(d, 5, 21, 15, GD5)
    hline(d, 22, 36, 15, GD4)
    hline(d, 37, 42, 15, GD3)
    hline(d, 5, 35, 16, GD2)
    hline(d, 36, 42, 16, GD1)
    for gx in range(7, 41, 3):
        put(d, gx, 16, GD4 if gx < 26 else GD3)
    rect(d, 22, 15, 25, 17, GD0)
    put(d, 23, 15, GD5)
    put(d, 24, 15, GD4)
    put(d, 23, 16, GD4)
    put(d, 24, 16, GD3)

    # Gilded back legs (recessed) & front cabriole legs
    rect(d, 7, 18, 8, 21, GD0)
    vline(d, 8, 18, 20, GD1)
    rect(d, 39, 18, 40, 21, GD0)
    vline(d, 39, 18, 20, GD1)

    rect(d, 3, 17, 6, 20, GD0)
    rect(d, 4, 20, 6, 22, GD0)
    rect(d, 3, 22, 6, 24, GD0)
    vline(d, 4, 17, 19, GD5)
    vline(d, 5, 17, 19, GD3)
    vline(d, 5, 20, 22, GD4)
    put(d, 4, 23, GD5)
    put(d, 5, 23, GD3)

    rect(d, 41, 17, 44, 20, GD0)
    rect(d, 41, 20, 43, 22, GD0)
    rect(d, 41, 22, 44, 24, GD0)
    vline(d, 42, 17, 19, GD4)
    vline(d, 43, 17, 19, GD2)
    vline(d, 42, 20, 22, GD3)
    put(d, 42, 23, GD4)
    put(d, 43, 23, GD2)

    # Pull-out parquet footboard (x=9..38, y=18..29)
    rect(d, 9, 18, 38, 28, WD0)
    # Parquet top plane (y=18..25)
    for ty in range(18, 26):
        t_row = (ty - 18) // 2
        for tx in range(10, 38):
            t_col = (tx - 10) // 4
            even = (t_row + t_col) % 2 == 0
            if tx >= 33:
                col = WD4 if even else WD3
            else:
                col = WD5 if even else WD4
            if even and (tx - 10) % 4 == 2:
                col = WD4 if tx < 33 else WD3
            elif not even and (ty - 18) % 2 == 1 and (tx - 10) % 2 == 1:
                col = WD3
            put(d, tx, ty, col)

    # Bench apron cast shadow onto rear of pull-out footboard
    hline(d, 10, 37, 18, WD1)
    hline(d, 10, 37, 19, WD2)
    # Front bevel catch-light of footboard top
    hline(d, 10, 29, 25, WD6)
    hline(d, 30, 37, 25, WD5)

    # Footboard front face, brass corner brackets, pull bar & glide feet
    rect(d, 10, 26, 25, 27, WD3)
    rect(d, 26, 26, 37, 27, WD2)

    rect(d, 9, 25, 11, 28, GD0)
    put(d, 10, 26, GD5)
    put(d, 10, 27, GD4)

    rect(d, 36, 25, 38, 28, GD0)
    put(d, 37, 26, GD4)
    put(d, 37, 27, GD2)

    rect(d, 21, 26, 26, 27, GD0)
    hline(d, 22, 25, 26, GD5)
    hline(d, 22, 25, 27, GD3)

    rect(d, 10, 28, 13, 29, WD0)
    hline(d, 11, 12, 28, WD2)
    rect(d, 34, 28, 37, 29, WD0)
    hline(d, 35, 36, 28, WD1)

    # Pair of broad blue dancing shoes resting toe-out on the parquet footboard
    # Left shoe (heel back-right x=17..21, broad toe angled out front-left x=12..17)
    hline(d, 13, 18, 24, WD1)
    pts(d, [(22, 19), (22, 20), (21, 21), (20, 22), (19, 23)], WD1)

    hline(d, 18, 20, 16, BL0)
    hline(d, 17, 21, 17, BL0)
    put(d, 18, 17, NV0)
    put(d, 19, 17, NV0)
    put(d, 20, 17, LIN)

    hline(d, 16, 21, 18, BL0)
    put(d, 17, 18, BL4)
    put(d, 18, 18, NV0)
    put(d, 19, 18, NV0)
    put(d, 20, 18, BL3)

    hline(d, 14, 21, 19, BL0)
    put(d, 15, 19, BL5)
    put(d, 16, 19, GD5)
    put(d, 17, 19, GD4)
    put(d, 18, 19, BL3)
    put(d, 19, 19, BL2)
    put(d, 20, 19, BL1)

    hline(d, 12, 20, 20, BL0)
    put(d, 13, 20, BL5)
    put(d, 14, 20, BL5)
    put(d, 15, 20, BL4)
    put(d, 16, 20, BL4)
    put(d, 17, 20, BL3)
    put(d, 18, 20, BL2)

    hline(d, 12, 19, 21, BL0)
    put(d, 13, 21, BL5)
    put(d, 14, 21, BL4)
    put(d, 15, 21, BL4)
    put(d, 16, 21, BL3)
    put(d, 17, 21, BL2)
    put(d, 18, 21, BL1)

    hline(d, 12, 18, 22, BL0)
    put(d, 13, 22, BL3)
    put(d, 14, 22, BL3)
    put(d, 15, 22, BL2)
    put(d, 16, 22, BL2)
    put(d, 17, 22, BL1)

    hline(d, 13, 17, 23, BL0)

    # Right shoe (heel back-left x=26..30, broad toe angled out front-right x=30..35)
    hline(d, 29, 35, 24, WD1)
    pts(d, [(36, 21), (36, 22), (35, 23)], WD1)

    hline(d, 27, 29, 16, BL0)
    hline(d, 26, 30, 17, BL0)
    put(d, 27, 17, LIN)
    put(d, 28, 17, NV0)
    put(d, 29, 17, NV0)

    hline(d, 26, 31, 18, BL0)
    put(d, 27, 18, BL4)
    put(d, 28, 18, NV0)
    put(d, 29, 18, NV0)
    put(d, 30, 18, BL3)

    hline(d, 26, 33, 19, BL0)
    put(d, 27, 19, BL3)
    put(d, 28, 19, BL3)
    put(d, 29, 19, BL4)
    put(d, 30, 19, GD5)
    put(d, 31, 19, GD4)
    put(d, 32, 19, BL4)

    hline(d, 27, 35, 20, BL0)
    put(d, 29, 20, BL4)
    put(d, 30, 20, BL4)
    put(d, 31, 20, BL5)
    put(d, 32, 20, BL5)
    put(d, 33, 20, BL4)
    put(d, 34, 20, BL3)

    hline(d, 28, 35, 21, BL0)
    put(d, 29, 21, BL3)
    put(d, 30, 21, BL4)
    put(d, 31, 21, BL4)
    put(d, 32, 21, BL4)
    put(d, 33, 21, BL3)
    put(d, 34, 21, BL2)

    hline(d, 29, 35, 22, BL0)
    put(d, 30, 22, BL2)
    put(d, 31, 22, BL2)
    put(d, 32, 22, BL2)
    put(d, 33, 22, BL1)
    put(d, 34, 22, BL1)

    hline(d, 30, 34, 23, BL0)

    return img


def draw_ribbon_reel_cart():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    AS0, AS1 = c("asphalt", 0), c("asphalt", 1)
    GD0, GD1, GD2, GD3, GD4, GD5 = [c("yellow", i) for i in range(6)]
    CR0 = c("maple", 0)
    CR1 = c("maple", 1)
    CR2 = c("maple", 2)
    CR3 = c("red", 2)
    CR4 = c("red", 3)
    CR5 = c("red", 4)

    # Opaque floor contact shadows under wheels & suspended reel
    rect(d, 1, 22, 7, 23, AS1)
    rect(d, 2, 22, 6, 23, AS0)
    rect(d, 24, 22, 30, 23, AS1)
    rect(d, 25, 22, 29, 23, AS0)
    rect(d, 7, 20, 24, 22, AS0)
    vline(d, 8, 22, 29, AS1)
    vline(d, 23, 22, 29, AS1)

    # Back gilded cart push-handle / top crossbar
    rect(d, 8, 2, 23, 4, GD0)
    hline(d, 9, 19, 3, GD5)
    hline(d, 20, 22, 3, GD4)
    put(d, 9, 2, GD4)
    put(d, 22, 2, GD3)

    # Wide roll of crimson velvet ribbon sitting crosswise (x=7..24, y=4..19)
    # Gilded spool side flanges at x=7 and x=24
    put(d, 7, 4, GD0)
    vline(d, 7, 5, 11, GD5)
    vline(d, 7, 12, 16, GD3)
    vline(d, 7, 17, 18, GD2)
    put(d, 7, 19, GD0)

    put(d, 24, 4, GD0)
    vline(d, 24, 5, 11, GD3)
    vline(d, 24, 12, 16, GD2)
    vline(d, 24, 17, 18, GD1)
    put(d, 24, 19, GD0)

    # Crimson velvet cylinder top plane & front belly
    hline(d, 8, 23, 4, CR0)
    hline(d, 8, 18, 5, CR3)
    hline(d, 19, 23, 5, CR2)
    hline(d, 8, 19, 6, CR4)
    hline(d, 20, 23, 6, CR3)
    hline(d, 8, 17, 7, CR5)
    hline(d, 18, 21, 7, CR4)
    hline(d, 22, 23, 7, CR3)
    hline(d, 8, 15, 8, CR5)
    hline(d, 16, 20, 8, CR4)
    hline(d, 21, 23, 8, CR3)
    hline(d, 8, 17, 9, CR4)
    hline(d, 18, 23, 9, CR3)
    hline(d, 8, 15, 10, CR4)
    hline(d, 16, 23, 10, CR3)

    rect(d, 8, 11, 19, 13, CR3)
    rect(d, 20, 11, 23, 13, CR2)
    # Subtle wound-ribbon wrap step & selvedge edges
    hline(d, 9, 22, 11, CR2)
    hline(d, 10, 17, 11, CR3)
    vline(d, 8, 5, 18, CR2)
    vline(d, 23, 5, 18, CR1)
    pts(d, [(8, 18), (8, 19), (23, 18), (23, 19)], CR0)
    hline(d, 8, 23, 14, CR1)

    # Left gold cart wheel (3/4 foreshortened spoked wheel + hub cap, x=1..6, y=5..22)
    hline(d, 3, 5, 5, GD0)
    rect(d, 2, 6, 6, 21, GD0)
    hline(d, 3, 5, 22, GD0)

    hline(d, 3, 4, 6, GD5)
    put(d, 5, 6, GD4)
    vline(d, 3, 7, 12, GD5)
    vline(d, 3, 13, 17, GD4)
    vline(d, 3, 18, 20, GD2)
    vline(d, 5, 7, 13, GD3)
    vline(d, 5, 14, 20, GD2)
    hline(d, 3, 4, 21, GD2)
    put(d, 5, 21, GD1)

    put(d, 4, 7, GD4)
    pts(d, [(4, 8), (4, 9), (4, 11), (4, 16), (4, 18), (4, 19)], AS0)
    put(d, 4, 10, GD4)
    vline(d, 4, 12, 15, GD3)
    put(d, 4, 17, GD3)
    put(d, 4, 20, GD2)

    # Left axle hub cap protruding outward
    rect(d, 1, 12, 2, 15, GD0)
    pts(d, [(2, 13), (3, 13)], GD5)
    put(d, 2, 14, GD3)
    put(d, 3, 14, GD4)

    # Right gold cart wheel (x=25..30, y=5..22)
    hline(d, 26, 28, 5, GD0)
    rect(d, 25, 6, 29, 21, GD0)
    hline(d, 26, 28, 22, GD0)

    hline(d, 26, 27, 6, GD4)
    put(d, 28, 6, GD3)
    vline(d, 26, 7, 12, GD4)
    vline(d, 26, 13, 17, GD3)
    vline(d, 26, 18, 20, GD2)
    vline(d, 28, 7, 13, GD3)
    vline(d, 28, 14, 20, GD1)
    hline(d, 26, 27, 21, GD2)
    put(d, 28, 21, GD1)

    put(d, 27, 7, GD3)
    pts(d, [(27, 8), (27, 9), (27, 11), (27, 16), (27, 18), (27, 19)], AS0)
    put(d, 27, 10, GD3)
    vline(d, 27, 12, 15, GD2)
    put(d, 27, 17, GD2)
    put(d, 27, 20, GD1)

    # Right axle hub cap protruding outward
    rect(d, 29, 12, 30, 15, GD0)
    pts(d, [(28, 13), (29, 13)], GD4)
    pts(d, [(28, 14), (29, 14)], GD2)

    # Unrolling wide crimson velvet ribbon draping down & lying flat on floor in front
    vline(d, 9, 15, 29, CR0)
    vline(d, 22, 15, 29, CR0)

    # Vertical drape off front of roll (y=15..20)
    hline(d, 10, 18, 15, CR3)
    hline(d, 19, 21, 15, CR2)
    hline(d, 10, 17, 16, CR3)
    hline(d, 18, 21, 16, CR2)
    hline(d, 10, 17, 17, CR2)
    hline(d, 18, 21, 17, CR1)
    hline(d, 10, 21, 18, CR2)
    hline(d, 10, 21, 19, CR1)
    hline(d, 10, 16, 20, CR2)
    hline(d, 17, 21, 20, CR1)

    # Flat ribbon plane lying on floor catching top-left light (y=21..24)
    hline(d, 10, 16, 21, CR5)
    hline(d, 17, 19, 21, CR4)
    hline(d, 20, 21, 21, CR3)

    hline(d, 10, 17, 22, CR4)
    hline(d, 18, 21, 22, CR3)

    rect(d, 10, 23, 17, 24, CR3)
    rect(d, 18, 23, 21, 24, CR2)
    vline(d, 10, 22, 27, CR4)

    # Swallowtail forked end lying flat on the floor (y=25..30)
    # y=25: V-notch apex
    hline(d, 10, 14, 25, CR4)
    put(d, 15, 25, CR0)
    put(d, 16, 25, CR0)
    hline(d, 17, 21, 25, CR3)

    # y=26
    hline(d, 10, 13, 26, CR4)
    put(d, 14, 26, CR0)
    put(d, 15, 26, AS0)
    put(d, 16, 26, AS0)
    put(d, 17, 26, CR0)
    hline(d, 18, 21, 26, CR3)

    # y=27
    hline(d, 10, 12, 27, CR3)
    put(d, 10, 27, CR4)
    put(d, 13, 27, CR0)
    put(d, 14, 27, AS0)
    put(d, 17, 27, AS0)
    put(d, 18, 27, CR0)
    hline(d, 19, 21, 27, CR2)

    # y=28
    put(d, 10, 28, CR4)
    put(d, 11, 28, CR3)
    put(d, 12, 28, CR0)
    put(d, 13, 28, AS0)
    put(d, 18, 28, AS0)
    put(d, 19, 28, CR0)
    put(d, 20, 28, CR3)
    put(d, 21, 28, CR2)

    # y=29: twin pointed fork tips
    hline(d, 9, 11, 29, CR0)
    put(d, 12, 29, AS0)
    put(d, 19, 29, AS0)
    hline(d, 20, 22, 29, CR0)

    # y=30: contact shadow under fork tips
    put(d, 9, 30, AS0)
    put(d, 10, 30, AS0)
    put(d, 11, 30, AS1)
    put(d, 20, 30, AS1)
    put(d, 21, 30, AS0)
    put(d, 22, 30, AS0)

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-fox-and-grapes-statue", (32, 32), draw_fox_and_grapes_statue()),
        ("fa-court-parquet-dance-shoe-bench", (48, 32), draw_parquet_dance_shoe_bench()),
        ("fa-court-ribbon-reel-cart", (32, 32), draw_ribbon_reel_cart()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()