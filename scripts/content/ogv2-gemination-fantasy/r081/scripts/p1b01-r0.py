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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def fill_rect(
    img: Image.Image, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]
) -> None:
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, col)


def fill_ellipse(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    col: tuple[int, int, int, int],
) -> None:
    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    pixels = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_iron_apron_bench() -> Image.Image:
    """48x32: A russet leather apron covers half a low oak bench, with its
    square bib on the seat and its split hem draped between the front legs.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    brick = PAL["brick"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow on ground under bench legs & draped hem
    hline(img, 5, 42, 27, pave[0])
    hline(img, 4, 13, 28, pave[0])
    hline(img, 34, 43, 28, pave[0])
    hline(img, 16, 36, 28, pave[0])
    hline(img, 17, 25, 29, pave[0])
    hline(img, 28, 35, 29, pave[0])
    hline(img, 5, 11, 27, ink[0])
    hline(img, 36, 42, 27, ink[0])
    hline(img, 18, 24, 28, ink[0])
    hline(img, 29, 35, 28, ink[0])

    # 2. Recessed back oak legs & low stretcher rail (peeks through apron split)
    # Back-left leg
    fill_rect(img, 9, 19, 12, 25, wood[0])
    fill_rect(img, 10, 19, 11, 24, wood[2])
    vline(img, 11, 19, 24, wood[1])
    # Back-right leg
    fill_rect(img, 35, 19, 38, 25, wood[0])
    fill_rect(img, 36, 19, 37, 24, wood[1])
    # Low stretcher bar between legs (y = 22..24)
    hline(img, 9, 38, 22, wood[0])
    hline(img, 9, 38, 23, wood[3])
    hline(img, 26, 38, 23, wood[2])
    hline(img, 9, 38, 24, wood[0])
    # Recessed under-seat rail (y = 19..20)
    hline(img, 8, 39, 19, wood[1])
    hline(img, 8, 39, 20, wood[0])

    # 3. Front oak legs (left: x=5..9, right: x=38..42, y=18..27)
    # Front-left leg
    fill_rect(img, 5, 18, 9, 27, wood[0])
    vline(img, 6, 19, 26, wood[5])
    vline(img, 7, 19, 26, wood[4])
    vline(img, 8, 19, 26, wood[2])
    hline(img, 6, 8, 19, wood[2])  # overhang shadow from seat slab
    put(img, 7, 22, wood[3])
    put(img, 7, 23, wood[3])

    # Front-right leg
    fill_rect(img, 38, 18, 42, 27, wood[0])
    vline(img, 39, 19, 26, wood[4])
    vline(img, 40, 19, 26, wood[3])
    vline(img, 41, 19, 26, wood[2])
    hline(img, 39, 41, 19, wood[1])
    put(img, 40, 23, wood[2])
    put(img, 40, 24, wood[2])

    # Forged iron leg-to-seat corner brackets on front legs
    for lx in (5, 38):
        fill_rect(img, lx, 18, lx + 4, 20, steel[0])
        hline(img, lx + 1, lx + 3, 19, steel[3] if lx < 20 else steel[2])
        put(img, lx + 1, 19, steel[5] if lx < 20 else steel[4])

    # 4. Low oak bench top slab (3/4 top-down: top plane y=5..15, front edge y=16..18)
    # Outer dark wood outline
    hline(img, 4, 43, 5, wood[0])
    fill_rect(img, 3, 6, 44, 18, wood[0])

    # Top plane of two thick joined oak planks (x=4..43, y=6..15)
    for y in range(6, 16):
        for x in range(4, 44):
            # Top-left to bottom-right subtle oak lighting
            if y == 6:
                col = cedar[6] if x < 18 else (cedar[5] if x < 34 else cedar[4])
            elif y == 10:
                # Plank division groove
                col = wood[2] if (x % 7 != 0) else wood[1]
            elif y == 11:
                # Lit bevel below plank seam
                col = cedar[5] if x < 24 else cedar[4]
            elif y == 15:
                # Front top lip catching top-left light
                col = cedar[6] if x < 19 else (cedar[5] if x < 36 else wood[5])
            else:
                if x < 16:
                    col = cedar[4] if y < 10 else wood[6]
                elif x < 33:
                    col = wood[6] if y < 10 else wood[5]
                else:
                    col = wood[5] if y < 10 else wood[4]
            put(img, x, y, col)

    # Oak wood grain streaks and knot on uncovered left half of seat
    hline(img, 6, 13, 8, wood[5])
    hline(img, 14, 18, 7, cedar[5])
    hline(img, 7, 15, 13, wood[4])
    put(img, 11, 12, wood[3])
    put(img, 12, 12, wood[4])
    put(img, 10, 13, wood[3])
    hline(img, 37, 42, 8, wood[4])
    hline(img, 38, 42, 13, wood[3])

    # Front thickness of oak bench slab (y=16..17, y=18 is wood[0] outline)
    for x in range(4, 44):
        c16 = wood[4] if x < 18 else (wood[3] if x < 36 else wood[2])
        c17 = wood[3] if x < 18 else (wood[2] if x < 36 else wood[1])
        put(img, x, 16, c16)
        put(img, x, 17, c17)
    # Subtle end-grain / bolt accent on front slab edge
    hline(img, 8, 13, 16, wood[5])
    put(img, 4, 16, wood[5])

    # Forged iron corner binding straps at left and right ends of bench top
    for sx, bright in ((5, True), (40, False)):
        fill_rect(img, sx, 5, sx + 2, 7, steel[0])
        put(img, sx + 1, 6, steel[5] if bright else steel[4])
        fill_rect(img, sx, 14, sx + 2, 18, steel[0])
        put(img, sx + 1, 15, steel[5] if bright else steel[4])
        put(img, sx + 1, 16, steel[3] if bright else steel[2])
        put(img, sx + 1, 17, steel[2] if bright else steel[1])

    # 5. Cast shadow from russet leather apron onto the oak bench
    vline(img, 33, 8, 12, wood[3])
    vline(img, 37, 13, 15, wood[3])
    vline(img, 37, 16, 17, wood[1])
    hline(img, 13, 17, 14, wood[3])
    hline(img, 37, 40, 14, wood[3])

    # 6. Russet leather apron covering half the bench (x=17..36)
    # Neck strap loop resting on the upper oak seat behind/left of the square bib
    for nx, ny in ((18, 7), (18, 6), (19, 6), (20, 5), (21, 5), (22, 6), (30, 6), (31, 6)):
        put(img, nx, ny, brick[0])
    put(img, 19, 7, brick[4])
    put(img, 20, 6, brick[5])
    put(img, 21, 6, steel[5])  # small iron neck-strap buckle
    hline(img, 22, 29, 6, brick[3])

    # Waist tie straps trailing slightly onto the seat at y=12..13
    hline(img, 13, 17, 12, brick[0])
    hline(img, 13, 17, 13, brick[4])
    put(img, 12, 13, brick[0])
    hline(img, 36, 40, 12, brick[0])
    hline(img, 36, 39, 13, brick[3])
    put(img, 40, 13, brick[0])

    # Square bib lying flat on the 3/4 bench seat (x=21..32, y=7..12)
    fill_rect(img, 21, 7, 32, 12, brick[0])
    for y in range(8, 12):
        for x in range(22, 32):
            if y == 8 or x == 22:
                col = brick[5] if x < 30 else brick[4]
            elif x >= 30:
                col = brick[3]
            else:
                col = brick[4]
            put(img, x, y, col)
    put(img, 22, 8, brick[6])  # top-left leather glint on bib
    # Stitched chest pocket on square bib (x=25..29, y=9..11)
    hline(img, 25, 29, 9, brick[2])
    hline(img, 25, 28, 10, brick[5])
    put(img, 29, 10, brick[3])
    hline(img, 25, 29, 11, brick[2])
    # Brass/iron corner rivets on bib
    put(img, 23, 8, steel[5])
    put(img, 30, 8, steel[4])

    # Waistband & upper skirt flaring across half the seat (x=17..36, y=12..15)
    fill_rect(img, 17, 12, 36, 15, brick[0])
    # Waistband seam at y=12
    hline(img, 18, 35, 12, brick[2])
    hline(img, 20, 32, 12, brick[3])
    # Seat drape approaching front lip (y=13..14)
    for y in (13, 14):
        for x in range(18, 36):
            if x < 23:
                col = brick[5] if y == 13 else brick[4]
            elif x < 31:
                col = brick[4]
            else:
                col = brick[3]
            put(img, x, y, col)

    # Specular highlight roll where the leather bends over the front bench edge (y=15)
    for x in range(18, 36):
        if x < 27:
            put(img, x, 15, brick[6])
        elif x < 33:
            put(img, x, 15, brick[5])
        else:
            put(img, x, 15, brick[4])

    # Upper vertical drop before split (x=17..36, y=16..18)
    fill_rect(img, 17, 16, 36, 18, brick[0])
    for y in range(16, 19):
        for x in range(18, 36):
            if y == 16:
                col = brick[4] if x < 29 else brick[3]
            else:
                # Subtle drape wave across upper skirt
                if x in (19, 20, 29, 30):
                    col = brick[4] if x < 25 else brick[3]
                elif x in (25, 26, 27):
                    col = brick[2]
                elif x >= 33:
                    col = brick[2]
                else:
                    col = brick[3]
            put(img, x, y, col)

    # Split apex reinforcement rivet at center (x=26..27, y=18..19)
    put(img, 26, 18, steel[5])
    put(img, 27, 18, brick[1])

    # Split hem draped between the front legs (y=19..28)
    # Left split leg panel: x=17..25, y=19..28 (gap at x=26..27/28)
    for y in range(19, 29):
        x_l, x_r = 17, 25
        if y == 28:
            hline(img, x_l + 1, x_r - 1, y, brick[0])
            continue
        put(img, x_l, y, brick[0])
        put(img, x_r, y, brick[0])
        for x in range(x_l + 1, x_r):
            if y == 27:
                # Bottom outline at outer corners, stitched hem inside
                col = brick[0] if x in (x_l + 1, x_r - 1) else brick[2]
            elif y == 26:
                # Stitched hem line
                col = brick[4] if (x % 2 == 0) else brick[2]
            else:
                if x in (18, 19):
                    col = brick[4]
                elif x == 20:
                    col = brick[5]  # soft vertical fold crest
                elif x in (21, 22):
                    col = brick[3]
                else:
                    col = brick[2]
            put(img, x, y, col)

    # Right split leg panel: x=28..36 (y=19..22), x=29..36 (y=23..27)
    for y in range(19, 28):
        x_l = 28 if y < 23 else 29
        x_r = 36
        if y == 27:
            hline(img, x_l + 1, x_r - 1, y, brick[0])
            continue
        put(img, x_l, y, brick[0])
        put(img, x_r, y, brick[0])
        for x in range(x_l + 1, x_r):
            if y == 26:
                col = brick[0] if x in (x_l + 1, x_r - 1) else brick[1]
            elif y == 25:
                col = brick[3] if (x % 2 == 1) else brick[1]
            else:
                if x == x_l + 1:
                    col = brick[3]
                elif x in (31, 32):
                    col = brick[4] if y < 23 else brick[3]  # fold crest
                elif x in (33, 34):
                    col = brick[2]
                else:
                    col = brick[1]
            put(img, x, y, col)

    return img


def draw_copper_laundry_funnel_cart() -> Image.Image:
    """48x32: A single huge copper funnel lies sideways in an iron wheelbarrow,
    its dark flared mouth facing forward over the solid wheel and its narrow
    tip between the handles.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    copper = PAL["orange"]
    cha = PAL["cha"]
    wood = PAL["wood"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under wheel, barrow belly, and rear iron legs
    fill_ellipse(img, 9.5, 28.2, 6.0, 1.8, pave[0])
    hline(img, 14, 35, 28, pave[0])
    hline(img, 25, 36, 27, pave[0])
    hline(img, 28, 35, 29, pave[0])
    hline(img, 6, 13, 28, ink[0])
    hline(img, 29, 34, 28, ink[0])

    # 2. Far (back) wheelbarrow components in 3/4 view
    # Far handle (y=9..11, x=33..44)
    hline(img, 33, 39, 9, steel[0])
    hline(img, 33, 39, 10, steel[3])
    hline(img, 33, 39, 11, steel[0])
    # Wooden grip on far handle (x=40..44)
    hline(img, 40, 43, 9, wood[0])
    hline(img, 40, 43, 10, wood[4])
    put(img, 44, 10, wood[0])
    hline(img, 40, 43, 11, wood[0])

    # Far rear support leg peeking behind near leg (x=26..29, y=23..26)
    fill_rect(img, 26, 23, 29, 26, steel[0])
    vline(img, 27, 24, 25, steel[2])
    vline(img, 28, 24, 25, steel[1])

    # Far wheel axle strut
    hline(img, 10, 15, 19, steel[0])
    hline(img, 10, 15, 20, steel[2])

    # Back rim and dark interior basin of the iron wheelbarrow tub
    hline(img, 15, 34, 8, steel[0])
    hline(img, 14, 34, 9, steel[4])
    hline(img, 28, 34, 9, steel[3])
    fill_rect(img, 14, 10, 34, 17, kuro[1])
    hline(img, 15, 33, 10, steel[1])
    # Rear tub wall edge with dipped saddle notch for funnel spout
    vline(img, 34, 9, 12, steel[0])
    vline(img, 33, 10, 12, steel[2])

    # 3. Solid wheel at front-left (x=3..14, y=17..28) in 3/4 perspective
    # Back/top-left tire tread thickness
    fill_ellipse(img, 8.2, 22.3, 5.1, 5.3, steel[0])
    fill_ellipse(img, 8.2, 22.3, 4.2, 4.4, steel[4])
    # Front solid forged disc face
    fill_ellipse(img, 9.3, 22.8, 5.0, 5.3, steel[0])
    for y in range(18, 29):
        for x in range(4, 15):
            dx = (x - 9.3) / 4.1
            dy = (y - 22.8) / 4.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.68:
                    # Outer solid wheel rim bevel
                    col = steel[4] if (dx + dy < 0.0) else steel[2]
                else:
                    # Solid iron disc plate (no spokes/holes)
                    col = steel[3] if (dx + dy < -0.25) else (steel[2] if (dx + dy < 0.35) else steel[1])
                put(img, x, y, col)
    # Tread highlight on top-left tire edge
    put(img, 5, 19, steel[5])
    put(img, 6, 18, steel[5])
    put(img, 7, 18, steel[5])
    put(img, 4, 20, steel[5])
    # 4 disc rivets on solid wheel
    for rx, ry in ((7, 21), (11, 21), (7, 25), (11, 25)):
        put(img, rx, ry, steel[4])
    # Central raised axle hubcap
    fill_rect(img, 8, 22, 10, 24, steel[0])
    put(img, 8, 22, steel[5])
    put(img, 9, 22, steel[4])
    put(img, 8, 23, steel[4])
    put(img, 9, 23, steel[3])

    # Shadow cast by overhanging funnel mouth onto top of solid wheel
    for sx in range(6, 14):
        if img.getpixel((sx, 18))[3] == 255:
            put(img, sx, 18, steel[0])
        if img.getpixel((sx, 19))[3] == 255 and sx > 7:
            put(img, sx, 19, steel[1])

    # 4. Huge copper funnel lying sideways in the wheelbarrow
    # Part A: Narrow copper tip/spout extending right between the handles (x=33..42, y=13..16)
    for x in range(33, 43):
        if x < 38:
            put(img, x, 12, copper[0])
            put(img, x, 13, copper[5] if x < 36 else copper[4])
            put(img, x, 14, copper[3])
            put(img, x, 15, copper[1])
            put(img, x, 16, copper[0])
        elif x < 42:
            put(img, x, 13, copper[0])
            put(img, x, 14, copper[4] if x < 40 else copper[3])
            put(img, x, 15, copper[2] if x < 40 else copper[1])
            put(img, x, 16, copper[0])
        else:
            # Tip end with dark spout bore at x=42
            put(img, x, 13, copper[0])
            put(img, x, 14, cha[0])
            put(img, x, 15, cha[0])
            put(img, x, 16, copper[0])

    # Neck collar ring where cone meets narrow spout (x=32..33, y=11..17)
    fill_rect(img, 32, 11, 33, 17, copper[0])
    put(img, 32, 12, copper[5])
    put(img, 33, 12, copper[4])
    put(img, 32, 13, copper[3])
    put(img, 33, 13, copper[3])
    put(img, 32, 14, copper[2])
    put(img, 33, 14, copper[2])
    put(img, 32, 15, copper[1])
    put(img, 33, 15, copper[1])

    # Part B: Huge conical copper body tapering across the tub (x=11..31)
    for x in range(11, 32):
        # Smooth conical taper with flared trumpet curve near mouth (x=11..15)
        u = (x - 11) / 20.0  # 0.0 at mouth neck -> 1.0 at collar
        flare = 1.6 * ((1.0 - u) ** 3)
        y_top_f = 5.4 + 6.0 * u - flare
        y_bot_f = 18.2 - 1.6 * u + 0.6 * flare
        y_top = int(round(y_top_f))
        y_bot = int(round(y_bot_f))
        span = max(1, y_bot - y_top)

        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot:
                put(img, x, y, copper[0])
                continue
            t = (y - y_top) / float(span)
            # Ray-aligned conical metallic shading
            if t < 0.18:
                col = copper[3]
            elif t < 0.34:
                col = copper[5] if (x < 25 and 0.22 <= t <= 0.29) else copper[4]
            elif t < 0.56:
                col = copper[3]
            elif t < 0.76:
                col = copper[2]
            else:
                col = copper[1]
            put(img, x, y, col)

    # Soldered copper stiffening seam curving around mid-cone (x=22..24)
    for y in range(8, 18):
        sx = 22 + (1 if 10 <= y <= 15 else 0)
        if img.getpixel((sx, y))[3] == 255 and img.getpixel((sx, y)) != copper[0]:
            put(img, sx, y, copper[1] if y > 12 else copper[2])
            if img.getpixel((sx + 1, y)) != copper[0]:
                put(img, sx + 1, y, copper[5] if y <= 11 else copper[4])

    # Part C: Dark flared mouth facing forward-left over the solid wheel (x=5..15, y=3..18)
    cx_m, cy_m = 10.2, 11.0
    rx_o, ry_o = 4.6, 7.3
    rx_i, ry_i = 2.9, 5.4
    for y in range(3, 19):
        # Slight forward tilt so top leans over the wheel
        tilt = -0.14 * (y - cy_m)
        for x in range(5, 16):
            dx_o = (x - (cx_m + tilt)) / rx_o
            dy_o = (y - cy_m) / ry_o
            d_o = dx_o * dx_o + dy_o * dy_o

            dx_i = (x - (cx_m - 0.3 + tilt)) / rx_i
            dy_i = (y - cy_m) / ry_i
            d_i = dx_i * dx_i + dy_i * dy_i

            if d_o <= 1.0:
                if d_o >= 0.74:
                    # Outer copper outline of flared trumpet rim
                    put(img, x, y, copper[0])
                elif d_i > 1.0:
                    # Bright rolled copper lip around the mouth
                    if dy_o < -0.35 or dx_o < -0.2:
                        col = copper[5] if (dy_o < 0.1) else copper[4]
                    elif dy_o < 0.45:
                        col = copper[4] if dx_o > 0 else copper[3]
                    else:
                        col = copper[2]
                    put(img, x, y, col)
                else:
                    # Deep dark interior of the flared funnel mouth
                    # Graded from ink[0]/cha[0] deep inside upper-left to warm dark copper bounce at lower-right
                    depth = dx_i * 0.55 + dy_i * 0.65
                    if d_i > 0.76 and depth > 0.25:
                        col = copper[2] if depth > 0.65 else copper[1]
                    elif depth < -0.05:
                        col = ink[0]
                    elif depth < 0.32:
                        col = cha[0]
                    else:
                        col = copper[0]
                    put(img, x, y, col)

    # 5. Foreground iron wheelbarrow front rim, front wall, axle fork, near leg & near handle
    # Rolled front iron rim overlapping bottom of copper funnel (x=13..34, y=16..18)
    for x in range(13, 35):
        ry = 16 if x < 16 else 17
        put(img, x, ry, steel[0])
        put(img, x, ry + 1, steel[5] if x < 24 else (steel[4] if x < 31 else steel[3]))

    # Sloped riveted front side wall of iron tub (y=18..24)
    for y in range(18, 25):
        x_l = 13 + max(0, (y - 18) * 4 // 5)
        x_r = 34 - max(0, (y - 18) * 3 // 5)
        if y == 24:
            hline(img, x_l, x_r, y, steel[0])
            continue
        put(img, x_l, y, steel[0])
        put(img, x_r, y, steel[0])
        for x in range(x_l + 1, x_r):
            if x < x_l + 4:
                col = steel[3] if y < 21 else steel[2]  # angled front nose plane
            elif x > x_r - 3:
                col = steel[1]
            else:
                col = steel[2] if y < 21 else steel[1]
            put(img, x, y, col)

    # Iron rivets along tub front wall
    for rx in (18, 24, 29):
        put(img, rx, 20, steel[4])
        put(img, rx, 21, steel[0])

    # Near axle bracket bolting front of tub/frame to wheel hub (x=9..15, y=22..23)
    hline(img, 10, 15, 22, steel[4])
    hline(img, 9, 15, 23, steel[0])
    put(img, 9, 22, steel[5])

    # Near (foreground) handle bar (y=18..20, x=33..45) - leaves y=17 clear below spout!
    hline(img, 33, 39, 18, steel[0])
    hline(img, 33, 39, 19, steel[4])
    hline(img, 33, 39, 20, steel[0])
    # Wooden grip on near handle (x=40..45)
    hline(img, 40, 44, 18, wood[0])
    hline(img, 40, 44, 19, wood[5])
    put(img, 43, 19, wood[4])
    put(img, 44, 19, wood[3])
    put(img, 45, 19, wood[0])
    hline(img, 40, 44, 20, wood[0])

    # Near forged V-brace support leg (x=28..35, y=21..28)
    for step, y in enumerate(range(24, 29)):
        lx = 28 + step // 2
        put(img, lx, y, steel[0])
        put(img, lx + 1, y, steel[4] if y < 28 else steel[0])
        put(img, lx + 2, y, steel[0])
    for step, y in enumerate(range(21, 29)):
        rx = 34 - (step * 3) // 7
        put(img, rx - 1, y, steel[0])
        put(img, rx, y, steel[3] if y < 28 else steel[0])
        put(img, rx + 1, y, steel[0])
    hline(img, 30, 32, 28, steel[0])
    put(img, 31, 27, steel[3])

    return img


def draw_iron_laundry_hamper() -> Image.Image:
    """32x32: A flared hamper of woven iron strips holds a mound of ochre
    work clothes, with one broad sleeve folded over the bright front rim.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    ochre = PAL["yellow"]
    orange = PAL["orange"]
    wood = PAL["wood"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under curved base of hamper
    fill_ellipse(img, 15.5, 28.3, 10.2, 2.0, pave[0])
    fill_ellipse(img, 15.5, 28.0, 8.2, 1.4, ink[0])

    # 2. Back arc of iron rim & side loop handles (y=8..13)
    # Forged side ear-handles at left (x=1..3) and right (x=28..30)
    fill_rect(img, 1, 10, 3, 13, steel[0])
    put(img, 2, 11, steel[5])
    put(img, 2, 12, steel[3])
    fill_rect(img, 28, 10, 30, 13, steel[0])
    put(img, 29, 11, steel[4])
    put(img, 29, 12, steel[2])

    # Back rim ellipse arc (mostly occluded in center by mound of clothes)
    for x in range(3, 29):
        u = (x - 15.5) / 12.5
        if abs(u) <= 1.0:
            yb = int(round(11.3 - 3.3 * math.sqrt(max(0.0, 1.0 - u * u))))
            put(img, x, yb, steel[0])
            put(img, x, yb + 1, steel[4] if x < 16 else steel[3])
            put(img, x, yb + 2, steel[2])

    # 3. Mound of ochre work clothes piled inside the hamper opening (x=5..26, y=2..14)
    def mound_top(x: int) -> int:
        # Three distinct folded/bunched garments forming an organic mound silhouette
        if x < 5 or x > 26:
            return 99
        h1 = 3.2 + 0.16 * ((x - 12.0) ** 2)   # left-center sunlit work shirt peak
        h2 = 3.6 + 0.18 * ((x - 19.5) ** 2)   # right folded jacket peak
        h3 = 6.5 + 0.25 * ((x - 7.5) ** 2)    # tucked left garment shoulder
        h4 = 6.8 + 0.28 * ((x - 23.8) ** 2)   # tucked right cloth fold
        return int(round(min(h1, h2, h3, h4)))

    for x in range(5, 27):
        yt = mound_top(x)
        yb = 14
        for y in range(yt, yb + 1):
            if y == yt or x == 5 or x == 26:
                put(img, x, y, ochre[0])
                continue
            # Ensure lateral outline when neighboring column starts lower
            if y < mound_top(x - 1) or y < mound_top(x + 1):
                put(img, x, y, ochre[0])
                continue

            # Layered garment lighting from top-left
            if x <= 15:
                if y <= yt + 2:
                    col = ochre[4]
                elif y <= 8:
                    col = ochre[3]
                else:
                    col = ochre[2]
            elif x <= 21:
                if y <= yt + 1 and x <= 19:
                    col = ochre[4]
                elif y <= 9:
                    col = ochre[3]
                else:
                    col = ochre[2]
            else:
                col = ochre[2] if y <= 8 else ochre[1]
            put(img, x, y, col)

    # Crisp textile fold creases & highlights in the mound so it reads as stacked clothes
    put(img, 11, 4, ochre[5])
    put(img, 12, 4, ochre[5])
    put(img, 18, 5, ochre[4])
    # Diagonal valley crease separating left bunched shirt from right folded jacket
    for cx, cy in ((15, 5), (16, 6), (16, 7), (17, 8), (18, 9)):
        put(img, cx, cy, ochre[1])
    for cx, cy in ((17, 6), (17, 7), (18, 8)):
        put(img, cx, cy, ochre[4])
    # Folded collar/lapel detail on left & right piled clothes
    hline(img, 8, 12, 8, ochre[1])
    hline(img, 8, 11, 9, ochre[3])
    hline(img, 19, 23, 8, orange[2])
    hline(img, 19, 22, 9, ochre[3])
    hline(img, 20, 24, 11, ochre[1])

    # 4. Flared hamper body of woven iron strips (y=12..28)
    def body_bounds(y: int) -> tuple[int, int]:
        # Flares outward by 3.5px per side from narrow base (x=7..24) to wide rim (x=4..27)
        t = (y - 12) / 15.0  # 0 at top -> 1 at bottom
        xl = int(round(4.0 + 3.2 * t))
        xr = int(round(27.0 - 3.2 * t))
        return xl, xr

    def front_curve(x: int, half_w: float) -> int:
        if half_w <= 0:
            return 0
        u = max(-1.0, min(1.0, (x - 15.5) / half_w))
        return int(round(1.6 * (1.0 - u * u)))

    # Fill dark basket interior backing & subtle ochre glimpses through upper weave gaps
    for y in range(13, 28):
        xl, xr = body_bounds(y)
        hw = (xr - xl) / 2.0
        for x in range(xl, xr + 1):
            yb_local = 26 + front_curve(x, hw)
            if y <= yb_local:
                if x == xl or x == xr or y == yb_local:
                    put(img, x, y, steel[0])
                else:
                    # Tiny warm ochre cloth hint behind upper weave slots
                    bg = ochre[0] if (y < 19 and (x + y) % 3 == 0) else kuro[0]
                    put(img, x, y, bg)

    # Woven iron strips: 7 flared vertical ribs interlacing over/under 3 curved horizontal bands
    u_ribs = [-0.80, -0.54, -0.27, 0.0, 0.27, 0.54, 0.80]
    h_bases = [16, 19, 22]

    for y in range(14, 28):
        xl, xr = body_bounds(y)
        hw = (xr - xl) / 2.0
        for x in range(xl + 1, xr):
            yb_local = 26 + front_curve(x, hw)
            if y >= yb_local:
                continue
            c_off = front_curve(x, hw)

            # Bottom forged rolled base ring (just above bottom outline)
            if y in (yb_local - 2, yb_local - 1):
                u = (x - 15.5) / max(1.0, hw)
                if y == yb_local - 2:
                    col = steel[4] if u < -0.1 else (steel[3] if u < 0.35 else steel[2])
                else:
                    col = steel[2] if u < 0.1 else steel[1]
                put(img, x, y, col)
                continue

            # Check membership in horizontal iron band (2px tall each, 1px gap between bands)
            h_idx = -1
            h_sub = 0
            for idx, hb in enumerate(h_bases):
                hy = hb + c_off
                if y == hy or y == hy + 1:
                    h_idx = idx
                    h_sub = y - hy
                    break

            # Check membership in flared vertical iron strip (2px wide each)
            v_idx = -1
            v_sub = 0
            for idx, ur in enumerate(u_ribs):
                vx = int(round(15.5 + ur * hw))
                if x == vx or x == vx + 1:
                    v_idx = idx
                    v_sub = x - vx
                    break

            u = (x - 15.5) / max(1.0, hw)
            # Base lighting level across curved hamper front (top-left light)
            if u < -0.68:
                lit = 3
            elif u < -0.12:
                lit = 4
            elif u < 0.32:
                lit = 3
            elif u < 0.68:
                lit = 2
            else:
                lit = 1

            if h_idx != -1 and v_idx != -1:
                # Over-under basketweave intersection
                horiz_over = ((h_idx + v_idx) % 2 == 0)
                if horiz_over:
                    idx_c = min(5, lit + (1 if h_sub == 0 else 0))
                else:
                    idx_c = min(5, lit + (1 if v_sub == 0 else 0))
                put(img, x, y, steel[idx_c])
            elif h_idx != -1:
                # Horizontal strip passing under/between vertical ribs (recessed by 1 shade)
                idx_c = max(1, lit - (0 if h_sub == 0 else 1))
                put(img, x, y, steel[idx_c])
            elif v_idx != -1:
                # Vertical strip passing under/between horizontal bands (recessed by 1 shade)
                idx_c = max(1, lit - (0 if v_sub == 0 else 1))
                put(img, x, y, steel[idx_c])

    # 5. Bright front iron rim curving across the front of the hamper (x=3..28, y=11..16)
    for x in range(3, 29):
        u = (x - 15.5) / 12.5
        yf = int(round(11.5 + 3.2 * math.sqrt(max(0.0, 1.0 - u * u))))
        put(img, x, yf - 1, steel[0])  # crisp inner rim outline against ochre clothes
        # Bright metallic top-front highlight ("bright front rim")
        if x < 20:
            c_top = steel[6] if 5 <= x <= 18 else steel[5]
            c_low = steel[5] if 5 <= x <= 17 else steel[4]
        elif x < 26:
            c_top = steel[5]
            c_low = steel[3]
        else:
            c_top = steel[4]
            c_low = steel[2]
        put(img, x, yf, c_top)
        put(img, x, yf + 1, c_low)
        put(img, x, yf + 2, steel[0])  # crisp underside lip of rolled rim

    # 6. Drop shadow cast by the broad sleeve onto the bright front rim & woven iron front
    for y in range(14, 23):
        sx = 18 if y < 17 else 19
        if img.getpixel((sx, y))[3] == 255:
            put(img, sx, y, steel[1] if y < 17 else steel[0])
    for sx in range(11, 19):
        if img.getpixel((sx, 23))[3] == 255:
            put(img, sx, 23, steel[0])

    # 7. One broad ochre sleeve folded over the bright front rim (x=9..18, y=11..22)
    # Shoulder/upper arm emerging from mound (y=11..13, x=9..17)
    for y in range(11, 14):
        xl, xr = 9, 17
        put(img, xl, y, ochre[0])
        put(img, xr, y, ochre[0])
        for x in range(xl + 1, xr):
            if y == 13:
                # Top bend approaching rim catches bright top-left light
                col = ochre[5] if x <= 13 else ochre[4]
            else:
                col = ochre[4] if x <= 13 else (ochre[3] if x <= 15 else ochre[2])
            put(img, x, y, col)

    # Folded bend draping directly OVER the bright front rim (y=14..15, x=9..17)
    for y in (14, 15):
        xl, xr = 9, 17
        put(img, xl, y, ochre[0])
        put(img, xr, y, ochre[0])
        for x in range(xl + 1, xr):
            if y == 14:
                col = ochre[5] if x in (11, 12) else (ochre[4] if x <= 15 else ochre[3])
            else:
                col = ochre[4] if x <= 12 else (ochre[3] if x <= 15 else ochre[2])
            put(img, x, y, col)

    # Hanging broad forearm & heavy turned work cuff (y=16..22, angling 1px to x=10..18)
    for y in range(16, 23):
        xl = 9 if y == 16 else 10
        xr = 17 if y == 16 else 18
        if y == 22:
            hline(img, xl, xr, y, ochre[0])
            # Subtle dark hollow cuff mouth hint
            put(img, 13, 22, wood[0])
            put(img, 14, 22, wood[0])
            put(img, 15, 22, wood[0])
            continue
        put(img, xl, y, ochre[0])
        put(img, xr, y, ochre[0])
        for x in range(xl + 1, xr):
            if y == 19:
                # Stitched cuff seam dividing sleeve from broad turned cuff
                col = ochre[1] if x < 16 else ochre[0]
            elif y in (20, 21):
                # Plump broad cuff band
                if x in (11, 12):
                    col = ochre[4]
                elif x in (13, 14, 15):
                    col = ochre[3]
                elif x == 16 and y == 20:
                    col = wood[0]  # dark work-shirt cuff button
                else:
                    col = ochre[2] if y == 20 else ochre[1]
            else:
                # Hanging sleeve forearm with diagonal fold crease
                if x == xl + 1:
                    col = ochre[4]
                elif (x + y) == 31:
                    col = ochre[2]  # soft cloth fold valley
                elif x <= 14:
                    col = ochre[3]
                elif x == 15:
                    col = ochre[2]
                else:
                    col = ochre[1]
            put(img, x, y, col)

    return img


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Verify ImageDraw is importable and unused anti-aliasing is avoided
    _ = ImageDraw

    sprites = [
        ("fa-iron-apron-bench", (48, 32), draw_iron_apron_bench()),
        ("fa-copper-laundry-funnel-cart", (48, 32), draw_copper_laundry_funnel_cart()),
        ("fa-iron-laundry-hamper", (32, 32), draw_iron_laundry_hamper()),
    ]

    for sprite_id, size, image in sprites:
        validate_sprite(image, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        image.save(out_path, format="PNG")


if __name__ == "__main__":
    main()