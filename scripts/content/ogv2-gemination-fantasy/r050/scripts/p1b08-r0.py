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


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_span(img, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def fill_vspan(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put_px(img, x, y, color)


def is_boundary(mask, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def draw_comet_tail_armchair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fw = PAL["floorwood"]
    yl = PAL["yellow"]
    nv = PAL["navy"]
    sh_outer = PAL["pavement"][0]
    sh_inner = PAL["asphalt"][0]

    # 1. Floor contact shadow under armchair base and wooden runners
    fill_span(img, 30, 3, 20, sh_outer)
    fill_span(img, 29, 2, 22, sh_outer)
    fill_span(img, 29, 4, 19, sh_inner)
    fill_span(img, 28, 2, 22, sh_inner)

    runner_a_cols = {
        15: (9, 14),
        16: (8, 13),
        17: (7, 12),
        18: (6, 11),
        19: (6, 11),
        20: (5, 10),
        21: (5, 9),
        22: (4, 8),
        23: (4, 8),
        24: (3, 7),
        25: (3, 6),
        26: (2, 5),
        27: (2, 5),
        28: (2, 4),
        29: (2, 3),
    }
    runner_b_cols = {
        20: (20, 25),
        21: (18, 23),
        22: (16, 21),
        23: (15, 20),
        24: (13, 18),
        25: (12, 16),
        26: (10, 14),
        27: (9, 13),
        28: (8, 11),
        29: (7, 10),
        30: (7, 9),
    }

    for x, (_, y1) in runner_a_cols.items():
        if x >= 22:
            put_px(img, x, y1 + 1, sh_outer)
    for x, (_, y1) in runner_b_cols.items():
        put_px(img, x, y1 + 1, sh_outer)
        if x <= 25:
            put_px(img, x, y1 + 2, sh_outer)

    # 2. Swept-back wooden comet-tail runners (behind chair)
    def render_runner(cols_dict, lit_boost=0):
        mask = {(x, y) for x, (y0, y1) in cols_dict.items() for y in range(y0, y1 + 1)}
        for x, (y0, y1) in cols_dict.items():
            h = y1 - y0 + 1
            for y in range(y0, y1 + 1):
                if is_boundary(mask, x, y) and h >= 3:
                    col = fw[0]
                elif h <= 2:
                    col = fw[4] if y == y0 else fw[0]
                else:
                    rel = y - y0
                    if rel == 1:
                        idx = 5 if (x + y) % 4 != 0 else 4
                    elif rel == 2 and h >= 5:
                        idx = 4 if (x % 3 != 0) else 3
                    elif rel == h - 2:
                        idx = 1 if lit_boost == 0 else 2
                    else:
                        idx = 2 + lit_boost
                    col = fw[min(5, max(1, idx))]
                put_px(img, x, y, col)

    render_runner(runner_a_cols, lit_boost=1)
    render_runner(runner_b_cols, lit_boost=0)
    # Crisp comet tips with warm highlight core
    put_px(img, 29, 2, fw[0])
    put_px(img, 28, 3, fw[5])
    put_px(img, 30, 7, fw[0])
    put_px(img, 29, 8, fw[4])

    # 3. Gold five-pointed star backrest (3D extruded + faceted)
    star_poly = [
        (12, 3),
        (15, 9),
        (21, 10),
        (16, 14),
        (18, 20),
        (12, 17),
        (6, 20),
        (8, 14),
        (3, 10),
        (9, 9),
    ]
    mask_img = Image.new("L", (32, 32), 0)
    mdraw = ImageDraw.Draw(mask_img)
    mdraw.polygon(star_poly, fill=255, outline=255)
    front_star = {
        (x, y)
        for y in range(32)
        for x in range(32)
        if mask_img.getpixel((x, y)) > 0
    }
    back_star = {(x + 1, y) for (x, y) in front_star} | {
        (x + 1, y - 1) for (x, y) in front_star if y <= 11
    }
    star_all = front_star | back_star

    cx, cy = 12.0, 12.5
    arm_angles = [-math.pi / 2 + k * (2 * math.pi / 5) for k in range(5)]

    for (x, y) in star_all:
        if is_boundary(star_all, x, y):
            put_px(img, x, y, yl[0])
            continue
        if (x, y) not in front_star:
            put_px(img, x, y, yl[1] if y > 10 else yl[2])
            continue

        dx = x - cx
        dy = y - cy
        dist = math.hypot(dx, dy)
        if dist <= 2.3:
            if dx + dy < -0.5:
                col = yl[5]
            elif dx + dy < 1.2:
                col = yl[4]
            else:
                col = yl[3]
            put_px(img, x, y, col)
            continue

        ang = math.atan2(dy, dx)
        best_k = 0
        best_diff = 999.0
        signed_diff = 0.0
        for k, a0 in enumerate(arm_angles):
            d = (ang - a0 + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < best_diff:
                best_diff = abs(d)
                best_k = k
                signed_diff = d

        # Facet shading per arm half with top-left light source
        if best_k == 0:  # Top spike
            col = yl[5] if signed_diff <= 0.08 else yl[3]
        elif best_k == 4:  # Upper-left spike
            col = yl[5] if signed_diff >= -0.05 else yl[3]
        elif best_k == 1:  # Upper-right spike
            col = yl[4] if signed_diff <= 0.0 else yl[2]
        elif best_k == 3:  # Lower-left spike
            col = yl[4] if signed_diff >= 0.0 else yl[2]
        else:  # Lower-right spike
            col = yl[3] if signed_diff <= 0.0 else yl[1]

        put_px(img, x, y, col)

    # Extra crisp golden ridge highlights inside upper & left star points
    for ry in range(4, 11):
        put_px(img, 12, ry, yl[5])
    for rx in range(5, 11):
        put_px(img, rx, 10 if rx <= 7 else 11, yl[5])

    # 4. Front wooden runner toes peeking under low armchair
    for x0 in (4, 17):
        is_left = x0 == 4
        for x in range(x0, x0 + 4):
            for y in range(27, 30):
                if x in (x0, x0 + 3) or y == 29:
                    put_px(img, x, y, fw[0])
                elif y == 27:
                    put_px(img, x, y, fw[5] if is_left else fw[4])
                else:
                    put_px(img, x, y, fw[3] if is_left else fw[2])

    # Connect right runner under right armrest edge
    put_px(img, 20, 26, fw[3])
    put_px(img, 21, 25, fw[3])
    put_px(img, 21, 26, fw[0])
    put_px(img, 22, 25, fw[0])

    # 5. Low indigo armchair (seat top plane, front apron, rolled armrests)
    # Seat block (x=6..18, y=18..27)
    for y in range(18, 28):
        for x in range(6, 19):
            if y == 18:
                col = nv[0] if x in (6, 18) else nv[1]
            elif 19 <= y <= 23:
                # Top plane of plush low cushion (3/4 view)
                if y == 19:
                    col = nv[3] if x < 15 else nv[2]
                elif 20 <= y <= 22 and 7 <= x <= 14:
                    col = nv[5] if (y <= 21 and x <= 12) else nv[4]
                elif x >= 16:
                    col = nv[3]
                else:
                    col = nv[4]
            elif y == 24:
                # Rounded cushion front bullnose edge
                col = nv[4] if x <= 11 else (nv[3] if x <= 15 else nv[2])
            elif y == 25:
                # Recessed seam & upper front skirt
                col = nv[1] if y == 25 and x % 2 == 0 else nv[2]
            elif y == 26:
                col = nv[2] if x <= 12 else nv[1]
            else:
                col = nv[0]
            put_px(img, x, y, col)

    # Cushion tuft dimples on seat top plane
    put_px(img, 10, 21, nv[2])
    put_px(img, 9, 20, nv[5])
    put_px(img, 14, 21, nv[2])
    put_px(img, 13, 20, nv[5])

    # Left rolled armrest (x=2..6, y=16..27)
    left_arm = {
        (x, y)
        for y in range(16, 28)
        for x in range(2, 7)
        if not (y == 16 and x in (2, 6)) and not (y == 27 and x == 2)
    }
    for (x, y) in left_arm:
        if is_boundary(left_arm, x, y):
            col = nv[0]
        elif y <= 21:
            # Top curved plane of left armrest
            col = nv[5] if x <= 4 else nv[4]
        else:
            # Front scroll face of left armrest
            if (x, y) in ((4, 23), (3, 24)):
                col = nv[4]
            elif (x, y) == (4, 24):
                col = nv[1]
            else:
                col = nv[3] if x <= 4 else nv[2]
        put_px(img, x, y, col)

    # Right rolled armrest (x=18..22, y=16..27)
    right_arm = {
        (x, y)
        for y in range(16, 28)
        for x in range(18, 23)
        if not (y == 16 and x in (18, 22)) and not (y == 27 and x == 22)
    }
    for (x, y) in right_arm:
        if is_boundary(right_arm, x, y):
            col = nv[0]
        elif y <= 21:
            # Top curved plane of right armrest
            col = nv[4] if x == 19 else nv[3]
        else:
            # Shaded front face of right armrest
            if (x, y) == (20, 23):
                col = nv[3]
            elif (x, y) == (20, 24):
                col = nv[1]
            else:
                col = nv[2] if x == 19 else nv[1]
        put_px(img, x, y, col)

    return img


def draw_rainbow_boot_planter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    sh_outer = PAL["pavement"][0]
    sh_inner = PAL["asphalt"][0]

    # Violet sole ramp constructed from exact palette violet tones
    violet = [
        PAL["ink"][0],       # #1a1226 darkest violet outline
        PAL["ink"][1],       # #2b203f deep violet shadow
        PAL["rooftile"][1],  # #562945 rich plum-violet mid-dark
        PAL["ink"][2],       # #3d2f52 dusty violet mid
        PAL["concrete"][1],  # #544c68 light violet face
        PAL["white"][0],     # #6e6a84 top-left welt highlight
    ]

    stripes = [
        PAL["red"],
        PAL["orange"],
        PAL["yellow"],
        PAL["green"],
        PAL["blue"],
        PAL["navy"],
    ]

    # 1. Floor contact shadow
    fill_span(img, 30, 3, 27, sh_outer)
    fill_span(img, 30, 5, 25, sh_inner)
    fill_span(img, 29, 2, 28, sh_outer)

    # 2. Back rim of open boot cuff & dark soil interior (above heel, x=12..27)
    cuff_back = {
        (x, y)
        for y in range(10, 15)
        for x in range(12, 28)
        if ((x - 19.5) / 7.8) ** 2 + ((y - 12.2) / 2.3) ** 2 <= 1.0
    }
    for (x, y) in cuff_back:
        if is_boundary(cuff_back, x, y):
            put_px(img, x, y, PAL["red"][0])
        else:
            soil_col = PAL["soil"][0] if y >= 12 else (PAL["soil"][2] if x < 18 else PAL["soil"][1])
            put_px(img, x, y, soil_col)

    # 3. Boot upper body silhouette (broad 3/4 shaft + rounded 3/4 toe dome)
    row_spans = {
        12: (12, 27),
        13: (12, 27),
        14: (12, 27),
        15: (12, 26),
        16: (11, 26),
        17: (8, 26),
        18: (5, 26),
        19: (4, 26),
        20: (3, 27),
        21: (2, 27),
        22: (2, 27),
        23: (2, 27),
        24: (3, 27),
        25: (4, 26),
    }
    boot_mask = {(x, y) for y, (x0, x1) in row_spans.items() for x in range(x0, x1 + 1)}

    for (x, y) in boot_mask:
        if y <= 13 and ((x - 19.5) / 6.6) ** 2 + ((y - 12.0) / 1.7) ** 2 <= 1.0:
            continue

        # 3D perspective curve for horizontal rainbow stripes wrapping cylinder & toe dome
        if x >= 13:
            curve = 1.4 * math.sin(math.pi * (x - 12.0) / 15.5)
        else:
            # Curve up over the broad 3/4 toe instep & wrap down front bumper
            curve = 0.9 * math.sin(math.pi * (x - 2.0) / 12.0) - 0.35 * (13 - x) / 11.0

        y_eff = y - curve
        if y_eff < 14.2:
            s_idx = 0  # Red
        elif y_eff < 16.5:
            s_idx = 1  # Orange
        elif y_eff < 18.8:
            s_idx = 2  # Yellow
        elif y_eff < 21.1:
            s_idx = 3  # Green
        elif y_eff < 23.3:
            s_idx = 4  # Blue
        else:
            s_idx = 5  # Indigo (above Violet sole)

        ramp = stripes[s_idx]
        x0, x1 = row_spans[y]

        # Material-locked outer outline (darkest shade of each stripe's own ramp)
        is_edge = (x == x0) or (x == x1) or ((x, y - 1) not in boot_mask and y >= 17)
        if is_edge:
            put_px(img, x, y, ramp[0])
            continue

        # 3D volumetric lighting across shaft cylinder & broad toe dome
        if x >= 13:
            nx = (x - 19.5) / 7.5
            if -0.62 <= nx <= -0.32:
                shade = 5  # Wet-rubber vertical specular highlight
            elif nx < 0.05:
                shade = 4
            elif nx < 0.42:
                shade = 3
            elif nx < 0.72:
                shade = 2
            else:
                shade = 1
        else:
            # Spherical dome lighting on broad 3/4 toe box (light from top-left)
            dx = (x - 7.5) / 6.0
            dy = (y - 20.0) / 4.5
            light = -0.55 * dx - 0.75 * dy
            if light > 0.42 and 4 <= x <= 10 and 18 <= y <= 21:
                shade = 5  # Glossy toe-crown highlight
            elif light > 0.12:
                shade = 4
            elif light > -0.25:
                shade = 3
            elif light > -0.55:
                shade = 2
            else:
                shade = 1

        put_px(img, x, y, ramp[shade])

    # Small rubber pull-loop tab on back-right of cuff
    for py in range(12, 15):
        for px_x in range(27, 30):
            if px_x == 29 or py in (12, 14):
                put_px(img, px_x, py, PAL["red"][0])
            else:
                put_px(img, px_x, py, PAL["red"][3])

    # 4. Violet lugged sole with protruding 3/4 welt shelf around toe & heel block
    sole_mask = set()
    # Upper welt rim wrapping around broad toe
    for x in range(2, 28):
        sole_mask.add((x, 26))
    for x in range(2, 5):
        sole_mask.add((x, 25))
    # Forefoot & heel block depth
    for x in range(2, 28):
        sole_mask.add((x, 27))
    for x in range(3, 18):
        sole_mask.add((x, 28))
    for x in range(20, 28):
        sole_mask.add((x, 28))
    # Lugged bottom tread teeth
    for x in range(4, 17):
        if x not in (8, 12):
            sole_mask.add((x, 29))
    for x in range(20, 27):
        if x != 23:
            sole_mask.add((x, 29))

    for (x, y) in sorted(sole_mask, key=lambda p: p[1]):
        if y == 29 or x in (2, 27) or (y == 28 and x in (3, 17, 20)):
            col = violet[0]
        elif y == 25 or (y == 26 and x <= 13):
            col = violet[5] if x <= 8 else violet[4]
        elif y == 26:
            col = violet[3] if x <= 21 else violet[2]
        elif y == 27:
            if x <= 10:
                col = violet[4]
            elif x <= 17:
                col = violet[2]
            elif x <= 19:
                col = violet[1]  # Arch recess shadow
            elif x <= 23:
                col = violet[3]
            else:
                col = violet[1]
        else:
            col = violet[2] if x <= 14 else violet[1]
        put_px(img, x, y, col)

    # 5. Green foliage leaves tucked at cuff edges + Tuft of white cloudlike blossoms
    fl = PAL["foliage"]
    leaf_pixels = [
        (11, 10, 0), (12, 10, 4), (13, 10, 5), (11, 11, 0), (12, 11, 3), (13, 11, 4), (12, 12, 1),
        (26, 10, 4), (27, 10, 0), (25, 11, 3), (26, 11, 2), (27, 11, 0), (26, 12, 1),
    ]
    for lx, ly, lidx in leaf_pixels:
        put_px(img, lx, ly, fl[lidx])

    wh = PAL["white"]
    puffs = [
        (15.0, 6.8, 4.3, 3.6),
        (19.5, 4.8, 4.9, 3.8),
        (23.8, 7.0, 4.2, 3.5),
        (13.5, 9.5, 3.2, 2.5),
        (19.5, 9.2, 5.2, 3.1),
        (25.0, 9.6, 3.1, 2.4),
    ]

    blossom_mask = set()
    puff_owner = {}
    for y in range(1, 14):
        for x in range(10, 30):
            best_val = -1.0
            best_i = -1
            for i, (px_c, py_c, rx, ry) in enumerate(puffs):
                val = 1.0 - (((x - px_c) / rx) ** 2 + ((y - py_c) / ry) ** 2)
                if val >= 0.0 and val > best_val:
                    best_val = val
                    best_i = i
            if best_i >= 0:
                blossom_mask.add((x, y))
                puff_owner[(x, y)] = (best_i, best_val)

    for (x, y) in blossom_mask:
        if is_boundary(blossom_mask, x, y):
            put_px(img, x, y, wh[0])
            continue
        p_idx, val = puff_owner[(x, y)]
        px_c, py_c, rx, ry = puffs[p_idx]
        nx = (x - px_c) / rx
        ny = (y - py_c) / ry
        # Soft internal scalloped cloud-puff clefts + top-left lighting
        light = -0.55 * nx - 0.75 * ny - 0.12 * ((x - 18.0) / 10.0)
        if val < 0.16 and ny > 0.1:
            col = wh[2]
        elif light > 0.35:
            col = wh[6]
        elif light > 0.08:
            col = wh[5]
        elif light > -0.22:
            col = wh[4]
        elif light > -0.50:
            col = wh[3]
        elif y >= 11:
            col = wh[1]
        else:
            col = wh[2]
        put_px(img, x, y, col)

    # Subtle tiny blossom floret centers & petal highlights inside the cloud puffs
    for fx, fy in ((15, 5), (19, 4), (22, 6), (17, 8), (23, 9)):
        put_px(img, fx, fy, PAL["cream"][5])
        put_px(img, fx - 1, fy, wh[6])
        put_px(img, fx, fy - 1, wh[6])
        put_px(img, fx + 1, fy, wh[5])

    # 6. Overlap front curved lip of Red open cuff so blossoms clearly rise FROM inside cuff
    for x in range(12, 28):
        curve_y = 14 if 15 <= x <= 24 else 13
        if x in (12, 27):
            put_px(img, x, 12, PAL["red"][0])
            put_px(img, x, 13, PAL["red"][0])
        else:
            # Crisp dark inner cuff seam + glossy rolled red cuff rim
            put_px(img, x, curve_y - 1, PAL["red"][0])
            if 14 <= x <= 18:
                rim_col = PAL["red"][5]
            elif x <= 22:
                rim_col = PAL["red"][4]
            elif x <= 25:
                rim_col = PAL["red"][3]
            else:
                rim_col = PAL["red"][2]
            put_px(img, x, curve_y, rim_col)

    return img


def draw_moonbite_desk():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    mp = PAL["cedar"]      # Pale maple ramp (#3b2634 .. #e6c898)
    cr = PAL["cream"]      # Pale specular maple sheen (#f2e8c4, #faf3dc)
    bl = PAL["blue"]       # Dark blue drawers (#101a40 .. #a0c0e0)
    yl = PAL["yellow"]     # Brass drawer knobs
    sh_outer = PAL["pavement"][0]
    sh_inner = PAL["asphalt"][0]

    # 1. Contact shadows under rear support legs and front drawer pedestals/feet
    for lx0 in (15, 30):
        fill_span(img, 24, lx0 - 1, lx0 + 3, sh_outer)
        fill_span(img, 23, lx0, lx0 + 2, sh_inner)

    for dx0 in (4, 33):
        fill_span(img, 30, dx0, dx0 + 10, sh_outer)
        fill_span(img, 30, dx0 + 1, dx0 + 9, sh_inner)
        fill_span(img, 29, dx0, dx0 + 10, sh_outer)

    # 2. Rear pale-maple support legs & curved under-arch modesty apron (inside cutout)
    for lx0, is_left in ((15, True), (30, False)):
        for y in range(12, 24):
            for x in range(lx0, lx0 + 3):
                if x in (lx0, lx0 + 2) or y == 23:
                    col = mp[0]
                else:
                    col = mp[3] if (is_left and y >= 15) else mp[2]
                put_px(img, x, y, col)

    # Modesty apron tucked beneath center crescent bridge (x=15..32, y=11..14)
    for x in range(15, 33):
        arch_y = int(round(20.5 - 11.2 * math.sqrt(max(0.0, 1.0 - ((x - 23.5) / 10.8) ** 2))))
        for dy in range(1, 5):
            y = arch_y + dy
            if dy == 4:
                put_px(img, x, y, mp[0])
            elif dy == 3:
                put_px(img, x, y, mp[2] if x < 24 else mp[1])
            else:
                put_px(img, x, y, mp[1])

    # 3. Sturdy short pale-maple corner feet beneath each forward-pointing drawer unit
    foot_xs = [(5, 7, True), (11, 13, True), (34, 36, False), (40, 42, False)]
    for fx0, fx1, is_left in foot_xs:
        for y in range(27, 30):
            for x in range(fx0, fx1 + 1):
                if x in (fx0, fx1) or y == 29:
                    put_px(img, x, y, mp[0])
                else:
                    put_px(img, x, y, mp[4] if is_left else mp[3])

    # 4. Dark blue drawer unit beneath each forward-pointing crescent tip
    # Left drawer box: x=5..13, y=17..27; Right drawer box: x=34..42, y=17..27
    for side in ("left", "right"):
        x0, x1 = (5, 13) if side == "left" else (34, 42)
        box_mask = {(x, y) for y in range(17, 28) for x in range(x0, x1 + 1)}
        for (x, y) in box_mask:
            if x in (x0, x1) or y in (17, 27):
                put_px(img, x, y, bl[0])
                continue
            if side == "left":
                if x == x0 + 1:
                    # Lit outer-left side cheek rising up under curved wing
                    col = bl[3] if y <= 24 else bl[2]
                elif x == x1 - 1:
                    # Shaded inner-right cheek facing chair cutout
                    col = bl[1]
                else:
                    # Front drawer face (y=21..26)
                    if y == 21:
                        col = bl[0]  # Shadow seam directly under maple overhang
                    elif y == 22:
                        col = bl[4] if x <= x0 + 5 else bl[3]
                    elif y == 26:
                        col = bl[1]
                    else:
                        col = bl[2] if (x + y) % 5 != 0 else bl[3]
            else:
                if x == x0 + 1:
                    # Inner-left cheek catching angled top-left light
                    col = bl[2]
                elif x == x1 - 1:
                    # Shaded outer-right side cheek
                    col = bl[1]
                else:
                    # Front drawer face (slightly shaded right side)
                    if y == 21:
                        col = bl[0]
                    elif y == 22:
                        col = bl[3]
                    elif y >= 25 or x >= x1 - 2:
                        col = bl[1]
                    else:
                        col = bl[2]
            put_px(img, x, y, col)

        # Gleaming brass drawer pull handle centered on each dark blue drawer face
        hx = 9 if side == "left" else 38
        put_px(img, hx - 1, 24, yl[5] if side == "left" else yl[4])
        put_px(img, hx, 24, yl[3] if side == "left" else yl[2])
        put_px(img, hx - 1, 25, bl[0])
        put_px(img, hx, 25, bl[0])

    # 5. Crescent pale-maple writing desktop (top plane + 2px sculpted vertical slab rim)
    top_plane = set()
    for y in range(2, 20):
        for x in range(3, 45):
            in_outer = ((x - 23.5) / 20.5) ** 2 + ((y - 12.8) / 10.0) ** 2 <= 1.0
            out_inner = ((x - 23.5) / 10.8) ** 2 + ((y - 20.5) / 11.2) ** 2 > 1.0
            if in_outer and out_inner:
                top_plane.add((x, y))

    slab_edge = set()
    for (x, y) in top_plane:
        for dy in (1, 2):
            if (x, y + dy) not in top_plane:
                slab_edge.add((x, y + dy))

    desk_all = top_plane | slab_edge

    # Render vertical front thickness of pale-maple crescent slab
    for (x, y) in slab_edge:
        if is_boundary(desk_all, x, y) or (x, y + 1) not in desk_all:
            put_px(img, x, y, mp[0])
        else:
            # Smooth 3/4 shading around outer wings, forward tips, and inner cutout wall
            if x < 14:
                col = mp[4] if x <= 9 else mp[3]
            elif x <= 24:
                col = mp[2]
            elif x < 34:
                col = mp[3]  # Right inner cutout catches top-left light
            else:
                col = mp[3] if x <= 38 else mp[2]
            put_px(img, x, y, col)

    # Render top plane of pale-maple crescent with woodgrain arcs & bevel highlights
    for (x, y) in top_plane:
        if (
            (x - 1, y) not in top_plane
            and (x - 1, y) not in slab_edge
            or (x + 1, y) not in top_plane
            and (x + 1, y) not in slab_edge
            or (x, y - 1) not in top_plane
        ):
            put_px(img, x, y, mp[0])
            continue

        # Front rim line separating top plane from front vertical slab edge
        if (x, y + 1) in slab_edge:
            if x < 20:
                put_px(img, x, y, cr[5])
            elif x < 34:
                put_px(img, x, y, mp[5] if x >= 25 else mp[4])
            else:
                put_px(img, x, y, mp[5])
            continue

        # Top-left rim highlight just inside upper-left outer outline
        if (x, y - 2) not in top_plane and x <= 28:
            put_px(img, x, y, cr[6] if x <= 18 else cr[5])
            continue

        # Global top-left to bottom-right maple illumination + curved woodgrain
        illum = (23.5 - x) * 0.45 + (11.0 - y) * 0.85
        grain_r = math.hypot((x - 23.5) * 0.62, y - 18.5)
        grain_wave = math.sin(grain_r * 2.1 + 0.15 * x)

        if illum > 4.5:
            col = cr[5] if grain_wave > -0.45 else mp[6]
        elif illum > -1.5:
            if grain_wave > 0.65:
                col = cr[5]
            elif grain_wave < -0.65:
                col = mp[5]
            else:
                col = mp[6]
        elif illum > -8.5:
            col = mp[6] if grain_wave > 0.55 else (mp[4] if grain_wave < -0.7 else mp[5])
        else:
            col = mp[5] if grain_wave > 0.4 else mp[4]

        put_px(img, x, y, col)

    return img


def validate_sprite(name, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{name}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )

    if opaque_count == 0:
        raise ValueError(f"{name}: sprite is completely transparent")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    random.seed(1337)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-comet-tail-armchair", (32, 32), draw_comet_tail_armchair()),
        ("fa-rainbow-boot-planter", (32, 32), draw_rainbow_boot_planter()),
        ("fa-moonbite-desk", (48, 32), draw_moonbite_desk()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()