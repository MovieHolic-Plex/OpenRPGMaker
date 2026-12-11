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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vspan(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_ferry_bellows_camera():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    teak = RAMPS["floorwood"]
    navy = RAMPS["navy"]
    brass = RAMPS["yellow"]
    bellows = RAMPS["kuro"]
    glass = RAMPS["glass"]
    shad = RAMPS["pavement"]

    # 1. Opaque ground contact shadows under the three splayed feet and tripod center
    # Center-rear foot shadow
    hspan(img, 13, 18, 40, shad[1])
    hspan(img, 14, 17, 40, shad[0])
    hspan(img, 14, 17, 41, shad[1])
    # Subtle drop shadow directly below camera body
    hspan(img, 12, 19, 43, shad[1])
    hspan(img, 13, 18, 44, shad[0])
    # Left front foot shadow
    hspan(img, 2, 7, 45, shad[1])
    hspan(img, 3, 6, 45, shad[0])
    hspan(img, 3, 6, 46, shad[1])
    # Right front foot shadow
    hspan(img, 24, 29, 45, shad[1])
    hspan(img, 25, 28, 45, shad[0])
    hspan(img, 25, 28, 46, shad[1])

    # 2. Rear/center splayed teak tripod leg (under camera bed, in partial shadow)
    for y in range(27, 41):
        if y < 33:
            px(img, 14, y, teak[0])
            px(img, 15, y, teak[2])
            px(img, 16, y, teak[1])
            px(img, 17, y, teak[0])
        elif y < 39:
            px(img, 14, y, teak[0])
            px(img, 15, y, teak[2] if y % 2 == 0 else teak[1])
            px(img, 16, y, teak[0])
        elif y == 39:
            px(img, 14, y, brass[0])
            px(img, 15, y, brass[3])
            px(img, 16, y, brass[0])
        else:
            px(img, 15, y, brass[0])

    # 3. Front-left and front-right splayed teak legs
    for y in range(27, 46):
        t = (y - 27) / 18.0
        cx_l = 11.4 * (1.0 - t) + 4.6 * t
        hw = 1.65 * (1.0 - 0.35 * t)
        xl0 = int(round(cx_l - hw))
        xl1 = int(round(cx_l + hw))

        # Left leg
        if y in (27, 28):
            # Brass upper leg hinge
            for x in range(xl0, xl1 + 1):
                if x == xl0 or x == xl1:
                    px(img, x, y, brass[0])
                elif x == xl0 + 1:
                    px(img, x, y, brass[4])
                else:
                    px(img, x, y, brass[2])
        elif y == 36:
            # Mid-leg brass sliding clamp
            for x in range(xl0, xl1 + 1):
                if x == xl0 or x == xl1:
                    px(img, x, y, brass[0])
                elif x == xl0 + 1:
                    px(img, x, y, brass[4])
                else:
                    px(img, x, y, brass[2])
        elif y >= 44:
            # Brass foot ferrule
            for x in range(xl0, xl1 + 1):
                if x == xl0 or x == xl1 or y == 45:
                    px(img, x, y, brass[0] if (x == xl0 or x == xl1) else brass[3])
                else:
                    px(img, x, y, brass[4] if x == xl0 + 1 else brass[2])
        else:
            for x in range(xl0, xl1 + 1):
                if x == xl0 or x == xl1:
                    px(img, x, y, teak[0])
                elif x == xl0 + 1:
                    px(img, x, y, teak[4] if y < 35 else teak[3])
                else:
                    px(img, x, y, teak[2] if y < 38 else teak[1])

        # Right leg (mirrored geometry, top-left lighting)
        xr0 = 31 - xl1
        xr1 = 31 - xl0
        if y in (27, 28):
            for x in range(xr0, xr1 + 1):
                if x == xr0 or x == xr1:
                    px(img, x, y, brass[0])
                elif x == xr0 + 1:
                    px(img, x, y, brass[3])
                else:
                    px(img, x, y, brass[1])
        elif y == 36:
            for x in range(xr0, xr1 + 1):
                if x == xr0 or x == xr1:
                    px(img, x, y, brass[0])
                elif x == xr0 + 1:
                    px(img, x, y, brass[3])
                else:
                    px(img, x, y, brass[1])
        elif y >= 44:
            for x in range(xr0, xr1 + 1):
                if x == xr0 or x == xr1 or y == 45:
                    px(img, x, y, brass[0] if (x == xr0 or x == xr1) else brass[2])
                else:
                    px(img, x, y, brass[3] if x == xr0 + 1 else brass[1])
        else:
            for x in range(xr0, xr1 + 1):
                if x == xr0 or x == xr1:
                    px(img, x, y, teak[0])
                elif x == xr0 + 1:
                    px(img, x, y, teak[3])
                else:
                    px(img, x, y, teak[1])

    # 4. Tripod crown / mounting block (y=25..26)
    hspan(img, 10, 21, 25, teak[0])
    hspan(img, 11, 20, 25, teak[2])
    px(img, 11, 25, teak[3])
    px(img, 12, 25, teak[3])
    hspan(img, 11, 20, 26, teak[0])
    hspan(img, 12, 19, 26, teak[1])
    # Brass tripod center screw
    px(img, 15, 26, brass[4])
    px(img, 16, 26, brass[2])

    # 5. Teak camera baseboard / focusing bed (y=22..24, x=6..25)
    rect(img, 6, 22, 25, 24, teak[0])
    # Top bevel of bed with brass focusing track glints
    for x in range(7, 25):
        px(img, x, 22, teak[4] if x < 16 else teak[3])
    px(img, 9, 22, brass[4])
    px(img, 10, 22, brass[3])
    px(img, 21, 22, brass[3])
    px(img, 22, 22, brass[2])
    # Front thickness of teak bed
    for x in range(7, 25):
        if x < 12:
            px(img, x, 23, teak[3])
        elif x < 20:
            px(img, x, 23, teak[2])
        else:
            px(img, x, 23, teak[1])
    # Side brass focusing pinion knobs
    px(img, 5, 22, brass[0])
    px(img, 5, 23, brass[4])
    px(img, 5, 24, brass[0])
    px(img, 26, 22, brass[0])
    px(img, 26, 23, brass[2])
    px(img, 26, 24, brass[0])

    # 6. Navy focusing cloth draped/folded over the top & rear sides (y=2..18)
    # Left & right draping flaps
    for y in range(5, 18):
        # Left drape
        px(img, 5, y, navy[0])
        px(img, 6, y, navy[4] if y < 11 else navy[3])
        px(img, 7, y, navy[3] if y < 13 else navy[2])
        px(img, 8, y, navy[1])
        # Right drape
        px(img, 23, y, navy[1])
        px(img, 24, y, navy[2] if y < 11 else navy[1])
        px(img, 25, y, navy[1])
        px(img, 26, y, navy[0])
    hspan(img, 5, 7, 18, navy[0])
    hspan(img, 24, 26, 18, navy[0])

    # Top folded cloth plane (y=2..8, x=6..25) — broad 3/4 top surface with crisp folds
    hspan(img, 8, 23, 2, navy[0])
    hspan(img, 7, 24, 3, navy[0])
    for x in range(8, 24):
        px(img, x, 3, navy[5] if x < 15 else (navy[4] if x < 20 else navy[3]))
    for y in range(4, 8):
        px(img, 6, y, navy[0])
        px(img, 25, y, navy[0])
        for x in range(7, 25):
            if y == 4:
                c = navy[5] if x < 13 else (navy[4] if x < 19 else navy[3])
            elif y == 5:
                # Diagonal fold crease across top plane
                if 10 <= x <= 21 and (x + y) % 7 != 0:
                    c = navy[2] if x < 17 else navy[1]
                else:
                    c = navy[4] if x < 14 else navy[3]
            elif y == 6:
                # Second folded layer ridge catching top-left light
                c = navy[5] if 8 <= x <= 15 else (navy[4] if x < 21 else navy[2])
            else:
                c = navy[4] if x < 12 else (navy[3] if x < 19 else navy[2])
            px(img, x, y, c)
    # Front hem of folded top cloth overhanging bellows
    hspan(img, 7, 24, 8, navy[0])
    px(img, 7, 8, navy[3])
    px(img, 8, 8, navy[2])
    px(img, 23, 8, navy[1])
    px(img, 24, 8, navy[1])

    # 7. Accordion leather bellows visible between navy cloth and teak front standard
    # Top bellows pleats (y=9..10, x=8..23)
    for x in range(8, 24):
        if x == 8 or x == 23:
            px(img, x, 9, bellows[0])
            px(img, x, 10, bellows[0])
        else:
            px(img, x, 9, bellows[5] if x < 14 else (bellows[4] if x < 19 else bellows[3]))
            px(img, x, 10, bellows[2] if x < 15 else bellows[1])
    # Side accordion bellows edges peeking beside front frame (y=11..20)
    for y in range(11, 21):
        ridge = (y % 2 == 1)
        px(img, 7, y, bellows[0])
        px(img, 8, y, bellows[4] if ridge else bellows[1])
        px(img, 23, y, bellows[3] if ridge else bellows[1])
        px(img, 24, y, bellows[0])

    # 8. Front teak standard / lens board (x=8..23, y=11..22)
    rect(img, 8, 11, 23, 22, teak[0])
    # Top thickness edge of teak front frame (y=11)
    for x in range(9, 23):
        px(img, x, 11, teak[5] if x < 15 else (teak[4] if x < 20 else teak[3]))
    # Front face of teak lens board (y=12..21)
    for y in range(12, 22):
        for x in range(9, 23):
            if x + y < 24:
                c = teak[4]
            elif x + y < 31:
                c = teak[3]
            elif x + y < 37:
                c = teak[2]
            else:
                c = teak[1]
            # Subtle horizontal teak grain
            if y in (14, 18) and (x % 4 == 0) and c != teak[1]:
                c = teak[2]
            px(img, x, y, c)

    # Ornate brass corner brackets on teak lens board
    for bx, by, bc in [
        (9, 12, brass[5]), (10, 12, brass[4]), (9, 13, brass[4]),
        (22, 12, brass[3]), (21, 12, brass[3]), (22, 13, brass[2]),
        (9, 21, brass[3]), (10, 21, brass[2]), (9, 20, brass[3]),
        (22, 21, brass[1]), (21, 21, brass[1]), (22, 20, brass[2]),
    ]:
        px(img, bx, by, bc)

    # 9. Single broad brass lens facing the quay (center ~15.5, 17.5)
    # Cast shadow on lower-right of teak board
    for sx, sy in [(19, 21), (20, 20), (20, 19), (21, 18), (21, 17), (15, 22), (16, 22), (17, 22), (18, 22)]:
        px(img, sx, sy, teak[0])

    # Upper protruding brass barrel collar (3/4 top depth at y=12..13)
    hspan(img, 14, 17, 12, brass[0])
    px(img, 12, 13, brass[0])
    px(img, 13, 13, brass[5])
    px(img, 14, 13, brass[5])
    px(img, 15, 13, brass[4])
    px(img, 16, 13, brass[4])
    px(img, 17, 13, brass[3])
    px(img, 18, 13, brass[2])
    px(img, 19, 13, brass[0])

    # Front 10x10 circular brass bezel (x=11..20, y=13..22)
    circle_insets = {0: 3, 1: 2, 2: 1, 3: 0, 4: 0, 5: 0, 6: 0, 7: 1, 8: 2, 9: 3}
    for dy in range(10):
        y = 13 + dy
        ins = circle_insets[dy]
        x0, x1 = 11 + ins, 20 - ins
        for x in range(x0, x1 + 1):
            is_edge = (x == x0 or x == x1 or dy == 0 or dy == 9)
            if not is_edge:
                prev_ins = circle_insets.get(dy - 1, 5)
                next_ins = circle_insets.get(dy + 1, 5)
                if x < 11 + prev_ins or x > 20 - prev_ins or x < 11 + next_ins or x > 20 - next_ins:
                    is_edge = True
            if is_edge:
                # Top collar blends into top edge of bezel
                if dy == 0:
                    px(img, x, y, brass[4] if x < 16 else brass[3])
                else:
                    px(img, x, y, brass[0])
            else:
                d_light = (x - 12) + (y - 14)
                if d_light <= 3:
                    px(img, x, y, brass[5])
                elif d_light <= 6:
                    px(img, x, y, brass[4])
                elif d_light <= 9:
                    px(img, x, y, brass[3])
                elif d_light <= 11:
                    px(img, x, y, brass[2])
                else:
                    px(img, x, y, brass[1])

    # Broad convex glass lens interior (6x6 rounded aperture at x=13..18, y=15..20)
    glass_insets = {0: 1, 1: 0, 2: 0, 3: 0, 4: 0, 5: 1}
    for dy in range(6):
        y = 15 + dy
        ins = glass_insets[dy]
        for x in range(13 + ins, 19 - ins):
            px(img, x, y, glass[1])

    # Deep aperture core, inner rim shadow & crisp top-left quay reflection
    for gx, gy, gc in [
        (14, 15, glass[0]), (15, 15, glass[0]), (16, 15, glass[2]), (17, 15, glass[0]),
        (13, 16, glass[0]), (14, 16, glass[6]), (15, 16, glass[5]), (16, 16, glass[2]), (17, 16, glass[1]), (18, 16, glass[0]),
        (13, 17, glass[4]), (14, 17, glass[5]), (15, 17, glass[0]), (16, 17, glass[0]), (17, 17, glass[1]), (18, 17, glass[2]),
        (13, 18, glass[1]), (14, 18, glass[2]), (15, 18, glass[0]), (16, 18, glass[0]), (17, 18, glass[3]), (18, 18, glass[2]),
        (13, 19, glass[0]), (14, 19, glass[1]), (15, 19, glass[2]), (16, 19, glass[3]), (17, 19, glass[4]), (18, 19, glass[2]),
        (14, 20, glass[1]), (15, 20, glass[2]), (16, 20, glass[3]), (17, 20, glass[2]),
    ]:
        px(img, gx, gy, gc)

    return img


def draw_shell_lime_sack():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    b = RAMPS["blue"]
    w = RAMPS["white"]
    cw = RAMPS["coolwhite"]
    sh = RAMPS["pavement"]

    tokens = {
        "b0": b[0], "b1": b[1], "b2": b[2], "b3": b[3], "b4": b[4], "b5": b[5],
        "w0": w[0], "w1": w[1], "w2": w[2], "w3": w[3], "w4": w[4], "w5": w[5], "w6": w[6],
        "c2": cw[2],
        "s0": sh[0], "s1": sh[1],
    }

    # 16x16 hand-crafted pixel map:
    # Top plane (y=1..6): chalk-white lime mound surrounded by wide rolled blue burlap cuff
    # Front face (y=7..14): squat bulging blue burlap sack with a chalk-white streak down the front
    # Ground (y=13..15): soft opaque contact shadow
    grid = [
        # 0    1     2     3     4     5     6     7     8     9    10    11    12    13    14    15
        ["..", "..", "..", "..", "..", "..", "w0", "w0", "w0", "w0", "..", "..", "..", "..", "..", ".."],  # y=0
        ["..", "..", "..", "..", "w0", "w0", "w6", "w6", "w5", "w4", "w0", "w0", "..", "..", "..", ".."],  # y=1
        ["..", "..", "b0", "b0", "w5", "w6", "w6", "w5", "w5", "w4", "w3", "w2", "b0", "b0", "..", ".."],  # y=2
        ["..", "b0", "b4", "b3", "w4", "w5", "w6", "w5", "w4", "w4", "w3", "w2", "b2", "b1", "b0", ".."],  # y=3
        ["..", "b0", "b5", "b4", "w3", "w4", "w5", "w6", "w5", "w3", "w2", "w1", "b3", "b1", "b0", ".."],  # y=4
        ["..", "b0", "b4", "b5", "b5", "b4", "b3", "w6", "w5", "w4", "b3", "b3", "b2", "b1", "b0", ".."],  # y=5
        ["..", "b0", "b2", "b4", "b4", "b3", "b3", "w6", "w5", "w3", "b2", "b2", "b1", "b1", "b0", ".."],  # y=6
        ["..", "..", "b0", "b1", "b1", "b2", "b1", "w5", "w4", "w3", "b1", "b1", "b1", "b0", "..", ".."],  # y=7
        ["..", "b0", "b3", "b4", "b5", "b3", "w3", "w5", "w4", "b2", "b3", "b2", "b1", "b1", "b0", ".."],  # y=8
        ["..", "b0", "b4", "b5", "b4", "b4", "b3", "w5", "w4", "w2", "b2", "b3", "b2", "b1", "b0", ".."],  # y=9
        ["..", "b0", "b4", "b3", "b4", "b2", "b3", "w4", "w3", "b2", "b1", "b2", "b1", "b1", "b0", ".."],  # y=10
        ["..", "b0", "b3", "b4", "b2", "b3", "b2", "c2", "w4", "b2", "b2", "b1", "b1", "b1", "b0", ".."],  # y=11
        ["..", "b0", "b2", "b3", "b3", "b2", "b2", "b1", "w2", "b1", "b1", "b2", "b1", "b1", "b0", ".."],  # y=12
        ["..", "b0", "b1", "b2", "b2", "b1", "b2", "b1", "b1", "b1", "b1", "b1", "b1", "b1", "b0", ".."],  # y=13
        ["..", "s1", "b0", "b0", "b1", "b1", "b1", "b1", "b1", "b1", "b1", "b1", "b0", "b0", "s1", ".."],  # y=14
        ["..", "..", "s1", "s0", "s0", "b0", "b0", "b0", "b0", "b0", "b0", "s0", "s0", "s1", "..", ".."],  # y=15
    ]

    for y, row in enumerate(grid):
        for x, tok in enumerate(row):
            if tok != "..":
                px(img, x, y, tokens[tok])

    return img


def draw_oval_rye_loaf(img, y_offset, is_front):
    rye = RAMPS["wood"]
    crumb = RAMPS["cedar"]
    flour = RAMPS["cream"]

    # Smooth 20px-wide oval arch standing on edge (x=6..25, center=15.5)
    top_arch = {
        6: 6, 7: 4, 8: 3, 9: 2, 10: 1, 11: 1,
        12: 0, 13: 0, 14: 0, 15: 0, 16: 0, 17: 0, 18: 0, 19: 0,
        20: 1, 21: 1, 22: 2, 23: 3, 24: 4, 25: 6,
    }
    y_bottom = 24 if is_front else 16

    for x in range(6, 26):
        yt = y_offset + top_arch[x]
        yb = y_bottom
        if is_front and x in (6, 25):
            yb = 23

        for y in range(yt, yb + 1):
            is_outline = (
                x == 6
                or x == 25
                or y == yt
                or (is_front and y == yb)
                or (x == 7 and y < yt + 1)
                or (x == 24 and y < yt + 1)
            )
            if is_outline:
                px(img, x, y, rye[0])
                continue

            dy = y - yt
            dx_norm = (x - 6) / 19.0

            # 3/4 top crown plane (upper 6-7 rows of each loaf) vs rounded front belly
            if dy <= 5:
                # Top crown lit from top-left
                light = (1.0 - dx_norm) * 0.65 + (1.0 - dy / 6.0) * 0.55
                if light > 0.88:
                    c = rye[6]
                elif light > 0.68:
                    c = rye[5]
                elif light > 0.48:
                    c = rye[4]
                elif light > 0.28:
                    c = rye[3]
                else:
                    c = rye[2]
            else:
                # Front face of loaf standing on edge
                front_t = (dy - 5) / max(1, (yb - yt - 5))
                if not is_front and y >= y_offset + 7:
                    # Occlusion trough just behind the front loaf
                    c = rye[1] if dx_norm > 0.35 else rye[2]
                else:
                    val = (1.0 - dx_norm) * 0.45 + (1.0 - front_t) * 0.55
                    if val > 0.72:
                        c = rye[4]
                    elif val > 0.48:
                        c = rye[3]
                    elif val > 0.25:
                        c = rye[2]
                    else:
                        c = rye[1]

            # Subtle rustic rye crust texture & light flour speckles on crown
            if dy in (2, 4) and (x + y) % 7 == 0 and 8 <= x <= 21:
                c = flour[2] if dx_norm > 0.6 else flour[3]
            elif dy > 6 and (x * 3 + y) % 11 == 0 and c in (rye[3], rye[4]):
                c = rye[2]

            px(img, x, y, c)

    # Three diagonal baker's score slashes across the crown
    slashes = [
        # Left slash
        ([(9, 5), (10, 4), (11, 3)], [(10, 5), (11, 4)], True),
        # Center slash (follows high arch)
        ([(14, 4), (15, 3), (16, 2)], [(15, 4), (16, 3)], True),
        # Right slash
        ([(19, 5), (20, 4), (21, 3)], [(20, 5), (21, 4)], False),
    ]
    for main_pts, sec_pts, bright in slashes:
        # Caramelized dark crust lip around each score
        for sx, sy in main_pts:
            px(img, sx - 1, y_offset + sy, rye[2])
            px(img, sx, y_offset + sy - 1, rye[2])
        for sx, sy in sec_pts:
            px(img, sx + 1, y_offset + sy, rye[1])
            px(img, sx, y_offset + sy + 1, rye[1])
        # Golden-tan expanded rye crumb inside the score cut
        for i, (sx, sy) in enumerate(main_pts):
            px(img, sx, y_offset + sy, crumb[6] if (bright and i == 1) else crumb[5])
        for sx, sy in sec_pts:
            px(img, sx, y_offset + sy, crumb[5] if bright else crumb[4])


def draw_galley_loaf_carrier():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = RAMPS["blue"]
    pin = RAMPS["steel"]
    shad = RAMPS["pavement"]
    rye = RAMPS["wood"]

    # 1. Ground contact shadow under carrier skids & base (y=28..30)
    hspan(img, 4, 27, 29, shad[1])
    hspan(img, 5, 26, 29, shad[0])
    hspan(img, 5, 26, 30, shad[1])
    hspan(img, 7, 24, 30, shad[0])
    px(img, 3, 29, shad[1])
    px(img, 28, 29, shad[1])

    # 2. Back blue frame bar & dark cradle interior behind loaves
    rect(img, 4, 6, 27, 10, blue[0])
    hspan(img, 5, 26, 7, blue[3])
    hspan(img, 5, 26, 8, blue[2])
    rect(img, 5, 16, 26, 25, rye[0])

    # 3. Rear huge oval rye loaf standing on edge (crowning at y=2)
    draw_oval_rye_loaf(img, y_offset=2, is_front=False)

    # 4. Front huge oval rye loaf standing on edge (crowning at y=9, rising high above y=19 rail)
    draw_oval_rye_loaf(img, y_offset=9, is_front=True)

    # 5. Blue carrying frame: left & right side uprights with sculpted carry handles (y=7..28)
    # Left upright (x=2..5)
    rect(img, 2, 8, 5, 28, blue[0])
    px(img, 3, 7, blue[0])
    px(img, 4, 7, blue[0])
    # Top bevel of left handle ear
    px(img, 3, 8, blue[5])
    px(img, 4, 8, blue[5])
    for y in range(9, 28):
        px(img, 3, y, blue[4] if y < 22 else blue[3])
        px(img, 4, y, blue[3] if y < 22 else blue[2])
    # Recessed handle grip groove near top of left post
    px(img, 3, 10, blue[1])
    px(img, 4, 10, blue[0])
    px(img, 3, 11, blue[2])
    px(img, 4, 11, blue[1])

    # Right upright (x=26..29)
    rect(img, 26, 8, 29, 28, blue[0])
    px(img, 27, 7, blue[0])
    px(img, 28, 7, blue[0])
    # Top bevel of right handle ear
    px(img, 27, 8, blue[4])
    px(img, 28, 8, blue[3])
    for y in range(9, 28):
        px(img, 27, y, blue[3] if y < 20 else blue[2])
        px(img, 28, y, blue[1])
    # Recessed handle grip groove near top of right post
    px(img, 27, 10, blue[0])
    px(img, 28, 10, blue[1])
    px(img, 27, 11, blue[1])
    px(img, 28, 11, blue[1])

    # 6. Short blue front rail (y=19..22, spanning x=5..26)
    # Leaves the front loaf's scored crown & upper belly (y=9..18) towering above it,
    # and a 2px open slat gap below it (y=23..24) where the lower loaf edge glimpses through
    hspan(img, 6, 25, 19, blue[0])
    for x in range(5, 27):
        # 3/4 top edge of short front rail (y=20)
        if x < 13:
            px(img, x, 20, blue[5])
        elif x < 21:
            px(img, x, 20, blue[4])
        else:
            px(img, x, 20, blue[3])
        # Front face of short front rail (y=21)
        if x < 13:
            px(img, x, 21, blue[3])
        elif x < 21:
            px(img, x, 21, blue[2])
        else:
            px(img, x, 21, blue[1])
    hspan(img, 6, 25, 22, blue[0])
    # Joinery dowel pins at ends of front rail
    px(img, 4, 20, pin[5])
    px(img, 27, 20, pin[4])

    # Cast shadow from short front rail onto the loaf bottom in the y=23 gap
    for x in range(7, 25):
        px(img, x, 23, rye[1] if x < 17 else rye[0])

    # 7. Carrier bottom frame & corner skid feet (y=25..28)
    hspan(img, 6, 25, 25, blue[0])
    for x in range(3, 29):
        if 6 <= x <= 25:
            px(img, x, 26, blue[4] if x < 13 else (blue[3] if x < 21 else blue[2]))
        px(img, x, 27, blue[3] if x < 12 else (blue[2] if x < 21 else blue[1]))
    px(img, 2, 26, blue[0])
    px(img, 2, 27, blue[0])
    px(img, 29, 26, blue[0])
    px(img, 29, 27, blue[0])
    # Bottom outline with short corner skid feet at x=2..6 and x=25..29
    hspan(img, 2, 6, 28, blue[0])
    px(img, 3, 28, blue[2])
    px(img, 4, 28, blue[2])
    px(img, 5, 28, blue[1])
    hspan(img, 2, 6, 29, blue[0])
    px(img, 2, 29, shad[1])

    hspan(img, 7, 24, 28, blue[0])

    hspan(img, 25, 29, 28, blue[0])
    px(img, 26, 28, blue[1])
    px(img, 27, 28, blue[1])
    px(img, 28, 28, blue[1])
    hspan(img, 25, 29, 29, blue[0])
    px(img, 29, 29, shad[1])

    # Lower corner joinery pins
    px(img, 4, 26, pin[4])
    px(img, 27, 26, pin[3])

    return img


def validate_sprite(sprite_id, img, expected_size):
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
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ferry-bellows-camera", (32, 48), draw_ferry_bellows_camera()),
        ("fa-shell-lime-sack", (16, 16), draw_shell_lime_sack()),
        ("fa-galley-loaf-carrier", (32, 32), draw_galley_loaf_carrier()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()