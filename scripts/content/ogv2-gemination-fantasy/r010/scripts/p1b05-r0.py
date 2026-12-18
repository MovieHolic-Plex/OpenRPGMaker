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

TRANSPARENT = (0, 0, 0, 0)


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_prisoner_stocks():
    """48x32 px: Two squat oak feet support a broad split plank with one large
    round neck hole between two smaller wrist holes and a black iron hinge at the left edge."""
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    W = PAL["wood"]
    K = PAL["kuro"]
    INK0 = PAL["ink"][0]
    ASP0 = PAL["asphalt"][0]
    PAV0 = PAL["pavement"][0]

    # 1. Opaque contact shadow beneath feet and suspended lower plank
    for fx0, fx1 in ((6, 15), (34, 43)):
        hline(img, fx0, fx1 + 1, 29, INK0)
        hline(img, fx0 + 1, fx1, 30, ASP0)
        px(img, fx0, 30, PAV0)
        px(img, fx1 + 1, 28, PAV0)
        px(img, fx1 + 1, 30, PAV0)
    hline(img, 16, 33, 25, INK0)
    hline(img, 17, 32, 26, ASP0)
    hline(img, 19, 30, 27, PAV0)

    # 2. Rear heel tips of the squat oak feet peeking slightly behind the plank
    for fx0, fx1 in ((7, 14), (35, 42)):
        hline(img, fx0, fx1, 2, W[0])

    # 3. Broad split oak plank (x = 4..45, top plane y = 3..9, front face y = 10..23)
    # Outline box with rounded/beveled top-back corners
    fill_rect(img, 4, 3, 45, 23, W[0])
    px(img, 4, 3, TRANSPARENT)
    px(img, 45, 3, TRANSPARENT)
    px(img, 5, 3, W[0])
    px(img, 44, 3, W[0])

    # 3/4 Top plane of upper oak plank (y = 4..9 -> 6px interior + 2px borders = ~35% of plank height)
    for y in range(4, 9):
        for x in range(5, 45):
            # Lit from top-left: brighter toward left and front bevel
            if x < 18:
                col = W[5] if y >= 6 else W[4]
            elif x < 34:
                col = W[4] if y < 7 else W[5]
            else:
                col = W[3] if y < 6 else W[4]
            px(img, x, y, col)

    # Top-plane oak wood grain streaks
    hline(img, 8, 17, 5, W[6])
    hline(img, 14, 26, 7, W[6])
    hline(img, 21, 31, 5, W[3])
    hline(img, 29, 41, 6, W[3])
    hline(img, 34, 42, 8, W[5])
    # Crisp lit front-top bevel edge (y = 9)
    for x in range(5, 45):
        px(img, x, 9, W[6] if x < 33 else W[5])
    px(img, 19, 9, W[5])
    px(img, 38, 9, W[4])

    # Upper plank front face (y = 10..15)
    for y in range(10, 16):
        for x in range(5, 45):
            base = W[4] if x < 28 else W[3]
            if y == 10 and x < 22:
                base = W[5]
            if y == 15:
                base = W[2] if x >= 30 else W[3]
            if x == 44:
                base = W[2]
            px(img, x, y, base)

    # Upper plank oak grain texture & end-pegs
    hline(img, 9, 15, 11, W[5])
    hline(img, 10, 14, 13, W[3])
    hline(img, 29, 34, 11, W[4])
    hline(img, 37, 43, 12, W[2])
    hline(img, 39, 43, 14, W[4])

    # Horizontal split plank seam (y = 16)
    hline(img, 4, 45, 16, W[0])

    # Lower plank front face (y = 17..22)
    for y in range(17, 23):
        for x in range(5, 45):
            if y == 17:
                # Top lip of lower split plank catches top-left light below seam
                col = W[5] if x < 26 else W[4]
            elif y <= 20:
                col = W[4] if x < 20 else W[3]
            else:
                col = W[2] if (y == 22 or x > 32) else W[3]
            if x == 44:
                col = W[1] if y >= 20 else W[2]
            px(img, x, y, col)

    # Lower plank oak grain details
    hline(img, 9, 14, 19, W[3])
    hline(img, 10, 16, 21, W[2])
    hline(img, 29, 35, 19, W[2])
    hline(img, 38, 43, 18, W[4])
    hline(img, 36, 43, 21, W[1])

    # 4. Two squat oak feet supporting the plank (left x = 6..15, right x = 34..43, y = 21..29)
    for fx0, fx1, is_left in ((6, 15, True), (34, 43, False)):
        # Outer dark oak outline of protruding squat foot
        fill_rect(img, fx0, 22, fx1, 29, W[0])
        # Upward notched cheek gripping the lower plank (y = 20..22)
        vline(img, fx0, 21, 23, W[0])
        vline(img, fx1, 21, 23, W[0])
        hline(img, fx0 + 1, fx1 - 1, 21, W[0])
        hline(img, fx0 + 1, fx1 - 1, 22, W[2])

        # 3/4 Top plane of the protruding squat foot (y = 23..25)
        hline(img, fx0 + 1, fx1 - 1, 23, W[3] if is_left else W[2])
        hline(img, fx0 + 1, fx1 - 1, 24, W[5] if is_left else W[4])
        hline(img, fx0 + 1, fx1 - 1, 25, W[6] if is_left else W[5])
        px(img, fx1 - 1, 24, W[3])
        px(img, fx1 - 1, 25, W[4])

        # Squat front end-grain block face (y = 26..28)
        for y in range(26, 29):
            for x in range(fx0 + 1, fx1):
                col = W[4] if (is_left and y == 26 and x < fx1 - 2) else W[3]
                if y == 28 or x == fx1 - 1:
                    col = W[2] if is_left else W[1]
                px(img, x, y, col)
        # End-grain ring detail on front face of oak foot
        px(img, fx0 + 3, 27, W[2])
        px(img, fx0 + 4, 27, W[5] if is_left else W[4])
        px(img, fx0 + 5, 27, W[2])

    # 5. Three holes cut across the y = 16 split seam with 3/4 inner wood bore depth
    def carve_3q_hole(cx, cy, r_in_sq, r_out_sq, depth_shift):
        for y in range(cy - 6, cy + 7):
            for x in range(cx - 6, cx + 7):
                dx = x - cx
                dy = y - cy
                d2 = dx * dx + dy * dy
                if d2 <= r_in_sq:
                    # Back face opening shifted upward in 3/4 projection
                    dy_back = y - (cy - depth_shift)
                    d2_back = dx * dx + dy_back * dy_back
                    if d2_back <= r_in_sq:
                        px(img, x, y, TRANSPARENT)
                    elif d2_back <= r_out_sq:
                        px(img, x, y, W[0])
                    else:
                        # Visible lower/side inner cylinder thickness of the carved oak hole
                        if dx < -1:
                            col = W[2]
                        elif dx <= 1:
                            col = W[4] if y < cy + 3 else W[3]
                        else:
                            col = W[5] if y < cy + 3 else W[4]
                        if y == cy:
                            col = W[0]
                        px(img, x, y, col)
                elif d2 <= r_out_sq:
                    px(img, x, y, W[0])

    # Left smaller wrist hole (center 15, 16)
    carve_3q_hole(15, 16, 6.2, 12.5, 2)
    # Center large round neck hole (center 25, 16)
    carve_3q_hole(25, 16, 17.5, 27.5, 3)
    # Right smaller wrist hole (center 35, 16)
    carve_3q_hole(35, 16, 6.2, 12.5, 2)

    # 6. Black iron hinge at the left edge (x = 1..9)
    # Top strap wrapping slightly over the upper plank's top bevel (x = 4..7, y = 7..10)
    fill_rect(img, 4, 7, 7, 10, K[0])
    hline(img, 5, 6, 8, K[4])
    hline(img, 5, 6, 9, K[5])

    # Upper iron hinge strap bolted to upper plank (x = 4..9, y = 11..15)
    fill_rect(img, 4, 11, 9, 15, K[0])
    hline(img, 5, 8, 12, K[4])
    hline(img, 5, 8, 13, K[3])
    hline(img, 5, 8, 14, K[2])
    px(img, 7, 13, K[6])  # Upper iron rivet highlight
    px(img, 8, 14, K[1])

    # Lower iron hinge strap bolted to lower plank (x = 4..9, y = 17..21)
    fill_rect(img, 4, 17, 9, 21, K[0])
    hline(img, 5, 8, 18, K[3])
    hline(img, 5, 8, 19, K[2])
    hline(img, 5, 8, 20, K[1])
    px(img, 7, 19, K[6])  # Lower iron rivet highlight
    px(img, 8, 20, K[1])

    # Protruding vertical hinge barrel/knuckle at the left edge (x = 1..4, y = 13..19)
    fill_rect(img, 1, 13, 4, 19, K[0])
    px(img, 1, 13, TRANSPARENT)
    px(img, 1, 19, TRANSPARENT)
    vline(img, 2, 14, 18, K[4])
    px(img, 2, 14, K[6])
    px(img, 2, 15, K[5])
    vline(img, 3, 14, 18, K[3])
    vline(img, 4, 14, 18, K[1])
    # Knuckle split seam across the hinge barrel
    hline(img, 2, 4, 16, K[0])

    return img


def draw_ball_and_shackle():
    """32x16 px: A heavy black iron ball rests beside an open ankle cuff,
    joined by three broad square links laid across the ground."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    K = PAL["kuro"]
    INK0 = PAL["ink"][0]
    ASP0 = PAL["asphalt"][0]
    PAV0 = PAL["pavement"][0]

    # 1. Opaque ground contact shadow
    hline(img, 3, 10, 12, INK0)
    hline(img, 3, 10, 13, INK0)
    hline(img, 4, 9, 14, ASP0)
    px(img, 3, 14, PAV0)
    px(img, 10, 14, PAV0)

    hline(img, 11, 22, 12, INK0)
    hline(img, 11, 14, 13, ASP0)
    hline(img, 15, 18, 12, ASP0)
    hline(img, 18, 22, 13, ASP0)

    hline(img, 24, 29, 6, PAV0)
    hline(img, 23, 29, 13, INK0)
    hline(img, 24, 29, 14, ASP0)
    px(img, 30, 13, PAV0)

    # 2. Three broad square links laid across the ground (x = 10..22)
    def draw_square_link(x0, y0):
        # 5px wide x 6px tall broad square link in 3/4 view (3x3 top square + 1px front face + outline)
        fill_rect(img, x0, y0, x0 + 4, y0 + 5, K[0])
        # Top plane of broad square iron link (y0+1 .. y0+3)
        px(img, x0 + 1, y0 + 1, K[5])
        px(img, x0 + 2, y0 + 1, K[5])
        px(img, x0 + 3, y0 + 1, K[4])

        px(img, x0 + 1, y0 + 2, K[4])
        px(img, x0 + 2, y0 + 2, INK0)  # Hollow square center
        px(img, x0 + 3, y0 + 2, K[3])

        px(img, x0 + 1, y0 + 3, K[4])
        px(img, x0 + 2, y0 + 3, K[4])
        px(img, x0 + 3, y0 + 3, K[3])

        # 3/4 Front thickness of the square link (y0+4)
        px(img, x0 + 1, y0 + 4, K[2])
        px(img, x0 + 2, y0 + 4, K[1])
        px(img, x0 + 3, y0 + 4, K[1])

    draw_square_link(10, 7)  # Link 1
    draw_square_link(14, 6)  # Link 2 (staggered 1px up on ground)
    draw_square_link(18, 7)  # Link 3

    # Interlocking bridges between links so they join physically while staying crisp squares
    px(img, 14, 8, K[5])
    px(img, 14, 9, K[2])
    px(img, 18, 8, K[5])
    px(img, 18, 9, K[2])

    # 3. Heavy black iron ball on the left (11x11 sphere centered at 6, 7 -> x = 1..11, y = 2..12)
    cx, cy = 6, 7
    in_ball = set()
    for y in range(2, 13):
        for x in range(1, 12):
            if (x - cx) ** 2 + (y - cy) ** 2 <= 29:
                in_ball.add((x, y))

    for (x, y) in in_ball:
        is_edge = any((x + dx, y + dy) not in in_ball for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            px(img, x, y, K[0])
        else:
            d_light = math.hypot(x - 4.2, y - 4.7)
            if d_light < 0.9:
                col = K[7]
            elif d_light < 1.8:
                col = K[6]
            elif d_light < 2.9:
                col = K[5]
            elif d_light < 4.2:
                col = K[4]
            elif d_light < 5.5:
                col = K[3]
            elif d_light < 6.7:
                col = K[2]
            else:
                col = K[1]
            # Subtle bottom-right bounce rim inside heavy iron sphere
            if x >= 8 and y >= 9 and (x + y >= 18):
                col = K[2]
            px(img, x, y, col)

    # Forged iron staple collar joining the ball to Link 1
    px(img, 10, 8, K[0])
    px(img, 10, 9, K[5])
    px(img, 10, 10, K[2])
    px(img, 10, 11, K[0])
    px(img, 11, 9, K[4])
    px(img, 11, 10, K[2])

    # 4. Open ankle cuff on the right (x = 22..30, y = 2..13)
    # Swivel lug & hinge block joining Link 3 (x = 22..24, y = 6..11)
    fill_rect(img, 22, 6, 24, 11, K[0])
    px(img, 22, 6, TRANSPARENT)
    px(img, 22, 11, TRANSPARENT)
    px(img, 22, 8, K[4])
    px(img, 22, 9, K[2])
    px(img, 23, 7, K[4])
    px(img, 24, 7, K[4])
    px(img, 23, 8, K[6])  # Bright hinge pin rivet
    px(img, 24, 8, K[3])
    px(img, 23, 9, K[3])
    px(img, 24, 9, K[3])
    px(img, 23, 10, K[2])
    px(img, 24, 10, K[1])

    # Upper curved jaw of open ankle cuff (curving up and opening at right x = 29..30)
    # Outer/bottom outlines
    hline(img, 25, 28, 2, K[0])
    px(img, 24, 3, K[0])
    px(img, 29, 3, K[0])
    px(img, 30, 4, K[0])
    px(img, 30, 5, K[0])
    hline(img, 25, 28, 5, K[0])
    px(img, 29, 6, K[0])
    # Top plane of upper jaw (y = 3..4)
    hline(img, 25, 28, 3, K[5])
    px(img, 24, 4, K[5])
    px(img, 24, 5, K[4])
    px(img, 24, 6, K[2])
    # 3/4 Front/inner thickness of upper jaw (y = 4) + pierced upper tip lug (x = 29)
    hline(img, 25, 28, 4, K[2])
    px(img, 25, 4, K[3])
    px(img, 29, 4, K[5])
    px(img, 29, 5, K[2])

    # Ensure crisp open transparent gap between upper and lower jaws (y = 7..8, x = 25..31)
    for y in (7, 8):
        for x in range(25, 32):
            px(img, x, y, TRANSPARENT)
    for x in range(28, 32):
        px(img, x, 9, TRANSPARENT)

    # Lower curved jaw of open ankle cuff (curving down-forward and right x = 24..30, y = 9..13)
    hline(img, 25, 27, 9, K[0])
    hline(img, 28, 29, 9, K[0])
    px(img, 30, 10, K[0])
    px(img, 30, 11, K[0])
    px(img, 30, 12, K[0])
    hline(img, 24, 29, 13, K[0])
    px(img, 23, 12, K[0])

    # Top plane of lower curved band (y = 10..11)
    px(img, 24, 10, K[5])
    hline(img, 25, 27, 10, K[5])
    px(img, 28, 10, K[4])
    px(img, 29, 10, K[5])  # Lower locking flange tip
    hline(img, 25, 27, 11, K[4])
    px(img, 28, 11, K[3])
    px(img, 29, 11, K[1])  # Keyhole notch on open tip

    # 3/4 Front face thickness of lower jaw (y = 12)
    px(img, 24, 11, K[3])
    px(img, 24, 12, K[2])
    px(img, 25, 12, K[2])
    px(img, 26, 12, K[2])
    px(img, 27, 12, K[1])
    px(img, 28, 12, K[1])
    px(img, 29, 12, K[1])

    return img


def draw_stalagmite_jaw():
    """32x32 px: Three tapering limestone stalagmites rise at uneven heights
    from one scalloped gray base, with cream mineral ridges running down their front faces."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    P = PAL["pavement"]
    C = PAL["concrete"]
    M = PAL["cream"]
    INK0 = PAL["ink"][0]
    ASP0 = PAL["asphalt"][0]

    # 1. Scalloped gray base geometry (3 front lobes + unified back flowstone deck)
    top_lobes = [
        (7.5, 21.8, 5.6, 3.5),   # Left scallop top plane
        (23.5, 21.8, 5.5, 3.5),  # Right scallop top plane
        (15.5, 19.3, 10.6, 3.7), # Shared rear flowstone deck
        (15.5, 22.8, 6.2, 3.7),  # Center-front main scallop top plane
    ]

    def in_top_deck(x, y):
        for lx, ly, rx, ry in top_lobes:
            if ((x - lx) / rx) ** 2 + ((y - ly) / ry) ** 2 <= 1.0:
                return True
        return False

    # Base volume = top deck + 3px vertical scalloped flowstone skirt
    base_top = set()
    base_all = set()
    for y in range(14, 30):
        for x in range(1, 31):
            if in_top_deck(x, y):
                base_top.add((x, y))
                for dy in range(0, 4):
                    base_all.add((x, y + dy))

    # Opaque contact shadow hugging the three bottom scallops
    for (x, y) in base_all:
        if (x, y + 1) not in base_all:
            px(img, x, y + 1, INK0)
            if 4 <= x <= 27:
                px(img, x, y + 2, ASP0 if (x % 9 not in (0, 8)) else P[0])

    # Render scalloped gray base (top plane + vertical scalloped front face + P[0] outline)
    for (x, y) in sorted(base_all, key=lambda pt: pt[1]):
        is_outer = any((x + dx, y + dy) not in base_all for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            px(img, x, y, P[0])
            continue

        if (x, y) in base_top:
            # 3/4 Top shelf of the scalloped gray base
            is_front_rim = (x, y + 1) not in base_top
            if is_front_rim:
                col = C[5] if x < 18 else C[4]
            elif y < 18:
                col = C[3] if x < 16 else C[2]
            else:
                col = C[4] if x < 14 else (C[3] if x < 22 else C[2])
            px(img, x, y, col)
        else:
            # Scalloped front skirt face below the top rim
            if x in (10, 21):
                # Vertical scallop clefts separating the three base lobes
                col = C[0]
            elif x < 10:
                col = C[3] if x < 6 else (C[2] if x < 8 else C[1])
            elif x < 21:
                col = C[3] if x < 15 else (C[2] if x < 18 else C[1])
            else:
                col = C[2] if x < 25 else P[1]
            if (x, y + 2) not in base_all:
                col = P[1] if col in (C[1], C[0]) else C[1]
            px(img, x, y, col)

    # Ambient shadow pockets on the top deck around spire roots
    for sx, sy, srx in ((8, 22, 4), (16, 23, 5), (24, 22, 3)):
        hline(img, sx, sx + srx, sy, C[2])
        hline(img, sx + 1, sx + srx, sy - 1, P[2])

    # 2. Three tapering limestone stalagmites at uneven heights
    def draw_spire(cx, y_top, y_base, r_top, r_base, terraces):
        spire_pts = {}
        span = max(1, y_base - y_top)
        for y in range(y_top, y_base + 3):
            t = min(1.12, max(0.0, (y - y_top) / span))
            hw = r_top + (r_base - r_top) * (t ** 1.05)
            # Slight flowstone step flare below each 3/4 terrace collar
            for ty in terraces:
                if y >= ty:
                    hw += 0.28
            x0 = int(round(cx - hw))
            x1 = int(round(cx + hw))
            for x in range(x0, x1 + 1):
                # Cylindrical downward-curving root line at base
                nx = (x - cx) / max(1.0, hw)
                y_limit = y_base + int(round(1.7 * math.sqrt(max(0.0, 1.0 - nx * nx))))
                if y <= y_limit:
                    spire_pts[(x, y)] = (x0, x1, hw)

        # Draw spire shaft & outer dark limestone outline
        for (x, y), (x0, x1, hw) in spire_pts.items():
            on_left = (x - 1, y) not in spire_pts
            on_right = (x + 1, y) not in spire_pts
            on_top = (x, y - 1) not in spire_pts
            on_bot = (x, y + 1) not in spire_pts

            if on_top or on_left or on_right:
                # Use darkest ramp outline on outer edges; slightly softer C[0] inside base overlap on lower left
                if y >= y_base - 1 and on_left and (x - 1, y) in base_all:
                    px(img, x, y, C[0])
                else:
                    px(img, x, y, P[0])
            elif on_bot:
                # Root seam blending into scalloped gray base
                px(img, x, y, C[2] if x <= cx else C[0])
            else:
                rel = (x - cx) / max(1.0, hw)
                if rel < -0.25:
                    col = C[4]
                elif rel < 0.2:
                    col = C[3]
                elif rel < 0.58:
                    col = C[2]
                else:
                    col = C[1] if y < y_base - 2 else P[1]
                px(img, x, y, col)

        # 3/4 Top dome cap plane clearly visible at top of each stalagmite
        cap_rx = int(round(r_top))
        hline(img, int(cx - cap_rx), int(cx + cap_rx), y_top, P[0])
        for dy in (1, 2):
            for x in range(int(cx - cap_rx), int(cx + cap_rx) + 1):
                if (x - 1, y_top + dy) in spire_pts and (x + 1, y_top + dy) in spire_pts:
                    col = C[5] if (x <= cx and dy == 1) else C[4]
                    if x > cx and dy == 2:
                        col = C[3]
                    px(img, x, y_top + dy, col)

        # Downward-curving 3/4 stepped flowstone terrace rings
        for ty in terraces:
            for x in range(int(cx - r_base - 1), int(cx + r_base + 2)):
                ay = ty + (1 if abs(x - cx) <= 1.6 else 0)
                if (x, ay) in spire_pts and (x - 1, ay) in spire_pts and (x + 1, ay) in spire_pts:
                    px(img, x, ay, C[4] if x <= cx else C[3])
                    if (x, ay + 1) in spire_pts and (x + 1, ay + 1) in spire_pts:
                        px(img, x, ay + 1, C[2] if x <= cx else C[1])

    # Draw back-to-front / side-to-center so overlaps look natural
    # Left stalagmite (medium height: y = 8..22)
    draw_spire(cx=8.0, y_top=8, y_base=21, r_top=1.6, r_base=3.8, terraces=[13, 17])
    # Right stalagmite (shortest height: y = 12..22)
    draw_spire(cx=23.5, y_top=12, y_base=21, r_top=1.5, r_base=3.4, terraces=[17])
    # Center stalagmite (tallest height: y = 2..23)
    draw_spire(cx=15.5, y_top=2, y_base=22, r_top=1.7, r_base=4.6, terraces=[8, 13, 18])

    # 3. Cream mineral ridges running down the front faces of all three stalagmites
    # Left stalagmite front cream ridge (y = 10..25, spilling onto left base scallop)
    for y in range(10, 26):
        rx = 7 if y < 19 else 6
        crest = M[6] if y in (10, 14) else (M[5] if y < 17 else M[4])
        flank = M[3] if y < 18 else M[2]
        px(img, rx, y, crest)
        px(img, rx + 1, y, flank)
        if 19 <= y <= 23:
            px(img, rx + 1, y, M[4])
            px(img, rx + 2, y, M[2])
            px(img, rx + 3, y, C[1])
        elif y < 23:
            px(img, rx + 2, y, C[1])
    px(img, 7, 26, M[2])

    # Center tallest stalagmite primary & secondary cream mineral ridges (y = 4..26)
    for y in range(4, 27):
        rx = 15 if y < 15 else 14
        crest = M[6] if y in (4, 9, 14, 19) else (M[5] if y < 18 else M[4])
        px(img, rx, y, crest)
        if y < 15:
            px(img, rx + 1, y, M[3] if y < 11 else M[2])
            px(img, rx + 2, y, C[1])
        else:
            px(img, rx + 1, y, M[4] if y < 22 else M[3])
            px(img, rx + 2, y, M[2])
            if y < 24:
                px(img, rx + 3, y, C[1])
    px(img, 15, 27, M[2])

    # Secondary mineral rib on right-front face of center stalagmite (y = 12..24)
    for y in range(12, 25):
        px(img, 18, y, M[4] if y in (13, 18) else M[3])
        px(img, 19, y, M[1] if y < 22 else M[2])

    # Right shortest stalagmite front cream ridge (y = 14..25)
    for y in range(14, 26):
        crest = M[6] if y == 14 else (M[5] if y < 19 else M[4])
        flank = M[3] if y < 20 else M[2]
        px(img, 23, y, crest)
        px(img, 24, y, flank)
        if y < 23:
            px(img, 25, y, P[1])
    px(img, 23, 25, M[3])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-prisoner-stocks", (48, 32), draw_prisoner_stocks()),
        ("fa-ball-and-shackle", (32, 16), draw_ball_and_shackle()),
        ("fa-stalagmite-jaw", (32, 32), draw_stalagmite_jaw()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()