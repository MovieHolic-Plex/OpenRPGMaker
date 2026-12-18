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
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def draw_wedge_elixir_bottle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    blue = PAL["blue"]
    cedar = PAL["cedar"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cw = PAL["coolwhite"]

    # Soft opaque contact shadow under narrow flat foot
    draw.ellipse([8, 27, 24, 30], fill=ink[1])
    draw.ellipse([10, 28, 22, 30], fill=ink[0])

    # Bottle row horizontal spans: fan-shaped shoulders down to narrow flat foot
    row_spans = {
        8: (10, 21),
        9: (7, 24),
        10: (5, 26),
        11: (4, 27),
        12: (3, 28),
        13: (3, 28),
        14: (3, 28),
        15: (4, 27),
        16: (4, 27),
        17: (5, 26),
        18: (5, 26),
        19: (6, 25),
        20: (6, 25),
        21: (7, 24),
        22: (8, 23),
        23: (8, 23),
        24: (9, 22),
        25: (9, 22),
        26: (10, 21),
        27: (10, 21),
        28: (10, 21),
        29: (10, 21),
    }

    def ridge_y(x):
        if x in (3, 4, 27, 28):
            return 13
        if x in (5, 6, 7, 24, 25, 26):
            return 14
        return 14

    body_pixels = set()
    for y, (xl, xr) in row_spans.items():
        for x in range(xl, xr + 1):
            body_pixels.add((x, y))

    # 1. Fill cobalt glass bottle (fan shoulders top plane + wedge front + flat foot)
    for y in range(8, 30):
        xl, xr = row_spans[y]
        for x in range(xl, xr + 1):
            is_outline = (
                (x - 1, y) not in body_pixels
                or (x + 1, y) not in body_pixels
                or (x, y - 1) not in body_pixels
                or (x, y + 1) not in body_pixels
            )
            if is_outline:
                px(img, x, y, blue[0])
                continue

            ry = ridge_y(x)
            if y < ry:
                # 3/4 top plane of fan-shaped shoulders
                if x <= 12:
                    col = blue[4]
                elif x <= 19:
                    col = blue[3]
                else:
                    col = blue[2]
                # Radial fan shoulder facets/ribs
                if (x + y) in (17, 21) and x <= 13:
                    col = blue[5]
                elif (y - x) == -13 and x >= 21:
                    col = blue[3]
                px(img, x, y, col)
            elif y == ry:
                # Front ridge of the fan shoulder
                if x <= 10:
                    col = blue[5]
                elif x <= 17:
                    col = blue[4]
                elif x <= 23:
                    col = blue[3]
                else:
                    col = blue[2]
                px(img, x, y, col)
            else:
                # Front wedge glass face and thick cobalt glass flat foot
                t = (x - xl) / max(1, (xr - xl))
                if x == xl + 1:
                    col = blue[5] if y <= 21 else blue[4]
                elif x == xr - 1:
                    col = blue[1]
                elif y == 15:
                    # Interior cobalt headspace above liquid
                    col = blue[2] if t < 0.45 else blue[1]
                elif 16 <= y <= 23:
                    # Broad amber liquid band across the front inside cobalt walls
                    if y == 16:
                        # Back/upper meniscus edge of 3/4 liquid surface
                        if t < 0.35:
                            col = orange[4]
                        elif t < 0.72:
                            col = orange[3]
                        else:
                            col = orange[2]
                    elif y == 17:
                        # Bright front meniscus line stretching across the broad wedge
                        if t < 0.28:
                            col = yellow[5]
                        elif t < 0.55:
                            col = yellow[4]
                        elif t < 0.78:
                            col = orange[4]
                        else:
                            col = orange[3]
                    elif y in (18, 19):
                        if t < 0.28:
                            col = yellow[4] if y == 18 else orange[4]
                        elif t < 0.62:
                            col = orange[4] if y == 18 else orange[3]
                        else:
                            col = orange[2]
                    elif y in (20, 21):
                        if t < 0.32:
                            col = orange[3]
                        elif t < 0.68:
                            col = orange[2]
                        else:
                            col = orange[1]
                    elif y == 22:
                        if t < 0.38:
                            col = orange[2]
                        elif t < 0.72:
                            col = orange[1]
                        else:
                            col = orange[0]
                    else:
                        # Transition at bottom of inner glass cavity
                        col = blue[2] if t < 0.4 else blue[1]
                elif y in (24, 25):
                    # Heavy solid cobalt glass punt above foot
                    if t < 0.35:
                        col = blue[4]
                    elif t < 0.68:
                        col = blue[2]
                    else:
                        col = blue[1]
                elif y == 26:
                    # Subtle horizontal waist crease above flat foot
                    col = blue[2] if t < 0.45 else blue[1]
                else:
                    # Molded narrow flat foot (y = 27..28)
                    if t < 0.35:
                        col = blue[5] if y == 27 else blue[4]
                    elif t < 0.68:
                        col = blue[3]
                    else:
                        col = blue[2] if y == 27 else blue[1]
                px(img, x, y, col)

    # Specular glass glints on fan shoulder and front glass face
    px(img, 6, 11, cw[5])
    px(img, 7, 11, cw[5])
    px(img, 7, 14, cw[5])
    px(img, 8, 14, cw[5])
    px(img, 7, 18, yellow[5])
    px(img, 8, 20, orange[5])

    # Neck cast shadow onto right fan shoulder
    px(img, 22, 9, blue[1])
    px(img, 22, 10, blue[1])
    px(img, 21, 11, blue[2])

    # 2. Square glass collar / neck sitting on fan shoulder top plane (x=10..21, y=6..10)
    hline(img, 10, 21, 6, blue[0])
    for y in (7, 8):
        px(img, 10, y, blue[0])
        px(img, 11, y, blue[4])
        px(img, 20, y, blue[2])
        px(img, 21, y, blue[0])
    # Front straight edge of square glass lip (y=9)
    px(img, 10, 9, blue[0])
    px(img, 11, 9, cw[5])
    hline(img, 12, 15, 9, blue[5])
    hline(img, 16, 18, 9, blue[4])
    hline(img, 19, 20, 9, blue[2])
    px(img, 21, 9, blue[0])
    # Short square neck base (y=10..11)
    px(img, 11, 10, blue[0])
    hline(img, 12, 15, 10, blue[4])
    hline(img, 16, 18, 10, blue[3])
    px(img, 19, 10, blue[2])
    px(img, 20, 10, blue[0])
    hline(img, 12, 15, 11, blue[2])
    hline(img, 16, 19, 11, blue[1])

    # 3. Square cork on top (x=12..19, y=2..8)
    hline(img, 12, 19, 2, cedar[0])
    for y in range(3, 9):
        px(img, 12, y, cedar[0])
        px(img, 19, y, cedar[0])

    # Cork 3/4 square top plane (y=3..5)
    hline(img, 13, 15, 3, cedar[6])
    hline(img, 16, 18, 3, cedar[5])
    px(img, 13, 4, cedar[6])
    hline(img, 14, 16, 4, cedar[5])
    px(img, 17, 4, cedar[4])
    px(img, 18, 4, cedar[5])
    # Crisp horizontal front edge of square cork top
    hline(img, 13, 16, 5, cedar[6])
    hline(img, 17, 18, 5, cedar[5])

    # Cork front face descending into neck (y=6..8)
    hline(img, 13, 15, 6, cedar[4])
    px(img, 16, 6, cedar[3])
    hline(img, 17, 18, 6, cedar[2])

    px(img, 13, 7, cedar[4])
    px(img, 14, 7, cedar[2])
    px(img, 15, 7, cedar[4])
    px(img, 16, 7, cedar[3])
    px(img, 17, 7, cedar[2])
    px(img, 18, 7, cedar[1])

    hline(img, 13, 15, 8, cedar[3])
    hline(img, 16, 18, 8, cedar[1])

    return img


def draw_poppyhead_potion_keg():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = random.Random(107)

    ink = PAL["ink"]
    foliage = PAL["foliage"]
    moss = PAL["moss"]
    kuro = PAL["kuro"]
    cream = PAL["cream"]

    # Soft opaque contact shadow under squat barrel
    draw.ellipse([6, 27, 26, 30], fill=ink[1])
    draw.ellipse([8, 28, 24, 30], fill=ink[0])

    # Precompute scalloped poppy-crown lid mask (top disc + 3D front lip)
    cx, cy = 15.5, 6.6
    rx, ry = 13.0, 4.25
    top_disc = set()
    lobe_val = {}
    rad_val = {}

    for y in range(1, 14):
        for x in range(1, 31):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            # 10 symmetric poppy-crown scallops around perimeter
            lobe = -math.cos(10.0 * (theta - math.pi / 2.0))
            r_lim = 0.92 + 0.115 * lobe
            lobe_val[(x, y)] = lobe
            rad_val[(x, y)] = r
            if r <= r_lim:
                top_disc.add((x, y))

    lid_lip = set()
    for y in range(6, 14):
        for x in range(1, 31):
            if (x, y) not in top_disc:
                if (x, y - 1) in top_disc or (y >= 8 and (x, y - 2) in top_disc):
                    lid_lip.add((x, y))

    lid_all = top_disc | lid_lip
    lid_bottom_by_x = {}
    for x in range(0, 32):
        ys = [y for (lx, y) in lid_all if lx == x]
        lid_bottom_by_x[x] = max(ys) if ys else 10

    # Squat green wooden barrel horizontal spans
    barrel_spans = {
        10: (6, 25),
        11: (6, 25),
        12: (5, 26),
        13: (5, 26),
        14: (5, 26),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (4, 27),
        24: (5, 26),
        25: (5, 26),
        26: (6, 25),
        27: (6, 25),
        28: (8, 23),
        29: (11, 20),
    }

    barrel_pixels = set()
    for y, (xl, xr) in barrel_spans.items():
        for x in range(xl, xr + 1):
            barrel_pixels.add((x, y))

    stave_fracs = [0.18, 0.36, 0.54, 0.72, 0.87]

    # 1. Draw squat green wooden keg staves
    for y in range(10, 30):
        xl, xr = barrel_spans[y]
        seams = {int(round(xl + sf * (xr - xl))) for sf in stave_fracs}
        for x in range(xl, xr + 1):
            is_outline = (
                (x - 1, y) not in barrel_pixels
                or (x + 1, y) not in barrel_pixels
                or (x, y + 1) not in barrel_pixels
            )
            if is_outline:
                px(img, x, y, foliage[0])
                continue

            t = (x - xl) / max(1, (xr - xl))
            if t < 0.10:
                idx = 3
            elif t < 0.22:
                idx = 4
            elif t < 0.36:
                idx = 5
            elif t < 0.56:
                idx = 4 if y < 23 else 3
            elif t < 0.74:
                idx = 3 if y < 23 else 2
            elif t < 0.88:
                idx = 2
            else:
                idx = 1

            # Subtle wood grain variation
            if rng.random() < 0.12 and x not in seams:
                idx = max(1, min(5, idx + rng.choice([-1, 1])))

            # Curved vertical wooden stave grooves
            if x in seams:
                idx = max(1, idx - 2) if t < 0.75 else 0

            # Scalloped overhang shadow cast by poppy-crown lid
            lb = lid_bottom_by_x.get(x, 11)
            if y == lb + 1:
                idx = 0 if t > 0.3 else 1
            elif y == lb + 2:
                idx = min(idx, 2 if t < 0.5 else 1)

            px(img, x, y, foliage[idx])

    # 2. Draw two dark hoops curving across the front in 3/4 perspective
    for hoop_base_y in (14, 23):
        for x in range(4, 28):
            dy = int(round(2.0 * (1.0 - ((x - 15.5) / 12.0) ** 2)))
            y0 = hoop_base_y + dy
            y1 = y0 + 1
            for hy in (y0, y1):
                if (x, hy) not in barrel_pixels:
                    continue
                xl, xr = barrel_spans[hy]
                if x == xl or x == xr:
                    px(img, x, hy, kuro[0])
                    continue
                t = (x - xl) / max(1, (xr - xl))
                if hy == y0:
                    if t < 0.16:
                        c_idx = 3
                    elif t < 0.38:
                        c_idx = 4
                    elif t < 0.64:
                        c_idx = 3
                    elif t < 0.82:
                        c_idx = 2
                    else:
                        c_idx = 1
                else:
                    if t < 0.38:
                        c_idx = 2
                    elif t < 0.72:
                        c_idx = 1
                    else:
                        c_idx = 0
                px(img, x, hy, kuro[c_idx])

            # Metallic rivets on hoops
            if x in (8, 22) and (x, y0) in barrel_pixels:
                px(img, x, y0, kuro[5] if x == 8 else kuro[3])

    # 3. Draw short ivory tap between the two dark hoops (center hoops at y=16..17 and y=25..26)
    # Cast shadow of tap onto green staves
    for sx, sy in [(18, 20), (18, 21), (18, 22), (17, 23), (17, 24)]:
        px(img, sx, sy, foliage[0])

    # Tap small T-handle (y=18..19), collar & forward spout (y=20..24)
    tap_pixels = {
        # Turn-key crossbar (y=18)
        (13, 18): cream[0], (14, 18): cream[6], (15, 18): cream[5], (16, 18): cream[4], (17, 18): cream[0],
        # Valve stem & upper bung collar (y=19)
        (13, 19): cream[0], (14, 19): cream[4], (15, 19): cream[5], (16, 19): cream[3], (17, 19): cream[0],
        # Horizontal short ivory barrel & escutcheon (y=20)
        (12, 20): cream[0], (13, 20): cream[4], (14, 20): cream[6], (15, 20): cream[6],
        (16, 20): cream[4], (17, 20): cream[2], (18, 20): cream[0],
        # Main spigot body curving forward (y=21)
        (12, 21): cream[0], (13, 21): cream[3], (14, 21): cream[5], (15, 21): cream[5],
        (16, 21): cream[3], (17, 21): cream[2], (18, 21): cream[0],
        # Downward nozzle bend (y=22)
        (13, 22): cream[0], (14, 22): cream[5], (15, 22): cream[4], (16, 22): cream[2], (17, 22): cream[0],
        # Short spout tip (y=23)
        (13, 23): cream[0], (14, 23): cream[4], (15, 23): cream[3], (16, 23): cream[1], (17, 23): cream[0],
        # Nozzle opening right above lower hoop (y=24)
        (14, 24): cream[0], (15, 24): cream[0], (16, 24): cream[0],
    }
    for (tx, ty), col in tap_pixels.items():
        px(img, tx, ty, col)

    # 4. Draw broad scalloped lid shaped like a poppy crown (moss ramp)
    for (x, y) in lid_all:
        is_outer = (
            (x - 1, y) not in lid_all
            or (x + 1, y) not in lid_all
            or (x, y - 1) not in lid_all
            or (x, y + 1) not in lid_all
        )
        if is_outer:
            px(img, x, y, moss[0])
            continue

        if (x, y) in top_disc:
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = rad_val[(x, y)]
            lobe = lobe_val[(x, y)]
            is_front_bevel = (x, y + 1) in lid_lip

            if is_front_bevel:
                # Raised front rim of each scallop lobe
                if dx < -0.2:
                    col = moss[5]
                elif dx < 0.35:
                    col = moss[4]
                else:
                    col = moss[3]
            elif r < 0.20:
                # Central raised poppy stigma button
                col = moss[5] if (dx + dy) < 0 else moss[2]
            elif 0.20 <= r <= 0.82 and lobe < -0.64:
                # Signature radial poppy-crown stigma ridges running into scallop notches
                col = moss[1] if dx > -0.25 else moss[2]
            else:
                # Scallop lobe cushions lit from top-left
                light = -0.65 * dx - 0.55 * dy + 0.18 * lobe
                if light > 0.32:
                    col = moss[5]
                elif light > -0.08:
                    col = moss[4]
                elif light > -0.42:
                    col = moss[3]
                else:
                    col = moss[2]
            px(img, x, y, col)
        else:
            # 3D front vertical thickness of scalloped lid
            dx = (x - cx) / rx
            if dx < -0.25:
                col = moss[3]
            elif dx < 0.30:
                col = moss[2]
            else:
                col = moss[1]
            px(img, x, y, col)

    return img


def draw_ochre_pigment_pastels():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    ink = PAL["ink"]
    kinari = PAL["kinari"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]

    # 1. Soft opaque contact shadow under linen wrapper and jutting crosswise pastel end
    hline(img, 5, 26, 14, ink[1])
    hline(img, 7, 24, 14, ink[0])
    hline(img, 3, 28, 13, ink[1])
    hline(img, 6, 26, 13, ink[0])
    hline(img, 28, 30, 12, ink[1])
    # Shadow directly beneath forward-facing blunt yellow pastel tip
    hline(img, 11, 18, 14, ink[0])
    hline(img, 12, 17, 15, ink[1])
    hline(img, 13, 16, 15, ink[0])

    # 2. Half-open linen wrapper base cloth sheet (x=1..30, y=2..13)
    cloth_spans = {
        2: (7, 25),
        3: (5, 27),
        4: (4, 28),
        5: (3, 29),
        6: (2, 30),
        7: (1, 30),
        8: (1, 30),
        9: (1, 29),
        10: (2, 29),
        11: (3, 28),
        12: (4, 27),
        13: (6, 24),
    }
    cloth_pixels = set()
    for y, (xl, xr) in cloth_spans.items():
        for x in range(xl, xr + 1):
            cloth_pixels.add((x, y))

    for y, (xl, xr) in cloth_spans.items():
        for x in range(xl, xr + 1):
            is_outline = (
                (x - 1, y) not in cloth_pixels
                or (x + 1, y) not in cloth_pixels
                or (x, y - 1) not in cloth_pixels
                or (x, y + 1) not in cloth_pixels
            )
            if is_outline:
                px(img, x, y, kinari[0])
                continue

            # Open top-left & front linen flaps vs shaded inner pocket bed
            if x <= 6 or (y == 3 and x <= 18):
                col = kinari[5] if (x + y) % 3 != 0 else kinari[4]
            elif y >= 11:
                col = kinari[4] if x < 15 else kinari[3]
            else:
                col = kinari[3] if (x + y) % 2 == 0 else kinari[2]
            px(img, x, y, col)

    # Subtle ochre pigment dust smudges on the open left linen flap
    px(img, 3, 6, yellow[3])
    px(img, 3, 9, orange[3])
    px(img, 8, 12, orange[3])

    # 3. Stick 1 (back thick horizontal golden-ochre stick, y=3..6, x=5..24)
    hline(img, 6, 24, 3, yellow[0])
    hline(img, 6, 24, 6, yellow[0])
    px(img, 5, 4, yellow[0])
    px(img, 5, 5, yellow[0])
    # Blunt left end of Stick 1
    px(img, 6, 4, yellow[5])
    px(img, 6, 5, yellow[4])
    px(img, 7, 4, yellow[3])
    px(img, 7, 5, yellow[2])
    # Cylindrical/pastel body of Stick 1 (top plane y=4, front face y=5)
    hline(img, 8, 13, 4, yellow[5])
    hline(img, 14, 20, 4, yellow[4])
    hline(img, 21, 24, 4, yellow[3])
    hline(img, 8, 15, 5, yellow[3])
    hline(img, 16, 24, 5, yellow[2])

    # 4. Stick 2 (front thick horizontal warm-ochre stick, y=7..11, x=4..25)
    hline(img, 5, 25, 7, orange[0])
    hline(img, 5, 25, 11, orange[0])
    for y in (8, 9, 10):
        px(img, 4, y, orange[0])
    # Blunt left end of Stick 2
    px(img, 5, 8, orange[5])
    px(img, 5, 9, orange[4])
    px(img, 5, 10, orange[3])
    px(img, 6, 8, orange[3])
    px(img, 6, 9, orange[3])
    px(img, 6, 10, orange[2])
    # Stick 2 top plane (y=8) and front faces (y=9..10)
    hline(img, 7, 11, 8, orange[5])
    hline(img, 12, 19, 8, orange[4])
    hline(img, 20, 25, 8, orange[3])

    hline(img, 7, 12, 9, orange[4])
    hline(img, 13, 19, 9, orange[3])
    hline(img, 20, 25, 9, orange[2])

    hline(img, 7, 14, 10, orange[2])
    hline(img, 15, 25, 10, orange[1])

    # Cast shadow of Stick 2 onto open front linen flap
    hline(img, 6, 20, 12, kinari[1])

    # 5. Folded-over right flap of the half-open linen wrapper (tucking right ends of Sticks 1 & 2)
    for y in range(3, 13):
        _, xr = cloth_spans[y]
        x_fold = 20 + (y - 3) // 3
        # Shadow cast by cloth fold onto sticks entering the pocket
        if y in (4, 5):
            px(img, x_fold - 1, y, yellow[1])
        elif y in (8, 9, 10):
            px(img, x_fold - 1, y, orange[1])

        for x in range(x_fold, xr + 1):
            is_edge = (
                x == x_fold
                or x == xr
                or y == 3
                or y == 12
                or (x, y - 1) not in cloth_pixels
                or (x, y + 1) not in cloth_pixels
            )
            if is_edge:
                px(img, x, y, kinari[0])
            elif x == x_fold + 1:
                # Lit folded cloth hem
                px(img, x, y, kinari[5] if y <= 9 else kinari[4])
            else:
                # Cloth draping with volume over the two sticks underneath
                if y in (4, 5):
                    col = kinari[4] if x < xr - 2 else kinari[3]
                elif y in (6, 7):
                    col = kinari[2] if x < xr - 2 else kinari[1]
                elif y in (8, 9):
                    col = kinari[4] if x < xr - 2 else kinari[3]
                else:
                    col = kinari[2] if x < xr - 2 else kinari[1]
                px(img, x, y, col)

    # Diagonal fold corner crease connecting open front flap to right pocket
    px(img, 21, 12, kinari[1])
    px(img, 22, 12, kinari[0])

    # 6. Third thick ochre stick resting crosswise on top, blunt yellow end facing forward
    # Drop shadow cast by crosswise stick onto Stick 1, Stick 2, and front linen
    px(img, 19, 4, yellow[1])
    px(img, 19, 5, yellow[1])
    px(img, 19, 6, yellow[0])
    px(img, 18, 8, orange[1])
    px(img, 18, 9, orange[1])
    px(img, 18, 10, orange[0])
    px(img, 18, 11, kinari[1])
    px(img, 18, 12, kinari[1])

    # Rounded back cap & 3/4 top barrel plane of crosswise stick (y=1..8)
    hline(img, 13, 17, 1, yellow[0])

    px(img, 12, 2, yellow[0])
    hline(img, 13, 15, 2, yellow[5])
    px(img, 16, 2, yellow[4])
    px(img, 17, 2, yellow[3])
    px(img, 18, 2, yellow[0])

    for y in (3, 4):
        px(img, 12, y, yellow[0])
        px(img, 13, y, yellow[5])
        px(img, 14, y, yellow[4])
        px(img, 15, y, yellow[4] if y == 3 else yellow[3])
        px(img, 16, y, yellow[3])
        px(img, 17, y, yellow[2])
        px(img, 18, y, yellow[0])

    px(img, 11, 5, yellow[0])
    px(img, 12, 5, yellow[5])
    hline(img, 13, 15, 5, yellow[4])
    px(img, 16, 5, yellow[3])
    px(img, 17, 5, yellow[2])
    px(img, 18, 5, yellow[0])

    for y in (6, 7):
        px(img, 11, y, yellow[0])
        px(img, 12, y, yellow[5])
        hline(img, 13, 14, y, yellow[4])
        px(img, 15, y, yellow[3])
        px(img, 16, y, yellow[2])
        px(img, 17, y, yellow[0])

    # Subtle chamfer groove behind the forward-facing blunt yellow tip (y=8)
    px(img, 11, 8, yellow[0])
    px(img, 12, 8, yellow[3])
    hline(img, 13, 15, 8, yellow[2])
    px(img, 16, 8, yellow[1])
    px(img, 17, 8, yellow[0])

    # Blunt yellow circular/beveled end facing directly forward (y=9..13, x=11..17)
    px(img, 11, 9, yellow[0])
    hline(img, 12, 14, 9, yellow[5])
    px(img, 15, 9, yellow[4])
    px(img, 16, 9, yellow[3])
    px(img, 17, 9, yellow[0])

    px(img, 11, 10, yellow[0])
    px(img, 12, 10, yellow[5])
    hline(img, 13, 15, 10, yellow[4])
    px(img, 16, 10, yellow[3])
    px(img, 17, 10, yellow[0])

    px(img, 11, 11, yellow[0])
    hline(img, 12, 14, 11, yellow[4])
    hline(img, 15, 16, 11, yellow[3])
    px(img, 17, 11, yellow[0])

    px(img, 11, 12, yellow[0])
    px(img, 12, 12, yellow[4])
    hline(img, 13, 15, 12, yellow[3])
    px(img, 16, 12, yellow[2])
    px(img, 17, 12, yellow[0])

    hline(img, 12, 16, 13, yellow[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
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
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wedge-elixir-bottle", (32, 32), draw_wedge_elixir_bottle()),
        ("fa-poppyhead-potion-keg", (32, 32), draw_poppyhead_potion_keg()),
        ("fa-ochre-pigment-pastels", (32, 16), draw_ochre_pigment_pastels()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()