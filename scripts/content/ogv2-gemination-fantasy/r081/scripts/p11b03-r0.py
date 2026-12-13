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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x},{y}) not in palette")


def draw_horn_backed_settle():
    """32x32 3/4 top-down angled lodge armchair in plain deep green fabric
    with a wooden frame and a brass curled hunting horn mounted on its high back,
    sweeping along the near arm with its flared bell projecting beside the seat."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    G = PAL["green"]
    B = PAL["yellow"]
    SH0 = PAL["ink"][0]
    SH1 = PAL["pavement"][0]

    # 1. Soft opaque contact shadow on floor
    hline(img, 10, 27, 25, SH1)
    hline(img, 6, 28, 26, SH1)
    hline(img, 9, 26, 26, SH0)
    hline(img, 4, 28, 27, SH1)
    hline(img, 6, 26, 27, SH0)
    hline(img, 4, 25, 28, SH1)
    hline(img, 6, 23, 28, SH0)
    hline(img, 6, 22, 29, SH1)

    # 2. Far wooden legs (receding back-left and front-right)
    rect(img, 13, 19, 15, 24, W[0])
    vline(img, 14, 19, 23, W[2])

    rect(img, 24, 17, 27, 25, W[0])
    vline(img, 25, 18, 24, W[3])
    vline(img, 26, 18, 24, W[1])

    # 3. Far wooden armrest & upholstered pad (upper-right 3/4 depth)
    rect(img, 24, 8, 26, 13, W[0])
    vline(img, 25, 9, 12, W[3])

    hline(img, 15, 26, 7, W[0])
    hline(img, 15, 26, 8, W[4])
    hline(img, 16, 22, 8, W[5])
    hline(img, 15, 25, 9, W[2])
    hline(img, 15, 24, 10, W[0])

    # Plain green pad on top of far arm
    hline(img, 17, 23, 7, G[0])
    hline(img, 17, 23, 8, G[3])
    hline(img, 18, 21, 8, G[4])
    hline(img, 17, 23, 9, G[1])

    # 4. High wooden backrest angled in 3/4 view (left side, facing down-right)
    def y_crest(x):
        if x <= 6:
            return 4
        if x <= 9:
            return 3
        if x <= 12:
            return 2
        return 1

    # Far backrest post
    vline(img, 15, 1, 13, W[3])
    vline(img, 16, 1, 13, W[0])
    px(img, 15, 1, W[0])
    px(img, 15, 2, W[5])

    # Top wooden crest rail (clear top plane + front bevel)
    for x in range(5, 16):
        yc = y_crest(x)
        px(img, x, yc, W[0])
        px(img, x, yc + 1, W[5] if x <= 12 else W[4])
        px(img, x, yc + 2, W[3])
        if 7 <= x <= 14:
            px(img, x, yc + 3, G[0])

    # Plain deep green upholstered high back panel (smooth, zero buttons or marks)
    for x in range(7, 15):
        yc = y_crest(x)
        y_start = yc + 4
        y_end = 16 - ((x - 7) * 4) // 7
        for y in range(y_start, y_end + 1):
            ry = y - y_start
            if ry == 0 and x <= 12:
                col = G[4]
            elif ry <= 3 and x <= 12:
                col = G[3]
            elif y >= y_end - 1 or x == 14:
                col = G[1]
            else:
                col = G[2]
            px(img, x, y, col)
        px(img, 14, y_end, G[0])

    # Near wooden backrest post continuing down into near-back leg
    vline(img, 4, 5, 27, W[0])
    vline(img, 5, 4, 27, W[4])
    vline(img, 5, 20, 26, W[3])
    vline(img, 6, 4, 27, W[2])
    px(img, 5, 4, W[0])
    px(img, 6, 4, W[0])
    px(img, 5, 27, W[0])
    px(img, 6, 27, W[0])

    # 5. Deep green upholstered seat cushion (broad 3/4 top plane + front depth)
    for x in range(8, 27):
        if x < 14:
            ymin = 16 - ((x - 8) * 5) // 6
        elif x <= 25:
            ymin = 11
        else:
            ymin = 12

        if x <= 20:
            ymax = 17
        else:
            ymax = 17 - ((x - 20) * 5) // 6

        if 14 <= x <= 25:
            px(img, x, ymin - 1, G[0])
        if x == 26:
            px(img, x, ymin - 1, G[0])

        for y in range(ymin, ymax + 1):
            if x <= 13 and y <= ymin + 1:
                col = G[2]
            elif 12 <= y <= 13 and 14 <= x <= 22:
                col = G[4]
            elif y <= 15 and x <= 23:
                col = G[3]
            elif y == ymax and x >= 21:
                col = G[2]
            else:
                col = G[2] if y <= 16 else G[1]
            px(img, x, y, col)

        # Plush vertical front-right edge of green seat cushion
        if x >= 20:
            px(img, x, ymax + 1, G[2] if x <= 22 else G[1])
            px(img, x, ymax + 2, G[1])
            px(img, x, ymax + 3, G[0])
            # Wooden angled front-right seat apron beneath cushion
            px(img, x, ymax + 4, W[2])
            px(img, x, ymax + 5, W[1])
            px(img, x, ymax + 6, W[0])

    vline(img, 27, 12, 15, G[0])
    vline(img, 27, 16, 18, W[0])

    # Near horizontal wooden seat apron
    hline(img, 7, 20, 19, G[0])
    hline(img, 7, 20, 20, W[3])
    hline(img, 7, 20, 21, W[2])
    hline(img, 7, 20, 22, W[0])

    # 6. Near-front wooden leg & near wooden arm support
    vline(img, 19, 18, 28, W[0])
    vline(img, 20, 18, 27, W[4])
    vline(img, 21, 18, 27, W[2])
    vline(img, 22, 19, 27, W[0])
    px(img, 20, 28, W[0])
    px(img, 21, 28, W[0])

    # Wooden near-arm channel holding the brass horn
    hline(img, 7, 20, 18, W[4])
    hline(img, 7, 20, 19, W[2])
    hline(img, 7, 19, 20, W[0])

    # 7. Brass curled hunting horn mounted on high back & set into near arm
    # Mouthpiece and upper stem attached to high back
    px(img, 8, 5, B[0])
    px(img, 9, 5, B[5])
    px(img, 10, 5, B[0])
    px(img, 8, 6, B[4])
    px(img, 9, 6, B[3])
    px(img, 10, 6, B[0])
    px(img, 7, 6, B[4])
    px(img, 7, 5, B[0])
    px(img, 7, 7, B[1])
    # Wooden mounting collar on high back post
    px(img, 6, 6, W[0])
    px(img, 6, 7, W[3])

    # Large circular brass horn coil on side of high back (center ~ 7.0, 12.5)
    cx, cy = 7.0, 12.5
    for y in range(7, 19):
        for x in range(2, 13):
            dist = math.hypot(x - cx, y - cy)
            if 1.85 <= dist <= 5.25:
                if dist >= 4.35 or dist <= 2.55:
                    px(img, x, y, B[0])
                else:
                    # Top-left directional lighting across curved brass tubing
                    light = -(x - cx) * 0.45 - (y - cy) * 0.75 - (dist - 3.45) * 0.9
                    if light > 1.8:
                        col = B[5]
                    elif light > 0.4:
                        col = B[4]
                    elif light > -1.0:
                        col = B[3]
                    elif light > -2.2:
                        col = B[2]
                    else:
                        col = B[1]
                    px(img, x, y, col)

    # Crisp coil overlap feeding forward into the near arm tube
    hline(img, 7, 21, 15, B[0])
    hline(img, 6, 21, 16, B[4])
    hline(img, 9, 18, 16, B[5])
    hline(img, 7, 21, 17, B[3])
    px(img, 6, 17, B[2])
    hline(img, 8, 21, 18, B[0])

    # Wooden strap clamping the brass horn into the near arm
    px(img, 14, 15, W[0])
    vline(img, 14, 16, 18, W[2])
    px(img, 14, 19, W[0])
    px(img, 15, 15, W[0])
    px(img, 15, 16, W[5])
    px(img, 15, 17, W[4])
    px(img, 15, 18, W[2])
    px(img, 15, 19, W[0])

    # Flared brass bell projecting beside the seat (x=22..29, y=13..21)
    # x=22
    px(img, 22, 15, B[0])
    px(img, 22, 16, B[4])
    px(img, 22, 17, B[3])
    px(img, 22, 18, B[1])
    px(img, 22, 19, B[0])
    # x=23
    px(img, 23, 14, B[0])
    px(img, 23, 15, B[5])
    px(img, 23, 16, B[4])
    px(img, 23, 17, B[3])
    px(img, 23, 18, B[2])
    px(img, 23, 19, B[0])
    # x=24
    px(img, 24, 14, B[0])
    px(img, 24, 15, B[5])
    px(img, 24, 16, B[4])
    px(img, 24, 17, B[3])
    px(img, 24, 18, B[2])
    px(img, 24, 19, B[1])
    px(img, 24, 20, B[0])
    # x=25
    px(img, 25, 13, B[0])
    px(img, 25, 14, B[5])
    px(img, 25, 15, B[4])
    px(img, 25, 16, B[3])
    px(img, 25, 17, B[3])
    px(img, 25, 18, B[2])
    px(img, 25, 19, B[1])
    px(img, 25, 20, B[0])

    # Open 3/4 oval mouth of the flared brass bell (x=26..29)
    for x in (26, 27, 28):
        px(img, x, 13, B[0])
        px(img, x, 21, B[0])
    vline(img, 29, 14, 20, B[0])

    # Rolled gleaming brass bell rim
    px(img, 26, 14, B[5])
    px(img, 27, 14, B[5])
    px(img, 28, 14, B[4])
    px(img, 26, 15, B[4])
    px(img, 28, 15, B[4])
    px(img, 28, 16, B[3])
    px(img, 28, 17, B[3])
    px(img, 28, 18, B[2])
    px(img, 28, 19, B[2])
    px(img, 26, 20, B[2])
    px(img, 27, 20, B[3])
    px(img, 28, 20, B[2])

    # Shaded hollow bell interior
    px(img, 27, 15, B[1])
    px(img, 26, 16, B[1])
    px(img, 27, 16, B[0])
    px(img, 26, 17, W[0])
    px(img, 27, 17, B[0])
    px(img, 26, 18, W[0])
    px(img, 27, 18, B[0])
    px(img, 26, 19, B[1])
    px(img, 27, 19, B[1])

    return img


def draw_biscuit_barrel_cradle():
    """32x32 3/4 top-down small oak barrel lying on its side in a curved dark-wood
    rocking cradle stand, with its round wooden lid off and leaning aside to show
    round golden biscuits inside from the side."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    DW = PAL["darkwood"]
    W_HI = PAL["wood"][5]
    OK = PAL["floorwood"]
    OK_HI = PAL["cedar"][6]
    BR = PAL["yellow"]
    CR = PAL["cream"]
    SH0 = PAL["ink"][0]
    SH1 = PAL["pavement"][0]

    # 1. Soft opaque contact shadow under rocking cradle & leaning lid
    hline(img, 7, 28, 26, SH1)
    hline(img, 9, 26, 26, SH0)
    hline(img, 5, 30, 27, SH1)
    hline(img, 7, 28, 27, SH0)
    hline(img, 6, 29, 28, SH1)
    hline(img, 9, 27, 28, SH0)
    hline(img, 9, 18, 29, SH1)
    hline(img, 24, 28, 29, SH1)

    # 2. Back crescent rail & 3/4 cross-dowels of the rocking cradle
    # Left back crescent horn rising behind barrel
    rect(img, 4, 6, 6, 12, DW[0])
    px(img, 4, 7, W_HI)
    px(img, 5, 7, DW[5])
    vline(img, 5, 8, 11, DW[4])
    # 3/4 left cross-dowel connecting front horn to back horn
    px(img, 3, 8, DW[0])
    px(img, 4, 8, W_HI)
    px(img, 3, 9, DW[5])
    px(img, 4, 9, DW[4])
    px(img, 2, 9, DW[0])

    # Right back crescent horn peeking behind upper-right of barrel
    rect(img, 21, 6, 23, 10, DW[0])
    px(img, 22, 7, DW[5])
    vline(img, 22, 8, 9, DW[3])

    # 3. Oak wooden biscuit barrel lying on its side at a gentle 3/4 angle
    # Closed left barrel end & chime (x=4..6)
    vline(img, 4, 8, 17, OK[0])
    px(img, 5, 7, OK[0])
    px(img, 5, 18, OK[0])
    for y in range(8, 18):
        px(img, 5, y, OK[3] if y <= 11 else (OK[2] if y <= 14 else OK[1]))

    # Bulging oak barrel staves (x=6..20)
    bounds = {}
    for x in range(6, 21):
        t = (x - 6) / 14.0
        cy = 12.6 + 1.9 * t
        ry = 5.7 + 1.45 * math.sin(math.pi * t)
        y_top = int(round(cy - ry))
        y_bot = int(round(cy + ry))
        bounds[x] = (y_top, y_bot)

        px(img, x, y_top, OK[0])
        px(img, x, y_bot, OK[0])

        span = max(1, y_bot - y_top - 2)
        for y in range(y_top + 1, y_bot):
            v = (y - (y_top + 1)) / span
            # Top plane (~38% of barrel height) clearly lit from top-left
            if v < 0.14:
                col = OK_HI if 8 <= x <= 15 else OK[5]
            elif v < 0.36:
                col = OK[4]
            elif v < 0.62:
                col = OK[3]
            elif v < 0.84:
                col = OK[2]
            else:
                col = OK[1]

            # Stave plank seam lines following barrel bulge
            if abs(v - 0.24) < 0.045:
                col = OK[3]
            elif abs(v - 0.52) < 0.045:
                col = OK[2]
            elif abs(v - 0.78) < 0.045:
                col = OK[1]

            px(img, x, y, col)

    # Raised left oak chime rim at x=6
    yt6, yb6 = bounds[6]
    for y in range(yt6 + 1, yb6):
        px(img, 6, y, OK[5] if y <= yt6 + 3 else (OK[4] if y <= yt6 + 6 else OK[2]))

    # Two curved brass barrel hoops wrapping around the 3D cylinder
    for base_x in (9, 15):
        yt, yb = bounds[base_x]
        span = max(1, yb - yt)
        for y in range(yt, yb + 1):
            v = (y - yt) / span
            # Curve 1px left across middle belly to follow cylinder wrap
            hx = base_x - (1 if 0.24 < v < 0.76 else 0)
            if y == yt or y == yb:
                c1 = c2 = BR[0]
            elif v < 0.20:
                c1, c2 = BR[4], BR[3]
            elif v < 0.48:
                c1, c2 = BR[3], BR[2]
            elif v < 0.76:
                c1, c2 = BR[2], BR[1]
            else:
                c1, c2 = BR[1], BR[0]
            px(img, hx, y, c1)
            px(img, hx + 1, y, c2)

    # 4. Open right barrel mouth (3/4 ellipse centered at 20.5, 14.5)
    mcx, mcy = 20.5, 14.5
    mrx, mry = 3.6, 6.2
    for y in range(8, 22):
        for x in range(17, 25):
            d = math.hypot((x - mcx) / mrx, (y - mcy) / mry)
            if d <= 1.05:
                if d >= 0.76:
                    # Wooden barrel mouth rim
                    if d >= 0.90 or x == 24 or y == 8 or y == 21:
                        px(img, x, y, OK[0])
                    else:
                        px(img, x, y, OK[5] if (y < 13 and x < 22) else (OK[4] if y < 16 else OK[2]))
                else:
                    # Hollow dark wooden barrel interior
                    px(img, x, y, DW[0] if y < 16 else DW[1])

    # Three round golden biscuits stacked inside the open barrel mouth (seen from side)
    def draw_round_biscuit(bcx, bcy, brx, bry):
        for y in range(int(bcy - bry - 1), int(bcy + bry + 2)):
            for x in range(int(bcx - brx - 1), int(bcx + brx + 2)):
                d = math.hypot((x - bcx) / brx, (y - bcy) / bry)
                if d <= 1.05:
                    if d >= 0.80:
                        # Outline / toasted edge separation
                        px(img, x, y, CR[0] if (x > bcx or y > bcy) else CR[1])
                    elif x > bcx + 0.7 or y > bcy + 0.6:
                        # Thick baked biscuit side rim
                        px(img, x, y, CR[2])
                    elif x < bcx - 0.3 and y < bcy - 0.2:
                        px(img, x, y, CR[5])
                    else:
                        px(img, x, y, CR[4])

    # Back-upper biscuit tucked inside
    draw_round_biscuit(20.5, 11.4, 2.3, 1.9)
    # Lower biscuit resting on bottom stave inside opening
    draw_round_biscuit(20.6, 17.5, 2.5, 1.9)
    # Middle biscuit protruding slightly from open barrel mouth
    draw_round_biscuit(22.0, 14.5, 2.6, 2.2)
    px(img, 21, 13, CR[6])
    px(img, 22, 14, CR[3])

    # Re-stamp near-left wooden chime lip so biscuits tuck cleanly inside barrel wall
    for y in range(9, 21):
        for x in range(17, 20):
            dx = (x - mcx) / mrx
            dy = (y - mcy) / mry
            d = math.hypot(dx, dy)
            if dx < -0.35 and 0.68 <= d <= 1.06:
                if d >= 0.90:
                    px(img, x, y, OK[4] if y < 15 else OK[3])
                elif d >= 0.76:
                    px(img, x, y, OK[5] if y < 14 else OK[4])
                else:
                    px(img, x, y, OK[0])

    # 5. Front curved crescent wooden rocking cradle stand (x=2..22)
    for x in range(2, 23):
        if x <= 12:
            yin = int(round(20.0 - 0.095 * ((x - 12.5) ** 2)))
        else:
            # Rises gently on right so open biscuit mouth stays completely clear
            yin = int(round(20.0 - 0.062 * ((x - 12.5) ** 2)))

        yout = int(round(26.2 - 0.088 * ((x - 12.2) ** 2)))
        if yout <= yin + 2:
            yout = yin + 3

        px(img, x, yin, DW[0])
        px(img, x, yout, DW[0])

        for y in range(yin + 1, yout):
            ry = y - (yin + 1)
            if ry == 0:
                # Clear 3/4 top bevel along upper lip of curved crescent cradle
                col = W_HI if x <= 9 else DW[5]
            elif ry == 1:
                col = DW[4]
            elif y == yout - 1:
                col = DW[1]
            elif y == yout - 2:
                col = DW[2]
            else:
                col = DW[3]
            px(img, x, y, col)

    # Clean end outlines on left and right crescent horns
    vline(img, 2, 10, 14, DW[0])
    px(img, 3, 10, W_HI)
    vline(img, 22, 15, 19, DW[0])

    # 6. Removed round wooden barrel lid leaning aside at bottom-right (x=22..30, y=17..28)
    lcx, lcy = 26.0, 22.5
    lrx, lry = 3.5, 5.2
    # Stepped inner plug bevel on back-left of lid
    for y in range(18, 27):
        for x in range(22, 25):
            d = math.hypot((x - (lcx - 0.9)) / 3.2, (y - lcy) / 4.8)
            if d <= 1.05:
                px(img, x, y, OK[0] if d >= 0.84 else OK[2])

    # Front round oak lid face
    for y in range(17, 29):
        for x in range(23, 30):
            d = math.hypot((x - lcx) / lrx, (y - lcy) / lry)
            if d <= 1.04:
                if d >= 0.83:
                    px(img, x, y, OK[0])
                else:
                    light = -(x - lcx) * 0.5 - (y - lcy) * 0.65
                    if light > 1.4:
                        col = OK_HI
                    elif light > 0.3:
                        col = OK[5]
                    elif light > -0.9:
                        col = OK[4]
                    elif light > -2.0:
                        col = OK[3]
                    else:
                        col = OK[2]
                    # Subtle wood plank seam on lid
                    if x == 26 and 19 <= y <= 26:
                        col = OK[2] if light <= 0.3 else OK[3]
                    px(img, x, y, col)

    # Turned wooden knob handle on center-right of leaning lid
    px(img, 26, 23, OK[1])
    px(img, 26, 24, OK[1])
    rect(img, 27, 21, 29, 24, OK[0])
    px(img, 27, 22, OK[5])
    px(img, 28, 21, OK[0])
    px(img, 28, 22, OK_HI)
    px(img, 28, 23, OK[3])
    px(img, 27, 23, OK[3])
    px(img, 30, 22, OK[0])
    px(img, 30, 23, OK[0])
    px(img, 29, 22, OK[4])
    px(img, 29, 23, OK[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-lodge-horn-backed-settle": draw_horn_backed_settle(),
        "fa-lodge-biscuit-barrel-cradle": draw_biscuit_barrel_cradle(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()