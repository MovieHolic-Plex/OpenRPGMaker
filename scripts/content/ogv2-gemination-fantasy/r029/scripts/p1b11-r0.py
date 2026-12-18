import math
import os
import pathlib
import random
import sys
from PIL import Image


RAW_PALETTE = {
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


def build_palette():
    pal = {}
    valid_rgb = set()
    for name, shades in RAW_PALETTE.items():
        ramp = []
        for hx in shades:
            r = int(hx[1:3], 16)
            g = int(hx[3:5], 16)
            b = int(hx[5:7], 16)
            ramp.append((r, g, b, 255))
            valid_rgb.add((r, g, b))
        pal[name] = ramp
    return pal, valid_rgb


PAL, VALID_RGB = build_palette()


def put(img, x, y, color):
    ix, iy = int(x), int(y)
    if 0 <= ix < img.width and 0 <= iy < img.height:
        img.putpixel((ix, iy), color)


def is_boundary(mask, x, y):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def draw_shadow_oval(img, cx, cy, rx, ry):
    c_inner = PAL["asphalt"][0]
    c_outer = PAL["asphalt"][1]
    w, h = img.size
    for y in range(h):
        for x in range(w):
            d2 = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d2 <= 0.55:
                put(img, x, y, c_inner)
            elif d2 <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    put(img, x, y, c_outer)


def render_beam(img, x0, y0, x1, y1, radius, ramp, wave_amp=0.0, wave_freq=1.5, dark_bias=0):
    w, h = img.size
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    if length == 0:
        return set()
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux
    if nx + ny < 0:
        nx, ny = -nx, -ny

    mask = set()
    meta = {}
    for y in range(h):
        for x in range(w):
            px, py = x - x0, y - y0
            t = px * ux + py * uy
            if -0.5 <= t <= length + 0.5:
                u_norm = max(0.0, min(1.0, t / length))
                wave = wave_amp * math.sin(u_norm * math.pi * wave_freq)
                d = (px * nx + py * ny) - wave
                taper = 1.0
                if t < 0.4:
                    taper = max(0.5, 1.0 - (0.4 - t) * 0.7)
                elif t > length - 0.4:
                    taper = max(0.5, 1.0 - (t - (length - 0.4)) * 0.7)
                if abs(d) <= radius * taper:
                    mask.add((x, y))
                    meta[(x, y)] = (u_norm, d / max(0.1, radius * taper))

    max_idx = len(ramp) - 1
    for x, y in mask:
        if is_boundary(mask, x, y):
            put(img, x, y, ramp[0])
        else:
            u_norm, d_norm = meta[(x, y)]
            grain = ((x * 3 + y * 5) % 5 == 0)
            if d_norm < -0.18:
                idx = max_idx - dark_bias - (1 if u_norm > 0.72 else 0)
            elif d_norm < 0.25:
                idx = max_idx - 1 - dark_bias - (1 if grain else 0)
            else:
                idx = max(1, max_idx - 3 - dark_bias)
            idx = max(1, min(max_idx, idx))
            put(img, x, y, ramp[idx])
    return mask


def build_sailcloth_deck_bath():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    cream = PAL["cream"]
    blue = PAL["blue"]
    red = PAL["red"]
    yellow = PAL["yellow"]
    cw = PAL["coolwhite"]

    # 1. Ground contact shadows under belly and four teak feet
    draw_shadow_oval(img, 23.5, 27.6, 13.5, 2.2)
    draw_shadow_oval(img, 3.5, 24.5, 2.4, 1.3)
    draw_shadow_oval(img, 11.0, 28.5, 2.6, 1.3)
    draw_shadow_oval(img, 43.5, 24.5, 2.4, 1.3)
    draw_shadow_oval(img, 36.0, 28.5, 2.6, 1.3)

    # 2. Rear crossed teak beams and top spreader rails (behind the sailcloth)
    render_beam(img, 10.5, 9.5, 3.2, 24.0, 1.75, wood, dark_bias=1)
    render_beam(img, 36.5, 9.5, 43.8, 24.0, 1.75, wood, dark_bias=1)
    render_beam(img, 4.2, 5.2, 11.0, 9.8, 1.65, wood, dark_bias=0)
    render_beam(img, 42.8, 5.2, 36.0, 9.8, 1.65, wood, dark_bias=1)

    # 3. Deep sagging oval cream sailcloth basin (front face + top rim silhouette)
    cx, cy_rim = 23.5, 8.5
    rx_rim, ry_rim = 16.5, 4.8

    rim_mask = set()
    for y in range(h):
        for x in range(w):
            if ((x - cx) / rx_rim) ** 2 + ((y - cy_rim) / ry_rim) ** 2 <= 1.0:
                rim_mask.add((x, y))

    belly_mask = set()
    y_bot_by_x = {}
    for x in range(8, 40):
        u = (x - cx) / 15.8
        if abs(u) <= 1.0:
            y_bot = int(round(12.6 + 14.4 * math.pow(max(0.0, 1.0 - u * u), 0.60)))
            y_bot_by_x[x] = y_bot
            for y in range(int(cy_rim), y_bot + 1):
                belly_mask.add((x, y))

    tub_mask = rim_mask | belly_mask

    for x, y in tub_mask:
        if is_boundary(tub_mask, x, y):
            put(img, x, y, cream[0])
        else:
            u = (x - cx) / 16.0
            y_front_lip = cy_rim + ry_rim * math.sqrt(max(0.0, 1.0 - min(1.0, u * u)))
            y_bot = y_bot_by_x.get(x, 26)
            v = (y - y_front_lip) / max(1.0, y_bot - y_front_lip)

            # Rolled lip shadow and top-left lit sagging canvas folds
            if 0.0 <= y - y_front_lip <= 1.3:
                shade = cream[2] if u < 0.2 else cream[1]
            else:
                light = -0.62 * u - 0.48 * (v - 0.35)
                # Diagonal tension folds near left and right support corners
                fold_l = abs((x - 10) - 0.65 * (y - 12)) < 0.75 and 13 <= y <= 21
                fold_r = abs((37 - x) - 0.65 * (y - 12)) < 0.75 and 13 <= y <= 21
                if fold_l:
                    shade = cream[3]
                elif fold_r:
                    shade = cream[1]
                elif light > 0.38:
                    shade = cream[6] if (11 <= x <= 15 and 13 <= y <= 16) else cream[5]
                elif light > 0.12:
                    shade = cream[5] if (x + y) % 3 != 0 else cream[4]
                elif light > -0.16:
                    shade = cream[4]
                elif light > -0.40:
                    shade = cream[3]
                else:
                    shade = cream[2] if v < 0.86 else cream[1]
            put(img, x, y, shade)

    # 4. Broad red patch sewn onto the front sagging face
    patch_mask = set()
    for x in range(16, 32):
        un = (x - cx) / 8.2
        dy = int(round(1.6 * max(0.0, 1.0 - un * un)))
        yt = 15 + dy
        yb = 22 + dy
        for y in range(yt, yb + 1):
            if (x in (16, 31)) and (y in (yt, yb)):
                continue
            if (x, y) in belly_mask and not is_boundary(tub_mask, x, y):
                patch_mask.add((x, y))

    for x, y in patch_mask:
        if is_boundary(patch_mask, x, y):
            put(img, x, y, red[0])
        else:
            u = (x - cx) / 7.5
            v = (y - 19.0) / 4.0
            light = -0.6 * u - 0.45 * v
            is_stitch = (
                is_boundary(patch_mask, x - 1, y)
                or is_boundary(patch_mask, x + 1, y)
                or is_boundary(patch_mask, x, y - 1)
                or is_boundary(patch_mask, x, y + 1)
            ) and ((x + y) % 2 == 0)
            if is_stitch:
                shade = red[4] if light > -0.1 else red[1]
            elif light > 0.35:
                shade = red[5] if (x <= 19 and y <= 18) else red[4]
            elif light > 0.05:
                shade = red[4]
            elif light > -0.25:
                shade = red[3]
            else:
                shade = red[2] if u < 0.65 else red[1]
            put(img, x, y, shade)

    # 5. Top 3/4 oval rolled sailcloth rim, inner canvas wall, and blue water
    inner_rx, inner_ry = 14.2, 3.4
    cy_inner = 8.7
    inner_mask = set()
    for x, y in rim_mask:
        if ((x - cx) / inner_rx) ** 2 + ((y - cy_inner) / inner_ry) ** 2 <= 1.0:
            inner_mask.add((x, y))

    # Rolled rim shading
    rolled_rim = rim_mask - inner_mask
    for x, y in rolled_rim:
        if is_boundary(tub_mask, x, y):
            put(img, x, y, cream[0])
        elif (
            (x - 1, y) in inner_mask
            or (x + 1, y) in inner_mask
            or (x, y - 1) in inner_mask
            or (x, y + 1) in inner_mask
        ):
            put(img, x, y, cream[2] if y > cy_rim else cream[1])
        else:
            angle_light = -0.6 * ((x - cx) / rx_rim) - 0.7 * ((y - cy_rim) / ry_rim)
            if angle_light > 0.32:
                put(img, x, y, cream[6])
            elif angle_light > -0.05:
                put(img, x, y, cream[5])
            elif angle_light > -0.38:
                put(img, x, y, cream[4])
            else:
                put(img, x, y, cream[3])

    # Inner canvas wall visible above water level (hollow interior catches top-left light on right-back wall)
    water_mask = set()
    for x, y in inner_mask:
        if ((x - cx) / 13.8) ** 2 + ((y - 9.5) / 2.9) ** 2 <= 1.0 and y >= 7:
            water_mask.add((x, y))

    for x, y in inner_mask - water_mask:
        u = (x - cx) / inner_rx
        if u < -0.25:
            put(img, x, y, cream[1])
        elif u < 0.25:
            put(img, x, y, cream[2])
        else:
            put(img, x, y, cream[4] if u > 0.55 else cream[3])

    # Blue water pool inside the sailcloth bath
    for x, y in water_mask:
        u = (x - cx) / 13.8
        v = (y - 9.4) / 2.9
        if is_boundary(water_mask, x, y):
            if y <= 8 and u < 0.15:
                put(img, x, y, blue[0])
            elif y >= 11:
                put(img, x, y, blue[2])
            else:
                put(img, x, y, blue[1])
        else:
            if u < -0.42 or (y == 8 and u < 0.0):
                put(img, x, y, blue[2])
            elif u < 0.22:
                put(img, x, y, blue[3])
            else:
                put(img, x, y, blue[4])

    # Crisp water surface ripples and meniscus sparkles
    for rx in range(15, 21):
        if (rx, 9) in water_mask:
            put(img, rx, 9, blue[5])
    for rx in range(24, 31):
        if (rx, 10) in water_mask:
            put(img, rx, 10, blue[5])
    for rx, ry in [(17, 9), (26, 10), (33, 9), (21, 11)]:
        if (rx, ry) in water_mask:
            put(img, rx, ry, cw[5] if rx in (17, 26) else blue[5])

    # 6. Front crossing teak legs completing the left & right X-frames + canvas loop straps
    render_beam(img, 5.0, 5.8, 11.2, 28.2, 1.75, wood, dark_bias=0)
    render_beam(img, 42.0, 5.8, 35.8, 28.2, 1.75, wood, dark_bias=0)

    # Sailcloth attachment sleeves wrapping over the left and right teak spreaders
    for sx, sy, c_idx in [
        (6, 7, 0), (7, 7, 5), (8, 7, 6), (9, 7, 0),
        (6, 8, 0), (7, 8, 4), (8, 8, 5), (9, 8, 3),
        (7, 9, 0), (8, 9, 3), (9, 9, 4), (10, 9, 0),
        (38, 7, 0), (39, 7, 4), (40, 7, 3), (41, 7, 0),
        (38, 8, 3), (39, 8, 4), (40, 8, 2), (41, 8, 0),
        (37, 9, 0), (38, 9, 3), (39, 9, 2), (40, 9, 0),
    ]:
        put(img, sx, sy, cream[c_idx])

    # Brass pivot bolts at the X-leg intersections
    for px, py in [(7, 16), (39, 16)]:
        put(img, px, py, yellow[4])
        put(img, px + 1, py, yellow[3])
        put(img, px, py + 1, yellow[2])
        put(img, px + 1, py + 1, wood[0])

    return img


def interp_profile(pts, x):
    if x <= pts[0][0]:
        return pts[0][1]
    if x >= pts[-1][0]:
        return pts[-1][1]
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        if x0 <= x <= x1:
            t = (x - x0) / (x1 - x0)
            s = 0.5 - 0.5 * math.cos(t * math.pi)
            return y0 + (y1 - y0) * s
    return pts[-1][1]


def build_copper_salvage_wheelbarrow():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    copper = PAL["orange"]
    brick = PAL["brick"]
    teal = PAL["teal"]
    kuro = PAL["kuro"]
    soil = PAL["soil"]
    cream = PAL["cream"]

    # 1. Ground contact shadows under front wheel, low frame, and two resting rear driftwood handles
    draw_shadow_oval(img, 9.0, 27.8, 5.5, 1.8)
    draw_shadow_oval(img, 22.0, 25.0, 8.5, 2.0)
    draw_shadow_oval(img, 42.5, 22.5, 3.0, 1.3)
    draw_shadow_oval(img, 44.5, 28.5, 3.2, 1.4)

    # 2. Far (rear/upper) driftwood shaft & rear cross-brace resting behind
    render_beam(img, 10.5, 19.0, 18.0, 16.0, 1.5, soil, dark_bias=1)
    render_beam(img, 30.0, 14.2, 43.2, 21.6, 1.75, soil, wave_amp=0.45, wave_freq=2.0, dark_bias=1)
    render_beam(img, 33.5, 15.8, 33.5, 22.5, 1.35, soil, dark_bias=1)

    # 3. Single black wheel tucked directly under the cauldron's rounded front nose
    w_cx, w_cy = 8.6, 22.4
    w_rx, w_ry = 5.0, 5.4

    # 3D tire tread thickness on right side
    tread_mask = set()
    for y in range(h):
        for x in range(w):
            if ((x - (w_cx + 1.2)) / w_rx) ** 2 + ((y - (w_cy - 0.2)) / w_ry) ** 2 <= 1.0:
                tread_mask.add((x, y))
    for x, y in tread_mask:
        put(img, x, y, kuro[0] if is_boundary(tread_mask, x, y) else kuro[1])

    # Front face of black spoked wheel
    wheel_mask = set()
    for y in range(h):
        for x in range(w):
            if ((x - w_cx) / w_rx) ** 2 + ((y - w_cy) / w_ry) ** 2 <= 1.0:
                wheel_mask.add((x, y))

    for x, y in wheel_mask:
        dx = x - w_cx
        dy = y - w_cy
        dist = math.hypot(dx / w_rx, dy / w_ry)
        if is_boundary(wheel_mask, x, y):
            put(img, x, y, kuro[0])
        elif dist >= 0.64:
            # Outer black tire/iron rim
            light = -0.65 * (dx / w_rx) - 0.65 * (dy / w_ry)
            if light > 0.42:
                put(img, x, y, kuro[4])
            elif light > 0.05:
                put(img, x, y, kuro[3])
            elif light > -0.35:
                put(img, x, y, kuro[2])
            else:
                put(img, x, y, kuro[1])
        elif dist <= 0.30:
            # Central wheel hub
            put(img, x, y, kuro[4] if (dx + dy < 0) else kuro[2])
        else:
            # Spokes vs dark wheel recesses
            on_spoke = (abs(dx) <= 0.65) or (abs(dy) <= 0.65)
            if on_spoke:
                put(img, x, y, kuro[3] if (dx + dy < 0.5) else kuro[2])
            else:
                put(img, x, y, kuro[0] if (dx > 0 and dy > 0) else kuro[1])

    # 4. Near driftwood axle fork & lower cradle running from wheel hub to resting rear handle
    render_beam(img, 8.8, 22.6, 17.5, 20.4, 1.55, soil, dark_bias=0)
    render_beam(img, 17.5, 20.4, 29.0, 20.2, 1.55, soil, dark_bias=1)
    # Axle pin highlight on hub
    put(img, 8, 22, soil[5])
    put(img, 9, 23, soil[3])

    # 5. Salvaged copper cauldron forming the wheelbarrow belly (with rounded nose over the wheel)
    def rim_params(x):
        u = (x - 19.2) / 13.0
        ry = 4.5 * (1.0 + 0.08 * max(-1.0, min(1.0, u)))
        cy = 8.0 + 0.35 * u
        return u, cy, ry

    rim_mask = set()
    for y in range(h):
        for x in range(5, 34):
            u, cy, ry = rim_params(x)
            if u * u + ((y - cy) / ry) ** 2 <= 1.0:
                rim_mask.add((x, y))

    bot_pts = [
        (5, 13.0),
        (7, 15.8),
        (10, 17.2),
        (14, 19.6),
        (18, 22.4),
        (22, 23.3),
        (27, 22.0),
        (31, 18.2),
        (33, 13.2),
    ]
    top_nose_pts = [
        (5, 10.2),
        (6, 8.2),
        (32, 8.4),
        (33, 10.8),
    ]

    cauldron_body = set()
    for x in range(5, 34):
        yb = int(round(interp_profile(bot_pts, x)))
        yt = int(round(interp_profile(top_nose_pts, x)))
        for y in range(yt, yb + 1):
            # Subtle cauldron neck pinch right under the rolled lip on left and right
            if y in (10, 11) and x in (5, 33):
                continue
            cauldron_body.add((x, y))

    cauldron_mask = rim_mask | cauldron_body

    # Exterior hammered copper belly shading + sea-salvage verdigris patina & riveted patch
    patina_spots = {
        (17, 21), (18, 21), (19, 22), (20, 22),
        (24, 21), (25, 21), (26, 20), (11, 15), (12, 16),
    }
    patch_rect = {(x, y) for x in range(23, 29) for y in range(15, 20)}

    for x, y in cauldron_mask:
        if is_boundary(cauldron_mask, x, y):
            put(img, x, y, copper[0])
        else:
            nx = (x - 19.0) / 14.0
            yb = interp_profile(bot_pts, x)
            ny = (y - 14.5) / 8.5
            # Spherical top-left lighting with bright gleam on the rounded front nose
            light = -0.62 * nx - 0.52 * ny
            hammer = ((x * 5 + y * 3) % 7 == 0) * 0.08

            if (x, y) in patina_spots:
                put(img, x, y, teal[3] if light > -0.15 else teal[2])
            elif (x, y) in patch_rect:
                # Riveted salvage copper patch on side belly
                if x in (23, 28) or y in (15, 19):
                    is_rivet = (x in (24, 27) and y in (15, 19)) or (y == 17 and x in (23, 28))
                    if is_rivet:
                        put(img, x, y, copper[5])
                    else:
                        put(img, x, y, copper[1] if (x == 28 or y == 19) else copper[2])
                else:
                    put(img, x, y, copper[3] if light > -0.2 else copper[2])
            else:
                val = light + hammer
                if (8 <= x <= 12 and 11 <= y <= 14) and val > 0.34:
                    shade = copper[5]
                elif val > 0.30:
                    shade = copper[4]
                elif val > 0.04:
                    shade = copper[3]
                elif val > -0.26:
                    shade = copper[2]
                else:
                    shade = copper[1]
                put(img, x, y, shade)

    # Under-lip shadow crease just below the rolled copper rim
    for x in range(7, 32):
        u, cy, ry = rim_params(x)
        if abs(u) < 0.96:
            y_lip = int(round(cy + ry * math.sqrt(max(0.0, 1.0 - u * u))))
            if (x, y_lip + 1) in cauldron_mask and not is_boundary(cauldron_mask, x, y_lip + 1):
                put(img, x, y_lip + 1, copper[1] if x < 24 else copper[0])

    # Cauldron side ring-handle lug on the near belly
    for lx, ly, col in [
        (17, 15, copper[0]), (18, 15, copper[4]), (19, 15, copper[0]),
        (16, 16, copper[4]), (17, 16, copper[1]), (19, 16, copper[3]),
        (16, 17, copper[3]), (19, 17, copper[2]),
        (17, 18, copper[2]), (18, 18, copper[1]),
    ]:
        put(img, lx, ly, col)

    # Top 3/4 oval opening & rolled copper rim
    inner_mask = set()
    for x, y in rim_mask:
        u = (x - 19.3) / 10.6
        _, cy, ry = rim_params(x)
        ry_in = max(2.2, ry - 1.45)
        if u * u + ((y - (cy + 0.25)) / ry_in) ** 2 <= 1.0:
            inner_mask.add((x, y))

    for x, y in rim_mask - inner_mask:
        if is_boundary(cauldron_mask, x, y):
            put(img, x, y, copper[0])
        elif (
            (x - 1, y) in inner_mask
            or (x + 1, y) in inner_mask
            or (x, y - 1) in inner_mask
            or (x, y + 1) in inner_mask
        ):
            put(img, x, y, copper[1] if y < 8 else copper[2])
        else:
            u, cy, ry = rim_params(x)
            rim_light = -0.6 * u - 0.7 * ((y - cy) / ry)
            if rim_light > 0.36:
                put(img, x, y, copper[5])
            elif rim_light > 0.0:
                put(img, x, y, copper[4])
            elif rim_light > -0.35:
                put(img, x, y, copper[3])
            else:
                put(img, x, y, copper[2])

    # Deep dark hammered copper interior (shadowed under top-left lip, lit on far-right curve)
    for x, y in inner_mask:
        u = (x - 19.3) / 10.6
        v = (y - 8.2) / 3.2
        if (x, y) in {(22, 9), (23, 10), (20, 10)}:
            put(img, x, y, teal[2])
        elif u < -0.35 or v < -0.32:
            put(img, x, y, copper[0] if (u < -0.6 or v < -0.58) else brick[1])
        elif u < 0.22:
            put(img, x, y, copper[1])
        elif u < 0.65:
            put(img, x, y, copper[2])
        else:
            put(img, x, y, copper[3])

    # 6. Near (front/lower) driftwood handle emerging behind cauldron and resting on ground + rope lashings
    render_beam(img, 28.5, 20.0, 45.0, 28.0, 1.8, soil, wave_amp=0.5, wave_freq=2.0, dark_bias=0)

    # Driftwood knots for weathered texture
    for kx, ky in [(36, 17), (35, 23), (41, 26)]:
        put(img, kx, ky, soil[1])
        put(img, kx - 1, ky, soil[4])

    # Salvage rope lashings tying the cauldron belly to the driftwood frame
    for rx_base, ry_top, ry_bot in [(14, 18, 22), (28, 18, 22)]:
        for ry in range(ry_top, ry_bot + 1):
            put(img, rx_base - 1, ry, cream[0])
            put(img, rx_base, ry, cream[5] if ry < ry_top + 2 else cream[3])
            put(img, rx_base + 1, ry, cream[4] if ry < ry_top + 2 else cream[2])
            put(img, rx_base + 2, ry, cream[0])

    return img


def build_banana_leaf_parcel():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    leaf = PAL["foliage"]
    cream = PAL["cream"]
    ash = PAL["asphalt"]

    # 1. Soft contact shadow under the three triangular parcel fronts
    for idx in range(3):
        bx = 2 + idx * 9
        for dx in range(2, 8):
            put(img, bx + dx, 14, ash[1])
        for dx in range(3, 7):
            put(img, bx + dx, 15, ash[0] if dx in (4, 5) else ash[1])
    put(img, 11, 13, ash[0])
    put(img, 20, 13, ash[0])

    # 2. Three fat green banana-leaf parcels side-by-side (each 10px wide sharing 1px dark seams)
    # Parcel columns: bx in {2, 11, 20}, local dx in 0..9 (dx=0,9 seams; dx=1..8 fat 8px interior)
    for idx in range(3):
        bx = 2 + idx * 9
        # Subtle global top-left light drop across the 3 parcels while keeping each fat and distinct
        g_bias = 1 if idx == 2 else 0

        def lcol(level):
            return leaf[max(1, min(6, level - g_bias))]

        # y = 1: rounded rear hump outline of each parcel
        for dx in range(2, 8):
            put(img, bx + dx, 1, leaf[0])

        # y = 2: plump glossy back top of banana leaf
        put(img, bx + 1, 2, leaf[0])
        put(img, bx + 8, 2, leaf[0])
        row2 = [5, 6, 6, 5, 5, 4] if idx == 0 else [5, 6, 5, 5, 4, 3]
        for i, lv in enumerate(row2):
            put(img, bx + 2 + i, 2, lcol(lv))

        # y = 3: top plane behind tie with transverse banana-leaf vein striations
        put(img, bx + 0, 3, leaf[0])
        put(img, bx + 9, 3, leaf[0])
        row3 = [4, 5, 6, 4, 5, 4, 3, 2]
        for i, lv in enumerate(row3):
            put(img, bx + 1 + i, 3, lcol(lv))

        # y = 8: top-front shoulder emerging from under the broad cream tie
        put(img, bx + 0, 8, leaf[0])
        put(img, bx + 9, 8, leaf[0])
        row8 = [2, 4, 5, 4, 4, 3, 3, 2]
        for i, lv in enumerate(row8):
            put(img, bx + 1 + i, 8, lcol(lv))

        # y = 9..14: folded triangular front end facing forward (envelope fold lines + tapered triangle prow)
        # y = 9: upper side bevels + apex of folded triangular front flap
        put(img, bx + 0, 9, leaf[0])
        put(img, bx + 9, 9, leaf[0])
        put(img, bx + 1, 9, lcol(5))
        put(img, bx + 2, 9, lcol(6 if idx == 0 else 5))
        put(img, bx + 3, 9, leaf[1])  # left diagonal fold crease
        put(img, bx + 4, 9, lcol(5))  # triangle flap apex left
        put(img, bx + 5, 9, lcol(4))  # triangle flap apex right
        put(img, bx + 6, 9, leaf[1])  # right diagonal fold crease
        put(img, bx + 7, 9, lcol(3))
        put(img, bx + 8, 9, leaf[2])

        # y = 10: widening triangular flap face with diagonal fold seams
        put(img, bx + 0, 10, leaf[0])
        put(img, bx + 9, 10, leaf[0])
        put(img, bx + 1, 10, lcol(4))
        put(img, bx + 2, 10, leaf[1])  # left diagonal fold crease
        put(img, bx + 3, 10, lcol(6 if idx < 2 else 5))
        put(img, bx + 4, 10, lcol(5))
        put(img, bx + 5, 10, lcol(4))
        put(img, bx + 6, 10, lcol(3))
        put(img, bx + 7, 10, leaf[1])  # right diagonal fold crease
        put(img, bx + 8, 10, leaf[2])

        # y = 11: tapered triangular front contour (width 8: dx=1..8)
        put(img, bx + 1, 11, leaf[0])
        put(img, bx + 8, 11, leaf[0])
        row11 = [5, 5, 4, 4, 3, 2]
        for i, lv in enumerate(row11):
            put(img, bx + 2 + i, 11, lcol(lv))

        # y = 12: tapered triangular front contour (width 6: dx=2..7)
        put(img, bx + 2, 12, leaf[0])
        put(img, bx + 7, 12, leaf[0])
        row12 = [4, 4, 3, 2]
        for i, lv in enumerate(row12):
            put(img, bx + 3 + i, 12, lcol(lv))

        # y = 13: tapered triangular tip (width 4: dx=3..6)
        put(img, bx + 3, 13, leaf[0])
        put(img, bx + 4, 13, lcol(3))
        put(img, bx + 5, 13, leaf[2])
        put(img, bx + 6, 13, leaf[0])

        # y = 14: sharp triangular front point outline (dx=4..5)
        put(img, bx + 4, 14, leaf[0])
        put(img, bx + 5, 14, leaf[0])

    # 3. Broad cream tie cinching across all three side-by-side parcels (y=4..7, wrapping outer flanks)
    for idx in range(3):
        bx = 2 + idx * 9
        t_bias = 1 if idx == 2 else 0
        for dx in range(1, 9):
            put(img, bx + dx, 4, cream[0])
            top_lv = 6 if (dx in (3, 4) and idx == 0) else (5 if dx < 6 else 4)
            bot_lv = 5 if (dx in (2, 3) and idx == 0) else (4 if dx < 5 else 3)
            put(img, bx + dx, 5, cream[max(1, top_lv - t_bias)])
            put(img, bx + dx, 6, cream[max(1, bot_lv - t_bias)])
            put(img, bx + dx, 7, cream[0])

    # Pinched valley dips where the cream tie cinches between parcels (x=11 and x=20)
    for vx in (11, 20):
        put(img, vx, 4, leaf[0])
        put(img, vx, 5, cream[0])
        put(img, vx, 6, cream[2])
        put(img, vx, 7, cream[1])
        put(img, vx, 8, cream[0])

    # Outer left and right wrapped ends of the broad cream tie
    for wy, c_out, c_in in [(5, 0, 4), (6, 4, 5), (7, 3, 3), (8, 0, 0)]:
        put(img, 1, wy, cream[0])
        put(img, 2, wy, cream[c_in] if wy in (5, 6, 7) else cream[0])
    put(img, 2, 4, cream[0])

    for wy, c_in in [(5, 3), (6, 2), (7, 1), (8, 0)]:
        put(img, 30, wy, cream[0])
        put(img, 29, wy, cream[c_in] if wy in (5, 6, 7) else cream[0])
    put(img, 29, 4, cream[0])

    # Flat woven tie knot / overlap detail centered on the middle parcel (x=14..17)
    put(img, 14, 5, cream[2])
    put(img, 14, 6, cream[1])
    put(img, 15, 4, cream[0])
    put(img, 16, 4, cream[0])
    put(img, 15, 5, cream[6])
    put(img, 16, 5, cream[5])
    put(img, 15, 6, cream[5])
    put(img, 16, 6, cream[4])
    put(img, 17, 5, cream[2])
    put(img, 17, 6, cream[1])
    put(img, 15, 7, cream[3])
    put(img, 16, 7, cream[2])
    put(img, 14, 7, cream[0])
    put(img, 17, 7, cream[0])
    put(img, 15, 8, cream[0])
    put(img, 16, 8, cream[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in palette")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Output directory required as sys.argv[1]")
    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sailcloth-deck-bath", (48, 32), build_sailcloth_deck_bath()),
        ("fa-copper-salvage-wheelbarrow", (48, 32), build_copper_salvage_wheelbarrow()),
        ("fa-banana-leaf-parcel", (32, 16), build_banana_leaf_parcel()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()