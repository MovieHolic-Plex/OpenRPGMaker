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
CLEAR = (0, 0, 0, 0)


def put(img, x, y, col):
    if 0 <= x < 32 and 0 <= y < 32:
        img.putpixel((x, y), col)


def hspan(img, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def draw_contact_shadow(img, cx, cy, rx, ry):
    for y in range(32):
        for x in range(32):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.55:
                put(img, x, y, PAL["asphalt"][0])
            elif d <= 1.0:
                put(img, x, y, PAL["pavement"][0])


def draw_wind_up_cloud_clock():
    img = Image.new("RGBA", (32, 32), CLEAR)
    blue = PAL["blue"]
    cw = PAL["coolwhite"]
    yel = PAL["yellow"]
    crm = PAL["cream"]
    ink = PAL["ink"]

    # Grounded contact shadow beneath the plump cloud and two brass feet
    draw_contact_shadow(img, 12.2, 29.0, 9.5, 1.8)

    # 1. Oversized butterfly-shaped brass winding key projecting from right side
    # Horizontal axle / stem & socket collar (x=21..26, y=13..18)
    for y in range(14, 18):
        for x in range(21, 27):
            if y in (14, 17):
                put(img, x, y, yel[0])
            elif y == 15:
                put(img, x, y, yel[4] if x < 25 else yel[3])
            else:
                put(img, x, y, yel[2] if x < 25 else yel[1])
    put(img, 27, 15, yel[0])
    put(img, 27, 16, yel[0])

    # Upper butterfly wing lobe (x=23..30, y=7..14) with 3/4 top rim & cutout loop
    hspan(img, 25, 29, 7, yel[0])
    put(img, 24, 8, yel[0])
    hspan(img, 25, 28, 8, yel[5])
    put(img, 29, 8, yel[4])
    put(img, 30, 8, yel[0])

    put(img, 23, 9, yel[0])
    put(img, 24, 9, yel[5])
    hspan(img, 25, 28, 9, yel[4])
    put(img, 29, 9, yel[3])
    put(img, 30, 9, yel[0])

    put(img, 23, 10, yel[0])
    put(img, 24, 10, yel[4])
    hspan(img, 25, 28, 10, yel[0])
    put(img, 29, 10, yel[3])
    put(img, 30, 10, yel[0])

    for y, c_left, c_right in ((11, yel[4], yel[3]), (12, yel[3], yel[2])):
        put(img, 23, y, yel[0])
        put(img, 24, y, c_left)
        put(img, 25, y, yel[0])
        put(img, 26, y, CLEAR)
        put(img, 27, y, CLEAR)
        put(img, 28, y, yel[0])
        put(img, 29, y, c_right)
        put(img, 30, y, yel[0])

    put(img, 23, 13, yel[0])
    put(img, 24, 13, yel[3])
    hspan(img, 25, 28, 13, yel[0])
    put(img, 29, 13, yel[2])
    put(img, 30, 13, yel[0])

    put(img, 24, 14, yel[0])
    hspan(img, 25, 27, 14, yel[3])
    put(img, 28, 14, yel[2])
    put(img, 29, 14, yel[0])

    # Lower butterfly wing lobe (x=23..30, y=17..24) with cutout loop
    put(img, 24, 17, yel[0])
    hspan(img, 25, 27, 17, yel[3])
    put(img, 28, 17, yel[1])
    put(img, 29, 17, yel[0])

    put(img, 23, 18, yel[0])
    put(img, 24, 18, yel[3])
    hspan(img, 25, 28, 18, yel[0])
    put(img, 29, 18, yel[2])
    put(img, 30, 18, yel[0])

    for y, c_left, c_right in ((19, yel[3], yel[2]), (20, yel[2], yel[1])):
        put(img, 23, y, yel[0])
        put(img, 24, y, c_left)
        put(img, 25, y, yel[0])
        put(img, 26, y, CLEAR)
        put(img, 27, y, CLEAR)
        put(img, 28, y, yel[0])
        put(img, 29, y, c_right)
        put(img, 30, y, yel[0])

    put(img, 23, 21, yel[0])
    put(img, 24, 21, yel[2])
    hspan(img, 25, 28, 21, yel[0])
    put(img, 29, 21, yel[1])
    put(img, 30, 21, yel[0])

    put(img, 23, 22, yel[0])
    put(img, 24, 22, yel[3])
    hspan(img, 25, 27, 22, yel[4])
    put(img, 28, 22, yel[2])
    put(img, 29, 22, yel[1])
    put(img, 30, 22, yel[0])

    put(img, 24, 23, yel[0])
    hspan(img, 25, 27, 23, yel[2])
    put(img, 28, 23, yel[1])
    put(img, 29, 23, yel[0])
    hspan(img, 25, 28, 24, yel[0])

    # 2. Plump blue cloud body (x=2..22, y=3..25)
    puffs = [
        (12.0, 7.6, 5.6, 4.6),   # Top crown puff
        (7.0, 10.2, 4.4, 3.8),   # Top-left puff
        (17.2, 10.2, 4.4, 3.8),  # Top-right puff
        (5.6, 16.0, 4.0, 4.8),   # Mid-left cheek puff
        (18.6, 16.0, 4.0, 4.8),  # Mid-right cheek puff
        (12.1, 17.4, 8.3, 7.8),  # Plump central belly
        (7.6, 21.2, 4.6, 4.1),   # Lower-left lobe
        (16.6, 21.2, 4.6, 4.1),  # Lower-right lobe
    ]

    def in_cloud(x, y):
        for cx, cy, rx, ry in puffs:
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                return True
        return False

    cloud_mask = {(x, y) for y in range(32) for x in range(32) if in_cloud(x, y)}

    for (x, y) in cloud_mask:
        is_edge = any(
            (x + dx, y + dy) not in cloud_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, blue[0])
            continue

        # 3/4 Top plane (y <= 11, ~38% of cloud height) vs front plump belly
        if y <= 11:
            d_top_c = ((x - 11.2) / 3.8) ** 2 + ((y - 6.0) / 2.2) ** 2
            d_top_l = ((x - 6.3) / 2.5) ** 2 + ((y - 8.8) / 1.8) ** 2
            d_top_r = ((x - 16.8) / 2.3) ** 2 + ((y - 8.8) / 1.6) ** 2
            if d_top_c <= 0.42 or d_top_l <= 0.35:
                col = cw[4]
            elif d_top_c <= 1.0 or d_top_l <= 1.0 or d_top_r <= 0.85:
                col = blue[5]
            elif y == 11 and (x <= 7 or x >= 17):
                # Billowy 3/4 puff overhang crease separating top plane from front face
                col = blue[3]
            else:
                col = blue[4]
        else:
            # Front belly shaded from top-left to bottom-right
            shade = 0.55 * ((x - 12.0) / 9.5) + 0.65 * ((y - 16.5) / 8.5)
            if ((x - 4.8) / 2.0) ** 2 + ((y - 14.5) / 2.2) ** 2 <= 0.8:
                col = blue[5]
            elif shade < -0.22:
                col = blue[4]
            elif shade < 0.22:
                col = blue[3]
            elif shade < 0.58:
                col = blue[2]
            else:
                col = blue[1]
        put(img, x, y, col)

    # Brass collar ring where key meets right cheek of cloud
    put(img, 22, 13, yel[0])
    put(img, 22, 14, yel[5])
    put(img, 22, 15, yel[4])
    put(img, 22, 16, yel[2])
    put(img, 22, 17, yel[1])
    put(img, 22, 18, yel[0])

    # Extra crisp top-plane puff overlap creases so 3/4 cloud roof reads clearly
    for px, py, pc in (
        (8, 10, blue[5]), (9, 11, blue[5]), (10, 11, blue[4]),
        (8, 11, blue[3]), (15, 11, blue[3]), (16, 10, blue[4]),
    ):
        if (px, py) in cloud_mask:
            put(img, px, py, pc)

    # 3. Two chunky 3/4 brass feet beneath the cloud (left x=5..10, right x=14..19, y=24..29)
    def draw_brass_foot(x0, bias):
        foot_rows = [
            (24, 1, 4),
            (25, 0, 5),
            (26, 0, 5),
            (27, 0, 5),
            (28, 0, 5),
            (29, 1, 4),
        ]
        fmask = set()
        for ry, dx0, dx1 in foot_rows:
            for rx in range(x0 + dx0, x0 + dx1 + 1):
                fmask.add((rx, ry))
        for (fx, fy) in fmask:
            edge = any(
                (fx + dx, fy + dy) not in fmask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if edge:
                put(img, fx, fy, yel[0])
            else:
                lx = fx - x0
                ly = fy - 24
                val = lx + ly + bias
                if val <= 2:
                    put(img, fx, fy, yel[5])
                elif val == 3:
                    put(img, fx, fy, yel[4])
                elif val == 4:
                    put(img, fx, fy, yel[3])
                elif val == 5:
                    put(img, fx, fy, yel[2])
                else:
                    put(img, fx, fy, yel[1])

    draw_brass_foot(5, 0)
    draw_brass_foot(14, 1)

    # 4. Round cream dial set into front belly (centered at x=12, y=17)
    for y in range(11, 24):
        for x in range(6, 19):
            dx = x - 12
            dy = y - 17
            d2 = dx * dx + dy * dy
            if d2 <= 13:
                # 7x7 round cream clock face
                if dy == -3 or (dx == -3 and dy <= 0):
                    col = crm[2] if (dx + dy <= -4) else crm[3]
                elif dx + dy >= 2:
                    col = crm[6]
                else:
                    col = crm[5]
                put(img, x, y, col)
            elif d2 <= 20:
                # Gleaming 3/4 brass bezel
                if dx + dy <= -3:
                    put(img, x, y, yel[5])
                elif dx + dy < 0:
                    put(img, x, y, yel[4])
                elif dx + dy == 0:
                    put(img, x, y, yel[3])
                elif dx + dy <= 3:
                    put(img, x, y, yel[2])
                else:
                    put(img, x, y, yel[1])
            elif d2 <= 29:
                # Brass bezel dark outline
                put(img, x, y, yel[0])

    # Dial cardinal ticks & hands
    put(img, 12, 14, crm[0])
    put(img, 12, 20, crm[0])
    put(img, 9, 17, crm[0])
    put(img, 15, 17, crm[0])

    # Hands (12:20 / 2:00 read) + brass center pin
    put(img, 12, 15, ink[0])
    put(img, 12, 16, ink[0])
    put(img, 13, 17, ink[0])
    put(img, 14, 18, ink[0])
    put(img, 12, 17, yel[2])

    return img


def draw_paper_fan_spell_seat():
    img = Image.new("RGBA", (32, 32), CLEAR)
    ink = PAL["ink"]
    con = PAL["concrete"]
    nav = PAL["navy"]
    wht = PAL["white"]
    yel = PAL["yellow"]
    pnk = PAL["pink"]

    # Grounded contact shadow beneath flared fan-pleat skirt
    draw_contact_shadow(img, 15.5, 28.0, 12.6, 2.2)

    # 1. Deep accordion fan pleats flaring from waist (y=14) into gold-edged base (y=24..28)
    top_pts = [
        (8.0, 14.0),
        (10.0, 14.0),
        (12.0, 14.0),
        (14.0, 14.0),
        (16.0, 14.0),
        (18.0, 14.0),
        (20.0, 14.0),
        (22.0, 14.0),
        (23.5, 14.0),
    ]
    bot_pts = [
        (3.0, 24.0),   # i=0 outer left valley
        (6.0, 27.0),   # i=1 ridge 1
        (9.0, 25.0),   # i=2 valley 1
        (13.0, 28.0),  # i=3 ridge 2
        (16.0, 26.0),  # i=4 center valley
        (19.0, 28.0),  # i=5 ridge 3
        (22.0, 25.0),  # i=6 valley 3
        (25.0, 27.0),  # i=7 ridge 4
        (28.0, 24.0),  # i=8 outer right valley
    ]

    # Per-facet violet shading: even facets face top-left light, odd facets face right shadow
    facet_styles = [
        (nav[5], nav[4], wht[2], True),   # f=0 left lit pleat
        (ink[2], ink[1], con[1], False),  # f=1 left shaded pleat
        (wht[1], nav[5], wht[2], True),   # f=2 front-left bright pleat
        (ink[2], ink[1], ink[2], False),  # f=3 center shaded pleat
        (nav[4], nav[3], nav[5], True),   # f=4 front-right lit pleat
        (ink[1], ink[0], ink[2], False),  # f=5 right-mid shaded pleat
        (nav[3], nav[2], nav[4], True),   # f=6 right lit pleat
        (ink[1], ink[0], ink[1], False),  # f=7 far-right deep shadow pleat
    ]

    for y in range(14, 29):
        for f in range(8):
            tx0, ty0 = top_pts[f]
            bx0, by0 = bot_pts[f]
            tx1, ty1 = top_pts[f + 1]
            bx1, by1 = bot_pts[f + 1]

            t0 = (y - ty0) / (by0 - ty0) if by0 != ty0 else 1.0
            t1 = (y - ty1) / (by1 - ty1) if by1 != ty1 else 1.0
            xl = tx0 + (bx0 - tx0) * t0
            xr = tx1 + (bx1 - tx1) * t1

            ix0 = int(math.ceil(xl - 0.01))
            ix1 = int(math.floor(xr + 0.01))
            main_c, under_c, ridge_c, is_lit = facet_styles[f]

            for x in range(ix0, ix1 + 1):
                # Interpolate exact zig-zag bottom hem height at column x
                if abs(bx1 - bx0) > 0.01:
                    u = max(0.0, min(1.0, (x - bx0) / (bx1 - bx0)))
                else:
                    u = 0.5
                y_hem = int(round(by0 + (by1 - by0) * u))
                if y > y_hem:
                    continue

                # Outer left & right paper silhouette outline in darkest violet ramp shade
                if (f == 0 and x == ix0) or (f == 7 and x == ix1):
                    if y >= y_hem - 1:
                        put(img, x, y, yel[0])
                    else:
                        put(img, x, y, ink[0])
                    continue

                # Gleaming 2-3px gold-edged zig-zag pleated base
                if y == y_hem:
                    put(img, x, y, yel[0])
                elif y == y_hem - 1:
                    if is_lit:
                        if x == ix1 and f in (0, 2, 4):
                            put(img, x, y, yel[5])
                        elif f < 6:
                            put(img, x, y, yel[4])
                        else:
                            put(img, x, y, yel[3])
                    else:
                        put(img, x, y, yel[2] if f < 5 else yel[1])
                elif y == y_hem - 2:
                    if is_lit:
                        put(img, x, y, yel[3] if f < 6 else yel[2])
                    else:
                        put(img, x, y, yel[1] if f < 5 else yel[0])
                else:
                    # Deep violet paper accordion folds with cast shadow under seat overhang
                    if y <= 16:
                        put(img, x, y, under_c)
                    elif is_lit and x == ix1:
                        put(img, x, y, ridge_c)
                    elif not is_lit and x == ix1 and f < 7:
                        put(img, x, y, ink[1] if f < 4 else ink[0])
                    else:
                        put(img, x, y, main_c)

    # 2. Broad hexagonal folded paper top seat (y=3..13, 11px tall = ~42% of object height)
    def hex_bounds(y):
        if 3 <= y <= 8:
            d = y - 3
            return 9 - d, 22 + d
        if 8 < y <= 13:
            d = y - 8
            return 4 + d, 27 - d
        return 1, 0

    # Front 2px stiff folded cardstock rim overhang (y+1 and y+2 below front 3 edges)
    for y in range(8, 14):
        xl, xr = hex_bounds(y)
        if y == 8:
            edges = [(xl, "L"), (xr, "R")]
        elif y < 13:
            edges = [(xl, "L"), (xr, "R")]
        else:
            edges = [(x, "F") for x in range(xl, xr + 1)]
        for x, side in edges:
            if side == "L":
                c_lip = nav[5]
            elif side == "F":
                c_lip = nav[3] if x <= 16 else con[1]
            else:
                c_lip = ink[2]
            put(img, x, y + 1, ink[0] if x in (4, 27) else c_lip)
            put(img, x, y + 2, ink[0])

    # Top hexagonal plane divided into 6 subtle radial origami paper facets
    cx_h, cy_h = 15.5, 8.0
    for y in range(3, 14):
        xl, xr = hex_bounds(y)
        for x in range(xl, xr + 1):
            # Perimeter outline and crisp folded front highlight rim
            if y == 3 or (y <= 8 and (x == xl or x == xr)):
                put(img, x, y, ink[0])
                continue
            if y == 13 or (y > 8 and (x == xl or x == xr)):
                if x <= 15:
                    put(img, x, y, wht[3] if x < 10 else wht[2])
                elif x <= 22:
                    put(img, x, y, wht[1])
                else:
                    put(img, x, y, ink[0] if x == 27 else nav[4])
                continue

            ang = math.degrees(math.atan2(y - cy_h, x - cx_h))
            if -155 <= ang < -90:
                col = wht[2]
            elif -90 <= ang < -25:
                col = nav[5]
            elif -25 <= ang < 30:
                col = nav[4]
            elif 30 <= ang < 90:
                col = wht[0]
            elif 90 <= ang < 150:
                col = nav[5]
            else:
                col = wht[2]
            put(img, x, y, col)

    # Radial origami fold creases from center to the 6 hexagon vertices
    draw = ImageDraw.Draw(img)
    draw.line([(10, 4), (14, 7)], fill=wht[3])
    draw.line([(21, 4), (17, 7)], fill=nav[3])
    draw.line([(5, 8), (13, 8)], fill=wht[3])
    draw.line([(18, 8), (26, 8)], fill=nav[3])
    draw.line([(10, 12), (14, 9)], fill=wht[2])
    draw.line([(21, 12), (17, 9)], fill=ink[2])

    # Golden arcane spell-seat sigil embossed on center of violet hexagonal top
    sigil_ring = [
        (14, 6), (15, 6), (16, 6), (17, 6),
        (12, 7), (13, 7), (18, 7), (19, 7),
        (12, 8), (19, 8),
        (12, 9), (13, 9), (18, 9), (19, 9),
        (14, 10), (15, 10), (16, 10), (17, 10),
    ]
    for sx, sy in sigil_ring:
        put(img, sx, sy, yel[4] if (sx + sy) <= 23 else yel[3])
    for sx, sy in ((14, 8), (17, 8), (15, 7), (16, 9)):
        put(img, sx, sy, pnk[2])
    put(img, 15, 8, yel[5])
    put(img, 16, 8, yel[4])

    return img


def draw_moon_shell_postbox():
    img = Image.new("RGBA", (32, 32), CLEAR)
    stl = PAL["steel"]
    cw = PAL["coolwhite"]
    nav = PAL["navy"]

    # Grounded contact shadow under squat navy pedestal foot
    draw_contact_shadow(img, 14.5, 29.0, 9.6, 1.7)

    # 1. Squat navy foot supporting the round spiral shell (x=6..23, y=22..29)
    foot_spans = {
        22: (9, 20),
        23: (8, 21),
        24: (8, 21),
        25: (7, 22),
        26: (6, 23),
        27: (6, 23),
        28: (7, 22),
        29: (10, 19),
    }
    fmask = {
        (x, y)
        for y, (x0, x1) in foot_spans.items()
        for x in range(x0, x1 + 1)
    }
    for (x, y) in fmask:
        edge = any(
            (x + dx, y + dy) not in fmask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if edge:
            put(img, x, y, nav[0])
        elif y <= 24:
            # Under-shell cradle shadow
            put(img, x, y, nav[1])
        elif y == 25:
            # 3/4 flared foot upper molding catchlight
            if x <= 11:
                put(img, x, y, nav[5])
            elif x <= 16:
                put(img, x, y, nav[4])
            else:
                put(img, x, y, nav[2])
        else:
            if x <= 10 and y == 26:
                put(img, x, y, nav[4])
            elif x <= 14:
                put(img, x, y, nav[3])
            elif x <= 18:
                put(img, x, y, nav[2])
            else:
                put(img, x, y, nav[1])

    # Small silver mounting rivets on front of squat navy foot
    put(img, 10, 26, stl[5])
    put(img, 18, 26, stl[4])

    # 2. Thick silver spiral round mailbox body + outer curl rising into a crescent tip
    def in_body(x, y):
        return ((x - 13.0) / 9.8) ** 2 + ((y - 14.8) / 9.2) ** 2 <= 1.0

    def in_crescent(x, y):
        if x < 18 or y > 21:
            return False
        c_out = ((x - 19.0) / 10.2) ** 2 + ((y - 11.5) / 9.7) ** 2 <= 1.0
        c_in = ((x - 15.5) / 6.5) ** 2 + ((y - 6.8) / 5.2) ** 2 <= 1.0
        return c_out and not c_in

    smask = {
        (x, y)
        for y in range(32)
        for x in range(32)
        if in_body(x, y) or in_crescent(x, y)
    }
    # Crisp leftmost point of crescent moon horn tip at (18, 2)
    smask.add((18, 2))

    for (x, y) in smask:
        edge = any(
            (x + dx, y + dy) not in smask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if edge:
            put(img, x, y, stl[0])
            continue

        # Distinct shading for rising outer crescent curl (x >= 21 and y <= 14) vs main round body
        if x >= 20 and not in_body(x, y):
            # Rising crescent horn: bright 3/4 top-left inner/upper ridge, shaded outer-right curve
            if y <= 4 or (x <= 24 and y <= 9):
                col = cw[5] if y <= 3 else cw[4]
            elif x <= 25:
                col = stl[6]
            elif x <= 26:
                col = stl[5]
            elif x <= 27:
                col = stl[4]
            else:
                col = stl[2]
            put(img, x, y, col)
            continue

        # 3/4 Top plane of thick coiled silver shell (y <= 10, ~35% of shell height)
        if y <= 10:
            d_spec = ((x - 10.5) / 4.2) ** 2 + ((y - 7.5) / 1.8) ** 2
            # Subtle shell growth ribs arching across the 3/4 top dome
            rib = ((x + y) % 4 == 0) and (7 <= x <= 18)
            if d_spec <= 0.45:
                col = cw[5]
            elif d_spec <= 1.0:
                col = stl[5] if rib else cw[4]
            elif x <= 17:
                col = stl[4] if rib else stl[6]
            else:
                col = stl[4]
        else:
            # Plump round front & lower silver whorl shaded from top-left
            nx = (x - 13.0) / 9.8
            ny = (y - 14.8) / 9.2
            light = -0.55 * nx - 0.65 * ny
            if light > 0.35:
                col = cw[4]
            elif light > 0.12:
                col = stl[6]
            elif light > -0.14:
                col = stl[5]
            elif light > -0.38:
                col = stl[4]
            elif light > -0.62:
                col = stl[3]
            else:
                col = stl[2] if y < 22 else stl[1]
        put(img, x, y, col)

    # 3. Sculpted spiral whorl seam wrapping 3/4 shoulder, left cheek, belly, into inner curl
    spiral_dark = [
        (21, 10), (20, 10), (19, 10), (18, 9), (17, 9), (16, 9), (15, 9),
        (14, 9), (13, 9), (12, 9), (11, 9), (10, 9), (9, 10), (8, 10),
        (7, 11), (6, 12), (5, 13), (5, 14), (5, 15), (5, 16), (6, 17),
        (6, 18), (7, 19), (8, 20), (9, 20), (10, 21), (11, 21), (12, 21),
        (13, 21), (14, 21), (15, 21), (16, 21), (17, 20), (18, 20),
        (19, 19), (20, 18), (20, 17), (20, 16), (19, 15), (18, 15),
        (18, 16), (18, 17), (19, 17),
    ]
    for sx, sy in spiral_dark:
        if (sx, sy) in smask:
            put(img, sx, sy, stl[1] if sy <= 11 else stl[2])

    # Tight inner spiral umbilicus / eye accent on front-right cheek
    put(img, 18, 17, stl[0])
    put(img, 19, 17, stl[0])
    put(img, 19, 16, cw[4])
    put(img, 19, 18, stl[5])

    # Crisp highlight ridge immediately inside the 3/4 top spiral shoulder seam
    for sx in range(9, 19):
        put(img, sx, 10, cw[4] if sx <= 14 else stl[6])

    # Curved segmented shell ribs along the outer rising silver spiral curl
    for rx_list, ry_list in (
        ((23, 24, 25), (6, 6, 7)),
        ((23, 24, 25, 26), (10, 10, 10, 11)),
        ((23, 24, 25, 26), (14, 14, 14, 15)),
        ((21, 22, 23, 24), (18, 18, 18, 19)),
    ):
        for rx, ry in zip(rx_list, ry_list):
            if (rx, ry) in smask:
                put(img, rx, ry, stl[3])
            if (rx, ry + 1) in smask and rx <= 25:
                put(img, rx, ry + 1, stl[6])

    # 4. Rectangular mail slot cut cleanly across the front face (x=7..16, y=12..16)
    # Raised silver slot bezel
    hspan(img, 7, 16, 12, stl[6])
    put(img, 7, 12, cw[4])
    for sy in range(13, 16):
        put(img, 7, sy, stl[5])
        put(img, 16, sy, stl[2])

    # Deep rectangular cut-in mail opening (x=8..15, y=13..14)
    hspan(img, 8, 15, 13, stl[0])
    hspan(img, 8, 15, 14, nav[0])

    # Gleaming lower beveled sill catching top-left light + underside step shadow
    hspan(img, 8, 15, 15, cw[5])
    put(img, 15, 15, cw[4])
    hspan(img, 8, 16, 16, stl[3])

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected RGBA 32x32, got {img.mode} {img.size}")
    opaque_count = 0
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-wind-up-cloud-clock": draw_wind_up_cloud_clock(),
        "fa-paper-fan-spell-seat": draw_paper_fan_spell_seat(),
        "fa-moon-shell-postbox": draw_moon_shell_postbox(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()