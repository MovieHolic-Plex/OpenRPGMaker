import math
import os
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
VALID_RGBS = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def col(ramp, idx):
    r = RAMPS[ramp]
    idx = max(0, min(len(r) - 1, idx))
    return r[idx]


def px(img, x, y, c):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), c)


def hline(img, x1, x2, y, c):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, c)


def vline(img, x, y1, y2, c):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, c)


def rect(img, x1, y1, x2, y2, c):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        hline(img, x1, x2, y, c)


def fill_ellipse(img, cx, cy, rx, ry, c):
    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, c)


def validate_sprite(img, expected_size):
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
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Off-palette color {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-potion-cooling-wheelbarrow (48x32)
# ---------------------------------------------------------------------------
def draw_potion_cooling_wheelbarrow():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Opaque soft contact shadow under wheel, tray, and two feet
    fill_ellipse(img, 7.0, 27.5, 5.2, 2.0, col("pavement", 1))
    fill_ellipse(img, 7.0, 27.5, 3.6, 1.3, col("pavement", 0))
    fill_ellipse(img, 26.5, 27.2, 14.5, 2.8, col("pavement", 1))
    fill_ellipse(img, 26.5, 27.2, 11.5, 2.0, col("pavement", 0))
    rect(img, 5, 27, 8, 28, col("asphalt", 0))
    rect(img, 27, 28, 32, 29, col("asphalt", 0))
    rect(img, 35, 26, 39, 27, col("asphalt", 0))

    # 2. Rear wooden handle, rear wheel fork, and rear foot (behind tray/wheel)
    # Rear handle (top-right, angled in 3/4 view)
    draw.polygon([(36, 10), (44, 8), (45, 9), (45, 11), (36, 13)], fill=col("wood", 0))
    hline(img, 37, 41, 10, col("wood", 4))
    hline(img, 41, 44, 9, col("wood", 5))
    hline(img, 37, 41, 11, col("wood", 2))
    hline(img, 41, 44, 10, col("wood", 3))

    # Rear wheel bracket arm (behind wheel top)
    rect(img, 7, 13, 13, 15, col("wood", 0))
    hline(img, 8, 12, 14, col("wood", 3))

    # Rear foot (offset up-right for 3/4 perspective depth)
    draw.polygon([(32, 19), (38, 19), (38, 25), (39, 25), (39, 26), (34, 26), (34, 25), (32, 20)], fill=col("wood", 0))
    vline(img, 36, 20, 24, col("wood", 3))
    vline(img, 37, 20, 24, col("wood", 2))
    px(img, 33, 20, col("wood", 2))
    px(img, 34, 21, col("wood", 2))
    px(img, 35, 22, col("wood", 3))
    px(img, 35, 23, col("wood", 2))
    px(img, 35, 24, col("wood", 2))
    hline(img, 35, 38, 25, col("wood", 3))

    # 3. One broad wheel (3/4 cylinder: thick steel tread + wooden spoke face)
    # Back/top tread volume of broad wheel
    for y in range(12, 27):
        for x in range(2, 13):
            # Union of shifted ellipses to form a 3.5px-broad 3/4 cylinder wheel
            in_back = ((x - 7.8) / 4.2) ** 2 + ((y - 18.8) / 5.8) ** 2 <= 1.0
            in_mid = ((x - 6.9) / 4.2) ** 2 + ((y - 19.7) / 5.8) ** 2 <= 1.0
            in_front = ((x - 6.0) / 4.2) ** 2 + ((y - 20.6) / 5.8) ** 2 <= 1.0
            if in_back or in_mid or in_front:
                px(img, x, y, col("steel", 0))

    # Shade broad steel tire tread (top-right extruded band)
    for y in range(13, 26):
        for x in range(3, 12):
            if img.getpixel((x, y))[3] == 0:
                continue
            # Check if interior to wheel silhouette
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if img.getpixel((x + dx, y + dy))[3] == 0:
                    is_edge = True
                    break
            if not is_edge:
                if y <= 16:
                    # Lit top plane of the broad wheel tread
                    shade = 5 if (x + y) % 2 == 0 else 4
                    px(img, x, y, col("steel", shade))
                elif y <= 20:
                    shade = 4 if y % 2 == 0 else 3
                    px(img, x, y, col("steel", shade))
                else:
                    px(img, x, y, col("steel", 2))

    # Front circular face of the broad wheel (iron tire ring + wooden spokes + hub)
    for y in range(15, 27):
        for x in range(2, 11):
            d2 = ((x - 6.0) / 4.1) ** 2 + ((y - 20.6) / 5.6) ** 2
            if d2 <= 1.0:
                if d2 >= 0.72:
                    # Front outer steel rim outline / bevel
                    if x <= 3 or y >= 25:
                        px(img, x, y, col("steel", 0))
                    elif y <= 18 and x <= 7:
                        px(img, x, y, col("steel", 4))
                    else:
                        px(img, x, y, col("steel", 2))
                elif d2 >= 0.50:
                    # Steel tire front face
                    px(img, x, y, col("steel", 3 if (x + y < 26) else 1))
                else:
                    # Wooden wheel core & spokes
                    if (x == 6 or y == 21):
                        px(img, x, y, col("wood", 4 if (x <= 6 and y <= 21) else 3))
                    else:
                        px(img, x, y, col("wood", 1))

    # Wheel center iron hub
    rect(img, 5, 20, 7, 22, col("steel", 1))
    px(img, 5, 20, col("steel", 5))
    px(img, 6, 20, col("steel", 4))
    px(img, 5, 21, col("steel", 4))
    px(img, 6, 21, col("steel", 3))

    # Front wooden undercarriage rail, front axle fork, front handle, and front foot
    # Undercarriage shaft connecting front wheel hub to right front handle
    rect(img, 6, 20, 14, 22, col("wood", 0))
    hline(img, 7, 13, 20, col("wood", 5))
    hline(img, 7, 13, 21, col("wood", 3))
    px(img, 6, 20, col("steel", 5))
    px(img, 6, 21, col("steel", 3))

    # Front foot (planted lower-left of rear foot for clear 2-feet read)
    draw.polygon([(24, 21), (31, 21), (31, 28), (32, 28), (32, 29), (27, 29), (27, 28), (24, 22)], fill=col("wood", 0))
    vline(img, 29, 22, 27, col("wood", 4))
    vline(img, 30, 22, 27, col("wood", 2))
    px(img, 25, 22, col("wood", 4))
    px(img, 26, 23, col("wood", 4))
    px(img, 26, 24, col("wood", 3))
    px(img, 27, 25, col("wood", 4))
    px(img, 27, 26, col("wood", 3))
    px(img, 28, 27, col("wood", 3))
    hline(img, 28, 31, 28, col("wood", 4))
    px(img, 31, 28, col("wood", 2))

    # Front wooden handle (extending right)
    draw.polygon([(35, 17), (45, 15), (46, 16), (46, 18), (35, 21)], fill=col("wood", 0))
    hline(img, 36, 40, 18, col("wood", 5))
    hline(img, 40, 45, 16, col("wood", 6))
    hline(img, 40, 45, 17, col("wood", 4))
    hline(img, 36, 40, 19, col("wood", 3))
    hline(img, 36, 39, 20, col("wood", 2))
    px(img, 45, 17, col("wood", 3))

    # 4. Shallow copper wheelbarrow basin (back rim & interior floor first)
    tray_spans = {
        7: (14, 36),
        8: (12, 38),
        9: (11, 39),
        10: (10, 39),
        11: (10, 39),
        12: (10, 39),
        13: (10, 39),
        14: (10, 39),
        15: (11, 38),
        16: (11, 38),
        17: (12, 37),
    }
    for y, (x1, x2) in tray_spans.items():
        hline(img, x1, x2, y, col("orange", 0))

    # Rolled back & side copper rim + shaded interior walls + slushy basin floor
    hline(img, 14, 25, 8, col("orange", 5))
    hline(img, 26, 37, 8, col("orange", 4))
    for y in range(9, 15):
        x1, x2 = tray_spans[y]
        # Left curved nose rim highlight
        px(img, x1 + 1, y, col("orange", 5 if y <= 12 else 4))
        # Right tailboard rim
        px(img, x2 - 1, y, col("orange", 3))
        # Interior copper wall & cold meltwater bed
        for x in range(x1 + 2, x2 - 1):
            if y == 9:
                px(img, x, y, col("orange", 1 if x < 26 else 2))
            elif y <= 11:
                px(img, x, y, col("orange", 1 if x < 22 else (3 if x > 31 else 2)))
            else:
                # Cold icy slush at bottom of copper basin
                px(img, x, y, col("glass", 2 if (x + y) % 2 == 0 else 1))

    # 5. Two square blocks of ice + wedged purple flask inside the basin
    def draw_ice_cube(x0, y0, is_left):
        # 9px wide (x0..x0+8), top plane y0..y0+4, front face y0+5..y0+10
        rect(img, x0, y0, x0 + 8, y0 + 10, col("glass", 0))
        # Top square plane (y0+1 .. y0+3) + bright front-top bevel (y0+4)
        for ty in range(y0 + 1, y0 + 4):
            for tx in range(x0 + 1, x0 + 8):
                if tx <= x0 + 3 and ty <= y0 + 2:
                    px(img, tx, ty, col("coolwhite", 5))
                elif (tx + ty) % 3 == 0:
                    px(img, tx, ty, col("coolwhite", 4))
                else:
                    px(img, tx, ty, col("glass", 6))
        # Crisp specular bevel separating top plane and front face
        hline(img, x0 + 1, x0 + 6, y0 + 4, col("coolwhite", 5))
        px(img, x0 + 7, y0 + 4, col("glass", 6))

        # Front square face (y0+5 .. y0+10)
        for fy in range(y0 + 5, y0 + 11):
            for fx in range(x0 + 1, x0 + 8):
                # Base translucent blue-cyan gradient from top-left to bottom-right
                val = (fx - x0) + (fy - (y0 + 5))
                if val <= 3:
                    c = col("glass", 5)
                elif val <= 6:
                    c = col("glass", 4)
                elif val <= 9:
                    c = col("glass", 3)
                else:
                    c = col("glass", 2)
                px(img, fx, fy, c)

        # Internal diagonal refraction gleam & vertical edge highlight
        vline(img, x0 + 1, y0 + 5, y0 + 8, col("glass", 6))
        px(img, x0 + 3, y0 + 6, col("coolwhite", 5))
        px(img, x0 + 4, y0 + 7, col("glass", 6))
        px(img, x0 + 5, y0 + 8, col("glass", 5))
        if not is_left:
            # Shaded right inner bevel
            vline(img, x0 + 7, y0 + 5, y0 + 10, col("glass", 2))

    # Left square ice block (x=13..21, y=5..15) & Right square ice block (x=27..35, y=5..15)
    draw_ice_cube(13, 5, True)
    draw_ice_cube(27, 5, False)

    # Purple potion flask wedged snugly between the two square ice blocks (center x=24)
    # Cork stopper (y=1..2, x=22..26)
    rect(img, 22, 1, 26, 3, col("cedar", 0))
    px(img, 23, 1, col("cedar", 5))
    px(img, 24, 1, col("cedar", 5))
    px(img, 25, 1, col("cedar", 4))
    px(img, 23, 2, col("cedar", 4))
    px(img, 24, 2, col("cedar", 3))
    px(img, 25, 2, col("cedar", 2))

    # Flared glass flask lip (y=3..4, x=21..27)
    hline(img, 21, 27, 3, col("ink", 0))
    hline(img, 21, 27, 4, col("ink", 0))
    px(img, 22, 3, col("coolwhite", 5))
    px(img, 23, 3, col("pink", 5))
    px(img, 24, 3, col("pink", 4))
    px(img, 25, 3, col("pink", 3))
    px(img, 26, 3, col("ink", 2))
    px(img, 22, 4, col("pink", 4))
    px(img, 23, 4, col("ink", 2))
    px(img, 24, 4, col("ink", 2))
    px(img, 25, 4, col("ink", 1))

    # Flask narrow neck (y=5..6, x=22..26)
    rect(img, 22, 5, 26, 6, col("ink", 0))
    vline(img, 23, 5, 6, col("pink", 4))
    vline(img, 24, 5, 6, col("ink", 2))
    vline(img, 25, 5, 6, col("ink", 1))

    # Bulbous round purple potion body (x=20..28, y=7..15)
    bulb_rows = {
        7: (21, 27),
        8: (20, 28),
        9: (20, 28),
        10: (20, 28),
        11: (20, 28),
        12: (20, 28),
        13: (20, 28),
        14: (21, 27),
        15: (22, 26),
    }
    for y, (bx1, bx2) in bulb_rows.items():
        hline(img, bx1, bx2, y, col("ink", 0))
        for x in range(bx1 + 1, bx2):
            if y == 7:
                # Upper glass dome above potion meniscus
                px(img, x, y, col("pink", 4) if x <= 23 else col("ink", 2))
            elif y == 8:
                # 3/4 top surface meniscus of glowing purple potion
                px(img, x, y, col("pink", 3) if x <= 25 else col("pink", 2))
            else:
                # Rich purple potion volume shaded top-left to bottom-right
                d = (x - 21) + (y - 9)
                if d <= 2:
                    px(img, x, y, col("pink", 3))
                elif d <= 5:
                    px(img, x, y, col("pink", 2))
                elif d <= 7:
                    px(img, x, y, col("pink", 1))
                elif d <= 9:
                    px(img, x, y, col("rooftile", 1))
                else:
                    px(img, x, y, col("ink", 1))

    # Specular glass highlight & bottom purple bounce light on flask
    px(img, 21, 9, col("coolwhite", 5))
    px(img, 21, 10, col("pink", 5))
    px(img, 22, 9, col("pink", 5))
    px(img, 25, 13, col("pink", 2))

    # Tiny frost/ice contact crystals wedging the flask tightly between both ice blocks
    px(img, 21, 13, col("glass", 6))
    px(img, 21, 14, col("glass", 4))
    px(img, 27, 13, col("glass", 5))
    px(img, 27, 14, col("glass", 3))

    # 6. Front rolled copper lip & shallow sloped copper front wall (overlapping cargo base)
    front_wall = {
        15: (11, 38),
        16: (11, 38),
        17: (12, 37),
        18: (12, 37),
        19: (13, 36),
        20: (14, 35),
        21: (15, 34),
    }
    for y, (x1, x2) in front_wall.items():
        hline(img, x1, x2, y, col("orange", 0))

    # Front rolled copper rim at y=15..16
    for x in range(12, 38):
        if x <= 22:
            px(img, x, 15, col("orange", 5))
            px(img, x, 16, col("orange", 4))
        elif x <= 31:
            px(img, x, 15, col("orange", 4))
            px(img, x, 16, col("orange", 3))
        else:
            px(img, x, 15, col("orange", 3))
            px(img, x, 16, col("orange", 2))

    # Underside crease of rolled lip at y=17
    for x in range(13, 37):
        px(img, x, 17, col("orange", 2 if x <= 25 else 1))

    # Shallow sloped front copper tray body (y=18..20)
    for y in range(18, 21):
        x1, x2 = front_wall[y]
        for x in range(x1 + 1, x2):
            if x <= 18:
                c = col("orange", 4 if y == 18 else 3)
            elif x <= 28:
                c = col("orange", 3 if y <= 19 else 2)
            else:
                c = col("orange", 2 if y == 18 else 1)
            px(img, x, y, c)

    # Copper rivets & cold sheen accents on shallow front wall
    for rx in (16, 22, 28, 33):
        px(img, rx, 18, col("orange", 5 if rx <= 22 else 4))
        px(img, rx, 19, col("orange", 1))

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-apothecary-twist-packets (32x16)
# ---------------------------------------------------------------------------
def build_packet_layer(cx, cy, angle_deg, len_left, len_right, band_half):
    w, h = 32, 16
    rad = math.radians(angle_deg)
    ux, uy = math.cos(rad), math.sin(rad)
    # Screen-upward normal (ny < 0 because ux > 0)
    nx, ny = uy, -ux

    mask = {}
    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = y - cy
            d = dx * ux + dy * uy
            v = dx * nx + dy * ny  # v < 0 is top plane, v > 0 is front/bottom face

            # Asymmetric lengths allowed for clean composition
            if d < 0:
                ad = -d
                max_len = len_left
            else:
                ad = d
                max_len = len_right

            body_end = 4.9
            pinch_pos = 5.9
            if ad <= body_end:
                # Fat bulging cream paper middle
                t = ad / body_end
                r = 3.85 - 2.15 * (t ** 2.1)
                zone = "band" if ad <= band_half else "body"
            elif ad <= pinch_pos:
                # Tight twisted neck pinch
                t = (ad - body_end) / (pinch_pos - body_end)
                r = 1.70 - 0.35 * math.sin(math.pi * t)
                zone = "pinch"
            else:
                # Flared pleated twist tail fan
                fan_len = max_len - pinch_pos
                ft = (ad - pinch_pos) / max(0.1, fan_len)
                r = 1.45 + 1.85 * min(1.2, ft)
                # Scalloped 3-pleat ruffled end cutoff
                pleat_ext = 0.75 * math.cos(v * 2.1)
                if ad > max_len + pleat_ext * 0.45:
                    continue
                zone = "flare"

            # Slight 3/4 vertical fullness (bottom belly hangs +0.25px fuller)
            r_top = r * 0.96
            r_bot = r * 1.04
            inside = (-r_top <= v <= r_bot)
            if inside:
                mask[(x, y)] = (d, v, r, zone)

    pixels = {}
    for (x, y), (d, v, r, zone) in mask.items():
        is_outline = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in mask:
                is_outline = True
                break

        if is_outline:
            # Rule 2: outline each material with darkest shade of its own ramp
            if zone == "band":
                pixels[(x, y)] = ("green", col("green", 0))
            else:
                pixels[(x, y)] = ("cream", col("cream", 0))
            continue

        # Normalized cross-section position (-1 = top edge, +1 = bottom edge)
        vn = v / max(0.5, r)

        if zone == "band":
            # Wide green apothecary paper band wrapped around bulging middle
            near_band_border = abs(d) > (band_half - 0.65)
            if vn < -0.35:
                shade = 5 if (d < 0.4 and not near_band_border) else 4
            elif vn < 0.15:
                shade = 3 if near_band_border else 4
            elif vn < 0.58:
                shade = 2 if near_band_border else 3
            else:
                shade = 1
            pixels[(x, y)] = ("green", col("green", shade))

        elif zone == "body":
            # Fat cream paper bulging middle: clear top plane + shaded front/bottom roll
            if vn < -0.38:
                shade = 6 if d < 1.5 else 5
            elif vn < 0.12:
                shade = 5
            elif vn < 0.50:
                shade = 4
            elif vn < 0.80:
                shade = 3
            else:
                shade = 2
            pixels[(x, y)] = ("cream", col("cream", shade))

        elif zone == "pinch":
            # Twisted paper crease at pinch
            shade = 2 if vn > -0.1 else 4
            if abs(vn) < 0.35:
                shade = 1
            pixels[(x, y)] = ("cream", col("cream", shade))

        else:
            # Flared twisted fan with radiating bright pleats & dark fold valleys
            pleat_wave = math.sin(v * 2.2)
            if pleat_wave > 0.35 and vn < 0.45:
                shade = 6 if vn < -0.15 else 5
            elif pleat_wave < -0.35:
                shade = 2 if vn < 0.3 else 1
            else:
                shade = 4 if vn < 0.1 else 3
            pixels[(x, y)] = ("cream", col("cream", shade))

    return pixels


def draw_apothecary_twist_packets():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Lower packet (SW -> NE) and upper crosswise packet (NW -> SE)
    pkt_bottom = build_packet_layer(
        cx=11.5, cy=8.7, angle_deg=-24.0, len_left=10.3, len_right=13.5, band_half=2.25
    )
    pkt_top = build_packet_layer(
        cx=19.8, cy=7.8, angle_deg=23.5, len_left=12.0, len_right=10.6, band_half=2.25
    )

    # 1. Ground contact shadow under both packets (opaque dark ramp shades)
    all_pkt_coords = set(pkt_bottom.keys()) | set(pkt_top.keys())
    for (x, y) in all_pkt_coords:
        for sy, s_idx in ((y + 2, 1), (y + 1, 0)):
            if 0 <= x < 32 and 0 <= sy < 16 and (x, sy) not in all_pkt_coords:
                cur = img.getpixel((x, sy))
                if cur[3] == 0 or s_idx == 0:
                    px(img, x, sy, col("pavement", s_idx))

    # 2. Composite bottom packet
    for (x, y), (_mat, rgba) in pkt_bottom.items():
        px(img, x, y, rgba)

    # 3. Cast drop shadow of upper crosswise packet onto lower packet
    for (x, y) in pkt_top:
        for sx, sy in ((x - 1, y + 1), (x, y + 1), (x + 1, y + 1)):
            if (sx, sy) in pkt_bottom and (sx, sy) not in pkt_top:
                b_mat, b_col = pkt_bottom[(sx, sy)]
                if b_col != col(b_mat, 0):
                    px(img, sx, sy, col("green" if b_mat == "green" else "cream", 1))

    # 4. Composite upper crosswise packet on top
    for (x, y), (_mat, rgba) in pkt_top.items():
        px(img, x, y, rgba)

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-basil-pot (32x32)
# ---------------------------------------------------------------------------
def draw_basil_leaf_pair_leaf(img, sx, sy, tx, ty, arch, hw_top, hw_bot, tier_boost):
    is_left = tx < sx
    span = max(1.0, abs(tx - sx))
    x_start = int(math.floor(min(sx, tx)))
    x_end = int(math.ceil(max(sx, tx)))

    mask = {}
    for x in range(x_start, x_end + 1):
        u = min(1.0, max(0.0, abs(x - sx) / span))
        ym = sy + (ty - sy) * (u ** 1.15) - arch * math.sin(math.pi * u)
        # Broad ovate sweet-basil leaf swell profile
        profile = math.sin(math.pi * (u ** 0.70))
        top_edge = ym - hw_top * profile
        bot_edge = ym + hw_bot * profile
        for y in range(int(math.floor(top_edge)), int(math.ceil(bot_edge)) + 1):
            if top_edge <= y <= bot_edge:
                mask[(x, y)] = (u, y - ym, max(0.6, hw_top * profile), max(0.6, hw_bot * profile))

    # Ensure crisp pointed leaf tip
    tip_pt = (int(round(tx)), int(round(ty)))
    mask[tip_pt] = (1.0, 0.0, 1.0, 1.0)

    # First cast a 1px dark foliage shadow onto underlying leaf tiers
    for (x, y) in mask:
        if 0 <= x < 32 and 0 <= y + 1 < 32 and (x, y + 1) not in mask:
            under = img.getpixel((x, y + 1))
            if under in RAMPS["foliage"] and under != col("foliage", 0):
                px(img, x, y + 1, col("foliage", 1))

    # Render leaf with material outline, recessed midrib, and convex cupped lobes
    for (x, y), (u, dy, ht, hb) in mask.items():
        is_outline = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in mask:
                is_outline = True
                break

        if is_outline:
            px(img, x, y, col("foliage", 0))
            continue

        # Central basil midrib crease
        if abs(dy) <= 0.48 and 0.14 <= u <= 0.82:
            shade = 3 + (1 if (tier_boost >= 1 and is_left) else 0)
            px(img, x, y, col("foliage", min(5, shade)))
            continue

        if dy < 0:
            # Upper convex lobe facing top-left sky light
            yn = -dy / ht
            base = 4 + tier_boost + (0 if not is_left else 1)
            if 0.22 <= u <= 0.62 and 0.25 <= yn <= 0.80:
                shade = min(6, base)
            else:
                shade = min(5, base - 1)
        else:
            # Lower forward-cupped lobe rolling down into shadow
            yn = dy / hb
            if yn < 0.45:
                shade = 3 + tier_boost + (1 if is_left else 0)
            elif yn < 0.78:
                shade = 2 + tier_boost
            else:
                shade = 1 + max(0, tier_boost - 1)

        px(img, x, y, col("foliage", max(1, min(6, shade))))


def draw_basil_pot():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Opaque soft ground contact shadow
    fill_ellipse(img, 15.5, 28.6, 9.2, 2.0, col("pavement", 1))
    fill_ellipse(img, 15.5, 28.6, 7.2, 1.4, col("pavement", 0))
    hline(img, 11, 20, 29, col("asphalt", 0))

    # 2. Squat terracotta pot: protruding orange foot, squat belly, and thick front lip
    # Orange foot (y=26..29, x=9..22) visible clearly in front
    foot_rows = {
        26: (9, 22),
        27: (9, 22),
        28: (9, 22),
        29: (11, 20),
    }
    for y, (x1, x2) in foot_rows.items():
        hline(img, x1, x2, y, col("orange", 0))

    # Dark recessed groove at y=26 separating pot belly from stepped orange foot
    for x in range(10, 22):
        px(img, x, 26, col("orange", 1 if x <= 18 else 0))

    # Bright warm terracotta orange foot face at y=27..28
    for x in range(10, 22):
        if x <= 13:
            c27, c28 = col("orange", 5 if x == 11 else 4), col("orange", 4)
        elif x <= 17:
            c27, c28 = col("orange", 3), col("orange", 3)
        else:
            c27, c28 = col("orange", 2), col("orange", 1)
        px(img, x, 27, c27)
        if 11 <= x <= 20:
            px(img, x, 28, c28)

    # Squat terracotta pot belly (y=20..25, x=7..24)
    belly_rows = {
        20: (7, 24),
        21: (7, 24),
        22: (7, 24),
        23: (7, 24),
        24: (8, 23),
        25: (9, 22),
    }
    for y, (x1, x2) in belly_rows.items():
        hline(img, x1, x2, y, col("orange", 0))
        for x in range(x1 + 1, x2):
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
            px(img, x, y, col("orange", shade))
    # Specular terracotta glaze highlight on left belly
    px(img, 10, 22, col("orange", 5))
    px(img, 10, 23, col("orange", 5))

    # Thick terracotta lip & dark potting soil opening in 3/4 view (y=14..21, x=5..26)
    fill_ellipse(img, 15.5, 17.5, 10.2, 3.6, col("orange", 0))
    fill_ellipse(img, 15.5, 16.8, 10.2, 3.4, col("orange", 0))

    # Shade top bevel & thick vertical front face of the lip
    for y in range(14, 22):
        for x in range(5, 27):
            d_top = ((x - 15.5) / 9.3) ** 2 + ((y - 16.6) / 2.6) ** 2
            d_front = ((x - 15.5) / 9.3) ** 2 + ((y - 17.8) / 2.8) ** 2
            d_soil = ((x - 15.5) / 7.4) ** 2 + ((y - 16.3) / 1.7) ** 2

            if d_soil <= 1.0:
                # Rich dark potting soil inside rim
                px(img, x, y, col("soil", 2 if (x + y) % 3 == 0 else (1 if x < 17 else 0)))
            elif d_top <= 1.0:
                # Lit top plane of the thick terracotta lip
                if x <= 13:
                    px(img, x, y, col("orange", 5))
                elif x <= 19:
                    px(img, x, y, col("orange", 4))
                else:
                    px(img, x, y, col("orange", 3))
            elif d_front <= 1.0 and y >= 17:
                # Thick vertical front face of the lip
                if x <= 11:
                    px(img, x, y, col("orange", 4))
                elif x <= 17:
                    px(img, x, y, col("orange", 3))
                elif x <= 21:
                    px(img, x, y, col("orange", 2))
                else:
                    px(img, x, y, col("orange", 1))

    # Crisp shadow cast by thick lip onto upper pot belly
    for x in range(8, 24):
        lip_bot = 21 if 11 <= x <= 20 else 20
        px(img, x, lip_bot, col("orange", 1 if x <= 18 else 0))

    # 3. Back foliage mass & central basil stem rooted in the soil (behind front lip)
    fill_ellipse(img, 15.5, 11.5, 6.8, 4.2, col("foliage", 0))
    fill_ellipse(img, 15.5, 11.5, 5.8, 3.3, col("foliage", 1))
    fill_ellipse(img, 14.5, 10.8, 4.0, 2.2, col("foliage", 2))
    # Woody-green central stem rising out of the soil at y=14..16
    rect(img, 14, 14, 17, 16, col("foliage", 0))
    vline(img, 15, 13, 16, col("foliage", 3))
    vline(img, 16, 13, 16, col("foliage", 2))

    # 4. Three tiers of broad paired basil leaves (bottom to top)
    # Tier 1 (Bottom broadest pair: drapes over side corners, leaves front thick lip clear)
    draw_basil_leaf_pair_leaf(img, sx=14.5, sy=14.0, tx=1.0, ty=16.0, arch=1.7, hw_top=3.1, hw_bot=2.8, tier_boost=0)
    draw_basil_leaf_pair_leaf(img, sx=16.5, sy=14.0, tx=30.0, ty=16.0, arch=1.7, hw_top=3.1, hw_bot=2.8, tier_boost=0)

    # Stem node connecting Tier 1 to Tier 2
    rect(img, 14, 9, 17, 13, col("foliage", 0))
    vline(img, 15, 9, 13, col("foliage", 4))
    vline(img, 16, 9, 13, col("foliage", 2))

    # Tier 2 (Middle broad paired basil leaves)
    draw_basil_leaf_pair_leaf(img, sx=14.8, sy=9.6, tx=3.0, ty=11.0, arch=1.6, hw_top=3.3, hw_bot=3.1, tier_boost=1)
    draw_basil_leaf_pair_leaf(img, sx=16.2, sy=9.6, tx=28.0, ty=11.0, arch=1.6, hw_top=3.3, hw_bot=3.1, tier_boost=1)

    # Stem node connecting Tier 2 to Tier 3
    rect(img, 14, 5, 17, 8, col("foliage", 0))
    vline(img, 15, 5, 8, col("foliage", 4))
    vline(img, 16, 5, 8, col("foliage", 3))

    # Tier 3 (Top crown broad paired basil leaves)
    draw_basil_leaf_pair_leaf(img, sx=15.0, sy=5.2, tx=6.0, ty=5.0, arch=1.4, hw_top=3.1, hw_bot=2.9, tier_boost=1)
    draw_basil_leaf_pair_leaf(img, sx=16.0, sy=5.2, tx=25.0, ty=5.0, arch=1.4, hw_top=3.1, hw_bot=2.9, tier_boost=1)

    # Tiny central apical basil shoot bud crowning Tier 3
    rect(img, 14, 2, 17, 5, col("foliage", 0))
    px(img, 15, 3, col("foliage", 6))
    px(img, 16, 3, col("foliage", 5))
    px(img, 15, 4, col("foliage", 5))
    px(img, 16, 4, col("foliage", 4))

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-potion-cooling-wheelbarrow", (48, 32), draw_potion_cooling_wheelbarrow()),
        ("fa-apothecary-twist-packets", (32, 16), draw_apothecary_twist_packets()),
        ("fa-basil-pot", (32, 32), draw_basil_pot()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()