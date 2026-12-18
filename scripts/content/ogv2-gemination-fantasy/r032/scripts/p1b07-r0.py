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


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x},{y})")


def draw_bookbinder_scrap_hamper():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    straw = PAL["straw"]
    maple = PAL["maple"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow on floor
    hline(img, 4, 28, 28, ink[1])
    hline(img, 6, 26, 28, ink[0])
    hline(img, 5, 28, 29, ink[1])
    hline(img, 7, 26, 29, ink[0])
    hline(img, 7, 26, 30, ink[1])

    # 2. Square wicker hamper front body (x=4..27, y=15..28)
    vline(img, 4, 15, 27, straw[0])
    vline(img, 27, 15, 27, straw[0])
    hline(img, 5, 26, 28, straw[0])

    # Braided bottom base band (y=26..27)
    for x in range(5, 27):
        twist = ((x - 5) // 2) % 2 == 0
        if x < 14:
            put(img, x, 27, straw[4] if twist else straw[3])
            put(img, x, 26, straw[2])
        elif x < 21:
            put(img, x, 27, straw[3] if twist else straw[2])
            put(img, x, 26, straw[1])
        else:
            put(img, x, 27, straw[2] if twist else straw[1])
            put(img, x, 26, straw[0])

    # Structural braided vertical corner posts (x=5 and x=26)
    for y in range(16, 26):
        put(img, 5, y, straw[4] if (y % 2 == 0) else straw[3])
        put(img, 26, y, straw[2] if (y % 2 == 0) else straw[1])

    # Woven wicker front face (x=6..25, y=16..25)
    for y in range(16, 26):
        course = (y - 16) // 2
        row_in_course = (y - 16) % 2
        for x in range(6, 26):
            phase = (x - 6 + (course % 2) * 2) % 4
            if x <= 12:
                if phase == 3:
                    col = straw[2] if row_in_course == 0 else straw[3]
                elif row_in_course == 0:
                    col = straw[5] if phase == 1 else straw[4]
                else:
                    col = straw[3]
            elif x <= 19:
                if phase == 3:
                    col = straw[1] if row_in_course == 0 else straw[2]
                elif row_in_course == 0:
                    col = straw[4] if phase == 1 else straw[3]
                else:
                    col = straw[2]
            else:
                if phase == 3:
                    col = straw[0] if row_in_course == 0 else straw[1]
                elif row_in_course == 0:
                    col = straw[2]
                else:
                    col = straw[1]
            put(img, x, y, col)

    # Under-rim shadow lip (y=15)
    hline(img, 5, 15, 15, straw[1])
    hline(img, 16, 26, 15, straw[0])

    # 3. Back rim and dark interior hamper cavity
    hline(img, 5, 26, 6, straw[0])
    put(img, 4, 7, straw[0])
    put(img, 27, 7, straw[0])
    hline(img, 5, 15, 7, straw[4])
    hline(img, 16, 26, 7, straw[3])
    fill_rect(img, 5, 8, 26, 12, straw[0])

    # 4. Broad leather scraps inside the hamper
    # Piece A: Back-left broad folded burgundy book-leather sheet
    hline(img, 9, 12, 2, maple[0])
    hline(img, 7, 8, 3, maple[0])
    hline(img, 9, 12, 3, maple[5])
    hline(img, 13, 14, 3, maple[0])

    put(img, 6, 4, maple[0])
    hline(img, 7, 9, 4, maple[5])
    hline(img, 10, 13, 4, maple[4])
    put(img, 14, 4, maple[3])
    put(img, 15, 4, maple[0])

    put(img, 6, 5, maple[0])
    hline(img, 7, 8, 5, maple[5])
    hline(img, 9, 11, 5, maple[4])
    hline(img, 12, 14, 5, maple[3])
    put(img, 15, 5, maple[2])
    put(img, 16, 5, maple[0])

    for y in range(6, 12):
        put(img, 6, y, maple[0])
        hline(img, 7, 9, y, maple[4] if y < 8 else maple[3])
        hline(img, 10, 13, y, maple[3] if y < 9 else maple[2])
        hline(img, 14, 15, y, maple[2] if y < 8 else maple[1])
        put(img, 16, y, maple[0])
    # Folded top-left leather corner detail
    hline(img, 8, 10, 5, maple[5])
    hline(img, 8, 10, 6, maple[2])

    # Piece B: Back-right broad ochre book-leather sheet with curled ear
    hline(img, 18, 21, 2, yellow[0])
    hline(img, 16, 17, 3, yellow[0])
    hline(img, 18, 21, 3, yellow[5])
    hline(img, 22, 23, 3, yellow[0])

    put(img, 15, 4, yellow[0])
    hline(img, 16, 19, 4, yellow[5])
    hline(img, 20, 22, 4, yellow[4])
    put(img, 23, 4, yellow[3])
    put(img, 24, 4, yellow[0])

    put(img, 14, 5, yellow[0])
    hline(img, 15, 18, 5, yellow[4])
    hline(img, 19, 22, 5, yellow[3])
    hline(img, 23, 24, 5, yellow[2])
    put(img, 25, 5, yellow[0])

    for y in range(6, 12):
        put(img, 14, y, yellow[0])
        hline(img, 15, 17, y, yellow[4] if y < 8 else yellow[3])
        hline(img, 18, 21, y, yellow[3] if y < 9 else yellow[2])
        hline(img, 22, 24, y, yellow[2] if y < 8 else yellow[1])
        put(img, 25, y, yellow[0])
    # Curled right flap highlight & crease
    put(img, 20, 5, yellow[5])
    put(img, 21, 5, yellow[5])
    put(img, 22, 6, yellow[5])
    hline(img, 20, 23, 7, yellow[1])

    # Piece C: Mid-left broad ochre scrap tucked forward
    hline(img, 8, 10, 7, yellow[0])
    put(img, 7, 8, yellow[0])
    hline(img, 8, 10, 8, yellow[5])
    hline(img, 11, 12, 8, yellow[0])

    put(img, 6, 9, yellow[0])
    hline(img, 7, 9, 9, yellow[4])
    hline(img, 10, 11, 9, yellow[3])
    put(img, 12, 9, yellow[2])
    put(img, 13, 9, yellow[0])

    for y in (10, 11):
        put(img, 6, y, yellow[0])
        hline(img, 7, 9, y, yellow[3])
        hline(img, 10, 12, y, yellow[2] if y == 10 else yellow[1])
        put(img, 13, y, yellow[0])

    # Piece D: Mid-right broad burgundy scrap tucked forward
    hline(img, 21, 23, 7, maple[0])
    hline(img, 19, 20, 8, maple[0])
    hline(img, 21, 23, 8, maple[4])
    put(img, 24, 8, maple[0])

    put(img, 18, 9, maple[0])
    hline(img, 19, 21, 9, maple[3])
    hline(img, 22, 24, 9, maple[2])
    put(img, 25, 9, maple[0])

    for y in (10, 11):
        put(img, 18, y, maple[0])
        hline(img, 19, 21, y, maple[2])
        hline(img, 22, 24, y, maple[1])
        put(img, 25, y, maple[0])

    # 5. Side and front braided hamper rim (in front of interior scraps)
    vline(img, 3, 8, 13, straw[0])
    vline(img, 28, 8, 13, straw[0])
    for y in range(8, 13):
        put(img, 4, y, straw[5] if (y % 2 == 0) else straw[4])
        put(img, 5, y, straw[4] if (y % 2 == 0) else straw[3])
        put(img, 26, y, straw[3] if (y % 2 == 0) else straw[2])
        put(img, 27, y, straw[2] if (y % 2 == 0) else straw[1])

    # Front braided rim bar (y=12..14)
    for x in range(4, 28):
        braid = ((x - 4) // 3) % 2 == 0
        if x < 16:
            if 5 <= x <= 26:
                put(img, x, 12, straw[5] if braid else straw[4])
            put(img, x, 13, straw[4] if braid else straw[3])
        elif x < 23:
            if 5 <= x <= 26:
                put(img, x, 12, straw[4] if braid else straw[3])
            put(img, x, 13, straw[3] if braid else straw[2])
        else:
            if 5 <= x <= 26:
                put(img, x, 12, straw[3] if braid else straw[2])
            put(img, x, 13, straw[2] if braid else straw[1])
    put(img, 4, 14, straw[0])
    put(img, 27, 14, straw[0])
    hline(img, 5, 26, 14, straw[0])

    # 6. Scalloped burgundy offcut folded over the front rim (x=11..20, y=10..21)
    # Cast shadow on front wicker first
    vline(img, 21, 15, 21, straw[0])
    for sx in (11, 14, 17, 20):
        put(img, sx, 21, straw[0])
    for sx in range(12, 21):
        put(img, sx, 22, straw[0] if sx >= 16 else straw[1])

    # Rising out of hamper cavity
    hline(img, 12, 19, 10, maple[0])
    put(img, 11, 11, maple[0])
    hline(img, 12, 15, 11, maple[3])
    hline(img, 16, 19, 11, maple[2])
    put(img, 20, 11, maple[0])

    # Folding UP and OVER the front braided rim (y=12..14)
    put(img, 11, 12, maple[0])
    hline(img, 12, 16, 12, maple[5])
    hline(img, 17, 19, 12, maple[4])
    put(img, 20, 12, maple[0])

    put(img, 11, 13, maple[0])
    hline(img, 12, 15, 13, maple[5])
    hline(img, 16, 18, 13, maple[4])
    put(img, 19, 13, maple[3])
    put(img, 20, 13, maple[0])

    put(img, 11, 14, maple[0])
    hline(img, 12, 14, 14, maple[4])
    hline(img, 15, 18, 14, maple[3])
    put(img, 19, 14, maple[2])
    put(img, 20, 14, maple[0])

    # Hanging front flap (y=15..19)
    for y in range(15, 20):
        put(img, 11, y, maple[0])
        put(img, 20, y, maple[0])
        if y == 15:
            hline(img, 12, 14, y, maple[3])
            hline(img, 15, 19, y, maple[2])
        else:
            put(img, 12, y, maple[4])
            hline(img, 13, 15, y, maple[3])
            hline(img, 16, 18, y, maple[2])
            put(img, 19, y, maple[1])

    # Three rounded scallops at bottom edge (y=20..21)
    put(img, 11, 20, maple[0])
    put(img, 12, 20, maple[4])
    put(img, 13, 20, maple[3])
    put(img, 14, 20, maple[0])
    put(img, 15, 20, maple[3])
    put(img, 16, 20, maple[2])
    put(img, 17, 20, maple[0])
    put(img, 18, 20, maple[2])
    put(img, 19, 20, maple[1])
    put(img, 20, 20, maple[0])

    hline(img, 12, 13, 21, maple[0])
    hline(img, 15, 16, 21, maple[0])
    hline(img, 18, 19, 21, maple[0])

    return img


def draw_scroll_reading_couch():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    ink = PAL["ink"]

    # 1. Floor contact shadows (opaque dark ramp shades)
    hline(img, 2, 6, 24, ink[1])
    hline(img, 3, 4, 24, ink[0])
    hline(img, 41, 45, 24, ink[1])
    hline(img, 43, 44, 24, ink[0])

    hline(img, 6, 41, 28, ink[1])
    hline(img, 2, 8, 29, ink[1])
    hline(img, 3, 5, 29, ink[0])
    hline(img, 3, 6, 30, ink[1])

    hline(img, 39, 45, 29, ink[1])
    hline(img, 42, 44, 29, ink[0])
    hline(img, 41, 44, 30, ink[1])

    # 2. Back curved walnut legs (visible higher up in 3/4 view)
    # Back-left curved leg
    back_leg_rows = [
        (19, 4, 5, wood[2]),
        (20, 3, 5, wood[2]),
        (21, 2, 5, wood[2]),
        (22, 2, 4, wood[1]),
        (23, 2, 4, wood[2]),
    ]
    for y, xl, xr, fill_c in back_leg_rows:
        for x in range(xl, xr + 1):
            put(img, x, y, wood[0] if (x == xl or x == xr) else fill_c)
    hline(img, 2, 3, 24, wood[0])

    # Back-right curved leg (mirror: x' = 47 - x)
    for y, xl, xr, _ in back_leg_rows:
        rxl, rxr = 47 - xr, 47 - xl
        for x in range(rxl, rxr + 1):
            put(img, x, y, wood[0] if (x == rxl or x == rxr) else wood[1])
    hline(img, 44, 45, 24, wood[0])

    # 3. Narrow blue upholstered seat cushion with low open foot end (x=14..43, y=10..20)
    hline(img, 14, 41, 10, blue[0])
    put(img, 42, 11, blue[0])
    hline(img, 14, 32, 11, blue[5])
    hline(img, 33, 41, 11, blue[4])

    for y in range(12, 17):
        put(img, 43, y, blue[0])
        put(img, 42, y, blue[2])
        for x in range(14, 42):
            if y <= 14 and x <= 30:
                put(img, x, y, blue[4])
            elif y <= 15 and x <= 36:
                put(img, x, y, blue[3])
            else:
                put(img, x, y, blue[3] if x <= 34 else blue[2])

    # Subtle quilted tufting dimples on seat top plane
    for tx, ty in [(23, 13), (30, 13), (37, 13), (26, 15), (34, 15)]:
        put(img, tx, ty, blue[2])
        put(img, tx + 1, ty, blue[5] if tx < 32 else blue[4])

    # Corded front welt seam (y=17)
    hline(img, 14, 31, 17, blue[5])
    hline(img, 32, 41, 17, blue[4])
    put(img, 42, 17, blue[2])
    put(img, 43, 17, blue[0])

    # Seat front vertical face (y=18..20)
    for y in range(18, 21):
        put(img, 43, y, blue[0])
        for x in range(14, 43):
            if y == 18:
                put(img, x, y, blue[3] if x <= 34 else blue[2])
            elif y == 19:
                put(img, x, y, blue[2] if x <= 31 else blue[1])
            else:
                put(img, x, y, blue[1])

    # 4. High wedge-shaped arm on the left (x=3..15, y=4..20)
    # Flat narrow top crest of the wedge (x=4..6, y=4..11)
    hline(img, 4, 7, 4, blue[0])
    for y in range(5, 12):
        put(img, 3, y, blue[0])
        hline(img, 4, 6, y, blue[5])

    # Front vertical face under left crest (x=3..6, y=12..20)
    put(img, 3, 12, blue[0])
    hline(img, 4, 6, 12, blue[4])
    for y in range(13, 21):
        put(img, 4, y, blue[0])
        put(img, 5, y, blue[4] if y <= 16 else blue[3])
        put(img, 6, y, blue[3] if y <= 17 else blue[2])

    # Sloping 3/4 diagonal ramp plane and front wedge face (x=7..15)
    for x in range(7, 16):
        dx = x - 6
        y_back = 4 + (dx * 6) // 9
        y_front = y_back + 7
        put(img, x, y_back, blue[0])
        for y in range(y_back + 1, y_front):
            put(img, x, y, blue[4] if y <= y_back + 3 else blue[3])
        put(img, x, y_front, blue[5] if x <= 11 else blue[4])
        for y in range(y_front + 1, 21):
            if y == 20 or x >= 14:
                put(img, x, y, blue[1])
            elif y <= 15 and x <= 10:
                put(img, x, y, blue[3])
            else:
                put(img, x, y, blue[2])

    # 5. Bolster cast shadow onto blue seat and wedge seam
    for y in range(11, 17):
        put(img, 19, y, blue[1])
        put(img, 20, y, blue[2])
    hline(img, 19, 20, 17, blue[3])
    hline(img, 13, 19, 19, blue[1])
    hline(img, 13, 19, 20, blue[0])

    # 6. Cylindrical cream bolster (x=12..18, y=8..19)
    # Rounded back dome & cylindrical barrel (y=8..13)
    hline(img, 14, 16, 8, cream[0])
    put(img, 13, 9, cream[0])
    put(img, 14, 9, cream[6])
    put(img, 15, 9, cream[5])
    put(img, 16, 9, cream[4])
    put(img, 17, 9, cream[0])

    for y in range(10, 14):
        put(img, 12, y, cream[0])
        put(img, 13, y, cream[5])
        put(img, 14, y, cream[6])
        put(img, 15, y, cream[5])
        put(img, 16, y, cream[4])
        put(img, 17, y, cream[2])
        put(img, 18, y, cream[0])

    # Circular front end-cap with central button gather (y=13..19)
    put(img, 13, 13, cream[4])
    hline(img, 14, 15, 13, cream[6])
    put(img, 16, 13, cream[5])
    put(img, 17, 13, cream[3])

    for y in range(14, 18):
        put(img, 12, y, cream[0])
        put(img, 18, y, cream[0])
        for x in range(13, 18):
            if x <= 14 and y <= 15:
                put(img, x, y, cream[5])
            elif x >= 16 and y >= 16:
                put(img, x, y, cream[2])
            else:
                put(img, x, y, cream[4] if x <= 15 else cream[3])

    # Gathered button rosette at center (15, 16)
    put(img, 14, 15, cream[6])
    put(img, 15, 15, cream[2])
    put(img, 14, 16, cream[3])
    put(img, 15, 16, cream[0])
    put(img, 16, 16, cream[1])
    put(img, 15, 17, cream[1])

    put(img, 13, 18, cream[0])
    put(img, 14, 18, cream[3])
    put(img, 15, 18, cream[2])
    put(img, 16, 18, cream[1])
    put(img, 17, 18, cream[0])
    hline(img, 14, 16, 19, cream[0])

    # 7. Walnut base apron frame (x=4..43, y=21..23)
    put(img, 4, 21, wood[0])
    hline(img, 5, 24, 21, wood[5])
    hline(img, 25, 37, 21, wood[4])
    hline(img, 38, 42, 21, wood[3])
    put(img, 43, 21, wood[0])

    put(img, 4, 22, wood[0])
    hline(img, 5, 18, 22, wood[4])
    hline(img, 19, 34, 22, wood[3])
    hline(img, 35, 42, 22, wood[2])
    put(img, 43, 22, wood[0])
    # Subtle carved scroll groove on walnut rail
    for gx in range(11, 37, 2):
        put(img, gx, 22, wood[2] if gx < 26 else wood[1])

    hline(img, 4, 43, 23, wood[0])

    # 8. Front curved walnut legs (saber/klismos curve flaring outward, y=23..29)
    front_left_leg = [
        (23, [(4, 0), (5, 4), (6, 4), (7, 3), (8, 2), (9, 0)]),
        (24, [(4, 0), (5, 5), (6, 4), (7, 2), (8, 0)]),
        (25, [(3, 0), (4, 5), (5, 4), (6, 2), (7, 0)]),
        (26, [(3, 0), (4, 5), (5, 3), (6, 0)]),
        (27, [(2, 0), (3, 5), (4, 3), (5, 0)]),
        (28, [(2, 0), (3, 4), (4, 2), (5, 0)]),
        (29, [(3, 0), (4, 0)]),
    ]
    for y, segs in front_left_leg:
        for x, shade in segs:
            put(img, x, y, wood[shade])

    front_right_leg = [
        (23, [(38, 0), (39, 3), (40, 3), (41, 2), (42, 1), (43, 0)]),
        (24, [(39, 0), (40, 3), (41, 2), (42, 1), (43, 0)]),
        (25, [(40, 0), (41, 3), (42, 2), (43, 1), (44, 0)]),
        (26, [(41, 0), (42, 3), (43, 1), (44, 0)]),
        (27, [(42, 0), (43, 3), (44, 1), (45, 0)]),
        (28, [(42, 0), (43, 2), (44, 1), (45, 0)]),
        (29, [(43, 0), (44, 0)]),
    ]
    for y, segs in front_right_leg:
        for x, shade in segs:
            put(img, x, y, wood[shade])

    return img


def draw_open_book_rug():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cream = PAL["cream"]
    maple = PAL["maple"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]

    # Double-lobed open-book top-surface profile in foreshortened 3/4 perspective
    yt_half = {
        2: 17, 3: 12, 4: 7, 5: 5, 6: 4, 7: 4,
        8: 3, 9: 3, 10: 3, 11: 2, 12: 2, 13: 2, 14: 2, 15: 2, 16: 2, 17: 2,
        18: 3, 19: 3, 20: 3, 21: 4, 22: 5, 23: 6,
    }
    yb_half = {
        2: 21, 3: 22, 4: 22, 5: 23, 6: 23, 7: 23,
        8: 23, 9: 24, 10: 24, 11: 24, 12: 24, 13: 24, 14: 24, 15: 24, 16: 24, 17: 24,
        18: 23, 19: 23, 20: 23, 21: 22, 22: 21, 23: 20,
    }
    ct_half = {
        6: 17, 7: 12, 8: 7, 9: 6, 10: 6,
        11: 5, 12: 5, 13: 5, 14: 5, 15: 5, 16: 5, 17: 5,
        18: 6, 19: 6, 20: 6, 21: 7, 22: 8, 23: 9,
    }
    cb_half = {
        6: 20, 7: 20, 8: 20, 9: 21, 10: 21,
        11: 21, 12: 21, 13: 21, 14: 21, 15: 21, 16: 21, 17: 21,
        18: 20, 19: 20, 20: 20, 21: 19, 22: 18, 23: 17,
    }

    yt = {}
    yb = {}
    ct = {}
    cb = {}
    for x in range(2, 46):
        xm = x if x <= 23 else 47 - x
        yt[x] = yt_half[xm]
        yb[x] = yb_half[xm]
        if xm in ct_half:
            ct[x] = ct_half[xm]
            cb[x] = cb_half[xm]

    # 1. Floor contact shadow and plush front wool pile edge (2px thickness + 1px shadow)
    for x in range(2, 46):
        y_front = yb[x]
        # Contact shadow
        put(img, x, y_front + 3, ink[0] if (8 <= x <= 41) else ink[1])
        # Dark red bottom outline
        put(img, x, y_front + 2, maple[0])
        # Vertical wool pile front face striations
        lit_slope = (x < 16) or (24 <= x < 33)
        if lit_slope:
            pile_col = maple[3] if (x % 2 == 0) else maple[2]
        else:
            pile_col = maple[2] if (x % 2 == 0) else maple[1]
        put(img, x, y_front + 1, pile_col)

    # 2. Top plane: dark red border and double-lobed cream wool interior
    for x in range(2, 46):
        for y in range(yt[x], yb[x] + 1):
            is_outer_outline = (
                x == 2
                or x == 45
                or y == yt[x]
                or (x > 2 and y < yt[x - 1])
                or (x < 45 and y < yt[x + 1])
            )
            if is_outer_outline:
                put(img, x, y, maple[0])
                continue

            in_cream = (x in ct) and (ct[x] <= y <= cb[x])
            if not in_cream:
                # Dark red woven border
                near_cream = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if (nx in ct) and (ct[nx] <= ny <= cb[nx]):
                        near_cream = True
                        break
                if near_cream:
                    put(img, x, y, maple[2] if (x < 20 and y < 16) else maple[1])
                elif y == yb[x]:
                    # Front top bevel lip above plush pile face
                    put(img, x, y, maple[4] if (x < 18 or (24 <= x < 32)) else maple[3])
                else:
                    weave = (x + y) % 2 == 0
                    if x <= 16 and y <= 10:
                        col = maple[5] if (y == yt[x] + 1 and 8 <= x <= 14 and weave) else (maple[4] if weave else maple[3])
                    elif x <= 31 and y <= 17:
                        col = maple[3] if weave else maple[2]
                    else:
                        col = maple[2] if weave else maple[1]
                    put(img, x, y, col)
            else:
                # Cream wool interior lobes & sculptural central fold (x=23..24)
                tuft = ((x * 3 + y * 5) % 7) == 0
                soft_fleck = ((x * 5 + y * 2) % 9) == 0
                if x == 23:
                    col = cream[2] if ((y % 2) == 0) else cream[1]
                elif x == 24:
                    col = cream[3] if ((y % 2) == 0) else cream[2]
                elif x == 22:
                    col = cream[3] if soft_fleck else cream[4]
                elif x == 21:
                    col = cream[4]
                elif x == 25:
                    col = cream[6]
                elif x == 26:
                    col = cream[6] if ((y % 2) == 0) else cream[5]
                elif x < 21:
                    # Left cream wool lobe
                    if x <= 15 and y <= 14:
                        col = cream[6] if tuft else (cream[4] if soft_fleck else cream[5])
                    elif y <= 17:
                        col = cream[6] if (tuft and x <= 13) else (cream[4] if soft_fleck else cream[5])
                    else:
                        col = cream[5] if tuft else (cream[3] if soft_fleck else cream[4])
                else:
                    # Right cream wool lobe curving gently into right-side shade
                    if x <= 32 and y <= 15:
                        col = cream[6] if tuft else (cream[4] if soft_fleck else cream[5])
                    elif x <= 37:
                        col = cream[5] if tuft else (cream[3] if soft_fleck else cream[4])
                    else:
                        col = cream[4] if tuft else cream[3]
                put(img, x, y, col)

    # 3. Broad woven bookmark projecting from the central fold (y=15..30)
    # Cast shadow on rug directly right of the bookmark ribbon
    put(img, 26, 16, cream[2])
    put(img, 27, 17, cream[2])
    for sy in range(18, 23):
        put(img, 28, sy, maple[0])

    # Bookmark emerging from central fold crease (y=15..17)
    hline(img, 22, 25, 15, yellow[0])
    put(img, 22, 16, yellow[0])
    put(img, 23, 16, yellow[3])
    put(img, 24, 16, yellow[4])
    put(img, 25, 16, yellow[0])

    put(img, 21, 17, yellow[0])
    put(img, 22, 17, yellow[5])
    put(img, 23, 17, yellow[4])
    put(img, 24, 17, yellow[3])
    put(img, 25, 17, yellow[2])
    put(img, 26, 17, yellow[0])

    # Broad woven body arching over spine front rim (y=18..23, x=20..27)
    for y in range(18, 24):
        put(img, 20, y, yellow[0])
        put(img, 27, y, yellow[0])
        if y in (18, 19):
            # Bright crest where ribbon drapes over the plush border
            put(img, 21, y, yellow[5])
            put(img, 22, y, yellow[5])
            put(img, 23, y, maple[3] if y == 19 else yellow[4])
            put(img, 24, y, maple[3] if y == 19 else yellow[4])
            put(img, 25, y, yellow[4])
            put(img, 26, y, yellow[3])
        elif y == 20:
            put(img, 21, y, yellow[4])
            put(img, 22, y, maple[3])
            put(img, 23, y, yellow[3])
            put(img, 24, y, yellow[3])
            put(img, 25, y, maple[3])
            put(img, 26, y, yellow[2])
        elif y == 21:
            # Slight downward slope shadow
            put(img, 21, y, yellow[3])
            hline(img, 22, 25, y, yellow[2])
            put(img, 26, y, yellow[1])
        else:
            # Flattening onto the floor (y=22..23)
            put(img, 21, y, yellow[5])
            put(img, 22, y, yellow[4])
            put(img, 23, y, maple[3] if y == 22 else yellow[4])
            put(img, 24, y, maple[3] if y == 22 else yellow[3])
            put(img, 25, y, yellow[3])
            put(img, 26, y, yellow[2])

    # Broad lower ribbon & woven brocade motif on floor (y=24..27, x=21..28)
    for y in range(24, 28):
        put(img, 21, y, yellow[0])
        put(img, 28, y, yellow[0])
        put(img, 29, y, ink[1])
        if y == 24:
            put(img, 22, y, yellow[5])
            put(img, 23, y, maple[3])
            put(img, 24, y, yellow[4])
            put(img, 25, y, yellow[3])
            put(img, 26, y, maple[3])
            put(img, 27, y, yellow[2])
        elif y == 25:
            put(img, 22, y, yellow[5])
            put(img, 23, y, yellow[4])
            put(img, 24, y, maple[3])
            put(img, 25, y, maple[3])
            put(img, 26, y, yellow[3])
            put(img, 27, y, yellow[2])
        elif y == 26:
            put(img, 22, y, yellow[4])
            put(img, 23, y, yellow[4])
            put(img, 24, y, yellow[3])
            put(img, 25, y, yellow[3])
            put(img, 26, y, yellow[2])
            put(img, 27, y, yellow[2])
        else:
            # Braided bottom hem bar (y=27)
            put(img, 22, y, yellow[5])
            put(img, 23, y, yellow[3])
            put(img, 24, y, yellow[4])
            put(img, 25, y, yellow[2])
            put(img, 26, y, yellow[3])
            put(img, 27, y, yellow[1])

    # Woven bookmark fringe tassels and contact shadow (y=28..30)
    put(img, 21, 28, yellow[0])
    put(img, 22, 28, yellow[4])
    put(img, 23, 28, yellow[0])
    put(img, 24, 28, yellow[4])
    put(img, 25, 28, yellow[3])
    put(img, 26, 28, yellow[0])
    put(img, 27, 28, yellow[2])
    put(img, 28, 28, yellow[0])
    put(img, 29, 28, ink[1])

    put(img, 22, 29, yellow[0])
    put(img, 23, 29, ink[0])
    hline(img, 24, 25, 29, yellow[0])
    put(img, 26, 29, ink[0])
    put(img, 27, 29, yellow[0])
    put(img, 28, 29, ink[1])

    hline(img, 22, 28, 30, ink[1])
    hline(img, 24, 26, 30, ink[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-bookbinder-scrap-hamper", (32, 32), draw_bookbinder_scrap_hamper()),
        ("fa-library-scroll-reading-couch", (48, 32), draw_scroll_reading_couch()),
        ("fa-library-open-book-rug", (48, 32), draw_open_book_rug()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()