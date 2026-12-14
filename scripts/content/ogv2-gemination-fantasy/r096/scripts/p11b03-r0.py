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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGBS = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, col)


def draw_tipped_cauldron(
    img,
    cx,
    belly_cy,
    belly_rx,
    belly_ry,
    rim_cy,
    rim_rx,
    rim_ry,
    mouth_cy,
    mouth_rx,
    mouth_ry,
    handle_y,
    handle_half_w,
):
    kuro = RAMPS["kuro"]
    w, h = img.size

    in_belly = set()
    in_rim = set()
    in_mouth = set()

    for y in range(h):
        for x in range(w):
            db = ((x - cx) / belly_rx) ** 2 + ((y - belly_cy) / belly_ry) ** 2
            if db <= 1.0:
                in_belly.add((x, y))
            dr = ((x - cx) / rim_rx) ** 2 + ((y - rim_cy) / rim_ry) ** 2
            if dr <= 1.0:
                in_rim.add((x, y))
            dm = ((x - cx) / mouth_rx) ** 2 + ((y - mouth_cy) / mouth_ry) ** 2
            if dm <= 1.0:
                in_mouth.add((x, y))

    in_pot = in_belly | in_rim

    # 1. Draw upper receding cauldron body (top plane in 3/4 view)
    lx, ly = cx - belly_rx * 0.38, belly_cy - belly_ry * 0.52
    for (x, y) in in_belly:
        if (x, y) in in_rim:
            continue
        is_edge = any((x + dx, y + dy) not in in_pot for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, kuro[0])
            continue
        # Neck crease right behind the rolled front rim
        near_rim = any((x + dx, y + dy) in in_rim for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if near_rim:
            put(img, x, y, kuro[1] if x < cx else kuro[0])
            continue

        dist_l = math.hypot((x - lx) / belly_rx, (y - ly) / belly_ry)
        if dist_l < 0.24:
            col = kuro[6]
        elif dist_l < 0.48:
            col = kuro[5]
        elif dist_l < 0.78:
            col = kuro[4]
        elif dist_l < 1.08:
            col = kuro[3]
        elif dist_l < 1.32:
            col = kuro[2]
        else:
            col = kuro[1]
        put(img, x, y, col)

    # 2. Draw rolled circular front rim and plain dark open mouth
    for (x, y) in in_rim:
        if (x, y) in in_mouth:
            # Plain dark hollow circle interior (no spots/features inside)
            dm = math.hypot((x - cx) / mouth_rx, (y - mouth_cy) / mouth_ry)
            if dm > 0.72 and (x - cx) + (y - mouth_cy) > 1.2:
                put(img, x, y, kuro[1])
            else:
                put(img, x, y, kuro[0])
            continue

        is_outer_pot_edge = any(
            (x + dx, y + dy) not in in_pot for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer_pot_edge:
            put(img, x, y, kuro[0])
            continue

        # Rolled rim shading (lit from top-left)
        ang_score = ((x - cx) / rim_rx) + ((y - rim_cy) / rim_ry)
        if ang_score < -0.85:
            col = kuro[6]
        elif ang_score < -0.30:
            col = kuro[5]
        elif ang_score < 0.35:
            col = kuro[4]
        elif ang_score < 0.95:
            col = kuro[3]
        else:
            col = kuro[2]
        put(img, x, y, col)

    # 3. Arched wrought-iron handle on top
    hx0 = int(round(cx - handle_half_w))
    hx1 = int(round(cx + handle_half_w))
    # Top arch outline
    hline(img, hx0 + 1, hx1 - 1, handle_y, kuro[0])
    # Arch bar
    put(img, hx0, handle_y + 1, kuro[0])
    for x in range(hx0 + 1, hx1):
        if x <= cx - 1:
            put(img, x, handle_y + 1, kuro[6] if x == hx0 + 2 else kuro[5])
        elif x <= cx + 1:
            put(img, x, handle_y + 1, kuro[5])
        else:
            put(img, x, handle_y + 1, kuro[3])
    put(img, hx1, handle_y + 1, kuro[0])

    # Handle pillars with open gap underneath
    for dy in (2, 3):
        yy = handle_y + dy
        if dy == 2:
            put(img, hx0, yy, kuro[0])
            put(img, hx0 + 1, yy, kuro[4])
            # Keep gap open between pillars if above pot
            for gx in range(hx0 + 2, hx1 - 1):
                if (gx, yy) not in in_pot:
                    put(img, gx, yy, (0, 0, 0, 0))
            put(img, hx1 - 1, yy, kuro[2])
            put(img, hx1, yy, kuro[0])
        else:
            put(img, hx0, yy, kuro[0])
            put(img, hx0 + 1, yy, kuro[3])
            put(img, hx1 - 1, yy, kuro[2])
            put(img, hx1, yy, kuro[0])


def make_iron_cauldrons_on_edge():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = RAMPS["wood"]
    pave = RAMPS["pavement"]
    asph = RAMPS["asphalt"]
    kuro = RAMPS["kuro"]

    # Soft opaque contact shadow beneath rack
    hline(img, 3, 44, 30, pave[0])
    hline(img, 2, 45, 29, pave[0])
    hline(img, 4, 43, 28, pave[0])
    hline(img, 4, 43, 29, asph[0])
    hline(img, 3, 6, 30, asph[0])
    hline(img, 22, 26, 30, asph[0])
    hline(img, 41, 44, 30, asph[0])

    # Wooden shelf rack: upper back cross-shelf rail (3/4 top plane clearly visible)
    hline(img, 4, 43, 8, wood[0])
    hline(img, 4, 43, 9, wood[5])
    hline(img, 6, 20, 9, wood[6])
    hline(img, 26, 36, 9, wood[6])
    hline(img, 4, 43, 10, wood[5])
    hline(img, 4, 43, 11, wood[3])
    hline(img, 4, 43, 12, wood[2])
    hline(img, 4, 43, 13, wood[1])

    # Lower wooden shelf deck inside rack
    rect(img, 5, 17, 42, 18, wood[1])
    rect(img, 5, 19, 42, 21, wood[3])
    hline(img, 5, 22, 19, wood[4])
    hline(img, 26, 41, 19, wood[4])
    # Cast shadow pockets on lower shelf deck where cauldrons sit
    rect(img, 8, 19, 20, 22, wood[1])
    rect(img, 28, 19, 39, 22, wood[1])

    # Middle vertical oak divider post (x=23..25)
    hline(img, 23, 25, 8, wood[0])
    rect(img, 23, 9, 24, 10, wood[6])
    put(img, 25, 9, wood[5])
    put(img, 25, 10, wood[4])
    vline(img, 23, 11, 28, wood[4])
    vline(img, 24, 11, 28, wood[3])
    vline(img, 25, 11, 28, wood[1])
    hline(img, 23, 25, 29, wood[0])

    # Draw two tipped black iron cauldrons (slightly varied sizes to prevent symmetry faces)
    draw_tipped_cauldron(
        img,
        cx=14.0,
        belly_cy=14.0,
        belly_rx=7.5,
        belly_ry=8.4,
        rim_cy=17.5,
        rim_rx=6.9,
        rim_ry=6.3,
        mouth_cy=17.8,
        mouth_rx=4.7,
        mouth_ry=4.3,
        handle_y=2,
        handle_half_w=3,
    )

    draw_tipped_cauldron(
        img,
        cx=33.5,
        belly_cy=14.8,
        belly_rx=6.8,
        belly_ry=7.7,
        rim_cy=18.0,
        rim_rx=6.2,
        rim_ry=5.7,
        mouth_cy=18.3,
        mouth_rx=4.1,
        mouth_ry=3.8,
        handle_y=3,
        handle_half_w=2.5,
    )

    # Notched front oak cradle rail holding both cauldrons on edge
    for x in range(5, 43):
        if x in (23, 24, 25):
            # Middle upright joins cleanly with front rail
            put(img, x, 21, wood[5] if x == 23 else wood[4])
            for y in range(22, 27):
                put(img, x, y, wood[4] if x == 23 else (wood[3] if x == 24 else wood[2]))
            put(img, x, 27, wood[0])
            continue

        top_y = 21
        in_notch = False
        is_left_slope = False

        if 8 <= x <= 20:
            dx = x - 14.0
            val = 1.0 - (dx / 6.6) ** 2
            if val > 0:
                top_y = int(round(21 + 3.2 * math.sqrt(val)))
                in_notch = top_y > 21
                is_left_slope = dx < -1.0
        elif 28 <= x <= 39:
            dx = x - 33.5
            val = 1.0 - (dx / 6.0) ** 2
            if val > 0:
                top_y = int(round(21 + 3.2 * math.sqrt(val)))
                in_notch = top_y > 21
                is_left_slope = dx < -1.0

        if not in_notch:
            put(img, x, 20, wood[0])
            put(img, x, 21, wood[6] if x < 23 else wood[5])
            for y in range(22, 27):
                col = wood[4] if (y in (22, 23) and x < 38) else wood[3]
                if y == 26:
                    col = wood[2]
                put(img, x, y, col)
            put(img, x, 27, wood[0])
        else:
            # Notch cradle seam hugging bottom of cauldron
            put(img, x, top_y, kuro[0])
            if top_y + 1 <= 26:
                put(img, x, top_y + 1, wood[5] if is_left_slope else wood[2])
            for y in range(top_y + 2, 27):
                put(img, x, y, wood[3] if y < 26 else wood[2])
            put(img, x, 27, wood[0])

    # Wood grain texture accents on front rail
    hline(img, 6, 8, 24, wood[4])
    hline(img, 21, 24, 24, wood[5])
    hline(img, 39, 41, 25, wood[2])

    # Left upright oak side panel/post (x=2..5, y=8..29)
    hline(img, 2, 5, 8, wood[0])
    vline(img, 2, 9, 28, wood[0])
    rect(img, 3, 9, 4, 10, wood[6])
    put(img, 5, 9, wood[5])
    put(img, 5, 10, wood[4])
    hline(img, 3, 4, 11, wood[5])
    put(img, 5, 11, wood[2])
    for y in range(12, 29):
        put(img, 3, y, wood[5] if y in (13, 14, 15, 21, 22) else wood[4])
        put(img, 4, y, wood[3])
        put(img, 5, y, wood[2] if y < 21 else wood[1])
    hline(img, 2, 5, 29, wood[0])

    # Right upright oak side panel/post (x=42..45, y=8..29)
    hline(img, 42, 45, 8, wood[0])
    vline(img, 45, 9, 28, wood[0])
    rect(img, 42, 9, 43, 10, wood[5])
    rect(img, 44, 9, 44, 10, wood[4])
    hline(img, 43, 44, 11, wood[4])
    put(img, 42, 11, wood[2])
    for y in range(12, 29):
        put(img, 42, y, wood[0] if y < 20 else wood[1])
        put(img, 43, y, wood[4] if y < 23 else wood[3])
        put(img, 44, y, wood[2])
    hline(img, 42, 45, 29, wood[0])

    # Oak joinery pegs on end uprights
    put(img, 4, 23, wood[1])
    put(img, 24, 23, wood[1])
    put(img, 43, 23, wood[1])

    return img


def make_copper_pot_patch_bench():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = RAMPS["wood"]
    dwood = RAMPS["darkwood"]
    copper = RAMPS["orange"]
    cream = RAMPS["cream"]
    steel = RAMPS["steel"]
    kuro = RAMPS["kuro"]
    pave = RAMPS["pavement"]
    asph = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under splayed workbench legs
    hline(img, 3, 28, 29, pave[0])
    hline(img, 2, 7, 30, pave[0])
    hline(img, 23, 28, 30, pave[0])
    hline(img, 6, 27, 28, pave[0])
    rect(img, 3, 29, 6, 30, asph[0])
    rect(img, 24, 29, 27, 30, asph[0])
    hline(img, 7, 10, 28, asph[0])
    hline(img, 25, 28, 28, asph[0])

    # 2. Back legs of angled workbench (depth)
    for y in range(22, 28):
        put(img, 7, y, wood[0])
        put(img, 8, y, wood[2])
        put(img, 9, y, wood[1])
        put(img, 10, y, wood[0])
    hline(img, 7, 10, 27, wood[0])

    for y in range(19, 28):
        sx = 26 if y < 24 else 27
        put(img, sx, y, wood[0])
        put(img, sx + 1, y, wood[2])
        put(img, sx + 2, y, wood[1])
        put(img, sx + 3, y, wood[0])
    hline(img, 27, 30, 27, wood[0])

    # Lower wooden stretcher bar connecting leg frames
    hline(img, 5, 25, 24, wood[0])
    hline(img, 5, 25, 25, wood[4])
    hline(img, 5, 25, 26, wood[2])
    hline(img, 5, 25, 27, wood[0])

    # 3. Front two splayed oak feet/legs
    for y in range(22, 30):
        # Left splayed oak leg
        lx = 4 if y < 25 else (3 if y < 28 else 2)
        if y == 29:
            hline(img, lx, lx + 3, y, wood[0])
        else:
            put(img, lx, y, wood[0])
            put(img, lx + 1, y, wood[5] if y < 26 else wood[4])
            put(img, lx + 2, y, wood[3])
            put(img, lx + 3, y, wood[0])

        # Right splayed oak leg
        rx = 22 if y < 25 else (23 if y < 28 else 24)
        if y == 29:
            hline(img, rx, rx + 3, y, wood[0])
        else:
            put(img, rx, y, wood[0])
            put(img, rx + 1, y, wood[4])
            put(img, rx + 2, y, wood[2])
            put(img, rx + 3, y, wood[0])

    # 4. Workbench tabletop & angled right side face (3/4 top-down at an angle)
    # Top plane spans y=12..19, shifting from x=5..29 at y=12 to x=2..26 at y=19
    hline(img, 5, 29, 12, wood[0])
    for y in range(13, 20):
        t = (y - 13) / 6.0
        xl = int(round(4 - 2 * t))
        xr = int(round(29 - 3 * t))
        put(img, xl, y, wood[0])
        for x in range(xl + 1, xr):
            if y == 19:
                col = wood[6] if x < 18 else wood[5]
            elif y in (15, 17):
                # Subtle horizontal plank seams
                col = wood[3] if (x + y) % 7 != 0 else wood[4]
            else:
                col = wood[5] if x < 14 else wood[4]
            put(img, x, y, col)
        put(img, xr, y, wood[0])

    # Front workbench apron (x=2..26, y=20..22)
    for y in (20, 21):
        put(img, 2, y, wood[0])
        for x in range(3, 26):
            col = wood[4] if (y == 20 and x < 15) else wood[3]
            if x > 21 and y == 21:
                col = wood[2]
            put(img, x, y, col)
        put(img, 26, y, wood[1])
    hline(img, 2, 26, 22, wood[0])
    # Joinery pegs on front apron
    put(img, 5, 21, wood[1])
    put(img, 23, 21, wood[1])

    # Angled right side end-face of workbench (x=27..29, y=13..21)
    for x in range(27, 30):
        top_edge = 19 - (x - 26) * 2
        bot_edge = 22 - (x - 26) * 2
        for y in range(max(13, top_edge), bot_edge):
            put(img, x, y, wood[2] if y == top_edge else wood[1])
        put(img, x, bot_edge, wood[0])
    vline(img, 29, 13, 16, wood[0])

    # Cast shadow of overturned pot onto workbench top
    hline(img, 6, 20, 17, wood[2])
    hline(img, 7, 20, 18, wood[2])
    hline(img, 17, 20, 16, wood[2])

    # 5. Back-right wrought-iron pot ear handle (near overturned rim in 3/4 view)
    hline(img, 18, 19, 10, kuro[0])
    put(img, 20, 11, kuro[0])
    put(img, 20, 12, kuro[0])
    put(img, 19, 11, kuro[4])
    put(img, 19, 12, kuro[2])
    hline(img, 18, 19, 13, kuro[0])

    # 6. Copper pot lying bottom-up on workbench (x=4..19, y=3..17)
    # Cylindrical pot side walls (x=5..18, y=7..14)
    for y in range(7, 15):
        put(img, 5, y, copper[0])
        put(img, 6, y, copper[3])
        put(img, 7, y, copper[4])
        put(img, 8, y, copper[5])
        put(img, 9, y, copper[4])
        put(img, 10, y, copper[3])
        put(img, 11, y, copper[3])
        put(img, 12, y, copper[3])
        put(img, 13, y, copper[2])
        put(img, 14, y, copper[2])
        put(img, 15, y, copper[2])
        put(img, 16, y, copper[1])
        put(img, 17, y, copper[1])
        put(img, 18, y, copper[0])

    # Rolled wide pot rim resting flat on tabletop (x=4..19, y=15..17)
    for y in (15, 16):
        put(img, 4, y, copper[0])
        put(img, 5, y, copper[3] if y == 15 else copper[2])
        put(img, 6, y, copper[5] if y == 15 else copper[4])
        put(img, 7, y, copper[5] if y == 15 else copper[4])
        put(img, 8, y, copper[4])
        put(img, 9, y, copper[4] if y == 15 else copper[3])
        put(img, 10, y, copper[3])
        put(img, 11, y, copper[3])
        put(img, 12, y, copper[2])
        put(img, 13, y, copper[2])
        put(img, 14, y, copper[2])
        put(img, 15, y, copper[1])
        put(img, 16, y, copper[1])
        put(img, 17, y, copper[1])
        put(img, 18, y, copper[1])
        put(img, 19, y, copper[0])
    hline(img, 5, 18, 17, copper[0])

    # Flat circular pot bottom plane on top (x=6..17, y=3..7) - clearly flat pot base, not a dome helmet
    hline(img, 8, 15, 3, copper[0])
    put(img, 6, 4, copper[0])
    put(img, 7, 4, copper[0])
    hline(img, 8, 12, 4, copper[4])
    hline(img, 13, 15, 4, copper[3])
    put(img, 16, 4, copper[0])
    put(img, 17, 4, copper[0])

    put(img, 6, 5, copper[0])
    put(img, 7, 5, copper[5])
    put(img, 8, 5, copper[4])
    # Stamped recessed base ring detail on flat pot underside
    hline(img, 9, 14, 5, copper[2])
    put(img, 15, 5, copper[3])
    put(img, 16, 5, copper[2])
    put(img, 17, 5, copper[0])

    put(img, 6, 6, copper[0])
    put(img, 7, 6, copper[5])
    hline(img, 8, 12, 6, copper[4])
    hline(img, 13, 15, 6, copper[3])
    put(img, 16, 6, copper[2])
    put(img, 17, 6, copper[0])

    # Crisp front shoulder bevel between flat bottom and side wall
    put(img, 5, 7, copper[0])
    hline(img, 6, 10, 7, copper[5])
    hline(img, 11, 14, 7, copper[4])
    hline(img, 15, 16, 7, copper[3])
    put(img, 17, 7, copper[2])
    put(img, 18, 7, copper[0])

    # Front-left wrought-iron pot ear handle near rim (x=2..5, y=11..14)
    hline(img, 3, 4, 11, kuro[0])
    put(img, 2, 12, kuro[0])
    put(img, 2, 13, kuro[0])
    put(img, 3, 12, kuro[5])
    put(img, 4, 12, kuro[3])
    put(img, 3, 13, kuro[2])
    put(img, 4, 13, kuro[1])
    hline(img, 3, 4, 14, kuro[0])
    put(img, 5, 12, kuro[2])
    put(img, 5, 13, kuro[1])

    # 7. Riveted square pale metal patch on pot flank (x=10..15, y=9..14)
    patch_rows = [
        [cream[6], cream[5], cream[5], cream[5], cream[5], cream[3]],
        [cream[5], cream[0], cream[4], cream[4], cream[0], cream[2]],
        [cream[5], cream[4], cream[4], cream[3], cream[3], cream[2]],
        [cream[5], cream[4], cream[4], cream[3], cream[3], cream[2]],
        [cream[4], cream[0], cream[3], cream[3], cream[0], cream[2]],
        [cream[3], cream[2], cream[2], cream[2], cream[1], cream[1]],
    ]
    for dy, row in enumerate(patch_rows):
        for dx, col in enumerate(row):
            put(img, 10 + dx, 9 + dy, col)
    # 1px dark copper drop-shadow to right & bottom of raised patch
    vline(img, 16, 10, 14, copper[0])
    hline(img, 11, 15, 15, copper[1])

    # 8. Small tinner's hammer lying beside pot on right side of workbench (x=21..27, y=12..18)
    # Cast shadow of hammer on wood benchtop
    put(img, 27, 14, wood[2])
    vline(img, 26, 16, 18, wood[2])

    # Steel hammer head (x=21..26, y=12..14)
    hline(img, 22, 25, 12, steel[0])
    put(img, 21, 13, steel[0])
    put(img, 22, 13, steel[6])
    put(img, 23, 13, steel[5])
    put(img, 24, 13, dwood[3])  # Handle wedge eye in head
    put(img, 25, 13, steel[5])
    put(img, 26, 13, steel[0])

    put(img, 21, 14, steel[0])
    put(img, 22, 14, steel[4])
    put(img, 23, 14, steel[2])
    put(img, 24, 14, steel[3])
    put(img, 25, 14, steel[1])
    put(img, 26, 14, steel[0])

    put(img, 22, 15, steel[0])
    put(img, 25, 15, steel[0])

    # Wooden hammer handle angled forward-right (y=15..18)
    put(img, 23, 15, dwood[5])
    put(img, 24, 15, dwood[3])

    put(img, 22, 16, dwood[0])
    put(img, 23, 16, dwood[5])
    put(img, 24, 16, dwood[3])
    put(img, 25, 16, dwood[0])

    put(img, 23, 17, dwood[0])
    put(img, 24, 17, dwood[5])
    put(img, 25, 17, dwood[2])
    put(img, 26, 17, dwood[0])

    hline(img, 24, 25, 18, dwood[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(0)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-iron-cauldrons-on-edge", (48, 32), make_iron_cauldrons_on_edge()),
        ("fa-copper-pot-patch-bench", (32, 32), make_copper_pot_patch_bench()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()