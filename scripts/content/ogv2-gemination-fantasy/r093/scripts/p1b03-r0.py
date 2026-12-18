import math
import os
import random
import sys
from PIL import Image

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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}


def col(ramp, idx):
    return RAMPS[ramp][idx]


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            put(img, x, y, color)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_mole_bookend_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(101)

    # 1. Soft opaque contact shadow under granite plinth
    hline(img, 3, 28, 29, col("ink", 0))
    hline(img, 5, 26, 30, col("asphalt", 0))
    put(img, 2, 28, col("ink", 0))
    put(img, 29, 28, col("ink", 0))

    # 2. Rectangular granite plinth (3/4 top-down: top plane y=19..24, front face y=25..28)
    # Top plane fill
    rect(img, 3, 20, 28, 24, col("pavement", 4))
    hline(img, 3, 27, 20, col("pavement", 5))
    vline(img, 3, 20, 24, col("pavement", 5))
    put(img, 3, 20, col("pavement", 6))
    put(img, 4, 20, col("pavement", 6))
    hline(img, 3, 21, 24, col("pavement", 5))
    hline(img, 22, 28, 24, col("pavement", 3))

    # Granite speckles on plinth top
    for _ in range(22):
        sx = rng.randint(4, 27)
        sy = rng.randint(20, 23)
        put(img, sx, sy, col("pavement", 3 if (sx + sy) % 2 == 0 else 5))

    # Cast shadows on plinth top under book and mole
    rect(img, 5, 21, 13, 23, col("pavement", 2))
    rect(img, 14, 21, 26, 23, col("pavement", 1))
    hline(img, 15, 25, 20, col("pavement", 2))

    # Front vertical face of granite plinth
    rect(img, 3, 25, 28, 27, col("pavement", 2))
    hline(img, 3, 19, 25, col("pavement", 3))
    hline(img, 20, 28, 25, col("pavement", 2))
    hline(img, 3, 28, 27, col("pavement", 1))
    # Carved granite block joints & speckles on front face
    for jx in (11, 20):
        vline(img, jx, 25, 27, col("pavement", 1))
        put(img, jx + 1, 25, col("pavement", 4))
        put(img, jx + 1, 26, col("pavement", 3))
    for sx in (5, 8, 14, 17, 23, 26):
        put(img, sx, 26, col("pavement", 3 if sx < 19 else 1))
    # Recessed decorative trim groove
    hline(img, 5, 9, 26, col("pavement", 3))
    hline(img, 13, 18, 26, col("pavement", 3))

    # Plinth outline (darkest shade of pavement ramp)
    hline(img, 3, 28, 19, col("pavement", 0))
    hline(img, 3, 28, 28, col("pavement", 0))
    vline(img, 2, 20, 27, col("pavement", 0))
    vline(img, 29, 20, 27, col("pavement", 0))

    # 3. Single thick tilted stone book on left of plinth (tilts right toward mole)
    def book_shift(y):
        if y >= 18:
            return 0
        if y >= 11:
            return 1
        return 2

    # Front spine & angled left cover plane (y=7..22)
    for y in range(7, 23):
        s = book_shift(y)
        lx = 4 + s  # left outer cover edge
        sx0 = 6 + s  # spine left edge
        rx = 12 + s  # right spine edge against mole paws

        # Outline edges
        put(img, lx, y, col("kawara", 0))
        put(img, rx, y, col("kawara", 0))

        # Visible angled left stone cover plane (catches top-left light)
        put(img, lx + 1, y, col("kawara", 6 if y < 14 else 5))

        # Thick stone spine front face
        for x in range(sx0, rx):
            if x == sx0:
                c = col("kawara", 5)
            elif x == rx - 1:
                c = col("kawara", 2)
            elif x < sx0 + 3:
                c = col("kawara", 4)
            else:
                c = col("kawara", 3)
            put(img, x, y, c)

        # Raised dwarven stone binding bands across spine and left cover
        if y in (10, 15, 19):
            put(img, lx + 1, y, col("kawara", 7))
            for x in range(sx0, rx):
                put(img, x, y, col("kawara", 5 if x < rx - 1 else 3))
        elif y in (11, 16, 20):
            for x in range(sx0 + 1, rx):
                put(img, x, y, col("kawara", 1))

    # Bottom outline of book resting on granite plinth
    hline(img, 4, 12, 22, col("kawara", 0))

    # Bronze rune boss embedded in center of stone book spine
    put(img, 9, 12, col("yellow", 5))
    put(img, 10, 12, col("yellow", 3))
    put(img, 9, 13, col("yellow", 3))
    put(img, 10, 13, col("yellow", 1))

    # Top plane of thick stone book (3/4 top view showing covers & carved stone pages, y=3..7)
    hline(img, 7, 13, 3, col("kawara", 0))
    for y in (4, 5, 6):
        put(img, 6, y, col("kawara", 0))
        put(img, 14, y, col("kawara", 0))
        # Left cover top edge
        put(img, 7, y, col("kawara", 6))
        put(img, 8, y, col("kawara", 6 if y == 4 else 5))
        # Right cover top edge
        put(img, 12, y, col("kawara", 5 if y == 4 else 4))
        put(img, 13, y, col("kawara", 4))
        # Stone pages block inside U-cover
        if y < 6:
            put(img, 9, y, col("concrete", 6))
            put(img, 10, y, col("concrete", 3))
            put(img, 11, y, col("concrete", 5))
        else:
            # Front spine top bevel closing the U
            hline(img, 8, 12, 6, col("kawara", 6))
            put(img, 13, 6, col("kawara", 4))
    hline(img, 7, 13, 7, col("kawara", 2))
    put(img, 6, 7, col("kawara", 0))
    put(img, 14, 7, col("kawara", 0))

    # 4. Bronze mole statue on right side of plinth, bracing both paws against the book
    # Upper/far left arm & claws bracing against upper-right of book (y=11..14)
    rect(img, 14, 12, 16, 14, col("yellow", 2))
    hline(img, 14, 16, 11, col("yellow", 0))
    hline(img, 14, 16, 14, col("yellow", 0))
    # 3 bronze claws of far paw pressing onto book at x=12..13
    for cy_claw in (11, 12, 13):
        put(img, 13, cy_claw, col("yellow", 4))
        put(img, 12, cy_claw, col("yellow", 5 if cy_claw == 11 else 3))
    put(img, 12, 10, col("yellow", 0))
    put(img, 12, 14, col("yellow", 0))

    # Rounded bronze mole body & arched back (x=16..27, y=8..22)
    mole_rows = {
        8: (17, 21),
        9: (16, 23),
        10: (15, 25),
        11: (15, 26),
        12: (16, 26),
        13: (16, 27),
        14: (16, 27),
        15: (16, 27),
        16: (16, 27),
        17: (16, 27),
        18: (16, 27),
        19: (17, 27),
        20: (17, 26),
        21: (18, 26),
        22: (18, 25),
    }
    for y, (x0, x1) in mole_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 8 or y == 22:
                put(img, x, y, col("yellow", 0))
            else:
                # 3/4 top-left lit spherical/arched bronze volume
                dx = (x - 19.5) / 6.0
                dy = (y - 12.0) / 8.0
                dist = dx * dx + dy * dy
                if dist < 0.18:
                    shade = 5
                elif dist < 0.48:
                    shade = 4
                elif dist < 0.88:
                    shade = 3
                elif dist < 1.35:
                    shade = 2
                else:
                    shade = 1
                if x >= 25 or y >= 20:
                    shade = max(1, shade - 1)
                put(img, x, y, col("yellow", shade))

    # Top outline continuity along arched back
    put(img, 16, 8, col("yellow", 0))
    put(img, 22, 8, col("yellow", 0))
    put(img, 24, 9, col("yellow", 0))
    put(img, 26, 10, col("yellow", 0))
    put(img, 27, 12, col("yellow", 0))
    put(img, 27, 20, col("yellow", 0))

    # Sculpted dwarven bronze armor/fur bands across rounded mole back
    for by in (12, 15, 18):
        put(img, 21, by - 1, col("yellow", 2))
        put(img, 22, by, col("yellow", 2))
        put(img, 23, by, col("yellow", 2))
        put(img, 24, by + 1, col("yellow", 1))
        put(img, 21, by, col("yellow", 4 if by < 18 else 3))

    # Mole head & pointed snout facing left toward the stone book (x=13..19, y=8..12)
    hline(img, 15, 18, 8, col("yellow", 0))
    hline(img, 15, 18, 9, col("yellow", 4))
    put(img, 17, 9, col("yellow", 5))
    put(img, 14, 9, col("yellow", 0))
    # Pointed snout & bronze nose tip
    put(img, 13, 10, col("yellow", 0))
    put(img, 14, 10, col("orange", 4))  # warm copper-bronze snout tip
    put(img, 15, 10, col("yellow", 4))
    put(img, 16, 10, col("yellow", 0))  # sculpted squinty mole eye
    put(img, 17, 10, col("yellow", 4))
    put(img, 18, 10, col("yellow", 3))
    put(img, 14, 11, col("yellow", 0))
    put(img, 15, 11, col("yellow", 2))
    put(img, 16, 11, col("yellow", 3))
    put(img, 17, 11, col("yellow", 3))
    # Small sculpted ear ridge
    put(img, 19, 9, col("yellow", 2))
    put(img, 19, 10, col("yellow", 5))

    # Near/lower muscular foreleg & broad digging paw braced against book (x=11..19, y=15..20)
    rect(img, 14, 16, 19, 19, col("yellow", 3))
    hline(img, 14, 18, 15, col("yellow", 0))
    hline(img, 15, 18, 16, col("yellow", 4))
    put(img, 16, 16, col("yellow", 5))
    hline(img, 14, 19, 19, col("yellow", 2))
    hline(img, 14, 19, 20, col("yellow", 0))
    put(img, 19, 17, col("yellow", 1))
    put(img, 19, 18, col("yellow", 1))
    # 3 distinct spade claws braced right against the stone book's lower-mid side (x=11..13)
    for idx, cy_claw in enumerate((16, 17, 18)):
        put(img, 13, cy_claw, col("yellow", 4))
        put(img, 12, cy_claw, col("yellow", 5 if idx == 0 else 4))
        put(img, 11, cy_claw + (1 if idx == 2 else 0), col("yellow", 0))
    put(img, 11, 16, col("yellow", 3))
    put(img, 11, 17, col("yellow", 0))
    put(img, 11, 18, col("yellow", 3))
    put(img, 12, 15, col("yellow", 0))
    put(img, 12, 19, col("yellow", 0))

    # Planted bronze hind paw on plinth (x=19..24, y=21..22)
    hline(img, 19, 23, 21, col("yellow", 3))
    put(img, 19, 21, col("yellow", 4))
    hline(img, 18, 24, 22, col("yellow", 0))

    # Small stubby bronze mole tail on right (x=27..28, y=19..21)
    put(img, 27, 19, col("yellow", 0))
    put(img, 28, 19, col("yellow", 0))
    put(img, 27, 20, col("yellow", 3))
    put(img, 28, 20, col("yellow", 2))
    put(img, 29, 20, col("yellow", 0))
    put(img, 27, 21, col("yellow", 0))
    put(img, 28, 21, col("yellow", 0))

    return img


def draw_copper_funnel_drum():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cx = 15.5

    # 1. Soft opaque contact shadow under wide bell-shaped foot
    for y in range(26, 31):
        for x in range(2, 30):
            dx = (x - cx) / 13.5
            dy = (y - 26.2) / 4.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(img, x, y, col("ink", 0) if d < 0.82 else col("asphalt", 0))

    # 2. Inverted copper funnel spreading below into a wide bell-shaped foot (y=18..29)
    def funnel_rx(yf):
        # Smooth bell flare from pinched waist rx=6.2 at y=18.5 to wide bell foot rx=12.6 at y=25
        t = max(0.0, min(1.0, (yf - 18.0) / 7.0))
        return 6.2 + 6.4 * (t ** 0.85)

    # Fill funnel cone + curved 3/4 bottom bell rim
    inside_funnel = set()
    for y in range(18, 30):
        for x in range(2, 30):
            # Check whether (x, y) lies inside cone envelope above bottom 3/4 ellipse
            # Bottom ellipse centered at (cx, 24.8) with rx=12.6, ry=4.2
            dx_bot = (x - cx) / 12.6
            dy_bot = (y - 24.8) / 4.2
            in_bot_ellipse = (dx_bot * dx_bot + dy_bot * dy_bot) <= 1.0 and y >= 24

            rx_here = funnel_rx(y)
            in_cone = (y <= 25) and (abs(x - cx) <= rx_here)
            if in_cone or in_bot_ellipse:
                inside_funnel.add((x, y))

    for (x, y) in inside_funnel:
        is_edge = any(
            (x + nx, y + ny) not in inside_funnel
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, col("orange", 0))
            continue

        rx_here = funnel_rx(min(y, 25))
        nx = (x - cx) / max(1.0, rx_here)  # -1.0 left .. +1.0 right

        # Conical copper metallic reflection (light from top-left)
        if -0.52 <= nx <= -0.24:
            shade = 5 if (-0.42 <= nx <= -0.30 and y < 27) else 4
        elif -0.75 <= nx < -0.52 or -0.24 < nx <= 0.08:
            shade = 3
        elif nx < -0.75:
            shade = 2
        elif nx <= 0.52:
            shade = 2
        else:
            shade = 1

        # Rolled wide bell-shaped foot rim along the lower curve
        dist_to_bottom = 0
        for check_d in range(1, 4):
            if (x, y + check_d) not in inside_funnel:
                dist_to_bottom = check_d
                break
        if dist_to_bottom == 2:
            # Bright rolled flange upper highlight
            shade = min(5, shade + 1)
        elif dist_to_bottom == 1:
            shade = max(1, shade - 1)

        # Dark cast shadow just under iron cylinder overhang at neck (y=18..19)
        if y <= 19:
            shade = max(1, shade - 1)

        put(img, x, y, col("orange", shade))

    # Hammered copper rivets & vertical seam along inverted funnel
    for rx_riv, ry_riv in ((6, 24), (10, 26), (15, 27), (21, 26), (25, 24)):
        if (rx_riv, ry_riv) in inside_funnel:
            put(img, rx_riv, ry_riv, col("orange", 5 if rx_riv < 16 else 3))
    # Copper collar ring at pinched waist (y=19..20)
    for x in range(9, 23):
        if (x, 19) in inside_funnel and (x - 1, 19) in inside_funnel and (x + 1, 19) in inside_funnel:
            put(img, x, 19, col("orange", 4 if x < 15 else 2))
            put(img, x, 20, col("orange", 1))

    # 3. Short iron cylinder (y=10..18, x=5..26)
    inside_iron = set()
    for y in range(10, 19):
        for x in range(5, 27):
            dx = (x - cx) / 10.6
            if abs(dx) <= 1.0:
                # Curved 3/4 bottom of iron cylinder centered at y=15.0, ry=3.3
                bot_y = 15.0 + 3.3 * math.sqrt(max(0.0, 1.0 - dx * dx))
                if y <= bot_y:
                    inside_iron.add((x, y))

    for (x, y) in inside_iron:
        is_edge = any(
            (x + nx, y + ny) not in inside_iron
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, col("kuro", 0))
            continue

        nx = (x - cx) / 10.6
        if -0.58 <= nx <= -0.30:
            shade = 5
        elif -0.78 <= nx < -0.58 or -0.30 < nx <= 0.05:
            shade = 4
        elif nx < -0.78 or nx <= 0.45:
            shade = 3
        elif nx <= 0.75:
            shade = 2
        else:
            shade = 1

        # Forged bottom iron hoop accent
        dist_bot = 1 if (x, y + 1) not in inside_iron else (2 if (x, y + 2) not in inside_iron else 9)
        if dist_bot == 2:
            shade = min(6, shade + 1)

        put(img, x, y, col("kuro", shade))

    # Vertical iron tension brackets on short iron cylinder
    for tx in (7, 11, 16, 20, 24):
        for ty in range(13, 18):
            if (tx, ty) in inside_iron and (tx, ty + 1) in inside_iron:
                put(img, tx, ty, col("kuro", 5 if tx < 15 else 2))

    # 4. Broad red hide drumhead capping the short iron cylinder (3/4 top ellipse, y=2..14)
    # Hide skirt / overlapping scalloped lip wrapping top of iron cylinder (y=8..14)
    inside_skirt = set()
    for y in range(7, 15):
        for x in range(4, 28):
            dx = (x - cx) / 11.6
            if abs(dx) <= 1.0:
                wave = 0.55 if (int(x) % 3 == 1) else 0.0
                bot_y = 9.0 + 4.5 * math.sqrt(max(0.0, 1.0 - dx * dx)) + wave
                if y <= bot_y and y >= 7:
                    inside_skirt.add((x, y))

    for (x, y) in inside_skirt:
        is_edge = any(
            (x + nx, y + ny) not in inside_skirt and y + ny > 7
            for nx, ny in ((-1, 0), (1, 0), (0, 1))
        )
        if is_edge:
            put(img, x, y, col("red", 0))
        else:
            nx = (x - cx) / 11.6
            shade = 3 if nx < -0.2 else (2 if nx < 0.45 else 1)
            put(img, x, y, col("red", shade))

    # Broad top plane of stretched red hide drumhead (ellipse centered at (15.5, 7.2), rx=11.6, ry=5.0)
    inside_head = set()
    for y in range(2, 13):
        for x in range(4, 28):
            dx = (x - cx) / 11.6
            dy = (y - 7.2) / 5.0
            if dx * dx + dy * dy <= 1.0:
                inside_head.add((x, y))

    for (x, y) in inside_head:
        is_edge = any(
            (x + nx, y + ny) not in inside_head
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, col("red", 0))
            continue

        dx = (x - cx) / 11.6
        dy = (y - 7.2) / 5.0
        r2 = dx * dx + dy * dy
        light = (-dx * 0.65 - dy * 0.75)

        if r2 > 0.72:
            # Raised outer drum rim bevel
            shade = 5 if light > 0.2 else (4 if light > -0.2 else 2)
        elif 0.56 < r2 <= 0.72:
            # Subtle inner rim crease
            shade = 2 if light < 0.1 else 3
        else:
            # Stretched red hide center with top-left illumination & drumhead strike ring
            if light > 0.25 or (0.10 < r2 < 0.22 and light > -0.1):
                shade = 5
            elif light > -0.22:
                shade = 4
            else:
                shade = 3

        put(img, x, y, col("red", shade))

    # Bronze/brass tacks fastening the red hide skirt around the rim
    for tx, ty in ((6, 11), (9, 12), (13, 13), (18, 13), (22, 12), (25, 11)):
        put(img, tx, ty, col("yellow", 5 if tx < 16 else 3))

    return img


def draw_boiler_tea_bench():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rng = random.Random(303)

    # 1. Two solid carved granite support blocks (left x=4..13, right x=29..38, leaving open span x=14..28)
    for bx0, bx1 in ((4, 13), (29, 38)):
        # Ground contact shadow strictly beneath each granite block
        hline(img, bx0 - 1, bx1 + 1, 29, col("ink", 0))
        hline(img, bx0 + 1, bx1 - 1, 30, col("asphalt", 0))
        put(img, bx0 - 2, 28, col("ink", 0))
        put(img, bx1 + 2, 28, col("ink", 0))

        # Main granite block body (y=21..28)
        rect(img, bx0, 21, bx1, 27, col("pavement", 3))
        # Cast shadow directly under overhanging dark bench slab
        hline(img, bx0 + 1, bx1 - 1, 22, col("pavement", 1))
        # Left lit bevel & right shadow on granite block
        vline(img, bx0 + 1, 23, 25, col("pavement", 5))
        vline(img, bx1 - 1, 23, 25, col("pavement", 2))
        # Carved recessed inner panel & granite speckles
        rect(img, bx0 + 3, 23, bx1 - 3, 25, col("pavement", 2))
        hline(img, bx0 + 3, bx1 - 3, 25, col("pavement", 4))
        for _ in range(8):
            sx = rng.randint(bx0 + 1, bx1 - 1)
            sy = rng.randint(23, 25)
            put(img, sx, sy, col("pavement", 4 if sx < (bx0 + bx1) // 2 else 2))

        # Stepped wider granite plinth foot at bottom of each block (y=26..28) showing 3/4 top ledge
        hline(img, bx0 - 1, bx1 + 1, 26, col("pavement", 5))
        put(img, bx1, 26, col("pavement", 3))
        hline(img, bx0 - 1, bx1 + 1, 27, col("pavement", 2))
        put(img, bx0, 27, col("pavement", 4))

        # Outlines of granite block (darkest pavement shade)
        vline(img, bx0, 22, 25, col("pavement", 0))
        vline(img, bx1, 22, 25, col("pavement", 0))
        put(img, bx0 - 1, 25, col("pavement", 0))
        put(img, bx1 + 1, 25, col("pavement", 0))
        vline(img, bx0 - 1, 26, 27, col("pavement", 0))
        vline(img, bx1 + 1, 26, 27, col("pavement", 0))
        hline(img, bx0 - 1, bx1 + 1, 28, col("pavement", 0))

    # 2. Thick dark bench spanning across both granite blocks (x=2..40, top y=10..17, front face y=18..21)
    # Top plane (3/4 view: 8px deep above 4px thick front timber face)
    rect(img, 3, 11, 39, 17, col("darkwood", 3))
    hline(img, 3, 38, 11, col("darkwood", 5))
    vline(img, 3, 11, 17, col("darkwood", 5))
    hline(img, 4, 26, 12, col("darkwood", 4))

    # Plank seams & dark wood grain across bench top
    for py in (13, 15):
        hline(img, 4, 39, py, col("darkwood", 2))
    for gx, gy in ((6, 12), (7, 12), (12, 14), (13, 14), (14, 14), (19, 12), (20, 12), (22, 16), (23, 16), (10, 16)):
        put(img, gx, gy, col("darkwood", 4))
    for gx, gy in ((9, 14), (16, 16), (24, 14), (17, 12)):
        put(img, gx, gy, col("darkwood", 2))

    # Forged iron structural bolts on left bench end over granite block
    for ix in (7, 11):
        for iy in (12, 16):
            put(img, ix, iy, col("kuro", 5))
            put(img, ix + 1, iy, col("kuro", 1))

    # Front thickness face of thick dark bench (y=18..21)
    hline(img, 3, 26, 18, col("darkwood", 5))
    hline(img, 27, 39, 18, col("darkwood", 4))
    hline(img, 3, 39, 19, col("darkwood", 3))
    hline(img, 3, 39, 20, col("darkwood", 1))
    # Subtle wood grain & end-plank joints on front face
    for gx in (6, 7, 14, 15, 22, 23, 31, 32):
        put(img, gx, 19, col("darkwood", 4 if gx < 26 else 2))
    for jx in (3, 39):
        put(img, jx, 19, col("darkwood", 4 if jx == 3 else 2))

    # Bench outer outline (darkwood[0])
    hline(img, 3, 39, 10, col("darkwood", 0))
    hline(img, 3, 39, 21, col("darkwood", 0))
    vline(img, 2, 11, 20, col("darkwood", 0))
    vline(img, 40, 11, 20, col("darkwood", 0))

    # 3. Circular cutout hole at the right end of the dark bench (cx=32.5, cy=14.0)
    kcx = 32.5
    for y in range(11, 18):
        for x in range(24, 40):
            dx = (x - kcx) / 7.4
            dy = (y - 14.0) / 3.4
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                # Dark recessed cutout interior & iron collar rim
                if r2 > 0.74:
                    # Wooden cutout bevel: back-left inner wall shaded, front-right lip highlighted
                    if dx + dy > 0.35:
                        put(img, x, y, col("darkwood", 5))
                    else:
                        put(img, x, y, col("darkwood", 1))
                elif r2 > 0.54:
                    # Iron boiler seating ring lining the cutout
                    put(img, x, y, col("kuro", 4 if dx < 0 else 1))
                else:
                    put(img, x, y, col("darkwood", 0))

    # Subtle rounded copper boiler bottom peeking 1px beneath the bench cutout into the firebox zone
    hline(img, 31, 34, 22, col("orange", 0))
    put(img, 32, 21, col("orange", 2))
    put(img, 33, 21, col("orange", 1))

    # 4. Broad copper spout projecting past the right side of the bench (x=38..46, y=6..15)
    spout_pixels = set()
    for y in range(6, 16):
        for x in range(38, 47):
            # Curved stout gooseneck/boiler tube rising from (38.5, 12.5) out to flared mouth at (44.8, 8.2)
            t = (x - 38.0) / 7.0
            center_y = 12.6 - 4.2 * t - 0.5 * math.sin(t * math.pi)
            half_h = 2.1 + 0.5 * (t ** 2)
            if x <= 45 and abs(y - center_y) <= half_h:
                spout_pixels.add((x, y))
    # Wide flared oval spout mouth at x=44..46, y=6..10
    mouth_pixels = set()
    for y in range(6, 11):
        for x in range(43, 47):
            dx = (x - 44.8) / 1.8
            dy = (y - 8.2) / 2.4
            if dx * dx + dy * dy <= 1.0:
                spout_pixels.add((x, y))
                mouth_pixels.add((x, y))

    for (x, y) in spout_pixels:
        is_edge = any(
            (x + nx, y + ny) not in spout_pixels
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if (x, y) in mouth_pixels:
            dx = (x - 44.8) / 1.8
            dy = (y - 8.2) / 2.4
            if dx * dx + dy * dy < 0.38:
                # Dark open bore of the broad spout
                put(img, x, y, col("orange", 0))
            elif is_edge:
                put(img, x, y, col("orange", 0))
            else:
                put(img, x, y, col("orange", 5 if dy < 0 else 3))
        elif is_edge:
            put(img, x, y, col("orange", 0))
        else:
            t = (x - 38.0) / 7.0
            center_y = 12.6 - 4.2 * t - 0.5 * math.sin(t * math.pi)
            rel_y = y - center_y
            if rel_y < -0.6:
                shade = 5 if x < 43 else 4
            elif rel_y < 0.4:
                shade = 3
            else:
                shade = 1 if rel_y > 1.1 else 2
            put(img, x, y, col("orange", shade))

    # 5. Round copper tea kettle seated deeply in the bench cutout (cx=32.5, x=26..39, y=5..16)
    kettle_pixels = set()
    for y in range(5, 17):
        for x in range(26, 40):
            dx = (x - kcx) / 6.6
            dy = (y - 10.6) / 5.6
            # Squat bulbous kettle sitting down inside the elliptical cutout bottom
            cutout_bot = 13.8 + 2.6 * math.sqrt(max(0.0, 1.0 - ((x - kcx) / 6.6) ** 2))
            if dx * dx + dy * dy <= 1.0 and y <= cutout_bot:
                kettle_pixels.add((x, y))

    for (x, y) in kettle_pixels:
        is_edge = any(
            (x + nx, y + ny) not in kettle_pixels
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            # Blend smoothly into spout root on right flank
            if x >= 38 and 10 <= y <= 14 and (x + 1, y) in spout_pixels:
                put(img, x, y, col("orange", 2))
            else:
                put(img, x, y, col("orange", 0))
            continue

        # 3D spherical top-left lit copper shading
        dx = (x - 30.5) / 6.0
        dy = (y - 8.5) / 5.2
        d2 = dx * dx + dy * dy
        if d2 < 0.16:
            shade = 5
        elif d2 < 0.48:
            shade = 4
        elif d2 < 1.05:
            shade = 3
        elif d2 < 1.75:
            shade = 2
        else:
            shade = 1

        # Recessed bottom waist seated inside cutout gets warm reflected occlusion
        if (x, y + 1) not in kettle_pixels:
            shade = max(1, shade - 1)
        put(img, x, y, col("orange", shade))

    # Circular 3/4 copper tea kettle lid seated on top dome (cx=32.5, cy=7.3, rx=4.2, ry=2.1)
    lid_pixels = set()
    for y in range(5, 10):
        for x in range(28, 38):
            dx = (x - kcx) / 4.2
            dy = (y - 7.3) / 2.1
            if dx * dx + dy * dy <= 1.0:
                lid_pixels.add((x, y))

    for (x, y) in lid_pixels:
        is_edge = any(
            (x + nx, y + ny) not in lid_pixels
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            # Dark copper lid seam
            put(img, x, y, col("orange", 1 if y > 6 else 0))
        else:
            put(img, x, y, col("orange", 5 if (x + y) < 39 else 4))

    # Dark iron lid knob in center of copper lid (x=32..33, y=5..7)
    put(img, 32, 5, col("kuro", 5))
    put(img, 33, 5, col("kuro", 3))
    put(img, 32, 6, col("kuro", 2))
    put(img, 33, 6, col("kuro", 0))

    # Arched forged iron bail handle curving cleanly above the copper lid (x=27..38, y=1..9)
    # Left handle lug & upright arm
    put(img, 27, 9, col("kuro", 0))
    put(img, 28, 9, col("kuro", 3))
    put(img, 27, 8, col("kuro", 0))
    put(img, 28, 8, col("kuro", 4))
    for hy in (5, 6, 7):
        put(img, 27, hy, col("kuro", 0))
        put(img, 28, hy, col("kuro", 4))
        put(img, 29, hy, col("kuro", 0))
    put(img, 28, 3, col("kuro", 0))
    put(img, 28, 4, col("kuro", 0))
    put(img, 29, 3, col("kuro", 5))
    put(img, 29, 4, col("kuro", 4))
    put(img, 30, 4, col("kuro", 0))

    # Top grip bar of kettle bail handle (y=1..3, x=29..36, leaving transparent gap at y=4 above knob)
    hline(img, 30, 35, 1, col("kuro", 0))
    hline(img, 30, 35, 2, col("kuro", 5))
    put(img, 34, 2, col("kuro", 4))
    put(img, 35, 2, col("kuro", 3))
    hline(img, 30, 35, 3, col("kuro", 0))
    put(img, 29, 2, col("kuro", 0))
    put(img, 36, 2, col("kuro", 0))

    # Right handle arm & lug
    put(img, 35, 4, col("kuro", 0))
    put(img, 36, 3, col("kuro", 3))
    put(img, 36, 4, col("kuro", 3))
    put(img, 37, 3, col("kuro", 0))
    put(img, 37, 4, col("kuro", 0))
    for hy in (5, 6, 7):
        put(img, 36, hy, col("kuro", 0))
        put(img, 37, hy, col("kuro", 2))
        put(img, 38, hy, col("kuro", 0))
    put(img, 37, 8, col("kuro", 1))
    put(img, 38, 8, col("kuro", 0))

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-mole-bookend-statue", (32, 32), draw_mole_bookend_statue()),
        ("fa-dwarven-copper-funnel-drum", (32, 32), draw_copper_funnel_drum()),
        ("fa-dwarven-boiler-tea-bench", (48, 32), draw_boiler_tea_bench()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()