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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in RAMPS.values()
    for rgba in ramp
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


def draw_moonbite_cushion():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    gold = RAMPS["yellow"]
    navy = RAMPS["navy"]
    sh_dark = RAMPS["asphalt"][0]
    sh_soft = RAMPS["pavement"][0]

    # Three deep scallops carved out of the front-right side (x=9..25)
    scallop_bite = {
        9: 7, 10: 6, 11: 5, 12: 6, 13: 7,
        14: 9,
        15: 7, 16: 5, 17: 5, 18: 5, 19: 7,
        20: 9,
        21: 7, 22: 6, 23: 5, 24: 6, 25: 7,
    }
    scallop_centers = [(11.0, 9, 13), (17.0, 15, 19), (23.0, 21, 25)]

    col_bounds = {}
    for x in range(1, 31):
        nx = (x - 15.5) / 14.9
        span = 4.6 * math.sqrt(max(0.0, 1.0 - nx * nx))
        y_back = max(1, int(round(5.2 - span)))
        y_front_full = min(10, int(round(5.3 + span)))

        if x in (1, 30):
            drop = 2
        elif x in (2, 3, 28, 29):
            drop = 3
        else:
            drop = 4

        if x in scallop_bite:
            y_front = min(y_front_full, scallop_bite[x])
            if x in (14, 20):
                y_bot = y_front + 4
            else:
                y_bot = y_front + 5
            bitten = True
        else:
            y_front = y_front_full
            y_bot = min(13, y_front + drop)
            bitten = False

        col_bounds[x] = (y_back, y_front, y_bot, bitten)

    # Soft opaque contact shadow hugging the scalloped & intact base
    for x in range(2, 30):
        _, _, y_bot, bitten = col_bounds[x]
        sy = min(15, y_bot + 1)
        if 3 <= x <= 28:
            px(img, x, sy, sh_dark if 4 <= x <= 26 else sh_soft)
        if not bitten and 4 <= x <= 8 and sy + 1 <= 15:
            px(img, x, sy + 1, sh_soft)

    # Draw cushion top plane, intact gold bolster, and bitten midnight-blue lining
    for x in range(1, 31):
        y_back, y_front, y_bot, bitten = col_bounds[x]

        # Top gold velvet surface
        for y in range(y_back, y_front + 1):
            if y == y_back or x in (1, 30):
                px(img, x, y, gold[0])
                continue
            # Top-left lighting across plush curved top surface
            lx = (16.0 - x) / 15.0
            ly = (5.5 - y) / 4.5
            light = 0.55 * lx + 0.55 * ly + 0.25
            if light > 0.72:
                c = gold[5]
            elif light > 0.38:
                c = gold[4]
            elif light > -0.02:
                c = gold[3]
            else:
                c = gold[2]

            # Piped golden highlight along the front/scallop rim
            if y == y_front and 2 < x < 29:
                c = gold[4] if x < 22 else gold[3]
            px(img, x, y, c)

        # Front vertical face: either intact gold bolster or thick midnight-blue lining
        if not bitten:
            for y in range(y_front + 1, y_bot + 1):
                if y == y_bot or x in (1, 30):
                    px(img, x, y, gold[0])
                else:
                    dy_norm = (y - y_front) / max(1.0, float(y_bot - y_front))
                    if x <= 8:
                        if dy_norm < 0.42:
                            c = gold[4] if x <= 5 else gold[3]
                        elif dy_norm < 0.78:
                            c = gold[3] if x <= 5 else gold[2]
                        else:
                            c = gold[1]
                    else:
                        # Shaded right end bolster
                        if dy_norm < 0.45:
                            c = gold[2]
                        else:
                            c = gold[1]
                    # Crisp vertical step outline next to Scallop 1 & Scallop 3
                    if x == 8 and y > col_bounds[9][1]:
                        if y > col_bounds[9][2]:
                            c = gold[0]
                    if x == 26 and y > col_bounds[25][2]:
                        c = gold[0]
                    px(img, x, y, c)
        else:
            # Crisp dark seam at top cut edge, thick band of midnight-blue lining below
            px(img, x, y_front, navy[0])
            if y_front - 1 > y_back:
                px(img, x, y_front - 1, gold[4] if x < 22 else gold[3])

            for y in range(y_front + 1, y_bot + 1):
                if y == y_bot:
                    px(img, x, y, navy[0])
                    continue

                if x in (14, 20):
                    # Protruding sharp cusp ridge between scallops
                    c = navy[2] if y == y_front + 1 else navy[1]
                else:
                    # Concave scallop lighting: left wall shaded, right wall catches top-left light
                    sc_x = 11.0
                    for cx_s, x0_s, x1_s in scallop_centers:
                        if x0_s <= x <= x1_s:
                            sc_x = cx_s
                            break
                    dx_s = x - sc_x
                    if dx_s <= -1.5:
                        c = navy[1]
                    elif dx_s < 0.0:
                        c = navy[2]
                    elif dx_s < 1.2:
                        c = navy[3]
                    else:
                        c = navy[4]

                    # Subtle vertical silk sheen / quilted highlight inside lining
                    if dx_s >= 0.8 and y == y_front + 2:
                        c = navy[5]
                    elif dx_s == 0.0 and y == y_bot - 1:
                        c = navy[2]

                px(img, x, y, c)

    # Ensure outer left/right vertical contour continuity
    for x in range(2, 30):
        yb, _, ybot, bitten = col_bounds[x]
        outline_top = gold[0]
        outline_bot = navy[0] if bitten else gold[0]
        for nx_adj in (x - 1, x + 1):
            if nx_adj in col_bounds:
                nb, _, nbot, _ = col_bounds[nx_adj]
                for y in range(yb, nb):
                    px(img, x, y, outline_top)
                for y in range(nbot + 1, ybot + 1):
                    px(img, x, y, outline_bot)

    # Plush velvet button tufts on the top gold surface
    for tx, ty in ((6, 5), (14, 4), (20, 4)):
        px(img, tx, ty, gold[1])
        px(img, tx - 1, ty, gold[2])
        px(img, tx + 1, ty, gold[5])
        px(img, tx, ty + 1, gold[4])

    return img


def draw_stout_needle(img, x0, y0, x1, y1, kx, ky, kr, fwood, t_min=0.0, t_max=1.0):
    dx = x1 - x0
    dy = y1 - y0
    seg_len2 = dx * dx + dy * dy
    seg_len = math.sqrt(seg_len2)
    # Normal vector pointing up-left / up-right for top-edge lighting
    nx_u = -dy / seg_len
    ny_u = dx / seg_len
    if ny_u > 0:
        nx_u, ny_u = -nx_u, -ny_u

    for y in range(0, 32):
        for x in range(0, 32):
            t = ((x - x0) * dx + (y - y0) * dy) / seg_len2
            if t < t_min or t > t_max:
                continue
            proj_x = x0 + t * dx
            proj_y = y0 + t * dy
            dist = math.hypot(x - proj_x, y - proj_y)
            if dist <= 1.82:
                if dist > 1.12:
                    px(img, x, y, fwood[0])
                else:
                    perp = (x - proj_x) * nx_u + (y - proj_y) * ny_u
                    if perp > 0.22:
                        c = fwood[5] if t < 0.55 else fwood[4]
                    elif perp >= -0.22:
                        c = fwood[4] if t < 0.35 else fwood[3]
                    else:
                        c = fwood[2] if t < 0.7 else fwood[1]
                    px(img, x, y, c)

    if t_min <= 0.05:
        # Turned wooden finial knob at the upper end
        for y in range(int(ky - 3), int(ky + 4)):
            for x in range(int(kx - 3), int(kx + 4)):
                d = math.hypot(x - kx, y - ky)
                if d <= kr:
                    if d > kr - 0.78:
                        px(img, x, y, fwood[0])
                    else:
                        lx = (kx - 0.6) - x
                        ly = (ky - 0.6) - y
                        if lx >= 0 and ly >= 0:
                            px(img, x, y, fwood[5])
                        elif lx + ly >= -0.4:
                            px(img, x, y, fwood[4])
                        elif lx + ly >= -1.4:
                            px(img, x, y, fwood[3])
                        else:
                            px(img, x, y, fwood[1])


def draw_self_knitting_basket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    straw = RAMPS["straw"]
    fwood = RAMPS["floorwood"]
    gold = RAMPS["yellow"]
    sh_dark = RAMPS["asphalt"][0]
    sh_soft = RAMPS["pavement"][0]

    # Pure violet wool ramp (verified exact palette shades with suppressed green channel)
    violet = [
        RAMPS["ink"][0],       # 0: #1a1226 outline
        RAMPS["ink"][1],       # 1: #2b203f deep violet shadow
        RAMPS["rooftile"][1],  # 2: #562945 rich plum-violet core
        RAMPS["ink"][2],       # 3: #3d2f52 royal dark violet
        RAMPS["concrete"][1],  # 4: #544c68 mid violet
        RAMPS["white"][0],     # 5: #6e6a84 lavender-violet
        RAMPS["white"][1],     # 6: #9490a4 light lavender highlight
        RAMPS["white"][2],     # 7: #b4b0be pale lilac glint
    ]

    # 1. Soft opaque contact shadow under the round basket
    for y in range(27, 31):
        for x in range(6, 26):
            nx = (x - 15.5) / 9.5
            ny = (y - 29.0) / 1.7
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                px(img, x, y, sh_dark if d2 < 0.62 else sh_soft)

    # 2. Back rim and dark interior cavity of the round woven basket
    for y in range(13, 21):
        for x in range(5, 27):
            nx = (x - 15.5) / 10.6
            ny = (y - 17.0) / 3.9
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.80 and y <= 17:
                    px(img, x, y, straw[0])
                elif d2 > 0.58 and y <= 17:
                    px(img, x, y, straw[2] if x < 16 else straw[1])
                else:
                    px(img, x, y, straw[0])

    # 3. Plump balls of violet wool filling the round basket
    wool_balls = [
        (12.0, 14.2, 4.0, 3.1, 1),
        (19.2, 14.2, 4.0, 3.1, -1),
        (15.6, 15.6, 4.2, 3.2, 1),
        (9.6, 16.5, 3.9, 3.1, -1),
        (21.4, 16.5, 3.9, 3.1, 1),
    ]
    for cx, cy, rx, ry, twist in wool_balls:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    if d2 > 0.77:
                        px(img, x, y, violet[0])
                    else:
                        z = math.sqrt(max(0.0, 1.0 - d2))
                        light = -0.55 * nx - 0.65 * ny + 0.35 * z
                        rib = 0.14 * math.sin((x + twist * y) * 1.5)
                        val = light + rib
                        if val > 0.72:
                            c = violet[7]
                        elif val > 0.45:
                            c = violet[6]
                        elif val > 0.18:
                            c = violet[5]
                        elif val > -0.05:
                            c = violet[4]
                        elif val > -0.28:
                            c = violet[3] if (x + y) % 2 == 0 else violet[2]
                        else:
                            c = violet[1]
                        px(img, x, y, c)

    # 4. Two stout wooden needles crossing in an X, lower ends buried in the violet wool
    draw_stout_needle(img, 5.5, 4.0, 21.8, 17.5, 4.3, 3.0, 2.2, fwood, 0.0, 1.0)
    draw_stout_needle(img, 25.5, 4.0, 9.2, 17.5, 26.7, 3.0, 2.2, fwood, 0.0, 1.0)

    # Overlap soft violet wool tufts around the buried lower needle ends (left x=8..11, right x=20..23)
    buried_tufts = [
        (8, 17, violet[4]), (9, 17, violet[0]), (10, 17, violet[0]),
        (8, 18, violet[5]), (9, 18, violet[4]), (10, 18, violet[3]), (11, 18, violet[1]),
        (21, 17, violet[0]), (22, 17, violet[0]), (23, 17, violet[3]),
        (20, 18, violet[3]), (21, 18, violet[4]), (22, 18, violet[2]), (23, 18, violet[1]),
    ]
    for bx, by, bc in buried_tufts:
        px(img, bx, by, bc)

    # 5. Front curved woven body and thick braided rim of the round basket
    for x in range(5, 27):
        nx_top = (x - 15.5) / 10.6
        if abs(nx_top) > 1.0:
            continue
        y_rim = int(round(16.8 + 3.5 * math.sqrt(max(0.0, 1.0 - nx_top * nx_top))))

        # Rounded bowl tapers gently toward the base
        nx_bot = (x - 15.5) / 10.6
        y_bot = int(round(20.5 + 8.6 * math.sqrt(max(0.0, 1.0 - nx_bot * nx_bot))))
        if x in (5, 26):
            y_bot = min(y_bot, y_rim + 2)
        elif x in (6, 25):
            y_bot = min(y_bot, y_rim + 5)

        for y in range(y_rim, y_bot + 1):
            if y == y_rim or y == y_bot or x in (5, 26):
                px(img, x, y, straw[0])
                continue
            # Also outline sharp side taper steps
            if x == 6 and y > y_rim + 3:
                px(img, x, y, straw[0])
                continue
            if x == 25 and y > y_rim + 3:
                px(img, x, y, straw[0])
                continue

            # Horizontal cylinder lighting (top-left light -> bright left, shaded right)
            cyl = (15.0 - x) / 10.5 - 0.22 * ((y - 19.0) / 10.0)

            if y <= y_rim + 2:
                # Thick braided front rim
                twist_mod = -0.25 if (x + y) % 3 == 0 else 0.18
                v = cyl + twist_mod
                if y == y_rim + 2 and (x + 1) % 2 == 0:
                    v -= 0.25
            elif y == y_rim + 3:
                # Crisp shadow groove beneath the braided rim
                v = cyl - 0.45
            else:
                # Staggered woven wicker reed pattern
                course = (y - 20) // 2
                stagger = (x + (course % 2) * 2) % 3
                if (y - 20) % 2 == 1 and stagger == 0:
                    weave_mod = -0.32
                elif stagger == 1:
                    weave_mod = 0.20
                else:
                    weave_mod = 0.0
                v = cyl + weave_mod

            if v > 0.58:
                c = straw[5]
            elif v > 0.22:
                c = straw[4]
            elif v > -0.12:
                c = straw[3]
            elif v > -0.45:
                c = straw[2]
            else:
                c = straw[1]
            px(img, x, y, c)

    # Enforce watertight dark outline on the curved lower bowl sides
    for y in range(18, 30):
        row_xs = [x for x in range(5, 27) if img.getpixel((x, y))[3] == 255 and y >= 19]
        if row_xs:
            px(img, min(row_xs), y, straw[0])
            px(img, max(row_xs), y, straw[0])

    # 6. Half-knit striped scarf hanging from the crossed needles and draping over the basket front
    for y in range(8, 26):
        if y == 8:
            # Active uneven half-knit top edge sitting in the V of the needles
            xs = [12, 13, 14, 17, 18, 19]
        elif y <= 18:
            xs = list(range(12, 20))
        elif y <= 21:
            xs = list(range(12, 20))
        else:
            # Soft cloth sway as the scarf hangs down the basket front
            xs = list(range(13, 21))

        stripe_idx = (y - 8) // 3
        is_violet_stripe = (stripe_idx % 2 == 0)

        # Cast 1px contact shadow onto the woven basket behind the draping lower scarf
        if y >= 19:
            rx_edge = max(xs) + 1
            if img.getpixel((rx_edge, y))[3] == 255:
                px(img, rx_edge, y, straw[1] if y < 24 else straw[0])

        for x in xs:
            is_left_edge = (x == min(xs))
            is_right_edge = (x == max(xs))
            is_top_edge = (y == 8) or (y == 9 and x in (15, 16))
            is_bot_edge = (y == 25)

            if is_violet_stripe:
                if is_left_edge or is_right_edge or is_top_edge or is_bot_edge:
                    px(img, x, y, violet[0])
                else:
                    # Knit V-stitch rib texture + left-to-right cloth volume
                    knit_rib = 1 if ((x + y) % 2 == 0) else 0
                    if x <= 14:
                        c = violet[6] if knit_rib else violet[5]
                    elif x <= 17:
                        c = violet[5] if knit_rib else violet[4]
                    else:
                        c = violet[3] if knit_rib else violet[2]
                    px(img, x, y, c)
            else:
                if is_left_edge or is_right_edge or is_top_edge or is_bot_edge:
                    if is_bot_edge and x in (14, 16, 18):
                        # Short ribbed knit hem notches at bottom of scarf
                        px(img, x, y - 1, gold[0])
                        continue
                    px(img, x, y, gold[0])
                else:
                    knit_rib = 1 if ((x + y) % 2 == 0) else 0
                    if x <= 14:
                        c = gold[5] if knit_rib else gold[4]
                    elif x <= 17:
                        c = gold[4] if knit_rib else gold[3]
                    else:
                        c = gold[3] if knit_rib else gold[2]
                    px(img, x, y, c)

    # Shadow directly beneath the bottom hem of the draping scarf onto the basket
    for x in range(14, 20):
        if img.getpixel((x, 26))[3] == 255:
            px(img, x, 26, straw[1])

    # Re-draw the crossing middle sections of both needles piercing through the upper scarf
    draw_stout_needle(img, 5.5, 4.0, 21.8, 17.5, 4.3, 3.0, 2.2, fwood, 0.25, 0.62)
    draw_stout_needle(img, 25.5, 4.0, 9.2, 17.5, 26.7, 3.0, 2.2, fwood, 0.25, 0.62)

    # Active knit yarn loops wrapped OVER the needles so they visibly thread through the scarf
    over_stitches = [
        # Violet live stitches looped around upper Needle A (left) and Needle B (right)
        (11, 8, violet[0]), (12, 8, violet[6]), (12, 9, violet[5]), (13, 9, violet[3]),
        (19, 8, violet[5]), (20, 8, violet[0]), (18, 9, violet[4]), (19, 9, violet[2]),
        # Gold-cream stitches gripping the needles just below the X-crossing
        (13, 12, gold[4]), (14, 12, gold[5]), (13, 13, gold[0]),
        (17, 12, gold[4]), (18, 12, gold[3]), (18, 13, gold[0]),
    ]
    for sx, sy, sc in over_stitches:
        px(img, sx, sy, sc)

    # Trailing strand of violet working yarn feeding from the left wool ball up to the needle
    yarn_feed = [
        (8, 14, violet[5]), (8, 13, violet[6]), (9, 12, violet[5]),
        (9, 11, violet[6]), (10, 10, violet[5]), (11, 9, violet[6]),
        (7, 13, violet[0]), (8, 12, violet[0]), (9, 10, violet[0]),
    ]
    for yx, yy, yc in yarn_feed:
        px(img, yx, yy, yc)

    return img


def draw_storm_cloud_bellows():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    storm = RAMPS["tile"]
    leather = RAMPS["wood"]
    silver = RAMPS["steel"]
    sh_dark = RAMPS["asphalt"][0]
    sh_soft = RAMPS["pavement"][0]

    # 1. Soft opaque contact shadow under the low bellows body and nozzle base
    hline(img, 4, 19, 14, sh_dark)
    px(img, 3, 14, sh_soft)
    px(img, 20, 14, sh_soft)
    hline(img, 9, 13, 15, sh_dark)
    px(img, 8, 15, sh_soft)
    px(img, 14, 15, sh_soft)
    hline(img, 20, 22, 13, sh_soft)

    # Per-column geometry for the 3-lobed bellows front seam and bottom storm-blue lip
    for x in range(2, 21):
        if 9 <= x <= 13:
            y_rim = 8
            y_lip = 13
            y_bot_out = 14
        elif x in (8, 14):
            y_rim = 7
            y_lip = 12
            y_bot_out = 13
        elif x == 2:
            y_rim = 7
            y_lip = 11
            y_bot_out = 12
        elif x == 20:
            y_rim = 7
            y_lip = 11
            y_bot_out = 12
        else:
            y_rim = 8 if x in (4, 5, 6, 16, 17, 18) else 7
            y_lip = 12
            y_bot_out = 13

        # 2. Bottom storm-blue cloud plate lip
        px(img, x, y_bot_out, storm[0])
        if x not in (2, 20):
            px(img, x, y_lip, storm[3] if x < 12 else storm[2])

        # 3. Wide pleated leather seam along the front (between y_rim+1 and y_lip-1)
        y_l0 = y_rim + 1
        y_l1 = y_lip - 1
        for y in range(y_l0, y_l1 + 1):
            # Left concertina accordion profile notch at x=2..3
            if x == 2:
                if y == y_l0 + 1:
                    continue
                px(img, x, y, leather[0])
                continue
            if x == 3 and y == y_l0 + 1:
                px(img, x, y, leather[0])
                continue
            if x == 20:
                px(img, x, y, leather[0])
                continue

            is_pleat_groove = (x in (5, 8, 11, 14, 17))
            dy = y - y_l0
            span = y_l1 - y_l0

            if dy == 0:
                # Tucked directly under the storm-blue lobe overhang
                c = leather[1] if is_pleat_groove else (leather[3] if x < 12 else leather[2])
            elif span >= 3 and dy == 2:
                # Deep central inward concertina fold
                c = leather[1] if is_pleat_groove else (leather[3] if x < 11 else leather[2])
            elif dy == 1:
                # Upper sunlit outward accordion pleat ridge
                if is_pleat_groove:
                    c = leather[2]
                elif x <= 10:
                    c = leather[6]
                elif x <= 15:
                    c = leather[5]
                else:
                    c = leather[4]
            else:
                # Lower outward accordion pleat ridge
                if is_pleat_groove:
                    c = leather[1]
                elif x <= 10:
                    c = leather[5]
                elif x <= 15:
                    c = leather[4]
                else:
                    c = leather[3]

            px(img, x, y, c)

    # 4. Three rounded storm-blue lobes forming the 3/4 top cloud board (y=1..8, x=1..20)
    lobes = [
        # (cx, cy, rx, ry)
        (4.8, 5.1, 4.0, 3.3),
        (11.0, 4.5, 4.5, 3.7),
        (17.0, 5.1, 3.9, 3.3),
    ]
    top_mask = {}
    for y in range(1, 9):
        for x in range(1, 21):
            best_idx = -1
            best_d2 = 99.0
            # Evaluate each lobe so overlapping domes clearly claim their region
            for idx, (cx, cy, rx, ry) in enumerate(lobes):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    # Center lobe sits slightly proudest
                    score = d2 - (0.06 if idx == 1 else 0.0)
                    if score < best_d2:
                        best_d2 = score
                        best_idx = idx
            if best_idx != -1:
                top_mask[(x, y)] = best_idx

    # Carve crisp top-silhouette cleft notches between Lobe 1|2 (x=7) and Lobe 2|3 (x=15)
    for cleft_x in (7, 15):
        top_mask.pop((cleft_x, 1), None)
        top_mask.pop((cleft_x, 2), None)
    # Pull front rim up 1px at clefts (x=7..8, 14..15) to accentuate the three rounded lobes
    for cleft_x in (7, 8, 14, 15, 19, 20):
        top_mask.pop((cleft_x, 8), None)

    for (x, y), idx in top_mask.items():
        # Check if pixel sits on the outer silhouette or front overhanging rim of the top plate
        up_empty = (x, y - 1) not in top_mask
        left_empty = (x - 1, y) not in top_mask
        right_empty = (x + 1, y) not in top_mask
        down_empty = (x, y + 1) not in top_mask

        if up_empty or (left_empty and x <= 2) or (right_empty and x >= 20 and y <= 4):
            px(img, x, y, storm[0])
            continue
        if down_empty:
            # Crisp 3D front rim bevel of the storm-blue top board above the leather seam
            px(img, x, y, storm[1] if x >= 14 or x in (7, 8) else storm[2])
            continue

        cx, cy, rx, ry = lobes[idx]
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        d2 = min(1.0, nx * nx + ny * ny)
        z = math.sqrt(max(0.0, 1.0 - d2))
        light = -0.55 * nx - 0.65 * ny + 0.35 * z

        if light > 0.68:
            c = storm[6]
        elif light > 0.38:
            c = storm[5]
        elif light > 0.08:
            c = storm[4]
        elif light > -0.22:
            c = storm[3]
        else:
            c = storm[2]
        px(img, x, y, c)

    # Internal curved cloud-puff crease valleys separating the 3 rounded lobes
    cleft_creases = [
        (7, 3, storm[0]), (7, 4, storm[1]), (8, 5, storm[2]), (8, 6, storm[2]),
        (15, 3, storm[0]), (15, 4, storm[1]), (14, 5, storm[2]), (14, 6, storm[2]),
    ]
    for cx_p, cy_p, cc in cleft_creases:
        if (cx_p, cy_p) in top_mask:
            px(img, cx_p, cy_p, cc)

    # 5. Silver zigzag nozzle attached to the right end (x=20..31, y=3..12)
    # Each tuple: (x, y_top_outline, [inner_shades_top_to_bottom], y_bot_outline)
    nozzle_cols = [
        # Stout silver mounting collar clamping onto right side of bellows
        (20, 5, [silver[6], silver[5], silver[4], silver[3], silver[1]], 11),
        (21, 5, [silver[6], silver[5], silver[3], silver[2]], 10),
        # Zig 1: shoots UP-RIGHT to high peak at x=24
        (22, 5, [silver[6], silver[4], silver[2]], 9),
        (23, 4, [silver[6], silver[5], silver[2]], 8),
        (24, 3, [silver[6], silver[5], silver[3], silver[1]], 8),
        # Zag 2: steps SHARPLY DOWN-RIGHT to low elbow at x=26
        (25, 5, [silver[5], silver[4], silver[3], silver[1]], 10),
        (26, 7, [silver[6], silver[5], silver[3], silver[1]], 12),
        # Zig 3: shoots UP-RIGHT to sharp tapered nozzle spout at x=30..31
        (27, 6, [silver[6], silver[4], silver[2]], 10),
        (28, 5, [silver[6], silver[4], silver[2]], 9),
        (29, 4, [silver[6], silver[3], silver[1]], 8),
        (30, 4, [silver[6], silver[3]], 7),
    ]

    for nx_c, yt, inner_cols, yb in nozzle_cols:
        px(img, nx_c, yt, silver[0])
        for idx_c, col_c in enumerate(inner_cols):
            px(img, nx_c, yt + 1 + idx_c, col_c)
        px(img, nx_c, yb, silver[0])

    # Tapered lightning tip cap at x=31
    px(img, 31, 5, silver[0])
    # Side outline closure on the vertical zigzag step faces so no silver leaks un-outlined
    px(img, 19, 6, silver[0])
    px(img, 19, 10, silver[0])
    px(img, 23, 3, silver[0])
    px(img, 25, 4, silver[0])
    px(img, 24, 9, silver[0])
    px(img, 25, 11, silver[0])
    px(img, 27, 11, silver[0])
    px(img, 26, 6, silver[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-moonbite-cushion", (32, 16), draw_moonbite_cushion()),
        ("fa-self-knitting-basket", (32, 32), draw_self_knitting_basket()),
        ("fa-storm-cloud-bellows", (32, 16), draw_storm_cloud_bellows()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()