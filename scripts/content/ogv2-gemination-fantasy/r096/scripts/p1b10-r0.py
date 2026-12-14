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


def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, col)


def validate_image(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_blanket_sling():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    fw = PAL["floorwood"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    yel = PAL["yellow"]

    # 1. Ground contact shadows (opaque dark ramp pixels)
    hline(img, 1, 5, 29, ink[1])
    hline(img, 2, 4, 28, ink[0])
    hline(img, 6, 10, 29, ink[1])
    hline(img, 7, 9, 28, ink[0])
    hline(img, 37, 41, 29, ink[1])
    hline(img, 38, 40, 28, ink[0])
    hline(img, 42, 46, 29, ink[1])
    hline(img, 43, 45, 28, ink[0])

    # Back leg contact shadows & central sling drop shadow
    hline(img, 4, 7, 23, ink[1])
    px(img, 5, 23, ink[0])
    hline(img, 40, 43, 23, ink[1])
    px(img, 41, 23, ink[0])
    hline(img, 14, 33, 29, ink[1])
    hline(img, 17, 30, 28, ink[1])
    hline(img, 20, 27, 28, ink[0])

    # 2. Back trestle legs (under back end of top rails)
    for y in range(12, 23):
        px(img, 4, y, wood[0])
        px(img, 5, y, wood[2])
        px(img, 6, y, wood[1])
        px(img, 7, y, wood[0])

        px(img, 40, y, wood[0])
        px(img, 41, y, wood[2])
        px(img, 42, y, wood[1])
        px(img, 43, y, wood[0])

    # 3. Left & Right low log trestle top rails (running front-to-back in 3/4 view)
    # Left rail: x=3..8, y=5..15
    hline(img, 4, 7, 4, wood[0])
    for y in range(5, 15):
        px(img, 3, y, wood[0])
        px(img, 4, y, wood[4])
        px(img, 5, y, wood[5])
        px(img, 6, y, wood[3])
        px(img, 7, y, wood[2])
        px(img, 8, y, wood[0])
    px(img, 6, 6, wood[2])
    px(img, 5, 14, wood[4])

    # Right rail: x=39..44, y=5..15
    hline(img, 40, 43, 4, wood[0])
    for y in range(5, 15):
        px(img, 39, y, wood[0])
        px(img, 40, y, wood[4])
        px(img, 41, y, wood[3])
        px(img, 42, y, wood[2])
        px(img, 43, y, wood[1])
        px(img, 44, y, wood[0])
    px(img, 41, 6, wood[2])

    # 4. Deep tan leather sling: back trough, rail wraps, and sagging front belly
    # Back leather lip visible behind/between rails & rolls
    hline(img, 8, 39, 6, fw[0])
    hline(img, 8, 39, 7, fw[2])
    hline(img, 8, 39, 8, fw[1])

    # Leather sleeve wrapping over Left log rail (y=7..13, x=3..8)
    hline(img, 3, 8, 7, fw[0])
    for y in range(8, 13):
        px(img, 3, y, fw[0])
        px(img, 4, y, fw[4])
        px(img, 5, y, fw[5])
        px(img, 6, y, fw[3])
        px(img, 7, y, fw[2])
        px(img, 8, y, fw[1])
    hline(img, 3, 8, 13, fw[0])
    px(img, 5, 9, yel[4])
    px(img, 5, 11, yel[4])

    # Leather sleeve wrapping over Right log rail (y=7..13, x=39..44)
    hline(img, 39, 44, 7, fw[0])
    for y in range(8, 13):
        px(img, 39, y, fw[1])
        px(img, 40, y, fw[4])
        px(img, 41, y, fw[3])
        px(img, 42, y, fw[2])
        px(img, 43, y, fw[1])
        px(img, 44, y, fw[0])
    hline(img, 39, 44, 13, fw[0])
    px(img, 41, 9, yel[3])
    px(img, 41, 11, yel[3])

    # Sagging leather hammock body stretching between x=8 and x=39
    for x in range(8, 40):
        dist = abs(x - 23.5)
        # Smooth hammock sag: deepest (y_bot=26) in center, rising toward rails
        if dist < 5.5:
            y_bot = 26
        elif dist < 10.5:
            y_bot = 25
        elif dist < 13.5:
            y_bot = 24
        elif dist < 15.0:
            y_bot = 21
        else:
            y_bot = 18

        y_top = 9 if dist >= 13.5 else 13
        for y in range(y_top, y_bot + 1):
            if y == y_bot:
                px(img, x, y, fw[0])
            elif y == y_bot - 1:
                px(img, x, y, fw[1])
            elif y == y_bot - 2:
                px(img, x, y, fw[2])
            elif y == y_bot - 3:
                px(img, x, y, fw[3])
            else:
                px(img, x, y, fw[3] if x < 24 else fw[2])

        # Stitched bright tan front leather edge curving under the rolls
        if 9 <= x <= 38:
            lip_y = y_bot - 4 if dist < 13.5 else 14
            px(img, x, lip_y, fw[5] if x < 26 else fw[4])
            if dist >= 13.5:
                px(img, x, 13, fw[4])

    # Tension creases on side wings of the leather sling
    px(img, 9, 16, fw[4])
    px(img, 9, 17, fw[2])
    px(img, 10, 19, fw[4])
    px(img, 38, 16, fw[3])
    px(img, 38, 17, fw[1])
    px(img, 37, 19, fw[3])

    # 5. Three rolled blue wool blankets with spiral ends facing forward
    # Template for 9x9 front rolled face (-4..+4 in dx, dy); top arch uses soft edge to join cylinder
    spiral_face_cw = [
        [-1, -1,  2,  3,  3,  2,  1, -1, -1],
        [-1,  2,  5,  5,  5,  4,  3,  1, -1],
        [ 0,  5,  4,  1,  1,  1,  3,  2,  0],
        [ 0,  5,  1,  5,  4,  3,  1,  2,  0],
        [ 0,  4,  1,  4,  0,  1,  3,  2,  0],
        [ 0,  4,  1,  3,  3,  3,  2,  1,  0],
        [ 0,  3,  2,  1,  1,  1,  1,  2,  0],
        [-1,  0,  3,  2,  2,  2,  2,  0, -1],
        [-1, -1,  0,  0,  0,  0,  0, -1, -1],
    ]

    rolls = [
        (14, 16, 4, False),  # Left roll: x=10..18
        (23, 17, 5, True),   # Center roll (sits 1px lower in sag): x=19..27
        (32, 16, 4, False),  # Right roll: x=28..36
    ]

    for cx, cy, back_y, flip_spiral in rolls:
        # Top receding wool cylinder
        hline(img, cx - 2, cx + 2, back_y, blue[0])
        px(img, cx - 3, back_y + 1, blue[0])
        px(img, cx - 2, back_y + 1, blue[4])
        px(img, cx - 1, back_y + 1, blue[5])
        px(img, cx, back_y + 1, blue[4])
        px(img, cx + 1, back_y + 1, blue[3])
        px(img, cx + 2, back_y + 1, blue[2])
        px(img, cx + 3, back_y + 1, blue[0])

        cyl_shades = [0, 4, 5, 5, 4, 3, 3, 2, 0]
        stripe_shades = [0, 3, 5, 5, 4, 4, 3, 2, 0]
        for y in range(back_y + 2, cy - 1):
            for i, dx in enumerate(range(-4, 5)):
                # Curved woven cream lodge stripe across top plane of wool roll
                curve_off = 1 if abs(dx) >= 3 else 0
                is_stripe = (y - curve_off) in (back_y + 3, back_y + 4)
                if dx in (-4, 4):
                    col = blue[0]
                elif is_stripe:
                    col = cream[stripe_shades[i]]
                else:
                    # Subtle wool weave dither
                    s = cyl_shades[i]
                    if (x_pos := cx + dx + y) % 5 == 0 and s > 2:
                        s -= 1
                    col = blue[s]
                px(img, cx + dx, y, col)

        # Front 9x9 spiral wool end facing forward
        for r_idx, dy in enumerate(range(-4, 5)):
            for c_idx, dx in enumerate(range(-4, 5)):
                src_c = (8 - c_idx) if flip_spiral else c_idx
                val = spiral_face_cw[r_idx][src_c]
                if val == -1:
                    continue
                # Re-bias lighting top-left when spiral is horizontally flipped
                if flip_spiral and val >= 2:
                    if dx < -1 and val < 5:
                        val += 1
                    elif dx > 1 and val > 2:
                        val -= 1
                px(img, cx + dx, cy + dy, blue[val])

    # Re-establish crisp stitched leather front lip peeking right under each blanket roll
    for cx, cy, _, _ in rolls:
        hline(img, cx - 2, cx + 2, cy + 5, fw[5] if cx < 28 else fw[4])

    # 6. Front faces & A-frame legs of Left and Right low log trestles
    # Left trestle front legs (y=18..28) + cross peg
    for step in range(11):
        y = 18 + step
        lx = 3 - (step // 4)
        rx = 6 + (step // 4)
        # Outer-left leg
        px(img, lx, y, wood[0])
        px(img, lx + 1, y, wood[4])
        px(img, lx + 2, y, wood[0])
        # Inner-left leg
        px(img, rx, y, wood[0])
        px(img, rx + 1, y, wood[3])
        px(img, rx + 2, y, wood[0])
    hline(img, 4, 7, 22, wood[4])
    hline(img, 4, 7, 23, wood[0])

    # Right trestle front legs (y=18..28) + cross peg
    for step in range(11):
        y = 18 + step
        lx = 39 - (step // 4)
        rx = 42 + (step // 4)
        # Inner-right leg
        px(img, lx, y, wood[0])
        px(img, lx + 1, y, wood[3])
        px(img, lx + 2, y, wood[0])
        # Outer-right leg
        px(img, rx, y, wood[0])
        px(img, rx + 1, y, wood[2])
        px(img, rx + 2, y, wood[0])
    hline(img, 40, 43, 22, wood[3])
    hline(img, 40, 43, 23, wood[0])

    # Front circular cut log faces on top rails (6x6 rounded log ends)
    log_end_mask = [
        [0, 1, 1, 1, 1, 0],
        [1, 5, 5, 4, 3, 1],
        [1, 5, 4, 2, 3, 1],
        [1, 4, 3, 4, 3, 1],
        [1, 4, 3, 3, 2, 1],
        [0, 1, 1, 1, 1, 0],
    ]
    for ry in range(6):
        for rx in range(6):
            m = log_end_mask[ry][rx]
            if m == 0:
                continue
            col_l = wood[0] if m == 1 else cedar[m]
            col_r = wood[0] if m == 1 else cedar[max(2, m - 1)]
            px(img, 3 + rx, 13 + ry, col_l)
            px(img, 39 + rx, 13 + ry, col_r)

    return img


def draw_biscuit_paddle_rack():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    cedar = PAL["cedar"]
    dw = PAL["darkwood"]
    wood = PAL["wood"]
    fol = PAL["foliage"]
    cream = PAL["cream"]
    org = PAL["orange"]

    # 1. Ground contact shadows under low pine stand feet & center leg
    hline(img, 2, 7, 29, ink[1])
    hline(img, 3, 6, 28, ink[0])
    hline(img, 21, 26, 29, ink[1])
    hline(img, 22, 25, 28, ink[0])
    hline(img, 40, 45, 29, ink[1])
    hline(img, 41, 44, 28, ink[0])
    # Back feet floor shadows
    hline(img, 3, 6, 19, ink[1])
    hline(img, 41, 44, 19, ink[1])

    # 2. Low pine stand (cedar ramp: blonde warm pine carpentry)
    # Back short feet
    rect(img, 3, 13, 5, 18, cedar[0])
    vline(img, 4, 13, 17, cedar[2])
    rect(img, 42, 13, 44, 18, cedar[0])
    vline(img, 43, 13, 17, cedar[1])

    # Back horizontal pine crossbar (x=6..41, y=8..11)
    hline(img, 6, 41, 8, cedar[0])
    hline(img, 6, 41, 9, cedar[5])
    hline(img, 6, 41, 10, cedar[3])
    hline(img, 6, 41, 11, cedar[0])

    # Center short support post under front rail (x=22..25, y=25..28)
    rect(img, 22, 25, 25, 28, cedar[0])
    vline(img, 23, 25, 27, cedar[4])
    vline(img, 24, 25, 27, cedar[2])

    # Front horizontal pine crossbar / apron (x=6..41, y=20..25)
    hline(img, 6, 41, 20, cedar[0])
    hline(img, 6, 41, 21, cedar[6])
    hline(img, 6, 41, 22, cedar[4])
    hline(img, 6, 41, 23, cedar[3])
    hline(img, 6, 41, 24, cedar[2])
    hline(img, 6, 41, 25, cedar[0])
    # Subtle pine wood grain along front rail
    hline(img, 18, 28, 23, cedar[4])
    hline(img, 9, 15, 24, cedar[3])

    # Left pine side frame & front leg (x=3..6, y=7..28)
    hline(img, 3, 6, 7, cedar[0])
    for y in range(8, 22):
        px(img, 3, y, cedar[0])
        px(img, 4, y, cedar[6])
        px(img, 5, y, cedar[5])
        px(img, 6, y, cedar[0])
    hline(img, 3, 6, 21, cedar[0])
    for y in range(22, 28):
        px(img, 3, y, cedar[0])
        px(img, 4, y, cedar[5])
        px(img, 5, y, cedar[3])
        px(img, 6, y, cedar[0])
    hline(img, 3, 6, 28, cedar[0])

    # Right pine side frame & front leg (x=41..44, y=7..28)
    hline(img, 41, 44, 7, cedar[0])
    for y in range(8, 22):
        px(img, 41, y, cedar[0])
        px(img, 42, y, cedar[5])
        px(img, 43, y, cedar[4])
        px(img, 44, y, cedar[0])
    hline(img, 41, 44, 21, cedar[0])
    for y in range(22, 28):
        px(img, 41, y, cedar[0])
        px(img, 42, y, cedar[4])
        px(img, 43, y, cedar[2])
        px(img, 44, y, cedar[0])
    hline(img, 41, 44, 28, cedar[0])

    # 3. Two broad canoe paddles resting blade-up across the pine stand
    for cx in (14, 33):
        # T-grip / pear palm-grip at y=1..3
        hline(img, cx - 2, cx + 2, 1, dw[0])
        px(img, cx - 1, 1, wood[4])
        px(img, cx, 1, dw[5])

        px(img, cx - 3, 2, dw[0])
        px(img, cx - 2, 2, wood[4])
        px(img, cx - 1, 2, wood[5])
        px(img, cx, 2, dw[5])
        px(img, cx + 1, 2, dw[4])
        px(img, cx + 2, 2, dw[3])
        px(img, cx + 3, 2, dw[0])

        hline(img, cx - 2, cx + 2, 3, dw[0])
        px(img, cx, 3, dw[4])

        # Cylindrical shaft at y=4..6
        for y in range(4, 7):
            px(img, cx - 1, y, dw[0])
            px(img, cx, y, wood[4] if y < 6 else dw[5])
            px(img, cx + 1, y, dw[0])

        # Flaring paddle throat & broad flat 15px blade (y=7..21)
        half_widths = {
            7: 2,
            8: 4,
            9: 6,
            10: 7,
            11: 7,
            12: 7,
            13: 7,
            14: 7,
            15: 7,
            16: 7,
            17: 7,
            18: 7,
            19: 7,
            20: 7,
            21: 6,
        }
        for y, hw in half_widths.items():
            for dx in range(-hw, hw + 1):
                x = cx + dx
                if dx in (-hw, hw):
                    col = dw[0]
                elif y in (9, 10):
                    # Classic lodge green heritage stripe across upper paddle blade
                    if dx < -2:
                        col = fol[4]
                    elif dx <= 2:
                        col = fol[3]
                    else:
                        col = fol[2]
                elif y == 11:
                    # Thin cream pinstripe border below green band
                    col = cream[4] if dx <= 0 else cream[3]
                else:
                    # Flat blade-up oiled walnut surface with subtle center spine ridge
                    if dx == 0:
                        col = wood[4]
                    elif dx < 0:
                        col = wood[4] if dx > -5 else dw[5]
                    else:
                        col = dw[4] if dx < 5 else dw[3]
                px(img, x, y, col)

        # Front upward-facing blade bevel & 1px front thickness edge at y=21..22
        hline(img, cx - 5, cx + 5, 21, dw[5])
        px(img, cx - 6, 21, dw[0])
        px(img, cx + 6, 21, dw[0])
        hline(img, cx - 5, cx + 5, 22, dw[0])
        # Shadow cast by paddle blade tip onto pine front rail
        hline(img, cx - 6, cx + 6, 23, cedar[1])

    # 4. Two round scored oat loaves overhanging the front edge of each paddle & stand
    for cx in (14, 33):
        # Loaf occupies x = cx-5 .. cx+5 (11px wide), y = 12..24 (13px tall)
        # Overhangs paddle tip (y=22) down to y=24, casting dark shadow onto stand at y=25
        loaf_hw = {
            12: 3,
            13: 4,
            14: 5,
            15: 5,
            16: 5,
            17: 5,
            18: 5,
            19: 5,
            20: 5,
            21: 5,
            22: 5,
            23: 4,
            24: 3,
        }
        for y, hw in loaf_hw.items():
            for dx in range(-hw, hw + 1):
                x = cx + dx
                is_border = (
                    dx in (-hw, hw)
                    or y in (12, 24)
                    or (y == 13 and abs(dx) == 4)
                    or (y == 23 and abs(dx) == 4)
                )
                if is_border:
                    px(img, x, y, org[0])
                    continue

                # Top flour-dusted golden dome (y=13..19) vs overhanging front crust wall (y=20..23)
                if y <= 19:
                    dist_tl = math.hypot(dx + 1.5, (y - 15.5) * 1.1)
                    if dist_tl < 2.3:
                        col = cream[4]
                    elif dist_tl < 3.8:
                        col = org[4]
                    elif dx <= 1 and y <= 18:
                        col = org[3]
                    else:
                        col = org[2]
                else:
                    # Thick overhanging front baked crust curving under at y=20..23
                    if y == 20:
                        col = org[4] if dx < 0 else org[3]
                    elif y == 21:
                        col = org[3] if dx <= 1 else org[2]
                    elif y == 22:
                        col = org[2] if dx <= 0 else org[1]
                    else:
                        col = org[1]
                px(img, x, y, col)

        # Artisanal X / cross slash scoring across top of the round oat loaf
        # Diagonal slash 1: (cx-2, 14) -> (cx+2, 18)
        for d in range(-2, 3):
            px(img, cx + d, 16 + d, cream[6] if d <= 0 else cream[5])
            px(img, cx + d, 17 + d, org[2])
        # Diagonal slash 2: (cx+2, 14) -> (cx-2, 18)
        for d in range(-2, 3):
            px(img, cx - d, 16 + d, cream[6] if d >= 0 else cream[5])
        px(img, cx, 16, cream[6])

        # Rolled-oat flecks & flour dusting highlights on crust
        px(img, cx - 3, 15, cream[5])
        px(img, cx - 3, 18, cream[4])
        px(img, cx + 3, 16, cream[4])
        px(img, cx - 1, 20, cream[4])
        px(img, cx + 2, 20, org[4])

        # Crisp dark cast shadow under the overhanging front crust onto the pine rail
        hline(img, cx - 4, cx + 4, 24, org[0])
        hline(img, cx - 3, cx + 3, 25, dw[0])

    return img


def draw_hunters_glove_cubby():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    dw = PAL["darkwood"]
    cha = PAL["cha"]
    aka = PAL["aka"]
    cream = PAL["cream"]

    # 1. Ground contact shadows under two flat feet & raised log belly
    hline(img, 4, 12, 29, ink[0])
    hline(img, 5, 11, 30, ink[1])
    hline(img, 19, 27, 29, ink[0])
    hline(img, 20, 26, 30, ink[1])
    hline(img, 12, 19, 29, ink[1])

    # 2. Two flat wooden feet supporting the cedar round (left x=5..11, right x=20..26)
    # Left flat foot
    rect(img, 5, 25, 11, 28, wood[0])
    px(img, 5, 25, wood[0])
    px(img, 6, 25, cedar[4])
    hline(img, 6, 10, 26, cedar[4])
    hline(img, 6, 8, 27, cedar[3])
    hline(img, 9, 10, 27, cedar[2])

    # Right flat foot
    rect(img, 20, 25, 26, 28, wood[0])
    px(img, 25, 25, cedar[3])
    hline(img, 21, 25, 26, cedar[3])
    hline(img, 21, 23, 27, cedar[2])
    hline(img, 24, 25, 27, cedar[1])

    # 3. Top cylindrical bark exterior of the hollow cedar round (3/4 top plane: y=2..15)
    for y in range(2, 16):
        # Curved back contour of the horizontal log drum
        if y == 2:
            x0, x1 = 10, 21
        elif y == 3:
            x0, x1 = 8, 23
        elif y == 4:
            x0, x1 = 6, 25
        elif y in (5, 6):
            x0, x1 = 5, 26
        elif y in (7, 8):
            x0, x1 = 4, 27
        else:
            x0, x1 = 3, 28

        for x in range(x0, x1 + 1):
            if y == 2 or x in (x0, x1) or (y == 3 and x in (x0 + 1, x1 - 1)):
                px(img, x, y, dw[0])
                continue
            # Cylindrical top-left lighting across rough furrowed cedar bark
            if x < 10:
                base = wood[4]
            elif x < 16:
                base = cha[5] if y < 8 else wood[5]
            elif x < 21:
                base = wood[4]
            elif x < 25:
                base = wood[3]
            else:
                base = wood[2]

            # Longitudinal fibrous bark ridges running front-to-back
            if x in (8, 12, 17, 21, 24) and y >= 4:
                base = wood[2] if x < 20 else wood[1]
            elif x in (9, 13, 18) and y >= 4:
                base = cha[5] if x < 15 else wood[4]
            px(img, x, y, base)

    # 4. Front circular open end of the hollow cedar round (cx=15.5, cy=17.5, x=3..28, y=8..27)
    cx, cy = 15.5, 17.5
    rx_out, ry_out = 12.6, 9.7
    rx_in, ry_in = 9.4, 6.9

    for y in range(8, 28):
        for x in range(3, 29):
            d_out = math.hypot((x - cx) / rx_out, (y - cy) / ry_out)
            if d_out > 1.0:
                continue
            d_in = math.hypot((x - cx) / rx_in, (y - cy) / ry_in)

            # Outer 1px bark rim around the cut cedar face
            if d_out > 0.90:
                # Top arch joins bark cylinder behind it with warm dark bark instead of harsh black line
                if y <= 11 and 7 <= x <= 24:
                    px(img, x, y, wood[1] if x > 16 else wood[2])
                else:
                    px(img, x, y, dw[0])
            elif d_in >= 1.0:
                # Cut aromatic cedar end-grain ring (2.5-3px thick)
                if d_in < 1.11:
                    # Inner cavity rim bevel: top-left casts shadow inward, bottom-right catches light
                    if (x - cx) + (y - cy) < 1.5:
                        col = cedar[0]
                    else:
                        col = cedar[5]
                else:
                    # Top-left to bottom-right illumination + subtle concentric annual ring hint
                    angle_shade = (x - cx) * 0.6 + (y - cy) * 0.8
                    ring_mod = -1 if 0.62 < d_out < 0.72 and (x + y) % 2 == 0 else 0
                    if angle_shade < -5.0:
                        idx = 6
                    elif angle_shade < -1.0:
                        idx = 5
                    elif angle_shade < 3.5:
                        idx = 4
                    elif angle_shade < 7.5:
                        idx = 3
                    else:
                        idx = 2
                    col = cedar[max(2, min(6, idx + ring_mod))]
                px(img, x, y, col)
            else:
                # Hollow carved interior cavity
                if y < 15:
                    # Upper hollow cubby ceiling & curved inner cedar wall
                    if y <= 12 or x <= 9:
                        col = dw[0]
                    elif y == 13:
                        col = cedar[0] if x < 19 else cedar[1]
                    else:
                        col = cedar[1] if x < 18 else cedar[2]
                else:
                    # Deep shadowed lower cavity behind mittens
                    col = dw[0] if y <= 19 or x <= 9 else cedar[0]
                px(img, x, y, col)

    # 5. Horizontal wooden shelf across the open end (y=15..17, mortised into x=6..25)
    # Visible 3/4 top plane of shelf receding into cavity (y=15..16)
    hline(img, 7, 24, 15, cedar[2])
    hline(img, 9, 21, 15, cedar[3])
    hline(img, 7, 24, 16, cedar[3])
    hline(img, 9, 20, 16, cedar[4])
    # Crisp front face of shelf notched into the cut cedar walls at y=17
    px(img, 6, 17, cedar[0])
    hline(img, 7, 15, 17, cedar[5])
    hline(img, 16, 21, 17, cedar[4])
    hline(img, 22, 24, 17, cedar[3])
    px(img, 25, 17, cedar[0])
    # Underside shelf shadow line at y=18
    hline(img, 7, 24, 18, dw[0])

    # 6. Pair of broad russet mittens tucked into the lower half (y=18..26)
    # Left mitten: cream fleece cuff tucked inside (x=9..14, y=18..19), broad paw (x=9..15, y=20..26), left thumb (x=6..8, y=20..24)
    hline(img, 9, 14, 18, cream[1])
    hline(img, 10, 13, 18, cream[2])
    hline(img, 9, 14, 19, cream[4])
    px(img, 14, 19, cream[2])

    # Left broad mitten body
    for y in range(20, 27):
        x0 = 10 if y == 26 else 9
        x1 = 14 if y == 26 else 15
        for x in range(x0, x1 + 1):
            is_edge = (
                y == 26
                or x == 15
                or (x == 9 and y >= 24)
                or (y == 25 and x in (9, 14, 15))
            )
            if is_edge:
                px(img, x, y, aka[0])
            elif y <= 21 and x <= 12:
                px(img, x, y, aka[6] if x == 11 and y == 21 else aka[5])
            elif y <= 23 and x <= 13:
                px(img, x, y, aka[4])
            elif y <= 24 and x <= 13:
                px(img, x, y, aka[3])
            else:
                px(img, x, y, aka[2])

    # Left mitten distinct side thumb + stitch crease at x=9
    hline(img, 7, 8, 20, aka[0])
    for y in range(21, 24):
        px(img, 6, y, aka[0])
        px(img, 7, y, aka[5] if y == 21 else aka[4])
        px(img, 8, y, aka[4] if y == 21 else aka[3])
        px(img, 9, y, aka[0] if y >= 22 else aka[1])
    hline(img, 7, 8, 24, aka[0])

    # Right mitten: cream fleece cuff tucked inside (x=17..22, y=18..19), broad paw (x=16..22, y=20..26), right thumb (x=23..25, y=20..24)
    hline(img, 17, 22, 18, cream[1])
    hline(img, 18, 21, 18, cream[2])
    hline(img, 17, 22, 19, cream[3])
    hline(img, 18, 20, 19, cream[4])

    # Right broad mitten body
    for y in range(20, 27):
        x0 = 17 if y == 26 else 16
        x1 = 21 if y == 26 else 22
        for x in range(x0, x1 + 1):
            is_edge = (
                y == 26
                or x == 16
                or (x == 22 and y >= 24)
                or (y == 25 and x in (16, 21, 22))
            )
            if is_edge:
                px(img, x, y, aka[0])
            elif y <= 21 and x <= 19:
                px(img, x, y, aka[5])
            elif y <= 23 and x <= 20:
                px(img, x, y, aka[4] if x <= 19 else aka[3])
            elif y <= 24 and x <= 20:
                px(img, x, y, aka[3] if x <= 18 else aka[2])
            else:
                px(img, x, y, aka[2])

    # Right mitten distinct side thumb + stitch crease at x=22
    hline(img, 23, 24, 20, aka[0])
    for y in range(21, 24):
        px(img, 22, y, aka[0] if y >= 22 else aka[1])
        px(img, 23, y, aka[4] if y == 21 else aka[3])
        px(img, 24, y, aka[3] if y == 21 else aka[2])
        px(img, 25, y, aka[0])
    hline(img, 23, 24, 24, aka[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-blanket-sling", (48, 32), draw_blanket_sling()),
        ("fa-lodge-biscuit-paddle-rack", (48, 32), draw_biscuit_paddle_rack()),
        ("fa-hunters-glove-cubby", (32, 32), draw_hunters_glove_cubby()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()