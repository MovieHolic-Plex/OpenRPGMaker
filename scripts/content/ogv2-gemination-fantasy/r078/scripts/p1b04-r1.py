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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def draw_shadow_oval(img, cx, cy, rx, ry):
    kuro = PAL["kuro"]
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d <= 0.55:
                put_px(img, x, y, kuro[0])
            elif d <= 0.80:
                cur = img.getpixel((x, y))
                if cur[3] == 0 or cur == kuro[2]:
                    put_px(img, x, y, kuro[1])
            elif d <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    put_px(img, x, y, kuro[2])


def stamp_grid(img, ox, oy, rows, mapping, flip_x=False):
    for r_idx, row in enumerate(rows):
        line = row[::-1] if flip_x else row
        for c_idx, ch in enumerate(line):
            if ch != "." and ch in mapping:
                put_px(img, ox + c_idx, oy + r_idx, mapping[ch])


def outline_mask(img, mask_coords, outline_color):
    w, h = img.size
    for (x, y) in mask_coords:
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < w and 0 <= ny < h) or (nx, ny) not in mask_coords:
                is_edge = True
                break
        if is_edge:
            put_px(img, x, y, outline_color)


def in_lily_top(px, py, cx_r, cy_r, rx_r, ry_r):
    d = ((px - cx_r) / rx_r) ** 2 + ((py - cy_r) / ry_r) ** 2
    if d > 1.0:
        return False
    if px >= 21:
        dy = py - 9.0
        dx = px - 20.4
        if -0.42 * dx <= dy <= 0.48 * dx:
            return False
    return True


def draw_lily_sandal_bath():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)
    midori = PAL["midori"]
    foliage = PAL["foliage"]
    blue = PAL["blue"]
    glass = PAL["glass"]

    # Contact shadows under stone bowl and three curled leaf feet
    draw_shadow_oval(img, 15.0, 26.8, 10.8, 2.4)
    draw_shadow_oval(img, 5.5, 25.8, 3.3, 1.4)
    draw_shadow_oval(img, 24.5, 25.8, 3.3, 1.4)
    draw_shadow_oval(img, 15.0, 28.6, 3.6, 1.5)

    # Pale green stone basin front face
    bowl_mask = set()
    cx_b, cy_b, rx_b, ry_b = 15.0, 12.8, 11.4, 12.4
    for y in range(12, 26):
        for x in range(2, 29):
            d = ((x - cx_b) / rx_b) ** 2 + ((y - cy_b) / ry_b) ** 2
            if d <= 1.0:
                bowl_mask.add((x, y))
                nx = (x - cx_b) / rx_b
                ny = (y - cy_b) / ry_b
                flute = 0.14 * math.cos((x - cx_b) * 1.25) if 16 <= y <= 23 else 0.0
                lit = -0.62 * nx - 0.52 * ny + 0.48 + flute
                if lit > 0.72:
                    col = midori[6]
                elif lit > 0.50:
                    col = midori[5]
                elif lit > 0.28:
                    col = midori[4]
                elif lit > 0.06:
                    col = midori[3]
                elif lit > -0.16:
                    col = midori[2]
                else:
                    col = midori[1]
                put_px(img, x, y, col)

    outline_mask(img, bowl_mask, midori[0])

    # Notched lily-pad stone rim in 3/4 view with 2px vertical lip
    cx_r, cy_r, rx_r, ry_r = 15.0, 8.8, 13.8, 5.4
    top_mask = {
        (x, y)
        for y in range(2, 16)
        for x in range(1, 30)
        if in_lily_top(x, y, cx_r, cy_r, rx_r, ry_r)
    }

    rim_lip_mask = set()
    for (x, y) in top_mask:
        for dy in (1, 2):
            if (x, y + dy) not in top_mask:
                rim_lip_mask.add((x, y + dy))

    for (x, y) in rim_lip_mask:
        if (x, y + 1) in bowl_mask and (x, y + 1) not in rim_lip_mask:
            if (x - 1, y + 1) in bowl_mask and (x + 1, y + 1) in bowl_mask:
                put_px(img, x, y + 1, midori[1] if x > 15 else midori[2])

    for (x, y) in rim_lip_mask:
        nx = (x - cx_r) / rx_r
        if nx < -0.35:
            col = midori[4]
        elif nx < 0.25:
            col = midori[3]
        else:
            col = midori[2]
        put_px(img, x, y, col)

    vein_angles = [-2.55, -1.75, -0.95, 1.15, 2.05, 2.75]
    for (x, y) in top_mask:
        nx = (x - cx_r) / rx_r
        ny = (y - cy_r) / ry_r
        ang = math.atan2(ny, nx)
        rad = math.hypot(nx, ny)
        is_vein = False
        if 0.52 < rad < 0.93:
            for va in vein_angles:
                diff = abs((ang - va + math.pi) % (2 * math.pi) - math.pi)
                if diff < 0.085:
                    is_vein = True
                    break

        lit = -0.55 * nx - 0.60 * ny + 0.52
        if rad > 0.84 and nx < -0.1 and ny < 0.1:
            col = midori[7]
        elif lit > 0.68:
            col = midori[5] if is_vein else midori[7]
        elif lit > 0.42:
            col = midori[4] if is_vein else midori[6]
        elif lit > 0.16:
            col = midori[3] if is_vein else midori[5]
        else:
            col = midori[3] if is_vein else midori[4]
        put_px(img, x, y, col)

    full_rim_mask = top_mask | rim_lip_mask
    outline_mask(img, full_rim_mask, midori[0])
    for (x, y) in top_mask:
        if (x, y + 1) in rim_lip_mask:
            put_px(img, x, y, midori[3] if x > 16 else midori[5])

    # Clear oval of blue water framed inside the lily-pad basin
    cx_w, cy_w, rx_w, ry_w = 13.0, 8.8, 6.6, 3.2
    water_mask = set()
    for y in range(5, 13):
        for x in range(6, 21):
            d = ((x - cx_w) / rx_w) ** 2 + ((y - cy_w) / ry_w) ** 2
            if d <= 1.0:
                water_mask.add((x, y))

    for (x, y) in water_mask:
        is_inner_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in water_mask:
                is_inner_edge = True
                break
        nx = (x - cx_w) / rx_w
        ny = (y - cy_w) / ry_w
        if is_inner_edge:
            if ny < -0.1 or nx < -0.3:
                put_px(img, x, y, midori[1])
            else:
                put_px(img, x, y, midori[3])
        elif (x, y - 1) not in water_mask:
            put_px(img, x, y, midori[2] if nx < 0.2 else midori[3])
        else:
            depth_shade = 0.45 * nx + 0.55 * ny
            if depth_shade < -0.30:
                col = blue[1]
            elif depth_shade < -0.05:
                col = blue[2]
            elif depth_shade < 0.24:
                col = blue[3]
            elif depth_shade < 0.50:
                col = blue[4]
            else:
                col = glass[4]
            put_px(img, x, y, col)

    for rx_px, ry_px, c_rip in (
        (9, 8, blue[5]),
        (10, 8, glass[6]),
        (11, 8, glass[6]),
        (12, 8, blue[5]),
        (13, 10, blue[5]),
        (14, 10, glass[6]),
        (15, 10, blue[5]),
        (8, 10, glass[5]),
    ):
        if (rx_px, ry_px) in water_mask:
            put_px(img, rx_px, ry_px, c_rip)

    # Three curled leaf feet supporting the stone footbath
    left_foot_rows = [
        ".000....",
        "06650...",
        "0514500.",
        "04356540",
        ".0344320",
        "..022110",
        "...0000.",
    ]
    left_map = {
        "0": foliage[0],
        "1": foliage[1],
        "2": foliage[2],
        "3": foliage[3],
        "4": foliage[4],
        "5": foliage[5],
        "6": foliage[6],
    }
    right_map = {
        "0": foliage[0],
        "1": foliage[1],
        "2": foliage[1],
        "3": foliage[2],
        "4": foliage[3],
        "5": foliage[4],
        "6": foliage[5],
    }
    stamp_grid(img, 2, 20, left_foot_rows, left_map, flip_x=False)
    stamp_grid(img, 21, 20, left_foot_rows, right_map, flip_x=True)

    center_foot_rows = [
        "..000..",
        ".04530.",
        "0456420",
        "0345320",
        "0565530",
        ".03210.",
        "..000..",
    ]
    stamp_grid(img, 12, 23, center_foot_rows, left_map, flip_x=False)

    return img


def draw_thick_curve(mask_dict, pts, radii):
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        r0, r1 = radii[idx], radii[idx + 1]
        steps = max(8, int(math.hypot(x1 - x0, y1 - y0) * 4))
        for s in range(steps + 1):
            t = s / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            rad = r0 + (r1 - r0) * t
            for py in range(int(cy - rad - 1), int(cy + rad + 2)):
                for px in range(int(cx - rad - 1), int(cx + rad + 2)):
                    dist = math.hypot(px - cx, py - cy)
                    if dist <= rad:
                        ny_local = (py - cy) / max(0.5, rad)
                        nx_local = (px - cx) / max(0.5, rad)
                        score = -0.65 * ny_local - 0.35 * nx_local
                        if (px, py) not in mask_dict or score > mask_dict[(px, py)]:
                            mask_dict[(px, py)] = score


def draw_sycamore_tailor_form():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    aka = PAL["aka"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]

    # Contact shadows under three spreading root feet
    draw_shadow_oval(img, 15.5, 42.2, 8.0, 2.2)
    draw_shadow_oval(img, 7.2, 42.5, 5.0, 1.6)
    draw_shadow_oval(img, 23.8, 42.5, 5.0, 1.6)
    draw_shadow_oval(img, 15.5, 44.8, 4.2, 1.7)

    # Central pedestal stem and left/right spreading roots
    trunk_roots = {}
    draw_thick_curve(trunk_roots, [(15.5, 31.5), (15.5, 38.8)], [2.6, 2.8])
    draw_thick_curve(
        trunk_roots,
        [(14.2, 38.0), (10.5, 39.4), (6.5, 41.2), (3.5, 41.0)],
        [2.5, 2.1, 1.6, 1.2],
    )
    draw_thick_curve(trunk_roots, [(8.5, 40.4), (6.8, 42.4)], [1.4, 1.0])
    draw_thick_curve(
        trunk_roots,
        [(16.8, 38.0), (20.5, 39.4), (24.5, 41.2), (27.5, 41.0)],
        [2.5, 2.1, 1.6, 1.2],
    )
    draw_thick_curve(trunk_roots, [(22.5, 40.4), (24.2, 42.4)], [1.4, 1.0])

    root_coords = {(x, y) for (x, y) in trunk_roots if 0 <= x < 32 and 0 <= y < 48}
    for (x, y) in root_coords:
        score = trunk_roots[(x, y)]
        global_bias = -0.18 * ((x - 15.5) / 12.0)
        lit = score + global_bias
        if lit > 0.42:
            col = wood[6]
        elif lit > 0.18:
            col = wood[5]
        elif lit > -0.05:
            col = wood[4]
        elif lit > -0.28:
            col = wood[3]
        elif lit > -0.50:
            col = wood[2]
        else:
            col = wood[1]
        put_px(img, x, y, col)

    outline_mask(img, root_coords, wood[0])

    # Front-center spreading root foot
    front_root = {}
    draw_thick_curve(
        front_root,
        [(15.5, 38.2), (15.2, 41.5), (15.8, 44.5)],
        [2.5, 2.1, 1.4],
    )
    f_coords = {(x, y) for (x, y) in front_root if 0 <= x < 32 and 0 <= y < 48}
    for (x, y) in f_coords:
        nx = (x - 15.4) / 2.6
        ny = (y - 41.0) / 4.0
        lit = -0.60 * nx - 0.25 * ny + 0.25
        if lit > 0.48:
            col = wood[6]
        elif lit > 0.22:
            col = wood[5]
        elif lit > -0.04:
            col = wood[4]
        elif lit > -0.28:
            col = wood[3]
        else:
            col = wood[2]
        put_px(img, x, y, col)
    outline_mask(img, f_coords, wood[0])
    for px_j, c_j in ((14, wood[5]), (15, wood[6]), (16, wood[4]), (17, wood[3])):
        put_px(img, px_j, 37, c_j)
        put_px(img, px_j, 38, c_j)

    for x in range(12, 20):
        c_idx = 0 if x in (12, 19) else (6 if x == 14 else (5 if x in (13, 15) else (3 if x == 16 else 2)))
        put_px(img, x, 35, wood[c_idx])

    # Headless maple dress-form torso with narrow cinched waist
    hw_profile = {
        5: 3.4,
        6: 3.6,
        7: 4.0,
        8: 5.0,
        9: 6.2,
        10: 7.2,
        11: 7.8,
        12: 8.0,
        13: 7.9,
        14: 7.7,
        15: 7.4,
        16: 7.0,
        17: 6.3,
        18: 5.4,
        19: 4.5,
        20: 3.9,
        21: 3.5,
        22: 3.5,
        23: 3.8,
        24: 4.5,
        25: 5.5,
        26: 6.6,
        27: 7.5,
        28: 8.1,
        29: 8.4,
        30: 8.4,
        31: 7.6,
        32: 5.8,
        33: 3.2,
    }

    torso_mask = set()
    cx_t = 15.5
    for y, hw in hw_profile.items():
        for x in range(0, 32):
            dx = abs(x - cx_t)
            if dx <= hw:
                if y >= 30:
                    y_max = 29.8 + 3.3 * math.sqrt(max(0.0, 1.0 - (dx / 8.5) ** 2))
                    if y > y_max:
                        continue
                torso_mask.add((x, y))

    for (x, y) in torso_mask:
        hw = max(1.0, hw_profile[y])
        nx = (x - cx_t) / hw
        if 7 <= y <= 13:
            plane_boost = 0.26
        elif 14 <= y <= 16:
            bust_dip = -0.14 if abs(x - cx_t) < 1.2 else 0.10
            plane_boost = 0.14 + bust_dip
        elif 24 <= y <= 28:
            plane_boost = 0.15
        elif y >= 31:
            plane_boost = -0.18
        else:
            plane_boost = 0.0

        lit = -0.60 * nx + 0.34 + plane_boost
        if lit > 0.72:
            col = cedar[6]
        elif lit > 0.48:
            col = cedar[5]
        elif lit > 0.24:
            col = cedar[4]
        elif lit > 0.0:
            col = cedar[3]
        elif lit > -0.22:
            col = cedar[2]
        else:
            col = cedar[1]

        seam_offset = hw * 0.46
        if 10 <= y <= 31 and abs(abs(x - cx_t) - seam_offset) < 0.48:
            col = cedar[3] if nx < 0 else cedar[2]

        put_px(img, x, y, col)

    # Elliptical waist band around narrow waist
    for x in range(12, 20):
        wy = 21 if x in (12, 13, 18, 19) else 22
        if (x, wy) in torso_mask:
            c_band = aka[5] if x < 15 else (aka[3] if x < 18 else aka[2])
            put_px(img, x, wy, c_band)
    put_px(img, 15, 22, yellow[4])

    outline_mask(img, torso_mask, cedar[0])

    # Headless oval wooden neck cap top plane
    neck_top_mask = set()
    for y in range(2, 7):
        for x in range(11, 21):
            d = ((x - 15.5) / 4.0) ** 2 + ((y - 4.2) / 2.1) ** 2
            if d <= 1.0:
                neck_top_mask.add((x, y))
                if d < 0.18:
                    put_px(img, x, y, cedar[4])
                elif (x - 15.5) + (y - 4.2) < 0.2:
                    put_px(img, x, y, cedar[6])
                else:
                    put_px(img, x, y, cedar[5])
    outline_mask(img, neck_top_mask, cedar[0])

    # Two broad sycamore/maple leaf-shaped shoulders
    left_leaf_shoulder = [
        "....000.....",
        "...0676000..",
        "..067736540.",
        ".06773665540",
        "067735566540",
        "056335655430",
        ".00456574320",
        "..0456735420",
        "..0567354320",
        "..034543210.",
        "...0222110..",
        "....00000...",
    ]
    left_leaf_map = {
        "0": aka[0],
        "1": aka[1],
        "2": aka[2],
        "3": aka[3],
        "4": aka[4],
        "5": aka[5],
        "6": aka[6],
        "7": aka[7],
    }
    right_leaf_map = {
        "0": aka[0],
        "1": aka[1],
        "2": aka[1],
        "3": aka[2],
        "4": aka[3],
        "5": aka[4],
        "6": aka[5],
        "7": aka[6],
    }

    for sx in (9, 10, 11):
        if (sx, 16) in torso_mask:
            put_px(img, sx, 16, cedar[2])
    for sx in (20, 21, 22):
        if (sx, 16) in torso_mask:
            put_px(img, sx, 16, cedar[1])

    stamp_grid(img, 1, 5, left_leaf_shoulder, left_leaf_map, flip_x=False)
    stamp_grid(img, 19, 5, left_leaf_shoulder, right_leaf_map, flip_x=True)

    return img


def draw_reed_bassoon_stand():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    midori = PAL["midori"]
    steel = PAL["steel"]
    cedar = PAL["cedar"]
    maple = PAL["maple"]
    straw = PAL["straw"]

    # Contact shadow under alder stand base
    draw_shadow_oval(img, 15.0, 44.0, 12.2, 2.5)

    # Alder stand 3/4 elliptical base platform with 2px lip
    cx_s, cy_s, rx_s, ry_s = 15.0, 40.5, 11.4, 3.1
    base_top = set()
    for y in range(37, 45):
        for x in range(3, 28):
            if ((x - cx_s) / rx_s) ** 2 + ((y - cy_s) / ry_s) ** 2 <= 1.0:
                base_top.add((x, y))

    base_lip = set()
    for (x, y) in base_top:
        for dy in (1, 2):
            if (x, y + dy) not in base_top:
                base_lip.add((x, y + dy))

    for (x, y) in base_lip:
        nx = (x - cx_s) / rx_s
        col = cedar[4] if nx < -0.35 else (cedar[3] if nx < 0.2 else cedar[1])
        put_px(img, x, y, col)

    for (x, y) in base_top:
        nx = (x - cx_s) / rx_s
        ny = (y - cy_s) / ry_s
        rad = math.hypot(nx, ny)
        lit = -0.55 * nx - 0.50 * ny + 0.45
        if 0.60 < rad < 0.76:
            col = cedar[4] if lit > 0.35 else cedar[3]
        elif lit > 0.62:
            col = cedar[6]
        elif lit > 0.32:
            col = cedar[5]
        else:
            col = cedar[4]
        put_px(img, x, y, col)

    outline_mask(img, base_top | base_lip, cedar[0])
    for (x, y) in base_top:
        if (x, y + 1) in base_lip:
            put_px(img, x, y, cedar[3] if x > 15 else cedar[5])

    # Branched Y-cradle alder stand arms
    yoke_dict = {}
    draw_thick_curve(yoke_dict, [(15.0, 40.5), (15.0, 35.2)], [2.6, 2.5])
    draw_thick_curve(
        yoke_dict,
        [(13.8, 35.5), (7.8, 32.0), (4.8, 28.0), (4.6, 21.5)],
        [2.2, 2.0, 2.0, 2.1],
    )
    draw_thick_curve(
        yoke_dict,
        [(16.2, 35.5), (22.0, 32.0), (24.8, 28.0), (25.0, 21.5)],
        [2.2, 2.0, 2.0, 2.1],
    )
    draw_thick_curve(yoke_dict, [(5.5, 25.5), (24.0, 25.5)], [1.4, 1.4])

    yoke_coords = {(x, y) for (x, y) in yoke_dict if 0 <= x < 32 and 0 <= y < 48}
    for (x, y) in yoke_coords:
        score = yoke_dict[(x, y)]
        side_shade = -0.15 if x > 18 else (0.08 if x < 12 else 0.0)
        lit = score + side_shade
        if lit > 0.46:
            col = cedar[6]
        elif lit > 0.20:
            col = cedar[5]
        elif lit > -0.06:
            col = cedar[4]
        elif lit > -0.32:
            col = cedar[3]
        else:
            col = cedar[2]
        put_px(img, x, y, col)

    outline_mask(img, yoke_coords, cedar[0])
    for sx, c_s in ((13, cedar[3]), (14, cedar[5]), (15, cedar[4]), (16, cedar[3]), (17, cedar[2])):
        put_px(img, sx, 40, c_s)
        put_px(img, sx, 41, cedar[2] if sx >= 15 else cedar[3])

    # 3/4 oval top planes on left and right stand prong tips
    for cx_p, is_left in ((4.6, True), (25.0, False)):
        prong_top = set()
        for y in range(19, 23):
            for x in range(int(cx_p - 3), int(cx_p + 4)):
                if ((x - cx_p) / 2.2) ** 2 + ((y - 20.8) / 1.4) ** 2 <= 1.0:
                    prong_top.add((x, y))
                    put_px(img, x, y, cedar[6] if (is_left and x <= cx_p) else cedar[5])
        outline_mask(img, prong_top, cedar[0])

    # Cushioned velvet saddle in stand crotch
    for x in range(11, 20):
        put_px(img, x, 35, maple[0] if x in (11, 19) else (maple[3] if x < 15 else maple[2]))
        if 12 <= x <= 18:
            put_px(img, x, 36, maple[1])

    # Tall silver-green bassoon: doubled wooden body (left bass joint + right wing joint)
    left_tube_cols = {8: midori[0], 9: midori[5], 10: midori[7], 11: midori[5], 12: midori[3], 13: midori[0]}
    for y in range(10, 32):
        for x, col in left_tube_cols.items():
            if x == 10 and (y % 5 == 0):
                col = midori[6]
            put_px(img, x, y, col)

    # Clear separation gap between upper tubes so doubled body reads unmistakably
    for y in range(13, 23):
        put_px(img, 14, y, (0, 0, 0, 0))
        put_px(img, 15, y, (0, 0, 0, 0))
    for y in range(27, 32):
        put_px(img, 14, y, midori[1])
        put_px(img, 15, y, midori[0])

    right_tube_cols = {16: midori[0], 17: midori[6], 18: midori[5], 19: midori[4], 20: midori[2], 21: midori[0]}
    for y in range(14, 32):
        for x, col in right_tube_cols.items():
            put_px(img, x, y, col)

    # Silver U-boot joint uniting doubled tubes at bottom
    boot_mask = set()
    for y in range(30, 36):
        for x in range(8, 22):
            if y <= 32:
                inside = 8 <= x <= 21
            elif y == 33:
                inside = 9 <= x <= 20
            elif y == 34:
                inside = 11 <= x <= 18
            else:
                inside = 13 <= x <= 16
            if inside:
                boot_mask.add((x, y))
                nx = (x - 14.5) / 6.5
                if nx < -0.45:
                    col = steel[5]
                elif nx < -0.10:
                    col = steel[6]
                elif nx < 0.25:
                    col = steel[4]
                elif nx < 0.55:
                    col = steel[3]
                else:
                    col = steel[2]
                put_px(img, x, y, col)

    outline_mask(img, boot_mask, steel[0])
    for x in range(9, 21):
        ry_rim = 30 if x in (9, 10, 19, 20) else 31
        put_px(img, x, ry_rim, steel[6] if x < 15 else steel[4])

    # Silver joining clasp and keywork along doubled tubes
    for x in range(8, 22):
        if x in (8, 21):
            put_px(img, x, 23, steel[0])
            put_px(img, x, 24, steel[0])
        else:
            c_f = steel[6] if x in (10, 17) else (steel[5] if x in (9, 11, 14, 18) else steel[3])
            put_px(img, x, 23, c_f)
            put_px(img, x, 24, steel[2] if x > 15 else steel[4])

    for ky in (16, 19, 27):
        put_px(img, 11, ky, steel[6])
        put_px(img, 11, ky + 1, steel[3])
    for ky in (17, 20, 26, 28):
        put_px(img, 18, ky, steel[6])
        put_px(img, 19, ky, steel[3])

    # Wooden stand clasps gripping outer sides of bassoon waist
    for gx, gc in ((6, cedar[5]), (7, cedar[6]), (8, cedar[0])):
        put_px(img, gx, 25, gc)
        put_px(img, gx, 26, cedar[3] if gx < 8 else cedar[0])
    for gx, gc in ((21, cedar[0]), (22, cedar[4]), (23, cedar[3])):
        put_px(img, gx, 25, gc)
        put_px(img, gx, 26, cedar[2] if gx > 21 else cedar[0])

    # Broad flared bell topping the tall bass joint in 3/4 view
    bell_cone = set()
    cx_bell = 10.5
    bell_hw = {5: 6.3, 6: 6.0, 7: 5.2, 8: 4.1, 9: 3.3, 10: 2.7, 11: 2.5}
    for y, hw in bell_hw.items():
        for x in range(3, 19):
            if abs(x - cx_bell) <= hw:
                bell_cone.add((x, y))
                nx = (x - cx_bell) / hw
                if nx < -0.50:
                    col = midori[5]
                elif nx < -0.12:
                    col = midori[7]
                elif nx < 0.22:
                    col = midori[5]
                elif nx < 0.55:
                    col = midori[3]
                else:
                    col = midori[2]
                put_px(img, x, y, col)

    outline_mask(img, bell_cone, midori[0])
    for x in range(8, 14):
        put_px(img, x, 11, steel[0] if x in (8, 13) else (steel[6] if x == 10 else steel[4]))

    bell_top = set()
    for y in range(2, 9):
        for x in range(4, 18):
            d = ((x - cx_bell) / 6.4) ** 2 + ((y - 5.0) / 3.0) ** 2
            if d <= 1.0:
                bell_top.add((x, y))
                nx = (x - cx_bell) / 6.4
                ny = (y - 5.0) / 3.0
                if d > 0.48:
                    if d > 0.74 and (nx + ny < 0.1):
                        col = steel[6]
                    elif nx + ny < -0.2:
                        col = midori[7]
                    elif nx + ny < 0.35:
                        col = midori[6]
                    else:
                        col = midori[4]
                else:
                    col = midori[0] if nx < 0.10 else (midori[1] if nx < 0.42 else midori[2])
                put_px(img, x, y, col)

    outline_mask(img, bell_top, midori[0])

    # Silver wing-joint top socket and curved side bocal with golden reed
    wing_cap = set()
    for y in range(12, 16):
        for x in range(16, 22):
            d = ((x - 18.5) / 2.8) ** 2 + ((y - 13.5) / 1.7) ** 2
            if d <= 1.0:
                wing_cap.add((x, y))
                put_px(img, x, y, steel[1] if d < 0.25 else (steel[6] if x <= 18 else steel[4]))
    outline_mask(img, wing_cap, steel[0])

    bocal_rows = [
        "..0000.......",
        ".066650......",
        "06400640.....",
        "0620.0640....",
        "0640..0640...",
        ".......0650aa",
        "........05cca",
        ".........0aba",
        "..........aaa",
    ]
    bocal_map = {
        "0": steel[0],
        "2": steel[2],
        "4": steel[4],
        "5": steel[5],
        "6": steel[6],
        "a": straw[0],
        "b": straw[3],
        "c": straw[5],
    }
    stamp_grid(img, 18, 9, bocal_rows, bocal_map, flip_x=False)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing target directory argument in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-lily-sandal-bath", (32, 32), draw_lily_sandal_bath()),
        ("fa-elven-sycamore-tailor-form", (32, 48), draw_sycamore_tailor_form()),
        ("fa-elven-reed-bassoon-stand", (32, 48), draw_reed_bassoon_stand()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()