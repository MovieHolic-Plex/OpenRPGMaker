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


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_mud_foot(img, cx, cy, rx, ry, light_bias=0):
    dw = PAL["darkwood"]
    soil = PAL["soil"]
    # Contact shadow below disc
    for dx in range(-rx + 1, rx):
        if abs(dx) <= rx - 2:
            px(img, cx + dx, cy + ry + 2, PAL["ink"][0])
        else:
            px(img, cx + dx, cy + ry + 2, PAL["ink"][1])
    px(img, cx - rx + 1, cy + ry + 1, PAL["ink"][1])
    px(img, cx + rx - 1, cy + ry + 1, PAL["ink"][1])

    # Lower cylindrical front thickness of wide round mud foot
    for y_off in (2, 1):
        for x in range(cx - rx, cx + rx + 1):
            nx = (x - cx) / float(rx)
            for dy_test in range(-ry, ry + 1):
                pass
            if nx * nx <= 1.0:
                max_dy = int(math.floor(ry * math.sqrt(max(0.0, 1.0 - nx * nx)) + 0.35))
                yb = cy + max_dy + y_off
                if y_off == 2:
                    px(img, x, yb, dw[0])
                else:
                    if x == cx - rx or x == cx + rx:
                        px(img, x, yb, dw[0])
                    elif x < cx:
                        px(img, x, yb, dw[2])
                    else:
                        px(img, x, yb, dw[1])

    # Top flat circular surface in 3/4 ellipse
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            dx = (x - cx) / float(rx + 0.25)
            dy = (y - cy) / float(ry + 0.35)
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Check if outline pixel on top ellipse
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ndx = (x + ox - cx) / float(rx + 0.25)
                    ndy = (y + oy - cy) / float(ry + 0.35)
                    if ndx * ndx + ndy * ndy > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    if dy > 0.35:
                        px(img, x, y, dw[2] if dx < 0 else dw[1])
                    else:
                        px(img, x, y, dw[0])
                else:
                    score = -dx * 0.65 - dy * 0.55 + light_bias
                    if score > 0.25:
                        px(img, x, y, dw[5])
                    elif score > -0.1:
                        px(img, x, y, dw[4])
                    elif score > -0.45:
                        px(img, x, y, dw[3])
                    else:
                        px(img, x, y, dw[2])
                    # Subtle mud/ring grain near outer rim
                    if 0.48 < d2 < 0.72 and dy > 0:
                        px(img, x, y, soil[2] if dx < 0 else dw[2])


def make_wading_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    steel = PAL["steel"]
    ink = PAL["ink"]

    # Subtle ambient ground shadow connecting under the low three-legged stool
    hline(img, 10, 21, 20, ink[1])
    hline(img, 12, 19, 21, ink[1])

    # 1. Rear-left and rear-right wide round mud feet
    draw_mud_foot(img, 5, 18, 4, 2, light_bias=0.1)
    draw_mud_foot(img, 26, 18, 4, 2, light_bias=-0.12)

    # 2. Rear short wooden legs + iron socket collars
    # Rear-left leg (splaying slightly outward to (5, 18))
    for y in range(9, 18):
        x0 = 4 if y >= 13 else 5
        px(img, x0, y, wood[0])
        px(img, x0 + 1, y, wood[5] if y >= 12 else wood[2])
        px(img, x0 + 2, y, wood[3] if y >= 12 else wood[1])
        px(img, x0 + 3, y, wood[0])
    # Iron ferrule ring at base of rear-left leg
    hline(img, 4, 7, 17, steel[2])
    px(img, 4, 17, steel[0])
    px(img, 5, 17, steel[4])
    px(img, 7, 17, steel[0])
    hline(img, 4, 7, 18, steel[0])

    # Rear-right leg (splaying slightly outward to (26, 18))
    for y in range(9, 18):
        x0 = 24 if y >= 13 else 23
        px(img, x0, y, wood[0])
        px(img, x0 + 1, y, wood[4] if y >= 12 else wood[2])
        px(img, x0 + 2, y, wood[2] if y >= 12 else wood[1])
        px(img, x0 + 3, y, wood[0])
    # Iron ferrule ring at base of rear-right leg
    px(img, 24, 17, steel[0])
    px(img, 25, 17, steel[3])
    px(img, 26, 17, steel[2])
    px(img, 27, 17, steel[0])
    hline(img, 24, 27, 18, steel[0])

    # Shadowy under-seat wooden cleat / trestle brace
    hline(img, 8, 23, 12, wood[0])
    hline(img, 9, 22, 13, wood[1])
    hline(img, 10, 21, 14, wood[0])

    # 3. Front projecting wide round mud foot & short front leg
    draw_mud_foot(img, 15, 25, 5, 2, light_bias=0.05)

    # Short front leg descending from under the triangular front nose (y=18..25)
    for y in range(18, 25):
        px(img, 14, y, wood[0])
        if y <= 19:
            px(img, 15, y, wood[2])
            px(img, 16, y, wood[1])
        else:
            px(img, 15, y, wood[5])
            px(img, 16, y, wood[3])
        px(img, 17, y, wood[0])
    # Wide iron socket collar on the front projecting foot
    px(img, 13, 24, steel[0])
    px(img, 14, 24, steel[4])
    px(img, 15, 24, steel[5])
    px(img, 16, 24, steel[3])
    px(img, 17, 24, steel[1])
    px(img, 18, 24, steel[0])
    hline(img, 14, 17, 25, steel[0])

    # 4. Triangular plank seat (top plane y=3..15, 3px thick front-left/front/front-right edges)
    top_spans = {
        3: (5, 26),
        4: (3, 28),
        5: (3, 28),
        6: (4, 27),
        7: (5, 26),
        8: (6, 25),
        9: (7, 24),
        10: (8, 23),
        11: (9, 22),
        12: (10, 21),
        13: (11, 20),
        14: (12, 19),
        15: (14, 17),
    }

    y_max_top = {}
    for y, (xl, xr) in top_spans.items():
        for x in range(xl, xr + 1):
            y_max_top[x] = max(y_max_top.get(x, 0), y)

    # Fill seat top surface
    for y, (xl, xr) in top_spans.items():
        for x in range(xl, xr + 1):
            if y == 3:
                px(img, x, y, cedar[0])
            elif y == 4 and x in (3, 4, 27, 28):
                px(img, x, y, cedar[0])
            elif x == xl or x == xr:
                px(img, x, y, cedar[0])
            else:
                # Top-left lighting gradient across planks
                t = (x - 4) / 23.0 + (y - 4) / 22.0
                if t < 0.35:
                    col = cedar[6] if y in (4, 9, 13) else cedar[5]
                elif t < 0.78:
                    col = cedar[5] if y in (4, 9, 13) else cedar[4]
                else:
                    col = cedar[4] if y in (4, 9, 13) else cedar[3]
                px(img, x, y, col)

    # Horizontal plank seams across the triangular top (3 sturdy joined planks)
    for seam_y in (8, 12):
        xl, xr = top_spans[seam_y]
        for x in range(xl + 1, xr):
            px(img, x, seam_y, cedar[1] if x > 16 else cedar[2])
        # Subtle highlight bevel along top edge of next plank
        nxl, nxr = top_spans[seam_y + 1]
        for x in range(nxl + 1, nxr):
            px(img, x, seam_y + 1, cedar[6] if x < 17 else cedar[5])

    # Wood grain accents on plank top
    hline(img, 8, 13, 6, cedar[6])
    hline(img, 17, 23, 6, cedar[3])
    hline(img, 10, 15, 10, cedar[5])
    hline(img, 17, 21, 10, cedar[3])
    hline(img, 13, 16, 14, cedar[5])

    # Countersunk iron pegs/rivets over the 3 leg attachment corners
    for rx, ry in ((6, 5), (7, 6), (25, 5), (24, 6), (15, 13), (16, 13)):
        px(img, rx, ry, steel[1])

    # 3px front-left, front-apex, and front-right plank thickness
    for x, ym in sorted(y_max_top.items()):
        if x in (3, 28):
            vline(img, x, 4, ym + 3, cedar[0])
            continue
        if x <= 13:
            # Front-left beveled thickness (partially lit from top-left)
            is_seam = x in (6, 10)
            px(img, x, ym, cedar[2] if is_seam else cedar[5])
            px(img, x, ym + 1, cedar[1] if is_seam else cedar[3])
            px(img, x, ym + 2, cedar[1] if is_seam else cedar[2])
            px(img, x, ym + 3, cedar[0])
        elif x <= 17:
            # Blunt front apex plank end-grain
            px(img, x, ym, cedar[4] if x <= 15 else cedar[3])
            px(img, x, ym + 1, cedar[3] if x <= 15 else cedar[2])
            px(img, x, ym + 2, cedar[2] if x <= 15 else cedar[1])
            px(img, x, ym + 3, cedar[0])
        else:
            # Front-right beveled thickness (in shadow)
            is_seam = x in (21, 25)
            px(img, x, ym, cedar[1] if is_seam else cedar[3])
            px(img, x, ym + 1, cedar[0] if is_seam else cedar[2])
            px(img, x, ym + 2, cedar[1])
            px(img, x, ym + 3, cedar[0])

    return img


def make_pine_marten_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    fw = PAL["floorwood"]
    cedar = PAL["cedar"]
    yel = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under square plinth
    hline(img, 5, 26, 30, ink[0])
    px(img, 5, 30, ink[1])
    px(img, 6, 30, ink[1])
    px(img, 25, 30, ink[1])
    px(img, 26, 30, ink[1])
    px(img, 4, 29, ink[1])
    px(img, 27, 29, ink[1])

    # 2. Dark walnut square plinth in 3/4 top-down perspective
    # Foreshortened square top plane (y=18..23)
    plinth_top = {
        18: (7, 24),
        19: (6, 25),
        20: (6, 25),
        21: (5, 26),
        22: (5, 26),
        23: (5, 26),
    }
    for y, (xl, xr) in plinth_top.items():
        for x in range(xl, xr + 1):
            if y == 18 or x == xl or x == xr:
                px(img, x, y, wood[0])
            elif y == 23:
                px(img, x, y, wood[6] if x < 16 else wood[4])
            else:
                if 10 <= x <= 21 and y in (19, 20, 21):
                    px(img, x, y, wood[2])
                elif x < 15:
                    px(img, x, y, wood[5] if y >= 21 else wood[4])
                else:
                    px(img, x, y, wood[3])

    # Square plinth front face with recessed panel & base moulding (y=24..29)
    hline(img, 5, 26, 24, wood[1])
    px(img, 5, 24, wood[0])
    px(img, 26, 24, wood[0])
    for y in range(25, 28):
        px(img, 5, y, wood[0])
        px(img, 6, y, wood[4])
        for x in range(7, 25):
            if y == 25:
                px(img, x, y, wood[1])
            else:
                px(img, x, y, wood[3] if x < 15 else wood[2])
        px(img, 25, y, wood[1])
        px(img, 26, y, wood[0])

    # Small carved brass lodge plaque on front center of plinth
    rect(img, 13, 26, 18, 27, yel[1])
    px(img, 14, 26, yel[4])
    px(img, 15, 26, yel[3])
    px(img, 16, 26, yel[3])
    px(img, 17, 26, yel[2])

    # Wider stepped foot moulding at base (y=28..29)
    px(img, 4, 28, wood[0])
    hline(img, 5, 16, 28, wood[4])
    hline(img, 17, 25, 28, wood[3])
    px(img, 26, 28, wood[1])
    px(img, 27, 28, wood[0])
    hline(img, 4, 27, 29, wood[0])

    # 3. Upright honey-colored wooden marten statue (floorwood ramp)
    # Rounded triangular ears (y=2..4)
    # Left ear
    hline(img, 10, 11, 2, fw[0])
    px(img, 9, 3, fw[0])
    px(img, 10, 3, fw[5])
    px(img, 11, 3, fw[2])
    px(img, 12, 3, fw[0])
    px(img, 9, 4, fw[0])
    px(img, 10, 4, fw[4])
    px(img, 11, 4, fw[1])
    # Right ear
    hline(img, 19, 20, 2, fw[0])
    px(img, 18, 3, fw[0])
    px(img, 19, 3, fw[2])
    px(img, 20, 3, fw[4])
    px(img, 21, 3, fw[0])
    px(img, 19, 4, fw[1])
    px(img, 20, 4, fw[3])
    px(img, 21, 4, fw[0])

    # Crown & head (y=3..8) - visible top plane of skull for 3/4 view
    hline(img, 13, 17, 3, fw[0])
    px(img, 12, 4, fw[4])
    hline(img, 13, 16, 4, fw[5])
    px(img, 17, 4, fw[4])
    px(img, 18, 4, fw[3])

    # Forehead & cheeks (y=5)
    px(img, 10, 5, fw[0])
    px(img, 11, 5, fw[4])
    px(img, 12, 5, fw[5])
    hline(img, 13, 16, 5, fw[5])
    px(img, 17, 5, fw[4])
    px(img, 18, 5, fw[3])
    px(img, 19, 5, fw[2])
    px(img, 20, 5, fw[0])

    # Alert carved eyes & muzzle bridge (y=6)
    px(img, 10, 6, fw[0])
    px(img, 11, 6, fw[4])
    px(img, 12, 6, fw[0])  # left eye
    px(img, 13, 6, fw[4])
    hline(img, 14, 16, 6, cedar[6])  # lit carved snout bridge
    px(img, 17, 6, fw[3])
    px(img, 18, 6, fw[0])  # right eye
    px(img, 19, 6, fw[2])
    px(img, 20, 6, fw[0])

    # Tapering snout & dark carved nose tip (y=7..8)
    px(img, 11, 7, fw[0])
    px(img, 12, 7, fw[4])
    px(img, 13, 7, fw[4])
    px(img, 14, 7, fw[5])
    px(img, 15, 7, cedar[6])
    px(img, 16, 7, fw[4])
    px(img, 17, 7, fw[3])
    px(img, 18, 7, fw[2])
    px(img, 19, 7, fw[0])

    px(img, 12, 8, fw[0])
    px(img, 13, 8, fw[3])
    px(img, 14, 8, fw[1])
    px(img, 15, 8, fw[0])  # carved nose point
    px(img, 16, 8, fw[1])
    px(img, 17, 8, fw[2])
    px(img, 18, 8, fw[0])

    # Neck & pale honey pine-marten throat bib (y=9..12)
    px(img, 11, 9, fw[0])
    px(img, 12, 9, fw[4])
    px(img, 13, 9, fw[3])
    hline(img, 14, 16, 9, fw[2])  # chin shadow
    px(img, 17, 9, fw[2])
    px(img, 18, 9, fw[1])
    px(img, 19, 9, fw[0])

    for y in (10, 11):
        px(img, 10, y, fw[0])
        px(img, 11, y, fw[4])
        px(img, 12, y, fw[4])
        # Lighter carved honey throat patch
        px(img, 13, y, fw[5])
        px(img, 14, y, cedar[6])
        px(img, 15, y, cedar[6] if y == 10 else fw[5])
        px(img, 16, y, fw[5])
        px(img, 17, y, fw[4])
        px(img, 18, y, fw[3])
        px(img, 19, y, fw[2])
        px(img, 20, y, fw[0])

    # Upper arms & lower point of chest bib (y=12)
    px(img, 10, 12, fw[0])
    px(img, 11, 12, fw[4])
    px(img, 12, 12, fw[4])
    px(img, 13, 12, fw[2])
    hline(img, 14, 16, 12, fw[5])
    px(img, 17, 12, fw[2])
    px(img, 18, 12, fw[3])
    px(img, 19, 12, fw[2])
    px(img, 20, 12, fw[0])

    # Tucked carved forepaws resting upright against chest (y=13..14)
    px(img, 10, 13, fw[0])
    px(img, 11, 13, fw[4])
    px(img, 12, 13, fw[5])  # left paw top
    px(img, 13, 13, fw[5])
    px(img, 14, 13, fw[4])
    px(img, 15, 13, fw[1])  # gap between paws
    px(img, 16, 13, fw[4])  # right paw top
    px(img, 17, 13, fw[4])
    px(img, 18, 13, fw[3])
    px(img, 19, 13, fw[2])
    px(img, 20, 13, fw[0])

    px(img, 10, 14, fw[0])
    px(img, 11, 14, fw[3])
    hline(img, 12, 14, 14, fw[1])  # shadow under tucked left paw
    px(img, 15, 14, fw[3])
    hline(img, 16, 18, 14, fw[1])  # shadow under tucked right paw
    px(img, 19, 14, fw[1])
    px(img, 20, 14, fw[0])

    # Elongated carved waist & torso facets (y=15..16)
    px(img, 10, 15, fw[0])
    px(img, 11, 15, fw[4])
    px(img, 12, 15, fw[4])
    px(img, 13, 15, fw[3])
    hline(img, 14, 16, 15, fw[4])
    px(img, 17, 15, fw[3])
    px(img, 18, 15, fw[2])
    px(img, 19, 15, fw[1])
    px(img, 20, 15, fw[0])

    px(img, 10, 16, fw[0])
    px(img, 11, 16, fw[5])
    px(img, 12, 16, fw[4])
    hline(img, 13, 16, 16, fw[3])
    px(img, 17, 16, fw[3])
    px(img, 18, 16, fw[2])
    px(img, 19, 16, fw[1])
    px(img, 20, 16, fw[0])

    # Seated haunches & hind paws planted on plinth (y=17..20)
    for y in (17, 18, 19):
        px(img, 9, y, fw[0])
        px(img, 10, y, fw[5] if y == 17 else fw[4])
        px(img, 11, y, fw[4])
        px(img, 12, y, fw[3])
        hline(img, 13, 17, y, fw[3] if y == 17 else fw[2])
        px(img, 18, y, fw[2])
        px(img, 19, y, fw[2] if y == 17 else fw[1])
        px(img, 20, y, fw[1])
        px(img, 21, y, fw[0])

    # Carved hind feet at y=20
    px(img, 9, 20, fw[0])
    hline(img, 10, 12, 20, fw[4])
    px(img, 13, 20, fw[0])
    hline(img, 14, 16, 20, fw[1])  # lower body base
    px(img, 17, 20, fw[0])
    hline(img, 18, 20, 20, fw[3])
    px(img, 21, 20, fw[0])

    # 4. Long carved tail curling from right haunch along the entire front edge of plinth
    # Tail base curving around right side of plinth top (x=21..25, y=18..22)
    hline(img, 21, 23, 18, fw[0])
    px(img, 21, 19, fw[2])
    px(img, 22, 19, fw[3])
    px(img, 23, 19, fw[2])
    px(img, 24, 19, fw[0])

    px(img, 21, 20, fw[1])
    px(img, 22, 20, fw[4])
    px(img, 23, 20, fw[3])
    px(img, 24, 20, fw[2])
    px(img, 25, 20, fw[0])

    px(img, 21, 21, fw[0])
    px(img, 22, 21, fw[4])
    px(img, 23, 21, fw[4])
    px(img, 24, 21, fw[2])
    px(img, 25, 21, fw[0])

    # Long front sweep curling along front edge of plinth (x=6..25, y=20..24)
    # Top outline of front tail sweep
    hline(img, 10, 21, 21, fw[0])
    # Curled lush brush tip rising slightly on front-left corner (x=6..10, y=20..23)
    hline(img, 7, 9, 20, fw[0])
    px(img, 6, 21, fw[0])
    px(img, 7, 21, fw[5])
    px(img, 8, 21, cedar[6])
    px(img, 9, 21, fw[5])
    px(img, 10, 21, fw[0])

    # Lit top plane of the thick carved tail (y=22) with diagonal carved wood-fur notches
    px(img, 6, 22, fw[0])
    px(img, 7, 22, cedar[6])
    px(img, 8, 22, fw[5])
    px(img, 9, 22, fw[4])
    for x in range(10, 24):
        if x % 3 == 0:
            px(img, x, 22, fw[3])  # carved chisel facet
        elif x < 18:
            px(img, x, 22, fw[5])
        else:
            px(img, x, 22, fw[4])
    px(img, 24, 22, fw[2])
    px(img, 25, 22, fw[0])

    # Mid/lower rounded volume of tail along plinth rim (y=23)
    px(img, 6, 23, fw[0])
    px(img, 7, 23, fw[4])
    px(img, 8, 23, fw[3])
    for x in range(9, 24):
        if (x + 1) % 3 == 0:
            px(img, x, 23, fw[2])
        else:
            px(img, x, 23, fw[4] if x < 16 else fw[3])
    px(img, 24, 23, fw[0])

    # Dark honey-wood bottom outline of tail (y=24) & cast shadow on plinth front (y=25)
    hline(img, 7, 23, 24, fw[0])
    hline(img, 8, 22, 25, wood[0])

    return img


def make_waxed_coat_bundle():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    yel = PAL["yellow"]
    wood = PAL["wood"]
    steel = PAL["steel"]
    ink = PAL["ink"]

    # 1. Ground contact shadow (y=14)
    hline(img, 5, 26, 14, ink[0])
    px(img, 3, 14, ink[1])
    px(img, 4, 14, ink[1])
    px(img, 27, 14, ink[1])
    px(img, 28, 14, ink[1])
    px(img, 2, 13, ink[1])
    px(img, 29, 13, ink[1])

    # 2. Folded ochre hunting coat base body (x=2..29, y=3..13)
    body_spans = {
        3: (5, 26),
        4: (3, 28),
        5: (2, 29),
        6: (2, 29),
        7: (2, 29),
        8: (2, 29),
        9: (2, 29),
        10: (2, 29),
        11: (2, 29),
        12: (2, 29),
        13: (3, 28),
    }
    for y, (xl, xr) in body_spans.items():
        for x in range(xl, xr + 1):
            if y in (3, 13) or x == xl or x == xr:
                px(img, x, y, yel[0])
            elif y == 4 and x in (3, 4, 27, 28):
                px(img, x, y, yel[0])
            else:
                if y <= 8:
                    px(img, x, y, yel[4] if x < 16 else yel[3])
                elif y <= 10:
                    px(img, x, y, yel[3] if x < 16 else yel[2])
                else:
                    px(img, x, y, yel[2] if x < 18 else yel[1])

    # Front folded coat layer detail & brass snap studs (y=10..12)
    hline(img, 4, 8, 11, yel[1])
    hline(img, 23, 27, 11, yel[0])
    hline(img, 3, 13, 12, yel[3])
    hline(img, 14, 18, 12, yel[2])  # storm flap overlap
    px(img, 13, 12, yel[1])
    px(img, 15, 12, yel[5])  # brass snap stud glint
    px(img, 16, 12, steel[4])
    hline(img, 19, 27, 12, yel[1])

    # 3. Thick raised hunting collar standing upright at top-center (x=9..22, y=0..5)
    hline(img, 11, 20, 0, yel[0])
    # Thick rolled top rim of raised collar
    px(img, 10, 1, yel[0])
    hline(img, 11, 14, 1, yel[5])
    hline(img, 15, 18, 1, yel[4])
    hline(img, 19, 20, 1, yel[3])
    px(img, 21, 1, yel[0])

    # Standing collar side walls (ochre) + warm ribbed brown corduroy inner face
    for y in (2, 3):
        px(img, 9, y, yel[0])
        px(img, 10, y, yel[4])
        px(img, 11, y, yel[4] if y == 2 else yel[3])
        for x in range(12, 20):
            if y == 2:
                # Vertical corduroy ribs inside raised collar
                px(img, x, y, wood[4] if x % 2 == 0 else wood[2])
            else:
                px(img, x, y, wood[2] if x % 2 == 0 else wood[1])
        px(img, 20, y, yel[3] if y == 2 else yel[2])
        px(img, 21, y, yel[2])
        px(img, 22, y, yel[0])

    # Front V-lapels of raised collar meeting above the knot (y=4..5)
    px(img, 9, 4, yel[0])
    px(img, 10, 4, yel[4])
    px(img, 11, 4, yel[3])
    px(img, 12, 4, yel[3])
    px(img, 13, 4, yel[0])
    hline(img, 14, 17, 4, wood[0])  # deep neck shadow inside raised collar
    px(img, 18, 4, yel[0])
    px(img, 19, 4, yel[2])
    px(img, 20, 4, yel[2])
    px(img, 21, 4, yel[1])
    px(img, 22, 4, yel[0])

    hline(img, 10, 12, 5, yel[0])
    hline(img, 19, 21, 5, yel[0])

    # 4. Two broad sleeves sweeping from left & right shoulders and knotted across the top
    # Left broad sleeve arm (x=3..12, y=4..9)
    hline(img, 5, 9, 4, yel[4])
    hline(img, 4, 11, 5, yel[4])
    hline(img, 5, 8, 5, yel[5])  # waxed highlight along top of broad left sleeve
    hline(img, 3, 11, 6, yel[3])
    hline(img, 3, 11, 7, yel[3])
    hline(img, 3, 8, 8, yel[2])
    hline(img, 3, 6, 9, yel[0])  # underside crease of left sleeve

    # Right broad sleeve arm (x=19..28, y=4..9)
    hline(img, 22, 26, 4, yel[3])
    hline(img, 20, 27, 5, yel[4])
    hline(img, 20, 28, 6, yel[3])
    hline(img, 20, 28, 7, yel[2])
    hline(img, 23, 28, 8, yel[1])
    hline(img, 25, 28, 9, yel[0])  # underside crease of right sleeve

    # Two broad sleeve cuff ends emerging below-left and below-right of central knot
    # Left-pointing sleeve cuff end (x=7..12, y=8..11)
    hline(img, 8, 11, 8, yel[0])
    px(img, 7, 9, yel[0])
    px(img, 8, 9, yel[4])
    px(img, 9, 9, yel[2])  # cuff stitch seam
    px(img, 10, 9, yel[4])
    px(img, 11, 9, yel[3])
    px(img, 7, 10, yel[0])
    px(img, 8, 10, wood[0])  # dark open sleeve cuff interior
    px(img, 9, 10, yel[2])
    px(img, 10, 10, yel[3])
    px(img, 11, 10, yel[2])
    hline(img, 8, 12, 11, yel[0])

    # Right-pointing sleeve cuff end (x=19..24, y=8..11)
    hline(img, 20, 23, 8, yel[0])
    px(img, 20, 9, yel[3])
    px(img, 21, 9, yel[3])
    px(img, 22, 9, yel[1])  # cuff stitch seam
    px(img, 23, 9, yel[2])
    px(img, 24, 9, yel[0])
    px(img, 20, 10, yel[2])
    px(img, 21, 10, yel[2])
    px(img, 22, 10, yel[1])
    px(img, 23, 10, wood[0])  # dark open sleeve cuff interior
    px(img, 24, 10, yel[0])
    hline(img, 19, 23, 11, yel[0])

    # Plump interlocking central sleeve knot across the top (x=12..19, y=5..10)
    hline(img, 13, 18, 5, yel[0])
    vline(img, 12, 6, 9, yel[0])
    vline(img, 19, 6, 9, yel[0])
    hline(img, 13, 18, 10, yel[0])
    hline(img, 14, 17, 11, yel[1])  # knot cast shadow onto coat below

    # Diagonal overhand knot folds & waxed highlights inside (13..18, 6..9)
    # Row 6
    px(img, 13, 6, yel[4])
    px(img, 14, 6, yel[5])
    px(img, 15, 6, yel[5])
    px(img, 16, 6, yel[3])
    px(img, 17, 6, yel[1])  # diagonal knot tuck crease
    px(img, 18, 6, yel[3])
    # Row 7
    px(img, 13, 7, yel[3])
    px(img, 14, 7, yel[5])
    px(img, 15, 7, yel[4])
    px(img, 16, 7, yel[4])
    px(img, 17, 7, yel[2])
    px(img, 18, 7, yel[0])  # diagonal knot tuck crease
    # Row 8
    px(img, 13, 8, yel[0])  # lower-left tuck crease
    px(img, 14, 8, yel[3])
    px(img, 15, 8, yel[4])
    px(img, 16, 8, yel[4])
    px(img, 17, 8, yel[3])
    px(img, 18, 8, yel[2])
    # Row 9
    px(img, 13, 9, yel[2])
    px(img, 14, 9, yel[1])  # lower-left tuck crease
    px(img, 15, 9, yel[2])
    px(img, 16, 9, yel[3])
    px(img, 17, 9, yel[3])
    px(img, 18, 9, yel[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-wading-seat", (32, 32), make_wading_seat()),
        ("fa-lodge-pine-marten-statue", (32, 32), make_pine_marten_statue()),
        ("fa-lodge-waxed-coat-bundle", (32, 16), make_waxed_coat_bundle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()