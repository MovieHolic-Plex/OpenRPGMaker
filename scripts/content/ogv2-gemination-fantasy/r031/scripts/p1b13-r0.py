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


def put_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def get_a(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))[3]
    return 0


def seg_blunt_info(px, py, ax, ay, bx, by, r0, r1, blunt_start=False, blunt_end=False):
    dx = bx - ax
    dy = by - ay
    length = math.hypot(dx, dy)
    if length == 0:
        return 999.0, 0.0, 0.0
    ux = dx / length
    uy = dy / length
    vx = px - ax
    vy = py - ay
    along = vx * ux + vy * uy
    perp = vx * (-uy) + vy * ux  # negative = top-left side when branch goes right
    t_clamped = max(0.0, min(1.0, along / length))
    rad = r0 + (r1 - r0) * t_clamped

    if along < 0.0:
        over = -along
        scale = 1.85 if blunt_start else 1.0
        p_scale = 0.88 if blunt_start else 1.0
        dist = math.hypot(over * scale, perp * p_scale)
    elif along > length:
        over = along - length
        scale = 1.85 if blunt_end else 1.0
        p_scale = 0.88 if blunt_end else 1.0
        dist = math.hypot(over * scale, perp * p_scale)
    else:
        dist = abs(perp)
    return dist / rad, t_clamped, perp / rad


def draw_forked_drift_branch():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Broad Y skeleton segments: (ax, ay, bx, by, r0, r1, blunt_start, blunt_end)
    segs = [
        (3.0, 7.2, 11.5, 7.0, 1.55, 1.85, True, False),   # main trunk left
        (11.5, 7.0, 18.0, 3.8, 1.65, 1.48, False, False), # upper fork inner
        (18.0, 3.8, 28.0, 2.9, 1.48, 1.42, False, True),  # upper fork outer blunt tip
        (11.5, 7.0, 18.0, 10.1, 1.70, 1.52, False, False),# lower fork inner
        (18.0, 10.1, 27.2, 10.7, 1.52, 1.45, False, True),# lower fork outer blunt tip
    ]

    top_plane = {}
    perp_map = {}

    for y in range(h):
        for x in range(w):
            best_norm = 999.0
            best_perp = 0.0
            for ax, ay, bx, by, r0, r1, bs, be in segs:
                nd, _, np_val = seg_blunt_info(x, y, ax, ay, bx, by, r0, r1, bs, be)
                if nd < best_norm:
                    best_norm = nd
                    best_perp = np_val
            if best_norm <= 1.0:
                top_plane[(x, y)] = best_norm
                perp_map[(x, y)] = best_perp

    # 3/4 front cylinder extrusion (1 to 2 px downward)
    front_face = {}
    for (x, y) in list(top_plane.keys()):
        # Trunk and lower base have 2px front thickness; thinner fork arms have 1-2px
        depth = 2 if x <= 14 or (y >= 10 and x <= 23) else 1
        for dy in range(1, depth + 1):
            ny = y + dy
            if ny < h and (x, ny) not in top_plane:
                prev = front_face.get((x, ny), 99)
                front_face[(x, ny)] = min(prev, dy)

    body = set(top_plane.keys()) | set(front_face.keys())

    def is_pale_tip(x, y):
        # Blunt pale bleached tips on both fork ends + weathered pale butt end
        jitter = (y * 3 + x) % 2
        if y <= 7 and x >= 24 + jitter:
            return 2
        if y >= 8 and x >= 23 + jitter:
            return 2
        if x <= 3 + (y % 2):
            return 2
        if (y <= 7 and x == 23 + jitter) or (y >= 8 and x == 22 + jitter) or x == 4 + (y % 2):
            return 1  # transition grain
        return 0

    # Outline around branch body using material-specific darkest shade
    outline = set()
    for (x, y) in body:
        for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= ox < w and 0 <= oy < h and (ox, oy) not in body:
                outline.add((ox, oy))

    # Ground contact shadow directly below bottom outline (opaque dark shade)
    for (x, y) in sorted(outline):
        if (x, y - 1) in body and (x, y + 1) not in body and (x, y + 1) not in outline:
            if y + 1 < h and 2 <= x <= 29:
                # Skip inside upper fork overhang gap where bark sits so fork stays crisp
                if not (15 <= x <= 28 and 5 <= y <= 7):
                    put_px(img, x + 1 if x < 28 else x, y + 1, PAL["ink"][0])

    # Paint branch outline
    for (x, y) in outline:
        tip_state = is_pale_tip(x, y)
        if tip_state == 2:
            put_px(img, x, y, PAL["cream"][0])
        else:
            put_px(img, x, y, PAL["darkwood"][0])

    # Paint front face (depth & waterworn grooves)
    for (x, y), dy in front_face.items():
        tip_state = is_pale_tip(x, y)
        if tip_state == 2:
            col = PAL["cream"][1] if dy >= 2 else PAL["cream"][2]
        elif tip_state == 1:
            col = PAL["wood"][2]
        else:
            groove = ((x + y) % 4 == 0)
            if dy >= 2 or groove:
                col = PAL["darkwood"][1]
            else:
                col = PAL["darkwood"][2]
        put_px(img, x, y, col)

    # Paint 3/4 top plane (lit from top-left, smooth waterworn grain)
    for (x, y), nd in top_plane.items():
        p = perp_map[(x, y)]
        tip_state = is_pale_tip(x, y)
        if tip_state == 2:
            if p < -0.25:
                col = PAL["cream"][5]
            elif p < 0.35:
                col = PAL["cream"][4]
            else:
                col = PAL["cream"][3]
        elif tip_state == 1:
            col = PAL["cedar"][3] if p < 0.0 else PAL["wood"][3]
        else:
            sheen = (p < -0.18 and (x + y * 2) % 3 != 0)
            grain_dark = ((x // 2 + y) % 4 == 0 and p > 0.05)
            if sheen:
                col = PAL["darkwood"][5]
            elif p < 0.15 and not grain_dark:
                col = PAL["darkwood"][4]
            elif grain_dark:
                col = PAL["darkwood"][2]
            else:
                col = PAL["darkwood"][3]
        put_px(img, x, y, col)

    # Add extra waterworn specular highlights & pale blunt end-grain accents
    for hx, hy in ((6, 6), (7, 6), (8, 6), (14, 5), (15, 4), (19, 3), (20, 3), (16, 9), (19, 10)):
        if (hx, hy) in top_plane:
            put_px(img, hx, hy, PAL["darkwood"][5])
    for px_c, py_c in ((27, 2), (28, 2), (26, 10), (27, 10), (2, 6), (3, 6)):
        if (px_c, py_c) in top_plane:
            put_px(img, px_c, py_c, PAL["cream"][5])

    # Strip of bark caught inside the fork (x=15..22, y=4..10)
    # Curled warm cedar bark ribbon wedged from upper fork inner edge across open V onto lower arm
    bark_outline = [
        (16, 4), (17, 4),
        (15, 5), (19, 5),
        (15, 6), (20, 6),
        (16, 7), (21, 7),
        (16, 8), (22, 8),
        (17, 9), (22, 9),
        (18, 10), (21, 10),
        (19, 11), (20, 11),
    ]
    bark_pixels = [
        # (x, y, cedar_shade_idx)
        (16, 5, 5), (17, 5, 6), (18, 5, 4),
        (16, 6, 4), (17, 6, 5), (18, 6, 6), (19, 6, 3),
        (17, 7, 3), (18, 7, 5), (19, 7, 6), (20, 7, 2),
        (17, 8, 2), (18, 8, 4), (19, 8, 5), (20, 8, 4), (21, 8, 2),
        (18, 9, 3), (19, 9, 5), (20, 9, 3), (21, 9, 1),
        (19, 10, 4), (20, 10, 2),
    ]
    for bx, by in bark_outline:
        put_px(img, bx, by, PAL["cedar"][0])
    for bx, by, s_idx in bark_pixels:
        put_px(img, bx, by, PAL["cedar"][s_idx])

    return img


def draw_broad_leaf(img, x0, y0, x1, y1, half_w, droop=1, shade_bias=0):
    w, h = img.size
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    if length == 0:
        return
    ux = dx / length
    uy = dy / length
    px_u = -uy
    py_u = ux

    top_set = {}
    for y in range(h):
        for x in range(w):
            vx = x - x0
            vy = y - y0
            t = (vx * ux + vy * uy) / length
            if -0.05 <= t <= 1.02:
                tc = max(0.0, min(1.0, t))
                s = vx * px_u + vy * py_u
                # Broad cordate/ovate burdock leaf silhouette with subtle wavy margin
                profile = math.sin(math.pi * (tc ** 0.68)) * (1.12 - 0.16 * tc)
                wave = 1.0 + 0.09 * math.sin(tc * 13.5 + x0)
                loc_w = half_w * profile * wave
                if loc_w > 0.35 and abs(s) <= loc_w:
                    top_set[(x, y)] = (tc, s, loc_w)

    rim_set = {}
    for (x, y), (tc, s, loc_w) in top_set.items():
        for d in range(1, droop + 1):
            if y + d < h and (x, y + d) not in top_set:
                rim_set[(x, y + d)] = d

    leaf_all = set(top_set.keys()) | set(rim_set.keys())
    outline_set = set()
    for (x, y) in leaf_all:
        for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= ox < w and 0 <= oy < h and (ox, oy) not in leaf_all:
                outline_set.add((ox, oy))

    for (x, y) in outline_set:
        put_px(img, x, y, PAL["midori"][0])

    for (x, y), d in rim_set.items():
        col = PAL["midori"][1] if d == droop else PAL["midori"][2]
        put_px(img, x, y, col)

    for (x, y), (tc, s, loc_w) in top_set.items():
        # Top-left directional light + dusty midrib & lateral veins
        norm_s = s / max(0.5, loc_w)
        # Screen-space top-left bias
        lit_score = -0.35 * ((x - 15.5) / 14.0) - 0.35 * ((y - 21.0) / 9.0) - 0.25 * abs(norm_s)
        idx = 4 + shade_bias
        if lit_score > 0.08:
            idx += 1
        elif lit_score < -0.14:
            idx -= 1

        # Central midrib and diagonal lateral veins
        is_midrib = abs(s) <= 0.62 and tc < 0.88
        vein_phase = abs((tc * 7.5 - abs(s) * 0.55) % 2.2 - 1.1)
        is_vein = (not is_midrib) and (vein_phase < 0.24) and (abs(s) < loc_w * 0.78) and (0.18 < tc < 0.85)

        if is_midrib:
            idx = min(7, max(5, idx + 2))
        elif is_vein:
            idx = min(6, idx + 1)

        idx = max(2, min(7, idx))
        put_px(img, x, y, PAL["midori"][idx])


def draw_oval_burr(img, cx, cy, rx, ry):
    w, h = img.size
    interior = {}
    for y in range(h):
        for x in range(w):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                interior[(x, y)] = (nx, ny, d2)

    outline = set()
    for (x, y) in interior:
        for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= ox < w and 0 <= oy < h and (ox, oy) not in interior:
                outline.add((ox, oy))

    for (x, y) in outline:
        put_px(img, x, y, PAL["cha"][0])

    # Shade 3/4 oval burr: visible upper crown plane (~35%) + imbricated spiky bract front face
    apical_x = round(cx - 0.3)
    apical_y = round(cy - 0.52 * ry)

    for (x, y), (nx, ny, d2) in interior.items():
        nz = math.sqrt(max(0.0, 1.0 - d2))
        # Top-left lighting + top crown boost
        is_top_plane = ny < -0.22
        light = -0.55 * nx - 0.55 * ny + 0.48 * nz + (0.18 if is_top_plane else 0.0)

        # Base shade index 1..5
        if light > 0.62:
            idx = 5
        elif light > 0.34:
            idx = 4
        elif light > 0.05:
            idx = 3
        elif light > -0.22:
            idx = 2
        else:
            idx = 1

        # Imbricated hooked bract texture inside burr
        dist_apical = abs(x - apical_x) + abs(y - apical_y)
        if dist_apical <= 1:
            # 3/4 crown dimple / dried floret tuft at top plane center
            if x == apical_x and y == apical_y:
                put_px(img, x, y, PAL["rooftile"][2])
            else:
                put_px(img, x, y, PAL["pink"][3] if x <= apical_x else PAL["rooftile"][3])
            continue

        if d2 < 0.82:
            if (x + y) % 2 == 0:
                # Raised hooked bract tip catching top-left light
                idx = min(7, idx + 2)
            else:
                # Recessed shadow pocket between bracts
                idx = max(1, idx - 1)

        put_px(img, x, y, PAL["cha"][idx])

    # Short hooked points projecting around the oval burr perimeter (4-connected J-hooks)
    icx = round(cx)
    icy = round(cy)
    left_x = min(x for (x, y) in outline if abs(y - icy) <= 2)
    right_x = max(x for (x, y) in outline if abs(y - icy) <= 2)
    top_y = min(y for (x, y) in outline if abs(x - icx) <= 1)

    # Left-side short hooked points (project left, hook upward/downward)
    for hy, tip_idx, curl_dy in (
        (icy - 3, 7, -1),
        (icy, 7, -1),
        (icy + 3, 6, 1),
    ):
        row_xs = [x for (x, y) in outline if y == hy]
        if row_xs:
            lx = min(row_xs)
            put_px(img, lx - 1, hy, PAL["cha"][5])
            put_px(img, lx - 1, hy + 1, PAL["cha"][0])
            put_px(img, lx - 2, hy, PAL["cha"][tip_idx])
            put_px(img, lx - 2, hy + curl_dy, PAL["cha"][tip_idx])

    # Right-side short hooked points (project right, hook upward/downward)
    for hy, tip_idx, curl_dy in (
        (icy - 3, 6, -1),
        (icy, 6, -1),
        (icy + 3, 5, 1),
    ):
        row_xs = [x for (x, y) in outline if y == hy]
        if row_xs:
            rx_edge = max(row_xs)
            put_px(img, rx_edge + 1, hy, PAL["cha"][3])
            put_px(img, rx_edge + 1, hy + 1, PAL["cha"][0])
            put_px(img, rx_edge + 2, hy, PAL["cha"][4])
            put_px(img, rx_edge + 2, hy + curl_dy, PAL["cha"][tip_idx])

    # Top crown short hooked points (project up, hook inward/sideways)
    put_px(img, icx - 2, top_y, PAL["cha"][5])
    put_px(img, icx - 2, top_y - 1, PAL["cha"][7])
    put_px(img, icx - 3, top_y - 1, PAL["cha"][6])

    put_px(img, icx + 1, top_y, PAL["cha"][4])
    put_px(img, icx + 1, top_y - 1, PAL["cha"][6])
    put_px(img, icx + 2, top_y - 1, PAL["cha"][5])


def draw_wild_rhubarb_burdock():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Opaque ground contact shadow under the low fan of leaves
    draw.ellipse([3, 25, 28, 30], fill=PAL["ink"][0])
    draw.ellipse([8, 26, 23, 30], fill=PAL["ink"][0])

    # Low fan of broad dusty-green leaves (back-to-front painter's order)
    # Back upper-left and upper-right leaves
    draw_broad_leaf(img, 15.0, 19.5, 3.0, 14.0, 3.8, droop=1, shade_bias=0)
    draw_broad_leaf(img, 17.0, 19.5, 28.5, 14.0, 3.8, droop=1, shade_bias=-1)

    # Broad lateral left and right leaves
    draw_broad_leaf(img, 14.5, 20.5, 1.5, 20.5, 4.6, droop=2, shade_bias=0)
    draw_broad_leaf(img, 17.5, 20.5, 29.8, 20.5, 4.6, droop=2, shade_bias=-1)

    # Broad front-left, front-right, and center-front leaves
    draw_broad_leaf(img, 15.0, 21.0, 5.5, 27.8, 4.7, droop=2, shade_bias=0)
    draw_broad_leaf(img, 17.0, 21.0, 25.8, 27.8, 4.7, droop=2, shade_bias=-1)
    draw_broad_leaf(img, 16.0, 21.0, 16.0, 28.5, 4.4, droop=2, shade_bias=0)

    # Fibrous stalks rising from center rosette up to the three burrs
    stalk_specs = [
        [(14, 21), (12, 19), (10, 17), (8, 15)],   # left stalk
        [(18, 21), (20, 19), (22, 17), (24, 15)],  # right stalk
        [(16, 21), (16, 18), (16, 15), (16, 12)],  # center stalk
    ]
    for pts in stalk_specs:
        for sx, sy in pts:
            put_px(img, sx - 1, sy, PAL["moss"][0])
            put_px(img, sx, sy, PAL["moss"][4])
            put_px(img, sx + 1, sy, PAL["moss"][2])
            put_px(img, sx + 2, sy, PAL["moss"][0])

    # Small green calyx cups under each burr base
    for bx, by in ((7, 16), (24, 16), (16, 12)):
        for dx in range(-2, 3):
            put_px(img, bx + dx, by, PAL["moss"][0] if abs(dx) == 2 else PAL["moss"][3 if dx <= 0 else 2])
            put_px(img, bx + dx, by + 1, PAL["moss"][0])

    # Three oversized oval burrs projecting above the low leaf fan
    draw_oval_burr(img, 7.2, 11.8, 3.2, 4.0)
    draw_oval_burr(img, 24.0, 11.8, 3.2, 4.0)
    draw_oval_burr(img, 15.6, 7.4, 3.4, 4.3)

    return img


def draw_wind_cut_sandstone():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Broad sandy foot + grounded contact shadow (x=1..30, y=23..30)
    sand_bounds = {}
    for x in range(1, 31):
        # Wide flared sandy apron beneath the boulder
        if x <= 4:
            top_y = 26 - (x - 1) // 2
            bot_y = 27 + (x - 1) // 2
        elif x <= 11:
            top_y = 23
            bot_y = 28 if x < 7 else 29
        elif x <= 21:
            top_y = 24
            bot_y = 29
        elif x <= 27:
            top_y = 25
            bot_y = 29 if x <= 24 else 28
        else:
            top_y = 26
            bot_y = 28 - (x - 28) // 2
        sand_bounds[x] = (top_y, bot_y)

    # Contact shadow 1px beneath the broad sandy foot
    for x, (_, bot_y) in sand_bounds.items():
        if 3 <= x <= 28 and bot_y + 1 < h:
            put_px(img, x, bot_y + 1, PAL["soil"][0])

    # Fill and outline broad sandy foot
    sand_set = set()
    for x, (top_y, bot_y) in sand_bounds.items():
        for y in range(top_y, bot_y + 1):
            sand_set.add((x, y))

    for (x, y) in sand_set:
        is_edge = any((nx, ny) not in sand_set for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        top_y, bot_y = sand_bounds[x]
        if is_edge:
            if y == bot_y or x >= 28:
                put_px(img, x, y, PAL["soil"][0])
            else:
                put_px(img, x, y, PAL["soil"][1])
        else:
            # 3/4 sloped sandy foot surface lit from top-left + front apron thickness
            if y == bot_y - 1:
                col = PAL["earth"][2] if x < 18 else PAL["earth"][1]
            elif x < 10 and y <= top_y + 2:
                col = PAL["cream"][5] if (x + y) % 3 != 0 else PAL["cream"][4]
            elif x < 20:
                col = PAL["cream"][4] if y <= top_y + 2 else PAL["cedar"][4]
            else:
                col = PAL["cream"][3] if y == top_y + 1 else PAL["earth"][3]
            put_px(img, x, y, col)

    # 2. Squat red sandstone boulder with 3 deep parallel notches cut into the right side
    # Define horizontal span [left_x, right_x] per row y=2..26
    # Right side indents deeply at Notches 1 (y=10..11), 2 (y=16..17), and 3 (y=22..23),
    # leaving thick, flat-topped blunt shelves between/below them.
    row_spans = {
        2: (9, 20),
        3: (7, 23),
        4: (5, 25),
        5: (4, 26),
        6: (4, 26),
        7: (4, 26),
        8: (4, 26),   # top cap blunt front/right rim
        9: (3, 25),   # overhanging lip bottom bevel
        10: (3, 19),  # DEEP NOTCH 1 (cuts 7px inward from right!)
        11: (3, 19),  # DEEP NOTCH 1
        12: (3, 26),  # BLUNT SHELF 1 top back edge
        13: (3, 27),  # BLUNT SHELF 1 3/4 top surface & blunt face
        14: (3, 27),  # BLUNT SHELF 1 blunt front/end face
        15: (3, 26),  # BLUNT SHELF 1 bottom bevel
        16: (3, 19),  # DEEP NOTCH 2 (parallel 8px cut!)
        17: (3, 19),  # DEEP NOTCH 2
        18: (3, 27),  # BLUNT SHELF 2 top back edge
        19: (3, 28),  # BLUNT SHELF 2 3/4 top surface & blunt face
        20: (3, 28),  # BLUNT SHELF 2 blunt front/end face
        21: (3, 27),  # BLUNT SHELF 2 bottom bevel
        22: (3, 20),  # DEEP NOTCH 3 (parallel 8px cut!)
        23: (3, 20),  # DEEP NOTCH 3
        24: (4, 27),  # BLUNT SHELF 3 (basal shelf) top back edge
        25: (4, 28),  # BLUNT SHELF 3 3/4 top surface
        26: (5, 27),  # BLUNT SHELF 3 blunt front base resting on broad sandy foot
    }

    rock_set = set()
    for y, (lx, rx_val) in row_spans.items():
        for x in range(lx, rx_val + 1):
            rock_set.add((x, y))

    for (x, y) in sorted(rock_set):
        lx, rx_val = row_spans[y]
        is_outline = any(
            (nx, ny) not in rock_set
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )

        if is_outline:
            # Darkest shade of red sandstone ramp for rock outline
            if y == 26:
                put_px(img, x, y, PAL["brick"][1])
            else:
                put_px(img, x, y, PAL["aka"][0])
            continue

        # 3/4 Top plateau plane of the squat boulder (y=3..7, ~30% of boulder height)
        top_front_rim_y = 7 if x >= 14 else 8
        if y < top_front_rim_y:
            # Sunlit weathered red-ochre top plateau
            if x <= 11 and y <= 5:
                col = PAL["aka"][7] if (x + y) % 3 != 0 else PAL["aka"][6]
            elif (y == 5 and 11 <= x <= 21) or (y == 6 and 8 <= x <= 16):
                # Subtle wind-scoured top bedding streak
                col = PAL["brick"][5]
            elif x <= 19:
                col = PAL["aka"][6] if (x + y) % 2 == 0 else PAL["brick"][6]
            else:
                col = PAL["aka"][5]
            put_px(img, x, y, col)
            continue

        if y == top_front_rim_y:
            # Bright sunlit front-top edge where top plane turns down to cliff face
            col = PAL["aka"][7] if x <= 12 else PAL["aka"][6]
            put_px(img, x, y, col)
            continue

        # Three deep parallel horizontal notches extending across right/center-right face (x >= 12)
        in_notch_1 = (y in (10, 11)) and (x >= 12)
        in_notch_2 = (y in (16, 17)) and (x >= 11)
        in_notch_3 = (y in (22, 23)) and (x >= 12)

        if in_notch_1 or in_notch_2 or in_notch_3:
            notch_top_row = y in (10, 16, 22)
            notch_start_x = 11 if in_notch_2 else 12
            if x == notch_start_x:
                # Tapered wind-eroded end of notch blending into massive left boulder flank
                col = PAL["brick"][2] if notch_top_row else PAL["brick"][3]
            elif notch_top_row:
                # Deep overhang cast shadow directly beneath upper shelf
                col = PAL["aka"][0] if x >= 15 else PAL["aka"][1]
            else:
                # Deep recessed inner wall of the parallel notch
                col = PAL["aka"][1] if x >= 15 else PAL["brick"][1]
            put_px(img, x, y, col)
            continue

        # Blunt shelves left between and below the three notches (x >= 12)
        is_shelf_top_plane = (
            (y == 12 and 13 <= x <= 19)
            or (y == 13 and 13 <= x <= 26)
            or (y == 18 and 12 <= x <= 19)
            or (y == 19 and 12 <= x <= 27)
            or (y == 24 and 13 <= x <= 20)
            or (y == 25 and 13 <= x <= 27)
        )
        if is_shelf_top_plane:
            # Visible 3/4 flat top surface of each blunt shelf catching sunlight
            if y in (12, 18, 24):
                # Inner shelf floor emerging from notch shadow
                col = PAL["brick"][5] if x < 17 else PAL["aka"][5]
            else:
                if x >= rx_val - 2:
                    col = PAL["aka"][5]
                elif x <= 18:
                    col = PAL["aka"][6]
                else:
                    col = PAL["brick"][6]
            put_px(img, x, y, col)
            continue

        is_shelf_blunt_face = (
            (y in (8, 9) and x >= 13)
            or (y in (14, 15) and x >= 13)
            or (y in (20, 21) and x >= 12)
        )
        if is_shelf_blunt_face:
            is_lower_lip = y in (9, 15, 21)
            if x >= rx_val - 2:
                col = PAL["aka"][2] if is_lower_lip else PAL["aka"][3]
            elif is_lower_lip:
                col = PAL["brick"][2] if x >= 15 else PAL["brick"][3]
            else:
                col = PAL["brick"][4] if (x + y) % 2 == 0 else PAL["aka"][4]
            put_px(img, x, y, col)
            continue

        # Solid left wind-smoothed sandstone buttress (x=4..12)
        strata_seam = y in (11, 17, 23)
        if x <= 6:
            col = PAL["brick"][4] if strata_seam else (PAL["aka"][5] if y <= 17 else PAL["brick"][5])
        elif x <= 9:
            col = PAL["brick"][3] if strata_seam else (PAL["brick"][5] if y <= 14 else PAL["brick"][4])
        else:
            col = PAL["brick"][2] if strata_seam else (PAL["aka"][4] if y <= 18 else PAL["brick"][3])
        put_px(img, x, y, col)

    # Wind-drifted sand pockets blown onto the basal shelf and lapping against the boulder foot
    sand_accents = [
        (6, 25, PAL["cream"][4]), (7, 25, PAL["cream"][5]), (8, 25, PAL["cream"][4]),
        (7, 26, PAL["cream"][4]), (8, 26, PAL["cream"][4]), (9, 26, PAL["cedar"][4]),
        (10, 26, PAL["cedar"][4]), (11, 26, PAL["earth"][3]),
        (15, 26, PAL["cedar"][4]), (16, 26, PAL["cream"][4]), (17, 26, PAL["cream"][3]),
        (22, 25, PAL["cream"][4]), (23, 25, PAL["cream"][3]), (24, 25, PAL["cedar"][4]),
        (22, 26, PAL["earth"][3]), (23, 26, PAL["cedar"][4]), (24, 26, PAL["earth"][2]),
    ]
    for sx, sy, scol in sand_accents:
        put_px(img, sx, sy, scol)

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-forked-drift-branch", (32, 16), draw_forked_drift_branch()),
        ("fa-wild-rhubarb-free-burdock", (32, 32), draw_wild_rhubarb_burdock()),
        ("fa-wind-cut-sandstone", (32, 32), draw_wind_cut_sandstone()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()