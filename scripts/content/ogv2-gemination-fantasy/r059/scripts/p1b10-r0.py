import math
import os
from pathlib import Path
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


def hex_to_rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


def c(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(draw, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    draw.line([(x1, y), (x2, y)], fill=color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0) or (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})"
                    )


def build_sea_chart_bolster():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque contact shadow underneath the bolster
    hline(draw, 4, 14, 13, c("ink", 0))
    px(img, 3, 13, c("pavement", 0))
    hline(draw, 5, 26, 14, c("ink", 0))
    px(img, 4, 14, c("pavement", 0))
    hline(draw, 27, 28, 14, c("pavement", 0))
    hline(draw, 19, 26, 15, c("pavement", 0))

    # Left rounded bolster end cap (x = 2..4)
    for y in range(5, 10):
        px(img, 2, y, c("cream", 0))
    px(img, 3, 3, c("cream", 0))
    px(img, 3, 4, c("cream", 0))
    px(img, 3, 5, c("cream", 5))
    px(img, 3, 6, c("cream", 5))
    px(img, 3, 7, c("cream", 4))
    px(img, 3, 8, c("cream", 3))
    px(img, 3, 9, c("cream", 2))
    px(img, 3, 10, c("cream", 1))
    px(img, 3, 11, c("cream", 0))

    px(img, 4, 2, c("cream", 0))
    px(img, 4, 3, c("cream", 6))
    for y in range(4, 7):
        px(img, 4, y, c("cream", 5))
    px(img, 4, 7, c("cream", 4))
    px(img, 4, 8, c("cream", 3))
    px(img, 4, 9, c("cream", 4))
    px(img, 4, 10, c("cream", 0))
    px(img, 4, 11, c("cream", 1))
    px(img, 4, 12, c("cream", 0))

    # Main cream canvas cylinder body (x = 5..21), angled slightly forward-right
    for x in range(5, 22):
        ty = 1 if x <= 15 else 2
        by = 12 if x <= 13 else 13
        lip_y = 9 if x <= 13 else 10

        px(img, x, ty, c("cream", 0))
        px(img, x, ty + 1, c("cream", 6) if x <= 15 else c("cream", 5))
        for y in range(ty + 2, ty + 5):
            px(img, x, y, c("cream", 5))
        px(img, x, ty + 5, c("cream", 4))
        for y in range(ty + 6, lip_y - 1):
            px(img, x, y, c("cream", 3))
        if lip_y - 1 > ty + 5:
            px(img, x, lip_y - 1, c("cream", 4))

        # Curled outer chart flap lip and dark tuck shadow beneath it
        px(img, x, lip_y, c("cream", 5))
        tuck_col = c("straw", 0) if x >= 16 else c("cream", 0)
        px(img, x, lip_y + 1, tuck_col)

        for y in range(lip_y + 2, by):
            px(img, x, y, c("cream", 1))
        px(img, x, by, c("cream", 0))

    # Faint sea-chart rhumb lines & compass cross on cream top plane
    for rx, ry in [(5, 5), (10, 4), (11, 3), (11, 4), (11, 5), (15, 6), (19, 4)]:
        px(img, rx, ry, c("cream", 3))
    px(img, 11, 4, c("straw", 2))

    # Blue island shapes painted across the top plane (wrapping cylinder curvature)
    # West crescent lagoon island (x = 6..10, y = 2..6)
    west_island = [
        (7, 2, 4), (8, 2, 5),
        (6, 3, 3), (7, 3, 5), (8, 3, 4), (9, 3, 3),
        (6, 4, 2), (7, 4, 4), (9, 4, 4), (10, 4, 2),
        (6, 5, 2), (7, 5, 3), (8, 5, 2),
        (7, 6, 1),
    ]
    # Center archipelago (x = 11..15, y = 2..7)
    center_islands = [
        (13, 2, 4), (14, 2, 3),
        (12, 3, 4), (13, 3, 5), (14, 3, 4), (15, 3, 2),
        (12, 4, 2), (13, 4, 3), (14, 4, 2),
        (11, 6, 3), (12, 6, 2),
        (11, 7, 1),
    ]
    # East island group near spiral end (x = 16..19, y = 3..7)
    east_island = [
        (17, 3, 4),
        (16, 4, 3), (17, 4, 5), (18, 4, 4),
        (16, 5, 2), (17, 5, 3), (18, 5, 3), (19, 5, 2),
        (17, 6, 2), (18, 6, 1),
    ]
    # Chart ink peek near curled lip
    lip_markings = [(9, 8, 2), (10, 8, 1), (15, 9, 2)]

    for ix, iy, shade in west_island + center_islands + east_island + lip_markings:
        px(img, ix, iy, c("blue", shade))
    px(img, 8, 4, c("glass", 5))  # shallow lagoon accent

    # Near-end elliptical cross-section with a deep spiral (x = 20..29, y = 2..13)
    # 1. Fill interior cavity with deep dark spiral shadows first
    oval_rows = {
        2: (20, 26),
        3: (20, 28),
        4: (20, 28),
        5: (20, 29),
        6: (20, 29),
        7: (20, 29),
        8: (20, 29),
        9: (20, 29),
        10: (20, 28),
        11: (20, 28),
        12: (20, 27),
        13: (20, 26),
    }
    for y, (x1, x2) in oval_rows.items():
        for x in range(x1, x2 + 1):
            # Deepest core in center, warm sepia-dark toward outer spiral groove
            if 23 <= x <= 25 and 6 <= y <= 10:
                px(img, x, y, c("darkwood", 0))
            elif 22 <= x <= 26 and 5 <= y <= 11:
                px(img, x, y, c("wood", 0))
            else:
                px(img, x, y, c("straw", 0))

    # 2. Outer dark cream outline of the near-end oval
    spiral_outline = (
        [(x, 2) for x in range(20, 27)]
        + [(27, 3), (28, 3), (28, 4)]
        + [(29, y) for y in range(5, 10)]
        + [(28, 10), (28, 11), (27, 12)]
        + [(x, 13) for x in range(20, 27)]
    )
    for ox, oy in spiral_outline:
        px(img, ox, oy, c("cream", 0))

    # 3. Continuous multi-turn canvas spiral coil from outer curled flap (20, 10) to center (24, 7)
    spiral_coil = [
        # Outer flap connection & left lit rim
        (20, 10, 5), (20, 9, 5), (20, 8, 4), (20, 7, 4),
        (20, 6, 5), (20, 5, 5), (20, 4, 5), (20, 3, 6),
        (21, 3, 5), (21, 4, 5),
        # Outer top curve
        (22, 3, 5), (23, 3, 5), (24, 3, 5), (25, 3, 4), (26, 3, 4),
        # Outer right curve
        (27, 4, 4), (28, 5, 3), (28, 6, 3), (28, 7, 3),
        (28, 8, 2), (28, 9, 2), (27, 10, 2), (27, 11, 2),
        # Outer bottom & under-roll merge
        (26, 11, 2), (26, 12, 1), (25, 12, 2), (24, 12, 2),
        (23, 12, 2), (22, 12, 1), (21, 12, 1), (20, 12, 1),
        (22, 11, 2),
        # Second inner turn: left -> top -> right -> bottom -> center tip
        (22, 10, 3), (22, 9, 3), (22, 8, 4), (22, 7, 4), (22, 6, 4),
        (23, 5, 4), (24, 5, 4), (25, 5, 3),
        (26, 6, 3), (26, 7, 3), (26, 8, 2), (26, 9, 2),
        (25, 9, 2), (24, 9, 3), (24, 8, 3), (24, 7, 4),
    ]
    for sx, sy, shade in spiral_coil:
        px(img, sx, sy, c("cream", shade))

    # Deep tuck shadow right under the outer spiral flap at (20..21, 11)
    px(img, 20, 11, c("cream", 0))
    px(img, 21, 11, c("wood", 0))
    px(img, 21, 10, c("darkwood", 0))

    return img


def draw_bottle_bottom(img, x0, y0, w, h, skirt_h=2, bezel_h=2):
    cx = x0 + (w - 1) / 2.0
    cy = y0 + (h - 1) / 2.0
    rx = w / 2.0
    ry = h / 2.0

    inside = set()
    max_y_per_x = {}
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            d2 = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d2 <= 1.01:
                inside.add((x, y))
                if x not in max_y_per_x or y > max_y_per_x[x]:
                    max_y_per_x[x] = y

    # 1. Brass bezel collar & vertical thick green glass skirt underneath the top ellipse
    for x, my in max_y_per_x.items():
        is_edge = (x == min(max_y_per_x)) or (x == max(max_y_per_x))
        rel = (x - cx) / rx  # -1..1

        # Brass bezel rows
        for by in range(my + skirt_h + 1, my + skirt_h + bezel_h + 1):
            if is_edge or by == my + skirt_h + bezel_h:
                b_col = c("yellow", 0)
            elif rel < -0.4:
                b_col = c("yellow", 5)
            elif rel < 0.0:
                b_col = c("yellow", 4)
            elif rel < 0.45:
                b_col = c("yellow", 3)
            else:
                b_col = c("yellow", 1)
            px(img, x, by, b_col)

        # Vertical green glass bottle skirt rows
        for sy in range(my + 1, my + skirt_h + 1):
            if is_edge:
                g_col = c("green", 0)
            elif -0.55 <= rel <= -0.30:
                g_col = c("green", 5)
            elif rel < 0.0:
                g_col = c("green", 3)
            elif rel < 0.45:
                g_col = c("green", 2)
            else:
                g_col = c("green", 1)
            px(img, x, sy, g_col)

    # 2. Upturned bottle bottom top plane (thick outer rim, recessed punt ring, glowing center kick-up)
    for x, y in inside:
        is_outline = any(
            (nx, ny) not in inside for nx, ny in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        )
        if is_outline:
            px(img, x, y, c("green", 0))
            continue

        nx = (x - cx) / rx
        ny = (y - cy) / ry
        d2 = nx * nx + ny * ny

        if d2 <= 0.17:
            # Central raised punt kick-up boss lit warmly from below
            if nx <= 0.0 and ny <= 0.0:
                px(img, x, y, c("foliage", 6))
            elif nx + ny < 0.2:
                px(img, x, y, c("green", 4))
            else:
                px(img, x, y, c("foliage", 5))
        elif d2 <= 0.46:
            # Recessed circular punt groove
            if nx + ny < -0.15:
                px(img, x, y, c("green", 0))
            elif nx + ny < 0.25:
                px(img, x, y, c("green", 1))
            else:
                px(img, x, y, c("green", 2))
        else:
            # Thick beveled outer glass rim
            if nx < -0.1 and ny < -0.1:
                px(img, x, y, c("green", 5))
            elif nx + ny < 0.15:
                px(img, x, y, c("green", 4))
            elif nx + ny < 0.55:
                px(img, x, y, c("green", 3))
            else:
                px(img, x, y, c("green", 2))

    # Crisp glass specular catchlights on top-left bevel
    sx0 = int(round(cx - rx * 0.45))
    sy0 = int(round(cy - ry * 0.45))
    if (sx0, sy0) in inside:
        px(img, sx0, sy0, c("white", 6))
    if (sx0 + 1, sy0) in inside:
        px(img, sx0 + 1, sy0, c("glass", 6))
    if (sx0 - 1, sy0 + 1) in inside:
        px(img, sx0 - 1, sy0 + 1, c("glass", 6))


def build_bottle_bottom_skylamp():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Grounded contact shadows directly under the splayed feet (leaving center arch clear)
    hline(draw, 3, 8, 28, c("ink", 0))
    hline(draw, 4, 8, 29, c("pavement", 0))
    px(img, 3, 28, c("pavement", 0))

    hline(draw, 23, 28, 28, c("ink", 0))
    hline(draw, 23, 27, 29, c("pavement", 0))
    px(img, 28, 28, c("pavement", 0))

    # Rear secondary feet contact shadows
    hline(draw, 8, 10, 26, c("ink", 0))
    hline(draw, 8, 10, 27, c("pavement", 0))
    hline(draw, 21, 23, 26, c("ink", 0))
    hline(draw, 21, 23, 27, c("pavement", 0))

    # 2. Rear secondary splayed struts (tucked behind outer legs so center stays open)
    for ry in range(21, 26):
        px(img, 8, ry, c("yellow", 0))
        px(img, 9, ry, c("yellow", 2))
        px(img, 10, ry, c("yellow", 0))

        px(img, 21, ry, c("yellow", 0))
        px(img, 22, ry, c("yellow", 1))
        px(img, 23, ry, c("yellow", 0))
    hline(draw, 8, 10, 26, c("yellow", 0))
    hline(draw, 21, 23, 26, c("yellow", 0))

    # 3. Primary splayed brass legs (sweeping outward left and right)
    left_leg_rows = {
        19: [(8, 0), (9, 4), (10, 3), (11, 0)],
        20: [(7, 0), (8, 5), (9, 3), (10, 0)],
        21: [(6, 0), (7, 5), (8, 4), (9, 0)],
        22: [(6, 0), (7, 4), (8, 3), (9, 0)],
        23: [(5, 0), (6, 4), (7, 4), (8, 0)],
        24: [(5, 0), (6, 4), (7, 3), (8, 0)],
        25: [(4, 0), (5, 5), (6, 3), (7, 2), (8, 0)],
        26: [(3, 0), (4, 5), (5, 4), (6, 3), (7, 1), (8, 0)],
        27: [(3, 0), (4, 3), (5, 2), (6, 1), (7, 0)],
        28: [(4, 0), (5, 0), (6, 0)],
    }
    right_leg_rows = {
        19: [(20, 0), (21, 3), (22, 2), (23, 0)],
        20: [(21, 0), (22, 3), (23, 2), (24, 0)],
        21: [(22, 0), (23, 4), (24, 2), (25, 0)],
        22: [(22, 0), (23, 4), (24, 2), (25, 0)],
        23: [(23, 0), (24, 4), (25, 2), (26, 0)],
        24: [(23, 0), (24, 3), (25, 2), (26, 0)],
        25: [(23, 0), (24, 3), (25, 2), (26, 1), (27, 0)],
        26: [(23, 0), (24, 2), (25, 3), (26, 2), (27, 1), (28, 0)],
        27: [(24, 0), (25, 1), (26, 1), (27, 2), (28, 0)],
        28: [(25, 0), (26, 0), (27, 0)],
    }
    for y, cols in left_leg_rows.items():
        for x, shade in cols:
            px(img, x, y, c("yellow", shade))
    for y, cols in right_leg_rows.items():
        for x, shade in cols:
            px(img, x, y, c("yellow", shade))

    # Warm amber rim-light bounce on inner faces of splayed brass legs
    for ly in (21, 22, 23):
        px(img, 8 if ly < 23 else 7, ly, c("orange", 4))
        px(img, 23 if ly < 23 else 24, ly, c("orange", 4))

    # 4. Single glowing amber light suspended between the splayed feet (x = 12..19, y = 19..25)
    # Brass bulb socket at y = 19
    px(img, 14, 19, c("yellow", 0))
    px(img, 15, 19, c("yellow", 4))
    px(img, 16, 19, c("yellow", 2))
    px(img, 17, 19, c("yellow", 0))

    amber_rows = [
        (20, [(13, "orange", 1), (14, "orange", 4), (15, "yellow", 5), (16, "orange", 5), (17, "orange", 3), (18, "orange", 0)]),
        (21, [(12, "orange", 1), (13, "orange", 4), (14, "yellow", 5), (15, "cream", 6), (16, "yellow", 5), (17, "orange", 4), (18, "orange", 3), (19, "orange", 0)]),
        (22, [(12, "orange", 1), (13, "orange", 4), (14, "yellow", 5), (15, "cream", 6), (16, "yellow", 5), (17, "orange", 4), (18, "orange", 3), (19, "orange", 0)]),
        (23, [(12, "orange", 1), (13, "orange", 3), (14, "orange", 5), (15, "yellow", 5), (16, "orange", 4), (17, "orange", 3), (18, "orange", 2), (19, "orange", 0)]),
        (24, [(13, "orange", 1), (14, "orange", 3), (15, "orange", 4), (16, "orange", 4), (17, "orange", 2), (18, "orange", 0)]),
        (25, [(14, "orange", 0), (15, "orange", 2), (16, "orange", 1), (17, "orange", 0)]),
    ]
    for y, row in amber_rows:
        for x, ramp, shade in row:
            px(img, x, y, c(ramp, shade))

    # 5. Brass crown bridge & under-gallery waist connecting the three bezels
    for y in range(14, 19):
        for x in range(8, 24):
            if x in (8, 23) or y == 18:
                px(img, x, y, c("yellow", 0))
            elif x <= 12:
                px(img, x, y, c("yellow", 4))
            elif x <= 17:
                px(img, x, y, c("yellow", 3))
            else:
                px(img, x, y, c("yellow", 2))

    # Back brass bridge linking the two rear bottle bottoms
    for y in range(4, 9):
        for x in range(14, 18):
            px(img, x, y, c("yellow", 0) if x in (14, 17) or y == 4 else c("yellow", 3))

    # 6. Broad crown of three upturned green bottle bottoms (drawn back-to-front)
    draw_bottle_bottom(img, 3, 2, 13, 9, skirt_h=2, bezel_h=2)   # Back-left
    draw_bottle_bottom(img, 16, 2, 13, 9, skirt_h=2, bezel_h=2)  # Back-right
    draw_bottle_bottom(img, 9, 8, 14, 8, skirt_h=2, bezel_h=2)   # Front-center

    # Central brass trefoil finial clasp at the Y-junction of the three bottle bottoms
    finial = [
        (15, 6, 0), (16, 6, 0),
        (14, 7, 0), (15, 7, 5), (16, 7, 3), (17, 7, 0),
        (14, 8, 0), (15, 8, 4), (16, 8, 2), (17, 8, 0),
        (15, 9, 0), (16, 9, 0),
    ]
    for fx, fy, shade in finial:
        px(img, fx, fy, c("yellow", shade))

    # Small brass rivets on front crown collar
    px(img, 12, 18, c("yellow", 5))
    px(img, 19, 18, c("yellow", 4))
    px(img, 6, 13, c("yellow", 5))
    px(img, 25, 13, c("yellow", 3))

    return img


def build_pirate_hatbox_mirror():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Upright triangular black lid (y = 1..16, x = 3..28) with 2px 3D top/side thickness bevel
    hline(draw, 14, 17, 1, c("kuro", 0))
    px(img, 13, 2, c("kuro", 0))
    px(img, 14, 2, c("kuro", 5))
    px(img, 15, 2, c("kuro", 4))
    px(img, 16, 2, c("kuro", 3))
    px(img, 17, 2, c("kuro", 2))
    px(img, 18, 2, c("kuro", 0))

    lid_spans = {
        3: (12, 14, 17, 19),
        4: (11, 13, 18, 20),
        5: (10, 12, 19, 21),
        6: (9, 11, 20, 22),
        7: (8, 10, 21, 23),
        8: (7, 9, 22, 24),
        9: (6, 8, 23, 25),
        10: (5, 7, 24, 26),
        11: (4, 6, 25, 27),
        12: (4, 6, 25, 27),
        13: (3, 5, 26, 28),
        14: (3, 4, 27, 28),
        15: (3, 4, 27, 28),
    }

    for y, (ol, fl, fr, or_) in lid_spans.items():
        # Left lit 3D lid thickness plane
        px(img, ol, y, c("kuro", 0))
        for x in range(ol + 1, fl):
            px(img, x, y, c("kuro", 5) if y <= 8 else c("kuro", 4))

        # Interior black lid frame
        for x in range(fl, fr + 1):
            if x == fl:
                px(img, x, y, c("kuro", 2))
            elif x == fr:
                px(img, x, y, c("kuro", 2))
            else:
                px(img, x, y, c("kuro", 1))

        # Right shaded 3D lid thickness plane
        for x in range(fr + 1, or_):
            px(img, x, y, c("kuro", 2))
        px(img, or_, y, c("kuro", 0))

    # 2. Fitted triangular silver mirror inside the upright lid (y = 6..15)
    mirror_spans = {
        6: (14, 17),
        7: (13, 18),
        8: (12, 19),
        9: (11, 20),
        10: (10, 21),
        11: (9, 22),
        12: (8, 23),
        13: (8, 23),
        14: (7, 24),
        15: (7, 24),
    }
    for y, (ml, mr) in mirror_spans.items():
        if y == 6:
            hline(draw, ml, mr, y, c("steel", 1))
            continue
        if y == 15:
            for x in range(ml, mr + 1):
                px(img, x, y, c("steel", 4) if x <= 16 else c("steel", 3))
            continue

        # Recessed silver mirror bezel: dark shadow on top-left, bright catchlight on right
        px(img, ml, y, c("steel", 1))
        px(img, mr, y, c("steel", 4) if y >= 10 else c("steel", 3))

        # Reflective silver glass surface with diagonal gleams
        for x in range(ml + 1, mr):
            diag = x + y
            if diag == 25:
                col = c("white", 6) if y <= 11 else c("coolwhite", 5)
            elif diag in (24, 26):
                col = c("coolwhite", 4)
            elif diag == 29:
                col = c("coolwhite", 5)
            elif diag >= 33:
                col = c("coolwhite", 1)
            elif diag >= 30:
                col = c("coolwhite", 2)
            else:
                col = c("coolwhite", 3)
            px(img, x, y, col)

    # Hinge line at y = 16 with twin silver hinges
    hline(draw, 4, 27, 16, c("kuro", 1))
    px(img, 3, 16, c("kuro", 0))
    px(img, 28, 16, c("kuro", 0))
    for hx in (8, 21):
        px(img, hx, 15, c("steel", 2))
        px(img, hx + 1, 15, c("steel", 5))
        px(img, hx + 2, 15, c("steel", 3))
        px(img, hx, 16, c("steel", 1))
        px(img, hx + 1, 16, c("steel", 4))
        px(img, hx + 2, 16, c("steel", 2))

    # 3. Shallow front half resting on floor: foreshortened triangular tray + vertical box walls
    tray_spans = {
        17: (3, 28),
        18: (4, 27),
        19: (6, 25),
        20: (7, 24),
        21: (9, 22),
        22: (11, 20),
        23: (12, 19),
        24: (14, 17),
    }

    # Determine lowest outer rim y for each x column to drop 5px vertical box walls
    rim_y = {}
    for y, (lx, rx) in tray_spans.items():
        for x in range(lx, rx + 1):
            rim_y[x] = y

    # Contact shadow hugging the floor beneath the V-shaped front base
    for x, ry in rim_y.items():
        by = ry + 5
        sy = by + 1
        if 4 <= x <= 27:
            sh_col = c("pavement", 0) if x in (4, 5, 27) else c("ink", 0)
            px(img, x, sy, sh_col)
            if x >= 17 and sy + 1 < 31:
                px(img, x, sy + 1, c("pavement", 0))

    # Vertical black outer walls of the shallow front half (5px tall below rim_y)
    for x, ry in rim_y.items():
        for dy in range(1, 6):
            wy = ry + dy
            if x in (3, 28) or dy == 5:
                px(img, x, wy, c("kuro", 0))
            elif x <= 13:
                # Front-left wall lit by top-left light
                px(img, x, wy, c("kuro", 3) if dy <= 2 else c("kuro", 2))
            elif x >= 18:
                # Front-right wall shaded darker
                px(img, x, wy, c("kuro", 2) if dy <= 2 else c("kuro", 1))
            else:
                # Blunted front apex corner (x = 14..17)
                px(img, x, wy, c("kuro", 3) if x <= 15 else c("kuro", 1))

    # Foreshortened horizontal black rim of the open front tray
    for y, (lx, rx) in tray_spans.items():
        for x in range(lx, rx + 1):
            if x in (3, 28):
                px(img, x, y, c("kuro", 0))
            elif x == lx or x == lx + 1:
                px(img, x, y, c("kuro", 4))
            elif x == rx or x == rx - 1:
                px(img, x, y, c("kuro", 3) if y <= 20 else c("kuro", 2))
            else:
                px(img, x, y, c("kuro", 3) if x <= 15 else c("kuro", 2))

    # Crisp top-left highlight bevel along the front-left rim edge
    for x in range(4, 15):
        px(img, x, rim_y[x], c("kuro", 5) if x <= 10 else c("kuro", 4))
    for x in range(15, 27):
        px(img, x, rim_y[x], c("kuro", 3))

    # Silver lock clasp plate on the front vertical apex (x = 15..16, y = 25..27)
    px(img, 15, 25, c("steel", 5))
    px(img, 16, 25, c("steel", 4))
    px(img, 15, 26, c("steel", 3))
    px(img, 16, 26, c("steel", 0))  # keyhole
    px(img, 15, 27, c("steel", 4))
    px(img, 16, 27, c("steel", 2))

    # 4. Plush red velvet well inside the shallow front half (y = 17..23)
    velvet_spans = {
        17: (5, 26),
        18: (6, 25),
        19: (8, 23),
        20: (9, 22),
        21: (11, 20),
        22: (13, 18),
        23: (14, 17),
    }
    for y, (vl, vr) in velvet_spans.items():
        for x in range(vl, vr + 1):
            if y == 17:
                # Deep recessed shadow right under back hinge lip
                px(img, x, y, c("red", 0) if x <= 20 else c("red", 1))
            elif y == 18:
                if x <= 11:
                    px(img, x, y, c("maple", 1))
                elif x <= 18:
                    px(img, x, y, c("red", 1))
                else:
                    px(img, x, y, c("red", 2))
            elif y == 23:
                # Upward-facing front inner velvet cushion roll
                px(img, x, y, c("red", 4) if x == 16 else c("red", 3))
            else:
                # Concave well lighting: shaded on inner left wall, plush crimson sheen on inner right wall
                if x == vl:
                    px(img, x, y, c("red", 0) if y <= 19 else c("red", 1))
                elif x == vr:
                    px(img, x, y, c("red", 2))
                elif x >= vr - 2:
                    px(img, x, y, c("red", 4))
                elif x >= (vl + vr) // 2:
                    px(img, x, y, c("red", 3))
                elif x <= vl + 2:
                    px(img, x, y, c("red", 1))
                else:
                    px(img, x, y, c("red", 2))

    # Molded tricorne hat depression contour inside the red velvet well
    for tx, ty in [(11, 19), (12, 18), (13, 18), (14, 18), (15, 18), (16, 18), (12, 20), (14, 21)]:
        px(img, tx, ty, c("maple", 0))
    for tx, ty in [(15, 20), (16, 20), (16, 21)]:
        px(img, tx, ty, c("red", 3))
    px(img, 17, 20, c("red", 4))

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pirate-sea-chart-bolster", (32, 16), build_sea_chart_bolster()),
        ("fa-bottle-bottom-skylamp", (32, 32), build_bottle_bottom_skylamp()),
        ("fa-pirate-hatbox-mirror", (32, 32), build_pirate_hatbox_mirror()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()