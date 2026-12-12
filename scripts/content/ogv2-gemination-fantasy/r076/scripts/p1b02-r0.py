import math
import os
import random
import sys
from pathlib import Path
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
ALLOWED_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}
TRANSPARENT = (0, 0, 0, 0)


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=col)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid mode {img.mode}, expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid size {img.size}, expected {expected_size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in palette")


def draw_quilted_harp_case():
    img = Image.new("RGBA", (32, 48), TRANSPARENT)
    burg = PAL["maple"]
    gold = PAL["yellow"]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # Soft contact shadow beneath broad standing base and angled narrow side
    hline(img, 3, 23, 45, sh_soft)
    hline(img, 2, 24, 44, sh_soft)
    hline(img, 4, 22, 44, sh_dark)
    for step, x in enumerate(range(22, 30)):
        sy = 44 - (step * 5) // 7
        put(img, x, sy, sh_dark)
        put(img, x, sy + 1, sh_soft)

    # Exact bowed upper-edge 3/4 top-plane boundaries (depth ~11-15px = ~35% height)
    top_min_y = {
        4: 15, 5: 13, 6: 11, 7: 9, 8: 7, 9: 6, 10: 5, 11: 4,
        12: 3, 13: 3, 14: 3, 15: 3, 16: 4, 17: 4, 18: 5,
        19: 6, 20: 7, 21: 8, 22: 8, 23: 9,
    }
    front_top_y = {
        4: 15, 5: 14, 6: 13, 7: 12, 8: 12, 9: 12, 10: 13,
        11: 13, 12: 14, 13: 15, 14: 16, 15: 17, 16: 18,
    }
    right_top_y = {
        16: 18, 17: 17, 18: 15, 19: 14, 20: 13, 21: 12, 22: 10, 23: 9,
    }

    # 1. Fill 3/4 bowed top plane
    for x in range(4, 24):
        y0 = top_min_y[x]
        y1 = front_top_y[x] if x <= 16 else right_top_y[x]
        ymid = (y0 + y1) // 2
        for y in range(y0, y1 + 1):
            if y == y0:
                put(img, x, y, burg[0])
            elif y == y0 + 1 and x >= 9:
                put(img, x, y, burg[3])
            elif y == ymid and 8 <= x <= 20:
                # Stitched center lid seam following bowed upper top
                put(img, x, y, burg[2] if x % 2 == 0 else burg[5])
            else:
                if x <= 14 and y <= y1 - 1:
                    put(img, x, y, burg[5] if (x + y) % 5 == 0 else burg[4])
                elif x <= 19:
                    put(img, x, y, burg[4] if y > y0 + 2 else burg[3])
                else:
                    put(img, x, y, burg[3])

    # Small brass top handle/clasp plate on the 3/4 top lid
    hline(img, 12, 16, 8, gold[0])
    hline(img, 12, 16, 9, gold[4])
    put(img, 13, 9, gold[5])
    hline(img, 12, 16, 10, gold[2])

    # 2. Fill triangular burgundy quilted front face (stands on broad bottom end)
    def x_fl(y):
        return 4 if y < 29 else 3

    def x_fr(y):
        if y < 18:
            for fx in range(16, 3, -1):
                if front_top_y[fx] <= y:
                    return fx
            return 9
        return 16 + ((21 - 16) * (y - 18)) // 25

    for y in range(12, 44):
        xl = x_fl(y)
        xr = x_fr(y)
        for x in range(xl, xr + 1):
            yt = front_top_y.get(x, 18)
            if y < yt:
                continue
            if x == xl or y == 43:
                put(img, x, y, burg[0])
            elif y == yt:
                # Bright lit front-top bowed leather piping ridge
                put(img, x, y, burg[5] if x <= 12 else burg[4])
            elif y == yt + 1:
                put(img, x, y, burg[2])
            elif x == xl + 1:
                put(img, x, y, burg[4] if y < 32 else burg[3])
            elif x == xr:
                put(img, x, y, burg[1])
            elif y == 42:
                put(img, x, y, burg[2])
            else:
                # Diamond-tufted burgundy quilting
                u = (x + y) % 6
                v = (x - y) % 6
                if u == 0 and v == 0:
                    put(img, x, y, burg[0])
                elif u == 0 or v == 0:
                    put(img, x, y, burg[1])
                elif u in (1, 2) and v in (1, 5):
                    put(img, x, y, burg[5] if (y < 27 and x < 12 and u == 1) else burg[4])
                elif u in (4, 5) or v in (3, 4):
                    put(img, x, y, burg[2])
                else:
                    put(img, x, y, burg[3])

    # 3. Fill narrow right side (gusset) of the triangular case
    side_left_top = {
        9: 23, 10: 22, 11: 21, 12: 21, 13: 20,
        14: 19, 15: 18, 16: 17, 17: 17, 18: 16,
    }
    side_right_bot = {38: 27, 39: 26, 40: 25, 41: 24, 42: 23, 43: 21}

    def x_side_l(y):
        if y <= 18:
            return side_left_top[y]
        return x_fr(y)

    def x_side_r(y):
        if y <= 37:
            return 23 + ((28 - 23) * (y - 9)) // 28
        return side_right_bot[y]

    for y in range(9, 44):
        sl = x_side_l(y)
        sr = x_side_r(y)
        for x in range(sl, sr + 1):
            if x == sr or (y >= 38 and x >= sr - 1):
                put(img, x, y, burg[0])
            elif y <= 18 and x == sl:
                # Highlighted ridge between top plane and narrow side
                put(img, x, y, burg[3])
            elif x == sl:
                # Crease between front face and narrow side
                put(img, x, y, burg[0] if y % 2 == 0 else burg[1])
            elif x == sl + 1:
                put(img, x, y, burg[2])
            elif x >= sr - 2:
                put(img, x, y, burg[1])
            else:
                put(img, x, y, burg[2] if y < 26 else burg[1])

    # Re-enforce crisp outer left/top-left dark burgundy outline
    for x in range(4, 10):
        put(img, x, top_min_y[x], burg[0])
        if x < 9 and top_min_y[x] - 1 > top_min_y[x + 1]:
            put(img, x, top_min_y[x] - 1, burg[0])
    for y in range(15, 44):
        put(img, x_fl(y), y, burg[0])

    # Brass base corner protectors at the broad standing bottom end
    for bx, by in [(3, 40), (18, 40)]:
        rect(img, bx, by, bx + 3, 43, gold[0])
        rect(img, bx + 1, by + 1, bx + 2, 42, gold[3])
        put(img, bx + 1, by + 1, gold[5])
    # Back-right base brass corner
    rect(img, 26, 35, 28, 38, gold[0])
    put(img, 27, 36, gold[2])
    put(img, 26, 36, gold[3])

    # 4. Two wide gold straps (4px band height) crossing the narrow side + front buckles
    for front_y0 in (21, 32):
        # Portion crossing the narrow side in 3/4 perspective (slopes up-right with depth)
        for dy_band in range(4):
            y_at_ridge = front_y0 + dy_band
            sl_base = x_side_l(y_at_ridge)
            sr_guess = x_side_r(max(9, y_at_ridge - 4))
            span = max(1, sr_guess - sl_base)
            for dx in range(0, span + 2):
                sx = sl_base + dx
                sy = y_at_ridge - (dx * 4) // max(1, span)
                if 9 <= sy <= 42 and x_side_l(sy) <= sx <= x_side_r(sy):
                    if sx == x_side_r(sy) or dy_band in (0, 3):
                        put(img, sx, sy, gold[0])
                    elif dy_band == 1:
                        put(img, sx, sy, gold[4] if dx <= 2 else gold[3])
                    else:
                        put(img, sx, sy, gold[3] if dx <= 2 else gold[2])

        # Anchor tab & gold buckle wrapping onto right margin of quilted front
        ridge_x = x_fr(front_y0 + 1)
        tab_l = ridge_x - 5
        for dy_band in range(4):
            fy = front_y0 + dy_band
            for fx in range(tab_l, ridge_x + 1):
                if dy_band in (0, 3) or fx == tab_l:
                    put(img, fx, fy, gold[0])
                elif dy_band == 1:
                    put(img, fx, fy, gold[5] if fx < ridge_x - 1 else gold[4])
                else:
                    put(img, fx, fy, gold[3])

        # Ornate gold buckle frame on front strap end
        bx0 = tab_l + 1
        rect(img, bx0, front_y0 - 1, bx0 + 3, front_y0 + 4, gold[0])
        rect(img, bx0 + 1, front_y0, bx0 + 2, front_y0 + 3, gold[4])
        put(img, bx0 + 1, front_y0, gold[5])
        put(img, bx0 + 2, front_y0 + 2, gold[1])
        put(img, bx0 + 1, front_y0 + 2, gold[3])

    return img


def draw_ribbon_mirror():
    img = Image.new("RGBA", (32, 48), TRANSPARENT)
    walnut = PAL["wood"]
    silver = PAL["steel"]
    glass = PAL["glass"]
    gold = PAL["yellow"]
    gleam = PAL["white"][6]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Soft contact shadow under the two spreading walnut feet and center cradle
    hline(img, 3, 12, 45, sh_soft)
    hline(img, 4, 11, 44, sh_dark)
    hline(img, 19, 28, 45, sh_soft)
    hline(img, 20, 27, 44, sh_dark)
    hline(img, 11, 20, 42, sh_soft)
    hline(img, 12, 19, 41, sh_dark)

    # Pear-shaped front profile half-widths for y = 14..38 (25 rows)
    pear_hw = {
        14: 3, 15: 5, 16: 6, 17: 6, 18: 6, 19: 7, 20: 7, 21: 7,
        22: 8, 23: 8, 24: 9, 25: 9, 26: 10, 27: 10,
        28: 11, 29: 11, 30: 11, 31: 11,
        32: 10, 33: 10, 34: 9, 35: 8, 36: 7, 37: 5, 38: 3,
    }

    # 2. 3/4 Top-down walnut backing hood & 3D casing depth behind pear mirror
    for y in range(14, 38):
        hw = pear_hw[y]
        xl = 16 - hw
        xr = 15 + hw
        # Shifted up by 4px and right by 1px to show thick 3/4 top casing & right side
        for dy in range(-4, 0):
            by = y + dy
            for bx in range(xl + 1, xr + 2):
                if by < 10:
                    continue
                if dy == -4 or bx == xl + 1 or bx == xr + 1:
                    put(img, bx, by, walnut[0])
                elif bx < 16:
                    put(img, bx, by, walnut[5] if dy == -3 else walnut[4])
                else:
                    put(img, bx, by, walnut[3] if dy == -3 else walnut[2])
        # Right 3D side edge of walnut backing
        put(img, xr + 1, y - 1, walnut[2])
        put(img, xr + 2, y - 1, walnut[0])

    # 3. Two spreading walnut feet (3/4 perspective with top knee planes & front scrolls)
    # Back stabilizing walnut heels peeking slightly higher
    rect(img, 7, 36, 10, 38, walnut[0])
    hline(img, 8, 9, 37, walnut[4])
    rect(img, 21, 36, 24, 38, walnut[0])
    hline(img, 22, 23, 37, walnut[3])

    # Center walnut trestle cradle under pear base
    rect(img, 11, 37, 20, 41, walnut[0])
    hline(img, 12, 19, 38, walnut[4])
    hline(img, 12, 19, 39, walnut[3])
    hline(img, 13, 18, 40, walnut[2])

    # Left spreading walnut foot (sweeps forward-left from x=12,y=38 to x=3,y=44)
    left_foot_rows = [
        (38, 8, 12),
        (39, 6, 12),
        (40, 4, 11),
        (41, 3, 10),
        (42, 3, 9),
        (43, 3, 8),
        (44, 4, 7),
    ]
    for fy, lx1, lx2 in left_foot_rows:
        for fx in range(lx1, lx2 + 1):
            if fx in (lx1, lx2) or fy == 44 or (fy == 38 and fx <= 10):
                put(img, fx, fy, walnut[0])
            elif fy <= 40:
                # Upward-facing 3/4 walnut knee/foot top plane
                put(img, fx, fy, walnut[6] if fx <= 7 else walnut[5])
            elif fy == 41:
                put(img, fx, fy, walnut[5] if fx <= 5 else walnut[4])
            else:
                put(img, fx, fy, walnut[3] if fx <= 5 else walnut[2])
    put(img, 4, 42, walnut[5])  # Scrolled walnut toe highlight

    # Right spreading walnut foot (sweeps forward-right from x=19,y=38 to x=28,y=44)
    right_foot_rows = [
        (38, 19, 23),
        (39, 19, 25),
        (40, 20, 27),
        (41, 21, 28),
        (42, 22, 28),
        (43, 23, 28),
        (44, 24, 27),
    ]
    for fy, rx1, rx2 in right_foot_rows:
        for fx in range(rx1, rx2 + 1):
            if fx in (rx1, rx2) or fy == 44 or (fy == 38 and fx >= 21):
                put(img, fx, fy, walnut[0])
            elif fy <= 40:
                # Upward-facing 3/4 walnut knee/foot top plane
                put(img, fx, fy, walnut[5] if fx <= 23 else walnut[4])
            elif fy == 41:
                put(img, fx, fy, walnut[3])
            else:
                put(img, fx, fy, walnut[2] if fx <= 25 else walnut[1])
    put(img, 26, 42, walnut[4])

    # 4. Pear-shaped silver mirror frame + 3/4 silver top arch + recessed reflective glass
    # Thick silver top plane visible immediately above front pear arch
    for y in range(12, 16):
        hw = pear_hw.get(y + 2, 6)
        xl = 16 - hw
        xr = 15 + hw
        for x in range(xl, xr + 1):
            if y == 12 or x in (xl, xr):
                put(img, x, y, silver[0])
            else:
                put(img, x, y, silver[6] if x < 16 else silver[5])

    for y in range(14, 39):
        hw = pear_hw[y]
        xl = 16 - hw
        xr = 15 + hw
        for x in range(xl, xr + 1):
            # Outer dark silver outline
            if y in (14, 38) or x in (xl, xr):
                put(img, x, y, silver[0])
                continue
            prev_hw = pear_hw.get(y - 1, 0)
            next_hw = pear_hw.get(y + 1, 0)
            if x < 16 - prev_hw or x > 15 + prev_hw or x < 16 - next_hw or x > 15 + next_hw:
                put(img, x, y, silver[0])
                continue

            # Bezel vs interior mirror glass check (3px molded silver bezel)
            in_glass = (17 <= y <= 35) and (xl + 3 <= x <= xr - 3)
            if not in_glass:
                if y == 36 and (xl + 3 <= x <= xr - 3):
                    # Bright upward-facing bottom inner silver sill (3/4 depth cue)
                    put(img, x, y, silver[6] if x < 17 else silver[5])
                elif x <= xl + 2 and y <= 28:
                    put(img, x, y, gleam if (x == xl + 1 and y < 23) else silver[6])
                elif y <= 16:
                    put(img, x, y, silver[6] if x < 16 else silver[5])
                elif x >= xr - 2 and y >= 26:
                    put(img, x, y, silver[2] if x == xr - 1 else silver[3])
                elif y >= 36:
                    put(img, x, y, silver[3] if x < 16 else silver[2])
                else:
                    put(img, x, y, silver[5] if x < 16 else silver[4])
            else:
                # Recessed reflective silvered glass
                if y == 17 or (y == 18 and x <= xl + 4):
                    # 3/4 top bezel overhang shadow on glass
                    put(img, x, y, glass[0] if y == 17 else glass[1])
                elif x == xl + 3:
                    put(img, x, y, glass[1])
                else:
                    diag = x + y
                    if diag in (35, 36, 42):
                        put(img, x, y, gleam if diag == 35 else glass[6])
                    elif diag in (34, 37, 41, 43):
                        put(img, x, y, glass[5])
                    elif y < 23 and x > 15:
                        put(img, x, y, glass[2])
                    elif y < 28:
                        put(img, x, y, glass[3])
                    else:
                        put(img, x, y, glass[4])

    # 5. Carved gold ribbon tails curling down both sides of the pear frame
    left_tail_pixels = [
        # Upper drape emerging under bow loop
        (6, 12, 0), (7, 12, 4), (8, 12, 3), (9, 12, 0),
        (5, 13, 0), (6, 13, 5), (7, 13, 4), (8, 13, 2), (9, 13, 0),
        (5, 14, 0), (6, 14, 5), (7, 14, 3), (8, 14, 0),
        (5, 15, 0), (6, 15, 4), (7, 15, 3), (8, 15, 0),
        (5, 16, 0), (6, 16, 4), (7, 16, 2), (8, 16, 0),
        (4, 17, 0), (5, 17, 5), (6, 17, 3), (7, 17, 0),
        (4, 18, 0), (5, 18, 4), (6, 18, 3), (7, 18, 0),
        (4, 19, 0), (5, 19, 4), (6, 19, 2), (7, 19, 0),
        (4, 20, 0), (5, 20, 4), (6, 20, 3), (7, 20, 0),
        (3, 21, 0), (4, 21, 5), (5, 21, 3), (6, 21, 0),
        (3, 22, 0), (4, 22, 4), (5, 22, 3), (6, 22, 0),
        # Outward carved spiral curl beside swelling pear waist/belly
        (2, 23, 0), (3, 23, 5), (4, 23, 4), (5, 23, 2), (6, 23, 0),
        (1, 24, 0), (2, 24, 5), (3, 24, 3), (4, 24, 0), (5, 24, 3), (6, 24, 0),
        (1, 25, 0), (2, 25, 4), (3, 25, 0), (4, 25, 5), (5, 25, 2), (6, 25, 0),
        (1, 26, 0), (2, 26, 4), (3, 26, 3), (4, 26, 3), (5, 26, 0),
        (2, 27, 0), (3, 27, 4), (4, 27, 2), (5, 27, 0),
        (3, 28, 0), (4, 28, 3), (5, 28, 0),
        (4, 29, 0),
    ]
    for lx, ly, shade in left_tail_pixels:
        put(img, lx, ly, gold[shade])
        # Mirrored right carved tail shaded slightly darker for top-left lighting
        rx = 31 - lx
        r_shade = shade
        if shade == 5:
            r_shade = 4
        elif shade == 4:
            r_shade = 3
        elif shade == 3:
            r_shade = 2
        put(img, rx, ly, gold[r_shade])

    # 6. Broad 3D gold ribbon bow above the glass (y = 3..14, showing broad 3/4 top planes)
    # Left broad loop (x = 5..13, y = 3..13)
    for y in range(3, 14):
        if y == 3:
            xs = range(7, 13)
        elif y in (4, 12):
            xs = range(6, 14)
        elif y == 13:
            xs = range(7, 12)
        else:
            xs = range(5, 14)
        xs_list = list(xs)
        x0, x1 = xs_list[0], xs_list[-1]
        for x in xs_list:
            if y in (3, 13) or x in (x0, x1) or (y in (4, 12) and x in (6, 13) and y == 12):
                put(img, x, y, gold[0])
            elif 7 <= y <= 9 and 8 <= x <= 12:
                # Deep 3D hollow opening inside ribbon loop seen from 3/4 above
                put(img, x, y, gold[0] if y == 7 else gold[1])
            elif y <= 6:
                # Broad upward-facing 3/4 top ribbon loop surface
                put(img, x, y, gold[5] if (y <= 5 and x <= 11) else gold[4])
            elif y == 10:
                # Front lip catching top-left light above front ribbon fold
                put(img, x, y, gold[5] if x <= 9 else gold[4])
            else:
                put(img, x, y, gold[3] if x <= 9 else gold[2])

    # Right broad loop (x = 18..26, y = 3..13)
    for y in range(3, 14):
        if y == 3:
            xs = range(19, 25)
        elif y in (4, 12):
            xs = range(18, 26)
        elif y == 13:
            xs = range(20, 25)
        else:
            xs = range(18, 27)
        xs_list = list(xs)
        x0, x1 = xs_list[0], xs_list[-1]
        for x in xs_list:
            if y in (3, 13) or x in (x0, x1) or (y == 12 and x in (18, 25)):
                put(img, x, y, gold[0])
            elif 7 <= y <= 9 and 19 <= x <= 23:
                put(img, x, y, gold[0] if y == 7 else gold[1])
            elif y <= 6:
                put(img, x, y, gold[4] if x <= 23 else gold[3])
            elif y == 10:
                put(img, x, y, gold[4] if x <= 22 else gold[3])
            else:
                put(img, x, y, gold[2] if x >= 22 else gold[3])

    # Plump center gold knot (x = 13..18, y = 5..13) with top plane & front face
    for y in range(5, 14):
        for x in range(13, 19):
            if y in (5, 13) or x in (13, 18):
                put(img, x, y, gold[0])
            elif y <= 8:
                # 3/4 top plane of ribbon knot
                put(img, x, y, gold[5] if x <= 16 else gold[4])
            elif y <= 11:
                put(img, x, y, gold[4] if x <= 15 else gold[3])
            else:
                put(img, x, y, gold[2])

    return img


def draw_rosewater_trolley():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    rose = PAL["pink"]
    brass = PAL["yellow"]
    liner = PAL["wood"]
    gleam = PAL["white"][6]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Soft contact shadow under trolley and both large wheels
    hline(img, 3, 8, 30, sh_soft)
    hline(img, 4, 7, 29, sh_dark)
    hline(img, 23, 28, 30, sh_soft)
    hline(img, 24, 27, 29, sh_dark)
    hline(img, 9, 22, 29, sh_soft)
    hline(img, 10, 21, 28, sh_dark)

    # 2. Back half of fitted brass trolley ring & recessed walnut/velvet basin liner
    hline(img, 10, 21, 16, brass[0])
    hline(img, 8, 23, 17, brass[0])
    hline(img, 10, 21, 17, brass[3])
    hline(img, 8, 23, 18, brass[2])
    put(img, 8, 18, brass[0])
    put(img, 23, 18, brass[0])
    rect(img, 9, 19, 22, 24, liner[1])
    hline(img, 10, 15, 19, liner[2])

    # 3. Tall rose-glass ewer seated deep inside the fitted trolley
    # Ewer swelling belly (y = 12..25, x = 10..21)
    belly_bounds = {
        12: (12, 19),
        13: (11, 20),
        14: (10, 21),
        15: (10, 21),
        16: (10, 21),
        17: (10, 21),
        18: (10, 21),
        19: (10, 21),
        20: (10, 21),
        21: (10, 21),
        22: (11, 20),
        23: (11, 20),
        24: (12, 19),
        25: (12, 19),
    }
    for y, (xl, xr) in belly_bounds.items():
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (12, 25):
                put(img, x, y, rose[0])
            elif y <= 15:
                # 3/4 top-facing glass shoulder dome above liquid meniscus
                if x in (12, 13) and y in (14, 15):
                    put(img, x, y, gleam)
                elif x <= 15:
                    put(img, x, y, rose[5])
                elif x <= 18:
                    put(img, x, y, rose[4])
                else:
                    put(img, x, y, rose[3])
            elif y in (16, 17):
                # 3/4 elliptical rosewater meniscus inside glass belly
                if x in (12, 13) and y == 16:
                    put(img, x, y, gleam)
                elif 12 <= x <= 19:
                    put(img, x, y, rose[5] if y == 16 else rose[4])
                else:
                    put(img, x, y, rose[3])
            else:
                # Deeper rosewater liquid volume inside glass belly
                if x == xl + 1 and y <= 21:
                    put(img, x, y, rose[5])
                elif x <= 14:
                    put(img, x, y, rose[3])
                elif x <= 18:
                    put(img, x, y, rose[2])
                else:
                    put(img, x, y, rose[1])

    # Slender ewer neck (y = 7..10) & fitted brass neck collar (y = 11)
    for y in range(7, 11):
        put(img, 13, y, rose[0])
        put(img, 14, y, gleam if y <= 9 else rose[5])
        put(img, 15, y, rose[4])
        put(img, 16, y, rose[3])
        put(img, 17, y, rose[2])
        put(img, 18, y, rose[0])

    # Brass collar ring around base of neck
    put(img, 12, 11, brass[0])
    put(img, 13, 11, brass[5])
    put(img, 14, 11, brass[4])
    put(img, 15, 11, brass[4])
    put(img, 16, 11, brass[3])
    put(img, 17, 11, brass[2])
    put(img, 18, 11, brass[1])
    put(img, 19, 11, brass[0])

    # Open spout & 3/4 elliptical top mouth rising above left wheel (y = 1..7, x = 6..19)
    spout_mouth_rows = [
        (1, 7, 10),
        (2, 6, 17),
        (3, 6, 19),
        (4, 7, 19),
        (5, 8, 19),
        (6, 10, 19),
        (7, 12, 18),
    ]
    for y, xl, xr in spout_mouth_rows:
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 1 or (y == 2 and x >= 11) or (y == 7 and x in (12, 18)):
                put(img, x, y, rose[0])
            elif (y == 3 and 8 <= x <= 17) or (y == 4 and 9 <= x <= 17) or (y == 5 and 12 <= x <= 16):
                # Dark open interior of spout channel and oval mouth seen from 3/4 above
                put(img, x, y, rose[0] if y == 3 else rose[1])
            elif y == 2 and 7 <= x <= 10:
                # Top-lit spout rim lip
                put(img, x, y, gleam if x <= 8 else rose[5])
            elif y in (5, 6):
                # Front 3/4 elliptical glass lip of open mouth & spout
                if x <= 11:
                    put(img, x, y, gleam if x <= 9 else rose[5])
                elif x <= 15:
                    put(img, x, y, rose[5])
                else:
                    put(img, x, y, rose[4] if x <= 17 else rose[3])
            else:
                put(img, x, y, rose[4])

    # High S-curled rose-glass handle rising above right wheel (x = 19..27, y = 1..15)
    handle_pixels = [
        # High arch rising from neck at (19, 5..6)
        (21, 1, 0), (22, 1, 0), (23, 1, 0), (24, 1, 0),
        (19, 2, 0), (20, 2, 0), (21, 2, 5), (22, 2, 5), (23, 2, 4), (24, 2, 4), (25, 2, 0),
        (19, 3, 4), (20, 3, 5), (21, 3, 3), (22, 3, 0), (23, 3, 0), (24, 3, 3), (25, 3, 4), (26, 3, 0),
        (19, 4, 5), (20, 4, 2), (21, 4, 0), (25, 4, 3), (26, 4, 4), (27, 4, 0),
        (19, 5, 3), (20, 5, 0), (25, 5, 0), (26, 5, 4), (27, 5, 0),
        # Descending outer sweep
        (25, 6, 0), (26, 6, 4), (27, 6, 0),
        (25, 7, 0), (26, 7, 3), (27, 7, 0),
        (25, 8, 0), (26, 8, 3), (27, 8, 0),
        (25, 9, 0), (26, 9, 3), (27, 9, 0),
        (24, 10, 0), (25, 10, 4), (26, 10, 2), (27, 10, 0),
        # Tight decorative lower curl attaching to upper-right belly shoulder
        (22, 11, 0), (23, 11, 0), (24, 11, 5), (25, 11, 3), (26, 11, 0),
        (21, 12, 0), (22, 12, 5), (23, 12, 3), (24, 12, 0), (25, 12, 2), (26, 12, 0),
        (21, 13, 4), (22, 13, 0), (23, 13, 4), (24, 13, 3), (25, 13, 0),
        (21, 14, 3), (22, 14, 4), (23, 14, 2), (24, 14, 0),
        (21, 15, 0), (22, 15, 0), (23, 15, 0),
    ]
    for hx, hy, shade in handle_pixels:
        put(img, hx, hy, gleam if (hx == 21 and hy == 2) else rose[shade])

    # 4. Fitted brass trolley lower base dish, gallery struts, & low front retaining band
    # Lower fitted trolley base dish (y = 24..27, x = 8..23)
    for y in range(24, 28):
        xl = 8 if y <= 25 else (9 if y == 26 else 11)
        xr = 23 if y <= 25 else (22 if y == 26 else 20)
        for x in range(xl, xr + 1):
            if y == 27 or x in (xl, xr) or (y == 24 and x in (8, 9, 22, 23)):
                put(img, x, y, brass[0])
            elif y == 24:
                put(img, x, y, brass[5] if x <= 14 else (brass[4] if x <= 18 else brass[3]))
            elif y == 25:
                put(img, x, y, brass[4] if x <= 13 else (brass[3] if x <= 18 else brass[2]))
            else:
                put(img, x, y, brass[2] if x <= 15 else brass[1])

    # Short vertical brass gallery struts linking retaining band to lower base dish
    for sx, s_col in [(10, brass[4]), (15, brass[4]), (16, brass[3]), (21, brass[2])]:
        vline(img, sx, 21, 24, s_col)

    # Low front retaining band curving across front of rose-glass belly (y = 19..22)
    for x in range(8, 24):
        y_band = 19 if x in (8, 9, 22, 23) else 20
        put(img, x, y_band - 1, brass[0])
        if x in (8, 23):
            put(img, x, y_band, brass[0])
            put(img, x, y_band + 1, brass[0])
        else:
            if x <= 13:
                top_c, mid_c = brass[5], brass[4]
            elif x <= 18:
                top_c, mid_c = brass[4], brass[3]
            else:
                top_c, mid_c = brass[3], brass[2]
            put(img, x, y_band, top_c)
            put(img, x, y_band + 1, mid_c)
            put(img, x, y_band + 2, brass[0])

    # Brass axle mounts linking trolley to wheels
    rect(img, 7, 22, 8, 24, brass[0])
    put(img, 8, 23, brass[3])
    rect(img, 23, 22, 24, 24, brass[0])
    put(img, 23, 23, brass[2])

    # 5. Two large foreshortened 3/4 brass wheels (14px tall: y = 16..29)
    def build_large_wheel(x0, is_left):
        # x0 = 2 for left wheel (2..8), x0 = 23 for right wheel (23..29)
        wheel_bounds = {
            16: (2, 4),
            17: (1, 5),
            18: (1, 5),
            19: (0, 6),
            20: (0, 6),
            21: (0, 6),
            22: (0, 6),
            23: (0, 6),
            24: (0, 6),
            25: (0, 6),
            26: (0, 6),
            27: (1, 5),
            28: (1, 5),
            29: (2, 4),
        }
        # First clear wheel silhouette and draw 3D outer & top rim
        for wy, (dx1, dx2) in wheel_bounds.items():
            for dx in range(dx1, dx2 + 1):
                put(img, x0 + dx, wy, TRANSPARENT)

        for wy, (dx1, dx2) in wheel_bounds.items():
            for dx in range(dx1, dx2 + 1):
                wx = x0 + dx
                # Outer dark bronze outline
                if wy in (16, 29) or dx in (dx1, dx2):
                    put(img, wx, wy, brass[0])
                elif wy == 17:
                    # Upward-facing 3/4 top wheel rim plane
                    put(img, wx, wy, brass[5] if (is_left or dx <= 2) else brass[4])
                elif wy == 18:
                    if dx in (dx1 + 1, dx2 - 1):
                        put(img, wx, wy, brass[4] if is_left else brass[3])
                    else:
                        put(img, wx, wy, brass[0])
                elif wy == 28:
                    put(img, wx, wy, brass[2] if dx <= 2 else brass[1])
                elif wy == 27:
                    if dx in (dx1 + 1, dx2 - 1):
                        put(img, wx, wy, brass[2])
                    else:
                        put(img, wx, wy, brass[0])
                else:
                    # Side walls of 3D tire rim (2px thick on outer side)
                    if dx == 1:
                        put(img, wx, wy, brass[4] if (is_left and wy <= 23) else brass[3])
                    elif dx == 5:
                        put(img, wx, wy, brass[2] if wy <= 23 else brass[1])

        # Brass spokes (vertical + horizontal cross) & protruding hubcap (transparent gaps between spokes)
        spoke_c = brass[3] if is_left else brass[2]
        vline(img, x0 + 3, 19, 26, spoke_c)
        hline(img, x0 + 2, x0 + 4, 22, brass[4] if is_left else brass[3])
        hline(img, x0 + 2, x0 + 4, 23, brass[2])
        # Center hubcap highlight & outline
        put(img, x0 + 3, 21, brass[0])
        put(img, x0 + 3, 24, brass[0])
        put(img, x0 + 2, 22, brass[0])
        put(img, x0 + 4, 22, brass[0])
        put(img, x0 + 3, 22, brass[5] if is_left else brass[4])
        put(img, x0 + 3, 23, brass[3] if is_left else brass[2])

    build_large_wheel(2, is_left=True)
    build_large_wheel(23, is_left=False)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-quilted-harp-case", (32, 48), draw_quilted_harp_case()),
        ("fa-court-ribbon-mirror", (32, 48), draw_ribbon_mirror()),
        ("fa-court-rosewater-trolley", (32, 32), draw_rosewater_trolley()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()