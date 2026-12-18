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


def hex_to_rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


PAL = {name: [hex_to_rgb(h) + (255,) for h in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE_HEX.values() for h in shades}


def col(ramp, idx):
    return PAL[ramp][idx]


def px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hline(img, x1, x2, y, rgba):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, rgba)


def rect(img, x1, y1, x2, y2, rgba):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=rgba)


def in_ellipse(x, y, cx, cy, rx, ry):
    dx = (x - cx) / rx
    dy = (y - cy) / ry
    return (dx * dx + dy * dy) <= 1.0


def validate_sprite(img, expected_size=(48, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_wooden_chock_cradle(img, x_left, y_base, width, wheel_cx):
    """Draw a low 3/4 double-wedge wooden wheel chock cradle."""
    x_right = x_left + width - 1
    w0 = col("wood", 0)
    w1 = col("wood", 1)
    w2 = col("wood", 2)
    w3 = col("wood", 3)
    w4 = col("wood", 4)
    w5 = col("wood", 5)
    w6 = col("wood", 6)

    # Low wooden sleeper tie connecting left and right wedges
    rect(img, x_left + 1, y_base - 2, x_right - 1, y_base, w2)
    hline(img, x_left + 1, x_right - 1, y_base - 2, w4)
    hline(img, x_left + 1, x_right - 1, y_base, w0)

    # Left wedge block (slopes down toward wheel center)
    lw_end = wheel_cx - 2
    for x in range(x_left, lw_end + 1):
        slope = (x - x_left) // 2
        y_top_back = (y_base - 6) + slope
        y_top_front = y_top_back + 2
        if y_top_front >= y_base - 1:
            y_top_front = y_base - 1
        # 3/4 top sloped wooden wedge plane
        for y in range(y_top_back, y_top_front + 1):
            if y == y_top_back or x == x_left:
                px(img, x, y, w0)
            elif x <= x_left + 2 and y == y_top_back + 1:
                px(img, x, y, w6)
            else:
                px(img, x, y, w5)
        # Front vertical wood face
        for y in range(y_top_front + 1, y_base + 1):
            if y == y_base or x == x_left or x == lw_end:
                px(img, x, y, w0)
            elif y == y_top_front + 1:
                px(img, x, y, w4)
            elif (x + y) % 3 == 0:
                px(img, x, y, w4)
            else:
                px(img, x, y, w3)

    # Right wedge block (slopes up outward from wheel center)
    rw_start = wheel_cx + 2
    for x in range(rw_start, x_right + 1):
        slope = (x_right - x) // 2
        y_top_back = (y_base - 5) + slope
        y_top_front = y_top_back + 2
        if y_top_front >= y_base - 1:
            y_top_front = y_base - 1
        for y in range(y_top_back, y_top_front + 1):
            if y == y_top_back or x == x_right:
                px(img, x, y, w0)
            else:
                px(img, x, y, w4 if x > x_right - 2 else w5)
        for y in range(y_top_front + 1, y_base + 1):
            if y == y_base or x == x_right or x == rw_start:
                px(img, x, y, w0)
            elif y == y_top_front + 1:
                px(img, x, y, w3)
            elif (x + y) % 3 == 0:
                px(img, x, y, w3)
            else:
                px(img, x, y, w2 if x < x_right - 2 else w1)

    # Small iron nail heads on front faces
    px(img, x_left + 2, y_base - 2, col("ibushi", 4))
    px(img, x_right - 2, y_base - 2, col("ibushi", 3))


def make_rail_wheelset():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadows on ground
    for x in range(3, 22):
        px(img, x, 24, col("pavement", 0))
    for x in range(4, 21):
        px(img, x, 23, col("ink", 0))
    for x in range(19, 27):
        px(img, x, 25, col("pavement", 0))
    for x in range(25, 46):
        px(img, x, 30, col("pavement", 0))
    for x in range(26, 45):
        px(img, x, 29, col("ink", 0))

    # 2. Back low wooden chock cradle (under farther wheel)
    draw_wooden_chock_cradle(img, x_left=2, y_base=23, width=19, wheel_cx=11)

    # 3. Farther (back-left) flanged iron wheel
    # 3a. Thick bright steel tread across outer crown
    tread_centers_back = [(9.2 + 0.9 * i, 10.6 + 0.35 * i) for i in range(4)]
    rx_tb, ry_tb = 6.7, 8.0
    tread_mask_b = set()
    for y in range(1, 23):
        for x in range(1, 23):
            for cx, cy in tread_centers_back:
                if in_ellipse(x, y, cx, cy, rx_tb, ry_tb):
                    tread_mask_b.add((x, y))
                    break

    for x, y in tread_mask_b:
        is_edge = any((x + dx, y + dy) not in tread_mask_b for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge:
            px(img, x, y, col("steel", 0))
        else:
            dx = x - 10.5
            dy = y - 11.2
            if dy <= -5.2 and -3.5 <= dx <= 2.0:
                px(img, x, y, col("steel", 6))
            elif dy <= -2.5 and dx <= 3.5:
                px(img, x, y, col("steel", 5))
            elif dy <= 1.0 and dx <= 1.0:
                px(img, x, y, col("steel", 4))
            elif dy <= 3.5:
                px(img, x, y, col("steel", 3))
            else:
                px(img, x, y, col("steel", 2))

    # 3b. Raised inner cast-iron flange & recessed wheel dish on farther wheel
    fcx_b, fcy_b = 12.8, 12.0
    rx_fb, ry_fb = 7.4, 8.7
    flange_mask_b = {
        (x, y)
        for y in range(2, 23)
        for x in range(3, 23)
        if in_ellipse(x, y, fcx_b, fcy_b, rx_fb, ry_fb)
    }
    for x, y in flange_mask_b:
        is_edge = any((x + dx, y + dy) not in flange_mask_b for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        dx = x - fcx_b
        dy = y - fcy_b
        nd = math.hypot(dx / rx_fb, dy / ry_fb)
        if is_edge:
            # Dark iron outline on outer silhouette; crisp inner step over steel tread
            if (x - 1, y) in tread_mask_b and dx < 0 and dy < 1:
                px(img, x, y, col("kuro", 1))
            else:
                px(img, x, y, col("kuro", 0))
        elif nd > 0.74:
            # Flange rim face
            if dx + dy < -3.0:
                px(img, x, y, col("ibushi", 5))
            elif dx + dy < 2.0:
                px(img, x, y, col("kuro", 4))
            else:
                px(img, x, y, col("kuro", 2))
        else:
            # Recessed inner iron dish with radial ribs
            spoke = abs(dx) <= 0.9 or abs(dy) <= 0.9
            if spoke:
                px(img, x, y, col("kuro", 4) if dx + dy < 0 else col("kuro", 3))
            else:
                px(img, x, y, col("kuro", 1) if dx + dy < -1 else col("kuro", 2))

    # Back wheel inner round hub collar holding the axle
    for y in range(9, 16):
        for x in range(11, 17):
            if in_ellipse(x, y, 13.5, 12.3, 2.5, 2.8):
                if not in_ellipse(x, y, 13.5, 12.3, 1.7, 2.0):
                    px(img, x, y, col("kuro", 0))
                else:
                    px(img, x, y, col("ibushi", 4) if (x + y) < 26 else col("ibushi", 2))

    # Re-seat front lip of back wooden chock cleanly over bottom 2px of back wheel
    hline(img, 9, 15, 21, col("wood", 4))
    hline(img, 8, 16, 22, col("wood", 2))
    hline(img, 8, 16, 23, col("wood", 0))

    # 4. Bare steel/iron cylindrical axle shared between the two wheels
    for x in range(13, 30):
        t = (x - 13.0) / 16.0
        yc = int(round(12.4 + t * 4.6))
        shaded_near_wheel = x >= 25
        px(img, x, yc - 2, col("steel", 0))
        px(img, x, yc - 1, col("steel", 5 if shaded_near_wheel else 6))
        px(img, x, yc, col("steel", 4 if not shaded_near_wheel else 3))
        px(img, x, yc + 1, col("ibushi", 2))
        px(img, x, yc + 2, col("kuro", 0))

    # 5. Front low wooden chock cradle (back half drawn before nearer wheel, lip reinforced after)
    draw_wooden_chock_cradle(img, x_left=25, y_base=28, width=21, wheel_cx=35)

    # 6. Nearer (front-right) flanged iron wheel
    # 6a. Inner taller iron flange on back-left rim of nearer wheel (facing axle)
    fcx_f, fcy_f = 33.4, 16.4
    rx_ff, ry_ff = 8.1, 9.5
    flange_mask_f = {
        (x, y)
        for y in range(6, 28)
        for x in range(24, 45)
        if in_ellipse(x, y, fcx_f, fcy_f, rx_ff, ry_ff)
    }
    for x, y in flange_mask_f:
        is_edge = any((x + dx, y + dy) not in flange_mask_f for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        dx = x - fcx_f
        dy = y - fcy_f
        if is_edge:
            px(img, x, y, col("kuro", 0))
        elif dx + dy < -4.0:
            px(img, x, y, col("ibushi", 5))
        elif dx + dy < 1.0:
            px(img, x, y, col("kuro", 4))
        else:
            px(img, x, y, col("kuro", 2))

    # 6b. Wide bright steel tread across the crown of the nearer wheel
    tread_centers_front = [(34.2 + 0.95 * i, 16.8 + 0.35 * i) for i in range(4)]
    rx_tf, ry_tf = 7.3, 8.7
    tread_mask_f = set()
    for y in range(6, 28):
        for x in range(25, 46):
            for cx, cy in tread_centers_front:
                if in_ellipse(x, y, cx, cy, rx_tf, ry_tf):
                    tread_mask_f.add((x, y))
                    break

    for x, y in tread_mask_f:
        is_edge = any((x + dx, y + dy) not in tread_mask_f for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        dx = x - 35.6
        dy = y - 17.3
        if is_edge:
            if (x - 1, y) in flange_mask_f and dx < 1 and dy < 3:
                px(img, x, y, col("steel", 1))
            else:
                px(img, x, y, col("steel", 0))
        else:
            if dy <= -5.5 and -4.0 <= dx <= 2.5:
                px(img, x, y, col("steel", 6))
            elif dy <= -2.5 and dx <= 4.5:
                px(img, x, y, col("steel", 5))
            elif dy <= 1.2 and dx <= 2.0:
                px(img, x, y, col("steel", 4))
            elif dy <= 4.0:
                px(img, x, y, col("steel", 3))
            else:
                px(img, x, y, col("steel", 2))

    # 6c. Front cast-iron wheel face (outer rim + recessed spoked dish)
    wcx, wcy = 37.2, 18.0
    rx_wf, ry_wf = 7.1, 8.5
    front_face_mask = {
        (x, y)
        for y in range(8, 28)
        for x in range(29, 46)
        if in_ellipse(x, y, wcx, wcy, rx_wf, ry_wf)
    }
    for x, y in front_face_mask:
        is_edge = any((x + dx, y + dy) not in front_face_mask for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        dx = x - wcx
        dy = y - wcy
        nd = math.hypot(dx / rx_wf, dy / ry_wf)
        if is_edge:
            if dx > 0 or dy > 2:
                px(img, x, y, col("kuro", 0))
            else:
                px(img, x, y, col("kuro", 2))
        elif nd > 0.74:
            # Raised outer cast-iron rim
            if dx + dy < -3.0:
                px(img, x, y, col("ibushi", 5))
            elif dx + dy < 2.5:
                px(img, x, y, col("kuro", 4))
            else:
                px(img, x, y, col("kuro", 2))
        elif nd > 0.63:
            # Inner shadow groove of wheel dish
            px(img, x, y, col("kuro", 0) if dx + dy < 1.0 else col("kuro", 3))
        else:
            # Recessed wheel dish + 4 diagonal/orthogonal ribs
            rib = abs(dx) <= 0.8 or abs(dy) <= 0.8
            if rib:
                px(img, x, y, col("kuro", 4) if dx + dy < 1 else col("kuro", 3))
            else:
                px(img, x, y, col("kuro", 1) if dx + dy < 0 else col("kuro", 2))

    # 6d. Prominent 3/4 square hub protruding from center of the nearer wheel
    # Drop shadow on dish to right/bottom of square hub
    rect(img, 35, 16, 41, 22, col("kuro", 0))
    # 3/4 top horizontal ledge of square hub
    hline(img, 34, 39, 14, col("kuro", 0))
    hline(img, 34, 39, 15, col("steel", 6))
    px(img, 33, 15, col("kuro", 0))
    px(img, 40, 15, col("kuro", 0))
    # 3/4 left vertical bevel of square hub
    for y in range(16, 21):
        px(img, 33, y, col("kuro", 0))
        px(img, 34, y, col("ibushi", 6) if y <= 18 else col("ibushi", 5))
    # Front 6x6 outlined square face (x=35..40, y=16..21)
    for y in range(16, 21):
        for x in range(35, 40):
            if y == 16 and x < 39:
                px(img, x, y, col("ibushi", 6))
            elif x == 35 and y < 20:
                px(img, x, y, col("ibushi", 5))
            elif x == 39 or y == 20:
                px(img, x, y, col("ibushi", 2))
            else:
                px(img, x, y, col("ibushi", 4))
        px(img, 40, y, col("kuro", 0))
    hline(img, 34, 40, 21, col("kuro", 0))
    # Central axle pin inside square hub
    px(img, 37, 18, col("steel", 6))
    px(img, 38, 18, col("kuro", 1))
    px(img, 37, 19, col("kuro", 1))
    px(img, 38, 19, col("kuro", 0))

    # Reinforce front chock cradle lip cradling bottom of nearer wheel
    hline(img, 33, 39, 26, col("wood", 4))
    hline(img, 31, 40, 27, col("wood", 2))
    hline(img, 30, 41, 28, col("wood", 0))

    return img


def make_rail_turntable():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cx, cy = 24.0, 14.5
    rx_out, ry_out = 22.0, 12.0
    rx_in, ry_in = 17.8, 9.5

    # 1. Ground contact shadow beneath front curb of bronze ground ring
    for y in range(16, 31):
        for x in range(1, 47):
            if in_ellipse(x, y, cx + 0.5, cy + 3.2, rx_out + 0.4, ry_out + 0.4):
                px(img, x, y, col("pavement", 0))
            if in_ellipse(x, y, cx + 0.3, cy + 2.5, rx_out, ry_out):
                px(img, x, y, col("ink", 0))

    # 2. Front vertical curb thickness of the bronze ground ring (2px 3/4 depth)
    curb_mask = {
        (x, y)
        for y in range(14, 30)
        for x in range(1, 47)
        if in_ellipse(x, y, cx, cy + 2.0, rx_out, ry_out)
        or in_ellipse(x, y, cx, cy + 1.0, rx_out, ry_out)
    }
    top_mask = {
        (x, y)
        for y in range(1, 29)
        for x in range(1, 47)
        if in_ellipse(x, y, cx, cy, rx_out, ry_out)
    }
    for x, y in curb_mask - top_mask:
        is_bot = (x, y + 1) not in curb_mask or (x - 1, y) not in (curb_mask | top_mask) or (x + 1, y) not in (curb_mask | top_mask)
        if is_bot:
            px(img, x, y, col("yellow", 0))
        else:
            if x < 14:
                px(img, x, y, col("yellow", 3))
            elif x < 31:
                px(img, x, y, col("yellow", 2))
            else:
                px(img, x, y, col("yellow", 1))

    # 3. Top plane of the bronze ground ring
    for x, y in top_mask:
        is_outer = any((x + dx, y + dy) not in top_mask for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_outer:
            px(img, x, y, col("yellow", 0))
        else:
            dx = (x - cx) / rx_out
            dy = (y - cy) / ry_out
            light = -(dx * 0.65 + dy * 0.75)
            if light > 0.55:
                px(img, x, y, col("yellow", 5) if light > 0.78 else col("yellow", 4))
            elif light > 0.12:
                px(img, x, y, col("yellow", 3))
            elif light > -0.35:
                px(img, x, y, col("yellow", 2))
            else:
                px(img, x, y, col("yellow", 1))

    # Subtle bronze casting seams & rivets around the bronze ground ring
    for ang_deg in [25, 155, 205, 250, 290, 335]:
        rad = math.radians(ang_deg)
        bx = int(round(cx + math.cos(rad) * 19.8))
        by = int(round(cy + math.sin(rad) * 10.7))
        px(img, bx, by, col("yellow", 5) if by < cy else col("yellow", 3))
        px(img, bx + 1, by, col("yellow", 0))

    # 4. Round iron turntable platter lying flush inside the bronze ground ring
    iron_mask = {
        (x, y)
        for y in range(3, 26)
        for x in range(5, 44)
        if in_ellipse(x, y, cx, cy, rx_in, ry_in)
    }
    for x, y in iron_mask:
        is_seam = any((x + dx, y + dy) not in iron_mask for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_seam:
            # 1px dark flush rotational clearance gap between platter and bronze ring
            px(img, x, y, col("kuro", 0))
        else:
            dx = x - cx
            dy = y - cy
            # Bevel highlight just inside top-left iron rim
            on_inner_bevel = any(
                (x + ox, y + oy) not in iron_mask for ox, oy in [(-2, 0), (0, -2)]
            )
            if on_inner_bevel and (dx + dy) < 4:
                px(img, x, y, col("ibushi", 5))
            else:
                # Cast-iron deck plating with vertical plate joints
                if int(dx) in (-9, 0, 9):
                    px(img, x, y, col("kuro", 2))
                elif int(dx) in (-8, 1, 10):
                    px(img, x, y, col("ibushi", 4) if dx + dy < 2 else col("kuro", 4))
                else:
                    light = -(dx / rx_in * 0.6 + dy / ry_in * 0.7)
                    if light > 0.25:
                        px(img, x, y, col("ibushi", 4))
                    elif light > -0.2:
                        px(img, x, y, col("kuro", 4))
                    else:
                        px(img, x, y, col("kuro", 3))

    # Central iron pivot boss with bronze grease cap in middle of turntable
    for y in range(12, 17):
        for x in range(21, 28):
            if in_ellipse(x, y, cx, cy, 3.2, 2.0):
                if not in_ellipse(x, y, cx, cy, 2.3, 1.3):
                    px(img, x, y, col("kuro", 1))
                else:
                    px(img, x, y, col("ibushi", 5) if x + y < 39 else col("ibushi", 3))
    px(img, 24, 14, col("yellow", 4))
    px(img, 24, 15, col("yellow", 1))

    # Rivet dots on iron deck plates
    for rx_dot in [11, 14, 17, 20, 28, 31, 34, 37]:
        px(img, rx_dot, 13, col("ibushi", 5))
        px(img, rx_dot, 21 if in_ellipse(rx_dot, 21, cx, cy, rx_in - 1.5, ry_in - 1.2) else 15, col("kuro", 2))

    # 5. Exposed toothed sector at the near edge (arc pocket in front bronze collar)
    # Recessed sector window spanning x = 13..35 along the near/front arc
    pit_pixels = set()
    for x in range(13, 36):
        dx_n = (x - cx) / rx_out
        y_outer_arc = cy + ry_out * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))
        dx_i = (x - cx) / rx_in
        y_inner_arc = cy + ry_in * math.sqrt(max(0.0, 1.0 - min(0.98, dx_i * dx_i)))
        y_top_pit = int(round(y_inner_arc)) - 1
        y_bot_pit = int(round(y_outer_arc))
        for y in range(y_top_pit, y_bot_pit + 1):
            pit_pixels.add((x, y))
            if x in (13, 35) or y == y_bot_pit:
                px(img, x, y, col("yellow", 0))
            elif x == 14:
                px(img, x, y, col("yellow", 1))
            elif y == y_top_pit:
                px(img, x, y, col("kuro", 0))
            else:
                px(img, x, y, col("kuro", 0) if y <= y_top_pit + 2 else col("kuro", 1))

    # 7 radial/curved iron-steel gear teeth protruding from turntable rim into near pit
    tooth_xs = [15, 18, 21, 24, 27, 30, 33]
    for tx in tooth_xs:
        for ox in (0, 1):
            x = tx + ox
            dx_i = (x - cx) / rx_in
            y_rim = int(round(cy + ry_in * math.sqrt(max(0.0, 1.0 - min(0.96, dx_i * dx_i))))) - 1
            # Top lit plane of gear tooth (flush/stepping from platter rim)
            top_c = col("steel", 5) if (x < 28 and ox == 0) else col("steel", 4)
            if x >= 31 and ox == 1:
                top_c = col("steel", 3)
            px(img, x, y_rim, top_c)
            # Front 2px vertical face of gear tooth inside dark pit
            px(img, x, y_rim + 1, col("steel", 3) if ox == 0 else col("steel", 2))
            px(img, x, y_rim + 2, col("steel", 1))

    # 6. Two raised parallel steel rails across the top of the turntable
    for y_rail in (8, 16):
        # Compute horizontal span clipped inside the round iron turntable platter
        ymid = y_rail + 1.5
        dy_norm = (ymid - cy) / (ry_in - 0.8)
        half_span = int((rx_in - 1.0) * math.sqrt(max(0.0, 1.0 - dy_norm * dy_norm)))
        x1 = int(cx - half_span)
        x2 = int(cx + half_span)

        # Drop shadow on iron deck directly below rail base
        for x in range(x1 + 1, x2):
            if in_ellipse(x, y_rail + 4, cx, cy, rx_in - 1.0, ry_in - 0.8):
                px(img, x, y_rail + 4, col("kuro", 1))

        for x in range(x1, x2 + 1):
            is_end = x in (x1, x2)
            if is_end:
                # 3/4 rail end-cut profile
                px(img, x, y_rail, col("steel", 0))
                px(img, x, y_rail + 1, col("steel", 4 if x == x1 else 1))
                px(img, x, y_rail + 2, col("steel", 2 if x == x1 else 0))
                px(img, x, y_rail + 3, col("steel", 0))
            else:
                # Top bright steel crown (2px tall)
                px(img, x, y_rail, col("steel", 6) if x < 33 else col("steel", 5))
                px(img, x, y_rail + 1, col("steel", 5) if x < 30 else col("steel", 4))
                # Shaded vertical rail web
                px(img, x, y_rail + 2, col("steel", 2) if x < 32 else col("steel", 1))
                # Bottom flange + periodic bolted rail clips
                if (x - x1) % 5 == 2:
                    px(img, x, y_rail + 3, col("steel", 4))
                else:
                    px(img, x, y_rail + 3, col("steel", 0))

    return img


def make_stone_core_rack():
    random.seed(42)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Soft opaque ground contact shadow under the iron cradle
    for x in range(3, 46):
        px(img, x, 29, col("ink", 0))
    for x in range(4, 46):
        px(img, x, 30, col("pavement", 0))
    for fx in (5, 23, 41):
        hline(img, fx - 1, fx + 4, 30, col("ink", 0))

    # 2. Rear iron cradle frame & side rails (behind the 3 stone cores)
    # Rear cross-bar peeking in gaps and ends
    rect(img, 3, 8, 44, 15, col("kuro", 1))
    hline(img, 3, 44, 8, col("kuro", 0))
    hline(img, 4, 43, 9, col("ibushi", 4))

    # Left & right 3/4 side cradle bars extending forward from back rail to front bracket
    for y in range(8, 26):
        # Left side bar (x = 3..5)
        px(img, 3, y, col("kuro", 0))
        px(img, 4, y, col("ibushi", 5) if y < 18 else col("ibushi", 4))
        px(img, 5, y, col("kuro", 3))
        # Right side bar (x = 42..44)
        px(img, 42, y, col("kuro", 2))
        px(img, 43, y, col("ibushi", 4) if y < 18 else col("ibushi", 3))
        px(img, 44, y, col("kuro", 0))

    # Rear inner divider horns between cores (x = 17..18 and x = 30..31)
    for hx in (17, 30):
        px(img, hx, 8, col("kuro", 0))
        px(img, hx + 1, 8, col("kuro", 0))
        px(img, hx, 9, col("ibushi", 4))
        px(img, hx + 1, 9, col("ibushi", 3))
        for y in range(10, 24):
            px(img, hx, y, col("kuro", 2))
            px(img, hx + 1, y, col("kuro", 1))

    # 3. Three thick cylindrical rock samples lying side by side
    # Circle bounds helper for 11x10 circular front cut face
    def circle_y_bounds(dx):
        adx = abs(dx)
        if adx <= 2:
            return 15, 24
        if adx == 3:
            return 16, 23
        if adx == 4:
            return 17, 22
        return 18, 21

    # Distinct geological slate ('S') & ochre ('O') stripe bands for each core
    strata_patterns = [
        ["S", "S", "S", "O", "O", "S", "S", "S", "O", "O", "S"],
        ["O", "O", "S", "S", "S", "O", "O", "O", "S", "S", "S"],
        ["S", "S", "O", "O", "S", "S", "O", "O", "S", "S", "O"],
    ]
    core_centers = [11, 24, 37]
    depth_len = 11

    for idx, cx_core in enumerate(core_centers):
        pattern = strata_patterns[idx]

        # 3a. Curved striped slate and ochre cylindrical top barrel
        for dx in range(-5, 6):
            x = cx_core + dx
            yf_top, yf_bot = circle_y_bounds(dx)
            yb_top = yf_top - depth_len

            for y in range(yb_top, yf_top):
                s = y - yb_top  # 0..10 curved slice wrapping over cylinder
                band_idx = min(10, max(0, s + (1 if (idx == 1 and dx > 1) else 0)))
                mat = pattern[band_idx]

                # Per-material darkest ramp shade outline on outer barrel edges
                is_back_edge = s == 0
                is_side_edge = abs(dx) == 5
                if is_back_edge or is_side_edge:
                    if mat == "S":
                        px(img, x, y, col("kawara", 0))
                    else:
                        px(img, x, y, col("orange", 0))
                    continue

                # Top-left lit cylindrical shading across dx = -4..+4
                jitter = 1 if ((x * 7 + y * 13 + idx * 5) % 11 == 0) else 0
                if mat == "S":
                    if dx in (-3, -2):
                        shade = 6 - jitter
                    elif dx in (-4, -1, 0):
                        shade = 5 - jitter
                    elif dx in (1, 2):
                        shade = 3 + jitter
                    elif dx == 3:
                        shade = 2
                    else:
                        shade = 1
                    px(img, x, y, col("kawara", shade))
                else:
                    if dx in (-3, -2):
                        c_rgba = col("yellow", 4) if jitter == 0 else col("orange", 4)
                    elif dx in (-4, -1, 0):
                        c_rgba = col("orange", 4) if jitter == 0 else col("yellow", 3)
                    elif dx in (1, 2):
                        c_rgba = col("orange", 3)
                    elif dx == 3:
                        c_rgba = col("orange", 2)
                    else:
                        c_rgba = col("orange", 1)
                    px(img, x, y, c_rgba)

        # 3b. Pale circular cut end facing forward
        for dx in range(-5, 6):
            x = cx_core + dx
            yf_top, yf_bot = circle_y_bounds(dx)
            for y in range(yf_top, yf_bot + 1):
                dy = y - 19.5
                is_bot_or_side_outline = (
                    y == yf_bot
                    or abs(dx) == 5
                    or (abs(dx) == 4 and y == yf_bot - 1 and dx > 0)
                )
                is_upper_cut_chamfer = y == yf_top and abs(dx) <= 4

                if is_bot_or_side_outline:
                    # Pale cut-stone ramp darkest outline
                    px(img, x, y, col("concrete", 0))
                elif is_upper_cut_chamfer:
                    # Crisp bright saw-cut top chamfer separating top barrel from front face
                    if dx <= 1:
                        px(img, x, y, col("cream", 6))
                    elif dx <= 3:
                        px(img, x, y, col("cream", 5))
                    else:
                        px(img, x, y, col("concrete", 5))
                else:
                    # Planar top-left-to-bottom-right pale cut-stone shading
                    val = dx * 0.7 + dy * 0.8
                    ring = abs(math.hypot(dx, dy) - 2.3) < 0.45
                    if ring and val > -0.5:
                        px(img, x, y, col("cream", 3) if idx != 1 else col("concrete", 4))
                    elif val < -2.2:
                        px(img, x, y, col("cream", 6))
                    elif val < -0.3:
                        px(img, x, y, col("cream", 5))
                    elif val < 1.5:
                        px(img, x, y, col("cream", 4) if (x + y) % 2 == 0 else col("concrete", 6))
                    elif val < 3.0:
                        px(img, x, y, col("concrete", 5))
                    else:
                        px(img, x, y, col("concrete", 4))

    # 4. Front low notched iron cradle (scalloped saddle rail + brackets + squat feet)
    # Base iron beam below circular ends (y = 25..27)
    for x in range(3, 45):
        px(img, x, 25, col("kuro", 0))
        px(img, x, 26, col("ibushi", 4) if x < 26 else col("kuro", 4))
        px(img, x, 27, col("kuro", 0))

    # Scalloped iron cradle pockets hugging lower outer curves of each core
    for cx_core in core_centers:
        for dx in (-4, -3, 3, 4):
            x = cx_core + dx
            _, yf_bot = circle_y_bounds(dx)
            for y in range(yf_bot + 1, 26):
                if y == yf_bot + 1:
                    px(img, x, y, col("kuro", 0))
                else:
                    px(img, x, y, col("ibushi", 3) if dx < 0 else col("kuro", 3))

    # Front inner saddle divider horns (x = 17..18 and x = 30..31) with 3/4 top caps
    for hx in (17, 30):
        px(img, hx, 19, col("kuro", 0))
        px(img, hx + 1, 19, col("kuro", 0))
        px(img, hx, 20, col("ibushi", 6))
        px(img, hx + 1, 20, col("ibushi", 5))
        for y in range(21, 27):
            px(img, hx, y, col("ibushi", 4) if y < 25 else col("ibushi", 3))
            px(img, hx + 1, y, col("kuro", 3))

    # Outer front iron clamping brackets (x = 3..5 and x = 42..44)
    for bx, is_left in [(3, True), (42, False)]:
        hline(img, bx, bx + 2, 17, col("kuro", 0))
        px(img, bx, 18, col("kuro", 0))
        px(img, bx + 1, 18, col("ibushi", 6 if is_left else 5))
        px(img, bx + 2, 18, col("ibushi", 5) if is_left else col("kuro", 0))
        for y in range(19, 27):
            px(img, bx, y, col("kuro", 0) if is_left else col("kuro", 3))
            px(img, bx + 1, y, col("ibushi", 4 if is_left else 3))
            px(img, bx + 2, y, col("kuro", 3) if is_left else col("kuro", 0))
        # Steel rivet on each outer bracket
        px(img, bx + 1, 22, col("steel", 6 if is_left else 5))

    # Rivets along front cradle rail under each core
    for cx_core in core_centers:
        px(img, cx_core - 2, 26, col("steel", 5))
        px(img, cx_core + 2, 26, col("ibushi", 2))

    # Three short squat iron feet supporting the cradle
    for fx in (4, 22, 40):
        for x in range(fx, fx + 4):
            if x in (fx, fx + 3):
                px(img, x, 28, col("kuro", 0))
                px(img, x, 29, col("kuro", 0))
            else:
                px(img, x, 28, col("ibushi", 4) if x == fx + 1 else col("kuro", 3))
                px(img, x, 29, col("kuro", 0))

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-rail-wheelset": make_rail_wheelset(),
        "fa-dwarven-rail-turntable": make_rail_turntable(),
        "fa-dwarven-stone-core-rack": make_stone_core_rack(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (48, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()