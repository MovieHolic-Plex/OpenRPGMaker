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


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            put(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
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
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_pirate_sash_quilt_frame() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    teak = PAL["floorwood"]
    cream = PAL["cream"]
    white = PAL["white"]
    maple = PAL["maple"]
    red = PAL["red"]
    navy = PAL["navy"]
    blue = PAL["blue"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow on floor
    hline(img, 3, 10, 29, asphalt[0])
    hline(img, 4, 9, 30, asphalt[0])
    hline(img, 4, 9, 29, ink[0])

    hline(img, 37, 44, 29, asphalt[0])
    hline(img, 38, 43, 30, asphalt[0])
    hline(img, 38, 43, 29, ink[0])

    hline(img, 11, 36, 29, asphalt[0])
    hline(img, 19, 30, 28, asphalt[0])
    hline(img, 20, 29, 30, asphalt[0])
    hline(img, 21, 28, 29, ink[0])

    # 2. Trestle under-structure (back legs, braces, stretcher, front legs)
    # Back inner trestle posts
    rect(img, 9, 19, 11, 25, wood[1])
    vline(img, 9, 19, 25, wood[0])
    vline(img, 11, 19, 25, wood[0])
    hline(img, 9, 11, 25, wood[0])
    vline(img, 10, 19, 24, teak[1])

    rect(img, 36, 19, 38, 25, wood[1])
    vline(img, 36, 19, 25, wood[0])
    vline(img, 38, 19, 25, wood[0])
    hline(img, 36, 38, 25, wood[0])

    # Diagonal corner braces
    for i in range(4):
        put(img, 9 + i, 22 - i, teak[1])
        put(img, 9 + i, 23 - i, wood[0])
        put(img, 38 - i, 22 - i, wood[1])
        put(img, 38 - i, 23 - i, wood[0])

    # Lower horizontal stretcher rail
    hline(img, 8, 39, 23, teak[3])
    hline(img, 8, 39, 24, teak[2])
    hline(img, 8, 39, 25, wood[0])
    # Cast shadow on stretcher under spilling sash
    hline(img, 19, 30, 23, wood[1])
    hline(img, 19, 30, 24, wood[0])

    # Left front trestle leg & splayed foot
    rect(img, 5, 19, 8, 28, teak[3])
    vline(img, 5, 19, 26, wood[0])
    vline(img, 6, 19, 27, teak[4])
    vline(img, 7, 19, 27, teak[2])
    vline(img, 8, 19, 26, wood[0])
    rect(img, 4, 27, 9, 28, teak[2])
    hline(img, 4, 7, 27, teak[4])
    put(img, 8, 27, teak[3])
    vline(img, 4, 27, 29, wood[0])
    vline(img, 9, 27, 29, wood[0])
    hline(img, 4, 9, 29, wood[0])
    put(img, 6, 24, yellow[3])

    # Right front trestle leg & splayed foot
    rect(img, 39, 19, 42, 28, teak[2])
    vline(img, 39, 19, 26, wood[0])
    vline(img, 40, 19, 27, teak[3])
    vline(img, 41, 19, 27, teak[1])
    vline(img, 42, 19, 26, wood[0])
    rect(img, 38, 27, 43, 28, teak[1])
    hline(img, 39, 41, 27, teak[3])
    put(img, 42, 27, teak[2])
    vline(img, 38, 27, 29, wood[0])
    vline(img, 43, 27, 29, wood[0])
    hline(img, 38, 43, 29, wood[0])
    put(img, 40, 24, yellow[2])

    # 3. Back teak roller rail & end knobs
    hline(img, 4, 43, 2, wood[0])
    hline(img, 5, 29, 3, teak[4])
    hline(img, 30, 42, 3, teak[3])
    hline(img, 7, 40, 4, teak[2])
    # Back roller handles
    rect(img, 2, 3, 3, 5, wood[0])
    put(img, 2, 4, teak[4])
    put(img, 3, 4, yellow[3])
    rect(img, 44, 3, 45, 5, wood[0])
    put(img, 44, 4, yellow[2])
    put(img, 45, 4, teak[2])

    # 4. Inner stretched quilt backing (x=8..39, y=5..12)
    for y in range(5, 13):
        for x in range(8, 40):
            if y == 5:
                c = cream[2]
            elif y <= 7:
                c = cream[5] if x < 24 else cream[4]
                if (x + y) % 5 == 0 and x < 20:
                    c = cream[6]
            elif y <= 10:
                c = cream[4] if (x + y) % 4 != 0 else cream[3]
                if (x - y) % 6 == 0 and x < 26:
                    c = cream[5]
            else:
                c = cream[3] if (x + y) % 4 != 0 else cream[2]
            put(img, x, y, c)

    # Secondary crimson sash band woven beneath indigo sash (back-right to mid-left)
    for y in range(5, 12):
        cx = 36 - int((y - 5) * 3.2)
        for dx in range(-3, 3):
            px = cx + dx
            if 8 <= px <= 39:
                if dx in (-3, 2):
                    c = maple[1]
                elif dx == -2:
                    c = red[4] if y > 5 else maple[3]
                elif dx in (-1, 0):
                    c = red[3] if y > 5 else maple[2]
                else:
                    c = maple[2]
                put(img, px, y, c)

    # Secondary indigo sash band on front-right of quilt
    for y in range(8, 13):
        x_start = 29 + (y - 8)
        for dx in range(0, 8):
            px = x_start + dx
            if 8 <= px <= 39:
                if dx in (0, 7):
                    c = navy[0]
                elif dx == 1:
                    c = blue[4]
                elif dx in (2, 3, 4):
                    c = blue[2] if (px + y) % 3 != 0 else navy[3]
                else:
                    c = navy[2]
                put(img, px, y, c)

    # Hero Broad Indigo Sash crossing diagonally from front-left to back-right
    for y in range(5, 13):
        x1 = 10 + int(round((12 - y) * 2.4))
        for dx in range(0, 9):
            px = x1 + dx
            if 8 <= px <= 39:
                if dx in (0, 8):
                    c = navy[0]
                elif dx == 1:
                    c = yellow[4] if y > 5 else yellow[3]
                elif dx in (2, 3):
                    c = blue[4] if y > 5 else blue[3]
                elif dx in (4, 5):
                    c = blue[3] if y % 2 == 0 else navy[3]
                elif dx == 6:
                    c = navy[2]
                else:
                    c = yellow[2]
                put(img, px, y, c)
                if dx == 8 and px + 1 <= 39 and y > 5:
                    put(img, px + 1, y, cream[1])

    # Hero Broad Crimson Sash crossing diagonally from back-left over indigo to front rail
    for y in range(5, 13):
        x1 = 12 + int(round((y - 5) * 9.0 / 7.0))
        for dx in range(0, 9):
            px = x1 + dx
            if 8 <= px <= 39:
                if dx in (0, 8):
                    c = maple[0]
                elif dx == 1:
                    c = red[5] if (y > 5 and y % 2 == 1) else red[4]
                elif dx in (2, 3):
                    c = red[4] if y == 7 else red[3]
                elif dx == 4:
                    c = yellow[4] if y % 2 == 0 else maple[3]
                elif dx in (5, 6):
                    c = red[3] if dx == 5 else maple[2]
                else:
                    c = maple[1]
                put(img, px, y, c)
        # Drop shadow where crimson sash crosses over indigo sash & quilt
        if x1 + 9 <= 39 and y > 5:
            under = img.getpixel((x1 + 9, y))
            if under in (blue[4], blue[3], navy[3], navy[2], yellow[4], yellow[2]):
                put(img, x1 + 9, y, navy[0])
            else:
                put(img, x1 + 9, y, cream[1])

    # Side lacing stitches tying quilt edges to side bars
    for y in (6, 8, 10, 12):
        put(img, 8, y, white[5])
        put(img, 39, y, white[4])
    # Small gold quilting needle/pins glinting on left quilt area
    put(img, 11, 7, yellow[5])
    put(img, 12, 8, yellow[3])

    # 5. Left and Right Teak Side Rails (x=4..7 and x=40..43)
    # Left side rail
    vline(img, 4, 2, 18, wood[0])
    vline(img, 5, 3, 14, teak[5])
    vline(img, 6, 3, 14, teak[3])
    put(img, 6, 6, teak[4])
    put(img, 6, 10, teak[2])
    vline(img, 7, 4, 13, wood[0])

    # Right side rail
    vline(img, 40, 4, 13, wood[0])
    vline(img, 41, 3, 14, teak[3])
    vline(img, 42, 3, 14, teak[2])
    put(img, 41, 7, teak[4])
    put(img, 42, 11, teak[1])
    vline(img, 43, 2, 18, wood[0])

    # 6. Front Teak Rail (top plane y=13..14, front face y=15..18) + Roller Ratchet Knobs
    hline(img, 7, 40, 13, wood[1])
    hline(img, 5, 7, 13, teak[4])
    hline(img, 40, 42, 13, teak[3])
    hline(img, 5, 19, 14, teak[5])
    hline(img, 20, 35, 14, teak[4])
    hline(img, 36, 42, 14, teak[3])

    # Front rail vertical face
    hline(img, 5, 21, 15, teak[3])
    hline(img, 22, 42, 15, teak[2])
    hline(img, 5, 42, 16, teak[2])
    hline(img, 8, 16, 16, teak[3])
    hline(img, 33, 40, 16, teak[1])
    hline(img, 5, 42, 17, teak[1])
    hline(img, 10, 18, 17, teak[2])
    hline(img, 4, 43, 18, wood[0])

    # Side rail lap-joint end-grain details & brass corner bolts on front rail corners
    vline(img, 7, 15, 17, wood[1])
    vline(img, 40, 15, 17, wood[0])
    put(img, 5, 16, yellow[4])
    put(img, 6, 16, yellow[2])
    put(img, 41, 16, yellow[3])
    put(img, 42, 16, yellow[1])

    # Front roller ratchet gears & turned teak handles (x=1..3 and x=44..46)
    rect(img, 1, 14, 3, 17, wood[0])
    vline(img, 3, 15, 16, yellow[4])
    put(img, 2, 15, teak[4])
    put(img, 2, 16, teak[2])

    rect(img, 44, 14, 46, 17, wood[0])
    vline(img, 44, 15, 16, yellow[3])
    put(img, 45, 15, teak[3])
    put(img, 45, 16, teak[1])

    # 7. Forked Crimson Sash End Spilling OVER the Front Teak Rail (x=20..30, y=13..28)
    # Cast shadow on front teak rail to the right of the draping sash
    vline(img, 30, 13, 14, teak[2])
    vline(img, 30, 15, 17, wood[0])

    # Crest curving over top of front teak rail (y=13..14, x=21..29)
    for y in (13, 14):
        put(img, 21, y, maple[0])
        put(img, 22, y, red[5])
        put(img, 23, y, red[5] if y == 14 else red[4])
        put(img, 24, y, red[4])
        put(img, 25, y, maple[3])
        put(img, 26, y, red[4] if y == 14 else red[3])
        put(img, 27, y, red[3])
        put(img, 28, y, maple[2])
        put(img, 29, y, maple[0])

    # Vertical drape cascading down front face of rail & below (y=15..22, x=20..29)
    for y in range(15, 23):
        put(img, 20, y, maple[0])
        put(img, 29, y, maple[0])
        if y in (20, 21):
            # Woven gold pirate brocade trim stripe above the swallowtail fork
            put(img, 21, y, yellow[4] if y == 20 else yellow[3])
            put(img, 22, y, yellow[5] if y == 20 else yellow[4])
            put(img, 23, y, yellow[4] if y == 20 else yellow[3])
            put(img, 24, y, yellow[2] if y == 20 else yellow[1])
            put(img, 25, y, yellow[1])
            put(img, 26, y, yellow[3] if y == 20 else yellow[2])
            put(img, 27, y, yellow[4] if y == 20 else yellow[3])
            put(img, 28, y, yellow[2] if y == 20 else yellow[1])
        else:
            put(img, 21, y, red[4] if y < 18 else red[3])
            put(img, 22, y, red[5] if y < 17 else red[4])
            put(img, 23, y, red[4] if y < 19 else red[3])
            put(img, 24, y, maple[2])
            put(img, 25, y, maple[1])
            put(img, 26, y, red[3])
            put(img, 27, y, red[3] if y < 18 else maple[3])
            put(img, 28, y, maple[1])

    # Swallowtail / V-Forked Sash Tails (y=23..28)
    # Left fork tail
    left_fork = {
        23: (20, 24, [maple[0], red[4], red[3], maple[2], maple[0]]),
        24: (20, 24, [maple[0], red[4], red[3], maple[2], maple[0]]),
        25: (20, 23, [maple[0], red[3], maple[3], maple[0]]),
        26: (20, 23, [maple[0], red[3], maple[2], maple[0]]),
        27: (20, 22, [maple[0], red[3], maple[0]]),
        28: (21, 21, [maple[0]]),
    }
    for y, (x_start, x_end, cols) in left_fork.items():
        for i, px in enumerate(range(x_start, x_end + 1)):
            put(img, px, y, cols[i])

    # Right fork tail
    right_fork = {
        23: (25, 29, [maple[0], maple[2], red[3], maple[1], maple[0]]),
        24: (25, 29, [maple[0], maple[2], red[3], maple[1], maple[0]]),
        25: (26, 29, [maple[0], red[3], maple[2], maple[0]]),
        26: (26, 29, [maple[0], maple[3], maple[1], maple[0]]),
        27: (27, 29, [maple[0], maple[3], maple[0]]),
        28: (28, 28, [maple[0]]),
    }
    for y, (x_start, x_end, cols) in right_fork.items():
        for i, px in enumerate(range(x_start, x_end + 1)):
            put(img, px, y, cols[i])

    return img


def draw_brass_sawfish_statue() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    midori = PAL["midori"]
    teal = PAL["teal"]
    straw = PAL["straw"]
    yellow = PAL["yellow"]
    stone = PAL["stone"]
    pave = PAL["pavement"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Opaque contact shadow around plinth base
    hline(img, 12, 46, 29, asphalt[0])
    hline(img, 13, 45, 30, asphalt[0])
    hline(img, 14, 44, 29, ink[0])
    put(img, 11, 28, asphalt[0])
    put(img, 46, 28, asphalt[0])

    # 2. Rectangular Carved Stone Plinth (x=12..45, y=15..28)
    # Top plane (x=13..44, y=15..19)
    hline(img, 14, 43, 15, stone[0])
    for y in range(16, 19):
        put(img, 13, y, stone[0])
        put(img, 14, y, stone[5])
        for x in range(15, 43):
            if y == 16:
                c = stone[5] if x < 29 else stone[4]
            else:
                c = stone[4] if x < 31 else stone[3]
                if (x + y) % 7 == 0 and x < 28:
                    c = stone[5]
                elif (x * 3 + y) % 8 == 0 and x > 32:
                    c = pave[3]
            put(img, x, y, c)
        put(img, 43, y, pave[2])
        put(img, 44, y, stone[0])
    # Front lip of plinth top plane
    put(img, 13, 19, stone[0])
    hline(img, 14, 32, 19, stone[5])
    hline(img, 33, 43, 19, stone[4])
    put(img, 44, 19, stone[0])

    # Upper cornice molding (y=20)
    put(img, 12, 20, stone[0])
    hline(img, 13, 30, 20, stone[3])
    hline(img, 31, 44, 20, pave[3])
    put(img, 45, 20, stone[0])

    # Recessed front face of plinth (x=13..44, y=21..25)
    for y in range(21, 26):
        put(img, 13, y, stone[0])
        put(img, 44, y, stone[0])
        if y == 21:
            hline(img, 14, 43, y, pave[1])
        else:
            put(img, 14, y, stone[3])
            for x in range(15, 43):
                c = pave[2] if x < 37 else pave[1]
                if y == 25:
                    c = pave[1]
                put(img, x, y, c)
            put(img, 43, y, pave[1])

    # Polished brass plaque on front face (x=25..34, y=22..24)
    hline(img, 25, 32, 22, yellow[4])
    hline(img, 33, 34, 22, yellow[3])
    hline(img, 25, 34, 23, yellow[3])
    for px in (27, 29, 31, 33):
        put(img, px, 23, yellow[1])
    hline(img, 25, 34, 24, yellow[0])

    # Stepped plinth base molding (x=12..45, y=26..28)
    put(img, 12, 26, stone[0])
    hline(img, 13, 33, 26, stone[4])
    hline(img, 34, 44, 26, stone[3])
    put(img, 45, 26, stone[0])

    put(img, 12, 27, stone[0])
    hline(img, 13, 30, 27, pave[2])
    hline(img, 31, 44, 27, pave[1])
    put(img, 45, 27, stone[0])

    hline(img, 12, 45, 28, stone[0])

    # Cast shadows of sawfish & projecting saw bill on plinth top & front-left corner
    hline(img, 19, 38, 17, pave[2])
    hline(img, 20, 37, 18, pave[1])
    # Diagonal shadow of saw bill across front-left plinth corner
    hline(img, 13, 17, 18, pave[1])
    hline(img, 13, 16, 19, pave[1])
    hline(img, 12, 15, 20, pave[1])
    put(img, 13, 21, stone[0])

    # 3. Bronze Pedestal Struts mounting sawfish onto plinth
    for mx in (21, 33):
        vline(img, mx, 14, 17, midori[0])
        vline(img, mx + 1, 14, 16, midori[3])
        vline(img, mx + 2, 14, 16, midori[1])
        vline(img, mx + 3, 14, 17, midori[0])
        put(img, mx + 1, 17, yellow[3])
        put(img, mx + 2, 17, yellow[2])
        hline(img, mx, mx + 3, 18, midori[0])

    # 4. Green Bronze Sawfish Statue
    # A. Far-side broad flat pectoral fin (x=14..24, y=5..10)
    far_fin = {
        5: (17, 20, [midori[0], midori[0], midori[0], midori[0]]),
        6: (15, 22, [midori[0], midori[6], straw[4], midori[5], midori[5], midori[4], midori[0], midori[0]]),
        7: (14, 23, [midori[0], midori[6], midori[5], teal[4], midori[5], midori[4], midori[3], midori[2], midori[0], midori[0]]),
        8: (14, 24, [midori[0], midori[5], teal[4], midori[5], midori[4], midori[4], midori[3], midori[2], midori[2], midori[1], midori[0]]),
        9: (15, 24, [midori[0], midori[4], midori[4], midori[3], midori[3], midori[3], midori[2], midori[2], midori[1], midori[0]]),
    }
    for y, (x1, x2, cols) in far_fin.items():
        for i, px in enumerate(range(x1, x2 + 1)):
            put(img, px, y, cols[i])

    # B. First & Second Dorsal Fins + Sweeping Caudal Tail Fin
    # 1st Dorsal Fin (x=26..31, y=3..8)
    dorsal1 = {
        3: (29, 30, [midori[0], midori[0]]),
        4: (28, 31, [midori[0], straw[4], midori[4], midori[0]]),
        5: (27, 31, [midori[0], midori[6], midori[4], midori[2], midori[0]]),
        6: (27, 31, [midori[0], midori[5], teal[3], midori[2], midori[0]]),
        7: (26, 31, [midori[0], midori[5], midori[4], midori[3], midori[1], midori[0]]),
        8: (26, 31, [midori[0], midori[4], midori[4], midori[3], midori[2], midori[0]]),
    }
    for y, (x1, x2, cols) in dorsal1.items():
        for i, px in enumerate(range(x1, x2 + 1)):
            put(img, px, y, cols[i])

    # 2nd Dorsal Fin (x=35..38, y=4..8)
    dorsal2 = {
        4: (37, 38, [midori[0], midori[0]]),
        5: (36, 38, [midori[0], midori[6], midori[0]]),
        6: (36, 38, [midori[0], midori[4], midori[0]]),
        7: (35, 38, [midori[0], midori[5], midori[2], midori[0]]),
    }
    for y, (x1, x2, cols) in dorsal2.items():
        for i, px in enumerate(range(x1, x2 + 1)):
            put(img, px, y, cols[i])

    # Caudal Tail Fin (x=40..46, y=2..12)
    caudal = {
        2: (44, 45, [midori[0], midori[0]]),
        3: (43, 46, [midori[0], straw[4], midori[5], midori[0]]),
        4: (42, 45, [midori[0], midori[6], midori[4], midori[0]]),
        5: (41, 45, [midori[0], midori[5], midori[3], midori[2], midori[0]]),
        6: (41, 44, [midori[0], midori[5], midori[3], midori[0]]),
        7: (40, 43, [midori[0], midori[4], midori[2], midori[0]]),
        8: (40, 43, [midori[4], midori[3], midori[1], midori[0]]),
        9: (40, 44, [midori[3], midori[2], midori[2], midori[1], midori[0]]),
        10: (41, 44, [midori[2], midori[2], midori[1], midori[0]]),
        11: (41, 44, [midori[0], midori[2], midori[1], midori[0]]),
        12: (42, 44, [midori[0], midori[0], midori[0]]),
    }
    for y, (x1, x2, cols) in caudal.items():
        for i, px in enumerate(range(x1, x2 + 1)):
            put(img, px, y, cols[i])

    # C. Sawfish Head, Flattened-Top Muscular Torso & Tail Stock (x=15..41)
    for x in range(15, 42):
        if x <= 21:
            yt, yb = 10, 15
        elif x <= 32:
            yt, yb = 8, 15
        elif x <= 35:
            yt, yb = 8, 14
        elif x <= 38:
            yt, yb = 8, 12
        else:
            yt, yb = 7, 11

        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                # Preserve dorsal openings so dorsal fins flow into the back
                if y == yt and (26 <= x <= 30 or 35 <= x <= 37 or x >= 40):
                    c = midori[5]
                else:
                    c = midori[0]
            elif y == yt + 1:
                c = midori[6] if x < 30 else midori[5]
                if x in (23, 25, 32):
                    c = straw[4]
            elif y == yt + 2:
                c = midori[5] if x < 28 else teal[3]
            elif y == yt + 3:
                c = teal[3] if x < 30 else midori[3]
            elif y == yb - 1:
                c = midori[1]
            else:
                c = midori[2]
            put(img, x, y, c)

    # Head details: golden-bronze spiracle/eye & gill slits
    put(img, 15, 10, midori[0])
    put(img, 15, 15, midori[0])
    put(img, 17, 11, midori[0])
    put(img, 17, 12, yellow[4])
    put(img, 18, 12, yellow[2])
    for gx in (20, 21, 22):
        put(img, gx, 13, midori[0])
        put(img, gx, 14, teal[1])

    # Small flat pelvic fin near rear mount (x=32..36, y=13..16)
    hline(img, 32, 35, 13, midori[4])
    hline(img, 33, 36, 14, midori[3])
    put(img, 36, 14, midori[0])
    hline(img, 33, 35, 15, midori[1])
    put(img, 36, 15, midori[0])
    hline(img, 33, 35, 16, midori[0])

    # D. Near-side Broad Flat Pectoral Fin (x=19..31, y=13..19)
    near_fin = {
        13: (20, 27, [midori[5], midori[5], midori[4], midori[4], midori[4], midori[3], midori[3], midori[2]]),
        14: (19, 29, [midori[0], straw[4], midori[6], midori[5], midori[5], teal[3], midori[4], midori[3], midori[2], midori[2], midori[0]]),
        15: (20, 30, [midori[0], straw[4], midori[6], midori[5], teal[4], midori[4], teal[3], midori[3], midori[2], midori[1], midori[0]]),
        16: (21, 30, [midori[0], midori[6], midori[5], midori[5], midori[4], midori[4], midori[3], midori[2], midori[1], midori[0]]),
        17: (22, 30, [midori[0], midori[5], midori[4], midori[4], midori[3], midori[2], midori[2], midori[1], midori[0]]),
        18: (23, 29, [midori[0], midori[1], midori[2], midori[2], midori[1], midori[1], midori[0]]),
        19: (24, 28, [midori[0], midori[0], midori[0], midori[0], midori[0]]),
    }
    for y, (x1, x2, cols) in near_fin.items():
        for i, px in enumerate(range(x1, x2 + 1)):
            put(img, px, y, cols[i])

    # E. Long Gold-Edged Saw Bill projecting over front-left plinth corner (x=1..16)
    for x in range(16, 2, -1):
        t = 16 - x
        y_mid = 13 + (t * 6) // 13
        is_tooth = x in (14, 12, 10, 8, 6, 4)

        if is_tooth:
            put(img, x, y_mid - 3, yellow[0])
            put(img, x, y_mid - 2, yellow[5])
            put(img, x, y_mid - 1, yellow[4])
            put(img, x, y_mid, midori[5] if t % 4 == 0 else teal[3])
            put(img, x, y_mid + 1, yellow[3])
            put(img, x, y_mid + 2, yellow[4])
            put(img, x, y_mid + 3, yellow[0])
        else:
            put(img, x, y_mid - 2, yellow[0] if x < 16 else midori[0])
            put(img, x, y_mid - 1, yellow[5] if t % 3 == 0 else yellow[4])
            put(img, x, y_mid, midori[4])
            put(img, x, y_mid + 1, yellow[3] if x > 6 else yellow[2])
            put(img, x, y_mid + 2, yellow[0] if x < 16 else midori[0])

    # Saw bill tip at x=1..2
    put(img, 2, 18, yellow[0])
    put(img, 2, 19, yellow[5])
    put(img, 2, 20, yellow[3])
    put(img, 2, 21, yellow[0])
    put(img, 1, 19, yellow[0])
    put(img, 1, 20, yellow[0])

    return img


def draw_sailors_stripe_bolster() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    blue = PAL["blue"]
    navy = PAL["navy"]
    cream = PAL["cream"]
    maple = PAL["maple"]
    red = PAL["red"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow on deck underneath bolster & knots
    hline(img, 2, 29, 13, asphalt[0])
    hline(img, 3, 28, 14, asphalt[0])
    hline(img, 8, 23, 14, ink[0])
    hline(img, 10, 21, 15, asphalt[0])
    hline(img, 5, 7, 13, ink[0])
    hline(img, 24, 26, 13, ink[0])

    # 2. Fat Blue-and-Cream Striped Bolster Body (x=7..24, y=1..13)
    # Virtual stripe pattern: alternating Cream and Blue bands (2-3px wide, symmetric)
    # u in 7..24: 7..8 Cream, 9..11 Blue, 12..14 Cream, 15..16 Blue, 17..19 Cream, 20..22 Blue, 23..24 Cream
    def is_blue_stripe(u: int) -> bool:
        return u in (9, 10, 11, 15, 16, 20, 21, 22)

    for x in range(7, 25):
        if x in (7, 24):
            yt, yb = 3, 11
        elif x in (8, 23):
            yt, yb = 2, 12
        else:
            yt, yb = 1, 13

        for y in range(yt, yb + 1):
            # Subtle 3D cylindrical barrel curvature: '(' on left, '|' center, ')' on right
            if 4 <= y <= 9:
                if x < 14:
                    u = x + 1
                elif x > 17:
                    u = x - 1
                else:
                    u = x
            else:
                u = x

            blue_band = is_blue_stripe(u)

            if y == yt:
                c = blue[0] if blue_band else cream[0]
            elif y == yb:
                c = navy[0] if blue_band else cream[0]
            else:
                # Top-left lit cylindrical volume shading
                right_dim = 1 if x >= 20 else 0
                if blue_band:
                    if y == 2:
                        c = blue[3]
                    elif y == 3:
                        c = blue[5] if not right_dim else blue[4]
                    elif y in (4, 5):
                        c = blue[4] if (y == 4 or not right_dim) else blue[3]
                    elif y in (6, 7):
                        c = blue[3] if y == 6 else blue[2]
                    elif y in (8, 9):
                        c = blue[2]
                    elif y == 10:
                        c = blue[1]
                    else:
                        c = navy[1]
                else:
                    if y == 2:
                        c = cream[4]
                    elif y in (3, 4):
                        c = cream[6] if (y == 3 and not right_dim) else cream[5]
                    elif y in (5, 6):
                        c = cream[5] if (y == 5 and not right_dim) else cream[4]
                    elif y in (7, 8):
                        c = cream[4] if y == 7 else cream[3]
                    elif y in (9, 10):
                        c = cream[3] if y == 9 else cream[2]
                    else:
                        c = cream[1]

            put(img, x, y, c)

    # Cinched pleat folds & knot contact shadows at both gathered ends of bolster
    for gx in (7, 8):
        put(img, gx, 5, cream[2])
        put(img, gx, 6, cream[5])
        put(img, gx, 8, cream[2])
        put(img, gx, 9, cream[1])
    for gx in (23, 24):
        put(img, gx, 5, cream[2])
        put(img, gx, 6, cream[4])
        put(img, gx, 8, cream[1])
        put(img, gx, 9, cream[1])

    # Subtle woven ticking seam highlights along middle of bolster
    for sx in (10, 13, 18, 21):
        if is_blue_stripe(sx):
            put(img, sx, 4, blue[5])
        else:
            put(img, sx, 4, cream[6])

    # 3. Broad Red Sailcloth Knots at Both Cinched Ends
    # Left Knot (x=1..7, y=2..12)
    # Cinch overlap at x=7
    put(img, 7, 4, maple[0])
    put(img, 7, 5, red[4])
    put(img, 7, 6, red[3])
    put(img, 7, 7, maple[1])
    put(img, 7, 8, red[2])
    put(img, 7, 9, maple[1])
    put(img, 7, 10, maple[0])

    # Plump tied knot bulb (x=4..6, y=3..11)
    hline(img, 4, 6, 3, maple[0])
    put(img, 4, 4, red[5])
    put(img, 5, 4, red[5])
    put(img, 6, 4, red[4])
    put(img, 4, 5, red[4])
    put(img, 5, 5, red[5])
    put(img, 6, 5, red[3])
    put(img, 4, 6, red[4])
    put(img, 5, 6, red[3])
    put(img, 6, 6, maple[2])
    # Knot twist crease at y=7
    put(img, 4, 7, red[3])
    put(img, 5, 7, maple[1])
    put(img, 6, 7, maple[1])
    # Lower knot loop
    put(img, 4, 8, red[4])
    put(img, 5, 8, red[3])
    put(img, 6, 8, red[2])
    put(img, 4, 9, red[3])
    put(img, 5, 9, red[2])
    put(img, 6, 9, maple[1])
    hline(img, 4, 6, 10, maple[1])
    hline(img, 4, 6, 11, maple[0])

    # Flared left sailcloth knot ears (x=1..3, y=2..12, notched at x=1, y=7)
    left_ears = {
        2: (2, 3, [maple[0], maple[0]]),
        3: (1, 3, [maple[0], red[5], red[4]]),
        4: (1, 3, [maple[0], red[5], red[4]]),
        5: (1, 3, [maple[0], red[4], red[3]]),
        6: (1, 3, [maple[0], red[3], maple[1]]),
        7: (2, 3, [maple[0], maple[1]]),
        8: (1, 3, [maple[0], red[4], red[3]]),
        9: (1, 3, [maple[0], red[3], red[2]]),
        10: (1, 3, [maple[0], red[2], maple[1]]),
        11: (1, 3, [maple[0], maple[1], maple[1]]),
        12: (2, 3, [maple[0], maple[0]]),
    }
    for y, (x1, x2, cols) in left_ears.items():
        for i, px in enumerate(range(x1, x2 + 1)):
            put(img, px, y, cols[i])

    # Right Knot (x=24..30, y=2..12)
    # Cinch overlap at x=24
    put(img, 24, 4, maple[0])
    put(img, 24, 5, red[3])
    put(img, 24, 6, red[3])
    put(img, 24, 7, maple[1])
    put(img, 24, 8, red[2])
    put(img, 24, 9, maple[1])
    put(img, 24, 10, maple[0])

    # Plump tied knot bulb (x=25..27, y=3..11)
    hline(img, 25, 27, 3, maple[0])
    put(img, 25, 4, red[4])
    put(img, 26, 4, red[5])
    put(img, 27, 4, red[4])
    put(img, 25, 5, red[4])
    put(img, 26, 5, red[4])
    put(img, 27, 5, red[3])
    put(img, 25, 6, maple[2])
    put(img, 26, 6, red[3])
    put(img, 27, 6, red[3])
    # Knot twist crease at y=7
    put(img, 25, 7, maple[1])
    put(img, 26, 7, maple[1])
    put(img, 27, 7, red[2])
    # Lower knot loop
    put(img, 25, 8, red[3])
    put(img, 26, 8, red[3])
    put(img, 27, 8, red[2])
    put(img, 25, 9, maple[1])
    put(img, 26, 9, red[2])
    put(img, 27, 9, maple[2])
    hline(img, 25, 27, 10, maple[1])
    hline(img, 25, 27, 11, maple[0])

    # Flared right sailcloth knot ears (x=28..30, y=2..12, notched at x=30, y=7)
    right_ears = {
        2: (28, 29, [maple[0], maple[0]]),
        3: (28, 30, [red[4], red[4], maple[0]]),
        4: (28, 30, [red[4], red[3], maple[0]]),
        5: (28, 30, [red[3], red[2], maple[0]]),
        6: (28, 30, [maple[1], red[2], maple[0]]),
        7: (28, 29, [maple[1], maple[0]]),
        8: (28, 30, [red[3], red[3], maple[0]]),
        9: (28, 30, [red[2], red[2], maple[0]]),
        10: (28, 30, [maple[1], maple[2], maple[0]]),
        11: (28, 30, [maple[1], maple[1], maple[0]]),
        12: (28, 29, [maple[0], maple[0]]),
    }
    for y, (x1, x2, cols) in right_ears.items():
        for i, px in enumerate(range(x1, x2 + 1)):
            put(img, px, y, cols[i])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pirate-sash-quilt-frame", (48, 32), draw_pirate_sash_quilt_frame()),
        ("fa-brass-sawfish-statue", (48, 32), draw_brass_sawfish_statue()),
        ("fa-sailors-stripe-bolster", (32, 16), draw_sailors_stripe_bolster()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()