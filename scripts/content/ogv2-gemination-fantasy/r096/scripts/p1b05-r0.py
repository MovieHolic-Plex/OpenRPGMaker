import math
import os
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}
TRANSPARENT = (0, 0, 0, 0)


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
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


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: illegal color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def build_cauldrons_on_edge():
    """48x32: Two black cauldrons sit on edge in notched oak rails."""
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    W = PAL["wood"]
    K = PAL["kuro"]
    INK = PAL["ink"]
    PAV = PAL["pavement"]

    # 1. Soft opaque ground contact shadow
    hline(img, 3, 44, 29, PAV[0])
    hline(img, 5, 42, 29, INK[0])
    hline(img, 7, 40, 29, K[0])
    hline(img, 8, 20, 30, INK[0])
    hline(img, 27, 39, 30, INK[0])

    # 2. Back notched oak rail (x=2..45, y=11..19)
    hline(img, 3, 44, 11, W[0])
    vline(img, 2, 12, 27, W[0])
    vline(img, 45, 12, 27, W[0])

    for x in range(3, 45):
        # Curved rear notches centered at x=14 and x=33
        n_depth = 0
        for cx in (14.0, 33.0):
            dx = abs(x - cx)
            if dx <= 6.0:
                n_depth = max(n_depth, int(round(3.0 * math.sqrt(1.0 - (dx / 6.5) ** 2))))
        top_y = 12 + n_depth
        put(img, x, top_y - 1, W[0])
        put(img, x, top_y, W[6] if x < 24 else W[5])
        if top_y + 1 <= 15:
            put(img, x, top_y + 1, W[5] if (x % 5 != 0) else W[4])
        if top_y + 2 <= 16:
            put(img, x, top_y + 2, W[4])
        for fy in range(max(15, top_y + 2), 19):
            put(img, x, fy, W[3] if fy < 18 else W[2])
        put(img, x, 19, W[0])

    # Dark floor recess between back rail and front rail
    fill_rect(img, 7, 19, 40, 20, INK[0])

    # Side oak end-ties joining back rail and front rail in 3/4 view
    fill_rect(img, 3, 12, 6, 21, W[5])
    vline(img, 3, 12, 21, W[6])
    vline(img, 5, 13, 20, W[4])
    vline(img, 6, 15, 20, W[3])
    vline(img, 7, 15, 20, W[0])

    fill_rect(img, 41, 12, 44, 21, W[4])
    vline(img, 40, 15, 20, W[0])
    vline(img, 42, 13, 20, W[5])
    vline(img, 44, 13, 21, W[3])

    # 3. Left Cauldron (x=5..23, y=2..24): tilted on edge, showing deep round mouth
    # Side cast-iron lug ears
    fill_rect(img, 5, 10, 7, 14, K[0])
    put(img, 6, 11, K[5])
    put(img, 6, 12, K[4])
    put(img, 6, 13, K[2])

    fill_rect(img, 21, 10, 23, 14, K[0])
    put(img, 22, 11, K[3])
    put(img, 22, 12, K[2])
    put(img, 22, 13, K[1])

    # Upper/rear bulbous dome of left cauldron (visible 3/4 top plane)
    dcx, dcy, drx, dry = 14.0, 11.0, 7.6, 8.6
    for y in range(2, 20):
        for x in range(6, 23):
            nx = (x - dcx) / drx
            ny = (y - dcy) / dry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                # Check if neighbors are outside for 1px outline
                edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    enx = (x + ox - dcx) / drx
                    eny = (y + oy - dcy) / dry
                    if enx * enx + eny * eny > 1.0:
                        edge = True
                        break
                if edge:
                    put(img, x, y, K[0])
                else:
                    nz = math.sqrt(max(0.0, 1.0 - d2))
                    dot = -0.55 * nx - 0.62 * ny + 0.56 * nz
                    if dot > 0.72:
                        col = K[6]
                    elif dot > 0.50:
                        col = K[5]
                    elif dot > 0.25:
                        col = K[4]
                    elif dot > 0.0:
                        col = K[3]
                    elif dot > -0.25:
                        col = K[2]
                    else:
                        col = K[1]
                    put(img, x, y, col)

    # Specular sheen on left cauldron top-left dome
    put(img, 11, 4, K[6])
    put(img, 12, 4, K[6])
    put(img, 10, 5, K[6])

    # Flared rolled iron rim & deep round mouth facing viewer-front (3/4 view)
    mcx, mcy = 14.0, 16.3
    orx, ory = 7.1, 6.7
    irx, iry = 4.9, 4.5
    for y in range(8, 25):
        for x in range(6, 23):
            onx = (x - mcx) / orx
            ony = (y - mcy) / ory
            od2 = onx * onx + ony * ony

            # Subtle dark neck collar just behind the upper rolled lip
            if 1.0 < od2 <= 1.24 and y <= 14:
                if img.getpixel((x, y))[3] == 255 and img.getpixel((x, y)) != K[0]:
                    put(img, x, y, K[1] if y >= 10 else K[2])
                continue

            if od2 <= 1.0:
                inx = (x - mcx) / irx
                iny = (y - mcy) / iry
                id2 = inx * inx + iny * iny

                # Outer edge of rolled rim
                outer_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    enx = (x + ox - mcx) / orx
                    eny = (y + oy - mcy) / ory
                    if enx * enx + eny * eny > 1.0:
                        outer_edge = True
                        break

                if outer_edge:
                    # Dark crease along upper neck, kuro[0] silhouette on lower/side rim
                    put(img, x, y, K[1] if y <= 11 else K[0])
                elif id2 > 1.0:
                    # Rolled iron lip torus
                    angle_light = -0.65 * onx - 0.70 * ony
                    if angle_light > 0.58:
                        put(img, x, y, K[6])
                    elif angle_light > 0.22:
                        put(img, x, y, K[5])
                    elif angle_light > -0.15:
                        put(img, x, y, K[4])
                    elif angle_light > -0.50:
                        put(img, x, y, K[3])
                    else:
                        put(img, x, y, K[2])
                else:
                    # Deep round cavernous interior
                    inner_edge = False
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        enx = (x + ox - mcx) / irx
                        eny = (y + oy - mcy) / iry
                        if enx * enx + eny * eny > 1.0:
                            inner_edge = True
                            break
                    if inner_edge:
                        put(img, x, y, K[0])
                    else:
                        # Deep upper-left shadow, subtle concave bounce on lower-right bowl wall
                        depth_bounce = 0.60 * inx + 0.65 * iny
                        if depth_bounce > 0.58:
                            put(img, x, y, K[3])
                        elif depth_bounce > 0.25:
                            put(img, x, y, K[2])
                        elif depth_bounce > -0.08:
                            put(img, x, y, K[1])
                        else:
                            put(img, x, y, K[0])

    # Crisp rim highlights on top-left rolled lip
    put(img, 11, 10, K[7])
    put(img, 12, 10, K[7])
    put(img, 10, 11, K[6])

    # 4. Right Cauldron (x=25..41, y=2..24): turned opposite way, showing belly & 3 stubby feet
    # Rear rolled rim peeking at top-back (y=2..6)
    rcx, rcy, rrx, rry = 33.0, 5.2, 5.3, 2.7
    for y in range(2, 8):
        for x in range(27, 40):
            nx = (x - rcx) / rrx
            ny = (y - rcy) / rry
            if nx * nx + ny * ny <= 1.0:
                edge = any(
                    ((x + ox - rcx) / rrx) ** 2 + ((y + oy - rcy) / rry) ** 2 > 1.0
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if edge:
                    put(img, x, y, K[0])
                else:
                    put(img, x, y, K[5] if x <= 32 else (K[4] if x <= 35 else K[3]))

    # Side handle lug ears peeking behind upper belly
    fill_rect(img, 25, 8, 27, 12, K[0])
    put(img, 26, 9, K[5])
    put(img, 26, 10, K[3])
    fill_rect(img, 39, 8, 41, 12, K[0])
    put(img, 40, 9, K[3])
    put(img, 40, 10, K[1])

    # Main spherical cast-iron belly
    bcx, bcy, brx, bry = 33.0, 14.3, 7.6, 9.4
    for y in range(4, 25):
        for x in range(25, 42):
            nx = (x - bcx) / brx
            ny = (y - bcy) / bry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                edge = any(
                    ((x + ox - bcx) / brx) ** 2 + ((y + oy - bcy) / bry) ** 2 > 1.0
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if edge:
                    put(img, x, y, K[0] if y > 5 else K[1])
                else:
                    nz = math.sqrt(max(0.0, 1.0 - d2))
                    dot = -0.55 * nx - 0.60 * ny + 0.58 * nz
                    if dot > 0.74:
                        col = K[6]
                    elif dot > 0.52:
                        col = K[5]
                    elif dot > 0.26:
                        col = K[4]
                    elif dot > 0.0:
                        col = K[3]
                    elif dot > -0.26:
                        col = K[2]
                    else:
                        col = K[1]
                    put(img, x, y, col)

    # Top-left highlight glint & subtle foundry waist rib on belly
    put(img, 30, 8, K[7])
    put(img, 31, 8, K[6])
    for x in range(27, 40):
        rib_y = 10 + int(round(1.3 * ((x - 33.0) / 6.0) ** 2))
        if img.getpixel((x, rib_y)) not in (K[0], TRANSPARENT):
            put(img, x, rib_y, K[2] if x > 34 else K[3])
            put(img, x, rib_y + 1, K[5] if x <= 33 else K[4])

    # Three stubby splayed cast-iron feet protruding from the belly
    # Foot 1: upper-left stubby foot (x=27..30, y=12..15)
    fill_rect(img, 27, 12, 30, 15, K[0])
    put(img, 31, 14, K[0])
    put(img, 31, 15, K[0])
    put(img, 29, 16, K[0])
    put(img, 30, 16, K[0])
    put(img, 28, 13, K[7])
    put(img, 29, 13, K[6])
    put(img, 28, 14, K[5])
    put(img, 29, 14, K[4])

    # Foot 2: upper-right stubby foot (x=36..39, y=12..15)
    fill_rect(img, 36, 12, 39, 15, K[0])
    put(img, 39, 16, K[0])
    put(img, 37, 16, K[0])
    put(img, 38, 16, K[0])
    put(img, 37, 13, K[6])
    put(img, 38, 13, K[5])
    put(img, 37, 14, K[4])
    put(img, 38, 14, K[2])

    # Foot 3: lower-center stubby foot (x=31..35, y=18..22)
    fill_rect(img, 31, 18, 35, 22, K[0])
    hline(img, 32, 34, 18, K[1])
    put(img, 35, 22, K[0])
    put(img, 32, 19, K[6])
    put(img, 33, 19, K[5])
    put(img, 34, 19, K[3])
    put(img, 32, 20, K[5])
    put(img, 33, 20, K[4])
    put(img, 34, 20, K[2])
    put(img, 32, 21, K[3])
    put(img, 33, 21, K[2])
    put(img, 34, 21, K[1])

    # 5. Front notched oak rail cradling both cauldrons (x=2..45, y=19..28)
    for x in range(3, 45):
        in_notch = False
        n_depth = 0
        notch_cx = 0.0
        for cx in (14.0, 33.0):
            dx = abs(x - cx)
            if dx <= 6.2:
                in_notch = True
                notch_cx = cx
                n_depth = int(round(5.0 * math.sqrt(max(0.0, 1.0 - (dx / 6.5) ** 2))))

        if not in_notch:
            put(img, x, 19, W[0])
            put(img, x, 20, W[5])
            put(img, x, 21, W[5] if (x % 6 != 0) else W[4])
            put(img, x, 22, W[6] if x < 34 else W[5])
            put(img, x, 23, W[4])
            put(img, x, 24, W[3])
            put(img, x, 25, W[3] if (x % 7 != 0) else W[2])
            put(img, x, 26, W[3] if x < 26 else W[2])
            put(img, x, 27, W[2])
            put(img, x, 28, W[0])
        else:
            cradle_y = 20 + n_depth  # 20..25 curved notch floor
            put(img, x, cradle_y - 1, K[0])
            # Visible beveled oak notch thickness cradling the iron cauldron
            put(img, x, cradle_y, W[6] if x > notch_cx else W[4])
            if cradle_y + 1 <= 27:
                put(img, x, cradle_y + 1, W[4] if x < notch_cx else W[3])
            for fy in range(cradle_y + 2, 28):
                put(img, x, fy, W[3] if fy < 27 else W[2])
            put(img, x, 28, W[0])

    # Oak joinery pegs on front rail ends and center pier
    for px in (5, 23, 24, 42):
        put(img, px, 24, W[5])
        put(img, px, 25, W[1])

    vline(img, 2, 12, 27, W[0])
    vline(img, 45, 12, 27, W[0])
    put(img, 2, 28, TRANSPARENT)
    put(img, 45, 28, TRANSPARENT)

    return img


def build_paired_brass_bath_taps():
    """32x32: Two swan-neck brass bath taps in a square oak block with iron-bound front edge."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    W = PAL["wood"]
    K = PAL["kuro"]
    Y = PAL["yellow"]
    INK = PAL["ink"]
    PAV = PAL["pavement"]

    # 1. Soft opaque contact shadow under the square oak block
    hline(img, 3, 28, 29, PAV[0])
    hline(img, 4, 27, 29, K[0])
    hline(img, 5, 26, 30, INK[0])

    # 2. Square Oak Block in 3/4 top-down perspective (x=2..29, y=13..28)
    # Top plane of oak block (y=13..19)
    hline(img, 3, 28, 13, W[0])
    vline(img, 2, 14, 19, W[0])
    vline(img, 29, 14, 19, W[0])
    fill_rect(img, 3, 14, 28, 19, W[5])

    # Top-left lighting bevel & warm wood grain on oak top plane
    hline(img, 3, 21, 14, W[6])
    vline(img, 3, 14, 18, W[6])
    vline(img, 28, 14, 19, W[4])
    hline(img, 4, 27, 16, W[4])
    for gx, gy in ((6, 15), (7, 15), (15, 15), (16, 15), (24, 15), (8, 18), (9, 18), (16, 18)):
        put(img, gx, gy, W[4])
    for gx, gy in ((5, 17), (6, 17), (14, 14), (15, 14)):
        put(img, gx, gy, W[6])

    # Cast shadows from both tap bases onto oak top plane
    fill_rect(img, 12, 17, 15, 19, W[3])
    put(img, 14, 18, W[2])
    fill_rect(img, 20, 17, 24, 19, W[3])
    put(img, 22, 18, W[2])

    # Lower front vertical face of oak block below the iron edge binding (y=25..28)
    vline(img, 2, 25, 27, W[0])
    vline(img, 29, 25, 27, W[0])
    hline(img, 3, 28, 28, W[0])
    hline(img, 3, 28, 25, W[2])  # 1px shadow directly beneath iron binding
    for x in range(3, 29):
        put(img, x, 26, W[4] if x < 17 else W[3])
        put(img, x, 27, W[3] if x < 14 else W[2])
    for gx in (7, 11, 16, 20, 24):
        put(img, gx, 26, W[2])

    # 3. Front Edge Bound in Black Iron (angle-iron top flange y=20..21 + front strap y=22..24 + corner clasps)
    vline(img, 2, 20, 28, K[0])
    vline(img, 29, 20, 28, K[0])

    # Top lip of black-iron edge binding
    hline(img, 3, 28, 20, K[2])
    for rx in (6, 12, 19, 25):
        put(img, rx, 20, K[4])
    # Bright 90-degree front corner edge of black-iron binding
    hline(img, 3, 18, 21, K[6])
    hline(img, 19, 28, 21, K[5])
    hline(img, 4, 8, 21, K[7])

    # Front vertical face of black-iron binding
    hline(img, 3, 18, 22, K[4])
    hline(img, 19, 28, 22, K[3])
    hline(img, 3, 16, 23, K[3])
    hline(img, 17, 28, 23, K[2])
    hline(img, 3, 28, 24, K[0])

    # Forged rivets along front black-iron band
    for rx in (6, 12, 19, 25):
        put(img, rx, 22, K[6])
        put(img, rx, 23, K[1])

    # Wrapped black-iron corner clasps down left & right front corners
    vline(img, 3, 25, 27, K[3])
    vline(img, 4, 25, 27, K[0])
    put(img, 3, 28, K[0])
    vline(img, 27, 25, 27, K[0])
    vline(img, 28, 25, 27, K[2])
    put(img, 28, 28, K[0])

    # 4. Paired Swan-Neck Brass Bath Taps (thick spouts curling outward above iron-bound front edge)
    # Explicit pixel maps with top-left lighting for crisp 4px tubes & clear arch negative space
    # Legend: '.' = skip, '0'..'5' = PAL["yellow"][0..5]
    left_tap_rows = {
        2:  "......00000....",
        3:  ".....0555440...",
        4:  "....055433320..",
        5:  "....054300320..",
        6:  "....05420.0420.",
        7:  "....05320.0420.",
        8:  "...05430..0420.",
        9:  "...05420..0420.",
        10: "..05430...0420.",
        11: "..05420...0530.",
        12: ".05430...054340",
        13: ".05420...043220",
        14: ".055320...0420.",
        15: ".045420..04320.",
        16: "..0000..0543210",
        17: "........0432210",
        18: ".........00000.",
    }

    right_tap_rows = {
        2:  "....00000......",
        3:  "...0554430.....",
        4:  "..054333430....",
        5:  "..043004320....",
        6:  ".0430.04320....",
        7:  ".0420.04320....",
        8:  ".0420..04320...",
        9:  ".0420..04320...",
        10: ".0420...04320..",
        11: ".0530...04320..",
        12: "054330...04320.",
        13: "042210...04320.",
        14: ".0420...045320.",
        15: ".04320..034310.",
        16: "0543210..0000..",
        17: "0432210........",
        18: ".00000.........",
    }

    for y, row in left_tap_rows.items():
        for i, ch in enumerate(row):
            if ch != ".":
                put(img, i, y, Y[int(ch)])

    for y, row in right_tap_rows.items():
        for i, ch in enumerate(row):
            if ch != ".":
                put(img, 17 + i, y, Y[int(ch)])

    # Dark recessed nozzle mouths at the bottom of both outward-curled spouts
    put(img, 3, 16, K[0])
    put(img, 4, 16, K[0])
    put(img, 27, 16, K[0])
    put(img, 28, 16, K[0])

    return img


def build_iron_harrow():
    """48x32: Squat triangular iron harrow upside down with rows of blunt square teeth & towing loop."""
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    KW = PAL["kawara"]
    KR = PAL["kuro"]
    INK = PAL["ink"]
    PAV = PAL["pavement"]

    def y_back(x):
        return int(round(8.0 + (x - 5.0) * (8.0 / 31.0)))

    def y_front(x):
        return int(round(25.0 - (x - 5.0) * (8.0 / 31.0)))

    # Build mask of blue-black iron frame top plane (x=5..36)
    top_plane = set()

    # Left base bar (x=5..8)
    for x in range(5, 9):
        for y in range(y_back(x), y_front(x) + 1):
            top_plane.add((x, y))

    # Transverse crossbars creating open triangular iron lattice
    for bx in (12, 19, 25):
        for x in range(bx, bx + 3):
            for y in range(y_back(x), y_front(x) + 1):
                top_plane.add((x, y))

    # Converging upper-back V-bar and lower-front V-bar
    for x in range(5, 37):
        yb = y_back(x)
        yf = y_front(x)
        for y in range(yb, yb + 3):
            top_plane.add((x, y))
        for y in range(yf - 1, yf + 1):
            top_plane.add((x, y))

    # Central longitudinal drawbar spine (y=17..18) + forged apex gusset plate (x=30..36)
    for x in range(5, 37):
        top_plane.add((x, 17))
        top_plane.add((x, 18))
    for x in range(30, 37):
        for y in range(y_back(x), y_front(x) + 1):
            top_plane.add((x, y))

    # 1. Ground contact shadow beneath frame bars (3px thickness + 1px shadow)
    for (x, y) in top_plane:
        put(img, x, y + 4, INK[0])
        put(img, x + 1, y + 4, PAV[0])
        put(img, x, y + 3, KR[0])

    # 2. Vertical 3D side/front thickness of the forged blue-black iron bars
    for (x, y) in sorted(top_plane, key=lambda p: p[1]):
        # Bottom outline of vertical thickness
        put(img, x, y + 3, KW[0])
        # Lower & upper vertical front face of iron bar
        put(img, x, y + 2, KW[1])
        put(img, x, y + 1, KW[2])
        # Left/right/back silhouette outlines around top plane
        for ox, oy in ((-1, 0), (1, 0), (0, -1)):
            if (x + ox, y + oy) not in top_plane:
                put(img, x + ox, y + oy, KW[0])
        for oy in (1, 2):
            if (x - 1, y) not in top_plane and img.getpixel((x - 1, y + oy))[3] == 0:
                put(img, x - 1, y + oy, KW[0])
            if (x + 1, y) not in top_plane and img.getpixel((x + 1, y + oy))[3] == 0:
                put(img, x + 1, y + oy, KW[0])

    # 3. Render flat top plane of blue-black iron frame (lit from top-left)
    for (x, y) in top_plane:
        is_top_edge = (x, y - 1) not in top_plane
        is_left_edge = (x - 1, y) not in top_plane
        is_bot_edge = (x, y + 1) not in top_plane
        if is_top_edge or is_left_edge:
            col = KW[5] if (x + y < 38) else KW[4]
        elif is_bot_edge:
            col = KW[3]
        else:
            col = KW[4] if (x < 22) else KW[3]
        put(img, x, y, col)

    # Forged structural rivets on gusset & frame joints
    for rx, ry in ((7, 13), (7, 22), (13, 14), (13, 21), (20, 17), (26, 17), (34, 17)):
        if (rx, ry) in top_plane:
            put(img, rx, ry, KW[6])

    # 4. Heavy Forged Towing Loop & Clevis Shackle at the Point (x=35..45, y=15..24)
    # Contact shadow under heavy loop
    hline(img, 39, 44, 23, KR[0])
    hline(img, 38, 44, 24, INK[0])

    # Legend: '.' = transparent/keep, '0'..'7' = KW[0..7], 'H' = explicit transparent ring hole
    loop_rows = {
        15: "....00000..",
        16: ".000566540.",
        17: "05645000430",
        18: "04540HHH030",
        19: "02330HHH020",
        20: ".0024000320",
        21: "...0344320.",
        22: "....01110..",
        23: "....00000..",
    }
    for y, row in loop_rows.items():
        for i, ch in enumerate(row):
            px = 35 + i
            if ch == "H":
                put(img, px, y, TRANSPARENT)
            elif ch != ".":
                put(img, px, y, KW[int(ch)])

    # Clevis bolt head highlight at the point
    put(img, 36, 17, KW[7])

    # 5. Rows of Blunt Square Teeth pointing straight UP above the upside-down frame
    # 5 crisp rows tapering from 3 teeth at wide base down to 1 tooth near apex (zero overlap)
    teeth_bases = [
        (5, 9), (5, 17), (5, 25),       # Row 1 (base bar, 3 teeth)
        (12, 11), (12, 17), (12, 24),   # Row 2 (crossbar 2, 3 teeth)
        (19, 13), (19, 22),             # Row 3 (crossbar 3, 2 teeth)
        (25, 15), (25, 21),             # Row 4 (crossbar 4, 2 teeth)
        (31, 18),                       # Row 5 (apex lead tooth, 1 tooth)
    ]

    # Sort back-to-front by base y
    for tx, ty in sorted(teeth_bases, key=lambda t: t[1]):
        # Small cast shadow to bottom-right on the iron frame bar
        if (tx + 4, ty) in top_plane:
            put(img, tx + 4, ty, KW[1])
        if (tx + 4, ty - 1) in top_plane:
            put(img, tx + 4, ty - 1, KW[2])

        # 4px wide x 6px tall square-prism iron tooth with flat blunt square top
        # Top outline (ty - 5)
        hline(img, tx, tx + 3, ty - 5, KW[0])
        # Flat blunt square top plane (ty - 4)
        put(img, tx, ty - 4, KW[0])
        put(img, tx + 1, ty - 4, KW[7])
        put(img, tx + 2, ty - 4, KW[6])
        put(img, tx + 3, ty - 4, KW[0])
        # Front bevel of square top (ty - 3)
        put(img, tx, ty - 3, KW[0])
        put(img, tx + 1, ty - 3, KW[6])
        put(img, tx + 2, ty - 3, KW[5])
        put(img, tx + 3, ty - 3, KW[0])
        # Upper vertical square shaft (ty - 2)
        put(img, tx, ty - 2, KW[0])
        put(img, tx + 1, ty - 2, KW[5])
        put(img, tx + 2, ty - 2, KW[2])
        put(img, tx + 3, ty - 2, KW[0])
        # Lower vertical square shaft (ty - 1)
        put(img, tx, ty - 1, KW[0])
        put(img, tx + 1, ty - 1, KW[4])
        put(img, tx + 2, ty - 1, KW[1])
        put(img, tx + 3, ty - 1, KW[0])
        # Bolted square root collar seated in the frame (ty)
        put(img, tx, ty, KW[1])
        put(img, tx + 1, ty, KW[3])
        put(img, tx + 2, ty, KW[1])
        put(img, tx + 3, ty, KW[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-iron-cauldrons-on-edge", 48, 32, build_cauldrons_on_edge),
        ("fa-paired-brass-bath-taps", 32, 32, build_paired_brass_bath_taps),
        ("fa-iron-harrow", 48, 32, build_iron_harrow),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()