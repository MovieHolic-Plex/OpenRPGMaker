import math
import os
import pathlib
import random
import sys
from PIL import Image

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


def set_px(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def draw_line_masked(px, x0, y0, x1, y1, color, mask):
    steps = max(int(math.ceil(max(abs(x1 - x0), abs(y1 - y0)))) * 2, 1)
    for i in range(steps + 1):
        t = i / steps
        xi = int(round(x0 + (x1 - x0) * t))
        yi = int(round(y0 + (y1 - y0) * t))
        if 0 <= xi < 32 and 0 <= yi < 32 and mask[yi][xi]:
            px[xi, yi] = color


def draw_shell_book_cradle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    maple = PAL["maple"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow on the ground under feet and low stand arch
    for x in range(11, 21):
        set_px(px, x, 28, pavement[1])
    for x in range(6, 26):
        if 7 <= x <= 10 or 21 <= x <= 24:
            set_px(px, x, 29, pavement[0])
        else:
            set_px(px, x, 29, pavement[1])
    set_px(px, 8, 28, pavement[0])
    set_px(px, 9, 28, pavement[0])
    set_px(px, 22, 28, pavement[0])
    set_px(px, 23, 28, pavement[0])

    # 2. Short plain wooden block feet
    # Left foot (x=7..10, y=24..28)
    for y in range(24, 29):
        for x in range(7, 11):
            if x in (7, 10) or y == 28:
                set_px(px, x, y, wood[0])
            elif y <= 25:
                set_px(px, x, y, wood[3] if x == 8 else wood[2])
            else:
                set_px(px, x, y, wood[5] if x == 8 else wood[3])

    # Right foot (x=21..24, y=24..28)
    for y in range(24, 29):
        for x in range(21, 25):
            if x in (21, 24) or y == 28:
                set_px(px, x, y, wood[0])
            elif y <= 25:
                set_px(px, x, y, wood[2] if x == 22 else wood[1])
            else:
                set_px(px, x, y, wood[4] if x == 22 else wood[2])

    # 3. Tall scalloped upper walnut shell half fanning out behind the book
    # 5 broad rounded scallop ribs spanning [-60 deg, +60 deg] from hinge (15.5, 18.5)
    hx, hy = 15.5, 18.5
    upper_mask = [[False] * 32 for _ in range(32)]
    upper_info = {}

    for y in range(1, 16):
        for x in range(2, 30):
            dx = x - hx
            dy = hy - y
            if dy <= 0:
                continue
            theta = math.degrees(math.atan2(dx, dy))
            if abs(theta) <= 60.0:
                u = ((theta + 60.0) % 24.0) / 24.0
                base_r = 14.6 - 1.4 * ((abs(theta) / 60.0) ** 1.6)
                lobe_r = 2.2 * (math.sin(math.pi * u) ** 0.85)
                max_r = base_r + lobe_r
                r = math.hypot(dx, dy)
                if r <= max_r:
                    upper_mask[y][x] = True
                    upper_info[(x, y)] = (theta, u, r, max_r)

    upper_interior = [[False] * 32 for _ in range(32)]
    for y in range(1, 16):
        for x in range(2, 30):
            if not upper_mask[y][x]:
                continue
            is_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if ny <= 15 and (nx < 0 or nx >= 32 or ny < 0 or not upper_mask[ny][nx]):
                    is_border = True
                    break
            if is_border:
                set_px(px, x, y, wood[0])
            else:
                upper_interior[y][x] = True
                theta, u, r, max_r = upper_info[(x, y)]
                # Top-left directional light + individual convex rib shading
                global_light = -0.36 * (theta / 60.0) + 0.22 * ((15.0 - y) / 13.0)
                rib_convex = 0.42 * math.sin(math.pi * min(1.0, max(0.0, 0.12 + 0.78 * (1.0 - u))))
                val = 3.1 + global_light * 2.1 + rib_convex * 2.1
                if max_r - r <= 1.25:
                    # 3/4 upper carved rim bevel catching light
                    shade = 6 if theta < 18.0 else 5
                    set_px(px, x, y, cedar[5] if (theta < -8.0 and shade == 6) else wood[shade])
                else:
                    idx = max(2, min(6, int(round(val))))
                    set_px(px, x, y, wood[idx])

    # Crisp radiating carved grooves between the 5 upper scallop ribs
    for g_deg in (-36.0, -12.0, 12.0, 36.0):
        rad = math.radians(g_deg)
        x_start = hx + 4.5 * math.sin(rad)
        y_start = hy - 4.5 * math.cos(rad)
        x_end = hx + 14.3 * math.sin(rad)
        y_end = hy - 14.3 * math.cos(rad)
        groove_col = wood[2] if g_deg < 0 else wood[1]
        draw_line_masked(px, x_start, y_start, x_end, y_end, groove_col, upper_interior)

    # 4. Lower half of the carved scallop shell opening forward in 3/4 view
    hx_l, hy_l = 15.5, 16.5
    lower_mask = [[False] * 32 for _ in range(32)]
    lower_info = {}

    for y in range(18, 28):
        for x in range(2, 30):
            dx = x - hx_l
            dy_s = (y - hy_l) * 1.65
            if dy_s <= 0:
                continue
            theta = math.degrees(math.atan2(dx, dy_s))
            if abs(theta) <= 66.0:
                u = ((theta + 66.0) % 26.4) / 26.4
                base_r = 14.4 - 0.8 * ((abs(theta) / 66.0) ** 1.5)
                lobe_r = 1.85 * (math.sin(math.pi * u) ** 0.85)
                max_r = base_r + lobe_r
                r = math.hypot(dx, dy_s)
                if r <= max_r:
                    lower_mask[y][x] = True
                    lower_info[(x, y)] = (theta, u, r, max_r)

    lower_interior = [[False] * 32 for _ in range(32)]
    for y in range(18, 28):
        for x in range(2, 30):
            if not lower_mask[y][x]:
                continue
            is_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if ny >= 18 and (nx < 0 or nx >= 32 or ny >= 32 or not lower_mask[ny][nx]):
                    is_border = True
                    break
            if is_border:
                set_px(px, x, y, wood[0])
            else:
                lower_interior[y][x] = True
                theta, u, r, max_r = lower_info[(x, y)]
                if y <= 21 and (x <= 5 or x >= 26):
                    # Concave open shell ears flanking the book
                    set_px(px, x, y, wood[5] if x <= 5 else wood[3])
                else:
                    global_light = -0.38 * (theta / 66.0) + 0.18 * ((25.0 - y) / 5.0)
                    rib_convex = 0.42 * math.sin(math.pi * min(1.0, max(0.0, 0.12 + 0.78 * (1.0 - u))))
                    val = 2.8 + global_light * 2.0 + rib_convex * 2.0
                    if y in (22, 23) and max_r - r > 1.6 and theta < 24.0:
                        idx = min(6, max(4, int(round(val)) + 1))
                    else:
                        idx = max(1, min(5, int(round(val))))
                    set_px(px, x, y, wood[idx])

    # Radiating carved ridges/grooves across the lower shell front half
    for g_deg in (-39.6, -13.2, 13.2, 39.6):
        rad = math.radians(g_deg)
        x_start = hx_l + 7.0 * math.sin(rad)
        y_start = hy_l + (7.0 * math.cos(rad)) / 1.65
        x_end = hx_l + 14.2 * math.sin(rad)
        y_end = hy_l + (14.2 * math.cos(rad)) / 1.65
        draw_line_masked(px, x_start, y_start, x_end, y_end, wood[1], lower_interior)

    # Dark recessed hollow inside the cradle directly around the book edges
    for y in range(19, 22):
        if lower_interior[y][4]:
            set_px(px, 4, y, wood[2])
        if lower_interior[y][27]:
            set_px(px, 27, y, wood[1])

    # 5. Open folio book resting between the two shell halves (x=5..26, y=10..22)
    def page_arch(col):
        if col in (6, 7, 14, 17, 24, 25):
            return 0
        if 8 <= col <= 13 or 18 <= col <= 23:
            return -1
        return 1  # Spine gutter dip at x=15, 16

    # Burgundy hardcover binding boards peeking outside the pages
    for y in range(12, 22):
        set_px(px, 5, y, maple[0] if y in (12, 21) else maple[3])
        set_px(px, 26, y, maple[0] if y in (12, 21) else maple[2])

    for x in range(6, 26):
        a = page_arch(x)
        top_y = 12 + a
        bot_y = 18 + a

        # Dark cream outline separating page top from walnut shell backrest
        set_px(px, x, top_y - 1, cream[0])

        # Open cream page top plane
        for y in range(top_y, bot_y + 1):
            if x == 15:
                col = cream[2]
            elif x == 16:
                col = cream[3]
            elif x < 15:
                if x == 6 or x == 14 or y == bot_y:
                    col = cream[5]
                else:
                    col = cream[6]
            else:
                if x >= 23 or y == bot_y:
                    col = cream[4]
                else:
                    col = cream[5]
            set_px(px, x, y, col)

        # Front stacked page-block thickness (2px deep gull-wing curve)
        if x in (15, 16):
            set_px(px, x, bot_y + 1, cream[1])
            set_px(px, x, bot_y + 2, cream[2])
        elif x < 15:
            set_px(px, x, bot_y + 1, cream[3])
            set_px(px, x, bot_y + 2, cream[4])
        else:
            set_px(px, x, bot_y + 1, cream[2])
            set_px(px, x, bot_y + 2, cream[3])

        # Lower book cover edge resting in the walnut cradle
        set_px(px, x, bot_y + 3, maple[2] if x < 16 else maple[1])
        set_px(px, x, bot_y + 4, maple[0])

    # Rubricated initial & horizontal text lines following page curvature
    set_px(px, 8, 12, maple[4])
    set_px(px, 9, 12, maple[3])
    set_px(px, 8, 13, maple[3])
    set_px(px, 9, 13, maple[2])

    for x in range(11, 14):
        set_px(px, x, 13 + page_arch(x), cream[2])
    for x in range(8, 14):
        set_px(px, x, 15 + page_arch(x), cream[3] if x % 2 == 0 else cream[2])
        set_px(px, x, 17 + page_arch(x), cream[2] if x % 2 == 0 else cream[3])

    for x in range(18, 24):
        set_px(px, x, 13 + page_arch(x), cream[2])
        set_px(px, x, 15 + page_arch(x), cream[2] if x % 2 == 0 else cream[3])
    for x in range(18, 23):
        set_px(px, x, 17 + page_arch(x), cream[2])

    # Small crimson silk bookmark ribbon hanging over center gutter
    set_px(px, 15, 21, maple[4])
    set_px(px, 15, 22, maple[3])
    set_px(px, 15, 23, maple[0])

    return img


def draw_upright_spool(px, x0, y0, y_bottom, thread_ramp, bright_shift=0):
    cedar = PAL["cedar"]

    # Top wooden flange (8px wide: x0..x0+7, 4px tall: y0..y0+3) in 3/4 view
    for dx in range(1, 7):
        set_px(px, x0 + dx, y0, cedar[0])

    row1 = [cedar[0], cedar[6], cedar[5], cedar[0], cedar[1], cedar[4], cedar[3], cedar[0]]
    row2 = [cedar[0], cedar[5], cedar[6], cedar[5], cedar[4], cedar[3], cedar[2], cedar[0]]
    row3 = [cedar[0], cedar[2], cedar[3], cedar[3], cedar[2], cedar[1], cedar[1], cedar[0]]

    for dx in range(8):
        set_px(px, x0 + dx, y0 + 1, row1[dx])
        set_px(px, x0 + dx, y0 + 2, row2[dx])
        set_px(px, x0 + dx, y0 + 3, row3[dx])

    # Wound colored thread barrel (6px wide: x0+1..x0+6, inset 1px under flange)
    s = bright_shift
    for y in range(y0 + 4, y_bottom + 1):
        set_px(px, x0 + 1, y, thread_ramp[0])
        set_px(px, x0 + 6, y, thread_ramp[0])
        if y == y0 + 4:
            shades = [thread_ramp[2 + s], thread_ramp[3 + s], thread_ramp[2 + s], thread_ramp[1 + s]]
        elif (y - y0) % 2 == 1:
            shades = [thread_ramp[4 + s], thread_ramp[5 + s], thread_ramp[3 + s], thread_ramp[2 + s]]
        else:
            shades = [thread_ramp[3 + s], thread_ramp[4 + s], thread_ramp[4 + s], thread_ramp[1 + s]]
        for i in range(4):
            set_px(px, x0 + 2 + i, y, shades[i])


def draw_bookbinder_thread_basket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow beneath round basket base
    for x in range(8, 24):
        set_px(px, x, 30, pavement[1] if x in (8, 9, 22, 23) else pavement[0])
    for x in range(6, 26):
        set_px(px, x, 29, pavement[1] if x in (6, 7, 24, 25) else pavement[0])

    # 2. Back rim and dark interior cavity of the round basket
    for y in range(11, 21):
        for x in range(1, 31):
            nx = (x - 15.5) / 14.5
            ny = (y - 15.8) / 4.6
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.84:
                    set_px(px, x, y, wood[0])
                elif d2 >= 0.68:
                    set_px(px, x, y, wood[4] if x < 16 else wood[2])
                else:
                    set_px(px, x, y, darkwood[1] if x < 10 else darkwood[0])

    # 3. Five upright spools of thread in 5 distinct colors (3 back, 2 front)
    draw_upright_spool(px, 12, 3, 20, PAL["blue"], bright_shift=0)
    draw_upright_spool(px, 2, 6, 19, PAL["red"], bright_shift=0)
    draw_upright_spool(px, 22, 6, 19, PAL["green"], bright_shift=0)
    draw_upright_spool(px, 7, 10, 21, PAL["cream"], bright_shift=1)
    draw_upright_spool(px, 17, 10, 21, PAL["yellow"], bright_shift=0)

    # 4. Front wall and braided rim of the round woven wicker basket
    row_bounds = {
        16: (1, 30),
        17: (1, 30),
        18: (1, 30),
        19: (1, 30),
        20: (2, 29),
        21: (2, 29),
        22: (2, 29),
        23: (3, 28),
        24: (3, 28),
        25: (4, 27),
        26: (5, 26),
        27: (6, 25),
        28: (8, 23),
        29: (11, 20),
    }

    def rim_top(col):
        if col in (1, 2, 29, 30):
            return 16
        if col in (3, 4, 27, 28):
            return 17
        if col in (5, 6, 7, 24, 25, 26):
            return 18
        if col in (8, 9, 10, 11, 20, 21, 22, 23):
            return 19
        return 20

    basket_mask = [[False] * 32 for _ in range(32)]
    for y, (xmin, xmax) in row_bounds.items():
        for x in range(xmin, xmax + 1):
            if y >= rim_top(x):
                basket_mask[y][x] = True

    for y, (xmin, xmax) in row_bounds.items():
        for x in range(xmin, xmax + 1):
            if not basket_mask[y][x]:
                continue
            rt = rim_top(x)
            is_outer = (
                x == xmin
                or x == xmax
                or y == 29
                or not basket_mask[y + 1][x]
                or y == rt
            )
            if is_outer:
                set_px(px, x, y, wood[0])
                continue

            # Cylindrical top-left lighting across the round basket
            nx = (x - 15.5) / 14.5
            ny = (y - 21.0) / 8.0
            if nx < -0.28:
                base = 5
            elif nx <= 0.22:
                base = 4
            elif nx <= 0.62:
                base = 3
            else:
                base = 2
            if ny > 0.72:
                base = max(1, base - 1)

            if y in (rt + 1, rt + 2):
                # Rolled braided wicker rim
                twist = (x + y) % 3
                if twist == 0:
                    idx = max(1, base - 2)
                elif y == rt + 1:
                    idx = min(6, base + 1)
                else:
                    idx = base
                set_px(px, x, y, wood[idx])
            elif y == rt + 3:
                # Recessed shadow crease directly under rolled rim
                set_px(px, x, y, wood[max(1, base - 2)])
            else:
                # Over-under woven wicker reed pattern
                band = (y - 20) // 2
                sub = (y - 20) % 2
                cell = (x + band * 2) % 4
                if cell == 0:
                    idx = max(1, base - 1)
                elif cell in (1, 2):
                    idx = min(6, base + 1) if sub == 0 else base
                else:
                    idx = base if sub == 0 else max(1, base - 1)
                set_px(px, x, y, wood[idx])

    # 5. Big curved steel bookbinder's needle stuck into the green back-right spool
    needle_core = {
        # Eye head at top-left of arc (around dark eye slot at (19, 3))
        (19, 2): steel[6],
        (20, 2): steel[6],
        (18, 3): steel[5],
        (20, 3): steel[5],
        (18, 4): steel[4],
        (19, 4): steel[4],
        # Smooth semicircular steel shaft arcing right and down into spool thread
        (21, 2): steel[6],
        (22, 2): steel[6],
        (23, 2): steel[5],
        (24, 2): steel[5],
        (25, 3): steel[6],
        (26, 3): steel[5],
        (27, 4): steel[5],
        (28, 5): steel[5],
        (29, 6): steel[4],
        (29, 7): steel[4],
        (29, 8): steel[4],
        (28, 9): steel[4],
        (27, 10): steel[4],
        (26, 11): steel[5],
        (25, 12): steel[6],
        (24, 13): steel[6],
    }

    # Needle eye slot
    set_px(px, 19, 3, steel[0])

    # Steel outline around curved needle shaft (stopping cleanly where tip pierces thread)
    for (cx, cy) in needle_core:
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if (nx, ny) in needle_core or (nx, ny) == (19, 3):
                continue
            if ny >= 13 and nx <= 25:
                continue
            set_px(px, nx, ny, steel[0])

    for (cx, cy), col in needle_core.items():
        set_px(px, cx, cy, col)

    # Thread pinch shadow right where the sharp needle point pierces the green thread
    set_px(px, 23, 13, PAL["green"][1])
    set_px(px, 24, 14, PAL["green"][0])

    return img


def validate_image(img, sprite_id):
    if img.mode != "RGBA":
        raise RuntimeError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise RuntimeError(f"{sprite_id}: image size must be (32, 32), got {img.size}")
    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise RuntimeError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise RuntimeError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-library-shell-book-cradle": draw_shell_book_cradle(),
        "fa-library-bookbinder-thread-basket": draw_bookbinder_thread_basket(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()