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


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], fill=color)


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_boot_bath_stool():
    """32x32 short wooden stool with flat seat, four distinct legs,
    and a small water-filled copper basin on a low shelf between the legs."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    C = PAL["orange"]
    G = PAL["glass"]
    A = PAL["asphalt"]

    # 1. Soft opaque contact shadows under the four feet
    hline(img, 7, 11, 25, A[1])
    hline(img, 8, 10, 25, A[0])
    hline(img, 20, 24, 25, A[1])
    hline(img, 21, 23, 25, A[0])

    hline(img, 2, 8, 29, A[1])
    hline(img, 3, 7, 29, A[0])
    hline(img, 3, 7, 30, A[1])
    px(img, 7, 28, A[1])

    hline(img, 24, 30, 29, A[1])
    hline(img, 25, 29, 29, A[0])
    hline(img, 25, 29, 30, A[1])
    px(img, 29, 28, A[1])

    # 2. Recessed back legs (x=8..10 and x=21..23, leaving air gap at x=7 & x=24)
    rect(img, 8, 13, 10, 24, W[0])
    vline(img, 9, 13, 14, W[1])
    vline(img, 9, 15, 19, W[3])
    vline(img, 9, 20, 23, W[2])

    rect(img, 21, 13, 23, 24, W[0])
    vline(img, 22, 13, 14, W[1])
    vline(img, 22, 15, 19, W[2])
    vline(img, 22, 20, 23, W[1])

    # 3. Low wooden shelf between the legs (y=20..25, open space below y=26..28)
    hline(img, 6, 25, 20, W[0])
    hline(img, 7, 24, 21, W[4])
    hline(img, 7, 11, 21, W[5])
    hline(img, 20, 24, 21, W[3])

    hline(img, 7, 24, 22, W[3])
    hline(img, 7, 11, 22, W[4])

    hline(img, 7, 24, 23, W[4])
    hline(img, 7, 11, 23, W[5])
    hline(img, 20, 24, 23, W[3])

    # Shadow cast by copper basin onto right shelf surface
    rect(img, 20, 21, 23, 23, W[1])
    px(img, 23, 21, W[2])

    # Shelf front stretcher rail
    hline(img, 7, 15, 24, W[3])
    hline(img, 7, 10, 24, W[4])
    hline(img, 16, 24, 24, W[2])
    hline(img, 6, 25, 25, W[0])

    # 4. Small round copper basin on the low shelf (x=10..21, y=16..23; y=13..15 stays open air)
    hline(img, 12, 19, 16, C[0])
    for y in range(17, 22):
        hline(img, 10, 21, y, C[0])
    hline(img, 11, 20, 22, C[0])
    hline(img, 12, 19, 23, C[0])

    # Side copper ring handles
    px(img, 9, 18, C[0])
    px(img, 9, 19, C[4])
    px(img, 9, 20, C[0])
    px(img, 22, 18, C[0])
    px(img, 22, 19, C[2])
    px(img, 22, 20, C[0])

    # Basin rim and water interior (y=17..19)
    px(img, 11, 17, C[2])
    water_row_1 = [G[2], G[3], G[4], G[4], G[5], G[4], G[3], G[2]]
    for i, col in enumerate(water_row_1):
        px(img, 12 + i, 17, col)
    px(img, 20, 17, C[4])

    px(img, 11, 18, C[4])
    water_row_2 = [G[3], G[5], G[6], G[6], G[5], G[4], G[4], G[3]]
    for i, col in enumerate(water_row_2):
        px(img, 12 + i, 18, col)
    px(img, 20, 18, C[3])

    rim_front = [C[3], C[5], C[5], C[4], C[4], C[4], C[3], C[3], C[2], C[1]]
    for i, col in enumerate(rim_front):
        px(img, 11 + i, 19, col)

    # Rounded hammered copper bowl exterior (y=20..22)
    bowl_20 = [C[3], C[5], C[5], C[4], C[4], C[3], C[3], C[2], C[2], C[1]]
    for i, col in enumerate(bowl_20):
        px(img, 11 + i, 20, col)

    bowl_21 = [C[2], C[4], C[4], C[3], C[3], C[3], C[2], C[2], C[1], C[1]]
    for i, col in enumerate(bowl_21):
        px(img, 11 + i, 21, col)

    bowl_22 = [C[3], C[4], C[4], C[3], C[3], C[2], C[2], C[1]]
    for i, col in enumerate(bowl_22):
        px(img, 12 + i, 22, col)

    # 5. Four-legged foreground front posts (x=3..6 and x=25..28)
    rect(img, 3, 13, 6, 28, W[0])
    hline(img, 4, 5, 13, W[2])
    vline(img, 4, 14, 27, W[5])
    vline(img, 5, 14, 27, W[4])
    px(img, 4, 18, W[4])
    px(img, 5, 22, W[3])
    px(img, 4, 25, W[4])
    px(img, 6, 24, W[2])

    rect(img, 25, 13, 28, 28, W[0])
    hline(img, 26, 27, 13, W[1])
    vline(img, 26, 14, 27, W[4])
    vline(img, 27, 14, 27, W[2])
    px(img, 27, 16, W[3])
    px(img, 26, 21, W[3])
    px(img, 25, 24, W[1])

    # 6. Flat wooden seat (3/4 top plane y=2..9 + flat plank front edge y=10..12)
    hline(img, 3, 28, 2, W[0])
    rect(img, 2, 3, 29, 11, W[0])
    hline(img, 3, 28, 12, W[0])

    # Plank 1 on top surface
    hline(img, 3, 19, 3, W[6])
    hline(img, 20, 28, 3, W[5])
    hline(img, 3, 21, 4, W[5])
    hline(img, 22, 28, 4, W[4])
    hline(img, 3, 18, 5, W[5])
    hline(img, 19, 28, 5, W[4])
    hline(img, 7, 12, 4, W[6])
    hline(img, 14, 18, 5, W[4])
    hline(img, 23, 26, 5, W[3])

    # Plank groove seam
    hline(img, 3, 28, 6, W[3])
    px(img, 3, 6, W[5])

    # Plank 2 on top surface
    hline(img, 3, 15, 7, W[6])
    hline(img, 16, 23, 7, W[5])
    hline(img, 24, 28, 7, W[4])
    hline(img, 3, 18, 8, W[5])
    hline(img, 19, 28, 8, W[4])
    hline(img, 9, 13, 8, W[4])
    hline(img, 21, 25, 8, W[3])

    # Corner leg-tenon wood pegs
    px(img, 5, 4, W[3])
    px(img, 26, 4, W[3])
    px(img, 5, 8, W[3])
    px(img, 26, 8, W[2])

    # Front top bevel edge
    hline(img, 3, 17, 9, W[6])
    hline(img, 18, 25, 9, W[5])
    hline(img, 26, 28, 9, W[4])

    # Straight flat seat front thickness (no arch, no cutout)
    hline(img, 3, 15, 10, W[4])
    hline(img, 16, 25, 10, W[3])
    hline(img, 26, 28, 10, W[2])
    px(img, 3, 10, W[5])

    hline(img, 3, 12, 11, W[3])
    hline(img, 13, 25, 11, W[2])
    hline(img, 26, 28, 11, W[1])

    return img


def draw_ration_pie_safe():
    """32x32 iron-banded wooden cupboard on short block feet with an open
    punched-tin door revealing a triangular pie slice on an interior shelf."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    DW = PAL["darkwood"]
    S = PAL["steel"]
    Y = PAL["yellow"]
    C = PAL["orange"]
    R = PAL["red"]
    A = PAL["asphalt"]

    # 1. Soft opaque contact shadows under short block feet
    hline(img, 2, 8, 29, A[1])
    hline(img, 3, 7, 29, A[0])
    px(img, 8, 28, A[1])

    hline(img, 15, 22, 29, A[1])
    hline(img, 16, 21, 29, A[0])
    px(img, 21, 28, A[1])

    # 2. Short sturdy block feet (x=3..7 and x=16..20, y=27..28)
    rect(img, 3, 27, 7, 28, W[0])
    px(img, 4, 27, W[4])
    px(img, 5, 27, W[3])
    px(img, 6, 27, W[2])

    rect(img, 16, 27, 20, 28, W[0])
    px(img, 17, 27, W[3])
    px(img, 18, 27, W[2])
    px(img, 19, 27, W[1])

    # 3. Cupboard 3/4 top plane (x=2..21, y=3..10) with iron corner straps
    hline(img, 5, 18, 3, W[0])
    hline(img, 5, 14, 4, W[6])
    hline(img, 15, 18, 4, W[5])
    hline(img, 5, 15, 5, W[5])
    hline(img, 16, 18, 5, W[4])
    hline(img, 7, 11, 5, W[6])
    hline(img, 5, 18, 6, W[3])

    hline(img, 5, 13, 7, W[6])
    hline(img, 14, 18, 7, W[5])
    hline(img, 5, 14, 8, W[5])
    hline(img, 15, 18, 8, W[4])
    hline(img, 10, 14, 8, W[4])
    hline(img, 5, 13, 9, W[5])
    hline(img, 14, 18, 9, W[4])

    hline(img, 5, 13, 10, W[6])
    hline(img, 14, 18, 10, W[5])

    # Left & right riveted iron bands wrapping top plane
    rect(img, 2, 3, 4, 10, S[0])
    vline(img, 3, 4, 9, S[4])
    px(img, 3, 4, S[5])
    px(img, 3, 5, S[6])
    px(img, 3, 8, S[6])
    px(img, 3, 10, S[5])
    vline(img, 4, 4, 10, S[1])

    rect(img, 19, 3, 21, 10, S[0])
    vline(img, 19, 4, 10, S[1])
    vline(img, 20, 4, 9, S[3])
    px(img, 20, 5, S[5])
    px(img, 20, 8, S[5])
    px(img, 20, 10, S[4])

    # 4. Cupboard front body with iron banding and wooden door frame (x=2..21, y=11..26)
    rect(img, 2, 11, 21, 26, S[0])

    # Top horizontal iron band
    hline(img, 3, 12, 11, S[3])
    hline(img, 13, 20, 11, S[2])
    px(img, 7, 11, S[5])
    px(img, 16, 11, S[4])

    # Bottom horizontal iron band
    hline(img, 3, 12, 25, S[3])
    hline(img, 13, 20, 25, S[2])
    px(img, 3, 25, S[5])
    px(img, 7, 25, S[4])
    px(img, 16, 25, S[4])
    px(img, 20, 25, S[3])

    # Left vertical iron band + latch catch
    vline(img, 3, 12, 24, S[3])
    px(img, 3, 14, S[5])
    px(img, 3, 22, S[5])
    px(img, 3, 18, S[5])
    px(img, 3, 19, S[1])

    # Right vertical iron band + hinges
    vline(img, 20, 12, 24, S[2])
    px(img, 20, 14, S[4])
    px(img, 21, 14, S[3])
    px(img, 20, 15, S[1])
    px(img, 21, 15, S[1])
    px(img, 20, 22, S[4])
    px(img, 21, 22, S[3])
    px(img, 20, 23, S[1])
    px(img, 21, 23, S[1])

    # Wooden doorway frame inside the iron straps
    hline(img, 4, 12, 12, W[4])
    hline(img, 13, 19, 12, W[3])
    hline(img, 4, 12, 24, W[4])
    hline(img, 13, 19, 24, W[3])
    vline(img, 4, 12, 24, W[4])
    vline(img, 19, 12, 24, W[2])

    # 5. Open cupboard interior & wooden shelf (x=5..18, y=13..23)
    rect(img, 5, 13, 18, 20, DW[1])
    hline(img, 5, 18, 13, DW[0])
    vline(img, 5, 13, 20, DW[0])
    px(img, 6, 14, DW[0])
    hline(img, 6, 18, 17, DW[0])

    # Interior shelf
    hline(img, 5, 18, 21, W[3])
    px(img, 5, 21, W[1])
    hline(img, 6, 13, 22, W[4])
    hline(img, 14, 18, 22, W[3])
    px(img, 5, 22, W[2])
    hline(img, 5, 18, 23, DW[0])

    # 6. Triangular pie slice visible on the shelf inside the open doorway
    hline(img, 13, 16, 14, Y[0])

    hline(img, 11, 12, 15, Y[0])
    px(img, 13, 15, Y[4])
    px(img, 14, 15, Y[5])
    px(img, 15, 15, C[4])
    px(img, 16, 15, C[3])
    px(img, 17, 15, Y[0])

    hline(img, 9, 10, 16, Y[0])
    px(img, 11, 16, Y[5])
    px(img, 12, 16, Y[5])
    px(img, 13, 16, Y[4])
    px(img, 14, 16, Y[4])
    px(img, 15, 16, C[4])
    px(img, 16, 16, C[3])
    px(img, 17, 16, Y[0])

    hline(img, 7, 8, 17, Y[0])
    px(img, 9, 17, Y[5])
    px(img, 10, 17, Y[5])
    px(img, 11, 17, Y[4])
    px(img, 12, 17, R[2])
    px(img, 13, 17, Y[4])
    px(img, 14, 17, Y[3])
    px(img, 15, 17, C[4])
    px(img, 16, 17, C[2])
    px(img, 17, 17, Y[0])

    px(img, 6, 18, Y[0])
    px(img, 7, 18, Y[5])
    px(img, 8, 18, Y[5])
    hline(img, 9, 12, 18, Y[4])
    hline(img, 13, 14, 18, Y[3])
    px(img, 15, 18, C[3])
    px(img, 16, 18, C[2])
    px(img, 17, 18, Y[0])

    # Rich filling along front cut plane of the wedge
    px(img, 6, 19, Y[0])
    filling_row = [R[4], R[4], R[3], R[4], R[3], R[3], R[2], R[2]]
    for i, col in enumerate(filling_row):
        px(img, 7 + i, 19, col)
    px(img, 15, 19, C[2])
    px(img, 16, 19, C[1])
    px(img, 17, 19, Y[0])

    # Baked bottom pastry crust
    px(img, 6, 20, Y[0])
    hline(img, 7, 10, 20, Y[3])
    hline(img, 11, 14, 20, Y[2])
    px(img, 15, 20, C[2])
    px(img, 16, 20, C[1])
    px(img, 17, 20, Y[0])

    hline(img, 7, 16, 21, Y[0])

    # 7. Swung-open punched-tin door on right side (x=22..30, angled forward-right)
    # Inner half of open wooden door frame (x=22..25, y=11..25)
    hline(img, 22, 25, 11, W[0])
    hline(img, 22, 25, 12, W[5])
    hline(img, 22, 25, 13, W[4])
    vline(img, 22, 13, 24, W[3])
    hline(img, 22, 25, 24, W[3])
    hline(img, 22, 25, 25, W[0])

    # Outer half of open wooden door frame (x=26..29, y=12..26)
    hline(img, 26, 29, 12, W[0])
    hline(img, 26, 28, 13, W[5])
    hline(img, 26, 28, 14, W[3])
    vline(img, 28, 14, 20, W[3])
    vline(img, 28, 21, 25, W[2])
    vline(img, 29, 12, 26, W[0])
    hline(img, 26, 28, 25, W[2])
    hline(img, 26, 29, 26, W[0])

    # Inset silvery tin panel (x=23..27)
    for x in range(23, 28):
        y0 = 14 if x <= 25 else 15
        y1 = 23 if x <= 25 else 24
        for y in range(y0, y1 + 1):
            if x == 23:
                col = S[4]
            elif y <= y0 + 2 and x in (24, 25, 26):
                col = S[6]
            elif y >= y1 - 1:
                col = S[4]
            else:
                col = S[5]
            px(img, x, y, col)

    # Punched diamond-lattice pinholes on tin panel
    punched_holes = [
        (25, 15),
        (24, 16), (26, 16),
        (23, 17), (25, 17), (27, 17),
        (24, 18), (26, 18),
        (25, 19),
        (24, 20), (26, 20),
        (23, 21), (25, 21), (27, 21),
        (24, 22), (26, 22),
        (25, 23),
    ]
    for hx, hy in punched_holes:
        px(img, hx, hy, S[0] if hx in (24, 25, 26) else S[1])

    # Iron latch on outer stile of open door
    px(img, 28, 19, S[4])
    px(img, 28, 20, S[2])
    px(img, 29, 19, S[4])
    px(img, 29, 20, S[1])
    px(img, 30, 18, S[0])
    px(img, 30, 19, S[4])
    px(img, 30, 20, S[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarf-boot-bath-stool": draw_boot_bath_stool(),
        "fa-dwarf-ration-pie-safe": draw_ration_pie_safe(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 32))
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()