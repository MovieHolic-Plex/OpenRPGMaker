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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for cols in PALETTE.values() for rgb in cols}


def col(ramp, idx):
    r, g, b = PALETTE[ramp][idx]
    return (r, g, b, 255)


def pset(px, x, y, color, w=32, h=32):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hline(px, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        pset(px, x, y, color)


def vline(px, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        pset(px, x, y, color)


def rect(px, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        hline(px, x1, x2, y, color)


def fill_ellipse(px, cx, cy, rx, ry, color):
    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pset(px, x, y, color)


def draw_kettle_drum_stove():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # Ground contact shadow (opaque dark ramp pixels only)
    fill_ellipse(px, 15.5, 27.5, 11.5, 2.8, col("ink", 1))
    fill_ellipse(px, 15.5, 27.3, 8.8, 2.0, col("ink", 0))
    rect(px, 4, 20, 7, 21, col("ink", 1))
    rect(px, 24, 20, 27, 21, col("ink", 1))
    pset(px, 5, 21, col("ink", 0))
    pset(px, 26, 21, col("ink", 0))

    # Rear splayed iron feet (sticking out from mid-rear of horizontal barrel)
    # Rear-left foot
    rect(px, 5, 17, 7, 20, col("steel", 0))
    rect(px, 4, 19, 6, 21, col("steel", 0))
    pset(px, 6, 18, col("steel", 3))
    pset(px, 5, 19, col("steel", 3))
    pset(px, 6, 19, col("steel", 2))
    pset(px, 5, 20, col("steel", 2))
    # Rear-right foot
    rect(px, 24, 17, 26, 20, col("steel", 0))
    rect(px, 25, 19, 27, 21, col("steel", 0))
    pset(px, 25, 18, col("steel", 2))
    pset(px, 25, 19, col("steel", 1))
    pset(px, 26, 19, col("steel", 2))
    pset(px, 26, 20, col("steel", 1))

    # Horizontal iron drum body extending back in 3/4 top-down perspective
    # Back curved cylinder arch + straight side walls down to front drum head
    for y in range(8, 22):
        for x in range(7, 25):
            # Back rounded arch cap above y=13
            if y < 13:
                dx = (x - 15.5) / 8.7
                dy = (y - 13.0) / 5.2
                if dx * dx + dy * dy > 1.0:
                    continue
            # Determine outline vs curved barrel top shading
            is_left = (x == 7)
            is_right = (x == 24)
            is_top_outline = False
            if y < 13:
                dx_up = (x - 15.5) / 8.7
                dy_up = ((y - 1) - 13.0) / 5.2
                if dx_up * dx_up + dy_up * dy_up > 1.0:
                    is_top_outline = True
            if is_left or is_right or is_top_outline:
                pset(px, x, y, col("steel", 0))
            else:
                # Longitudinal cylinder lighting (top-left light source)
                if x <= 9:
                    shade = 3
                elif x <= 13:
                    shade = 4
                elif x <= 17:
                    shade = 3
                elif x <= 20:
                    shade = 2
                else:
                    shade = 1
                pset(px, x, y, col("steel", shade))

    # Specular longitudinal sheen & curved barrel ribs along top plane of drum
    vline(px, 11, 10, 15, col("steel", 5))
    vline(px, 12, 10, 14, col("steel", 5))
    # Rear rolled rim accent & middle transverse barrel rib
    for x in range(8, 24):
        arch = int(round(1.6 * (((x - 15.5) / 8.0) ** 2)))
        y_rib = 12 + arch
        pset(px, x, y_rib, col("steel", 1))
        pset(px, x, y_rib + 1, col("steel", 4 if x < 17 else 2))

    # Short iron stovepipe flue collar at rear-right of horizontal drum
    rect(px, 20, 5, 23, 10, col("steel", 0))
    hline(px, 21, 22, 5, col("steel", 4))
    hline(px, 21, 22, 6, col("asphalt", 0))
    vline(px, 21, 7, 9, col("steel", 3))
    vline(px, 22, 7, 9, col("steel", 1))
    hline(px, 20, 23, 10, col("steel", 0))
    pset(px, 21, 10, col("steel", 2))

    # Round front of the horizontal iron drum stove (x=7..24, y=15..28)
    for y in range(14, 29):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.7
            dy = (y - 21.5) / 6.9
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Check if pixel is outer outline of the round front
                out = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ndx = (x + ox - 15.5) / 8.7
                    ndy = (y + oy - 21.5) / 6.9
                    if ndx * ndx + ndy * ndy > 1.0:
                        out = True
                        break
                if out:
                    pset(px, x, y, col("steel", 0))
                elif d2 > 0.72:
                    # Rolled outer iron drum bezel
                    if (x - 15.5) + (y - 21.5) < -3.0:
                        pset(px, x, y, col("steel", 5))
                    elif (x - 15.5) + (y - 21.5) < 1.5:
                        pset(px, x, y, col("steel", 4))
                    elif (x - 15.5) + (y - 21.5) < 5.5:
                        pset(px, x, y, col("steel", 2))
                    else:
                        pset(px, x, y, col("steel", 1))
                elif d2 > 0.56:
                    # Inner recessed seam of drum head
                    if (x - 15.5) + (y - 21.5) < 0:
                        pset(px, x, y, col("steel", 0))
                    else:
                        pset(px, x, y, col("steel", 3 if x < 16 else 2))
                else:
                    # Flat round front plate
                    pset(px, x, y, col("steel", 2 if (x + y) < 37 else 1))

    # Front splayed iron feet (flaring outward at bottom-left & bottom-right)
    # Front-left splayed foot
    for y, (x1, x2) in enumerate([(6, 8), (5, 8), (4, 7), (4, 6)], start=26):
        hline(px, x1, x2, y, col("steel", 0))
    pset(px, 6, 26, col("steel", 4))
    pset(px, 7, 26, col("steel", 3))
    pset(px, 6, 27, col("steel", 4))
    pset(px, 7, 27, col("steel", 2))
    pset(px, 5, 28, col("steel", 3))
    pset(px, 6, 28, col("steel", 2))
    pset(px, 5, 29, col("steel", 2))

    # Front-right splayed foot
    for y, (x1, x2) in enumerate([(23, 25), (23, 26), (24, 27), (25, 27)], start=26):
        hline(px, x1, x2, y, col("steel", 0))
    pset(px, 24, 26, col("steel", 3))
    pset(px, 24, 27, col("steel", 2))
    pset(px, 25, 27, col("steel", 3))
    pset(px, 25, 28, col("steel", 2))
    pset(px, 26, 28, col("steel", 1))
    pset(px, 26, 29, col("steel", 1))

    # Round firebox door frame + rivets + latch on the drum's round front
    fill_ellipse(px, 15.5, 22.0, 4.7, 3.8, col("steel", 0))
    pset(px, 10, 20, col("steel", 4))
    pset(px, 10, 23, col("steel", 4))
    pset(px, 21, 22, col("steel", 5))
    pset(px, 21, 23, col("steel", 0))

    # Firebox aperture with glowing crescent of orange light
    # Base dark ember interior inside round door opening (x=12..19, y=19..25)
    hline(px, 13, 18, 19, col("orange", 0))
    for y in range(20, 25):
        hline(px, 12, 19, y, col("orange", 0))
    hline(px, 13, 18, 25, col("orange", 1))

    # Upper-left inner damper shadow
    rect(px, 13, 20, 15, 21, col("red", 1))
    pset(px, 12, 21, col("orange", 1))
    pset(px, 13, 22, col("orange", 1))

    # Crisp glowing crescent of orange light curving along right & bottom of round front
    crescent_pixels = [
        # Upper-right horn of crescent
        (17, 19, ("orange", 3)), (18, 19, ("orange", 2)),
        (16, 20, ("orange", 2)), (17, 20, ("orange", 4)), (18, 20, ("orange", 5)), (19, 20, ("orange", 3)),
        # Middle curve of crescent
        (16, 21, ("orange", 3)), (17, 21, ("orange", 5)), (18, 21, ("yellow", 5)), (19, 21, ("orange", 4)),
        (12, 22, ("orange", 3)), (14, 22, ("orange", 2)), (15, 22, ("orange", 4)),
        (16, 22, ("yellow", 5)), (17, 22, ("yellow", 5)), (18, 22, ("orange", 5)), (19, 22, ("orange", 3)),
        # Lower belly of crescent
        (12, 23, ("orange", 4)), (13, 23, ("orange", 5)), (14, 23, ("yellow", 5)),
        (15, 23, ("yellow", 5)), (16, 23, ("yellow", 5)), (17, 23, ("orange", 5)),
        (18, 23, ("orange", 4)), (19, 23, ("orange", 2)),
        # Bottom arc of crescent
        (12, 24, ("orange", 2)), (13, 24, ("orange", 4)), (14, 24, ("orange", 5)),
        (15, 24, ("orange", 5)), (16, 24, ("orange", 5)), (17, 24, ("orange", 4)),
        (18, 24, ("orange", 3)), (19, 24, ("orange", 1)),
        # Warm orange bounce light on lower door lip & stove rim
        (14, 25, ("orange", 3)), (15, 25, ("orange", 4)), (16, 25, ("orange", 3)), (17, 25, ("orange", 2)),
        (14, 26, ("orange", 1)), (15, 26, ("orange", 2)), (16, 26, ("orange", 2)), (17, 26, ("orange", 1)),
        (15, 28, ("orange", 0)), (16, 28, ("orange", 0)),
    ]
    for x, y, (r_name, r_idx) in crescent_pixels:
        pset(px, x, y, col(r_name, r_idx))

    # Iron burner hob ring on top of horizontal drum for the kettle
    fill_ellipse(px, 14.0, 13.3, 6.2, 2.3, col("steel", 0))
    hline(px, 10, 18, 14, col("steel", 1))
    pset(px, 9, 13, col("steel", 3))
    pset(px, 19, 13, col("steel", 1))

    # Squat copper kettle sitting on the stove hob (x=9..19, y=5..14)
    # Kettle body outline in darkest copper ramp shade (orange[0])
    hline(px, 11, 17, 6, col("orange", 0))
    hline(px, 10, 18, 7, col("orange", 0))
    for y in range(8, 13):
        hline(px, 9, 19, y, col("orange", 0))
    hline(px, 10, 18, 13, col("orange", 0))
    hline(px, 11, 17, 14, col("orange", 0))

    # Kettle squat copper belly fill (y=9..13)
    for y in range(8, 14):
        x_start = 10 if y in (8, 12) else (11 if y == 13 else 10)
        x_end = 18 if y in (8, 12) else (17 if y == 13 else 18)
        for x in range(x_start, x_end + 1):
            if y == 13:
                shade = 2 if x < 14 else 1
            elif x <= 11:
                shade = 4
            elif x <= 13:
                shade = 4 if y <= 10 else 3
            elif x <= 15:
                shade = 3
            elif x <= 17:
                shade = 2
            else:
                shade = 1
            pset(px, x, y, col("orange", shade))

    # Bright specular highlight on squat copper kettle front-left belly
    pset(px, 11, 9, col("orange", 5))
    pset(px, 12, 9, col("orange", 5))
    pset(px, 11, 10, col("orange", 5))

    # 3/4 Top plane of kettle: copper shoulder + sunken round copper lid (y=6..8)
    hline(px, 11, 17, 7, col("orange", 4))
    pset(px, 16, 7, col("orange", 3))
    pset(px, 17, 7, col("orange", 2))
    # Lid rim seam & domed lid top
    hline(px, 11, 17, 8, col("orange", 1))
    pset(px, 10, 8, col("orange", 4))
    pset(px, 18, 8, col("orange", 2))
    hline(px, 12, 16, 6, col("orange", 4))
    pset(px, 12, 6, col("orange", 5))
    pset(px, 13, 6, col("orange", 5))
    pset(px, 16, 6, col("orange", 3))
    hline(px, 12, 16, 7, col("orange", 3))
    pset(px, 12, 7, col("orange", 4))
    pset(px, 13, 7, col("orange", 4))

    # Iron lid knob at center of lid (x=14, y=5..6)
    pset(px, 14, 5, col("steel", 5))
    pset(px, 13, 5, col("steel", 0))
    pset(px, 15, 5, col("steel", 0))
    pset(px, 14, 6, col("steel", 1))

    # Curved copper gooseneck spout on left (x=5..9, y=6..11)
    spout_outline = [
        (5, 6), (6, 6), (7, 6),
        (5, 7), (8, 7),
        (6, 8), (9, 8),
        (7, 9), (7, 10), (8, 11),
    ]
    for sx, sy in spout_outline:
        pset(px, sx, sy, col("orange", 0))
    pset(px, 6, 7, col("orange", 5))
    pset(px, 7, 7, col("orange", 4))
    pset(px, 7, 8, col("orange", 5))
    pset(px, 8, 8, col("orange", 4))
    pset(px, 8, 9, col("orange", 4))
    pset(px, 9, 9, col("orange", 3))
    pset(px, 8, 10, col("orange", 3))
    pset(px, 9, 10, col("orange", 3))

    # Arched iron bail handle over top with clear air gap above lid knob
    hline(px, 12, 16, 1, col("steel", 0))
    pset(px, 11, 2, col("steel", 0))
    pset(px, 12, 2, col("steel", 5))
    pset(px, 13, 2, col("steel", 5))
    pset(px, 14, 2, col("steel", 4))
    pset(px, 15, 2, col("steel", 3))
    pset(px, 16, 2, col("steel", 2))
    pset(px, 17, 2, col("steel", 0))
    hline(px, 12, 16, 3, col("steel", 0))
    # Left & right handle wire arms down to lugs
    pset(px, 10, 3, col("steel", 0))
    pset(px, 11, 3, col("steel", 4))
    pset(px, 10, 4, col("steel", 3))
    pset(px, 9, 4, col("steel", 0))
    pset(px, 10, 5, col("steel", 3))
    pset(px, 9, 5, col("steel", 0))
    pset(px, 10, 6, col("steel", 2))
    pset(px, 9, 6, col("steel", 0))

    pset(px, 17, 3, col("steel", 2))
    pset(px, 18, 3, col("steel", 0))
    pset(px, 18, 4, col("steel", 2))
    pset(px, 19, 4, col("steel", 0))
    pset(px, 18, 5, col("steel", 1))
    pset(px, 19, 5, col("steel", 0))
    pset(px, 18, 6, col("steel", 1))
    pset(px, 19, 6, col("steel", 0))

    return img


def draw_biscuit_saddlebag():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # Soft ground contact shadow under pouches and central wooden block
    rect(px, 2, 25, 29, 28, col("ink", 1))
    rect(px, 11, 27, 20, 29, col("ink", 1))
    pset(px, 1, 26, col("ink", 1))
    pset(px, 30, 26, col("ink", 1))
    rect(px, 3, 26, 28, 27, col("ink", 0))
    rect(px, 12, 27, 19, 28, col("ink", 0))

    # --- LOW WOODEN BLOCK (center x=12..19, pouches sit astride it) ---
    # Rear protruding end of wooden block behind saddle strap (y=6..9)
    hline(px, 12, 19, 6, col("cedar", 0))
    for y in range(7, 10):
        pset(px, 12, y, col("cedar", 0))
        pset(px, 19, y, col("cedar", 0))
        for x in range(13, 19):
            pset(px, x, y, col("cedar", 5 if x < 16 else 4))
    pset(px, 14, 7, col("cedar", 3))
    pset(px, 14, 8, col("cedar", 3))
    pset(px, 17, 8, col("cedar", 3))

    # Draped thick leather saddle-bridge across the wooden block (x=11..20, y=9..15)
    hline(px, 11, 20, 9, col("wood", 0))
    for y in range(10, 15):
        for x in range(11, 21):
            if y in (10, 14) and (x % 2 == 1):
                pset(px, x, y, col("floorwood", 5 if x < 16 else 4))
            else:
                pset(px, x, y, col("floorwood", 4 if x < 15 else (3 if x < 18 else 2)))
    hline(px, 11, 20, 15, col("wood", 0))

    # Front protruding end of low wooden block (top plane y=16..19, front face y=20..27)
    for y in range(16, 28):
        pset(px, 12, y, col("cedar", 0))
        pset(px, 19, y, col("cedar", 0))
    # Top plane of front wooden block
    hline(px, 13, 18, 16, col("cedar", 2))
    for y in (17, 18):
        for x in range(13, 19):
            pset(px, x, y, col("cedar", 5 if x < 16 else 4))
    pset(px, 15, 17, col("cedar", 3))
    pset(px, 15, 18, col("cedar", 3))
    # Front-top wood bevel highlight
    hline(px, 13, 16, 19, col("cedar", 6))
    hline(px, 17, 18, 19, col("cedar", 5))
    # Front vertical end-grain face of low wooden block (y=20..26)
    for y in range(20, 27):
        for x in range(13, 19):
            if x == 13:
                shade = 3 if y < 24 else 2
            elif x == 18:
                shade = 1
            else:
                # End-grain ring texture
                dist = abs(x - 16) + abs(y - 24)
                shade = 4 if (dist % 2 == 0) else 3
                if y == 26:
                    shade = 2
            pset(px, x, y, col("cedar", shade))
    # Subtle timber check crack in end grain
    pset(px, 15, 25, col("cedar", 1))
    pset(px, 15, 26, col("cedar", 1))
    hline(px, 12, 19, 27, col("cedar", 0))

    # --- LEFT SQUARE LEATHER POUCH (closed flap, x=1..12, y=9..26) ---
    # Outline
    hline(px, 3, 11, 9, col("wood", 0))
    pset(px, 2, 10, col("wood", 0))
    vline(px, 1, 11, 25, col("wood", 0))
    vline(px, 12, 10, 25, col("wood", 0))
    hline(px, 2, 11, 26, col("wood", 0))

    # 3/4 Top plane of closed square leather flap (y=10..14)
    for y in range(10, 15):
        x_left = 3 if y == 10 else 2
        for x in range(x_left, 12):
            if x <= 6 and y <= 12:
                shade = 4
            elif x <= 9:
                shade = 3
            else:
                shade = 2
            pset(px, x, y, col("floorwood", shade))
    # Top-left leather highlight & stitch dots
    hline(px, 4, 7, 11, col("floorwood", 5))
    pset(px, 3, 12, col("floorwood", 5))
    for sy in (11, 13):
        pset(px, 3, sy, col("floorwood", 5))
        pset(px, 10, sy, col("floorwood", 4))

    # Front overhanging square flap (y=15..20)
    hline(px, 2, 8, 15, col("floorwood", 4))
    hline(px, 9, 11, 15, col("floorwood", 3))
    for y in range(16, 20):
        for x in range(2, 12):
            shade = 3 if x <= 7 else 2
            if x == 11:
                shade = 1
            pset(px, x, y, col("floorwood", shade))
    # Flap stitch line & dark rounded flap bottom edge
    pset(px, 3, 17, col("floorwood", 4))
    pset(px, 3, 19, col("floorwood", 4))
    pset(px, 10, 17, col("floorwood", 3))
    pset(px, 2, 19, col("wood", 0))
    pset(px, 11, 19, col("wood", 0))
    hline(px, 3, 10, 20, col("wood", 0))

    # Lower square pouch body under flap (y=20..25)
    pset(px, 2, 20, col("floorwood", 1))
    pset(px, 11, 20, col("floorwood", 0))
    hline(px, 2, 11, 21, col("floorwood", 0))
    for y in range(22, 26):
        for x in range(2, 12):
            if x <= 5 and y < 25:
                shade = 2
            elif x <= 9 and y < 25:
                shade = 1
            else:
                shade = 0
            pset(px, x, y, col("floorwood", shade))

    # Vertical leather buckle strap + brass buckle on left pouch
    vline(px, 6, 10, 14, col("floorwood", 4))
    vline(px, 7, 10, 14, col("floorwood", 3))
    vline(px, 6, 15, 24, col("floorwood", 2))
    vline(px, 7, 15, 24, col("floorwood", 1))
    # Brass buckle (x=5..8, y=19..21)
    rect(px, 5, 19, 8, 21, col("yellow", 0))
    pset(px, 5, 19, col("yellow", 5))
    pset(px, 6, 19, col("yellow", 4))
    pset(px, 7, 19, col("yellow", 3))
    pset(px, 5, 20, col("yellow", 4))
    pset(px, 8, 20, col("yellow", 2))
    pset(px, 6, 21, col("yellow", 3))
    pset(px, 7, 21, col("yellow", 2))

    # --- RIGHT SQUARE LEATHER POUCH (flap folded back over row of thick golden biscuits) ---
    # Folded-back leather flap rising behind open pouch mouth (x=20..29, y=3..10)
    hline(px, 21, 28, 5, col("wood", 0))
    for y in range(6, 11):
        pset(px, 20, y, col("wood", 0))
        pset(px, 29, y, col("wood", 0))
        pset(px, 21, y, col("floorwood", 3))
        pset(px, 28, y, col("floorwood", 2))
        for x in range(22, 28):
            # Soft suede inner lining of folded-back flap
            if y <= 7 and x <= 25:
                pset(px, x, y, col("cha", 6))
            elif y <= 8:
                pset(px, x, y, col("cha", 5))
            else:
                pset(px, x, y, col("cha", 4))

    # Unbuckled leather strap tab flipping up at top of folded-back flap (x=24..25, y=3..6)
    hline(px, 24, 25, 3, col("wood", 0))
    pset(px, 23, 4, col("wood", 0))
    pset(px, 26, 4, col("wood", 0))
    pset(px, 24, 4, col("yellow", 5))
    pset(px, 25, 4, col("yellow", 3))
    pset(px, 23, 5, col("wood", 0))
    pset(px, 26, 5, col("wood", 0))
    pset(px, 24, 5, col("floorwood", 4))
    pset(px, 25, 5, col("floorwood", 3))
    pset(px, 24, 6, col("floorwood", 3))
    pset(px, 25, 6, col("floorwood", 2))

    # Open square pouch body walls & dark interior cavity (x=19..30, y=10..26)
    vline(px, 19, 10, 25, col("wood", 0))
    vline(px, 30, 11, 25, col("wood", 0))
    pset(px, 29, 10, col("wood", 0))
    hline(px, 20, 29, 26, col("wood", 0))
    rect(px, 20, 10, 29, 16, col("darkwood", 0))
    vline(px, 29, 11, 16, col("floorwood", 1))

    # Row of 3 thick golden biscuits packed side-by-side inside open pouch (x=20..28, y=10..16)
    for bx in (20, 23, 26):
        # Top toasted biscuit outline separating each biscuit crown from suede flap
        pset(px, bx, 10, col("yellow", 1))
        pset(px, bx + 1, 10, col("yellow", 1))
        # 3/4 golden baked biscuit top plane (y=11..13)
        pset(px, bx, 11, col("yellow", 5))
        pset(px, bx + 1, 11, col("yellow", 4))
        pset(px, bx + 2, 11, col("yellow", 2))

        pset(px, bx, 12, col("yellow", 4))
        pset(px, bx + 1, 12, col("orange", 4))  # golden docking dimple
        pset(px, bx + 2, 12, col("yellow", 2))

        pset(px, bx, 13, col("yellow", 4))
        pset(px, bx + 1, 13, col("yellow", 3))
        pset(px, bx + 2, 13, col("orange", 3))

        # Thick flaky golden biscuit front face (y=14..15)
        pset(px, bx, 14, col("cream", 5))
        pset(px, bx + 1, 14, col("yellow", 4))
        pset(px, bx + 2, 14, col("yellow", 1))  # toasted division crease

        pset(px, bx, 15, col("orange", 3))
        pset(px, bx + 1, 15, col("orange", 2))
        pset(px, bx + 2, 15, col("yellow", 0))

        # Recessed bottom shadow inside pouch rim
        pset(px, bx, 16, col("yellow", 0))
        pset(px, bx + 1, 16, col("yellow", 0))
        pset(px, bx + 2, 16, col("darkwood", 0))

    # Front square leather wall of open right pouch (y=17..25)
    hline(px, 20, 25, 17, col("floorwood", 4))
    hline(px, 26, 29, 17, col("floorwood", 3))
    for y in range(18, 26):
        for x in range(20, 30):
            if y == 25 or x == 29:
                shade = 0 if (x >= 26 or y == 25 and x >= 24) else 1
            elif x <= 23 and y <= 21:
                shade = 3
            elif x <= 26 and y <= 23:
                shade = 2
            else:
                shade = 1
            pset(px, x, y, col("floorwood", shade))
    # Stitch accents on front pouch face
    for sy in (19, 21, 23):
        pset(px, 21, sy, col("floorwood", 4))
        pset(px, 28, sy, col("floorwood", 2))

    # Unfastened brass buckle waiting on front of right pouch (x=23..26, y=20..22)
    rect(px, 23, 20, 26, 22, col("yellow", 0))
    pset(px, 23, 20, col("yellow", 5))
    pset(px, 24, 20, col("yellow", 4))
    pset(px, 25, 20, col("yellow", 3))
    pset(px, 23, 21, col("yellow", 4))
    pset(px, 26, 21, col("yellow", 2))
    pset(px, 24, 22, col("yellow", 3))
    pset(px, 25, 22, col("yellow", 2))
    vline(px, 24, 23, 25, col("floorwood", 2))
    vline(px, 25, 23, 25, col("floorwood", 1))

    return img


def draw_lantern_box():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # Soft ground contact shadow under central pine box and outward-spread flaps
    rect(px, 8, 26, 23, 29, col("ink", 1))
    rect(px, 9, 27, 22, 28, col("ink", 0))
    for dx in range(1, 8):
        sh = dx // 2
        hline(px, 9 - dx, 9 - dx, 25 + sh + 1, col("ink", 0))
        hline(px, 9 - dx, 9 - dx, 25 + sh + 2, col("ink", 1))
        hline(px, 22 + dx, 22 + dx, 25 + sh + 1, col("ink", 0))
        hline(px, 22 + dx, 22 + dx, 25 + sh + 2, col("ink", 1))
    # Warm amber bounce tint on ground right in front of open lantern box
    hline(px, 13, 18, 28, col("orange", 0))

    # --- CENTER OPEN PINE BOX (x=9..22, y=4..27) ---
    # 3/4 Top plane of pine box (y=4..10, 7px tall = ~30% of box height)
    hline(px, 9, 22, 4, col("cedar", 0))
    for y in range(5, 10):
        pset(px, 9, y, col("cedar", 0))
        pset(px, 22, y, col("cedar", 0))
        for x in range(10, 22):
            if y == 7:
                # Plank seam across top
                shade = 3
            elif y == 9:
                # Front-top bevel highlight
                shade = 6 if x <= 16 else 5
            elif x <= 14 and y <= 6:
                shade = 6
            elif x <= 18:
                shade = 5
            else:
                shade = 4
            pset(px, x, y, col("cedar", shade))
    # Pine grain accents on top plane
    pset(px, 11, 5, col("cedar", 4))
    pset(px, 12, 5, col("cedar", 4))
    pset(px, 19, 6, col("cedar", 4))
    pset(px, 12, 8, col("cedar", 4))
    # Small flat brass carry handle resting on top of pine box
    hline(px, 14, 17, 6, col("yellow", 1))
    pset(px, 14, 7, col("yellow", 4))
    pset(px, 17, 7, col("yellow", 2))
    hline(px, 14, 17, 8, col("yellow", 3))

    # Front thickness of top pine plank (y=10)
    pset(px, 9, 10, col("cedar", 0))
    hline(px, 10, 16, 10, col("cedar", 4))
    hline(px, 17, 21, 10, col("cedar", 3))
    pset(px, 22, 10, col("cedar", 0))

    # Pine box vertical side walls, bottom plank & warm recessed interior (y=11..27)
    for y in range(11, 27):
        pset(px, 9, y, col("cedar", 0))
        pset(px, 10, y, col("cedar", 5 if y < 25 else 4))
        pset(px, 21, y, col("cedar", 4 if y < 25 else 3))
        pset(px, 22, y, col("cedar", 0))
    hline(px, 9, 22, 27, col("cedar", 0))

    # Recessed back wall inside open pine box (dark warm contrast halo behind brass lantern)
    hline(px, 11, 20, 11, col("cedar", 0))
    for y in range(12, 24):
        for x in range(11, 21):
            if 15 <= y <= 22:
                pset(px, x, y, col("orange", 2 if (16 <= y <= 20) else 1))
            else:
                pset(px, x, y, col("cedar", 1))

    # Interior pine floor warmly lit by amber lantern light (y=24..25) & front sill (y=26)
    hline(px, 11, 20, 24, col("orange", 3))
    hline(px, 11, 20, 25, col("orange", 4))
    pset(px, 11, 25, col("cedar", 5))
    pset(px, 20, 25, col("cedar", 4))
    hline(px, 10, 16, 26, col("cedar", 4))
    hline(px, 17, 21, 26, col("cedar", 3))

    # Hinges joining box to outward-spread side flaps
    for hy in (13, 14, 22, 23):
        pset(px, 9, hy, col("steel", 0))
        pset(px, 10, hy, col("steel", 2))
        pset(px, 21, hy, col("steel", 1))
        pset(px, 22, hy, col("steel", 0))

    # --- TWO POLISHED SIDE FLAPS SPREADING OUTWARD (left x=1..8, right x=23..30) ---
    for side in (-1, 1):
        for dx in range(1, 8):
            x = (9 - dx) if side == -1 else (22 + dx)
            sh = dx // 2
            y_top = 9 + sh
            y_bot = 25 + sh

            # Top outline of angled flap
            pset(px, x, y_top, col("cedar", 0))
            # 2px visible 3/4 top wood plane of spread flap
            top_shade = (6 if dx <= 4 else 5) if side == -1 else (5 if dx <= 4 else 4)
            pset(px, x, y_top + 1, col("cedar", top_shade))
            pset(px, x, y_top + 2, col("cedar", top_shade - 1))
            # Upper inner pine frame rail
            pset(px, x, y_top + 3, col("cedar", 3 if side == -1 else 2))

            if dx == 7:
                # Outer vertical pine frame stile of flap
                for y in range(y_top + 3, y_bot):
                    pset(px, x, y, col("cedar", 5 if side == -1 else 3))
                # Outer vertical dark outline at x=1 or x=30
                x_out = x + side
                vline(px, x_out, y_top + 1, y_bot, col("cedar", 0))
            else:
                # Polished reflector inner face reflecting the lantern's amber light
                p_top = y_top + 4
                p_bot = y_bot - 2
                for y in range(p_top, p_bot + 1):
                    ly = y - p_top
                    # Radial amber glow brightest close to lantern flame (dx small, y ~ 18..20)
                    dist = dx * 0.9 + abs(y - 18.5) * 0.75
                    # Diagonal mirror polish sheen streaks
                    sheen = ((dx + ly) in (4, 8))
                    if dist < 2.6:
                        c_val = col("cream", 6) if sheen else col("yellow", 5)
                    elif dist < 4.2:
                        c_val = col("yellow", 5) if sheen else col("orange", 5)
                    elif dist < 5.8:
                        c_val = col("orange", 5) if sheen else col("orange", 4)
                    else:
                        c_val = col("yellow", 4) if sheen else col("orange", 3)
                    pset(px, x, y, c_val)

            # Lower pine frame rail & bottom outline
            pset(px, x, y_bot - 1, col("cedar", 4 if side == -1 else 3))
            pset(px, x, y_bot, col("cedar", 0))

    # --- SQUARE BRASS LANTERN INSIDE OPEN PINE BOX (x=12..19, y=11..24) ---
    # Top ring & stepped chimney cap
    hline(px, 15, 16, 11, col("yellow", 3))
    pset(px, 14, 12, col("yellow", 0))
    pset(px, 15, 12, col("yellow", 5))
    pset(px, 16, 12, col("yellow", 3))
    pset(px, 17, 12, col("yellow", 0))

    # 3/4 Square brass lantern roof top plane (y=13..15, showing left bevel + front-left corner at x=14)
    hline(px, 12, 19, 13, col("yellow", 0))
    pset(px, 13, 13, col("yellow", 4))
    pset(px, 14, 13, col("yellow", 5))
    pset(px, 15, 13, col("yellow", 4))
    pset(px, 16, 13, col("yellow", 4))
    pset(px, 17, 13, col("yellow", 3))
    pset(px, 18, 13, col("yellow", 2))

    pset(px, 12, 14, col("yellow", 0))
    pset(px, 13, 14, col("yellow", 4))
    pset(px, 14, 14, col("yellow", 5))
    pset(px, 15, 14, col("yellow", 5))
    pset(px, 16, 14, col("yellow", 4))
    pset(px, 17, 14, col("yellow", 3))
    pset(px, 18, 14, col("yellow", 3))
    pset(px, 19, 14, col("yellow", 0))

    # Roof eaves underside
    pset(px, 12, 15, col("yellow", 0))
    pset(px, 13, 15, col("yellow", 2))
    pset(px, 14, 15, col("yellow", 3))
    hline(px, 15, 17, 15, col("yellow", 2))
    pset(px, 18, 15, col("yellow", 1))
    pset(px, 19, 15, col("yellow", 0))

    # Square lantern body (y=16..21):
    # x=12 left brass outline, x=13 left-side glass pane, x=14 front-left brass corner pillar,
    # x=15..17 front glass pane with bright flame, x=18 front-right brass pillar, x=19 right outline
    for y in range(16, 22):
        pset(px, 12, y, col("yellow", 0))
        # Left side glass pane in 3/4 view
        pset(px, 13, y, col("orange", 5 if 18 <= y <= 20 else 4))
        # Front-left vertical square corner brass pillar
        pset(px, 14, y, col("yellow", 4 if y <= 18 else 3))
        # Front-right vertical square corner brass pillar
        pset(px, 18, y, col("yellow", 2 if y <= 18 else 1))
        pset(px, 19, y, col("yellow", 0))

    # Front glass window & bright flame core (x=15..17, y=16..21)
    hline(px, 15, 17, 16, col("orange", 4))
    pset(px, 16, 16, col("orange", 5))

    pset(px, 15, 17, col("orange", 5))
    pset(px, 16, 17, col("yellow", 5))
    pset(px, 17, 17, col("orange", 4))

    pset(px, 15, 18, col("yellow", 5))
    pset(px, 16, 18, col("cream", 6))
    pset(px, 17, 18, col("orange", 5))

    pset(px, 15, 19, col("yellow", 5))
    pset(px, 16, 19, col("cream", 6))
    pset(px, 17, 19, col("yellow", 5))

    pset(px, 15, 20, col("orange", 5))
    pset(px, 16, 20, col("yellow", 5))
    pset(px, 17, 20, col("orange", 5))

    # Thin brass guard wire / lower glass sill at y=21
    pset(px, 15, 21, col("orange", 4))
    pset(px, 16, 21, col("orange", 5))
    pset(px, 17, 21, col("orange", 3))

    # Square brass reservoir base (y=22..24) matching 3/4 corner at x=14
    pset(px, 12, 22, col("yellow", 0))
    pset(px, 13, 22, col("yellow", 4))
    pset(px, 14, 22, col("yellow", 5))
    pset(px, 15, 22, col("yellow", 4))
    pset(px, 16, 22, col("yellow", 4))
    pset(px, 17, 22, col("yellow", 3))
    pset(px, 18, 22, col("yellow", 2))
    pset(px, 19, 22, col("yellow", 0))

    pset(px, 12, 23, col("yellow", 0))
    pset(px, 13, 23, col("yellow", 3))
    pset(px, 14, 23, col("yellow", 4))
    pset(px, 15, 23, col("yellow", 3))
    pset(px, 16, 23, col("yellow", 2))
    pset(px, 17, 23, col("yellow", 2))
    pset(px, 18, 23, col("yellow", 1))
    pset(px, 19, 23, col("yellow", 0))

    hline(px, 12, 19, 24, col("yellow", 0))

    return img


def validate_image(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(1632)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = {
        "fa-camp-kettle-drum-stove": draw_kettle_drum_stove(),
        "fa-camp-biscuit-saddlebag": draw_biscuit_saddlebag(),
        "fa-camp-lantern-box": draw_lantern_box(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()