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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def in_ellipse(x, y, cx, cy, rx, ry):
    if rx <= 0 or ry <= 0:
        return False
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


def in_tilted_ellipse(x, y, cx, cy, ru, rv, angle_rad):
    if ru <= 0 or rv <= 0:
        return False
    dx = x - cx
    dy = y - cy
    ca = math.cos(angle_rad)
    sa = math.sin(angle_rad)
    u = dx * ca + dy * sa
    v = -dx * sa + dy * ca
    return (u / ru) ** 2 + (v / rv) ** 2 <= 1.0


def in_tapered_cylinder(x, y, cx, cy_top, cy_bot, rx_top, ry_top, rx_bot, ry_bot):
    if in_ellipse(x, y, cx, cy_top, rx_top, ry_top):
        return True
    if in_ellipse(x, y, cx, cy_bot, rx_bot, ry_bot):
        return True
    if cy_top <= y <= cy_bot:
        t = 0.0 if cy_bot == cy_top else (y - cy_top) / (cy_bot - cy_top)
        rx = rx_top + (rx_bot - rx_top) * t
        return abs(x - cx) <= rx
    return False


def is_mask_edge(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def draw_contact_shadow(img, cx, cy, rx, ry):
    w, h = img.size
    a0, a1 = PAL["asphalt"][0], PAL["asphalt"][1]
    for y in range(h):
        for x in range(w):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                put(img, x, y, a0 if d <= 0.68 else a1)


def draw_birch_scroll_lamp():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow
    draw_contact_shadow(img, 16.0, 28.3, 11.2, 2.5)

    # 2. Dark wooden foot with carved front bracket arch & upper socket collar
    dw = PAL["darkwood"]
    foot_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            lower = in_tapered_cylinder(x, y, 15.5, 25.0, 26.8, 10.3, 2.7, 10.6, 2.8)
            arch_cut = (y >= 28) and in_ellipse(x, y, 15.5, 29.4, 3.8, 1.7)
            collar = in_tapered_cylinder(x, y, 15.5, 23.2, 25.0, 8.9, 2.6, 9.2, 2.6)
            if (lower and not arch_cut) or collar:
                foot_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not foot_mask[y][x]:
                continue
            if is_mask_edge(foot_mask, x, y, w, h):
                put(img, x, y, dw[0])
            else:
                top_lip = not foot_mask[y - 1][x] or (y >= 2 and not foot_mask[y - 2][x] and y <= 25)
                if top_lip and x <= 14:
                    col = dw[5] if x <= 11 else dw[4]
                elif x <= 9:
                    col = dw[4]
                elif x <= 14:
                    col = dw[4] if y in (25, 26) else dw[3]
                elif x <= 19:
                    col = dw[2]
                else:
                    col = dw[1]
                put(img, x, y, col)

    # 3. Glowing amber glass cylinder (visible at 3/4 top plane and diagonal front opening)
    ora = PAL["orange"]
    yel = PAL["yellow"]
    crm = PAL["cream"]
    glass_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if in_tapered_cylinder(x, y, 15.5, 8.0, 23.2, 7.1, 3.4, 6.9, 2.3):
                glass_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not glass_mask[y][x]:
                continue
            in_top = in_ellipse(x, y, 15.5, 8.0, 7.1, 3.4)
            if is_mask_edge(glass_mask, x, y, w, h) and not in_top:
                put(img, x, y, ora[1])
                continue
            if in_top:
                d = math.hypot((x - 14.5) / 6.5, (y - 7.5) / 3.1)
                front_rim = not in_ellipse(x, y + 1, 15.5, 8.0, 7.1, 3.4) and y >= 8
                if front_rim and 10 <= x <= 19:
                    col = yel[5]
                elif d < 0.28:
                    col = crm[6]
                elif d < 0.52:
                    col = yel[5]
                elif d < 0.74:
                    col = yel[4]
                elif d < 0.92:
                    col = ora[4]
                else:
                    col = ora[3]
            else:
                dx = abs(x - 15.0) / 6.8
                dy = abs(y - 16.0) / 9.5
                g = dx * 0.72 + dy * 0.32
                if g < 0.20:
                    col = crm[6]
                elif g < 0.38:
                    col = yel[5]
                elif g < 0.58:
                    col = yel[4]
                elif g < 0.78:
                    col = ora[4]
                else:
                    col = ora[3]
            put(img, x, y, col)

    # Diagonal glass specular highlight inside the exposed front opening
    for y in range(12, 23):
        gx = int(round(12.6 + (y - 11) * 0.31))
        put(img, gx, y, crm[6])

    # 4. Broad sheet of white birch bark curled around the amber glass
    wht = PAL["white"]
    ced = PAL["cedar"]
    wd = PAL["wood"]

    def x_left_open(yv):
        return 11.2 + (yv - 10.0) * 0.33

    def x_right_open(yv):
        return 16.0 + (yv - 10.0) * 0.33

    bark_mask = [[False] * w for _ in range(h)]
    scroll_lip_mask = [[False] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            in_outer = in_tapered_cylinder(x, y, 15.5, 7.3, 22.8, 9.2, 4.3, 8.6, 2.5)
            in_glass_top = in_ellipse(x, y, 15.5, 8.1, 6.8, 3.2)
            if not in_outer:
                continue
            # Back collar wrapping around the glowing top
            if y <= 9 and not in_glass_top:
                if not (y >= 8 and 11.2 <= x <= 16.2):
                    bark_mask[y][x] = True
            # Front/side curled wings leaving diagonal front opening
            if y >= 8 and not in_glass_top:
                xl = x_left_open(y)
                xr = x_right_open(y)
                if x <= xl or x >= xr:
                    bark_mask[y][x] = True
                if xr <= x <= xr + 2.3 and y <= 24:
                    scroll_lip_mask[y][x] = True

    # Add tightly rolled scroll spiral nub at the top of the right curled flap
    for y in range(9, 13):
        for x in range(15, 20):
            if in_ellipse(x, y, 17.2, 10.5, 1.9, 1.3):
                bark_mask[y][x] = True
                scroll_lip_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not bark_mask[y][x]:
                continue
            edge = is_mask_edge(bark_mask, x, y, w, h)
            xl = x_left_open(y)
            xr = x_right_open(y)
            near_left_gap = (y >= 9) and (abs(x - xl) <= 1.05) and (x >= 9)
            near_right_gap = (y >= 9) and (abs(x - xr) <= 1.05) and (x <= 22)
            near_top_inner = (y <= 9) and in_ellipse(x, y + 1, 15.5, 8.1, 7.2, 3.5) and (7 <= x <= 23)

            if edge:
                if near_left_gap or near_right_gap:
                    put(img, x, y, ced[2])
                elif near_top_inner:
                    put(img, x, y, ced[3])
                else:
                    put(img, x, y, wht[0])
                continue

            # Warm tan inner-bark lining catching amber glow along the curled edges
            if (y >= 10 and abs(x - xl) <= 1.7 and x >= 10) or near_top_inner:
                put(img, x, y, ced[5] if x <= 16 else ced[4])
                continue

            if scroll_lip_mask[y][x]:
                # Rolled vertical scroll curl along the right side of the diagonal opening
                offset = x - xr
                if y <= 11 and in_ellipse(x, y, 17.2, 10.5, 1.4, 0.9):
                    put(img, x, y, ced[5])
                elif offset < 1.3:
                    put(img, x, y, crm[5])
                elif offset < 2.1:
                    put(img, x, y, wht[5])
                else:
                    put(img, x, y, wht[1])
                continue

            # Main white birch cylinder shading (top-left light)
            top_bevel = not bark_mask[y - 1][x]
            if top_bevel:
                col = wht[6] if x <= 16 else wht[4]
            elif x <= 7:
                col = wht[3]
            elif x <= 11:
                col = wht[6] if y <= 20 else wht[5]
            elif x <= 15:
                col = wht[5]
            elif x <= 19:
                col = wht[4]
            elif x <= 21:
                col = wht[3]
            elif x <= 23:
                col = wht[2]
            else:
                col = wht[1]
            put(img, x, y, col)

    # Characteristic horizontal birch bark lenticels (kept inside white bark interior)
    lenticels = [
        (8, 12, 2),
        (7, 16, 2),
        (9, 19, 3),
        (11, 22, 2),
        (10, 14, 1),
        (21, 13, 2),
        (22, 17, 2),
        (20, 20, 2),
        (22, 23, 2),
        (12, 4, 2),
        (18, 4, 2),
    ]
    for lx, ly, length in lenticels:
        for dx in range(length):
            px_x = lx + dx
            if 0 <= px_x < w and 0 <= ly < h and bark_mask[ly][px_x] and not is_mask_edge(bark_mask, px_x, ly, w, h):
                put(img, px_x, ly, wd[2] if dx == 0 else wht[1])

    # Crisp darkwood front socket lip tucking the very bottom of the scroll at y=25
    draw.point([(10, 25), (21, 25)], fill=dw[0])

    return img


def draw_hazel_shell_tea_caddy():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Contact shadow
    draw_contact_shadow(img, 15.5, 28.7, 11.4, 2.1)

    # 2. Flat wooden heel under the shell
    dw = PAL["darkwood"]
    heel_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if in_tapered_cylinder(x, y, 14.8, 25.8, 27.3, 9.6, 1.7, 9.9, 1.8):
                heel_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not heel_mask[y][x]:
                continue
            if is_mask_edge(heel_mask, x, y, w, h):
                put(img, x, y, dw[0])
            else:
                if x <= 10:
                    col = dw[5] if y <= 26 else dw[4]
                elif x <= 15:
                    col = dw[4] if y <= 26 else dw[3]
                elif x <= 20:
                    col = dw[2]
                else:
                    col = dw[1]
                put(img, x, y, col)

    # 3. Pointed hazelnut lid tipped back above the compartment
    cha = PAL["cha"]
    ced = PAL["cedar"]
    crm = PAL["cream"]
    wd = PAL["wood"]
    yel = PAL["yellow"]

    lid_mask = [[False] * w for _ in range(h)]
    tilt = 0.33  # ~19 degrees tilted back-right
    # Loft outer hazelnut cap from tilted rim (16.5, 8.3) to sharp hazelnut point (20.8, 1.5)
    steps = 36
    for i in range(steps + 1):
        t = i / steps
        cx = 16.5 + (20.6 - 16.5) * (t ** 1.05)
        cy = 8.3 + (1.7 - 8.3) * (t ** 0.95)
        scale = (math.cos(t * math.pi * 0.5)) ** 0.68
        ru = max(0.45, 7.1 * scale)
        rv = max(0.45, 3.1 * scale)
        for y in range(1, 14):
            for x in range(7, 27):
                if in_tilted_ellipse(x, y, cx, cy, ru, rv, tilt):
                    lid_mask[y][x] = True

    # Sharp pointed hazelnut apex / mucro beak at top-right of the lid
    lid_mask[1][21] = True
    lid_mask[2][20] = True
    lid_mask[2][21] = True
    lid_mask[3][21] = True

    for y in range(h):
        for x in range(w):
            if not lid_mask[y][x]:
                continue
            if is_mask_edge(lid_mask, x, y, w, h):
                put(img, x, y, cha[0])
                continue

            # Check if inside the tilted open underside face of the lid
            in_rim = in_tilted_ellipse(x, y, 16.4, 8.5, 6.4, 2.6, tilt)
            in_hollow = in_tilted_ellipse(x, y, 16.4, 8.6, 5.1, 1.8, tilt)
            if in_hollow:
                if y <= 7:
                    put(img, x, y, wd[2])
                elif x <= 16:
                    put(img, x, y, ced[2])
                else:
                    put(img, x, y, ced[3])
            elif in_rim:
                put(img, x, y, crm[5] if x <= 16 else ced[4])
            else:
                # Outer hazelnut shell dome with glossy top-left sheen and striations
                d_light = math.hypot((x - 14.0) / 4.2, (y - 3.6) / 2.2)
                stripe = ((x - y) % 3 == 0)
                if d_light < 0.48:
                    col = cha[7]
                elif d_light < 0.92:
                    col = cha[6] if not stripe else cha[5]
                elif x <= 18 and y <= 6:
                    col = cha[5] if not stripe else cha[4]
                elif x <= 21:
                    col = cha[4] if not stripe else cha[3]
                else:
                    col = cha[2]
                put(img, x, y, col)

    # Small brass hinge connecting lid and back-right bowl rim
    put(img, 19, 11, yel[1])
    put(img, 20, 11, yel[5])
    put(img, 21, 11, yel[3])
    put(img, 22, 11, yel[1])

    # 4. Carved hazelnut shell lower bowl
    bowl_mask = [[False] * w for _ in range(h)]
    for i in range(28):
        t = i / 27.0
        cy = 15.3 + (24.4 - 15.3) * t
        profile = math.cos(t * math.pi * 0.36)
        rx = 11.2 * (0.58 + 0.42 * profile)
        ry = 4.3 * (0.48 + 0.52 * profile)
        for y in range(10, 28):
            for x in range(2, 28):
                if in_ellipse(x, y, 14.5, cy, rx, ry):
                    bowl_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not bowl_mask[y][x]:
                continue
            if is_mask_edge(bowl_mask, x, y, w, h):
                put(img, x, y, cha[0])
                continue

            # 3/4 oval carved rim plane of the wide compartment
            in_outer_lip = in_ellipse(x, y, 14.5, 15.3, 10.5, 3.8)
            in_inner_well = in_ellipse(x, y, 14.5, 15.4, 8.9, 3.0)
            if in_outer_lip and not in_inner_well:
                if x <= 11:
                    col = crm[5]
                elif x <= 17:
                    col = ced[6]
                elif x <= 21:
                    col = ced[5]
                else:
                    col = ced[3]
                put(img, x, y, col)
            elif in_inner_well:
                put(img, x, y, wd[1])
            else:
                # Plump striated hazelnut shell front face + pale woody basal scar near heel
                if y >= 24 and 11 <= x <= 18:
                    col = ced[4] if (x + y) % 2 == 0 and x <= 15 else ced[3]
                else:
                    d_spec = math.hypot((x - 7.5) / 3.2, (y - 19.0) / 2.2)
                    grain = ((x + (y - 16) // 2) % 3 == 0)
                    if d_spec < 0.55:
                        col = cha[7]
                    elif d_spec < 1.05:
                        col = cha[6]
                    elif x <= 11:
                        col = cha[5] if not grain else cha[4]
                    elif x <= 16:
                        col = cha[4] if not grain else cha[3]
                    elif x <= 20:
                        col = cha[3] if not grain else cha[2]
                    else:
                        col = cha[2] if y <= 21 else cha[1]
                put(img, x, y, col)

    # Carved decorative groove just under the front shell lip
    for x in range(6, 23):
        ry_lip = int(round(15.3 + 3.8 * math.sqrt(max(0.0, 1.0 - ((x - 14.5) / 10.5) ** 2)))) + 1
        if 0 <= ry_lip < h and bowl_mask[ry_lip][x] and not is_mask_edge(bowl_mask, x, ry_lip, w, h):
            put(img, x, ry_lip, cha[2] if x <= 15 else cha[1])

    # 5. Wide compartment heaped generously with green tea leaves
    fol = PAL["foliage"]
    mos = PAL["moss"]
    tea_mask = [[False] * w for _ in range(h)]
    mound_blobs = [
        (14.5, 15.2, 8.9, 3.0),
        (14.3, 14.0, 7.8, 3.2),
        (14.0, 12.7, 5.8, 2.6),
        (11.2, 13.4, 3.2, 2.0),
        (17.5, 13.6, 3.2, 2.0),
        (13.5, 11.4, 3.0, 1.6),
        (15.8, 11.8, 2.6, 1.5),
    ]
    for y in range(9, 20):
        for x in range(5, 25):
            for bx, by, brx, bry in mound_blobs:
                if in_ellipse(x, y, bx, by, brx, bry):
                    tea_mask[y][x] = True
                    break

    for y in range(h):
        for x in range(w):
            if not tea_mask[y][x]:
                continue
            edge = is_mask_edge(tea_mask, x, y, w, h)
            if edge:
                # Crisp dark foliage outline along the exposed upper heap, soft tuck inside front rim
                put(img, x, y, fol[0] if y <= 14 else fol[1])
                continue

            d = math.hypot((x - 12.2) / 6.5, (y - 12.0) / 3.8)
            leaf_tex = (x * 5 + y * 3) % 7
            if d < 0.38:
                col = fol[6] if leaf_tex in (0, 2) else fol[5]
            elif d < 0.68:
                col = mos[4] if leaf_tex == 1 else (fol[5] if leaf_tex in (3, 5) else fol[4])
            elif d < 0.98:
                col = fol[4] if leaf_tex in (0, 4) else (mos[3] if leaf_tex == 2 else fol[3])
            else:
                col = fol[2] if leaf_tex != 0 else fol[1]
            put(img, x, y, col)

    # Curated curled loose-leaf highlights & dark leaf crevices for crisp 1x readability
    leaf_accents = [
        (12, 11, fol[6]), (13, 11, fol[6]), (14, 12, fol[1]),
        (10, 13, fol[6]), (11, 13, mos[4]), (11, 14, fol[1]),
        (15, 12, fol[5]), (16, 12, mos[4]), (16, 13, fol[1]),
        (8, 14, fol[5]),  (9, 15, mos[4]),  (13, 14, fol[6]),
        (14, 14, fol[5]), (15, 15, fol[1]), (18, 14, fol[5]),
        (19, 15, fol[2]), (12, 16, mos[4]), (17, 16, fol[4]),
    ]
    for lx, ly, lcol in leaf_accents:
        if tea_mask[ly][lx] and not is_mask_edge(tea_mask, lx, ly, w, h):
            put(img, lx, ly, lcol)

    return img


def draw_reed_bundle_cello_stand():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    wd = PAL["wood"]
    ced = PAL["cedar"]
    stw = PAL["straw"]
    yel = PAL["yellow"]
    mid = PAL["midori"]
    dw = PAL["darkwood"]
    crm = PAL["cream"]
    cw = PAL["coolwhite"]

    # 1. Soft opaque contact shadow
    draw_contact_shadow(img, 16.0, 44.2, 12.4, 2.5)

    # 2. Back half & dark 3/4 interior pocket of the broad wicker shoe
    shoe_back_mask = [[False] * w for _ in range(h)]
    for y in range(30, 46):
        for x in range(3, 29):
            upper = in_tapered_cylinder(x, y, 15.5, 35.2, 39.5, 11.2, 4.0, 11.6, 4.0)
            toe = in_ellipse(x, y, 15.5, 40.8, 11.8, 4.1)
            if upper or toe:
                shoe_back_mask[y][x] = True

    for y in range(30, 46):
        for x in range(3, 29):
            if not shoe_back_mask[y][x]:
                continue
            if is_mask_edge(shoe_back_mask, x, y, w, h):
                put(img, x, y, wd[0])
            elif in_ellipse(x, y, 15.5, 35.6, 9.5, 2.9):
                # Deep 3/4 basket cradle opening
                put(img, x, y, wd[1] if y <= 35 or x >= 17 else wd[2])
            else:
                # Back braided rim collar
                braid = (x + y) % 2 == 0
                if x <= 13:
                    col = stw[4] if braid else ced[5]
                elif x <= 19:
                    col = ced[5] if braid else ced[3]
                else:
                    col = ced[3] if braid else wd[3]
                put(img, x, y, col)

    # 3. Two fans of golden reeds (layered back-row and front-row in 3/4 perspective,
    #    keeping x=9..22 open at y=20..26 so the cello's narrow waist is completely exposed)
    def rasterize_reed_fan(stalks, mask, plume_mask):
        for p0, p1, p2 in stalks:
            for step in range(45):
                t = step / 44.0
                mt = 1.0 - t
                bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
                by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
                is_plume = t >= 0.60
                rx = 1.25 if is_plume else 0.75
                ry = 1.75 if is_plume else 0.85
                ix0, ix1 = int(math.floor(bx - rx - 1)), int(math.ceil(bx + rx + 1))
                iy0, iy1 = int(math.floor(by - ry - 1)), int(math.ceil(by + ry + 1))
                for py in range(max(0, iy0), min(h, iy1 + 1)):
                    for px in range(max(0, ix0), min(w, ix1 + 1)):
                        # Preserve clear open air around the cello's narrow C-bout waist
                        if 19 <= py <= 26 and 9 <= px <= 22:
                            continue
                        if in_ellipse(px, py, bx, by, rx, ry):
                            mask[py][px] = True
                            if is_plume:
                                plume_mask[py][px] = True

    left_back_stalks = [
        ((7.6, 35.0), (7.2, 22.0), (9.0, 8.2)),
        ((6.8, 35.0), (5.8, 21.0), (6.0, 7.4)),
        ((6.0, 35.0), (4.1, 21.0), (2.6, 9.2)),
    ]
    left_front_stalks = [
        ((7.2, 36.0), (6.8, 24.0), (7.2, 11.8)),
        ((6.3, 36.0), (4.8, 24.0), (3.8, 13.2)),
        ((5.4, 36.0), (3.4, 25.5), (1.8, 16.0)),
    ]
    right_back_stalks = [((31.0 - a[0], a[1]), (31.0 - b[0], b[1]), (31.0 - c[0], c[1])) for a, b, c in left_back_stalks]
    right_front_stalks = [((31.0 - a[0], a[1]), (31.0 - b[0], b[1]), (31.0 - c[0], c[1])) for a, b, c in left_front_stalks]

    back_reeds = [[False] * w for _ in range(h)]
    back_plumes = [[False] * w for _ in range(h)]
    front_reeds = [[False] * w for _ in range(h)]
    front_plumes = [[False] * w for _ in range(h)]

    rasterize_reed_fan(left_back_stalks + right_back_stalks, back_reeds, back_plumes)
    rasterize_reed_fan(left_front_stalks + right_front_stalks, front_reeds, front_plumes)

    # Render back reed layer
    for y in range(h):
        for x in range(w):
            if not back_reeds[y][x]:
                continue
            if is_mask_edge(back_reeds, x, y, w, h):
                put(img, x, y, yel[0])
            else:
                left_side = x < 16
                if back_plumes[y][x]:
                    col = yel[4] if (left_side and (x + y) % 2 == 0) else yel[3]
                else:
                    col = stw[3] if left_side else stw[2]
                put(img, x, y, col)

    # Render front reed layer (3/4 forward fan overlap)
    for y in range(h):
        for x in range(w):
            if not front_reeds[y][x]:
                continue
            if is_mask_edge(front_reeds, x, y, w, h):
                put(img, x, y, stw[0] if y >= 22 else yel[0])
            else:
                left_side = x < 16
                tex = (x + y) % 3
                if front_plumes[y][x]:
                    if left_side:
                        col = yel[5] if tex == 0 else (yel[4] if tex == 1 else stw[5])
                    else:
                        col = yel[4] if tex == 0 else (yel[3] if tex == 1 else stw[4])
                else:
                    col = yel[4] if left_side else stw[3]
                put(img, x, y, col)

    # Bound twine/wicker ties cinching each reed bundle above the wicker shoe (y=30..32)
    for ty in (30, 31, 32):
        # Left bundle tie (x=5..8)
        put(img, 4, ty, wd[0])
        put(img, 5, ty, wd[5] if ty == 31 else wd[4])
        put(img, 6, ty, wd[4] if ty == 31 else wd[3])
        put(img, 7, ty, wd[2])
        put(img, 8, ty, wd[0])
        # Right bundle tie (x=23..26)
        put(img, 23, ty, wd[0])
        put(img, 24, ty, wd[4] if ty == 31 else wd[3])
        put(img, 25, ty, wd[2])
        put(img, 26, ty, wd[1])
        put(img, 27, ty, wd[0])

    # 4. Pale green cello standing between the two reed fans
    # Soundboard row spans (x_left, x_right) + 3D right side-rib for 3/4 depth
    body_rows = {
        12: (12, 18, False),
        13: (10, 20, True),
        14: (9, 21, True),
        15: (9, 21, True),
        16: (9, 21, True),
        17: (9, 21, True),
        18: (10, 20, True),
        19: (10, 20, True),
        # Narrow C-bout waist (y=20..25): x=11..20 -> 2px clear gap on BOTH sides before reeds!
        20: (11, 18, True),
        21: (11, 18, True),
        22: (11, 18, True),
        23: (11, 18, True),
        24: (11, 18, True),
        25: (11, 18, True),
        # Lower bout flaring smoothly into a rounded base seated inside the wicker shoe
        26: (10, 20, True),
        27: (9, 21, True),
        28: (8, 22, True),
        29: (8, 22, True),
        30: (8, 22, True),
        31: (8, 22, True),
        32: (8, 22, True),
        33: (8, 22, True),
        34: (8, 22, True),
        35: (9, 21, True),
        36: (9, 21, True),
        37: (10, 20, False),
        38: (11, 19, False),
    }

    cello_mask = [[False] * w for _ in range(h)]
    rib_mask = [[False] * w for _ in range(h)]
    for y, (xl, xr, has_rib) in body_rows.items():
        for x in range(xl, xr + 1):
            cello_mask[y][x] = True
        if has_rib:
            cello_mask[y][xr + 1] = True
            rib_mask[y][xr + 1] = True
            if 28 <= y <= 35:
                cello_mask[y][xr + 2] = True
                rib_mask[y][xr + 2] = True

    for y in range(11, 40):
        for x in range(7, 26):
            if not cello_mask[y][x]:
                continue
            if is_mask_edge(cello_mask, x, y, w, h):
                put(img, x, y, mid[0])
                continue
            if rib_mask[y][x]:
                put(img, x, y, mid[2] if y <= 33 else mid[1])
                continue

            # 3/4 top-facing shoulder thickness highlights at upper bout & lower bout flare
            top_shoulder = (y in (13, 14) and not cello_mask[y - 1][x]) or (y in (26, 27, 28) and not cello_mask[y - 1][x])
            if top_shoulder:
                put(img, x, y, mid[7] if x <= 15 else mid[5])
                continue

            # Arched pale-green lacquered soundboard shading
            if x <= 11:
                col = mid[7] if (14 <= y <= 18 or 28 <= y <= 33) else mid[6]
            elif x <= 14:
                col = mid[7] if (y in (15, 16, 29, 30) and x <= 12) else mid[6]
            elif x <= 17:
                col = mid[5]
            elif x <= 19:
                col = mid[4]
            else:
                col = mid[3]
            put(img, x, y, col)

    # Internal seam line separating front soundboard right purfling from 3D side rib
    for y, (xl, xr, has_rib) in body_rows.items():
        if has_rib and 14 <= y <= 35:
            put(img, xr, y, mid[3] if y <= 25 else mid[2])

    # Cello scroll (3/4 curled head at y=1..4), pegbox (y=4..7), tuning pegs, and neck
    scroll_pixels = [
        (14, 1, mid[0]), (15, 1, mid[0]), (16, 1, mid[0]),
        (13, 2, mid[0]), (14, 2, mid[7]), (15, 2, mid[6]), (16, 2, mid[5]), (17, 2, mid[0]),
        (13, 3, mid[0]), (14, 3, mid[6]), (15, 3, mid[3]), (16, 3, mid[7]), (17, 3, mid[0]),
        (14, 4, mid[0]), (15, 4, dw[1]),  (16, 4, mid[4]), (17, 4, mid[0]),
        (14, 5, mid[0]), (15, 5, dw[0]),  (16, 5, mid[3]), (17, 5, mid[0]),
        (14, 6, mid[0]), (15, 6, dw[1]),  (16, 6, mid[3]), (17, 6, mid[0]),
        (14, 7, mid[0]), (15, 7, dw[2]),  (16, 7, mid[3]), (17, 7, mid[0]),
    ]
    for sx, sy, scol in scroll_pixels:
        put(img, sx, sy, scol)

    # 4 tuning pegs flanking the pegbox
    for py in (4, 6):
        put(img, 12, py, dw[0])
        put(img, 13, py, dw[4])
        put(img, 18, py, dw[2])
        put(img, 19, py, dw[0])

    # Ebony fingerboard (y=8..22)
    for y in range(8, 23):
        put(img, 14, y, dw[0])
        put(img, 15, y, dw[3] if y % 2 == 0 else dw[2])
        put(img, 16, y, dw[0])

    # Classic F-holes framing the exposed narrow waist (y=23..27)
    for fy in range(23, 28):
        put(img, 13, fy, mid[0] if fy in (24, 25, 26) else mid[1])
        put(img, 17, fy, mid[0] if fy in (24, 25, 26) else mid[1])
    put(img, 12, 27, mid[1])
    put(img, 18, 27, mid[1])

    # Fine silver strings running down fingerboard to bridge and tailpiece
    for y in range(9, 30):
        if y % 2 == 1:
            put(img, 15, y, cw[5])

    # Standing carved maple bridge in 3/4 view (y=26..27) + subtle cast shadow (y=28)
    put(img, 14, 26, crm[6])
    put(img, 15, 26, crm[6])
    put(img, 16, 26, crm[4])
    put(img, 14, 27, crm[4])
    put(img, 15, 27, crm[5])
    put(img, 16, 27, crm[3])
    put(img, 14, 28, mid[3])
    put(img, 15, 28, mid[3])
    put(img, 16, 28, mid[3])

    # Darkwood tailpiece (y=30..36)
    for y in range(30, 37):
        put(img, 14, y, dw[0] if y >= 33 else dw[3])
        put(img, 15, y, dw[2] if y <= 32 else dw[1])
        put(img, 16, y, dw[0])

    # 5. Front braided wicker lip & woven shoe apron cradling the cello's rounded base
    shoe_front_mask = [[False] * w for _ in range(h)]
    for y in range(35, 46):
        for x in range(3, 29):
            in_body = in_tapered_cylinder(x, y, 15.5, 36.0, 39.8, 11.4, 3.8, 11.7, 3.9) or in_ellipse(x, y, 15.5, 40.9, 11.8, 4.1)
            in_pocket_cutout = in_ellipse(x, y, 15.5, 35.1, 9.6, 2.8)
            if in_body and not in_pocket_cutout and y >= 36:
                shoe_front_mask[y][x] = True

    for y in range(35, 46):
        for x in range(3, 29):
            if not shoe_front_mask[y][x]:
                continue
            if is_mask_edge(shoe_front_mask, x, y, w, h):
                # Darker cedar/wood top-inner rim against the cello base, wood[0] outer contour
                top_inner = (y <= 39) and (8 <= x <= 23) and not shoe_front_mask[y - 1][x]
                put(img, x, y, wd[1] if top_inner else wd[0])
                continue

            # Braided upper front rim vs checkerboard woven wicker wall
            on_front_braid = not shoe_front_mask[y - 1][x] or (y <= 39 and not shoe_front_mask[y - 2][x])
            if on_front_braid:
                twist = (x + y) % 2 == 0
                if x <= 13:
                    col = stw[5] if twist else ced[6]
                elif x <= 19:
                    col = ced[6] if twist else ced[4]
                else:
                    col = ced[4] if twist else ced[2]
            else:
                # Crisp 2x1 woven wicker basketry pattern shaded top-left to bottom-right
                row_shift = (y % 2) * 2
                over_splint = ((x + row_shift) % 4) in (0, 1, 2)
                if x <= 11:
                    col = ced[6] if over_splint else ced[4]
                elif x <= 16:
                    col = ced[5] if over_splint else ced[3]
                elif x <= 21:
                    col = ced[4] if over_splint else wd[3]
                else:
                    col = ced[3] if over_splint else wd[2]
                if y >= 43:
                    col = wd[3] if (over_splint and x <= 15) else (wd[2] if x <= 20 else wd[1])
            put(img, x, y, col)

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in palette")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-birch-scroll-lamp", (32, 32), draw_birch_scroll_lamp()),
        ("fa-hazel-shell-tea-caddy", (32, 32), draw_hazel_shell_tea_caddy()),
        ("fa-reed-bundle-cello-stand", (32, 48), draw_reed_bundle_cello_stand()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()