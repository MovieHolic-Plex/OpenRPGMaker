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
ALLOWED_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def in_rot_ellipse(x, y, cx, cy, rx, ry, angle_deg=0.0):
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    dx, dy = x - cx, y - cy
    u = dx * ca + dy * sa
    v = -dx * sa + dy * ca
    return (u / rx) ** 2 + (v / ry) ** 2 <= 1.0


def rot_coords(x, y, cx, cy, angle_deg=0.0):
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    dx, dy = x - cx, y - cy
    return dx * ca + dy * sa, -dx * sa + dy * ca


def fill_ellipse(img, cx, cy, rx, ry, color, angle_deg=0.0):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            if in_rot_ellipse(x, y, cx, cy, rx, ry, angle_deg):
                img.putpixel((x, y), color)


def is_border_4(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid mode {img.mode}, expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid size {img.size}, expected {expected_size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")
    if opaque_count == 0:
        raise ValueError("Sprite contains no opaque pixels")


def draw_split_coconut_cargo():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(101)

    ink = PAL["ink"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    white = PAL["white"]

    # Opaque ground contact shadow beneath all three coconut pieces
    fill_ellipse(img, 8.2, 13.2, 6.0, 1.7, ink[1])
    fill_ellipse(img, 23.0, 11.8, 5.8, 1.6, ink[1])
    fill_ellipse(img, 18.0, 13.8, 6.6, 1.7, ink[1])
    fill_ellipse(img, 8.2, 13.1, 4.4, 1.1, ink[0])
    fill_ellipse(img, 23.0, 11.7, 4.2, 1.0, ink[0])
    fill_ellipse(img, 18.0, 13.7, 5.0, 1.1, ink[0])

    # 1. Back-right shaggy whole coconut
    right_mask = set()
    for y in range(h):
        for x in range(w):
            u, v = rot_coords(x, y, 23.0, 6.2, -11.0)
            taper = 1.0 - 0.08 * max(0.0, u / 6.0)
            if (u / 6.0) ** 2 + (v / (4.7 * taper)) ** 2 <= 1.0:
                right_mask.add((x, y))

    for (x, y) in right_mask:
        if is_border_4(right_mask, x, y, w, h):
            put_px(img, x, y, wood[0])
        else:
            u, v = rot_coords(x, y, 23.0, 6.2, -11.0)
            nx = u / 6.0
            ny = v / 4.7
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
            lit = (-0.52 * nx - 0.64 * ny + 0.56 * nz)
            ridge = 0.13 * math.sin(v * 3.3 + 0.35 * u) + (rng.random() - 0.5) * 0.06
            val = lit + ridge
            if val > 0.62:
                col = cedar[5] if (x == 21 and y == 3) else wood[6]
            elif val > 0.38:
                col = wood[5]
            elif val > 0.14:
                col = wood[4]
            elif val > -0.10:
                col = wood[3]
            elif val > -0.32:
                col = wood[2]
            else:
                col = wood[1]
            put_px(img, x, y, col)

    # Shaggy fibrous husk barbs on back-right coconut
    for (ix, iy, ic, ox, oy) in [
        (20, 2, wood[4], 19, 1),
        (24, 2, wood[4], 25, 1),
        (28, 4, wood[3], 29, 3),
        (28, 6, wood[2], 30, 5),
        (29, 5, wood[1], 29, 5),
        (28, 9, wood[1], 29, 10),
    ]:
        put_px(img, ix, iy, ic)
        put_px(img, ox, oy, wood[0])

    # 2. Left shaggy whole coconut
    left_mask = set()
    for y in range(h):
        for x in range(w):
            u, v = rot_coords(x, y, 8.2, 7.5, 12.0)
            taper = 1.0 - 0.12 * max(0.0, -u / 6.3)
            if (u / 6.3) ** 2 + (v / (4.9 * taper)) ** 2 <= 1.0:
                left_mask.add((x, y))

    for (x, y) in left_mask:
        if is_border_4(left_mask, x, y, w, h):
            put_px(img, x, y, wood[0])
        else:
            u, v = rot_coords(x, y, 8.2, 7.5, 12.0)
            nx = u / 6.3
            ny = v / 4.9
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
            lit = (-0.54 * nx - 0.64 * ny + 0.55 * nz)
            theta = math.atan2(y - 8.0, x - 2.3)
            fiber = 0.14 * math.sin(theta * 8.5) + (rng.random() - 0.5) * 0.06
            # Ambient occlusion pocket on right side where split half leans
            ao = -0.26 if (x >= 11 and y >= 5) else 0.0
            val = lit + fiber + ao
            if val > 0.62:
                col = cedar[5] if (x in (6, 7) and y == 4) else wood[6]
            elif val > 0.38:
                col = wood[5]
            elif val > 0.14:
                col = wood[4]
            elif val > -0.10:
                col = wood[3]
            elif val > -0.32:
                col = wood[2]
            else:
                col = wood[1]
            put_px(img, x, y, col)

    # Coconut pores ("eyes") and shaggy husk tufts on left coconut
    for (ex, ey) in [(4, 6), (5, 8), (3, 8)]:
        put_px(img, ex, ey, darkwood[0])
    put_px(img, 5, 6, wood[3])
    put_px(img, 6, 8, wood[2])

    for (ix, iy, ic, ox, oy) in [
        (5, 3, wood[4], 4, 2),
        (9, 3, wood[4], 9, 2),
        (2, 6, wood[3], 1, 5),
        (2, 9, wood[2], 1, 10),
        (5, 12, wood[1], 4, 13),
        (11, 3, wood[3], 12, 2),
    ]:
        put_px(img, ix, iy, ic)
        put_px(img, ox, oy, wood[0])

    # Ambient occlusion cast onto back-right coconut behind the propped split half
    for y in range(4, 13):
        for x in range(16, 23):
            if (x, y) in right_mask and in_rot_ellipse(x, y, 18.0, 9.0, 6.7, 5.0, -26.0):
                cur = img.getpixel((x, y))
                if cur in wood:
                    idx = max(0, wood.index(cur) - 2)
                    put_px(img, x, y, wood[idx])

    # 3. Propped-up split coconut half with thick white rim facing diagonally forward-right
    shell_mask = set()
    for t in (0.0, 0.25, 0.5, 0.75, 1.0):
        cx = 16.6 + (18.3 - 16.6) * t
        cy = 7.9 + (9.6 - 7.9) * t
        rx = 5.7 + 0.2 * t
        ry = 4.4 - 0.3 * t
        for y in range(h):
            for x in range(w):
                if in_rot_ellipse(x, y, cx, cy, rx, ry, -26.0):
                    shell_mask.add((x, y))

    for (x, y) in shell_mask:
        if is_border_4(shell_mask, x, y, w, h):
            put_px(img, x, y, wood[0])
        else:
            u, v = rot_coords(x, y, 17.0, 8.2, -26.0)
            lit = -0.35 * (u / 5.8) - 0.75 * (v / 4.4) + 0.25
            fiber = 0.12 * math.sin(u * 2.4 - v * 1.8)
            val = lit + fiber
            if val > 0.55:
                col = wood[6]
            elif val > 0.30:
                col = wood[5]
            elif val > 0.08:
                col = wood[4]
            elif val > -0.15:
                col = wood[3]
            else:
                col = wood[1] if y >= 12 else wood[2]
            put_px(img, x, y, col)

    # Shaggy outer fibers on the split coconut shell
    for (ix, iy, ic, ox, oy) in [
        (12, 7, wood[4], 11, 6),
        (14, 5, wood[5], 13, 4),
        (17, 4, wood[5], 17, 3),
        (12, 11, wood[2], 11, 12),
    ]:
        put_px(img, ix, iy, ic)
        put_px(img, ox, oy, wood[0])

    # Thick white coconut flesh rim & concave hollow interior
    meat_mask = set()
    cavity_mask = set()
    for y in range(h):
        for x in range(w):
            if (x, y) in shell_mask and not is_border_4(shell_mask, x, y, w, h):
                if in_rot_ellipse(x, y, 18.4, 9.6, 5.1, 3.4, -26.0):
                    meat_mask.add((x, y))
                if in_rot_ellipse(x, y, 18.7, 9.9, 2.8, 1.65, -26.0):
                    cavity_mask.add((x, y))

    # Thin dark brown inner husk testa just outside white meat
    for (x, y) in shell_mask:
        if (x, y) not in meat_mask and not is_border_4(shell_mask, x, y, w, h):
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) in meat_mask:
                    put_px(img, x, y, wood[1] if (x + y < 27) else wood[0])
                    break

    for (x, y) in meat_mask:
        u, v = rot_coords(x, y, 18.4, 9.6, -26.0)
        if (x, y) not in cavity_mask:
            # Thick white flesh rim facing diagonally forward-right
            rim_lit = -0.35 * (u / 5.1) - 0.55 * (v / 3.4)
            if rim_lit > 0.22:
                col = white[6]
            elif rim_lit > -0.05:
                col = white[5]
            elif rim_lit > -0.32:
                col = white[4]
            else:
                col = white[3]
            put_px(img, x, y, col)
        else:
            # Concave hollow cup interior (overhang shadow top-left, lit bowl bottom-right)
            cu, cv = rot_coords(x, y, 18.7, 9.9, -26.0)
            depth = 0.25 * (cu / 2.8) + 0.85 * (cv / 1.65)
            if depth < -0.25:
                col = white[0]
            elif depth < 0.10:
                col = white[1]
            elif depth < 0.42:
                col = white[2]
            else:
                col = white[4]
            put_px(img, x, y, col)

    # Wet inner sheen pixel inside the split coconut hollow
    if (20, 10) in cavity_mask:
        put_px(img, 20, 10, white[6])

    return img


def draw_captains_watch_glass():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = random.Random(202)

    ink = PAL["ink"]
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    glass = PAL["glass"]
    white = PAL["white"]

    # 1. Opaque ground contact shadow
    fill_ellipse(img, 16.3, 27.8, 11.6, 3.0, ink[1])
    fill_ellipse(img, 15.8, 27.5, 9.8, 2.2, ink[0])

    # Helper to draw a 3/4 dark teak disc (top plane + vertical front rim)
    def draw_teak_disc(cy_top, thickness, under_bulb_shadow=False):
        top_mask = set()
        full_mask = set()
        rx, ry = 11.5, 3.2
        for y in range(h):
            for x in range(w):
                if in_rot_ellipse(x, y, 15.5, cy_top, rx, ry):
                    top_mask.add((x, y))
                    full_mask.add((x, y))
                else:
                    for dy_step in range(1, thickness * 2 + 1):
                        if in_rot_ellipse(x, y - dy_step * 0.5, 15.5, cy_top, rx, ry):
                            full_mask.add((x, y))
                            break

        for (x, y) in full_mask:
            if is_border_4(full_mask, x, y, w, h):
                put_px(img, x, y, darkwood[0])
            elif (x, y) in top_mask and (x, y + 1) in top_mask:
                # Visible 3/4 top circular plane
                dx = (x - 15.5) / rx
                dy = (y - cy_top) / ry
                grain = 0.10 * math.sin(y * 2.8 + x * 0.35)
                lit = -0.52 * dx - 0.45 * dy + grain
                if under_bulb_shadow and in_rot_ellipse(x, y, 15.8, cy_top + 0.1, 7.6, 2.2):
                    col = darkwood[1] if dx > 0.1 else darkwood[2]
                else:
                    if lit > 0.34:
                        col = wood[3] if (y % 2 == 0 and x < 13) else darkwood[5]
                    elif lit > 0.08:
                        col = darkwood[4]
                    elif lit > -0.18:
                        col = darkwood[3]
                    else:
                        col = darkwood[2]
                put_px(img, x, y, col)
            elif (x, y) in top_mask:
                # Front bevel lip separating top plane from front vertical edge
                if x < 12:
                    col = darkwood[5]
                elif x < 20:
                    col = darkwood[4]
                else:
                    col = darkwood[3]
                put_px(img, x, y, col)
            else:
                # Vertical front face of teak disc
                if x < 11:
                    col = darkwood[3]
                elif x < 19:
                    col = darkwood[2]
                else:
                    col = darkwood[1]
                put_px(img, x, y, col)

    # 2. Bottom dark teak disc + brass seating bezel
    draw_teak_disc(cy_top=24.3, thickness=2, under_bulb_shadow=True)
    for y in range(22, 27):
        for x in range(8, 24):
            if in_rot_ellipse(x, y, 15.5, 24.1, 7.0, 2.0):
                if not in_rot_ellipse(x, y, 15.5, 24.0, 5.6, 1.4):
                    if x < 13:
                        put_px(img, x, y, yellow[4])
                    elif x < 18:
                        put_px(img, x, y, yellow[3] if y >= 25 else yellow[1])
                    else:
                        put_px(img, x, y, yellow[1])

    # 3. Rear turned brass pillars (layered behind glass bulbs)
    for px_left, c_in in ((10, yellow[2]), (20, yellow[1])):
        draw.rectangle([px_left, 7, px_left + 1, 23], fill=yellow[0])
        for ry_p in range(8, 23):
            put_px(img, px_left + (1 if px_left == 10 else 0), ry_p, c_in)

    # 4. Broad hourglass glass bulbs & high-banked amber sand
    bulb_hw = {
        7: 6.5,
        8: 7.5,
        9: 7.5,
        10: 7.5,
        11: 7.0,
        12: 6.0,
        13: 4.5,
        14: 3.0,
        15: 2.0,
        16: 2.0,
        17: 3.5,
        18: 5.5,
        19: 6.5,
        20: 7.5,
        21: 7.5,
        22: 7.5,
        23: 6.5,
        24: 5.5,
    }

    for y, hw in bulb_hw.items():
        xl = int(math.ceil(15.5 - hw))
        xr = int(math.floor(15.5 + hw))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or (y == 24 and (x <= xl + 1 or x >= xr - 1)):
                put_px(img, x, y, glass[0])
            else:
                u = (x - 15.5) / max(1.0, hw)
                if u < -0.38:
                    col = glass[4]
                elif u < 0.05:
                    col = glass[3]
                elif u < 0.58:
                    col = glass[1] if u > 0.22 else glass[2]
                else:
                    col = glass[3]
                put_px(img, x, y, col)

    # Remaining shallow funnel of amber sand in upper bulb (y=12..14)
    for y in (12, 13, 14):
        xl = int(math.ceil(15.5 - bulb_hw[y])) + 1
        xr = int(math.floor(15.5 + bulb_hw[y])) - 1
        for x in range(xl, xr + 1):
            if y == 12:
                if 14 <= x <= 17:
                    col = orange[1] if x >= 16 else orange[2]
                elif x < 14:
                    col = orange[4]
                else:
                    col = orange[2]
            elif y == 13:
                col = orange[4] if x < 15 else (orange[3] if x < 17 else orange[2])
            else:
                col = orange[3] if x <= 15 else orange[2]
            put_px(img, x, y, col)

    # Falling sand stream through the neck
    put_px(img, 15, 16, orange[5])
    put_px(img, 15, 17, yellow[5])

    # High-banked amber sand filling lower bulb up to conical peak at y=18
    for y in range(18, 25):
        xl = int(math.ceil(15.5 - bulb_hw[y])) + 1
        xr = int(math.floor(15.5 + bulb_hw[y])) - 1
        for x in range(xl, xr + 1):
            if y == 24 and (x <= xl or x >= xr):
                continue
            if x in (15, 16):
                sand_top = 18
            elif 13 <= x <= 18:
                sand_top = 19
            else:
                sand_top = 20
            if y >= sand_top:
                u = (x - 15.5) / 7.0
                grain = (rng.random() - 0.5) * 0.16
                lit = -0.62 * u - 0.22 * ((y - 18) / 6.0) + grain
                if y == 18 and x == 15:
                    col = yellow[5]
                elif lit > 0.32:
                    col = yellow[4] if (x == 12 and y == 21) else orange[5]
                elif lit > 0.08:
                    col = orange[4]
                elif lit > -0.18:
                    col = orange[3]
                elif lit > -0.38:
                    col = orange[2]
                else:
                    col = orange[1]
                put_px(img, x, y, col)

    # Crisp curved glass window highlights over upper & lower bulbs
    for (gx, gy, gc) in [
        (10, 8, white[6]),
        (10, 9, white[6]),
        (9, 9, glass[6]),
        (9, 10, white[6]),
        (10, 10, glass[6]),
        (10, 11, glass[6]),
        (11, 12, glass[5]),
        (21, 9, glass[5]),
        (21, 10, glass[4]),
        (11, 18, glass[6]),
        (10, 19, white[6]),
        (9, 20, white[6]),
        (9, 21, glass[6]),
        (10, 22, glass[5]),
        (22, 20, glass[4]),
        (22, 21, glass[3]),
    ]:
        put_px(img, gx, gy, gc)

    # 5. Broad brass waist collar clamping the hourglass neck
    for y in (15, 16):
        put_px(img, 12, y, yellow[0])
        put_px(img, 13, y, yellow[4])
        put_px(img, 14, y, yellow[5])
        put_px(img, 15, y, yellow[3])
        put_px(img, 16, y, yellow[3])
        put_px(img, 17, y, yellow[2])
        put_px(img, 18, y, yellow[1])
        put_px(img, 19, y, yellow[0])

    # 6. Front turned brass pillars (left lit, right shaded, with baluster rings)
    for y in range(8, 26):
        # Left front pillar (x=4..7)
        if y in (10, 15, 16, 21):
            put_px(img, 3, y, yellow[0])
            put_px(img, 4, y, yellow[4])
            put_px(img, 5, y, yellow[5])
            put_px(img, 6, y, yellow[3])
            put_px(img, 7, y, yellow[1])
            put_px(img, 8, y, yellow[0])
        else:
            put_px(img, 4, y, yellow[0])
            put_px(img, 5, y, yellow[5] if y < 16 else yellow[4])
            put_px(img, 6, y, yellow[3] if y < 16 else yellow[2])
            put_px(img, 7, y, yellow[0])

        # Right front pillar (x=24..27)
        if y in (10, 15, 16, 21):
            put_px(img, 23, y, yellow[0])
            put_px(img, 24, y, yellow[3])
            put_px(img, 25, y, yellow[4])
            put_px(img, 26, y, yellow[2])
            put_px(img, 27, y, yellow[1])
            put_px(img, 28, y, yellow[0])
        else:
            put_px(img, 24, y, yellow[0])
            put_px(img, 25, y, yellow[4] if y < 15 else yellow[3])
            put_px(img, 26, y, yellow[2] if y < 15 else yellow[1])
            put_px(img, 27, y, yellow[0])
    for x in (4, 5, 6, 7, 24, 25, 26, 27):
        put_px(img, x, 25, yellow[0])

    # 7. Top dark teak disc (3/4 top plane + inlaid brass ring & 4 pillar finial nuts)
    draw_teak_disc(cy_top=4.3, thickness=2, under_bulb_shadow=False)

    # Inlaid brass center ring on top teak plane
    for y in range(2, 7):
        for x in range(10, 22):
            if in_rot_ellipse(x, y, 15.5, 4.3, 5.2, 1.45) and not in_rot_ellipse(x, y, 15.5, 4.3, 3.4, 0.85):
                col = yellow[4] if (x + y < 19) else (yellow[3] if x < 18 else yellow[2])
                put_px(img, x, y, col)

    # Four raised brass finial nuts bolted onto the top teak disc
    for (nx, ny, c_hi, c_lo) in [
        (5, 5, yellow[5], yellow[2]),
        (25, 5, yellow[4], yellow[1]),
        (10, 2, yellow[4], yellow[2]),
        (20, 2, yellow[3], yellow[1]),
    ]:
        put_px(img, nx, ny, c_hi)
        put_px(img, nx + 1, ny, c_lo)
        put_px(img, nx, ny + 1, yellow[0])
        put_px(img, nx + 1, ny + 1, yellow[0])

    return img


def draw_torn_drum_rum_cask():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(303)

    ink = PAL["ink"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    maple = PAL["maple"]

    # 1. Opaque ground contact shadow under barrel belly & fallen hoop
    fill_ellipse(img, 12.2, 26.2, 10.6, 2.7, ink[1])
    fill_ellipse(img, 21.8, 27.6, 5.4, 2.0, ink[1])
    fill_ellipse(img, 12.0, 26.0, 8.8, 1.9, ink[0])
    fill_ellipse(img, 21.5, 27.5, 3.8, 1.3, ink[0])

    # 2. Barrel body mask (resting on its side in 3/4 view, open mouth on right)
    def barrel_bounds(x):
        cy = 14.5 + 0.08 * (x - 11.0)
        if x == 1:
            hh = 4.2
        elif x == 2:
            hh = 6.5
        elif x <= 12:
            hh = 10.4 - 0.042 * (x - 11.5) ** 2
        else:
            hh = 10.4 - 0.015 * (x - 12.0) ** 2
        return cy - hh, cy + hh

    cask_mask = set()
    for x in range(1, 23):
        yt, yb = barrel_bounds(x)
        for y in range(int(math.floor(yt)), int(math.ceil(yb)) + 1):
            if 0 <= y < h:
                denom = max(1.0, yb - yt)
                v = min(1.0, max(0.0, (y - yt) / denom))
                x_max = 19.6 + 2.5 * math.sin(math.pi * v)
                if x <= x_max:
                    cask_mask.add((x, y))

    v_seams = (0.14, 0.30, 0.48, 0.67, 0.85)
    for (x, y) in cask_mask:
        if is_border_4(cask_mask, x, y, w, h):
            put_px(img, x, y, wood[0])
        else:
            yt, yb = barrel_bounds(x)
            v = min(1.0, max(0.0, (y - yt) / max(1.0, yb - yt)))
            is_seam = any(abs(v - s) < 0.026 for s in v_seams)
            if is_seam:
                col = wood[2] if v < 0.36 else (wood[1] if v < 0.72 else wood[0])
                put_px(img, x, y, col)
                continue

            # 3/4 top-left cylinder lighting across oak staves
            x_shade = -0.09 * ((x - 8.0) / 10.0)
            grain = (rng.random() - 0.5) * 0.08
            if v < 0.14:
                base = 0.56
            elif v < 0.30:
                base = 0.78
            elif v < 0.48:
                base = 0.54
            elif v < 0.67:
                base = 0.25
            elif v < 0.85:
                base = -0.02
            else:
                base = -0.28
            val = base + x_shade + grain
            if val > 0.74:
                col = cedar[5] if (6 <= x <= 14 and y % 2 == 0) else wood[6]
            elif val > 0.50:
                col = wood[5]
            elif val > 0.22:
                col = wood[4]
            elif val > -0.05:
                col = wood[3]
            elif val > -0.22:
                col = wood[2]
            else:
                col = wood[1]
            put_px(img, x, y, col)

    # Foreshortened wooden bung plug on the visible top plane
    for bx in (12, 13, 14):
        for by in (8, 9):
            put_px(img, bx, by, darkwood[1])
    put_px(img, 13, 8, cedar[5])
    put_px(img, 13, 9, wood[4])
    put_px(img, 13, 10, darkwood[2])

    # 3. Two intact left iron hoops wrapping across top and front planes
    for x_base in (5.3, 11.4):
        hoop_mask = set()
        for y in range(3, 27):
            yt, yb = barrel_bounds(int(round(x_base)))
            if yt - 1 <= y <= yb + 1:
                v = min(1.0, max(0.0, (y - yt) / max(1.0, yb - yt)))
                xc = x_base - 2.0 * math.sin(math.pi * v)
                x0 = int(round(xc - 1.0))
                for hx in (x0, x0 + 1, x0 + 2):
                    if (hx, y) in cask_mask or (yt - 1 <= y <= yb + 1 and hx == x0 + 1):
                        hoop_mask.add((hx, y))

        for (hx, hy) in hoop_mask:
            yt, yb = barrel_bounds(int(round(x_base)))
            v = min(1.0, max(0.0, (hy - yt) / max(1.0, yb - yt)))
            if (hx - 1, hy) not in hoop_mask or (hx + 1, hy) not in hoop_mask or hy <= yt or hy >= yb:
                put_px(img, hx, hy, steel[0])
            else:
                if v < 0.28:
                    col = steel[5]
                elif v < 0.50:
                    col = steel[4]
                elif v < 0.75:
                    col = steel[2]
                else:
                    col = steel[1]
                put_px(img, hx, hy, col)

    # Rivets on intact hoops
    put_px(img, 4, 9, steel[6])
    put_px(img, 3, 16, steel[5])
    put_px(img, 10, 8, steel[6])
    put_px(img, 9, 16, steel[5])

    # 4. Open broken right mouth & dark rum-stained hollow interior
    mouth_mask = set()
    for y in range(5, 26):
        for x in range(16, 24):
            if in_rot_ellipse(x, y, 19.6, 15.3, 2.5, 9.1):
                mouth_mask.add((x, y))

    for (x, y) in mouth_mask:
        if is_border_4(mouth_mask, x, y, w, h) and x >= 20:
            put_px(img, x, y, wood[0])
        elif is_border_4(mouth_mask, x, y, w, h) and x < 20:
            # Exposed cut thickness of broken front barrel rim
            put_px(img, x, y, cedar[4] if y < 14 else wood[3])
        else:
            if y < 16:
                col = ink[0] if x < 20 else darkwood[0]
            elif y < 20:
                col = darkwood[1] if (y % 3 != 0) else darkwood[0]
            else:
                # Deep rum residue pooling inside bottom staves
                col = maple[1] if (x == 20 and y == 22) else (maple[0] if y >= 21 else darkwood[2])
            put_px(img, x, y, col)

    # Jagged broken half-piece of circular barrel head still wedged inside
    for hy in range(15, 23):
        put_px(img, 19, hy, darkwood[2])
        if hy >= 17:
            put_px(img, 20, hy, darkwood[1])
    put_px(img, 19, 15, wood[4])
    put_px(img, 20, 16, cedar[3])

    # Back-side return of slipped iron hoop on the ground (tucked behind lower stave)
    for (bx, by, bc) in [
        (21, 25, steel[0]),
        (22, 25, steel[2]),
        (23, 25, steel[0]),
        (22, 26, steel[0]),
        (23, 26, steel[2]),
        (24, 26, steel[0]),
        (22, 27, steel[0]),
        (23, 27, steel[1]),
        (24, 27, steel[0]),
    ]:
        put_px(img, bx, by, bc)

    # 5. Three sprung oak staves jutting from the open right end
    # Stave 1: Upper sprung stave flaring upward-right (y ~ 2..8, x = 16..30)
    for x in range(16, 31):
        yc = 6.6 - 0.16 * (x - 16)
        ymin = int(round(yc - 2.0))
        ymax = ymin + 4
        if x == 29:
            ymax = ymin + 3
        elif x == 30:
            ymax = ymin + 2
        for y in range(ymin, ymax + 1):
            if y == ymin or y == ymax or x == 30 or (x == 29 and y == ymax):
                if x >= 17:
                    put_px(img, x, y, wood[0])
            elif y == ymin + 1:
                if x == 26:
                    put_px(img, x, y, wood[2])
                elif x >= 27:
                    put_px(img, x, y, cedar[6])
                else:
                    put_px(img, x, y, cedar[5])
            elif y == ymin + 2:
                if x == 26:
                    put_px(img, x, y, wood[2])
                elif x >= 27:
                    put_px(img, x, y, cedar[5])
                else:
                    put_px(img, x, y, wood[5])
            else:
                put_px(img, x, y, wood[3] if x < 24 else wood[2])

    # Stave 3: Lower sprung stave flaring outward & slightly down (y ~ 21..26, x = 17..29)
    for x in range(17, 30):
        yc = 23.0 + 0.12 * (x - 17)
        ymin = int(round(yc - 2.0))
        ymax = ymin + 4
        if x == 29:
            ymin += 1
        for y in range(ymin, ymax + 1):
            if y == ymin or y == ymax or x == 29 or (x == 28 and y == ymin):
                if x >= 18:
                    put_px(img, x, y, wood[0])
            elif y in (ymin + 1, ymin + 2):
                # Concave inner oak surface catching top-left light + rum stain near base
                if x == 26:
                    col = darkwood[1]
                elif x <= 20:
                    col = maple[1] if (x == 19 and y == ymin + 2) else darkwood[3]
                elif x <= 23:
                    col = cedar[3] if y == ymin + 2 else cedar[4]
                else:
                    col = cedar[5] if y == ymin + 1 else cedar[4]
                put_px(img, x, y, col)
            else:
                put_px(img, x, y, wood[2] if x < 24 else wood[1])

    # Stave 2: Middle-front sprung stave jutting boldly right (y = 12..17, x = 15..31)
    for x in range(15, 32):
        ymin, ymax = 12, 17
        for y in range(ymin, ymax + 1):
            # Jagged two-prong splintered oak tip at x=30..31
            if x == 31 and y in (12, 14, 17):
                continue
            if x == 31 and y in (13, 15, 16):
                put_px(img, x, y, wood[0])
                continue
            if x == 30 and y == 14:
                put_px(img, x, y, wood[0])
                continue

            if y == ymin or y == ymax:
                if x >= 16:
                    put_px(img, x, y, wood[0])
            elif y == 13:
                if x == 27:
                    col = wood[2]
                elif x >= 28:
                    col = cedar[6]
                else:
                    col = cedar[5]
                put_px(img, x, y, col)
            elif y == 14:
                if x == 27:
                    col = wood[2]
                elif x >= 28:
                    col = cedar[5]
                else:
                    col = wood[5]
                put_px(img, x, y, col)
            elif y == 15:
                if x == 27:
                    col = wood[1]
                elif x >= 28:
                    col = cedar[4]
                else:
                    col = wood[3] if x in (19, 20, 24) else wood[4]
                put_px(img, x, y, col)
            else:
                put_px(img, x, y, wood[2] if x >= 23 else wood[3])

    # 6. Front arc of the slipped-down iron hoop sliding diagonally off the bottom onto the ground
    slipped_mask = set()
    for y in range(4, 29):
        if y == 4:
            xs = (14, 15, 16)
        elif y <= 25:
            xc = 14.8 + 0.23 * (y - 5)
            x0 = int(round(xc - 1.0))
            xs = (x0, x0 + 1, x0 + 2)
        elif y == 26:
            xs = (19, 20, 21)
        elif y == 27:
            xs = (19, 20, 21, 22, 23)
        else:
            xs = (20, 21, 22, 23)
        for sx in xs:
            slipped_mask.add((sx, y))

    for (sx, sy) in slipped_mask:
        if is_border_4(slipped_mask, sx, sy, w, h):
            put_px(img, sx, sy, steel[0])
        else:
            if sy < 10:
                col = steel[5]
            elif sy < 17:
                col = steel[4]
            elif sy < 24:
                col = steel[3]
            else:
                col = steel[2]
            put_px(img, sx, sy, col)

    # Top highlight & rivets on the slipped iron hoop
    put_px(img, 15, 5, steel[6])
    put_px(img, 16, 10, steel[6])
    put_px(img, 18, 19, steel[5])
    put_px(img, 21, 27, steel[4])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-coconut-cargo", (32, 16), draw_split_coconut_cargo()),
        ("fa-captains-watch-glass", (32, 32), draw_captains_watch_glass()),
        ("fa-torn-drum-rum-cask", (32, 32), draw_torn_drum_rum_cask()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()