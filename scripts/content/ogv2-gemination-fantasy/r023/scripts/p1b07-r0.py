import math
import os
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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(draw, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        draw.point((x, y), fill=color)


def bowed_capsule_val(px, py, x1, y1, r1, x2, y2, r2, bulge=0.0):
    dx = x2 - x1
    dy = y2 - y1
    seg_len_sq = dx * dx + dy * dy
    if seg_len_sq == 0.0:
        t = 0.0
    else:
        t = ((px - x1) * dx + (py - y1) * dy) / seg_len_sq
        t = max(0.0, min(1.0, t))
    cx = x1 + t * dx
    cy = y1 + t * dy
    dist = math.hypot(px - cx, py - cy)
    rad = r1 * (1.0 - t) + r2 * t + bulge * 4.0 * t * (1.0 - t)
    if rad <= 0.0:
        return 999.0
    return dist / rad


def compute_outline(mask, w, h):
    out = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if x == 0 or x == w - 1 or y == 0 or y == h - 1:
                out[y][x] = True
            elif not (mask[y][x - 1] and mask[y][x + 1] and mask[y - 1][x] and mask[y + 1][x]):
                out[y][x] = True
    return out


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def draw_chestnut_husk():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    moss = PAL["moss"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    maple = PAL["maple"]
    cha = PAL["cha"]

    # 1. Ground contact shadow under front lobes and central base
    for y in range(24, 31):
        for x in range(2, 30):
            d_left = math.hypot((x - 8.8) / 5.6, (y - 27.6) / 2.2)
            d_right = math.hypot((x - 22.2) / 5.6, (y - 27.6) / 2.2)
            d_mid = math.hypot((x - 15.5) / 4.8, (y - 26.8) / 2.0)
            d = min(d_left, d_right, d_mid)
            if d <= 0.78:
                set_px(draw, w, h, x, y, ink[0])
            elif d <= 1.0:
                set_px(draw, w, h, x, y, ink[1])

    # 2. Four thick spiny lobes + 3/4 front faces + radial perimeter spines
    spines = [
        # Back-left lobe spines
        (5.5, 5.5, 1.35, 2.5, 3.0, 0.48),
        (8.2, 5.0, 1.30, 7.2, 2.0, 0.48),
        (11.5, 6.8, 1.25, 11.2, 3.5, 0.48),
        (4.8, 8.2, 1.30, 1.8, 7.0, 0.48),
        (5.5, 11.2, 1.25, 2.5, 11.2, 0.48),
        # Back-right lobe spines
        (25.5, 5.5, 1.35, 28.5, 3.0, 0.48),
        (22.8, 5.0, 1.30, 23.8, 2.0, 0.48),
        (19.5, 6.8, 1.25, 19.8, 3.5, 0.48),
        (26.2, 8.2, 1.30, 29.2, 7.0, 0.48),
        (25.5, 11.2, 1.25, 28.5, 11.2, 0.48),
        # Front-left lobe spines
        (5.2, 18.8, 1.30, 2.0, 18.0, 0.48),
        (4.5, 22.0, 1.35, 1.2, 22.2, 0.48),
        (5.5, 25.0, 1.35, 2.5, 26.5, 0.48),
        (8.2, 25.8, 1.35, 6.5, 29.0, 0.48),
        (11.5, 24.8, 1.30, 11.2, 28.5, 0.48),
        # Front-right lobe spines
        (25.8, 18.8, 1.30, 29.0, 18.0, 0.48),
        (26.5, 22.0, 1.35, 29.8, 22.2, 0.48),
        (25.5, 25.0, 1.35, 28.5, 26.5, 0.48),
        (22.8, 25.8, 1.35, 24.5, 29.0, 0.48),
        (19.5, 24.8, 1.30, 19.8, 28.5, 0.48),
    ]

    husk_mask = [[False] * w for _ in range(h)]
    spine_core = [[False] * w for _ in range(h)]
    front_face_zone = [[False] * w for _ in range(h)]

    for y in range(w):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            bl = bowed_capsule_val(px, py, 13.5, 13.5, 5.0, 5.0, 5.5, 2.2, 1.4)
            br = bowed_capsule_val(px, py, 17.5, 13.5, 5.0, 26.0, 5.5, 2.2, 1.4)
            fl_top = bowed_capsule_val(px, py, 13.5, 16.2, 5.0, 5.0, 21.2, 2.4, 1.5)
            fr_top = bowed_capsule_val(px, py, 17.5, 16.2, 5.0, 26.0, 21.2, 2.4, 1.5)
            fl_front = bowed_capsule_val(px, py, 13.0, 20.5, 4.5, 5.2, 25.0, 2.4, 1.4)
            fr_front = bowed_capsule_val(px, py, 18.0, 20.5, 4.5, 25.8, 25.0, 2.4, 1.4)
            bowl = math.hypot((px - 15.5) / 7.6, (py - 16.2) / 6.8)

            in_body = min(bl, br, fl_top, fr_top, fl_front, fr_front, bowl) <= 1.0
            # Carve distinct notches between the 4 lobes
            if abs(px - 15.5) < 1.3 and py < 8.5:
                in_body = False
            if abs(px - 15.5) < 1.4 and py > 23.8:
                in_body = False
            if abs(py - 14.6) < 1.1 and (px < 6.8 or px > 24.2):
                in_body = False

            in_spine = False
            for sx1, sy1, sr1, sx2, sy2, sr2 in spines:
                if bowed_capsule_val(px, py, sx1, sy1, sr1, sx2, sy2, sr2, 0.0) <= 1.0:
                    in_spine = True
                    spine_core[y][x] = True
                    break

            if in_body or in_spine:
                husk_mask[y][x] = True
            if (fl_front <= 1.0 or fr_front <= 1.0) and py >= 20.5:
                front_face_zone[y][x] = True

    husk_outline = compute_outline(husk_mask, w, h)

    for y in range(h):
        for x in range(w):
            if not husk_mask[y][x]:
                continue
            if husk_outline[y][x]:
                set_px(draw, w, h, x, y, moss[0])
                continue

            # Directional top-left lighting + 3/4 front face depth
            light = (16.0 - x) * 0.035 + (14.5 - y) * 0.045
            if front_face_zone[y][x]:
                # Front face curves downward away from top-left light
                v_drop = (y - 20.5) / 6.5
                shade_val = 0.52 - v_drop * 0.36 + (15.5 - x) * 0.015
            else:
                shade_val = 0.58 + light

            if spine_core[y][x]:
                col = straw[4] if (x + y) % 2 == 0 and x < 22 else moss[5]
            elif shade_val > 0.72:
                col = moss[5]
            elif shade_val > 0.54:
                col = moss[4]
            elif shade_val > 0.38:
                col = moss[3]
            elif shade_val > 0.22:
                col = moss[2]
            else:
                col = moss[1]
            set_px(draw, w, h, x, y, col)

    # Prickly surface spines across the 3/4 front faces of the two front lobes
    front_barbs = [
        (5, 23), (7, 24), (9, 23), (11, 24), (6, 25), (10, 26), (12, 22),
        (19, 22), (20, 24), (22, 23), (24, 24), (26, 23), (21, 26), (25, 25),
    ]
    for bx, by in front_barbs:
        if husk_mask[by][bx] and not husk_outline[by][bx]:
            tip_col = straw[4] if bx < 16 else moss[5]
            set_px(draw, w, h, bx, by, tip_col)
        if by + 1 < h and husk_mask[by + 1][bx] and not husk_outline[by + 1][bx]:
            set_px(draw, w, h, bx, by + 1, moss[0] if bx >= 16 else moss[1])

    # 3. Velvety cream inner lining on top planes of the 4 open lobes
    cream_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not husk_mask[y][x] or husk_outline[y][x]:
                continue
            px, py = x + 0.5, y + 0.5
            c_bl = bowed_capsule_val(px, py, 14.0, 14.0, 3.6, 6.6, 7.2, 1.35, 1.0)
            c_br = bowed_capsule_val(px, py, 17.0, 14.0, 3.6, 24.4, 7.2, 1.35, 1.0)
            c_fl = bowed_capsule_val(px, py, 14.0, 16.0, 3.6, 6.6, 20.4, 1.40, 1.0)
            c_fr = bowed_capsule_val(px, py, 17.0, 16.0, 3.6, 24.4, 20.4, 1.40, 1.0)
            c_mid = math.hypot((px - 15.5) / 6.1, (py - 15.0) / 4.8)

            if min(c_bl, c_br, c_fl, c_fr, c_mid) <= 1.0 and py <= 22.0:
                # Keep subtle lobe notches in lining
                if abs(px - 15.5) < 0.9 and (py < 9.6 or py > 20.5):
                    continue
                cream_mask[y][x] = True

    cream_outline = compute_outline(cream_mask, w, h)
    for y in range(h):
        for x in range(w):
            if not cream_mask[y][x]:
                continue
            if cream_outline[y][x]:
                set_px(draw, w, h, x, y, cream[0])
                continue

            # Concave bowl lighting: inner right/lower slopes face top-left light; deep center is occluded
            dist_center = math.hypot((x - 15.5) / 6.5, (y - 15.2) / 5.2)
            concave_light = (x - 14.0) * 0.03 + (16.5 - y) * 0.025 + dist_center * 0.45
            # Lobe seam creases
            is_seam = (abs(x - 15.5) < 0.7 and (y < 11 or y > 18)) or (abs(y - 14.8) < 0.7 and (x < 9 or x > 22))
            if is_seam:
                col = cream[2]
            elif dist_center < 0.55:
                col = cream[1]
            elif concave_light > 0.62:
                col = cream[6]
            elif concave_light > 0.44:
                col = cream[5]
            elif concave_light > 0.26:
                col = cream[4]
            else:
                col = cream[3]
            set_px(draw, w, h, x, y, col)

    # 4. Two glossy mahogany nuts (right nut drawn first, left nut slightly overlapping in front)
    def draw_mahogany_nut(cx, cy, rx, ry, spec_pts, hilum_pts, apex_pt):
        n_mask = [[False] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                px, py = x + 0.5, y + 0.5
                dy = (py - cy) / ry
                if dy < -1.05 or dy > 1.0:
                    continue
                if dy < 0.0:
                    # Tapered chestnut crown pointing up
                    width_scale = math.cos(min(1.0, abs(dy)) * math.pi * 0.5) ** 0.78
                else:
                    # Plump rounded chestnut belly
                    width_scale = math.sqrt(max(0.0, 1.0 - dy * dy * 0.92))
                if width_scale > 0.04 and abs(px - cx) <= rx * width_scale:
                    n_mask[y][x] = True

        n_out = compute_outline(n_mask, w, h)
        for y in range(h):
            for x in range(w):
                if not n_mask[y][x]:
                    continue
                if n_out[y][x]:
                    set_px(draw, w, h, x, y, maple[0])
                    continue

                nx = (x + 0.5 - cx) / rx
                ny = (y + 0.5 - cy) / ry
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
                # Top-left light vector (-0.55, -0.60, 0.58)
                dot = -0.55 * nx - 0.60 * ny + 0.58 * nz
                # Subtle reflected cream bounce-light on far bottom-right edge
                rim_bounce = (nx > 0.45 and ny > 0.35)

                if dot > 0.74:
                    col = maple[5]
                elif dot > 0.55:
                    col = maple[4]
                elif dot > 0.32:
                    col = maple[3]
                elif dot > 0.08 or rim_bounce:
                    col = maple[2]
                else:
                    col = maple[1]
                set_px(draw, w, h, x, y, col)

        # Pale tan basal hilum scar
        for hx, hy, hcol in hilum_pts:
            if n_mask[hy][hx] and not n_out[hy][hx]:
                set_px(draw, w, h, hx, hy, hcol)

        # Tiny pale apex tuft
        ax, ay = apex_pt
        if n_mask[ay][ax] and not n_out[ay][ax]:
            set_px(draw, w, h, ax, ay, cream[5])

        # Crisp glossy specular highlight
        for sx, sy, scol in spec_pts:
            if n_mask[sy][sx] and not n_out[sy][sx]:
                set_px(draw, w, h, sx, sy, scol)

    draw_mahogany_nut(
        cx=19.0,
        cy=15.0,
        rx=4.2,
        ry=4.6,
        spec_pts=[(17, 13, cream[6]), (18, 13, cream[6]), (17, 14, cream[5]), (18, 14, maple[5])],
        hilum_pts=[(18, 18, cha[5]), (19, 18, cha[6]), (20, 18, cha[5])],
        apex_pt=(19, 11),
    )

    draw_mahogany_nut(
        cx=12.4,
        cy=15.4,
        rx=4.3,
        ry=4.7,
        spec_pts=[(10, 13, cream[6]), (11, 13, cream[6]), (10, 14, cream[5]), (11, 14, maple[5])],
        hilum_pts=[(11, 18, cha[5]), (12, 18, cha[6]), (13, 18, cha[5])],
        apex_pt=(12, 11),
    )

    return img


def draw_silk_floss_pod():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    wood = PAL["wood"]
    brick = PAL["brick"]
    rooftile = PAL["rooftile"]
    cream = PAL["cream"]
    white = PAL["white"]

    # 1. Ground contact shadow beneath the curved russet hull
    for x in range(5, 27):
        col13 = ink[0] if 7 <= x <= 24 else ink[1]
        set_px(draw, w, h, x, 13, col13)
    for x in range(8, 24):
        col14 = ink[0] if 10 <= x <= 21 else ink[1]
        set_px(draw, w, h, x, 14, col14)

    # 2. Woody pedicel / stem cap at left (x: 1..4)
    stem_pixels = {
        (1, 7): wood[0], (1, 8): wood[0],
        (2, 6): wood[0], (2, 7): wood[4], (2, 8): wood[2], (2, 9): wood[0],
        (3, 5): wood[0], (3, 6): wood[5], (3, 7): wood[4], (3, 8): wood[2], (3, 9): wood[1], (3, 10): wood[0],
        (4, 5): wood[0], (4, 6): wood[4], (4, 7): wood[3], (4, 8): wood[2], (4, 9): wood[1], (4, 10): wood[0],
    }
    for (sx, sy), scol in stem_pixels.items():
        set_px(draw, w, h, sx, sy, scol)

    # 3. Back split russet hull rim & upper curled right beak
    back_top = {
        4: 4, 5: 4, 6: 3, 7: 3, 8: 3,
        9: 3, 10: 3, 11: 3, 12: 3, 13: 3, 14: 3, 15: 3,
        16: 3, 17: 3, 18: 3, 19: 3, 20: 3, 21: 3,
        22: 3, 23: 3, 24: 3, 25: 4, 26: 4, 27: 4, 28: 5, 29: 5, 30: 6,
    }
    back_bot = {x: (7 if x >= 28 else 9) for x in range(4, 31)}
    back_bot[30] = 6

    for x, yt in back_top.items():
        yb = back_bot[x]
        for y in range(yt, yb + 1):
            if y == yt or y == yb or x == 4 or x == 30:
                set_px(draw, w, h, x, y, brick[0])
            elif y == yt + 1:
                set_px(draw, w, h, x, y, rooftile[4] if x < 24 else brick[4])
            else:
                set_px(draw, w, h, x, y, brick[1])

    # 4. One dense roll of ivory silk floss bulging above the curled hull (x: 6..25)
    floss_top = {
        6: 4, 7: 2, 8: 2, 9: 2,
        10: 1, 11: 1, 12: 1, 13: 1, 14: 1, 15: 1, 16: 1, 17: 1, 18: 1, 19: 1, 20: 1,
        21: 2, 22: 2, 23: 3, 24: 3, 25: 4,
    }
    floss_mask = [[False] * w for _ in range(h)]
    for x, yt in floss_top.items():
        yb = 7 if x in (6, 25) else 9
        for y in range(yt, yb + 1):
            floss_mask[y][x] = True

    floss_outline = compute_outline(floss_mask, w, h)
    for y in range(h):
        for x in range(w):
            if not floss_mask[y][x]:
                continue
            if floss_outline[y][x]:
                set_px(draw, w, h, x, y, cream[0])
                continue

            # Cylindrical 3/4 shading of the dense ivory silk roll
            if y <= 3:
                col = cream[6] if x <= 19 else cream[5]
            elif y <= 5:
                col = cream[5] if x <= 18 else cream[4]
            elif y <= 7:
                col = cream[4] if x <= 17 else cream[3]
            else:
                col = cream[2]
            set_px(draw, w, h, x, y, col)

    # Diagonal spun silk-floss twist creases & bright silky sheen highlights
    silk_creases = [
        (10, 2, cream[4]), (11, 3, cream[4]), (11, 4, cream[3]), (12, 5, cream[3]), (12, 6, cream[2]),
        (14, 2, cream[4]), (15, 3, cream[4]), (15, 4, cream[3]), (16, 5, cream[3]), (16, 6, cream[2]),
        (18, 2, cream[4]), (19, 3, cream[4]), (19, 4, cream[3]), (20, 5, cream[3]), (20, 6, cream[2]),
        (22, 3, cream[3]), (23, 4, cream[3]), (23, 5, cream[2]),
    ]
    silk_gleams = [
        (8, 3), (9, 3), (11, 2), (12, 2), (12, 3), (12, 4),
        (15, 2), (16, 2), (16, 3), (16, 4), (19, 2), (20, 3),
    ]
    for gx, gy, gcol in silk_creases:
        if floss_mask[gy][gx] and not floss_outline[gy][gx]:
            set_px(draw, w, h, gx, gy, gcol)
    for hx, hy in silk_gleams:
        if floss_mask[hy][hx] and not floss_outline[hy][hx]:
            set_px(draw, w, h, hx, hy, white[6])

    # 5. Front curled russet hull valve (3/4 front face with rolled lip + ribbed belly)
    front_top = {
        4: 6, 5: 6, 6: 6, 7: 7, 8: 7, 9: 7,
        10: 8, 11: 8, 12: 8, 13: 8, 14: 8, 15: 8, 16: 8, 17: 8, 18: 8, 19: 8, 20: 8, 21: 8,
        22: 7, 23: 7, 24: 7, 25: 7, 26: 7, 27: 7, 28: 8, 29: 8, 30: 8,
    }
    front_bot = {
        4: 10, 5: 11, 6: 12, 7: 12,
        8: 13, 9: 13, 10: 13, 11: 13, 12: 13, 13: 13, 14: 13, 15: 13,
        16: 13, 17: 13, 18: 13, 19: 13, 20: 13, 21: 13, 22: 13, 23: 13,
        24: 12, 25: 12, 26: 12, 27: 11, 28: 11, 29: 10, 30: 9,
    }

    front_mask = [[False] * w for _ in range(h)]
    for x in range(4, 31):
        for y in range(front_top[x], front_bot[x] + 1):
            front_mask[y][x] = True

    front_outline = compute_outline(front_mask, w, h)
    for y in range(h):
        for x in range(w):
            if not front_mask[y][x]:
                continue
            if front_outline[y][x]:
                set_px(draw, w, h, x, y, brick[0])
                continue

            yt = front_top[x]
            dy = y - yt
            if dy == 1:
                # Bright outward-rolled curled lip highlight
                if x <= 15:
                    col = rooftile[5]
                elif x <= 22:
                    col = rooftile[4]
                else:
                    col = brick[5]
            elif dy == 2:
                # Undercut groove directly beneath the outward curl
                col = brick[3] if x <= 12 else brick[2]
            elif y == 11:
                # Sunlit longitudinal russet rib on mid-belly
                if x <= 14:
                    col = rooftile[3]
                elif x <= 21:
                    col = brick[4]
                else:
                    col = brick[3]
            else:
                # Shaded lower curve of 3/4 russet hull
                col = brick[2] if x <= 15 else brick[1]
            set_px(draw, w, h, x, y, col)

    return img


def draw_braided_trillium():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    midori = PAL["midori"]
    white = PAL["white"]
    yellow = PAL["yellow"]

    # 1. Ground contact shadow beneath the low triangular leaf canopy
    for y in range(24, 30):
        for x in range(2, 30):
            d_l = math.hypot((x - 7.5) / 5.8, (y - 26.8) / 2.2)
            d_r = math.hypot((x - 23.5) / 5.8, (y - 26.8) / 2.2)
            d_c = math.hypot((x - 15.5) / 4.2, (y - 26.5) / 2.0)
            d = min(d_l, d_r, d_c)
            if d <= 0.78:
                set_px(draw, w, h, x, y, ink[0])
            elif d <= 1.0:
                set_px(draw, w, h, x, y, ink[1])

    # 2. Short braided stem base tucked in the front 3/4 recess beneath the flower
    for y in range(20, 28):
        for x in range(13, 19):
            if x in (13, 18) or y == 27:
                set_px(draw, w, h, x, y, midori[0])
            else:
                braid_lit = (x + y) % 2 == 0
                if x <= 15:
                    col = midori[5] if braid_lit else midori[3]
                else:
                    col = midori[3] if braid_lit else midori[1]
                set_px(draw, w, h, x, y, col)

    # 3. Three broad silver-green leaves forming a low triangle
    leaf_top_poly = [
        (15.5, 2.0), (19.5, 5.2), (21.8, 8.2), (20.5, 11.2), (16.8, 13.2),
        (14.2, 13.2), (10.5, 11.2), (9.2, 8.2), (11.5, 5.2),
    ]
    leaf_left_poly = [
        (14.5, 13.5), (10.2, 13.2), (5.8, 14.5), (2.8, 18.0), (1.2, 22.5),
        (3.2, 25.8), (7.5, 26.8), (11.8, 25.5), (13.0, 21.5), (14.2, 16.5),
    ]
    leaf_right_poly = [
        (16.5, 13.5), (16.8, 16.5), (18.0, 21.5), (19.2, 25.5), (23.5, 26.8),
        (27.8, 25.8), (29.8, 22.5), (28.2, 18.0), (25.2, 14.5), (20.8, 13.2),
    ]

    def render_leaf(poly, side):
        l_mask = [[False] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                if point_in_poly(x + 0.5, y + 0.5, poly):
                    l_mask[y][x] = True

        l_out = compute_outline(l_mask, w, h)
        for y in range(h):
            for x in range(w):
                if not l_mask[y][x]:
                    continue
                if l_out[y][x]:
                    set_px(draw, w, h, x, y, midori[0])
                    continue

                dist_flower = math.hypot(x - 15.5, (y - 13.2) * 1.15)

                if side == "top":
                    if dist_flower < 4.5:
                        col = midori[2] if x >= 16 else midori[3]
                    elif x < 15:
                        col = midori[6] if y < 8 else midori[5]
                    elif x == 15:
                        col = midori[5]
                    else:
                        col = midori[4] if y < 9 else midori[3]
                elif side == "left":
                    # Front 3/4 drooping leaf skirt below ridge y_ridge
                    y_ridge = 22.2 + 0.12 * (x - 2)
                    if y >= y_ridge + 0.8:
                        depth = y - y_ridge
                        col = midori[3] if depth < 1.8 else (midori[2] if depth < 2.9 else midori[1])
                    elif abs(y - y_ridge) < 0.8:
                        col = midori[6]
                    elif dist_flower < 5.2:
                        col = midori[2] if dist_flower < 3.8 else midori[3]
                    else:
                        col = midori[6] if (x + y < 29) else midori[5]
                else:
                    # Lower-right leaf shaded slightly deeper for top-left lighting
                    y_ridge = 22.2 + 0.12 * (29 - x)
                    if y >= y_ridge + 0.8:
                        depth = y - y_ridge
                        col = midori[2] if depth < 2.0 else midori[1]
                    elif abs(y - y_ridge) < 0.8:
                        col = midori[5]
                    elif dist_flower < 5.2:
                        col = midori[1] if dist_flower < 3.8 else midori[2]
                    else:
                        col = midori[5] if (x - y < 4) else midori[4]

                set_px(draw, w, h, x, y, col)

        return l_mask, l_out

    top_m, top_o = render_leaf(leaf_top_poly, "top")
    left_m, left_o = render_leaf(leaf_left_poly, "left")
    right_m, right_o = render_leaf(leaf_right_poly, "right")

    # Braided silver-green midribs and lateral veins on each leaf (strictly inside outline)
    top_braid = [
        (15, 4, midori[7]), (16, 5, midori[6]), (15, 6, midori[7]), (16, 7, midori[6]),
        (15, 8, midori[7]), (16, 9, midori[6]), (15, 5, midori[3]), (16, 6, midori[3]),
        (15, 7, midori[3]), (16, 8, midori[3]),
        (13, 6, midori[6]), (12, 7, midori[6]), (18, 6, midori[5]), (19, 7, midori[5]),
    ]
    for bx, by, bcol in top_braid:
        if top_m[by][bx] and not top_o[by][bx]:
            set_px(draw, w, h, bx, by, bcol)

    left_braid = [
        (11, 16, midori[7]), (10, 17, midori[6]), (9, 17, midori[7]), (8, 18, midori[6]),
        (7, 19, midori[7]), (6, 20, midori[6]), (5, 20, midori[7]), (4, 21, midori[6]),
        (10, 16, midori[4]), (9, 18, midori[4]), (7, 18, midori[4]), (6, 19, midori[4]),
        (7, 16, midori[6]), (6, 16, midori[6]), (9, 20, midori[6]), (8, 21, midori[5]),
    ]
    for bx, by, bcol in left_braid:
        if left_m[by][bx] and not left_o[by][bx]:
            set_px(draw, w, h, bx, by, bcol)

    right_braid = [
        (20, 16, midori[6]), (21, 17, midori[7]), (22, 17, midori[6]), (23, 18, midori[7]),
        (24, 19, midori[6]), (25, 20, midori[7]), (26, 20, midori[6]), (27, 21, midori[7]),
        (21, 16, midori[3]), (22, 18, midori[3]), (24, 18, midori[3]), (25, 19, midori[3]),
        (24, 16, midori[5]), (25, 16, midori[5]), (22, 20, midori[5]), (23, 21, midori[4]),
    ]
    for bx, by, bcol in right_braid:
        if right_m[by][bx] and not right_o[by][bx]:
            set_px(draw, w, h, bx, by, bcol)

    # 4. Single white flower whose three pointed petals turn into the gaps between the leaves
    petal_ul_poly = [
        (15.2, 13.0), (13.2, 9.6), (9.5, 7.2), (6.2, 6.8), (4.0, 8.2),
        (6.8, 10.6), (10.5, 12.8), (14.2, 13.8),
    ]
    petal_ur_poly = [
        (15.8, 13.0), (16.8, 13.8), (20.5, 12.8), (24.2, 10.6), (27.0, 8.2),
        (24.8, 6.8), (21.5, 7.2), (17.8, 9.6),
    ]
    petal_front_poly = [
        (15.5, 13.0), (18.6, 15.2), (19.2, 18.2), (17.8, 21.5), (15.5, 24.5),
        (13.2, 21.5), (11.8, 18.2), (12.4, 15.2),
    ]

    def render_petal(poly, kind):
        p_mask = [[False] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                if point_in_poly(x + 0.5, y + 0.5, poly):
                    p_mask[y][x] = True

        p_out = compute_outline(p_mask, w, h)
        for y in range(h):
            for x in range(w):
                if not p_mask[y][x]:
                    continue
                if p_out[y][x]:
                    set_px(draw, w, h, x, y, white[0])
                    continue

                dist_cup = math.hypot(x - 15.5, y - 12.8)
                if dist_cup < 2.8:
                    col = white[2] if dist_cup < 2.1 else white[3]
                elif kind == "ul":
                    if y <= 8:
                        col = white[6] if x >= 7 else white[5]
                    elif y <= 10:
                        col = white[5] if x <= 11 else white[6]
                    else:
                        col = white[3] if y >= 12 else white[4]
                elif kind == "ur":
                    if y <= 8:
                        col = white[5] if x <= 23 else white[4]
                    elif y <= 10:
                        col = white[4] if x <= 22 else white[3]
                    else:
                        col = white[2] if y >= 12 else white[3]
                else:
                    # Front petal arches up then curls downward into the front leaf gap
                    if y <= 17:
                        col = white[6] if x <= 15 else white[5]
                    elif y <= 19:
                        col = white[5] if x <= 15 else white[4]
                    elif y <= 21:
                        col = white[4] if x <= 15 else white[3]
                    else:
                        col = white[2]
                set_px(draw, w, h, x, y, col)

        return p_mask, p_out

    ul_m, ul_o = render_petal(petal_ul_poly, "ul")
    ur_m, ur_o = render_petal(petal_ur_poly, "ur")
    fr_m, fr_o = render_petal(petal_front_poly, "front")

    # Delicate central petal fold lines
    for px_x, px_y in [(8, 9), (10, 10), (12, 11)]:
        if ul_m[px_y][px_x] and not ul_o[px_y][px_x]:
            set_px(draw, w, h, px_x, px_y, white[3])
    for px_x, px_y in [(23, 9), (21, 10), (19, 11)]:
        if ur_m[px_y][px_x] and not ur_o[px_y][px_x]:
            set_px(draw, w, h, px_x, px_y, white[2])
    for px_y in range(15, 22):
        if fr_m[px_y][15] and not fr_o[px_y][15]:
            set_px(draw, w, h, 15, px_y, white[3] if px_y <= 19 else white[2])
        if fr_m[px_y][14] and not fr_o[px_y][14] and px_y <= 18:
            set_px(draw, w, h, 14, px_y, white[6])

    # Golden trillium stamen cluster & green central stigma inside the flower cup
    stamens = [
        (14, 12, yellow[5]), (15, 11, yellow[4]), (16, 11, yellow[5]),
        (14, 13, yellow[3]), (15, 12, midori[5]), (16, 12, yellow[4]), (17, 12, yellow[3]),
        (15, 13, yellow[5]), (16, 13, yellow[3]), (17, 13, yellow[1]),
        (15, 14, yellow[1]), (16, 14, yellow[0]),
    ]
    for sx, sy, scol in stamens:
        set_px(draw, w, h, sx, sy, scol)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-chestnut-husk", (32, 32), draw_chestnut_husk()),
        ("fa-elven-silk-floss-pod", (32, 16), draw_silk_floss_pod()),
        ("fa-elven-braided-trillium", (32, 32), draw_braided_trillium()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()