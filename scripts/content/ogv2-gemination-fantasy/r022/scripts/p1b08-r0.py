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


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def put_px(img, x, y, rgb):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def get_px(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def inner_boundary(mask):
    b = set()
    for (x, y) in mask:
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            b.add((x, y))
    return b


def draw_shadow_ellipses(img, ellipses):
    w, h = img.size
    mask = set()
    core = set()
    for (cx, cy, rx, ry) in ellipses:
        for y in range(h):
            for x in range(w):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.0:
                    mask.add((x, y))
                if d <= 0.62:
                    core.add((x, y))
    for (x, y) in mask:
        put_px(img, x, y, PAL["pavement"][0])
    for (x, y) in core:
        put_px(img, x, y, PAL["ink"][0])


def draw_pumpkin(img, cx, cy, rx, ry, ramp_name, stem_cfg=None, mottled=False):
    w, h = img.size
    ramp = PAL[ramp_name]
    grooves = [-0.56, -0.19, 0.19, 0.56]
    y_pit = cy - 0.40 * ry

    mask = set()
    for y in range(h):
        for x in range(w):
            u = (x - cx) / rx
            if abs(u) > 1.08:
                continue
            v_raw = (y - cy) / ry

            # Scalloped lobe contour for deep vertical ribs
            g_pinch = 0.0
            for g in grooves:
                # Grooves pinch toward the stem pit at top and base at bottom
                spread = 1.0 - 0.25 * min(1.0, abs(v_raw))
                gu = g * spread
                dist_g = abs(u - gu)
                if dist_g < 0.14:
                    g_pinch = max(g_pinch, (1.0 - dist_g / 0.14))

            # Top pit indentation and bottom rib scallops
            pit_dip = 0.10 * math.exp(-((u / 0.28) ** 2)) if v_raw < 0 else 0.0
            rad_mod = 1.0 + 0.04 * math.cos(u * math.pi * 2.5) - 0.075 * g_pinch - pit_dip
            if (u * u) + (v_raw * v_raw) <= rad_mod * rad_mod:
                mask.add((x, y))

    boundary = inner_boundary(mask)

    for (x, y) in mask:
        if (x, y) in boundary:
            put_px(img, x, y, ramp[0])
            continue

        u = (x - cx) / rx
        v = (y - cy) / ry

        # 3D pumpkin normal approximation (top plane + front ribbed belly)
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, u * u * 0.75 + v * v * 0.75)))
        # Top-left light vector
        base_light = (-0.52 * u) + (-0.62 * v) + (0.58 * nz)

        # Curved vertical rib grooves converging toward y_pit and bottom
        if y >= y_pit:
            t_front = (y - y_pit) / max(1.0, (cy + ry - y_pit))
            bow = 0.72 + 0.36 * math.sin(t_front * math.pi)
        else:
            t_back = (y_pit - y) / max(1.0, (y_pit - (cy - ry)))
            bow = 0.72 - 0.20 * t_back

        min_g_dist = 9.0
        lobe_slope = 0.0
        for g in grooves:
            gu = g * bow
            d = u - gu
            if abs(d) < min_g_dist:
                min_g_dist = abs(d)
                # Left flank of a rib faces away from top-left light near groove, right of groove catches light
                lobe_slope = 0.18 if d > 0 else -0.18

        val = base_light + lobe_slope

        # Deep rib crease line on front face and top plane
        is_front_groove = (y >= y_pit - 1) and (min_g_dist < (0.058 if rx >= 9.0 else 0.065))
        is_back_groove = (y < y_pit - 1) and (min_g_dist < 0.048)

        # Sunken stem pit shadow
        pit_dist = math.hypot((x - cx) / (rx * 0.24), (y - y_pit) / (ry * 0.18))

        if pit_dist < 1.0:
            shade_idx = 0 if pit_dist < 0.65 else 1
        elif is_front_groove:
            if v > 0.35 or u > 0.15:
                shade_idx = 0
            elif u < -0.25 and v < 0.0:
                shade_idx = 2
            else:
                shade_idx = 1
        elif is_back_groove:
            shade_idx = 1 if u > 0 else 2
        else:
            if val > 0.74:
                shade_idx = 5
            elif val > 0.50:
                shade_idx = 4
            elif val > 0.22:
                shade_idx = 3
            elif val > -0.08:
                shade_idx = 2
            else:
                shade_idx = 1

            # Subtle kabocha mottling on squat green pumpkin
            if mottled and ((x * 7 + y * 13) % 11 == 0) and 1 < shade_idx < 5:
                shade_idx = min(5, shade_idx + 1)

        put_px(img, x, y, ramp[shade_idx])

    # Draw blunt woody stem breaking the top outline
    if stem_cfg is not None:
        stem_h, lean_dx = stem_cfg
        w_ramp = PAL["wood"]
        sx_base = int(round(cx))
        sy_base = int(round(y_pit))
        stem_mask = set()
        for step in range(stem_h + 1):
            t = step / max(1.0, float(stem_h))
            sy = sy_base - step
            sx_center = sx_base + lean_dx * (t * t)
            half_w = 1.9 - 0.55 * t
            for x in range(int(math.floor(sx_center - half_w)), int(math.ceil(sx_center + half_w)) + 1):
                if abs(x - sx_center) <= half_w:
                    stem_mask.add((x, sy))

        stem_bound = inner_boundary(stem_mask)
        min_sy = min(y for (_, y) in stem_mask)
        for (x, y) in stem_mask:
            if (x, y) in stem_bound:
                put_px(img, x, y, w_ramp[0])
            elif y == min_sy + 1:
                # 3/4 blunt cut top surface of stem
                put_px(img, x, y, w_ramp[5] if x <= sx_base + lean_dx else w_ramp[4])
            else:
                t = (sy_base - y) / max(1.0, float(stem_h))
                sx_center = sx_base + lean_dx * (t * t)
                if x < sx_center - 0.3:
                    put_px(img, x, y, w_ramp[4])
                elif x <= sx_center + 0.4:
                    put_px(img, x, y, w_ramp[3])
                else:
                    put_px(img, x, y, w_ramp[2])


def make_pumpkin_pyramid():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # Opaque ground contact shadow
    draw_shadow_ellipses(
        img,
        [
            (10.5, 28.2, 8.8, 2.3),
            (36.5, 28.2, 8.8, 2.3),
            (23.5, 29.3, 10.6, 2.3),
        ],
    )

    # Back-left and back-right broad orange pumpkins with blunt stems breaking top outline
    draw_pumpkin(img, 10.5, 19.5, 9.2, 8.2, "orange", stem_cfg=(7, -1.2))
    draw_pumpkin(img, 36.5, 19.5, 9.2, 8.2, "orange", stem_cfg=(7, 1.2))

    # Ambient occlusion shadow where center-front pumpkin overlaps left & right pumpkins
    for y in range(13, 29):
        for x in range(12, 36):
            d = ((x - 23.5) / 11.2) ** 2 + ((y - 21.0) / 9.2) ** 2
            if d <= 1.0:
                cur = get_px(img, x, y)
                if cur[3] == 255 and cur[:3] in PAL["orange"]:
                    idx = PAL["orange"].index(cur[:3])
                    put_px(img, x, y, PAL["orange"][max(0, min(1, idx - 2))])

    # Center-front broad orange pumpkin
    draw_pumpkin(img, 23.5, 21.0, 9.8, 8.4, "orange", stem_cfg=None)

    # Cast shadow from top squat green pumpkin onto the saddle of the three orange pumpkins
    for y in range(11, 19):
        for x in range(12, 36):
            d = ((x - 23.5) / 10.5) ** 2 + ((y - 15.0) / 3.8) ** 2
            if d <= 1.0:
                cur = get_px(img, x, y)
                if cur[3] == 255 and cur[:3] in PAL["orange"]:
                    idx = PAL["orange"].index(cur[:3])
                    new_idx = 0 if d < 0.55 or idx == 0 else max(1, idx - 2)
                    put_px(img, x, y, PAL["orange"][new_idx])

    # Fourth squat green pumpkin resting atop the three orange ones, blunt stem breaking top outline
    draw_pumpkin(img, 23.5, 10.8, 9.4, 6.2, "green", stem_cfg=(6, 0.9), mottled=True)

    return img


def draw_wood_box(img, x0, y0, x1, y1, top_h, shade_bias=0):
    w_ramp = PAL["wood"]
    draw = ImageDraw.Draw(img)
    # Outer outline
    draw.rectangle([x0, y0, x1, y1], fill=(*w_ramp[0], 255))
    # Top plane (3/4 perspective)
    for y in range(y0 + 1, y0 + top_h + 1):
        for x in range(x0 + 1, x1):
            c_idx = min(6, max(1, (6 if y == y0 + 1 and x < (x0 + x1) // 2 else 5) + shade_bias))
            put_px(img, x, y, w_ramp[c_idx])
    # Front face
    for y in range(y0 + top_h + 1, y1):
        for x in range(x0 + 1, x1):
            base = 4 if x < x0 + (x1 - x0) * 0.45 else 3
            if y == y1 - 1:
                base -= 1
            c_idx = min(6, max(1, base + shade_bias))
            put_px(img, x, y, w_ramp[c_idx])


def draw_carpet_roll(img, x0, width, y_back, y_face_top, face_h, ramp_name, accent_ramp_name, reverse_spiral=False):
    ramp = PAL[ramp_name]
    accent = PAL[accent_ramp_name]
    cream = PAL["cream"]

    x1 = x0 + width - 1
    cx = x0 + (width - 1) / 2.0
    rx = width / 2.0 + 0.15

    # 1. Top receding cylinder body (3/4 top plane)
    cyl_mask = set()
    ry_back = 3.2
    cy_back = y_back + ry_back
    cy_front = y_face_top + (face_h - 1) / 2.0

    for y in range(y_back, int(math.ceil(cy_front)) + 1):
        for x in range(x0, x1 + 1):
            if y < cy_back:
                d = ((x - cx) / rx) ** 2 + ((y - cy_back) / ry_back) ** 2
                if d <= 1.0:
                    cyl_mask.add((x, y))
            else:
                if abs(x - cx) <= rx:
                    cyl_mask.add((x, y))

    cyl_bound = inner_boundary(cyl_mask)
    for (x, y) in cyl_mask:
        if (x, y) in cyl_bound:
            put_px(img, x, y, ramp[0])
            continue
        u = (x - cx) / rx
        # Cylindrical top-left shading
        if u < -0.55:
            idx = 3
        elif u < -0.10:
            idx = 5 if y > y_back + 1 else 4
        elif u < 0.32:
            idx = 4
        elif u < 0.68:
            idx = 3
        else:
            idx = 2

        # Curved woven pattern bands across the 3/4 top surface of the carpet roll
        curve_y = y + int(round(1.3 * (u * u)))
        if curve_y in (y_back + 3, y_back + 6):
            if (x + y) % 2 == 0:
                put_px(img, x, y, accent[min(len(accent) - 1, idx)])
            else:
                put_px(img, x, y, cream[min(len(cream) - 1, idx)])
        else:
            put_px(img, x, y, ramp[min(len(ramp) - 1, idx)])

    # 2. Forward-facing spiral cut end
    ry_face = face_h / 2.0 + 0.15
    face_mask = set()
    for dy in range(face_h):
        for dx in range(width):
            x = x0 + dx
            y = y_face_top + dy
            d = ((x - cx) / rx) ** 2 + ((y - cy_front) / ry_face) ** 2
            if d <= 1.0:
                face_mask.add((x, y))

    face_bound = inner_boundary(face_mask)

    # Hand-crafted discrete spiral pixel coordinates (1px continuous spiral coil)
    spiral_13x10 = {
        (3, 7), (2, 6), (2, 5), (2, 4), (2, 3),
        (3, 2), (4, 2), (5, 2), (6, 2), (7, 2), (8, 2), (9, 2),
        (10, 3), (10, 4), (10, 5), (10, 6),
        (9, 7), (8, 7), (7, 7), (6, 7), (5, 7),
        (4, 6), (4, 5), (4, 4),
        (5, 4), (6, 4), (7, 4),
        (8, 5), (7, 6),
    }
    spiral_14x10 = {
        (3, 7), (2, 6), (2, 5), (2, 4), (2, 3),
        (3, 2), (4, 2), (5, 2), (6, 2), (7, 2), (8, 2), (9, 2), (10, 2),
        (11, 3), (11, 4), (11, 5), (11, 6),
        (10, 7), (9, 7), (8, 7), (7, 7), (6, 7), (5, 7),
        (4, 6), (4, 5), (4, 4),
        (5, 4), (6, 4), (7, 4), (8, 4),
        (9, 5), (8, 6), (7, 6),
    }
    raw_spiral = spiral_14x10 if width == 14 else spiral_13x10
    if reverse_spiral:
        spiral_pts = {(width - 1 - sx, sy) for (sx, sy) in raw_spiral}
    else:
        spiral_pts = raw_spiral

    for (x, y) in face_mask:
        if (x, y) in face_bound:
            put_px(img, x, y, ramp[0])
            continue
        dx = x - x0
        dy = y - y_face_top
        u = (x - cx) / rx
        v = (y - cy_front) / ry_face
        light = -0.45 * u - 0.55 * v

        if (dx, dy) in spiral_pts:
            # Cream backing spiral coil facing forward
            if light > 0.15:
                put_px(img, x, y, cream[5])
            elif light > -0.20:
                put_px(img, x, y, cream[4])
            else:
                put_px(img, x, y, cream[2])
        else:
            if light > 0.25:
                put_px(img, x, y, ramp[4])
            elif light > -0.15:
                put_px(img, x, y, ramp[3])
            elif light > -0.45:
                put_px(img, x, y, ramp[2])
            else:
                put_px(img, x, y, ramp[1])


def make_carpet_roll_cradle():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    w_ramp = PAL["wood"]
    r_ramp = PAL["red"]
    y_ramp = PAL["yellow"]
    c_ramp = PAL["cream"]

    # 1. Ground contact shadow under low oak cradle
    draw_shadow_ellipses(
        img,
        [
            (5.0, 29.0, 4.5, 1.8),
            (42.0, 29.0, 4.5, 1.8),
            (23.5, 29.2, 19.5, 1.8),
        ],
    )

    # 2. Rear oak cradle posts & lower recessed stretcher bar
    draw_wood_box(img, 2, 8, 5, 16, top_h=2, shade_bias=0)
    draw_wood_box(img, 42, 8, 45, 16, top_h=2, shade_bias=-1)

    # Lower oak cross-stretcher under cradle
    for x in range(6, 42):
        put_px(img, x, 24, w_ramp[0])
        put_px(img, x, 25, w_ramp[1])
        put_px(img, x, 26, w_ramp[2] if x < 24 else w_ramp[1])
        put_px(img, x, 27, w_ramp[0])

    # 3. Three thick carpet rolls lying front-to-back across the cradle
    draw_carpet_roll(img, x0=4, width=13, y_back=3, y_face_top=11, face_h=10, ramp_name="teal", accent_ramp_name="yellow", reverse_spiral=False)
    draw_carpet_roll(img, x0=31, width=13, y_back=3, y_face_top=11, face_h=10, ramp_name="yellow", accent_ramp_name="red", reverse_spiral=False)
    draw_carpet_roll(img, x0=17, width=14, y_back=2, y_face_top=10, face_h=10, ramp_name="blue", accent_ramp_name="yellow", reverse_spiral=True)

    # 4. Low oak cradle front rail & sturdy side legs
    # Front horizontal oak rail (y=20..24)
    for x in range(5, 43):
        put_px(img, x, 20, w_ramp[0])
        put_px(img, x, 21, w_ramp[5] if x < 24 else w_ramp[4])
        put_px(img, x, 22, w_ramp[4] if x < 24 else w_ramp[3])
        put_px(img, x, 23, w_ramp[3] if x < 24 else w_ramp[2])
        put_px(img, x, 24, w_ramp[0])

    # Left and right front oak cradle legs/posts (y=13..29)
    draw_wood_box(img, 2, 13, 6, 29, top_h=2, shade_bias=0)
    draw_wood_box(img, 41, 13, 45, 29, top_h=2, shade_bias=-1)
    # Wood join detail where front rail meets side legs
    for y in range(21, 24):
        put_px(img, 6, y, w_ramp[2])
        put_px(img, 41, y, w_ramp[1])

    # 5. Wide red fringed flap draped forward over the front oak rail (x=13..34)
    fx0, fx1 = 13, 34
    # Tuck crease just under the spiral faces
    for x in range(fx0 + 1, fx1):
        put_px(img, x, 19, r_ramp[0])

    # Top curved bend of the red flap folding OVER the front rail (y=20..21)
    for x in range(fx0, fx1 + 1):
        if x in (fx0, fx1):
            put_px(img, x, 20, r_ramp[0])
            put_px(img, x, 21, r_ramp[0])
        else:
            is_left = x < 25
            put_px(img, x, 20, r_ramp[5] if is_left else r_ramp[4])
            put_px(img, x, 21, r_ramp[4] if is_left else r_ramp[3])

    # Hanging vertical front face of the wide red flap (y=22..26)
    for y in range(22, 27):
        for x in range(fx0, fx1 + 1):
            if x in (fx0, fx1):
                put_px(img, x, y, r_ramp[0])
                continue
            if y == 26:
                put_px(img, x, y, r_ramp[1] if x < 26 else r_ramp[0])
                continue
            if y == 24:
                # Woven golden-cream motif border band on flap
                if (x - fx0) % 3 == 1:
                    put_px(img, x, y, y_ramp[4] if x < 26 else y_ramp[3])
                elif (x - fx0) % 3 == 2:
                    put_px(img, x, y, c_ramp[5] if x < 26 else c_ramp[3])
                else:
                    put_px(img, x, y, r_ramp[2])
                continue

            # Subtle cloth drape pleats
            pleat = ((x - fx0) % 6 == 0)
            if pleat:
                put_px(img, x, y, r_ramp[2] if x < 26 else r_ramp[1])
            elif x < 20:
                put_px(img, x, y, r_ramp[4] if y == 22 else r_ramp[3])
            elif x < 29:
                put_px(img, x, y, r_ramp[3])
            else:
                put_px(img, x, y, r_ramp[2])

    # Knotted cream fringe hanging along bottom of the wide red flap (y=27..29)
    for x in range(fx0, fx1 + 1):
        if x in (fx0, fx1):
            put_px(img, x, 27, c_ramp[0])
            put_px(img, x, 28, c_ramp[0])
            continue
        is_long = (x % 2 == 0)
        put_px(img, x, 27, c_ramp[5] if is_long and x < 27 else c_ramp[3])
        if is_long:
            put_px(img, x, 28, c_ramp[4] if x < 27 else c_ramp[2])
            put_px(img, x, 29, c_ramp[0])
        else:
            put_px(img, x, 28, c_ramp[0])

    # Subtle shadow cast immediately to the right of the draped flap onto the oak rail
    for y in range(21, 24):
        put_px(img, fx1 + 1, y, w_ramp[1])

    return img


def draw_straw_brim(img, cx, cy, rx, ry, tilt_slope, wave_phase, wave_amp):
    w, h = img.size
    y_ramp = PAL["yellow"]

    # Cast soft opaque shadow onto whatever sits directly beneath this brim
    for y in range(h):
        for x in range(w):
            u = (x - (cx + 0.8)) / (rx * 0.96)
            if abs(u) > 1.1:
                continue
            wave = wave_amp * math.sin(u * math.pi * 2.2 + wave_phase) + tilt_slope * u
            v = (y - (cy + 1.4 + wave)) / (ry * 0.95)
            if u * u + v * v <= 1.0:
                cur = get_px(img, x, y)
                if cur[3] == 255:
                    rgb = cur[:3]
                    if rgb in PAL["yellow"]:
                        idx = PAL["yellow"].index(rgb)
                        put_px(img, x, y, PAL["yellow"][max(0, min(1, idx - 2))])
                    elif rgb in PAL["wood"]:
                        idx = PAL["wood"].index(rgb)
                        put_px(img, x, y, PAL["wood"][max(0, min(2, idx - 2))])

    # Build 2px-thick wavy 3/4 oval brim mask
    mask = set()
    for y in range(h):
        for x in range(w):
            u = (x - cx) / rx
            if abs(u) > 1.05:
                continue
            wave = wave_amp * math.sin(u * math.pi * 2.2 + wave_phase) + tilt_slope * u
            # Check upper surface or 1px thick front rim lip
            v_top = (y - (cy + wave)) / ry
            v_lip = (y - (cy + 0.85 + wave)) / ry
            if (u * u + v_top * v_top <= 1.0) or (y > cy and (u * u + v_lip * v_lip <= 1.0)):
                mask.add((x, y))

    bound = inner_boundary(mask)
    for (x, y) in mask:
        if (x, y) in bound:
            put_px(img, x, y, y_ramp[0])
            continue
        u = (x - cx) / rx
        wave = wave_amp * math.sin(u * math.pi * 2.2 + wave_phase) + tilt_slope * u
        v = (y - (cy + wave)) / ry

        # Top-left lighting + woven straw texture
        light = -0.52 * u - 0.35 * v + 0.35
        weave = 0.09 if ((x + y) % 2 == 0) else -0.05
        # Extra golden catchlight along jutting front-left rim
        rim_boost = 0.14 if (u < 0.15 and v > 0.35) else 0.0
        val = light + weave + rim_boost

        if val > 0.68:
            idx = 5
        elif val > 0.42:
            idx = 4
        elif val > 0.16:
            idx = 3
        elif val > -0.12:
            idx = 2
        else:
            idx = 1
        put_px(img, x, y, y_ramp[idx])


def make_straw_hat_stack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    w_ramp = PAL["wood"]
    y_ramp = PAL["yellow"]
    s_ramp = PAL["straw"]
    st_ramp = PAL["steel"]

    # 1. Ground contact shadow under low square packing block
    draw_shadow_ellipses(img, [(15.5, 29.0, 11.8, 2.0)])

    # 2. Low square packing block in 3/4 top-down view (x=6..25, y=20..29)
    bx0, bx1 = 6, 25
    by_top, by_mid, by_bot = 20, 24, 29
    draw = ImageDraw.Draw(img)
    draw.rectangle([bx0, by_top, bx1, by_bot], fill=(*w_ramp[0], 255))

    # Top plane of square block (y=21..23)
    for y in range(by_top + 1, by_mid):
        for x in range(bx0 + 1, bx1):
            put_px(img, x, y, w_ramp[5] if x < 16 else w_ramp[4])

    # Beveled front-top edge (y=24)
    for x in range(bx0 + 1, bx1):
        put_px(img, x, by_mid, w_ramp[6] if x < 14 else w_ramp[5])

    # Front wooden crate slats & corner stiles (y=25..28)
    for y in range(by_mid + 1, by_bot):
        for x in range(bx0 + 1, bx1):
            if x in (bx0 + 1, bx0 + 2):
                # Lit left corner post
                put_px(img, x, y, w_ramp[4] if y < 28 else w_ramp[3])
            elif x in (bx1 - 2, bx1 - 1):
                # Shaded right corner post
                put_px(img, x, y, w_ramp[2] if y < 28 else w_ramp[1])
            elif y == 26:
                # Horizontal plank seam
                put_px(img, x, y, w_ramp[1])
            else:
                base = 4 if x < 15 else 3
                if (x * 3 + y) % 7 == 0:
                    base -= 1
                put_px(img, x, y, w_ramp[max(1, base)])

    # Corner nails on packing block
    put_px(img, bx0 + 2, 25, st_ramp[3])
    put_px(img, bx0 + 2, 28, st_ramp[2])
    put_px(img, bx1 - 2, 25, st_ramp[2])
    put_px(img, bx1 - 2, 28, st_ramp[1])

    # 3. Stack of 5 broad straw hats with uneven golden brims jutting out
    brim_specs = [
        # (cx, cy, rx, ry, tilt_slope, wave_phase, wave_amp)
        (15.2, 20.4, 12.2, 3.6, -0.45, 0.4, 0.75),  # Bottom brim resting on block
        (17.4, 18.0, 12.4, 3.7,  0.75, 2.1, 0.85),  # Juts far right (x up to 29)
        (13.6, 15.4, 12.6, 3.8, -0.80, 4.0, 0.90),  # Juts far left (x down to 1)
        (17.0, 12.7, 12.8, 3.9,  0.60, 1.2, 0.85),  # Juts right-front (x up to 30)
        (15.2,  9.7, 12.6, 4.3, -0.25, 3.3, 0.70),  # Top hat's full 3/4 oval brim
    ]
    for spec in brim_specs:
        draw_straw_brim(img, *spec)

    # 4. Cast shadow of top domed crown onto right side of top brim
    dcx, dcy_base = 15.2, 8.8
    drx, dry_base = 6.3, 2.3
    for y in range(6, 13):
        for x in range(15, 26):
            d = ((x - (dcx + 2.2)) / (drx + 1.2)) ** 2 + ((y - (dcy_base + 0.6)) / (dry_base + 0.7)) ** 2
            if d <= 1.0:
                cur = get_px(img, x, y)
                if cur[3] == 255 and cur[:3] in y_ramp:
                    idx = y_ramp.index(cur[:3])
                    put_px(img, x, y, y_ramp[max(1, idx - 2)])

    # 5. One domed crown rising on top (y=2..11, x=9..21)
    dome_top_y = 2.0
    dome_h = dcy_base - dome_top_y
    dome_mask = set()
    for y in range(1, 13):
        for x in range(7, 24):
            u = (x - dcx) / drx
            if y <= dcy_base:
                v_up = (dcy_base - y) / dome_h
                if u * u + v_up * v_up <= 1.0:
                    dome_mask.add((x, y))
            else:
                v_dn = (y - dcy_base) / dry_base
                if u * u + v_dn * v_dn <= 1.0:
                    dome_mask.add((x, y))

    dome_bound = inner_boundary(dome_mask)
    for (x, y) in dome_mask:
        u = (x - dcx) / drx
        # Braided straw crown band where dome meets top brim
        band_y = dcy_base + dry_base * math.sqrt(max(0.0, 1.0 - min(1.0, u * u)))
        dist_from_base = band_y - y

        if (x, y) in dome_bound:
            if y >= dcy_base - 0.5:
                put_px(img, x, y, s_ramp[0])
            else:
                put_px(img, x, y, y_ramp[0])
            continue

        if dist_from_base <= 1.15 and y >= dcy_base - 0.5:
            # Braided natural straw hatband around crown base
            if u < -0.2:
                put_px(img, x, y, s_ramp[3] if (x % 2 == 0) else s_ramp[2])
            elif u < 0.35:
                put_px(img, x, y, s_ramp[2] if (x % 2 == 0) else s_ramp[1])
            else:
                put_px(img, x, y, s_ramp[1])
            continue

        # Spherical dome lighting + woven straw texture
        sy = (y - (dcy_base - 1.2)) / (dome_h * 0.92)
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, u * u * 0.8 + sy * sy * 0.7)))
        light = (-0.55 * u) + (-0.60 * sy) + (0.56 * nz)
        weave = 0.08 if ((x + y) % 2 == 0) else -0.06
        val = light + weave

        if val > 0.78:
            idx = 5
        elif val > 0.50:
            idx = 4
        elif val > 0.20:
            idx = 3
        elif val > -0.08:
            idx = 2
        else:
            idx = 1
        put_px(img, x, y, y_ramp[idx])

    return img


def validate_sprite(img, sprite_id, expected_size):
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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(1634)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pumpkin-pyramid", (48, 32), make_pumpkin_pyramid()),
        ("fa-carpet-roll-cradle", (48, 32), make_carpet_roll_cradle()),
        ("fa-straw-hat-stack", (32, 32), make_straw_hat_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()