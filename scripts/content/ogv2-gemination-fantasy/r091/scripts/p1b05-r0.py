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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for ramp in RAMPS.values() for rgb in ramp}


def put_px(img, x, y, rgb):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def draw_rect_px(img, x0, y0, x1, y1, rgb):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=(rgb[0], rgb[1], rgb[2], 255))


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})"
                )


def build_tipped_copper_bath():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(101)

    copper = RAMPS["orange"]
    brass = RAMPS["yellow"]
    shadow = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow underneath the resting side of the bath
    for y in range(26, 31):
        for x in range(3, 29):
            dx = (x - 15.5) / 13.0
            dy = (y - 28.4) / 2.1
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put_px(img, x, y, shadow[0] if d2 <= 0.55 else shadow[1])

    # 2. Two stubby brass feet sticking out behind the upper-left and upper-right back
    left_foot = [
        (7, 2, 0), (8, 2, 0), (9, 2, 0),
        (6, 3, 0), (7, 3, 5), (8, 3, 4), (9, 3, 3), (10, 3, 0),
        (6, 4, 0), (7, 4, 4), (8, 4, 3), (9, 4, 2), (10, 4, 0),
        (7, 5, 0), (8, 5, 3), (9, 5, 2), (10, 5, 1), (11, 5, 0),
        (7, 6, 0), (8, 6, 4), (9, 6, 3), (10, 6, 2), (11, 6, 0),
        (8, 7, 2), (9, 7, 2), (10, 7, 1),
    ]
    for fx, fy, si in left_foot:
        put_px(img, fx, fy, brass[si])

    right_foot = [
        (22, 2, 0), (23, 2, 0), (24, 2, 0),
        (21, 3, 0), (22, 3, 5), (23, 3, 4), (24, 3, 2), (25, 3, 0),
        (21, 4, 0), (22, 4, 4), (23, 4, 3), (24, 4, 1), (25, 4, 0),
        (20, 5, 0), (21, 5, 3), (22, 5, 2), (23, 5, 1), (24, 5, 0),
        (20, 6, 0), (21, 6, 3), (22, 6, 2), (23, 6, 1), (24, 6, 0),
        (21, 7, 2), (22, 7, 1), (23, 7, 1),
    ]
    for fx, fy, si in right_foot:
        put_px(img, fx, fy, brass[si])

    # 3. Rounded copper outer hull (3/4 top plane tapering slightly toward the rear bottom)
    def in_hull(px, py):
        for step in range(13):
            t = step / 12.0
            cy = 12.2 + 7.6 * t
            rx = 11.4 + 2.2 * (t ** 0.75)
            ry = 7.0 + 1.6 * (t ** 0.75)
            dx = (px - 15.5) / rx
            dy = (py - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                return True
        return False

    hull_mask = [[in_hull(x, y) for x in range(w)] for y in range(h)]

    for y in range(h):
        for x in range(w):
            if not hull_mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or not hull_mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put_px(img, x, y, copper[0])
                continue

            # Top-left lighting across the curved copper top plane
            ux = (x - 15.5) / 13.5
            uy = (y - 11.5) / 8.5
            light = -0.58 * ux - 0.72 * uy

            # Subtle rear base crimp ridge
            d_back = ((x - 15.5) / 11.4) ** 2 + ((y - 12.2) / 7.0) ** 2
            if 0.76 <= d_back <= 0.90 and y <= 8:
                put_px(img, x, y, copper[2] if x < 18 else copper[1])
                continue

            if light > 0.42 and 7 <= x <= 17 and 6 <= y <= 9:
                col = copper[5]
            elif light > 0.16:
                col = copper[4]
            elif light > -0.14:
                col = copper[3]
            elif light > -0.42:
                col = copper[2]
            else:
                col = copper[1]
            put_px(img, x, y, col)

    # Hammered copper texture accents on the top plane
    for hx, hy, hi in (
        (10, 8, 5), (11, 9, 3), (14, 7, 5), (15, 8, 3),
        (18, 8, 4), (19, 9, 2), (22, 10, 3), (7, 10, 4),
    ):
        if hull_mask[hy][hx]:
            put_px(img, hx, hy, copper[hi])

    # 4. Front face: wide oval opening with bright rolled copper rim & deep concave basin
    cx_f, cy_f = 15.5, 19.8
    rx_out, ry_out = 13.6, 8.6
    rx_in, ry_in = 10.7, 5.8

    def front_d(px, py, rx, ry):
        return math.hypot((px - cx_f) / rx, (py - cy_f) / ry)

    rim_mask = [[front_d(x, y, rx_out, ry_out) <= 1.0 for x in range(w)] for y in range(h)]
    in_mask = [[front_d(x, y, rx_in, ry_in) <= 1.0 for x in range(w)] for y in range(h)]

    # Concave interior basin (shadowed under top-left overhang, bounce-lit on lower-right floor)
    for y in range(h):
        for x in range(w):
            if not in_mask[y][x]:
                continue
            u = (x - cx_f) / rx_in
            v = (y - cy_f) / ry_in
            depth_light = 0.44 * u + 0.86 * v
            is_inner_top_lip = (y > 0 and not in_mask[y - 1][x]) or (x > 0 and not in_mask[y][x - 1] and v < 0.15)
            if is_inner_top_lip and v < 0.1:
                col = copper[0]
            elif depth_light < -0.28:
                col = copper[1]
            elif depth_light < 0.18:
                col = copper[2]
            elif depth_light < 0.56:
                col = copper[3]
            else:
                col = copper[4]
            put_px(img, x, y, col)

    # Subtle vertical hammered ribs & center drain dimple inside the basin
    for ry_i in range(16, 23):
        if in_mask[ry_i][11] and ry_i >= 18:
            put_px(img, 11, ry_i, copper[2])
        if in_mask[ry_i][20] and ry_i >= 17:
            put_px(img, 20, ry_i, copper[4] if ry_i >= 20 else copper[3])
    put_px(img, 15, 19, copper[1])
    put_px(img, 16, 19, copper[3])

    # Bright rolled copper rim facing forward
    for y in range(h):
        for x in range(w):
            if not rim_mask[y][x] or in_mask[y][x]:
                continue
            out_edge = False
            in_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or not rim_mask[ny][nx]:
                    out_edge = True
                elif in_mask[ny][nx]:
                    in_edge = True

            u = (x - cx_f) / rx_out
            v = (y - cy_f) / ry_out

            if out_edge:
                if y < 17 and hull_mask[y - 1][x]:
                    # Crease separating front rolled collar from the copper top barrel
                    put_px(img, x, y, copper[1] if x <= 18 else copper[0])
                else:
                    put_px(img, x, y, copper[0])
            elif in_edge:
                if v < -0.15:
                    put_px(img, x, y, copper[2] if u < 0.1 else copper[1])
                elif v > 0.25 and -0.55 <= u <= 0.45:
                    put_px(img, x, y, copper[5])
                else:
                    put_px(img, x, y, copper[4] if u < 0.45 else copper[3])
            else:
                # Plump bright crown of the forward rolled rim
                if (v < 0.25 and u < 0.35) or (v >= 0.25 and -0.45 <= u <= 0.30):
                    put_px(img, x, y, copper[5])
                elif u < 0.68 and v < 0.82:
                    put_px(img, x, y, copper[4])
                else:
                    put_px(img, x, y, copper[3] if u < 0.85 else copper[2])

    # Rolled copper side loop handles on left and right ends of the rim
    for hy, li, ri in ((18, 0, 0), (19, 4, 2), (20, 3, 1), (21, 0, 0)):
        put_px(img, 1, hy, copper[li])
        put_px(img, 30, hy, copper[ri])
    put_px(img, 2, 19, copper[5])
    put_px(img, 2, 20, copper[4])
    put_px(img, 29, 19, copper[3])
    put_px(img, 29, 20, copper[2])

    # Tiny deterministic specular glints
    if rng.random() >= 0.0:
        put_px(img, 12, 7, copper[5])
        put_px(img, 9, 13, copper[5])

    return img


def build_iron_waffle_stack():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(202)

    iron = RAMPS["kuro"]
    shadow = RAMPS["asphalt"]

    # Three offset flower-shaped waffle plates: (cx, cy, rx, ry, phase, gx0, gy0, shade_drop)
    plates = [
        (20.2, 8.3, 9.4, 4.1, 0.22, 10, 4, 1),  # Bottom-right plate
        (10.8, 7.8, 9.4, 4.1, 0.00, 4, 3, 1),   # Middle-left plate
        (15.5, 5.4, 9.6, 4.3, 0.00, 8, 2, 0),   # Top-center plate
    ]
    thickness = 2

    def flower_info(px, py, cx, cy, rx, ry, phase):
        dx = (px - cx) / rx
        dy = (py - cy) / ry
        r = math.hypot(dx, dy)
        theta = math.atan2(dy, dx)
        lobe = abs(math.cos(4.0 * theta + phase))
        r_lim = 0.84 + 0.22 * (lobe ** 0.72)
        return (r <= r_lim), r, r_lim, dx, dy, lobe

    # Ground contact shadow underneath the lower two plates
    for idx in (0, 1):
        cx, cy, rx, ry, phase, _, _, _ = plates[idx]
        for y in range(h):
            for x in range(w):
                inside, _, _, _, _, _ = flower_info(x, y - thickness, cx, cy, rx, ry, phase)
                if inside:
                    if y + 1 < h:
                        put_px(img, x, y + 1, shadow[0])
                    if y + 1 < h and x + 1 < w and img.getpixel((x + 1, y + 1))[3] == 0:
                        put_px(img, x + 1, y + 1, shadow[1])

    # Render each flower waffle plate back-to-front
    for p_idx, (cx, cy, rx, ry, phase, gx0, gy0, sdrop) in enumerate(plates):
        top_mask = [
            [flower_info(x, y, cx, cy, rx, ry, phase)[0] for x in range(w)]
            for y in range(h)
        ]
        wall_mask = [[False] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                if top_mask[y][x]:
                    continue
                for dz in range(1, thickness + 1):
                    if y - dz >= 0 and top_mask[y - dz][x]:
                        wall_mask[y][x] = True
                        break

        full_mask = [
            [top_mask[y][x] or wall_mask[y][x] for x in range(w)]
            for y in range(h)
        ]

        # Cast 1px overlap shadow from upper plates onto lower plates
        if p_idx > 0:
            for y in range(h):
                for x in range(w):
                    if full_mask[y][x]:
                        for sx, sy in ((x, y + 1), (x + 1, y + 1)):
                            if 0 <= sx < w and 0 <= sy < h and not full_mask[sy][sx]:
                                if img.getpixel((sx, sy))[3] == 255 and sy < 14:
                                    put_px(img, sx, sy, iron[0])

        # Scalloped black front edges (vertical thickness wall)
        for y in range(h):
            for x in range(w):
                if not wall_mask[y][x]:
                    continue
                is_bottom_or_side = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1)):
                    if not (0 <= nx < w and 0 <= ny < h) or not full_mask[ny][nx]:
                        is_bottom_or_side = True
                        break

                src_y = y - 1 if (y - 1 >= 0 and top_mask[y - 1][x]) else y - 2
                _, _, _, dx, _, lobe = flower_info(x, src_y, cx, cy, rx, ry, phase)

                if is_bottom_or_side or lobe < 0.25:
                    # Scalloped black bottom outline and deep vertical petal notch creases
                    put_px(img, x, y, iron[0])
                else:
                    # Rounded scalloped black-iron petal bellies along the front
                    if dx < 0.15 and lobe > 0.62:
                        put_px(img, x, y, iron[max(1, 3 - sdrop)])
                    elif dx < 0.55:
                        put_px(img, x, y, iron[max(1, 2 - sdrop)])
                    else:
                        put_px(img, x, y, iron[1])

        # Flower top plane + raised scalloped rim + deep square waffle grid
        for y in range(h):
            for x in range(w):
                if not top_mask[y][x]:
                    continue
                _, r, r_lim, dx, dy, _ = flower_info(x, y, cx, cy, rx, ry, phase)

                outer_silhouette = False
                front_lip = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not (0 <= nx < w and 0 <= ny < h) or not full_mask[ny][nx]:
                        outer_silhouette = True
                    elif wall_mask[ny][nx]:
                        front_lip = True

                if outer_silhouette:
                    put_px(img, x, y, iron[0])
                    continue

                light = -0.55 * dx - 0.75 * dy

                if front_lip or r > r_lim - 0.16:
                    # Raised scalloped flower rim around the waffle bed
                    if light > 0.35:
                        si = 6 - sdrop
                    elif light > -0.10:
                        si = 5 - sdrop
                    elif light > -0.50:
                        si = 4 - sdrop
                    else:
                        si = 3 - sdrop
                    put_px(img, x, y, iron[max(1, si)])
                else:
                    # Deep square waffle grid: 1px raised ribs around 2x2 deep square pits
                    gx = (x - gx0) % 3
                    gy = (y - gy0) % 3
                    if gx == 0 or gy == 0:
                        if gx == 0 and gy == 0:
                            si = (6 if light > -0.05 else 5) - sdrop
                        else:
                            si = (5 if light > -0.15 else 4) - sdrop
                        put_px(img, x, y, iron[max(2, si)])
                    else:
                        if gx == 1 and gy == 1:
                            put_px(img, x, y, iron[0])
                        elif gx == 2 and gy == 2:
                            put_px(img, x, y, iron[2 if sdrop == 0 else 1])
                        else:
                            put_px(img, x, y, iron[1 if (sdrop == 0 and dx > -0.2) else 0])

    # Small cast-iron hinge lug on the left of the top plate
    if rng.random() >= 0.0:
        put_px(img, 4, 5, iron[0])
        put_px(img, 5, 5, iron[5])
        put_px(img, 4, 6, iron[0])

    return img


def build_bellows_repair_cradle():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(303)

    fork_wood = RAMPS["darkwood"]
    pale_wood = RAMPS["cha"]
    leather = RAMPS["red"]
    brass = RAMPS["yellow"]
    shadow = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under the wooden repair cradle base
    for y in range(27, 31):
        for x in range(11, 40):
            in_left_foot = (12 <= x <= 22) and (28 <= y <= 30)
            in_right_foot = (28 <= x <= 38) and (28 <= y <= 30)
            in_rail = (14 <= x <= 36) and (28 <= y <= 29)
            if in_left_foot or in_right_foot or in_rail:
                is_core = (y == 28 and 14 <= x <= 36) or (y == 29 and ((14 <= x <= 20) or (30 <= x <= 36)))
                put_px(img, x, y, shadow[0] if is_core else shadow[1])
    for trim_x in (12, 22, 28, 38):
        img.putpixel((trim_x, 30), (0, 0, 0, 0))

    # 2. Cradle trestle stretcher rail and cross-feet (dark wood)
    draw_rect_px(img, 11, 25, 39, 28, fork_wood[0])
    for x in range(12, 39):
        put_px(img, x, 26, fork_wood[5] if x < 27 else fork_wood[4])
        put_px(img, x, 27, fork_wood[3] if x < 28 else fork_wood[2])

    for fx0 in (14, 30):
        draw_rect_px(img, fx0, 24, fx0 + 6, 29, fork_wood[0])
        for x in range(fx0 + 1, fx0 + 6):
            put_px(img, x, 25, fork_wood[5] if x < fx0 + 4 else fork_wood[4])
            put_px(img, x, 26, fork_wood[4] if x < fx0 + 4 else fork_wood[3])
            put_px(img, x, 27, fork_wood[3] if x < fx0 + 4 else fork_wood[2])
            put_px(img, x, 28, fork_wood[2] if x < fx0 + 3 else fork_wood[1])

    # Back prongs of the two wooden forks rising behind the bellows
    def draw_back_prong(x0, y_top, y_bot):
        draw_rect_px(img, x0, y_top, x0 + 3, y_bot, fork_wood[0])
        put_px(img, x0 + 1, y_top + 1, fork_wood[5])
        put_px(img, x0 + 2, y_top + 1, fork_wood[4])
        for py in range(y_top + 2, y_bot):
            put_px(img, x0 + 1, py, fork_wood[4])
            put_px(img, x0 + 2, py, fork_wood[3] if py < y_top + 6 else fork_wood[2])

    draw_back_prong(14, 2, 12)
    draw_back_prong(30, 4, 14)

    # Pear-shaped horizontal paddle half-height profile for x in [3..37]
    def pear_half_h(x):
        if x < 3 or x > 37:
            return 0.0
        if x <= 6:
            # Left carved handle knob
            t = (x - 4.7) / 2.2
            return max(1.2, 2.15 - 0.55 * t * t)
        if x <= 9:
            # Handle waist
            t = (x - 7.8) / 1.8
            return 1.55 + 0.45 * t * t
        if x <= 18:
            # Swelling round pear belly
            t = (x - 18.0) / 8.5
            return 5.65 * math.sqrt(max(0.08, 1.0 - 0.82 * t * t))
        # Smooth pear taper toward the right nozzle neck
        t = (x - 18.0) / 19.0
        return 1.85 + 3.80 * ((1.0 - t) ** 1.35)

    def cy_back(x):
        if x <= 18:
            return 8.0 + (x - 3.0) * (1.0 / 15.0)
        return 9.0 + (x - 18.0) * (4.0 / 19.0)

    def cy_front(x):
        if x <= 18:
            return 17.5 + (x - 4.0) * (1.3 / 14.0)
        return 18.8 - (x - 18.0) * (3.2 / 19.0)

    # 3. Back pale board (splayed backward, showing pear arch & left back handle)
    back_mask = [[False] * w for _ in range(h)]
    for x in range(3, 37):
        hh = pear_half_h(x) * 0.78
        cy = cy_back(x)
        y0 = int(math.floor(cy - hh + 0.5))
        y1 = int(math.floor(cy + hh + 0.5))
        for y in range(max(0, y0), min(h, y1 + 1)):
            back_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not back_mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or not back_mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put_px(img, x, y, pale_wood[0])
            elif y - 1 >= 0 and not back_mask[y - 1][x]:
                put_px(img, x, y, pale_wood[7])
            elif y + 1 < h and not back_mask[y + 1][x]:
                put_px(img, x, y, pale_wood[4])
            else:
                put_px(img, x, y, pale_wood[6] if x < 25 else pale_wood[5])

    # Brass tacks along upper rim of back pale board
    for tx in (13, 17, 21, 25, 29, 33):
        for ty in range(3, 14):
            if back_mask[ty][tx] and not back_mask[ty - 1][tx]:
                if back_mask[ty + 2][tx]:
                    put_px(img, tx, ty + 2, brass[3])
                break

    # 4. Exposed red leather fold stretched open between the two pale boards
    leather_mask = [[False] * w for _ in range(h)]
    leather_bounds = {}
    for x in range(11, 36):
        y_top = int(round(cy_back(x) - pear_half_h(x) * 0.36))
        y_bot = int(round(cy_front(x) - pear_half_h(x) * 0.45)) + 1
        if y_bot <= y_top + 1:
            y_bot = y_top + 2
        y_mid = 0.5 * (y_top + y_bot)
        leather_bounds[x] = (y_top, y_bot)
        for y in range(max(0, y_top), min(h, y_bot + 1)):
            # V-gusset inward notch on the left leather fold opening
            indent = 11.0 + 1.8 * max(0.0, 1.0 - abs(y - y_mid) / max(1.5, 0.5 * (y_bot - y_top)))
            if x >= int(round(indent)):
                leather_mask[y][x] = True

    for y in range(h):
        for x in range(11, 36):
            if not leather_mask[y][x]:
                continue
            y_top, y_bot = leather_bounds[x]
            span = max(1.0, float(y_bot - y_top))
            t = (y - y_top) / span

            left_outline = not leather_mask[y][x - 1]
            top_seam = not leather_mask[y - 1][x]
            if left_outline or top_seam:
                put_px(img, x, y, leather[0])
                continue

            # Two accordion pleats separated by a deep central inward gusset crease
            if t < 0.14:
                col = leather[1]
            elif t < 0.27:
                col = leather[5] if (14 <= x <= 28 and 0.17 <= t <= 0.24) else leather[4]
            elif t < 0.41:
                col = leather[3] if x < 30 else leather[2]
            elif t < 0.57:
                col = leather[0] if 0.46 <= t <= 0.53 else leather[1]
            elif t < 0.78:
                col = leather[4] if (x < 29 and 0.63 <= t <= 0.73) else leather[3]
            else:
                col = leather[2] if x < 30 else leather[1]

            # Subtle diagonal accordion rib crinkles
            if (x + y) % 6 == 0 and 0.16 < t < 0.40 and col == leather[4]:
                col = leather[5]
            elif (x - y) % 6 == 0 and 0.58 < t < 0.80 and col == leather[3]:
                col = leather[2]

            put_px(img, x, y, col)

    # 5. Front pale board (pear-shaped board facing forward with pale top bevel & brass tacks)
    front_mask = [[False] * w for _ in range(h)]
    front_top_y = {}
    for x in range(4, 37):
        hh = pear_half_h(x - 1 if x <= 10 else x) * 0.96
        cy = cy_front(x)
        y0 = int(math.floor(cy - hh + 0.5))
        y1 = int(math.floor(cy + hh + 0.5))
        front_top_y[x] = y0
        for y in range(max(0, y0), min(h, y1 + 1)):
            front_mask[y][x] = True

    for y in range(h):
        for x in range(4, 37):
            if not front_mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or not front_mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put_px(img, x, y, pale_wood[0])
                continue

            # Top thickness bevel of the front pale board
            if not front_mask[y - 1][x] or (y - 2 >= 0 and not front_mask[y - 2][x] and 12 <= x <= 27):
                put_px(img, x, y, pale_wood[7])
                continue

            # Bottom shaded curve
            if not front_mask[y + 1][x]:
                put_px(img, x, y, pale_wood[4] if x < 28 else pale_wood[3])
                continue

            # Pale wood board face with warm grain streaks
            rel_y = y - front_top_y[x]
            if x < 27 and rel_y <= 5:
                col = pale_wood[7] if (y in (17, 20) and 13 <= x <= 23 and (x + y) % 3 != 0) else pale_wood[6]
            elif x < 32 and rel_y <= 8:
                col = pale_wood[6] if x < 23 else pale_wood[5]
            else:
                col = pale_wood[5] if x < 31 else pale_wood[4]
            put_px(img, x, y, col)

    # Brass tacks along the upper leather seam of the front pale board
    for tx in (13, 17, 21, 25, 29, 33):
        ty = front_top_y.get(tx, 15) + 2
        if 0 <= ty < h and front_mask[ty][tx]:
            put_px(img, tx, ty, brass[4] if tx < 27 else brass[3])

    # 6. Wooden nozzle block + blunt brass nozzle on the right (x = 36..46)
    # Turned wooden neck collar
    for y in range(12, 18):
        put_px(img, 36, y, pale_wood[0] if y in (12, 17) else (pale_wood[6] if y <= 14 else pale_wood[4]))

    # Brass ferrule ring (x = 37..39, y = 11..18)
    ferrule_shades = {11: 0, 12: 5, 13: 4, 14: 3, 15: 3, 16: 2, 17: 1, 18: 0}
    for x in range(37, 40):
        for y, si in ferrule_shades.items():
            if x == 39 and y not in (11, 18):
                si = max(1, si - 1)
            put_px(img, x, y, brass[si])
    put_px(img, 37, 12, brass[0])
    put_px(img, 37, 17, brass[0])

    # Stout, blunt brass barrel (x = 40..44, y = 12..17)
    barrel_shades = {12: 0, 13: 5, 14: 4, 15: 3, 16: 1, 17: 0}
    for x in range(40, 45):
        for y, si in barrel_shades.items():
            if x >= 43 and si == 5:
                si = 4
            elif x == 44 and si == 4:
                si = 3
            put_px(img, x, y, brass[si])

    # Blunt squared-off brass tip with dark bore aperture (x = 45..46)
    put_px(img, 45, 12, brass[0])
    put_px(img, 45, 13, brass[3])
    put_px(img, 45, 14, brass[0])
    put_px(img, 45, 15, brass[0])
    put_px(img, 45, 16, brass[1])
    put_px(img, 45, 17, brass[0])
    for y in range(13, 17):
        put_px(img, 46, y, brass[0])

    # 7. Front prongs of the two wooden forks overlapping and cradling the bellows
    def draw_front_prong(x0, y_top, y_join):
        # 1px cast shadow onto the pale front board to the right of the prong
        for sy in range(y_top + 1, y_join):
            if x0 + 4 < w and front_mask[sy][x0 + 4]:
                # Keep board outline intact if it is an outline pixel
                if img.getpixel((x0 + 4, sy))[:3] != pale_wood[0]:
                    put_px(img, x0 + 4, sy, pale_wood[3])

        for py in range(y_top, y_join + 1):
            put_px(img, x0, py, fork_wood[0])
            put_px(img, x0 + 3, py, fork_wood[0])
            if py == y_top:
                put_px(img, x0 + 1, py, fork_wood[0])
                put_px(img, x0 + 2, py, fork_wood[0])
            elif py == y_top + 1:
                put_px(img, x0 + 1, py, fork_wood[5])
                put_px(img, x0 + 2, py, fork_wood[5])
            else:
                put_px(img, x0 + 1, py, fork_wood[4] if py < y_join - 1 else fork_wood[3])
                put_px(img, x0 + 2, py, fork_wood[3] if py < y_join - 2 else fork_wood[2])

    draw_front_prong(16, 18, 25)
    draw_front_prong(31, 16, 25)

    # Wooden dowel pin detail on each fork base
    if rng.random() >= 0.0:
        put_px(img, 17, 26, fork_wood[5])
        put_px(img, 33, 26, fork_wood[5])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tipped-copper-bath", (32, 32), build_tipped_copper_bath),
        ("fa-iron-waffle-stack", (32, 16), build_iron_waffle_stack),
        ("fa-bellows-repair-cradle", (48, 32), build_bellows_repair_cradle),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()