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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def fill_ellipse_shadow(img, cx, cy, rx, ry, inner_col, outer_col):
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.68:
                px(img, x, y, inner_col)
            elif d <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    px(img, x, y, outer_col)


def draw_cheese_wheel():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    DW = PAL["darkwood"]
    R = PAL["rooftile"]
    Y = PAL["yellow"]
    S = PAL["ink"]

    # 1. Soft opaque contact shadow beneath dark board
    hline(img, 4, 27, 15, S[0])
    px(img, 3, 15, S[1])
    px(img, 28, 15, S[1])
    px(img, 2, 14, S[0])
    px(img, 29, 14, S[0])
    px(img, 1, 13, S[1])
    px(img, 30, 13, S[1])

    # 2. Dark wooden board in 3/4 view (top surface y=5..12, front edge y=13..14)
    board_spans = {
        5: (7, 24),
        6: (4, 27),
        7: (2, 29),
        8: (1, 30),
        9: (1, 30),
        10: (1, 30),
        11: (2, 29),
        12: (3, 28),
    }

    # Board top plane fill & wood grain
    for y, (x0, x1) in board_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 5:
                col = DW[0]
            elif y == 6 and (x < 7 or x > 24):
                col = DW[0]
            elif y == 7 and (x < 4 or x > 27):
                col = DW[0]
            elif x < 14 and y <= 8:
                col = DW[4]
            elif x > 24 and y >= 10:
                col = DW[2]
            else:
                col = DW[3]
            px(img, x, y, col)

    # Top-left rim bevel highlight and horizontal wood grain streaks
    hline(img, 18, 23, 6, DW[4])
    hline(img, 5, 8, 7, DW[5])
    hline(img, 2, 4, 8, DW[4])
    hline(img, 11, 19, 11, DW[2])
    hline(img, 5, 10, 12, DW[4])
    hline(img, 14, 21, 12, DW[2])

    # Board front vertical thickness (y=12..14)
    px(img, 1, 11, DW[1])
    px(img, 1, 12, DW[0])
    px(img, 30, 11, DW[1])
    px(img, 30, 12, DW[0])

    px(img, 2, 12, DW[2])
    px(img, 2, 13, DW[0])
    px(img, 29, 12, DW[1])
    px(img, 29, 13, DW[0])

    for x in range(3, 29):
        if x in (3, 28):
            px(img, x, 13, DW[0])
        elif x < 16:
            px(img, x, 13, DW[2])
        else:
            px(img, x, 13, DW[1])
        px(img, x, 14, DW[0])

    # Cast shadows on board from wheel and cut wedge
    draw.rectangle([8, 10, 18, 11], fill=DW[1])
    hline(img, 11, 18, 8, DW[2])
    hline(img, 11, 19, 9, DW[1])
    hline(img, 21, 27, 12, DW[1])

    # 3. Broad yellow cheese wheel (x=2..18, top y=1..5, cylinder depth=5px)
    # Intact front russet rind cylinder (left of V-cutout, x=2..9)
    front_top_y = {2: 3, 3: 3, 4: 4, 5: 4, 6: 4, 7: 5, 8: 5, 9: 5}
    for x, yt in front_top_y.items():
        yb = yt + 5
        if x == 2:
            vline(img, x, yt, yb, R[0])
            continue
        for y in range(yt + 1, yb):
            if x <= 4:
                c = R[3]
            elif x <= 7:
                c = R[4] if y < yb - 1 else R[3]
            else:
                c = R[3] if y < yb - 1 else R[2]
            px(img, x, y, c)
        px(img, x, yb, R[0])
    # Subtle russet rind texture speckles
    px(img, 5, 7, R[3])
    px(img, 8, 8, R[2])

    # Left inner cut wall inside V-notch (x=10..11, facing front-right)
    vline(img, 10, 5, 8, Y[3])
    px(img, 10, 8, Y[2])
    px(img, 10, 9, Y[0])

    vline(img, 11, 4, 7, Y[2])
    px(img, 11, 7, Y[1])
    px(img, 11, 8, Y[0])

    # Back-right inner cut wall inside V-notch (x=12..18, facing front)
    for x in range(12, 18):
        for y in range(3, 7):
            if x == 12:
                c = Y[3]
            elif y == 3:
                c = Y[4] if x <= 16 else Y[3]
            elif y <= 5:
                c = Y[4] if x <= 15 else Y[3]
            else:
                c = Y[3]
            px(img, x, y, c)
        px(img, x, 7, Y[0])

    # Cheese holes on interior cut wall
    px(img, 14, 5, Y[2])
    px(img, 16, 4, Y[1])

    # Outer russet rind slice edge on far-right of cut wall (x=18)
    px(img, 18, 2, R[0])
    vline(img, 18, 3, 5, R[2])
    px(img, 18, 6, R[1])
    px(img, 18, 7, R[0])

    # Top plane of cheese wheel (y=1..5, golden yellow disk with russet rind rim)
    hline(img, 7, 15, 1, R[0])

    # y=2
    hline(img, 4, 6, 2, R[0])
    hline(img, 16, 18, 2, R[0])
    hline(img, 7, 15, 2, Y[4])
    hline(img, 8, 11, 2, Y[5])
    px(img, 7, 2, R[4])
    px(img, 15, 2, R[3])

    # y=3 (intact x=2..11)
    px(img, 2, 3, R[0])
    px(img, 3, 3, R[4])
    hline(img, 4, 11, 3, Y[4])
    hline(img, 5, 8, 3, Y[5])
    px(img, 10, 3, Y[3])
    px(img, 11, 3, Y[3])

    # y=4 (intact x=4..10)
    px(img, 4, 4, R[0])
    px(img, 5, 4, R[4])
    hline(img, 6, 9, 4, Y[4])
    px(img, 8, 4, Y[2])  # tiny top dimple
    px(img, 10, 4, Y[3])

    # y=5 (intact front russet rim lip x=7..9)
    px(img, 5, 5, R[3])
    px(img, 6, 5, R[4])
    px(img, 7, 5, R[4])
    px(img, 8, 5, R[4])
    px(img, 9, 5, R[3])

    # 4. Matching triangular wedge set just forward-right of the gap (x=19..29, y=7..13)
    # Top cut outline
    hline(img, 20, 28, 7, Y[0])

    # y=8: apex at x=20..28
    px(img, 19, 8, Y[0])
    hline(img, 20, 22, 8, Y[5])
    hline(img, 23, 27, 8, Y[4])
    px(img, 28, 8, R[3])
    px(img, 29, 8, R[0])

    # y=9: top yellow triangle + outer russet rim & right wall
    px(img, 20, 9, Y[0])
    hline(img, 21, 25, 9, Y[4])
    px(img, 22, 9, Y[5])
    px(img, 26, 9, R[4])
    px(img, 27, 9, R[2])
    px(img, 28, 9, R[1])
    px(img, 29, 9, R[0])

    # y=10: front corner of top plane + side walls
    px(img, 20, 10, Y[0])
    px(img, 21, 10, Y[4])
    px(img, 22, 10, Y[4])
    px(img, 23, 10, R[4])
    px(img, 24, 10, R[3])
    px(img, 25, 10, R[2])
    px(img, 26, 10, R[2])
    px(img, 27, 10, R[1])
    px(img, 28, 10, R[0])

    # y=11: front-left yellow cut wall + front-right curved russet rind wall
    px(img, 20, 11, Y[0])
    px(img, 21, 11, Y[3])
    px(img, 22, 11, Y[2])  # cheese hole on wedge cut face
    px(img, 23, 11, R[3])
    px(img, 24, 11, R[2])
    px(img, 25, 11, R[1])
    px(img, 26, 11, R[0])
    px(img, 27, 11, R[0])

    # y=12
    px(img, 21, 12, Y[0])
    px(img, 22, 12, Y[3])
    px(img, 23, 12, R[2])
    px(img, 24, 12, R[0])
    px(img, 25, 12, R[0])

    # y=13
    px(img, 22, 13, Y[0])
    px(img, 23, 13, R[0])

    return img


def draw_single_carpet_roll(
    img,
    cx,
    rx,
    cy_top,
    ry_top,
    y_bot,
    main_ramp,
    stripe_fn,
    spiral_ramp,
    spiral_phase,
    seam_nx=0.35,
):
    CRM = PAL["cream"]
    STW = PAL["straw"]

    x_min = int(round(cx - rx))
    x_max = int(round(cx + rx))

    def y_bottom_curve(x):
        nx = max(-1.0, min(1.0, (x - cx) / rx))
        return int(round(y_bot + 2.3 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    # 1. Fringed end at bottom (stout vertical knotted warp tassels resting on ground)
    for x in range(x_min, x_max + 1):
        nx = (x - cx) / rx
        yb = y_bottom_curve(x)
        fringe_len = 3 + ((x * 7 + int(cx)) % 2)
        if x == x_min or x == x_max:
            fringe_len = 2

        # Slight outward splay at very bottom of tassels
        for dy in range(1, fringe_len + 1):
            fy = yb + dy
            if x == x_min:
                col = CRM[0]
            elif x == x_max:
                col = STW[0]
            elif dy == fringe_len:
                col = CRM[0] if (x % 2 == 0) else STW[0]
            else:
                # Alternating light/shadowed tassel strands with top-left light
                strand_hi = (x % 2 == 0)
                if nx < -0.15:
                    col = CRM[5] if strand_hi else CRM[3]
                elif nx < 0.35:
                    col = CRM[4] if strand_hi else CRM[2]
                else:
                    col = CRM[3] if strand_hi else CRM[1]
            px(img, x, fy, col)

        # Splayed corner tassel tips
        if x == x_min and x - 1 >= 1:
            px(img, x - 1, yb + 2, CRM[3])
            px(img, x - 1, yb + 3, CRM[0])
        if x == x_max and x + 1 <= 30:
            px(img, x + 1, yb + 2, CRM[2])
            px(img, x + 1, yb + 3, STW[0])

    # 2. Cylindrical striped body
    seam_x = int(round(cx + seam_nx * rx))
    for x in range(x_min, x_max + 1):
        nx = max(-1.0, min(1.0, (x - cx) / rx))
        y_start = int(round(cy_top))
        yb = y_bottom_curve(x)
        curve_dy = 2.4 * math.sqrt(max(0.0, 1.0 - nx * nx))

        # Cylindrical horizontal shading level (0..5, top-left lighting)
        if nx < -0.72:
            lit = 3
        elif nx < -0.22:
            lit = 4
        elif nx < 0.22:
            lit = 3
        elif nx < 0.65:
            lit = 2
        else:
            lit = 1

        for y in range(y_start, yb + 1):
            v = int(round(y - curve_dy - cy_top))
            ramp, shade_bias = stripe_fn(v, x)

            if x == x_min or x == x_max or y == yb:
                px(img, x, y, ramp[0])
            elif y == yb - 1:
                # Bottom woven hem above fringe
                idx = max(1, min(len(ramp) - 2, lit - 1))
                px(img, x, y, main_ramp[idx])
            else:
                idx = max(1, min(len(ramp) - 1, lit + shade_bias))
                # Vertical outer rug flap edge seam
                if x == seam_x:
                    idx = max(1, idx - 1)
                elif x == seam_x - 1 and nx < 0.5:
                    idx = min(len(ramp) - 1, idx + 1)
                px(img, x, y, ramp[idx])

    # 3. Contrasting 3/4 spiral top plane
    inside = set()
    y0_e = int(math.floor(cy_top - ry_top - 1))
    y1_e = int(math.ceil(cy_top + ry_top + 1))
    for y in range(y0_e, y1_e + 1):
        for x in range(x_min, x_max + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy_top) / ry_top) ** 2
            if d <= 1.0:
                inside.add((x, y))

    for (x, y) in inside:
        is_border = any(
            nb not in inside for nb in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            px(img, x, y, main_ramp[0])
        else:
            u = (x - cx) / rx
            v = (y - cy_top) / ry_top
            plane_lit = -0.55 * u - 0.75 * v
            if plane_lit > 0.22:
                px(img, x, y, main_ramp[4])
            elif plane_lit > -0.28:
                px(img, x, y, main_ramp[3])
            else:
                px(img, x, y, main_ramp[2])

    # Continuous thinned 1px Archimedean spiral coil on top plane
    raw_pts = []
    steps = 360
    t_max = 1.58 * 2.0 * math.pi
    for i in range(steps + 1):
        t = (i / steps) * t_max
        frac = 0.08 + 0.74 * (i / steps)
        ang = t + spiral_phase
        sx = int(round(cx + (rx - 0.5) * frac * math.cos(ang)))
        sy = int(round(cy_top + (ry_top - 0.5) * frac * math.sin(ang)))
        if (sx, sy) in inside:
            # Keep 1px inside the ellipse outline
            is_border = any(
                nb not in inside
                for nb in ((sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1))
            )
            if not is_border:
                if not raw_pts or raw_pts[-1] != (sx, sy):
                    raw_pts.append((sx, sy))

    # Remove 90-degree L-corners so the 1px spiral curve never blobs into 2x2 squares
    thinned = []
    for pt in raw_pts:
        if len(thinned) >= 2:
            p_prev2 = thinned[-2]
            if abs(pt[0] - p_prev2[0]) <= 1 and abs(pt[1] - p_prev2[1]) <= 1:
                thinned.pop()
        thinned.append(pt)

    for (sx, sy) in thinned:
        u = (sx - cx) / rx
        v = (sy - cy_top) / ry_top
        if -0.5 * u - 0.7 * v >= -0.05:
            col = spiral_ramp[min(len(spiral_ramp) - 1, 5)]
        else:
            col = spiral_ramp[min(len(spiral_ramp) - 1, 3)]
        px(img, sx, sy, col)

    # Dark rolled center eye
    cx_i, cy_i = int(round(cx)), int(round(cy_top))
    px(img, cx_i, cy_i, main_ramp[0])


def draw_carpet_rolls():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    S = PAL["ink"]
    RED = PAL["red"]
    BLU = PAL["blue"]
    GRN = PAL["green"]
    YEL = PAL["yellow"]
    ORG = PAL["orange"]
    CRM = PAL["cream"]
    WOOD = PAL["wood"]
    STL = PAL["steel"]

    # 1. Contact shadow under all three uneven fringed bases
    fill_ellipse_shadow(img, 9.0, 42.2, 7.6, 2.3, S[0], S[1])
    fill_ellipse_shadow(img, 22.0, 43.2, 7.6, 2.3, S[0], S[1])
    fill_ellipse_shadow(img, 15.5, 45.0, 8.2, 2.4, S[0], S[1])

    # Stripe pattern callbacks for each carpet
    def stripe_red(v, x):
        m = v % 8
        if m in (0, 3):
            return CRM, 1
        if m in (1, 2):
            if (x + m) % 3 == 0:
                return RED, 0
            return YEL, 1
        if m == 6 and (x % 2 == 0):
            return RED, 1
        return RED, 0

    def stripe_blue(v, x):
        m = v % 9
        if m in (0, 3):
            return CRM, 1
        if m in (1, 2):
            if (x + m) % 3 == 1:
                return CRM, 1
            return ORG, 1
        if m == 6 and (x % 2 == 1):
            return CRM, 0
        return BLU, 0

    def stripe_green(v, x):
        m = v % 8
        if m in (0, 3):
            return YEL, 1
        if m in (1, 2):
            if (x + v) % 2 == 0:
                return CRM, 1
            return RED, 1
        if m == 5 and (x % 3 == 0):
            return YEL, 0
        return GRN, 0

    # 2. Back-left tallest roll (Crimson Red, y_top ~ 1..11)
    draw_single_carpet_roll(
        img,
        cx=9.0,
        rx=7.0,
        cy_top=6.0,
        ry_top=4.6,
        y_bot=39,
        main_ramp=RED,
        stripe_fn=stripe_red,
        spiral_ramp=CRM,
        spiral_phase=0.45,
        seam_nx=-0.35,
    )

    # 3. Back-right medium roll (Royal Blue, y_top ~ 5..15)
    draw_single_carpet_roll(
        img,
        cx=22.0,
        rx=7.0,
        cy_top=10.0,
        ry_top=4.6,
        y_bot=40,
        main_ramp=BLU,
        stripe_fn=stripe_blue,
        spiral_ramp=YEL,
        spiral_phase=2.3,
        seam_nx=0.4,
    )

    # Ambient occlusion shadow on back rolls behind front roll
    for y in range(13, 41):
        if img.getpixel((7, y))[3] == 255 and img.getpixel((7, y)) != RED[0]:
            px(img, 7, y, RED[1])
        if img.getpixel((24, y))[3] == 255 and img.getpixel((24, y)) != BLU[0]:
            px(img, 24, y, BLU[1])

    # 4. Front-center shortest stout roll (Emerald Green, y_top ~ 11..20)
    draw_single_carpet_roll(
        img,
        cx=15.5,
        rx=7.5,
        cy_top=15.5,
        ry_top=4.6,
        y_bot=42,
        main_ramp=GRN,
        stripe_fn=stripe_green,
        spiral_ramp=CRM,
        spiral_phase=4.1,
        seam_nx=0.28,
    )

    # 5. Wide leather strap cinching around all three striped bodies + metal buckle
    def strap_top_y(x):
        if x <= 8:
            nx = (x - 8.5) / 7.5
            y_c = 25.5 + 2.2 * math.sqrt(max(0.0, 1.0 - nx * nx))
            if x == 8:
                y_c -= 0.6  # pinch into crease between roll 1 and roll 3
            return int(round(y_c))
        elif x <= 23:
            nx = (x - 15.5) / 8.0
            y_c = 27.2 + 2.2 * math.sqrt(max(0.0, 1.0 - nx * nx))
            if x in (8, 23):
                y_c -= 0.6
            return int(round(y_c))
        else:
            nx = (x - 22.5) / 7.5
            y_c = 26.0 + 2.1 * math.sqrt(max(0.0, 1.0 - nx * nx))
            return int(round(y_c))

    strap_h = 7  # Wide 7px leather strap (5px leather face + 1px top/bottom WOOD[0] outline)

    # Cast 1px shadow directly below the strap onto each carpet roll
    all_color_to_dark = {}
    for rmp in (RED, BLU, GRN, YEL, ORG, CRM):
        for i in range(1, len(rmp)):
            all_color_to_dark[rmp[i]] = rmp[max(1, i - 1)]

    for x in range(2, 30):
        sy_shadow = strap_top_y(x) + strap_h
        cur = img.getpixel((x, sy_shadow))
        if cur in all_color_to_dark:
            px(img, x, sy_shadow, all_color_to_dark[cur])

    # Render leather strap body (x=1..30, protruding 1px proud at outer edges)
    for x in range(1, 31):
        yt = strap_top_y(x)
        yb = yt + strap_h - 1
        if x in (1, 30):
            vline(img, x, yt + 1, yb - 1, WOOD[0])
            continue

        # Horizontal bundle lighting + crease indentation at x=8 and x=23
        if x in (8, 23):
            base_idx = 2
        elif x < 7:
            base_idx = 5
        elif x < 14:
            base_idx = 4
        elif x < 21:
            base_idx = 4
        elif x < 26:
            base_idx = 3
        else:
            base_idx = 2

        px(img, x, yt, WOOD[0])
        px(img, x, yb, WOOD[0])

        for dy in range(1, strap_h - 1):
            y = yt + dy
            if dy == 1:
                idx = min(6, base_idx + 1)
                # Subtle top stitch dash
                if x % 2 == 1 and x not in (8, 23):
                    idx = max(2, base_idx)
            elif dy == strap_h - 2:
                idx = max(1, base_idx - 1)
            else:
                idx = base_idx
            px(img, x, y, WOOD[idx])

    # Belt punch holes on right side of front strap and overlapping leather strap tip
    for hx in (20, 22):
        px(img, hx, strap_top_y(hx) + 3, WOOD[1])

    # Overlapping leather strap tail end extending to x=19 (just right of buckle)
    yt_tip = strap_top_y(19)
    vline(img, 19, yt_tip + 1, yt_tip + strap_h - 2, WOOD[0])
    vline(img, 18, yt_tip + 2, yt_tip + strap_h - 3, WOOD[5])

    # Heavy steel buckle centered slightly left on front roll (x=12..16)
    bx0, bx1 = 12, 16
    by0 = strap_top_y(14) - 1
    by1 = strap_top_y(14) + strap_h

    for y in range(by0, by1 + 1):
        for x in range(bx0, bx1 + 1):
            is_outer = (x in (bx0, bx1)) or (y in (by0, by1))
            is_frame = (x in (bx0 + 1, bx1 - 1)) or (y in (by0 + 1, by1 - 1))
            if (x, y) in ((bx0, by0), (bx1, by0), (bx0, by1), (bx1, by1)):
                # Slightly chamfered corners: outline pixel inside
                px(img, x, y, STL[0])
            elif is_outer:
                px(img, x, y, STL[0])
            elif is_frame:
                if y == by0 + 1 and x <= bx0 + 2:
                    px(img, x, y, STL[6])
                elif y == by0 + 1 or x == bx0 + 1:
                    px(img, x, y, STL[5])
                elif x == bx1 - 1:
                    px(img, x, y, STL[4])
                else:
                    px(img, x, y, STL[3])
            else:
                # Inner window showing dark leather & center steel tongue pin
                if y == (by0 + by1) // 2:
                    px(img, x, y, STL[5])
                else:
                    px(img, x, y, WOOD[2])

    return img


def draw_pumpkin():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    O = PAL["orange"]
    G = PAL["foliage"]
    S = PAL["ink"]

    # Explicit 16x16 pixel map for crisp 1x squat ribbed pumpkin with blocky green stem
    # Legend:
    # '.' transparent
    # 's', 'z' contact shadow (ink[0], ink[1])
    # '0'..'5' orange ramp shades (O[0] outline, O[1]..O[2] deep amber ribs/shadow, O[3]..O[5] lit lobes)
    # 'g'..'l' foliage green ramp shades (G[0]..G[5])
    rows = [
        "................",  # 0
        "......gggg......",  # 1: blocky stem top outline
        "......glkg......",  # 2: stem 3/4 top plane
        "....00gkjg00....",  # 3: stem front + back shoulder outline
        "...044hijg330...",  # 4: stem base + back top shoulders
        "..04522hg22320..",  # 5: stem socket + top rib grooves radiating out
        ".04425244232320.",  # 6: upper 3/4 top-plane lobes & amber ribs
        ".04254254243120.",  # 7: shoulder highlights + 4 deep amber ribs
        ".04243243132120.",  # 8: squat front face
        ".03243143132110.",  # 9: squat front face mid
        ".03143143132110.",  # 10: lower belly
        ".03133132122110.",  # 11: lower belly shading
        ".02212132121110.",  # 12: ribs curving inward toward base
        "..011212111110..",  # 13: rounded lower rim above flat bottom
        "..s0000000000s..",  # 14: 10px flattened underside + corner shadow
        "..zssssssssssz..",  # 15: soft opaque contact shadow
    ]

    cmap = {
        "s": S[0],
        "z": S[1],
        "0": O[0],
        "1": O[1],
        "2": O[2],
        "3": O[3],
        "4": O[4],
        "5": O[5],
        "g": G[0],
        "h": G[1],
        "i": G[2],
        "j": G[3],
        "k": G[4],
        "l": G[5],
    }

    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                px(img, x, y, cmap[ch])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-market-cheese-wheel", (32, 16), draw_cheese_wheel()),
        ("fa-market-carpet-rolls", (32, 48), draw_carpet_rolls()),
        ("fa-market-pumpkin", (16, 16), draw_pumpkin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()