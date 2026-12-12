import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {hex_to_rgba(c)[:3] for ramp in PALETTE.values() for c in ramp}


def px(img, x, y, color_hex):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(color_hex))


def hline(img, x1, x2, y, color_hex):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color_hex)


def vline(img, x, y1, y2, color_hex):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color_hex)


def rect(img, x1, y1, x2, y2, color_hex):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        hline(img, x1, x2, y, color_hex)


def line_px(img, x0, y0, x1, y1, color_hex):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, color_hex)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def mask_is_boundary(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def validate_sprite(img, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid mode: {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"Expected {(expected_w, expected_h)}, got {img.size}")
    pix = img.load()
    opaque = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x},{y})")
            if a == 255:
                opaque += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"RGB {(r, g, b)} at ({x},{y}) not in palette")
    if opaque == 0:
        raise ValueError("Empty sprite")


# ==============================================================================
# SPRITE 1: fa-pirate-captain-statue (32x48)
# ==============================================================================
def draw_pirate_captain_statue():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    st = PALETTE["stone"]
    ch = PALETTE["cha"]
    sr = PALETTE["straw"]
    yl = PALETTE["yellow"]
    asp = PALETTE["asphalt"]

    # 1. Ground contact shadow (opaque dark pixels, offset slightly bottom-right)
    hline(img, 5, 27, 46, asp[0])
    px(img, 4, 46, asp[1])
    px(img, 28, 46, asp[1])
    hline(img, 3, 28, 45, asp[0])
    px(img, 3, 44, asp[1])
    vline(img, 28, 43, 45, asp[0])
    px(img, 29, 44, asp[1])
    px(img, 29, 45, asp[1])

    # 2. Square stone plinth in strict 3/4 top-down view (y=31..45)
    # Top square surface (foreshortened trapezoid y=31..36)
    top_bounds = {
        31: (7, 24),
        32: (6, 25),
        33: (6, 25),
        34: (5, 26),
        35: (5, 26),
        36: (5, 26),
    }
    for y, (xl, xr) in top_bounds.items():
        if y == 31:
            hline(img, xl, xr, y, st[0])
        else:
            px(img, xl, y, st[0])
            px(img, xr, y, st[0])
            for x in range(xl + 1, xr):
                if y == 36:
                    c = st[6] if x <= 17 else st[5]
                elif x <= 12 and y <= 33:
                    c = st[6]
                elif x <= 19:
                    c = st[5]
                else:
                    c = st[4]
                px(img, x, y, c)

    # Cast shadows on top surface under rope coil and right boot
    rect(img, 8, 34, 16, 35, st[2])
    rect(img, 14, 34, 16, 35, st[1])
    rect(img, 18, 33, 24, 35, st[2])
    rect(img, 22, 34, 24, 35, st[1])

    # Cornice front edge (y=37) and under-lip shadow (y=38)
    px(img, 5, 37, st[0])
    hline(img, 6, 16, 37, st[4])
    hline(img, 17, 25, 37, st[3])
    px(img, 26, 37, st[0])

    px(img, 6, 38, st[0])
    hline(img, 7, 17, 38, st[2])
    hline(img, 18, 24, 38, st[1])
    px(img, 25, 38, st[0])

    # Main plinth front face with recessed carved stone panel (y=39..42)
    for y in range(39, 43):
        px(img, 6, y, st[0])
        px(img, 25, y, st[0])
        px(img, 7, y, st[4])
        px(img, 8, y, st[3])
        px(img, 23, y, st[2])
        px(img, 24, y, st[1])
        for x in range(9, 23):
            if y == 39:
                px(img, x, y, st[1] if x >= 15 else st[2])
            elif y == 42:
                px(img, x, y, st[4] if x <= 17 else st[3])
            else:
                if x == 9:
                    px(img, x, y, st[1])
                elif x == 22:
                    px(img, x, y, st[4])
                else:
                    px(img, x, y, st[3] if x <= 17 else st[2])
    # Subtle stone masonry joints and plaque chisel detail
    hline(img, 11, 20, 40, st[4])
    hline(img, 11, 19, 41, st[2])
    px(img, 8, 40, st[2])
    px(img, 23, 41, st[1])

    # Stepped base molding (y=43..45)
    px(img, 4, 43, st[0])
    hline(img, 5, 16, 43, st[6])
    hline(img, 17, 24, 43, st[4])
    hline(img, 25, 26, 43, st[2])
    px(img, 27, 43, st[0])

    px(img, 4, 44, st[0])
    hline(img, 5, 14, 44, st[4])
    hline(img, 15, 21, 44, st[3])
    hline(img, 22, 26, 44, st[1])
    px(img, 27, 44, st[0])

    hline(img, 4, 27, 45, st[0])

    # 3. Back coat skirts of bronze pirate captain (y=21..29)
    for y in range(21, 30):
        spread = (y - 21) // 3
        xl = 9 - spread
        xr = 22 + spread
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 29:
                px(img, x, y, ch[0])
            elif 14 <= x <= 18 and y >= 23:
                px(img, x, y, ch[1])
            elif x < 12:
                px(img, x, y, ch[5] if x == xl + 1 else ch[4])
            elif x > 20:
                px(img, x, y, ch[2] if x < xr - 1 else ch[1])
            else:
                px(img, x, y, ch[2])
    # Gold bronze trim along outer coat-tail edges
    vline(img, 8, 24, 28, ch[6])
    vline(img, 23, 24, 28, ch[4])

    # 4. Coil of rope on viewer-left of plinth top (x=7..15, y=29..34)
    # Outer dark outline of rope coil
    rect(img, 8, 29, 14, 34, sr[0])
    vline(img, 7, 30, 33, sr[0])
    vline(img, 15, 30, 33, sr[0])
    # Rope top oval ring (y=30..31)
    hline(img, 8, 14, 30, sr[4])
    px(img, 8, 30, sr[5])
    px(img, 9, 30, sr[5])
    px(img, 14, 30, sr[3])
    hline(img, 8, 14, 31, sr[4])
    # Dark center hollow of coil
    hline(img, 10, 12, 30, sr[1])
    px(img, 11, 31, sr[2])
    # Stacked front rope turns with diagonal twist shading (y=32..33)
    for y in (32, 33):
        for x in range(8, 15):
            twist = (x + y) % 3
            if x >= 13:
                c = sr[2] if twist else sr[1]
            elif twist == 0:
                c = sr[5] if y == 32 else sr[4]
            elif twist == 1:
                c = sr[3]
            else:
                c = sr[2]
            px(img, x, y, c)

    # 5. Standing left leg & pirate bucket boot (viewer-right, x=17..24, y=22..34)
    # Breeches thigh
    rect(img, 18, 22, 21, 25, ch[3])
    vline(img, 18, 22, 25, ch[0])
    vline(img, 19, 22, 25, ch[4])
    vline(img, 21, 22, 25, ch[2])
    vline(img, 22, 22, 25, ch[0])
    # Wide folded pirate boot cuff (y=26..28)
    rect(img, 17, 26, 23, 28, ch[0])
    hline(img, 18, 20, 26, ch[6])
    hline(img, 21, 22, 26, ch[4])
    hline(img, 18, 20, 27, ch[5])
    hline(img, 21, 22, 27, ch[3])
    hline(img, 18, 22, 28, ch[2])
    # Boot shaft & foot planted on plinth (y=29..34)
    for y in range(29, 34):
        px(img, 18, y, ch[0])
        px(img, 19, y, ch[5] if y >= 32 else ch[4])
        px(img, 20, y, ch[4] if y < 32 else ch[5])
        px(img, 21, y, ch[3])
        px(img, 22, y, ch[1])
        px(img, 23, y, ch[0])
    # Boot toe extending right-forward (y=32..34)
    px(img, 23, 32, ch[3])
    px(img, 24, 32, ch[0])
    px(img, 23, 33, ch[2])
    px(img, 24, 33, ch[0])
    px(img, 20, 32, ch[6])
    hline(img, 18, 24, 34, ch[0])

    # 6. Raised right leg & boot planted atop coil of rope (viewer-left, x=8..14, y=20..30)
    # Bent knee thrust forward
    rect(img, 9, 20, 14, 23, ch[0])
    rect(img, 10, 21, 13, 23, ch[4])
    px(img, 10, 21, ch[7])
    px(img, 11, 21, ch[6])
    px(img, 10, 22, ch[6])
    px(img, 13, 22, ch[3])
    px(img, 13, 23, ch[2])
    # Flared pirate boot cuff (y=24..26)
    rect(img, 8, 24, 14, 26, ch[0])
    hline(img, 9, 11, 24, ch[6])
    hline(img, 12, 13, 24, ch[4])
    hline(img, 9, 11, 25, ch[5])
    hline(img, 12, 13, 25, ch[3])
    # Boot shaft & foot sole planted firmly on rope coil (y=27..30)
    for y in range(27, 30):
        px(img, 9, y, ch[0])
        px(img, 10, y, ch[5])
        px(img, 11, y, ch[4])
        px(img, 12, y, ch[3])
        px(img, 13, y, ch[0])
    # Boot toe pointing left-forward on top of coil
    px(img, 8, 28, ch[0])
    px(img, 8, 29, ch[0])
    px(img, 9, 28, ch[6])
    px(img, 9, 29, ch[5])
    hline(img, 8, 13, 30, ch[0])

    # 7. Torso, broadcoat lapels, baldric & belt (x=9..22, y=13..21)
    for y in range(13, 22):
        px(img, 10, y, ch[0])
        px(img, 21, y, ch[0])
        for x in range(11, 21):
            if x <= 13:
                px(img, x, y, ch[5] if x == 11 else ch[4])
            elif x >= 18:
                px(img, x, y, ch[3] if x == 18 else ch[2])
            else:
                px(img, x, y, ch[3] if x <= 15 else ch[2])
    # Turned-back coat lapels with bright bronze-gold trim
    vline(img, 13, 14, 19, ch[6])
    vline(img, 18, 14, 19, ch[5])
    px(img, 12, 16, yl[4])
    px(img, 12, 18, yl[4])
    px(img, 19, 16, yl[3])
    px(img, 19, 18, yl[3])
    # Diagonal baldric strap across waistcoat
    line_px(img, 13, 14, 18, 19, sr[4])
    line_px(img, 13, 15, 17, 19, sr[2])
    # Waist belt & gleaming brass buckle (y=20..21)
    hline(img, 11, 20, 20, ch[1])
    hline(img, 11, 20, 21, ch[0])
    rect(img, 14, 19, 17, 21, yl[3])
    px(img, 14, 19, yl[5])
    px(img, 15, 19, yl[4])
    px(img, 15, 20, ch[1])
    px(img, 16, 20, ch[1])

    # 8. Viewer-left arm akimbo on hip (x=6..11, y=14..21)
    # Shoulder & epaulette
    hline(img, 8, 11, 14, ch[6])
    hline(img, 8, 10, 13, ch[0])
    px(img, 8, 15, yl[4])
    px(img, 9, 15, yl[5])
    # Bent elbow sleeve
    rect(img, 6, 15, 9, 19, ch[0])
    vline(img, 7, 15, 18, ch[6])
    px(img, 7, 16, ch[7])
    vline(img, 8, 15, 18, ch[4])
    # Turned-back sleeve cuff & fist at hip
    rect(img, 8, 18, 11, 20, ch[0])
    hline(img, 8, 10, 19, ch[6])
    px(img, 10, 20, ch[4])
    px(img, 11, 20, ch[3])

    # 9. Viewer-right shoulder + short spyglass tucked under arm (x=19..29, y=13..22)
    # Upper shoulder & outer arm above spyglass
    hline(img, 20, 23, 13, ch[0])
    hline(img, 20, 23, 14, ch[5])
    px(img, 23, 14, yl[4])
    px(img, 24, 14, ch[0])
    rect(img, 21, 15, 25, 17, ch[3])
    vline(img, 25, 15, 18, ch[0])
    vline(img, 24, 15, 17, ch[2])

    # Short brass-bronze spyglass tucked tightly under arm, flaring forward-right
    # Rear eyepiece & mid-barrel (x=19..25, y=17..20)
    rect(img, 19, 17, 25, 20, yl[0])
    hline(img, 20, 25, 18, yl[4])
    px(img, 20, 18, yl[5])
    hline(img, 20, 25, 19, yl[2])
    # Flared objective bell protruding forward-right (x=25..29, y=17..22)
    rect(img, 25, 17, 29, 22, yl[0])
    hline(img, 25, 28, 18, yl[5])
    hline(img, 25, 26, 19, yl[3])
    hline(img, 25, 26, 20, yl[2])
    hline(img, 25, 28, 21, yl[3])
    # Front objective lens ring & glinting glass/bronze reflection (x=27..28, y=19..20)
    px(img, 27, 19, yl[5])
    px(img, 28, 19, ch[7])
    px(img, 27, 20, ch[2])
    px(img, 28, 20, ch[1])

    # Forearm & wide cuff clamping around/under the spyglass mid-tube (x=21..25, y=19..22)
    rect(img, 21, 20, 24, 22, ch[0])
    hline(img, 22, 24, 20, ch[5])
    hline(img, 21, 23, 21, ch[3])
    px(img, 24, 17, ch[4])
    px(img, 23, 17, ch[4])

    # 10. Sculpted bronze head, stern face & thick forked beard (x=11..20, y=8..16)
    rect(img, 12, 9, 19, 14, ch[4])
    vline(img, 11, 9, 13, ch[0])
    vline(img, 20, 9, 13, ch[0])
    # Top-left cheek & nose highlight, eyepatch on viewer-right eye
    px(img, 12, 10, ch[6])
    px(img, 13, 10, ch[5])
    px(img, 13, 11, ch[1])  # left eye socket
    px(img, 15, 10, ch[6])  # nose bridge
    px(img, 15, 11, ch[7])  # nose tip
    # Eyepatch & strap
    px(img, 17, 10, ch[0])
    px(img, 18, 10, ch[0])
    px(img, 17, 11, ch[1])
    px(img, 18, 11, ch[0])
    px(img, 19, 10, ch[2])
    # Thick sculpted captain's beard (y=12..16)
    for y, (xl, xr) in ((12, (12, 19)), (13, (12, 19)), (14, (12, 19)), (15, (13, 18)), (16, (13, 18))):
        px(img, xl - 1, y, ch[0])
        px(img, xr + 1, y, ch[0])
        for x in range(xl, xr + 1):
            if y == 16:
                px(img, x, y, ch[0] if x in (15, 16) else ch[3])
            elif x <= 14:
                px(img, x, y, ch[6] if (x + y) % 2 == 0 else ch[5])
            elif x in (15, 16) and y >= 14:
                px(img, x, y, ch[2])  # forked beard cleft
            else:
                px(img, x, y, ch[3] if x <= 17 else ch[2])
    hline(img, 13, 14, 17, ch[0])
    hline(img, 17, 18, 17, ch[0])

    # 11. Broad pirate tricorne hat in 3/4 top-down view (x=4..27, y=2..10)
    # Shows back upturned wall, rounded top crown dome, wide left/right corners, and cocked front prow
    hat_rows = {
        2: (9, 22),
        3: (7, 24),
        4: (6, 25),
        5: (4, 27),
        6: (4, 27),
        7: (5, 26),
        8: (7, 24),
        9: (12, 19),
    }
    for y, (xl, xr) in hat_rows.items():
        for x in range(xl, xr + 1):
            is_edge = (
                y == 2
                or x == xl
                or x == xr
                or (y == 8 and (x <= 11 or x >= 20))
                or (y == 9)
            )
            if is_edge:
                px(img, x, y, ch[0])
            else:
                px(img, x, y, ch[3])

    # Rounded top crown dome clearly visible from 3/4 above (x=11..20, y=3..6)
    for y in range(3, 7):
        for x in range(11, 21):
            dist = math.hypot((x - 14.0), (y - 4.2) * 1.5)
            if dist < 2.2:
                px(img, x, y, ch[7])
            elif dist < 4.2:
                px(img, x, y, ch[6])
            elif dist < 6.0:
                px(img, x, y, ch[5])
            else:
                px(img, x, y, ch[4])
    # Dark crease ring separating top crown dome from the three upturned cocked brims
    hline(img, 10, 21, 6, ch[1])
    px(img, 10, 4, ch[1])
    px(img, 10, 5, ch[1])
    px(img, 21, 4, ch[1])
    px(img, 21, 5, ch[1])

    # Upturned left wing flap, front cocked prow & right wing flap
    for x in range(5, 12):
        px(img, x, 6, ch[5])
        if x >= 6:
            px(img, x, 7, ch[4])
    for x in range(20, 27):
        px(img, x, 6, ch[3])
        if x <= 25:
            px(img, x, 7, ch[2])
    # Cocked front prow peak (x=12..19, y=7..8)
    hline(img, 12, 15, 7, ch[5])
    hline(img, 16, 19, 7, ch[3])
    hline(img, 13, 15, 8, ch[4])
    hline(img, 16, 18, 8, ch[2])

    # Gold-bronze braid trim tracing the 3-cornered cocked brim silhouette
    hline(img, 9, 22, 3, ch[6])
    line_px(img, 5, 5, 14, 7, ch[7])
    line_px(img, 15, 8, 16, 8, yl[4])
    line_px(img, 17, 7, 26, 5, ch[6])

    return img


# ==============================================================================
# SPRITE 2: fa-papaya-sapling (32x48)
# ==============================================================================
def make_palmate_leaf_mask(w, h, bx, by, angle_deg, length, lobes_spec, sx=1.0, sy=0.68):
    mask = [[False] * w for _ in range(h)]
    rad_main = math.radians(angle_deg)
    palm_cx = bx + math.cos(rad_main) * 1.8 * sx
    palm_cy = by + math.sin(rad_main) * 1.8 * sy

    for y in range(h):
        for x in range(w):
            if math.hypot(x + 0.5 - palm_cx, y + 0.5 - palm_cy) <= 1.9:
                mask[y][x] = True

    steps = 36
    for rel_ang, len_mul, max_r in lobes_spec:
        rad = math.radians(angle_deg + rel_ang)
        lobe_len = length * len_mul
        for s in range(steps + 1):
            t = s / steps
            dist = lobe_len * t
            cx = bx + math.cos(rad) * dist * sx
            cy = by + math.sin(rad) * dist * sy
            if t < 0.35:
                r = max_r * (0.52 + 0.48 * (t / 0.35))
            elif t < 0.65:
                r = max_r
            else:
                r = max_r * (1.0 - 0.78 * ((t - 0.65) / 0.35))
            r = max(0.48, r)
            x_min = max(0, int(cx - r - 1))
            x_max = min(w - 1, int(cx + r + 1))
            y_min = max(0, int(cy - r - 1))
            y_max = min(h - 1, int(cy + r + 1))
            for py_i in range(y_min, y_max + 1):
                for px_i in range(x_min, x_max + 1):
                    if math.hypot(px_i + 0.5 - cx, py_i + 0.5 - cy) <= r:
                        mask[py_i][px_i] = True
    return mask


def stamp_palmate_leaf(img, bx, by, angle_deg, length, lobes_spec, tier_boost=0, sx=1.0, sy=0.68):
    w, h = img.size
    fol = PALETTE["foliage"]
    mask = make_palmate_leaf_mask(w, h, bx, by, angle_deg, length, lobes_spec, sx=sx, sy=sy)

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if mask_is_boundary(mask, x, y, w, h):
                px(img, x, y, fol[0])
            else:
                # Top-left directional illumination across flat canopy
                lit = -(x - 15.5) * 0.11 - (y - 12.0) * 0.18 + tier_boost * 0.75
                if lit > 1.35:
                    idx = 5
                elif lit > 0.55:
                    idx = 4
                elif lit > -0.30:
                    idx = 3
                elif lit > -1.15:
                    idx = 2
                else:
                    idx = 1
                px(img, x, y, fol[idx])

    # Crisp midrib veins radiating along main & primary side lobes
    for i, (rel_ang, len_mul, _) in enumerate(lobes_spec[:3]):
        rad = math.radians(angle_deg + rel_ang)
        vein_len = length * len_mul * (0.76 if i == 0 else 0.66)
        v_steps = max(4, int(vein_len * 2))
        for s in range(1, v_steps):
            t = s / v_steps
            vx = int(round(bx + math.cos(rad) * (vein_len * t) * sx))
            vy = int(round(by + math.sin(rad) * (vein_len * t) * sy))
            if 0 <= vx < w and 0 <= vy < h and mask[vy][vx] and not mask_is_boundary(mask, vx, vy, w, h):
                vein_c = fol[6] if (tier_boost >= 1 and vx <= 19 and t < 0.72) else fol[5]
                px(img, vx, vy, vein_c)


def draw_papaya_fruit(img, cx, top_y, bot_y, half_w):
    w, h = img.size
    ms = PALETTE["moss"]
    yl = PALETTE["yellow"]
    fol = PALETTE["foliage"]

    mask = [[False] * w for _ in range(h)]
    height = bot_y - top_y
    for y in range(top_y, bot_y + 1):
        t = (y - top_y) / max(1.0, height)
        # Plump papaya pear/melon profile: narrower neck at top, full rounded belly below
        if t < 0.25:
            profile = 0.55 + 0.35 * (t / 0.25)
        elif t < 0.72:
            profile = 0.90 + 0.12 * math.sin(((t - 0.25) / 0.47) * math.pi)
        else:
            u = (t - 0.72) / 0.28
            profile = 0.90 * math.sqrt(max(0.0, 1.0 - u * u * 0.92))
        rw = half_w * profile
        for x in range(w):
            if abs((x + 0.5) - cx) <= rw:
                mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if mask_is_boundary(mask, x, y, w, h):
                px(img, x, y, ms[0])
            else:
                nx = ((x + 0.5) - cx) / max(1.0, half_w)
                ny = (y - top_y) / max(1.0, height)
                # Ripening yellow-green gradient: green-chartreuse near neck/edges, golden yellow on lit belly
                light = -nx * 0.75 - (ny - 0.42) * 0.65
                if ny < 0.24:
                    c = fol[5] if nx < 0 else ms[3]
                elif light > 0.48 and 0.26 <= ny <= 0.60:
                    c = yl[5]
                elif light > 0.20 and ny <= 0.72:
                    c = yl[4]
                elif light > -0.08:
                    c = fol[6] if ny < 0.42 else ms[5]
                elif light > -0.38:
                    c = ms[4] if ny > 0.5 else ms[3]
                elif light > -0.65:
                    c = ms[2]
                else:
                    c = ms[1]
                px(img, x, y, c)

    # Blossom-end dark dimple at bottom tip
    bx = int(round(cx - 0.5))
    if 0 <= bx < w and 0 <= bot_y - 1 < h:
        px(img, bx, bot_y - 1, ms[1])


def draw_papaya_sapling():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cr = PALETTE["cream"]
    sl = PALETTE["soil"]
    fol = PALETTE["foliage"]

    # 1. Ground contact shadow under flared root collar (opaque pixels only)
    for y in range(42, 46):
        ry = (y - 43.7) / 1.9
        for x in range(8, 24):
            rx = (x - 15.5) / 7.6
            d = rx * rx + ry * ry
            if d <= 0.62:
                px(img, x, y, sl[0])
            elif d <= 1.0:
                px(img, x, y, sl[1])

    # 2. Short buff trunk with flared root base & horizontal papaya leaf-scar rings (y=18..44)
    trunk_mask = [[False] * w for _ in range(h)]
    for y in range(18, 45):
        if y <= 38:
            hw = 3.6 + max(0.0, (y - 30) * 0.08)
        elif y <= 41:
            hw = 4.2 + (y - 38) * 0.55
        else:
            hw = 5.8 + (y - 41) * 0.65
        for x in range(w):
            dx = abs((x + 0.5) - 15.5)
            if y >= 43:
                # 3 distinct root toes at bottom
                if dx <= 2.1 or (3.0 <= dx <= hw and y == 43):
                    trunk_mask[y][x] = True
            elif dx <= hw:
                trunk_mask[y][x] = True

    for y in range(18, 45):
        for x in range(w):
            if not trunk_mask[y][x]:
                continue
            if mask_is_boundary(trunk_mask, x, y, w, h):
                px(img, x, y, cr[0])
            else:
                dx = (x + 0.5) - 15.5
                # Cast shadow directly beneath the three large papayas (y=29..32)
                if y <= 32:
                    c = cr[2] if dx < -1.0 else cr[1]
                elif dx < -2.0:
                    c = cr[5]
                elif dx < 0.2:
                    c = cr[4]
                elif dx < 1.8:
                    c = cr[3]
                else:
                    c = cr[2] if dx < 3.0 else cr[1]
                px(img, x, y, c)

    # Characteristic horizontal papaya bark leaf-scar bands on buff trunk
    for scar_y in (34, 37, 40):
        hline(img, 13, 17, scar_y, cr[2])
        px(img, 18, scar_y, cr[1])
        hline(img, 13, 16, scar_y + 1, cr[5])
    px(img, 11, 42, cr[4])
    px(img, 15, 42, cr[4])
    px(img, 19, 42, cr[2])

    # 3. Flat crown of deeply-lobed palmate leaves (y=3..22, x=1..30)
    lobes_5 = [(0, 1.0, 1.65), (-42, 0.80, 1.45), (42, 0.80, 1.45), (-80, 0.50, 1.25), (80, 0.50, 1.25)]
    lobes_3 = [(0, 1.0, 1.65), (-43, 0.80, 1.45), (43, 0.80, 1.45)]

    # Lower/back ring of radiating deeply-lobed leaves
    stamp_palmate_leaf(img, 14.5, 11.5, -118, 12.2, lobes_3, tier_boost=-1, sx=1.0, sy=0.68)
    stamp_palmate_leaf(img, 16.5, 11.5, -62, 12.2, lobes_3, tier_boost=-1, sx=1.0, sy=0.68)
    stamp_palmate_leaf(img, 13.0, 14.0, 152, 13.0, lobes_3, tier_boost=-1, sx=1.0, sy=0.66)
    stamp_palmate_leaf(img, 18.0, 14.0, 28, 13.0, lobes_3, tier_boost=-1, sx=1.0, sy=0.66)

    # Upper sunlit flat umbrella rosette of deeply-lobed palmate leaves
    stamp_palmate_leaf(img, 15.5, 11.0, -90, 11.8, lobes_3, tier_boost=1, sx=1.0, sy=0.68)
    stamp_palmate_leaf(img, 14.0, 12.0, -158, 13.5, lobes_5, tier_boost=1, sx=1.0, sy=0.66)
    stamp_palmate_leaf(img, 17.0, 12.0, -22, 13.5, lobes_5, tier_boost=0, sx=1.0, sy=0.66)
    stamp_palmate_leaf(img, 13.8, 13.2, 178, 13.5, lobes_5, tier_boost=1, sx=1.0, sy=0.66)
    stamp_palmate_leaf(img, 17.2, 13.2, 2, 13.5, lobes_5, tier_boost=0, sx=1.0, sy=0.66)

    # 4. Three large yellow-green papayas packed against the front just beneath the crown
    # Left & right fruits first, then center-front papaya nestled snugly against them
    draw_papaya_fruit(img, cx=10.3, top_y=20, bot_y=29, half_w=3.5)
    draw_papaya_fruit(img, cx=20.7, top_y=20, bot_y=29, half_w=3.5)
    draw_papaya_fruit(img, cx=15.5, top_y=21, bot_y=31, half_w=3.9)

    # 5. Front-center flat crown leaf & central petiole rosette hub overhanging top stems
    stamp_palmate_leaf(img, 15.5, 13.0, 90, 10.6, lobes_3, tier_boost=1, sx=1.0, sy=0.66)

    # Central crown hub where pale leaf petioles radiate outward
    px(img, 15, 12, fol[6])
    px(img, 16, 12, fol[5])
    px(img, 15, 13, fol[5])
    px(img, 16, 13, fol[4])

    return img


# ==============================================================================
# SPRITE 3: fa-galleon-jelly (32x32)
# ==============================================================================
def draw_thick_sail(img, front_poly, side_poly, ridge_line, lead_highlight):
    w, h = img.size
    org = PALETTE["orange"]
    yl = PALETTE["yellow"]
    cr = PALETTE["cream"]

    total_mask = [[False] * w for _ in range(h)]
    front_mask = [[False] * w for _ in range(h)]
    side_mask = [[False] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            cx, cy = x + 0.5, y + 0.5
            in_f = point_in_poly(cx, cy, front_poly)
            in_s = point_in_poly(cx, cy, side_poly)
            if in_f:
                front_mask[y][x] = True
                total_mask[y][x] = True
            if in_s:
                side_mask[y][x] = True
                total_mask[y][x] = True

    min_y = min(p[1] for p in front_poly + side_poly)
    max_y = max(p[1] for p in front_poly + side_poly)
    avg_x = sum(p[0] for p in front_poly) / len(front_poly)

    for y in range(h):
        for x in range(w):
            if not total_mask[y][x]:
                continue
            is_bound = mask_is_boundary(total_mask, x, y, w, h)
            if is_bound and y < max_y - 1:
                px(img, x, y, org[0])
            elif is_bound and y >= max_y - 1:
                # Wet amber meniscus join where sail emerges from glossy jelly deck
                px(img, x, y, org[2])
            elif side_mask[y][x] and not front_mask[y][x]:
                # Thick 3D side slab face of triangular orange sail
                t_y = (y - min_y) / max(1.0, max_y - min_y)
                px(img, x, y, org[2] if 0.25 < t_y < 0.78 else org[1])
            else:
                # Vivid translucent orange front triangular face with warm internal glow
                t_y = (y - min_y) / max(1.0, max_y - min_y)
                core = abs(x - avg_x) < 1.8 and 0.42 <= t_y <= 0.82
                if core:
                    px(img, x, y, org[5])
                elif t_y < 0.48 or x < avg_x:
                    px(img, x, y, org[4])
                else:
                    px(img, x, y, org[3])

    # Bright beveled thickness ridge between front face and thick right slab
    rx0, ry0, rx1, ry1 = ridge_line
    steps = max(abs(rx1 - rx0), abs(ry1 - ry0), 1)
    for s in range(1, steps):
        rx = int(round(rx0 + (rx1 - rx0) * (s / steps)))
        ry = int(round(ry0 + (ry1 - ry0) * (s / steps)))
        if 0 <= rx < w and 0 <= ry < h and total_mask[ry][rx] and not mask_is_boundary(total_mask, rx, ry, w, h):
            px(img, rx, ry, org[5])

    # Crisp wet glossy highlight along slanted leading edge
    hx0, hy0, hx1, hy1 = lead_highlight
    h_steps = max(abs(hx1 - hx0), abs(hy1 - hy0), 1)
    for s in range(h_steps + 1):
        hx = int(round(hx0 + (hx1 - hx0) * (s / h_steps)))
        hy = int(round(hy0 + (hy1 - hy0) * (s / h_steps)))
        if 0 <= hx < w and 0 <= hy < h and total_mask[hy][hx] and not mask_is_boundary(total_mask, hx, hy, w, h):
            px(img, hx, hy, cr[6] if s < h_steps * 0.55 else yl[5])


def draw_galleon_jelly():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ib = PALETTE["ibushi"]
    org = PALETTE["orange"]
    yl = PALETTE["yellow"]
    cr = PALETTE["cream"]
    asp = PALETTE["asphalt"]
    ch = PALETTE["cha"]

    # 1. Soft opaque contact shadow under the low pewter platter (y=26..30)
    for y in range(25, 31):
        for x in range(2, 30):
            dx = (x - 16.2) / 13.8
            dy = (y - 26.8) / 3.4
            d = dx * dx + dy * dy
            if d <= 0.78:
                px(img, x, y, asp[0])
            elif d <= 1.0:
                px(img, x, y, asp[1])

    # 2. Low pewter platter in strict 3/4 top-down view (x=1..30, y=18..28)
    plat_mask = [[False] * w for _ in range(h)]
    top_rim_mask = [[False] * w for _ in range(h)]
    well_mask = [[False] * w for _ in range(h)]

    for y in range(18, 29):
        for x in range(1, 31):
            # Upper oval rim plane
            d_top = ((x - 15.5) / 14.3) ** 2 + ((y - 22.8) / 4.6) ** 2
            # Lower 1.6px low platter base profile
            d_bot = ((x - 15.5) / 13.7) ** 2 + ((y - 24.3) / 4.4) ** 2
            # Inner recessed platter well
            d_well = ((x - 15.5) / 11.4) ** 2 + ((y - 23.0) / 3.1) ** 2
            if d_top <= 1.0:
                top_rim_mask[y][x] = True
                plat_mask[y][x] = True
            elif y >= 23 and d_bot <= 1.0:
                plat_mask[y][x] = True
            if d_well <= 1.0:
                well_mask[y][x] = True

    for y in range(18, 29):
        for x in range(1, 31):
            if not plat_mask[y][x]:
                continue
            if mask_is_boundary(plat_mask, x, y, w, h):
                px(img, x, y, ib[0])
            elif not top_rim_mask[y][x]:
                # Low pewter front lip thickness
                px(img, x, y, ib[3] if x <= 13 else (ib[2] if x <= 21 else ib[1]))
            elif well_mask[y][x]:
                # Recessed brushed pewter inner well
                if not well_mask[y - 1][x]:
                    px(img, x, y, ib[2] if x <= 18 else ib[3])
                else:
                    px(img, x, y, ib[5] if x <= 13 else ib[4])
            else:
                # Wide beveled metallic pewter rim with top-left & front-left specular sheen
                if (x <= 10 and y <= 22) or (6 <= x <= 13 and y == 26):
                    px(img, x, y, ib[7])
                elif x <= 16:
                    px(img, x, y, ib[6])
                elif x <= 23:
                    px(img, x, y, ib[5])
                else:
                    px(img, x, y, ib[3])

    # Warm dark amber jelly reflection cast onto pewter platter floor
    for y in range(23, 26):
        for x in range(6, 26):
            if well_mask[y][x]:
                px(img, x, y, ch[1] if x >= 17 else ib[2])

    # 3. Translucent amber jelly galleon hull (x=3..28, y=11..25)
    # Sculpted with clipper prow/bowsprit on left, waist deck in middle, high stern castle on right
    hull_cols = {
        3: (14, 15, 14),
        4: (14, 17, 15),
        5: (13, 19, 15),
        6: (13, 21, 16),
        7: (13, 23, 16),
        8: (13, 24, 17),
        9: (13, 24, 17),
        10: (13, 25, 18),
        11: (13, 25, 18),
        12: (13, 25, 18),
        13: (13, 25, 18),
        14: (13, 25, 18),
        15: (13, 25, 18),
        16: (13, 25, 18),
        17: (13, 25, 18),
        18: (13, 25, 18),
        19: (13, 25, 18),
        20: (13, 25, 18),
        21: (12, 24, 17),
        22: (12, 24, 16),
        23: (11, 24, 16),
        24: (11, 23, 16),
        25: (11, 23, 15),
        26: (11, 21, 15),
        27: (12, 19, 15),
        28: (12, 16, 14),
    }

    hull_mask = [[False] * w for _ in range(h)]
    for x, (yt, yb, _) in hull_cols.items():
        for y in range(yt, yb + 1):
            hull_mask[y][x] = True

    for x, (yt, yb, y_rim) in hull_cols.items():
        for y in range(yt, yb + 1):
            if mask_is_boundary(hull_mask, x, y, w, h):
                px(img, x, y, org[0])
                continue

            if y < y_rim:
                # Glossy top deck plane of translucent amber jelly hull (visible 3/4 top plane)
                if y == yt + 1:
                    # Far back rim seen through jelly surface
                    px(img, x, y, org[2] if x >= 12 else org[3])
                elif x <= 10 or (22 <= x <= 25 and y <= 13):
                    px(img, x, y, org[4])
                else:
                    px(img, x, y, org[3] if x >= 18 else org[4])
            elif y == y_rim:
                # Continuous wet gleaming front gunwale lip
                if x in (5, 6, 10, 11, 12, 16, 17, 23, 24):
                    px(img, x, y, cr[6])
                else:
                    px(img, x, y, org[5])
            else:
                # Translucent curved front hull wall with internal golden subsurface transmission glow
                glow_d = math.hypot((x - 14.5) / 5.5, (y - 21.8) / 2.2)
                if x >= 26 and not hull_mask[y][x + 1]:
                    px(img, x, y, org[0])
                elif x == 26 or (x == 25 and y >= 20):
                    # Subsurface edge bounce inside shaded stern
                    px(img, x, y, org[4])
                elif x >= 22:
                    px(img, x, y, org[1] if y >= 19 else org[2])
                elif glow_d < 0.48:
                    px(img, x, y, yl[5])
                elif glow_d < 0.85:
                    px(img, x, y, yl[4])
                elif glow_d < 1.22:
                    px(img, x, y, org[4])
                elif y == y_rim + 1:
                    px(img, x, y, org[2])
                else:
                    px(img, x, y, org[3] if x <= 19 else org[2])

    # Molded galleon jelly vertical ribs, cannon-port dimples & internal suspended air bubbles
    for port_x in (11, 15, 19):
        px(img, port_x, 19, org[1])
        px(img, port_x, 20, org[2])
        px(img, port_x, 21, yl[5])
    # Stern poop-deck step crease
    vline(img, 21, 13, 16, org[2])
    vline(img, 22, 13, 15, org[5])
    # Tiny internal jelly bubbles & wet bottom meniscus glints
    px(img, 8, 20, cr[6])
    px(img, 13, 22, cr[6])
    px(img, 17, 21, yl[5])
    px(img, 10, 24, org[5])
    px(img, 16, 24, org[5])

    # 4. Two thick triangular orange sails rising from the glossy top deck
    # Fore triangular sail (left, x=5..13, y=4..15) with visible 2px thick right slab
    fore_front = [(10.2, 3.8), (5.0, 14.6), (11.5, 15.4)]
    fore_side = [(10.2, 3.8), (12.6, 4.6), (13.6, 14.5), (11.5, 15.4)]
    draw_thick_sail(
        img,
        front_poly=fore_front,
        side_poly=fore_side,
        ridge_line=(10, 5, 11, 14),
        lead_highlight=(9, 6, 7, 13),
    )

    # Main triangular sail (right, taller & larger, x=15..25, y=1..15) with visible 3px thick right slab
    main_front = [(21.0, 0.8), (15.0, 14.6), (22.2, 15.4)]
    main_side = [(21.0, 0.8), (23.8, 1.8), (25.2, 14.4), (22.2, 15.4)]
    draw_thick_sail(
        img,
        front_poly=main_front,
        side_poly=main_side,
        ridge_line=(21, 2, 22, 14),
        lead_highlight=(20, 3, 17, 12),
    )

    # Wet glossy deck reflection glints right at the base of both sails
    px(img, 7, 15, yl[5])
    px(img, 10, 16, cr[6])
    px(img, 17, 15, yl[5])
    px(img, 20, 16, cr[6])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pirate-captain-statue", (32, 48), draw_pirate_captain_statue()),
        ("fa-papaya-sapling", (32, 48), draw_papaya_sapling()),
        ("fa-galleon-jelly", (32, 32), draw_galleon_jelly()),
    ]

    for sprite_id, (ew, eh), img in sprites:
        validate_sprite(img, ew, eh)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()