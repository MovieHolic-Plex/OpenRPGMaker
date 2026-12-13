import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp
}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hspan(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vspan(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_mushroom_barrow_rest() -> Image.Image:
    """32x32 squat wooden cart prop with mushroom-cap saddle, deep axle notch, and splayed feet."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    C = PAL["cedar"]
    DW = PAL["darkwood"]
    ST = PAL["steel"]
    INK = PAL["ink"]
    PV = PAL["pavement"]

    # 1. Soft opaque contact shadow under splayed feet and stem arch
    hspan(img, 9, 22, 24, PV[0])
    hspan(img, 8, 23, 25, INK[0])
    hspan(img, 10, 21, 26, PV[0])
    # Left foot shadow
    hspan(img, 3, 11, 27, INK[0])
    hspan(img, 2, 11, 28, INK[0])
    hspan(img, 3, 10, 29, PV[0])
    hspan(img, 4, 8, 30, PV[0])
    # Right foot shadow
    hspan(img, 20, 28, 27, INK[0])
    hspan(img, 20, 29, 28, INK[0])
    hspan(img, 21, 28, 29, PV[0])
    hspan(img, 23, 27, 30, PV[0])

    # 2. Squat central timber body / stem (x: 7..24, y: 15..24)
    for y in range(15, 24):
        for x in range(7, 25):
            if x == 7 or x == 24:
                put(img, x, y, W[0])
            elif x <= 10:
                put(img, x, y, W[5])
            elif x <= 14:
                put(img, x, y, W[4])
            elif x <= 19:
                put(img, x, y, W[3])
            else:
                put(img, x, y, W[2])

    # Bottom bridge arch of stem between splayed legs
    hspan(img, 11, 20, 24, W[0])
    hspan(img, 11, 15, 23, W[2])
    hspan(img, 16, 20, 23, W[1])

    # Vertical timber plank seams on stem
    vspan(img, 11, 17, 22, W[2])
    vspan(img, 15, 17, 23, W[1])
    vspan(img, 20, 17, 22, W[1])

    # Deep overhang cast shadow under the mushroom cap's broad front lip
    hspan(img, 8, 23, 16, DW[1])
    hspan(img, 8, 12, 17, W[1])
    hspan(img, 13, 18, 17, DW[1])
    hspan(img, 19, 23, 17, DW[1])
    hspan(img, 12, 19, 18, W[1])

    # Iron reinforcement tie-strap below axle notch
    hspan(img, 11, 20, 19, ST[0])
    hspan(img, 11, 15, 20, ST[4])
    hspan(img, 16, 20, 20, ST[3])
    put(img, 11, 20, ST[0])
    put(img, 20, 20, ST[0])
    put(img, 12, 20, ST[6])
    put(img, 19, 20, ST[5])
    hspan(img, 11, 20, 21, ST[1])

    # 3. Two splayed feet projecting forward-left and forward-right beneath the broad front lip
    # Left splayed foot (projects from stem x:7..13 down-left to x:2..10, y:21..28)
    left_rows = [
        # (y, x_start, pixels)
        (21, 6, [W[0], C[5], W[6], W[5], W[4], W[3], W[1], W[0]]),
        (22, 5, [W[0], C[5], C[5], W[6], W[5], W[4], W[2], W[1], W[0]]),
        (23, 4, [W[0], C[6], C[5], W[6], W[5], W[5], W[2], W[1], W[0]]),
        (24, 3, [W[0], C[5], C[6], W[6], W[6], W[5], W[3], W[2], W[1], W[0]]),
        (25, 2, [W[0], C[5], C[6], C[5], C[5], W[6], W[5], W[2], W[1], W[0]]),
        (26, 2, [W[0], W[4], W[5], W[4], W[4], W[3], W[3], W[1], W[0]]),
        (27, 2, [W[0], W[3], W[3], W[3], W[2], W[2], W[1], W[0]]),
        (28, 3, [W[0], W[0], W[0], W[0], W[0], W[0]]),
    ]
    for y, xs, cols in left_rows:
        for i, col in enumerate(cols):
            put(img, xs + i, y, col)

    # Right splayed foot (projects from stem x:18..24 down-right to x:21..29, y:21..28)
    right_rows = [
        (21, 18, [W[0], W[3], W[4], W[5], W[4], W[4], W[3], W[0]]),
        (22, 18, [W[0], W[3], W[4], W[5], W[5], W[4], W[4], W[3], W[0]]),
        (23, 19, [W[0], W[3], W[4], W[5], W[5], W[4], W[4], W[3], W[0]]),
        (24, 19, [W[0], W[2], W[3], W[4], W[5], W[5], W[4], W[4], W[3], W[0]]),
        (25, 20, [W[0], W[2], W[3], W[5], W[5], W[5], W[4], W[4], W[3], W[0]]),
        (26, 21, [W[0], W[2], W[3], W[3], W[2], W[2], W[2], W[1], W[0]]),
        (27, 22, [W[0], W[2], W[2], W[2], W[1], W[1], W[1], W[0]]),
        (28, 23, [W[0], W[0], W[0], W[0], W[0], W[0]]),
    ]
    for y, xs, cols in right_rows:
        for i, col in enumerate(cols):
            put(img, xs + i, y, col)

    # Wooden dowel pegs anchoring splayed feet
    put(img, 9, 22, C[5])
    put(img, 22, 22, C[4])

    # 4. Mushroom-cap saddle with broad front lip and deep central axle notch (y: 3..17, x: 2..29)
    # Left mushroom cap dome + broad front lip (x: 2..12)
    hspan(img, 7, 11, 3, W[0])
    hspan(img, 5, 6, 4, W[0])
    hspan(img, 7, 11, 4, C[5])
    put(img, 12, 4, W[0])

    put(img, 4, 5, W[0])
    hspan(img, 5, 9, 5, C[6])
    hspan(img, 10, 11, 5, C[5])
    put(img, 12, 5, W[0])

    put(img, 3, 6, W[0])
    hspan(img, 4, 8, 6, C[6])
    hspan(img, 9, 11, 6, C[5])

    for y in range(7, 11):
        put(img, 2, y, W[0])
        for x in range(3, 12):
            if x <= 7 and y <= 8:
                put(img, x, y, C[6])
            elif x <= 9 and y <= 9:
                put(img, x, y, C[5])
            else:
                put(img, x, y, W[6])

    # Subtle wood grain on left dome top
    put(img, 6, 8, W[6])
    put(img, 7, 8, W[6])
    put(img, 9, 7, W[5])
    put(img, 10, 9, W[5])

    # Left broad front lip bevel (y=11) and thick front face (y=12..15)
    put(img, 2, 11, W[0])
    hspan(img, 3, 9, 11, C[6])
    hspan(img, 10, 11, 11, C[5])

    put(img, 2, 12, W[0])
    hspan(img, 3, 6, 12, W[6])
    hspan(img, 7, 11, 12, W[5])

    put(img, 2, 13, W[0])
    hspan(img, 3, 5, 13, W[5])
    hspan(img, 6, 11, 13, W[4])
    put(img, 8, 13, W[3])  # grain tick

    put(img, 3, 14, W[0])
    hspan(img, 4, 7, 14, W[3])
    hspan(img, 8, 11, 14, W[2])

    hspan(img, 4, 11, 15, W[0])

    # Right mushroom cap dome + broad front lip (x: 19..29)
    hspan(img, 20, 24, 3, W[0])
    put(img, 19, 4, W[0])
    hspan(img, 20, 24, 4, W[5])
    hspan(img, 25, 26, 4, W[0])

    put(img, 19, 5, W[0])
    hspan(img, 20, 22, 5, C[4])
    hspan(img, 23, 26, 5, W[4])
    put(img, 27, 5, W[0])

    hspan(img, 20, 23, 6, W[5])
    hspan(img, 24, 27, 6, W[4])
    put(img, 28, 6, W[0])

    for y in range(7, 11):
        put(img, 29, y, W[0])
        for x in range(20, 29):
            if x <= 22:
                put(img, x, y, W[5])
            elif x <= 26:
                put(img, x, y, W[4])
            else:
                put(img, x, y, W[3])

    # Subtle wood grain on right dome top
    put(img, 23, 8, W[3])
    put(img, 24, 8, W[3])
    put(img, 26, 9, W[2])

    # Right broad front lip bevel (y=11) and thick front face (y=12..15)
    hspan(img, 20, 24, 11, C[4])
    hspan(img, 25, 28, 11, W[5])
    put(img, 29, 11, W[0])

    hspan(img, 20, 24, 12, W[4])
    hspan(img, 25, 28, 12, W[3])
    put(img, 29, 12, W[0])

    hspan(img, 20, 24, 13, W[3])
    hspan(img, 25, 28, 13, W[2])
    put(img, 23, 13, W[2])
    put(img, 29, 13, W[0])

    hspan(img, 20, 24, 14, W[2])
    hspan(img, 25, 27, 14, W[1])
    put(img, 28, 14, W[0])

    hspan(img, 20, 27, 15, W[0])

    # 5. Deep central axle notch cut through the mushroom-cap saddle (x: 12..19, y: 5..17)
    hspan(img, 13, 18, 5, W[0])
    for y in range(6, 14):
        put(img, 12, y, W[2] if y < 11 else W[3])  # Left upper rim edge
        put(img, 13, y, W[1])                      # Steep left inner wall (in shadow)
        put(img, 14, y, DW[2])                     # Deep inner left crease
        put(img, 15, y, W[2])                      # Concave axle bed left
        put(img, 16, y, W[3])                      # Concave axle bed right
        put(img, 17, y, W[5])                      # Steep right inner wall (lit from top-left)
        put(img, 18, y, C[4])                      # Bright upper right inner wall
        put(img, 19, y, C[5] if y < 12 else W[5])  # Lit right rim crest

    # Worn dark axle rub streak along bottom of cradle
    vspan(img, 15, 7, 12, DW[1])
    vspan(img, 16, 8, 12, W[2])

    # Front U-shaped lip and thickness around the deep axle notch (y: 13..17)
    put(img, 12, 13, W[2])
    put(img, 12, 14, W[2])
    put(img, 13, 14, W[2])
    hspan(img, 14, 17, 14, C[4])  # Front bottom lip highlight of the U-notch
    put(img, 18, 14, W[4])
    put(img, 19, 14, W[3])

    put(img, 12, 15, W[1])
    put(img, 13, 15, W[3])
    hspan(img, 14, 17, 15, W[3])
    put(img, 18, 15, W[2])
    put(img, 19, 15, W[1])

    put(img, 12, 16, W[0])
    hspan(img, 13, 15, 16, W[2])
    hspan(img, 16, 18, 16, W[1])
    put(img, 19, 16, W[0])

    hspan(img, 13, 18, 17, W[0])

    return img


def draw_giants_broken_heel() -> Image.Image:
    """32x16 detached giant black boot heel with horseshoe of blunt nails on top and 3 brown leather layers in front."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    K = PAL["kuro"]
    ST = PAL["steel"]
    W = PAL["wood"]
    C = PAL["cedar"]
    CH = PAL["cha"]
    INK = PAL["ink"]
    PV = PAL["pavement"]

    # 1. Ground contact shadow (y: 13..15)
    hspan(img, 2, 29, 14, PV[0])
    hspan(img, 3, 29, 15, INK[0])
    put(img, 3, 15, PV[0])
    put(img, 29, 15, PV[0])

    # 2. Top plane of giant black boot heel (3/4 D-shaped horseshoe block, y: 0..5, x: 2..29)
    hspan(img, 9, 22, 0, K[0])

    hspan(img, 6, 8, 1, K[0])
    hspan(img, 9, 14, 1, K[3])
    hspan(img, 15, 22, 1, K[2])
    hspan(img, 23, 25, 1, K[0])

    hspan(img, 4, 5, 2, K[0])
    hspan(img, 6, 12, 2, K[3])
    hspan(img, 13, 20, 2, K[2])
    hspan(img, 21, 25, 2, K[1])
    hspan(img, 26, 27, 2, K[0])

    put(img, 3, 3, K[0])
    hspan(img, 4, 10, 3, K[3])
    hspan(img, 11, 19, 3, K[2])
    hspan(img, 20, 27, 3, K[1])
    put(img, 28, 3, K[0])

    put(img, 2, 4, K[0])
    hspan(img, 3, 9, 4, K[3])
    hspan(img, 10, 19, 4, K[2])
    hspan(img, 20, 28, 4, K[1])
    put(img, 29, 4, K[0])

    # Top-left scuffed sheen on black rubber/leather heel top
    hspan(img, 8, 11, 3, K[4])
    hspan(img, 9, 13, 4, K[3])

    # Front rim of the black top heel plate (y: 5)
    put(img, 2, 5, K[0])
    hspan(img, 3, 5, 5, K[3])
    hspan(img, 6, 13, 5, K[4])   # Lit front bevel of black top cap
    hspan(img, 14, 20, 5, K[3])
    hspan(img, 21, 26, 5, K[2])
    hspan(img, 27, 28, 5, K[1])
    put(img, 29, 5, K[0])
    # Rugged torn notch details on front rim
    put(img, 11, 5, K[2])
    put(img, 19, 5, K[1])

    # 3. Horseshoe of 7 blunt metallic nail heads on top plane
    nails = [
        (4, 4, ST[6], ST[4]),   # Front-left
        (6, 2, ST[6], ST[4]),   # Mid-left
        (10, 1, ST[6], ST[4]),  # Back-left
        (15, 1, ST[6], ST[4]),  # Back-center
        (20, 1, ST[5], ST[3]),  # Back-right
        (24, 2, ST[5], ST[3]),  # Mid-right
        (26, 4, ST[5], ST[3]),  # Front-right
    ]
    for nx, ny, c_hi, c_lo in nails:
        put(img, nx, ny, c_hi)
        put(img, nx + 1, ny, c_lo)
        # Dark recessed nail socket shadow on bottom-right
        if ny < 4:
            put(img, nx + 1, ny + 1, K[0])

    # 4. Outer black boot heel side walls wrapping curved flanks (x: 2..5 and x: 26..29, y: 6..13)
    for y in range(6, 14):
        # Left curved black side
        if y <= 12:
            put(img, 2, y, K[0])
            put(img, 3, y, K[3] if y < 10 else K[2])
            put(img, 4, y, K[2] if y < 11 else K[1])
        else:
            put(img, 3, y, K[0])
            put(img, 4, y, K[0])
        # Right curved black side
        if y <= 12:
            put(img, 27, y, K[1])
            put(img, 28, y, K[1] if y < 9 else K[0])
            put(img, 29, y, K[0])
        else:
            put(img, 27, y, K[0])
            put(img, 28, y, K[0])

    # 5. Three thick brown leather layers exposed in front (x: 5..26, y: 6..14)
    # Layer 1 (top brown leather slab: y = 6, 7, 8)
    for x in range(5, 27):
        # y=6: lit top shelf/bevel of Layer 1
        if x == 5:
            put(img, x, 6, K[1])  # Torn black-to-brown edge
        elif x <= 12:
            put(img, x, 6, C[5])
        elif x <= 19:
            put(img, x, 6, W[6])
        elif x <= 25:
            put(img, x, 6, W[4])
        else:
            put(img, x, 6, K[1])

        # y=7: thick leather body of Layer 1
        if x <= 11:
            put(img, x, 7, W[5])
        elif x <= 19:
            put(img, x, 7, W[4])
        else:
            put(img, x, 7, W[3])

        # y=8: dark recessed seam under Layer 1
        put(img, x, 8, W[1] if x <= 18 else W[0])

    # Grain/tear texture on Layer 1
    put(img, 9, 6, W[5])
    put(img, 14, 7, W[3])
    put(img, 22, 7, W[2])

    # Layer 2 (middle brown leather slab: y = 9, 10, 11)
    for x in range(5, 27):
        # y=9: lit top bevel of Layer 2
        if x <= 11:
            put(img, x, 9, C[5])
        elif x <= 18:
            put(img, x, 9, CH[6])
        elif x <= 24:
            put(img, x, 9, CH[5])
        else:
            put(img, x, 9, W[3])

        # y=10: thick leather body of Layer 2
        if x == 5:
            put(img, x, 10, K[1])
        elif x <= 12:
            put(img, x, 10, CH[5])
        elif x <= 19:
            put(img, x, 10, CH[4])
        elif x <= 25:
            put(img, x, 10, CH[3])
        else:
            put(img, x, 10, K[0])

        # y=11: dark recessed seam under Layer 2
        put(img, x, 11, W[1] if x <= 16 else W[0])

    # Grain/tear texture on Layer 2
    put(img, 8, 10, W[4])
    put(img, 16, 9, CH[5])
    put(img, 17, 10, CH[3])
    put(img, 23, 10, W[2])

    # Layer 3 (bottom brown leather slab: y = 12, 13, 14)
    for x in range(5, 27):
        # y=12: lit top bevel of Layer 3
        if x <= 12:
            put(img, x, 12, W[6])
        elif x <= 19:
            put(img, x, 12, W[5])
        else:
            put(img, x, 12, W[4])

        # y=13: thick leather body of Layer 3
        if x <= 11:
            put(img, x, 13, W[4])
        elif x <= 18:
            put(img, x, 13, W[3])
        elif x <= 24:
            put(img, x, 13, W[2])
        else:
            put(img, x, 13, W[1])

        # y=14: bottom dark leather outline
        put(img, x, 14, W[0])

    put(img, 11, 13, W[3])
    put(img, 20, 13, W[1])

    return img


def draw_cave_rope_bucket_chair() -> Image.Image:
    """32x32 low wooden bucket with front cut away for a seat, 3 thick rope loops forming scalloped back, and bright iron base band."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    C = PAL["cedar"]
    DW = PAL["darkwood"]
    ST = PAL["steel"]
    SW = PAL["straw"]
    CR = PAL["cream"]
    INK = PAL["ink"]
    PV = PAL["pavement"]

    # 1. Soft opaque contact shadow on cave floor (y: 26..30)
    hspan(img, 5, 26, 27, PV[0])
    hspan(img, 4, 27, 28, INK[0])
    hspan(img, 5, 26, 29, INK[0])
    hspan(img, 8, 23, 30, PV[0])
    put(img, 4, 28, PV[0])
    put(img, 27, 28, PV[0])

    # 2. Back & side upper wooden bucket staves + interior concave barrel back (y: 8..20, x: 4..27)
    for y in range(8, 20):
        if y == 8:
            x1, x2 = 10, 21
        elif y == 9:
            x1, x2 = 8, 23
        elif y == 10:
            x1, x2 = 6, 25
        elif y == 11:
            x1, x2 = 5, 26
        else:
            x1, x2 = 4, 27

        for x in range(x1, x2 + 1):
            if x == x1 or x == x2:
                put(img, x, y, W[0])
            else:
                # Interior concave shading (left inner wall shaded, right inner wall lit by top-left light)
                if x <= 9:
                    col = W[1]
                elif x <= 14:
                    col = W[2]
                elif x <= 18:
                    col = W[3]
                elif x <= 22:
                    col = W[4]
                else:
                    col = C[4]
                put(img, x, y, col)

    # Top wooden rim highlight along curved back wall (y: 8..11)
    hspan(img, 10, 21, 8, W[0])
    hspan(img, 10, 15, 9, C[4])
    hspan(img, 16, 21, 9, W[5])
    hspan(img, 8, 9, 10, C[5])
    hspan(img, 22, 23, 10, W[4])
    put(img, 6, 11, C[5])
    put(img, 7, 11, C[4])
    put(img, 24, 11, W[4])
    put(img, 25, 11, W[3])

    # Interior vertical stave joint lines on concave back wall
    vspan(img, 10, 10, 15, W[0])
    vspan(img, 14, 10, 14, W[1])
    vspan(img, 18, 10, 14, W[2])
    vspan(img, 22, 11, 15, W[3])

    # 3. Three thick rope loops forming a scalloped back (y: 3..13)
    # Center rope loop (x: 11..20, peak y: 3..5, leaving open loop gap at y: 6..7)
    hspan(img, 13, 18, 2, SW[0])
    put(img, 12, 3, SW[0])
    hspan(img, 13, 18, 3, SW[5])
    put(img, 15, 3, CR[5])
    put(img, 17, 3, SW[4])
    put(img, 19, 3, SW[0])

    put(img, 11, 4, SW[0])
    put(img, 12, 4, SW[5])
    put(img, 13, 4, SW[4])
    hspan(img, 14, 17, 4, SW[3])
    put(img, 15, 4, SW[4])
    put(img, 18, 4, SW[3])
    put(img, 19, 4, SW[3])
    put(img, 20, 4, SW[0])

    put(img, 11, 5, SW[0])
    put(img, 12, 5, SW[4])
    put(img, 13, 5, SW[2])
    hspan(img, 14, 17, 5, SW[0])  # Inner bottom outline of center arch
    put(img, 18, 5, SW[2])
    put(img, 19, 5, SW[3])
    put(img, 20, 5, SW[0])

    # Center loop side legs down to rim knots (y: 6..9), keeping x:14..17 open loop hole at y:6..7
    for y in (6, 7):
        put(img, 11, y, SW[0])
        put(img, 12, y, SW[4] if y == 6 else SW[3])
        put(img, 13, y, SW[0])
        # Clear out open loop window inside center rope arch
        for gx in range(14, 18):
            img.putpixel((gx, y), (0, 0, 0, 0))
        put(img, 18, y, SW[0])
        put(img, 19, y, SW[3] if y == 6 else SW[2])
        put(img, 20, y, SW[0])

    # Left rope loop (x: 5..12, peak y: 5..6, open loop window at x:8..9, y:8..9)
    hspan(img, 7, 10, 5, SW[0])
    put(img, 6, 6, SW[0])
    hspan(img, 7, 10, 6, SW[5])
    put(img, 9, 6, SW[4])
    put(img, 11, 6, SW[0])

    put(img, 5, 7, SW[0])
    put(img, 6, 7, SW[5])
    put(img, 7, 7, SW[4])
    hspan(img, 8, 9, 7, SW[3])
    put(img, 10, 7, SW[3])
    put(img, 11, 7, SW[2])

    put(img, 5, 8, SW[0])
    put(img, 6, 8, SW[4])
    put(img, 7, 8, SW[0])
    img.putpixel((8, 8), (0, 0, 0, 0))  # Open loop gap in left scallop
    img.putpixel((9, 8), (0, 0, 0, 0))
    put(img, 10, 8, SW[0])

    put(img, 5, 9, SW[0])
    put(img, 6, 9, SW[4])
    put(img, 7, 9, SW[2])
    put(img, 8, 9, SW[0])
    put(img, 9, 9, SW[0])

    put(img, 5, 10, SW[0])
    put(img, 6, 10, SW[3])
    put(img, 7, 10, SW[0])

    # Right rope loop (x: 19..26, peak y: 5..6, open loop window at x:22..23, y:8)
    hspan(img, 21, 24, 5, SW[0])
    put(img, 20, 6, SW[0])
    hspan(img, 21, 24, 6, SW[4])
    put(img, 22, 6, SW[5])
    put(img, 25, 6, SW[0])

    put(img, 20, 7, SW[2])
    put(img, 21, 7, SW[4])
    hspan(img, 22, 23, 7, SW[2])
    put(img, 24, 7, SW[3])
    put(img, 25, 7, SW[3])
    put(img, 26, 7, SW[0])

    put(img, 21, 8, SW[0])
    img.putpixel((22, 8), (0, 0, 0, 0))  # Open loop gap in right scallop
    img.putpixel((23, 8), (0, 0, 0, 0))
    put(img, 24, 8, SW[0])
    put(img, 25, 8, SW[3])
    put(img, 26, 8, SW[0])

    put(img, 22, 9, SW[0])
    put(img, 23, 9, SW[0])
    put(img, 24, 9, SW[2])
    put(img, 25, 9, SW[2])
    put(img, 26, 9, SW[0])

    put(img, 24, 10, SW[0])
    put(img, 25, 10, SW[2])
    put(img, 26, 10, SW[0])

    # Plump braided rope knots binding the 3 scalloped loops into the bucket rim
    knots = [(5, 11, True), (11, 8, True), (19, 8, False), (25, 11, False)]
    for kx, ky, bright in knots:
        put(img, kx, ky, SW[5] if bright else SW[4])
        put(img, kx + 1, ky, SW[3] if bright else SW[2])
        put(img, kx, ky + 1, SW[3] if bright else SW[2])
        put(img, kx + 1, ky + 1, SW[1])
        put(img, kx, ky + 2, SW[0])
        put(img, kx + 1, ky + 2, SW[0])

    # 4. Wooden seat plank plane inside the cut-away front (y: 14..19, x: 7..24)
    hspan(img, 9, 22, 14, W[1])  # Ambient occlusion crease against back staves
    for y in range(15, 19):
        for x in range(8, 24):
            if y == 17:
                # Horizontal seat plank seam
                put(img, x, y, W[3] if x < 16 else W[2])
            elif x <= 13:
                put(img, x, y, C[5] if y >= 16 else C[4])
            elif x <= 19:
                put(img, x, y, W[6] if y >= 16 else W[5])
            else:
                put(img, x, y, W[5] if y >= 16 else W[4])

    # Front edge of cut-away wooden seat (y: 19..20, x: 8..23)
    hspan(img, 8, 15, 19, C[6])
    hspan(img, 16, 21, 19, C[5])
    hspan(img, 22, 23, 19, W[5])
    hspan(img, 8, 15, 20, W[4])
    hspan(img, 16, 23, 20, W[3])

    # 5. Exterior side armrests stepping down into cut-away front + lower bucket staves (y: 13..28)
    # Left tall armrest exterior (x: 4..8, y: 13..20)
    for y in range(13, 21):
        put(img, 4 if y < 19 else 5, y, W[0])
        if y < 19:
            put(img, 5, y, C[5])
            put(img, 6, y, W[6])
            put(img, 7, y, W[5])
            # Cut-away curved inner rim edge on left arm
            put(img, 8, y, C[6] if y >= 15 else W[0])
        else:
            put(img, 6, y, C[5])
            put(img, 7, y, W[5])

    # Right tall armrest exterior (x: 23..27, y: 13..20)
    for y in range(13, 21):
        put(img, 27 if y < 19 else 26, y, W[0])
        if y < 19:
            put(img, 26, y, W[1])
            put(img, 25, y, W[2])
            put(img, 24, y, W[3])
            # Cut-away curved inner rim edge on right arm
            put(img, 23, y, C[4] if y >= 15 else W[0])
        else:
            put(img, 25, y, W[1])
            put(img, 24, y, W[2])

    # Lower cylindrical bucket staves below seat cutout (y: 21..28, tapering from x:5..26 to x:6..25)
    for y in range(21, 29):
        if y <= 23:
            x1, x2 = 5, 26
        elif y <= 27:
            x1, x2 = 6, 25
        else:
            x1, x2 = 9, 22

        for x in range(x1, x2 + 1):
            if y == 28 or (y == 27 and (x <= 8 or x >= 23)):
                put(img, x, y, W[0])
            elif x == x1 or x == x2:
                put(img, x, y, W[0])
            elif y == 21 and 8 <= x <= 23:
                # Shadow directly under the cut-away seat lip
                put(img, x, y, W[1])
            else:
                if x <= 9:
                    put(img, x, y, W[6])
                elif x <= 14:
                    put(img, x, y, W[5])
                elif x <= 18:
                    put(img, x, y, W[4])
                elif x <= 22:
                    put(img, x, y, W[2])
                else:
                    put(img, x, y, W[1])

    # Vertical exterior stave seams
    for sx, col in [(9, W[3]), (13, W[2]), (18, W[1]), (22, W[0])]:
        vspan(img, sx, 21, 27, col)

    # 6. Bright iron band around the bucket's base (curved 3/4 band at y: 22..26)
    for x in range(5, 27):
        if x in (5, 26):
            by = 22
        elif x in (6, 7, 24, 25):
            by = 23
        elif x in (8, 9, 22, 23):
            by = 23
        else:
            by = 24

        if x == 5 or x == 26:
            vspan(img, x, by, by + 2, ST[0])
            continue

        # Top bright specular rim, gleaming middle band, shaded lower edge, dark underside outline
        if x <= 11:
            c_top, c_mid, c_bot = ST[6], ST[6], ST[4]
        elif x <= 17:
            c_top, c_mid, c_bot = ST[6], ST[5], ST[3]
        elif x <= 22:
            c_top, c_mid, c_bot = ST[5], ST[4], ST[2]
        else:
            c_top, c_mid, c_bot = ST[4], ST[3], ST[1]

        put(img, x, by - 1, ST[1] if x < 18 else ST[0])
        put(img, x, by, c_top)
        put(img, x, by + 1, c_mid)
        put(img, x, by + 2, ST[0] if y == 28 else c_bot)
        # Ensure crisp dark iron bottom border
        if by + 2 <= 26:
            put(img, x, by + 2, ST[1] if x <= 14 else ST[0])

    # Bright iron rivets along the base band
    put(img, 8, 24, ST[6])
    put(img, 9, 24, ST[3])
    put(img, 15, 25, ST[6])
    put(img, 16, 25, ST[2])
    put(img, 22, 24, ST[5])
    put(img, 23, 24, ST[1])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-mine-mushroom-barrow-rest", (32, 32), draw_mushroom_barrow_rest()),
        ("fa-giants-broken-heel", (32, 16), draw_giants_broken_heel()),
        ("fa-cave-rope-bucket-chair", (32, 32), draw_cave_rope_bucket_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()