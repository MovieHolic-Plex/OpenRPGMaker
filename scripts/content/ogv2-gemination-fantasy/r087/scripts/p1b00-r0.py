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


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
VALID_RGB = {
    (c[0], c[1], c[2])
    for shades in PAL.values()
    for c in shades
}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0) or (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette"
                    )


def draw_cupboard_suitcase():
    """48x32: Green travel case standing open on its long edge,
    three cream plates tucked into left half, blue kettle filling right half."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    G = PAL["green"]
    M = PAL["midori"]
    W = PAL["wood"]
    Y = PAL["yellow"]
    C = PAL["cream"]
    B = PAL["blue"]
    S = PAL["steel"]
    A = PAL["asphalt"]

    # Contact shadow under open standing case (light from top-left -> shadow slightly right/down)
    hline(img, 3, 45, 29, A[0])
    px(img, 46, 29, A[1])
    hline(img, 5, 22, 30, A[1])
    hline(img, 25, 45, 30, A[1])

    # --- 3/4 Top plane of the open green travel case (y=3..10, ~30% of height) ---
    # Slight perspective taper toward back edge y=3
    hline(img, 4, 22, 3, G[0])
    hline(img, 25, 43, 3, G[0])
    hline(img, 23, 24, 3, G[0])

    for y in range(4, 10):
        lx = 3 if y < 7 else 2
        rx = 44 if y < 7 else 45
        px(img, lx, y, G[0])
        px(img, rx, y, G[0])

        # Left shell top surface (brighter, top-left lit)
        for x in range(lx + 1, 23):
            if y == 4:
                c = G[4] if x < 18 else G[3]
            elif y == 5 and (x % 2 == 0) and x < 14:
                c = G[4]
            else:
                c = G[3] if y < 8 else G[2]
            px(img, x, y, c)

        # Center hinge spine groove
        px(img, 23, y, G[1] if y in (5, 6, 7) else G[0])
        px(img, 24, y, G[0])

        # Right shell top surface (slightly deeper green toward right)
        for x in range(25, rx):
            if y == 4:
                c = G[3] if x < 38 else G[2]
            else:
                c = G[3] if (x < 33 and y < 7) else G[2]
            px(img, x, y, c)

    # Recessed panel seam lines on top plane for suitcase texture
    hline(img, 6, 20, 6, G[2])
    hline(img, 27, 41, 6, G[1])

    # Crisp front-top bevel edge at y=10 where top plane meets front face
    px(img, 2, 10, G[0])
    hline(img, 3, 22, 10, G[4])
    hline(img, 23, 24, 10, G[0])
    hline(img, 25, 44, 10, G[3])
    px(img, 45, 10, G[0])

    # Vintage brown leather luggage straps running front-to-back over top plane
    for y in range(4, 10):
        px(img, 8, y, W[4] if y < 7 else W[3])
        px(img, 9, y, W[2])
        px(img, 38, y, W[3])
        px(img, 39, y, W[2] if y < 7 else W[1])
    px(img, 8, 3, W[0])
    px(img, 9, 3, W[0])
    px(img, 38, 3, W[0])
    px(img, 39, 3, W[0])
    px(img, 8, 10, W[5])
    px(img, 9, 10, W[3])
    px(img, 38, 10, W[4])
    px(img, 39, 10, W[2])

    # Arched brown leather suitcase carry handle on top of left half (x=12..19, y=2..6)
    hline(img, 14, 17, 2, W[0])
    px(img, 13, 3, W[0])
    hline(img, 14, 17, 3, W[5])
    px(img, 18, 3, W[0])
    px(img, 13, 4, W[3])
    hline(img, 14, 17, 4, W[2])
    px(img, 18, 4, W[1])
    # Cast shadow under handle arch + brass handle mounts
    hline(img, 14, 17, 5, G[1])
    px(img, 12, 5, Y[4])
    px(img, 13, 5, Y[2])
    px(img, 18, 5, Y[3])
    px(img, 19, 5, Y[1])

    # Top leather corner guards
    # Back-left
    rect(img, 3, 3, 5, 4, W[3])
    px(img, 3, 3, W[0])
    px(img, 4, 3, W[0])
    px(img, 3, 4, W[0])
    px(img, 4, 4, W[4])
    # Back-right
    rect(img, 42, 3, 44, 4, W[2])
    px(img, 43, 3, W[0])
    px(img, 44, 3, W[0])
    px(img, 44, 4, W[0])
    # Front-left top corner cap
    rect(img, 2, 8, 5, 11, W[3])
    vline(img, 2, 8, 11, W[0])
    px(img, 3, 9, W[5])
    px(img, 4, 10, Y[4])
    # Front-right top corner cap
    rect(img, 42, 8, 45, 11, W[2])
    vline(img, 45, 8, 11, W[0])
    px(img, 43, 9, W[3])
    px(img, 43, 10, Y[3])

    # Brass hinge plates on top center spine
    rect(img, 23, 4, 24, 5, Y[3])
    px(img, 23, 4, Y[4])
    rect(img, 23, 8, 24, 9, Y[3])
    px(img, 23, 8, Y[4])

    # --- Front Face of the Open Travel Case (y=11..28) ---
    draw.rectangle([2, 11, 45, 28], fill=G[2], outline=G[0])

    # Left outer wall bevel
    vline(img, 2, 11, 28, G[0])
    vline(img, 3, 12, 26, G[3])
    vline(img, 4, 11, 26, G[1])

    # Center hinged spine between the two open halves
    vline(img, 22, 11, 27, G[2])
    vline(img, 23, 11, 28, G[0])
    vline(img, 24, 11, 28, G[0])
    vline(img, 25, 11, 27, G[1])

    # Right outer wall bevel (shaded darker)
    vline(img, 43, 11, 26, G[2])
    vline(img, 44, 12, 26, G[1])
    vline(img, 45, 11, 28, G[0])

    # Top inner rim shadow overhang & bottom outer rim
    hline(img, 4, 22, 11, G[1])
    hline(img, 25, 43, 11, G[1])
    hline(img, 3, 22, 27, G[2])
    hline(img, 25, 44, 27, G[1])
    hline(img, 2, 45, 28, G[0])

    # Bottom leather corner protectors with brass rivets
    rect(img, 2, 25, 5, 28, W[3])
    vline(img, 2, 25, 28, W[0])
    hline(img, 2, 5, 28, W[0])
    px(img, 3, 26, W[4])
    px(img, 4, 27, Y[4])

    rect(img, 42, 25, 45, 28, W[2])
    vline(img, 45, 25, 28, W[0])
    hline(img, 42, 45, 28, W[0])
    px(img, 43, 26, W[3])
    px(img, 43, 27, Y[3])

    # Brass hinges on center vertical spine + open brass clasps on outer sides
    for hy in (15, 22):
        px(img, 23, hy, Y[4])
        px(img, 24, hy, Y[2])
        px(img, 23, hy + 1, Y[3])
        px(img, 24, hy + 1, Y[1])

    # Outer left open brass clasp (x=1..2, y=18..20)
    px(img, 1, 18, Y[1])
    px(img, 1, 19, Y[3])
    px(img, 1, 20, Y[0])
    px(img, 2, 18, Y[4])
    px(img, 2, 19, Y[3])
    px(img, 2, 20, Y[1])

    # Outer right open brass clasp (x=45..46, y=18..20)
    px(img, 45, 18, Y[3])
    px(img, 45, 19, Y[2])
    px(img, 45, 20, Y[1])
    px(img, 46, 18, Y[1])
    px(img, 46, 19, Y[2])
    px(img, 46, 20, Y[0])

    # --- Interior Cavities (Left: x=5..21, Right: x=26..42, y=12..26) ---
    for x0, x1 in ((5, 21), (26, 42)):
        # Recessed fabric lining back wall (y=12..23)
        for y in range(12, 24):
            for x in range(x0, x1 + 1):
                if y == 12:
                    c = M[0]
                elif y == 13:
                    c = M[1]
                else:
                    c = M[1] if ((x - x0) % 4 == 0) else M[2]
                px(img, x, y, c)
        # Left inner sidewall of compartment (blocked from top-left light)
        for y in range(13, 25):
            px(img, x0, y, M[0] if y == 13 else M[1])
            px(img, x0 + 1, y, M[1])
        # 3/4 Interior floor plane (y=24..26)
        hline(img, x0 + 2, x1, 24, M[1])
        hline(img, x0 + 1, x1, 25, M[3])
        hline(img, x0, x1, 26, M[2])
        px(img, x0, 25, M[1])

    # --- Left Half Contents: Three Cream Plates Tucked In (x=5..21, y=13..25) ---
    # Draw back-right plate first, middle second, front-left last so all 3 overlap crisply
    plate_centers = [(17, 19), (13, 19), (9, 19)]
    for cx, cy in plate_centers:
        for dy in range(-5, 7):
            for dx in range(-4, 5):
                d = (dx / 4.25) ** 2 + (dy / 5.75) ** 2
                if d <= 1.0:
                    x, y = cx + dx, cy + dy
                    if 5 <= x <= 21 and 13 <= y <= 25:
                        if d >= 0.72:
                            # Crisp plate rim outline (cream[0] separates adjacent plates)
                            if dx >= 1 or dy >= 2:
                                c = C[0]
                            elif dx + dy <= -3:
                                c = C[2]
                            else:
                                c = C[1]
                        elif d >= 0.36:
                            # Raised glossy cream rim (top-left lit)
                            if dx + dy <= -2:
                                c = C[6]
                            elif dx + dy <= 1:
                                c = C[5]
                            else:
                                c = C[4]
                        else:
                            # Concave dish recess (inverted inner rim shading)
                            if dx + dy <= -1:
                                c = C[3]
                            elif dx + dy <= 1:
                                c = C[4]
                            else:
                                c = C[5]
                        px(img, x, y, c)

    # Contact shadow of plates on compartment floor
    hline(img, 7, 20, 26, M[1])

    # Horizontal brown leather/wood keeper strap tucking the three plates in (y=22..23)
    for x in range(5, 22):
        # Subtle shadow directly below strap at y=24 where plates continue
        r0, g0, b0, a0 = img.getpixel((x, 24))
        if (r0, g0, b0) in (C[3][:3], C[4][:3], C[5][:3], C[6][:3]):
            px(img, x, 24, C[1])
    hline(img, 5, 21, 21, W[0])
    hline(img, 5, 21, 22, W[5])
    hline(img, 5, 21, 23, W[3])
    # Brass rivets & center buckle on keeper strap
    px(img, 5, 22, Y[4])
    px(img, 5, 23, W[0])
    px(img, 21, 22, Y[3])
    px(img, 21, 23, W[0])
    px(img, 13, 22, Y[5])
    px(img, 14, 22, Y[3])
    px(img, 13, 23, Y[2])
    px(img, 14, 23, Y[1])

    # --- Right Half Contents: Plump Blue Kettle Filling the Compartment (x=26..42, y=13..26) ---
    # Floor shadow under kettle base
    hline(img, 29, 40, 26, M[0])

    # Arched steel/iron bail handle over top of kettle (y=13..17)
    hline(img, 32, 37, 13, S[0])
    hline(img, 33, 36, 13, S[5])
    px(img, 32, 13, S[2])
    px(img, 37, 13, S[1])
    hline(img, 33, 36, 14, S[1])
    # Left bail wire
    px(img, 31, 14, S[4])
    px(img, 30, 15, S[3])
    px(img, 30, 16, S[1])
    px(img, 30, 17, S[0])
    # Right bail wire
    px(img, 38, 14, S[2])
    px(img, 39, 15, S[2])
    px(img, 39, 16, S[1])
    px(img, 39, 17, S[0])

    # Curved gooseneck spout on left of kettle (x=26..30, y=17..23)
    spout_outline = [
        (26, 17), (27, 17), (28, 17),
        (26, 18), (28, 18),
        (26, 19), (29, 19),
        (27, 20), (29, 20),
        (27, 21), (27, 22), (28, 23),
    ]
    for sx, sy in spout_outline:
        px(img, sx, sy, B[0])
    # Lit spout core
    px(img, 27, 18, B[5])
    px(img, 27, 19, B[4])
    px(img, 28, 19, B[3])
    px(img, 28, 20, B[4])
    px(img, 28, 21, B[4])
    px(img, 29, 21, B[3])
    px(img, 28, 22, B[3])
    px(img, 29, 22, B[2])

    # Plump blue enamel kettle belly (x=29..41, y=17..25)
    row_spans = {
        17: (31, 38),
        18: (30, 39),
        19: (29, 40),
        20: (29, 41),
        21: (29, 41),
        22: (29, 41),
        23: (29, 41),
        24: (30, 40),
        25: (31, 39),
    }
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            if y == 25 or x == x0 or x == x1:
                # Preserve smooth blend into spout on lower-left
                if x == x0 and y in (20, 21, 22):
                    px(img, x, y, B[3])
                else:
                    px(img, x, y, B[0])
            else:
                dist_tl = math.hypot((x - 32.0), (y - 19.5) * 1.15)
                if dist_tl < 1.8:
                    c = B[5]
                elif dist_tl < 3.8:
                    c = B[4]
                elif dist_tl < 6.0:
                    c = B[3]
                elif dist_tl < 7.8:
                    c = B[2]
                else:
                    c = B[1]
                px(img, x, y, c)

    # 3/4 Top-down recessed kettle lid (x=31..38, y=16..18)
    hline(img, 32, 37, 16, B[0])
    px(img, 31, 17, B[0])
    px(img, 38, 17, B[0])
    hline(img, 32, 34, 17, B[4])
    hline(img, 35, 37, 17, B[3])
    hline(img, 32, 37, 18, B[1])
    px(img, 33, 18, S[4])
    px(img, 34, 18, S[3])

    # Brass lid knob at center (x=34..35, y=15..16)
    px(img, 34, 15, Y[5])
    px(img, 35, 15, Y[3])
    px(img, 34, 16, Y[2])
    px(img, 35, 16, Y[1])

    return img


def draw_horseshoe_bread_oven():
    """32x32: Squat black iron oven curving around a deep U-shaped gap,
    with a golden horseshoe loaf visible through its open front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    K = PAL["kuro"]
    O = PAL["orange"]
    Y = PAL["yellow"]
    BR = PAL["brick"]
    CR = PAL["cream"]
    A = PAL["asphalt"]

    def in_horseshoe_top(x, yp):
        # Plan footprint for yp in 5..15, x in 2..29
        if x < 2 or x > 29 or yp < 5 or yp > 15:
            return False
        # Outer horseshoe curve
        if yp >= 9:
            outer = ((x - 15.5) / 14.1) ** 2 + ((yp - 9.0) / 6.3) ** 2 <= 1.0
        else:
            if yp == 5:
                outer = (4 <= x <= 9) or (22 <= x <= 27)
            else:
                outer = (3 <= x <= 10) or (21 <= x <= 28)
        if not outer:
            return False

        # Deep central U-shaped gap opening toward the back (yp=5..11)
        if yp <= 8:
            in_gap = 11 <= x <= 20
        elif yp == 9:
            in_gap = 11 <= x <= 20
        elif yp == 10:
            in_gap = 12 <= x <= 19
        elif yp == 11:
            in_gap = 13 <= x <= 18
        else:
            in_gap = False
        return not in_gap

    # Contact shadow under front base & rear side wings (leaving center U-gap transparent)
    for x in range(4, 28):
        px(img, x, 28, A[0])
    for x in range(6, 26):
        px(img, x, 29, A[1])
    hline(img, 4, 9, 19, A[1])
    hline(img, 22, 27, 19, A[1])

    # Precompute top mask
    top_mask = {
        (x, yp)
        for yp in range(5, 16)
        for x in range(2, 30)
        if in_horseshoe_top(x, yp)
    }

    # Extrude squat iron body vertically by H=12 px (back-to-front painter's algorithm)
    height_px = 12
    for yp in range(5, 16):
        for x in range(2, 30):
            if (x, yp) not in top_mask:
                continue
            for dy in range(height_px, 0, -1):
                ys = yp + dy
                # Check if this pixel is on an outer/inner vertical wall
                left_edge = (x - 1, yp) not in top_mask
                right_edge = (x + 1, yp) not in top_mask
                bottom_edge = dy == height_px

                if bottom_edge:
                    c = K[0]
                elif x <= 3 or x >= 28:
                    c = K[0]
                elif 10 <= x <= 13 and right_edge and yp <= 11:
                    # Left inner cliff wall of U-gap (faces right, away from top-left light)
                    c = K[0] if dy >= 5 else K[1]
                elif 18 <= x <= 21 and left_edge and yp <= 11:
                    # Right inner cliff wall of U-gap (faces left, catches top-left light!)
                    if dy <= 2:
                        c = K[3]
                    elif dy <= 4:
                        c = K[2]
                    else:
                        c = K[1]
                else:
                    # Front/outer curved cast-iron wall shaded left-to-right
                    if x <= 6:
                        c = K[4] if x in (4, 5) else K[3]
                    elif x <= 14:
                        c = K[3]
                    elif x <= 22:
                        c = K[2]
                    else:
                        c = K[1]
                px(img, x, ys, c)

    # Render the clearly visible 3/4 Top Plane of the horseshoe oven (yp = 5..15)
    for (x, yp) in sorted(top_mask):
        n_up = (x, yp - 1) in top_mask
        n_dn = (x, yp + 1) in top_mask
        n_lt = (x - 1, yp) in top_mask
        n_rt = (x + 1, yp) in top_mask

        if not n_up:
            # Back outline or bottom inner curve of U-gap
            if 12 <= x <= 19 and yp >= 10:
                # Front-facing inner lip of the U-gap catches light
                c = K[5] if x <= 16 else K[4]
            else:
                c = K[0]
        elif not n_lt:
            if x >= 18 and yp <= 11:
                # Right arm's inner U-rim outline + bevel
                c = K[0]
            else:
                c = K[0]
        elif not n_rt:
            c = K[0]
        elif not n_dn:
            # Front top rim where top plane meets curved front wall: bright metallic bevel
            if x <= 14:
                c = K[6]
            elif x <= 22:
                c = K[5]
            else:
                c = K[4]
        else:
            # Interior of cast-iron top deck
            # Add inner bevel highlights just inside left/top edges
            if (x - 1, yp) in top_mask and (x - 2, yp) not in top_mask and x < 10:
                c = K[5]
            elif (x, yp - 1) in top_mask and (x, yp - 2) not in top_mask and yp <= 7:
                c = K[4] if x < 16 else K[3]
            elif (x - 1, yp) in top_mask and (x - 2, yp) not in top_mask and x >= 19 and yp <= 11:
                c = K[4]
            else:
                c = K[3] if (x + yp < 27) else K[2]
        px(img, x, yp, c)

    # Subtle recessed iron seam & specular rivets on the horseshoe top plate
    for rx, ry in ((6, 7), (6, 10), (10, 13), (21, 13), (25, 7), (25, 10)):
        px(img, rx, ry, K[5] if rx < 18 else K[4])
    vline(img, 7, 7, 11, K[2])
    vline(img, 24, 7, 11, K[1])

    # Squat cast-iron side carry handles (x=1..2 and x=29..30, y=15..17)
    px(img, 1, 15, K[0])
    px(img, 2, 15, K[5])
    px(img, 1, 16, K[3])
    px(img, 1, 17, K[0])
    px(img, 2, 17, K[0])

    px(img, 29, 15, K[3])
    px(img, 30, 15, K[0])
    px(img, 30, 16, K[1])
    px(img, 29, 17, K[0])
    px(img, 30, 17, K[0])

    # Squat cast-iron front feet under curved base
    rect(img, 5, 26, 7, 28, K[0])
    px(img, 6, 26, K[3])
    px(img, 6, 27, K[2])

    rect(img, 24, 26, 26, 28, K[0])
    px(img, 25, 26, K[2])
    px(img, 25, 27, K[1])

    # --- Wide Open Front Oven Mouth (x=6..25, y=17..26) ---
    # Upper arched lintel lip & rivets above mouth
    for rx in (8, 13, 18, 23):
        px(img, rx, 16 if 10 <= rx <= 21 else 15, K[5] if rx < 18 else K[4])

    for x in range(6, 26):
        y_top = 17 if (9 <= x <= 22) else 18
        y_bot = 25 if (8 <= x <= 23) else 24

        # Dark iron upper arch lip
        px(img, x, y_top - 1, K[0])

        # Deep warm oven cavity interior
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                px(img, x, y, K[0] if (x in (6, 25)) else BR[0])
            elif y <= y_top + 2:
                px(img, x, y, O[0] if (10 <= x <= 21) else BR[0])
            else:
                # Oven hearth floor inside cavity
                px(img, x, y, K[1] if (x <= 8 or x >= 23) else O[0])

        # Heavy protruding cast-iron hearth shelf lip below mouth
        px(img, x, y_bot + 1, K[4] if x <= 16 else K[3])
        px(img, x, y_bot + 2, K[0])

    # Side iron frame inner outlines of open mouth
    vline(img, 5, 18, 25, K[0])
    vline(img, 26, 18, 25, K[0])

    # --- Golden Horseshoe Loaf Inside the Open Front (x=8..23, y=19..25) ---
    # Two rear bread horns curving back around a dark central U-hollow (x=12..19, y=18..21)
    # Left horn (x=8..11, y=19..22)
    hline(img, 9, 10, 19, O[3])
    px(img, 8, 19, O[1])
    px(img, 11, 19, O[0])

    px(img, 8, 20, O[2])
    px(img, 9, 20, Y[4])
    px(img, 10, 20, O[4])
    px(img, 11, 20, O[1])

    px(img, 8, 21, O[2])
    px(img, 9, 21, Y[4])
    px(img, 10, 21, Y[3])
    px(img, 11, 21, O[1])

    # Right horn (x=20..23, y=19..22)
    px(img, 20, 19, O[0])
    hline(img, 21, 22, 19, O[3])
    px(img, 23, 19, O[1])

    px(img, 20, 20, O[3])
    px(img, 21, 20, Y[4])
    px(img, 22, 20, O[3])
    px(img, 23, 20, O[1])

    px(img, 20, 21, O[3])
    px(img, 21, 21, Y[3])
    px(img, 22, 21, O[3])
    px(img, 23, 21, O[1])

    # Keep central hollow between horns dark (x=12..19, y=19..21) with warm ember rim
    hline(img, 12, 19, 19, BR[0])
    hline(img, 12, 19, 20, O[0])
    hline(img, 12, 19, 21, O[1])
    hline(img, 13, 18, 21, O[0])

    # Plump golden front arch of the horseshoe loaf (x=8..23, y=22..25)
    # y=22: upper curved shoulder of front arch
    px(img, 8, 22, O[2])
    hline(img, 9, 15, 22, Y[4])
    hline(img, 16, 21, 22, Y[3])
    px(img, 22, 22, O[3])
    px(img, 23, 22, O[1])

    # y=23: bright golden-baked top crown
    px(img, 8, 23, O[3])
    hline(img, 9, 14, 23, Y[5])
    hline(img, 15, 19, 23, Y[4])
    hline(img, 20, 22, 23, O[4])
    px(img, 23, 23, O[2])

    # y=24: warm golden-amber rounded front belly
    px(img, 8, 24, O[1])
    hline(img, 9, 15, 24, O[4])
    hline(img, 16, 21, 24, O[3])
    px(img, 22, 24, O[2])
    px(img, 23, 24, O[1])

    # y=25: toasted bottom crust resting on iron hearth
    px(img, 8, 25, O[0])
    hline(img, 9, 15, 25, O[2])
    hline(img, 16, 22, 25, O[1])
    px(img, 23, 25, O[0])

    # Pale baker's score slashes across the golden horseshoe loaf
    px(img, 10, 22, CR[5])
    px(img, 11, 23, O[5])
    px(img, 15, 22, CR[5])
    px(img, 16, 23, O[5])
    px(img, 20, 22, CR[5])
    px(img, 21, 23, O[5])

    return img


def draw_rush_backrest():
    """32x32: Three fat rush rolls forming a triangular backrest
    on a short green seat mat, with their spiral ends facing the near side."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ST = PAL["straw"]
    G = PAL["green"]
    MO = PAL["moss"]
    FO = PAL["foliage"]
    LA = PAL["lawn"]
    A = PAL["asphalt"]

    # Contact shadow under the short green seat mat
    hline(img, 3, 29, 29, A[0])
    px(img, 2, 29, A[1])
    px(img, 30, 29, A[1])

    # --- Short Green Seat Mat in 3/4 Top-Down View (x=2..29, y=15..28) ---
    # Slight 1px perspective taper at rear rows y=15..17
    for y in range(15, 29):
        lx = 3 if y <= 17 else 2
        rx = 28 if y <= 17 else 29

        if y == 15 or y == 28:
            hline(img, lx, rx, y, G[0])
        elif y == 27:
            # Front vertical thickness of the woven green mat + cloth trim
            px(img, lx, y, G[0])
            for x in range(lx + 1, rx):
                px(img, x, y, G[2] if x < 17 else G[1])
            px(img, rx, y, G[0])
        elif y == 16:
            # Back green cloth binding border
            px(img, lx, y, G[0])
            hline(img, lx + 1, rx - 1, y, G[3])
            px(img, rx, y, G[0])
        elif y == 26:
            # Front top cloth binding border
            px(img, lx, y, G[0])
            for x in range(lx + 1, rx):
                px(img, x, y, G[3] if x < 12 else G[2])
            px(img, rx, y, G[0])
        else:
            # Mat outlines + cloth side borders + woven green rush interior
            px(img, lx, y, G[0])
            px(img, lx + 1, y, G[3] if y < 23 else G[2])
            px(img, rx - 1, y, G[2] if y < 21 else G[1])
            px(img, rx, y, G[0])

            for x in range(lx + 2, rx - 1):
                # Woven tatami reed cells on exposed short green seat area
                if x == 7:
                    # Vertical tatami warp stitch line
                    c = FO[2] if (y % 2 == 0) else FO[1]
                else:
                    cell = ((x // 2) + y) % 3
                    if cell == 0:
                        c = MO[4] if x < 10 else MO[3]
                    elif cell == 1:
                        c = MO[3]
                    else:
                        c = LA[2]
                px(img, x, y, c)

    # Soft cast shadow thrown onto the green seat mat left of & beneath the rush rolls
    for y in range(18, 26):
        px(img, 9, y, MO[2] if y < 21 else FO[1])
        px(img, 10, y, FO[1])
    hline(img, 10, 27, 25, FO[1])
    hline(img, 11, 27, 26, G[1])

    # --- Helper Functions for Fat Rush Rolls (Cylinders + Near-Side Spiral Ends) ---
    spiral_groove = [
        (0, 0), (1, 0), (1, 1), (0, 2), (-1, 2),
        (-2, 1), (-2, 0), (-2, -1), (-1, -2), (0, -2),
        (1, -2), (2, -1), (3, 0), (3, 1), (2, 2),
    ]
    spiral_highlight = [
        (0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (2, 0), (1, -1),
    ]

    def draw_rush_cylinder_body(cx, front_cy, depth_z):
        # Extrude receding rush cylinder straight back (strict 3/4 top-down)
        for z in range(depth_z, 0, -1):
            cy = front_cy - z
            is_rear_cap = (z == depth_z)
            is_cord = z in (2, 5)
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    r2 = dx * dx + dy * dy
                    if r2 > 20:
                        continue
                    x, y = cx + dx, cy + dy
                    if is_rear_cap and r2 >= 12:
                        c = ST[0]
                    elif dx == -4 or dx == 4 or r2 >= 16:
                        c = MO[0] if is_cord else ST[0]
                    elif is_cord:
                        # Woven dark olive rush/cord binding band wrapping cylinder
                        if dx <= -1:
                            c = MO[4] if dy <= -1 else MO[3]
                        elif dx <= 1:
                            c = MO[2]
                        else:
                            c = MO[1]
                    else:
                        # Longitudinal rush reed fibers with top-left lighting
                        grain = (z + dx) % 3
                        if dx <= -2:
                            c = ST[5] if (dy <= 0 and grain != 0) else ST[4]
                        elif dx <= 0:
                            c = ST[4] if grain != 1 else ST[3]
                        elif dx <= 2:
                            c = ST[3] if dy <= -1 else ST[2]
                        else:
                            c = ST[1]
                    px(img, x, y, c)

    def draw_rush_spiral_face(cx, cy):
        # Circular near-side cross-section (9x9 disk)
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                r2 = dx * dx + dy * dy
                if r2 > 20:
                    continue
                x, y = cx + dx, cy + dy
                if r2 >= 16 or abs(dx) == 4 or abs(dy) == 4:
                    c = ST[0]
                elif r2 >= 14:
                    c = ST[4] if (dx + dy <= -1) else ST[2]
                else:
                    if dx + dy <= -1:
                        c = ST[4]
                    elif dx + dy <= 2:
                        c = ST[3]
                    else:
                        c = ST[2]
                px(img, x, y, c)

        # Crisp bright rush coil ridge inside spiral
        for dx, dy in spiral_highlight:
            px(img, cx + dx, cy + dy, ST[5])

        # Tight non-merging 15-pixel Archimedes spiral groove
        for i, (dx, dy) in enumerate(spiral_groove):
            if i <= 1 or i >= 13:
                c = ST[0]
            else:
                c = ST[1]
            px(img, cx + dx, cy + dy, c)

    # 1) Bottom two fat rush rolls resting side-by-side on the green seat mat
    # Left roll center (15, 21), Right roll center (23, 21) -> exact midpoint = 19
    draw_rush_cylinder_body(15, 21, 6)
    draw_rush_cylinder_body(23, 21, 6)
    draw_rush_spiral_face(15, 21)
    draw_rush_spiral_face(23, 21)

    # Crevice shadow where top roll nestles onto the two bottom rolls
    hline(img, 15, 23, 18, ST[0])

    # 2) Top-center fat rush roll completing the triangular backrest (center 19, 14)
    # Cylinder top reaches y = 14 - 7 - 4 = 3 (~27% top plane above front spiral!)
    draw_rush_cylinder_body(19, 14, 7)
    draw_rush_spiral_face(19, 14)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-cupboard-suitcase", (48, 32), draw_cupboard_suitcase()),
        ("fa-camp-horseshoe-bread-oven", (32, 32), draw_horseshoe_bread_oven()),
        ("fa-camp-rush-backrest", (32, 32), draw_rush_backrest()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()