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


def set_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def make_mask(w=32, h=32):
    return [[False] * w for _ in range(h)]


def is_edge_4(mask, x, y, w=32, h=32):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def smin(a, b, k):
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k * 0.25


def cubic_bezier(p0, p1, p2, p3, t):
    u = 1.0 - t
    x = (u ** 3) * p0[0] + 3 * (u ** 2) * t * p1[0] + 3 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0]
    y = (u ** 3) * p0[1] + 3 * (u ** 2) * t * p1[1] + 3 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1]
    return (x, y)


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count < 150:
        raise ValueError(f"{sprite_id}: sprite appears too sparse ({opaque_count} px)")


def draw_lotus_seed_lantern():
    """
    fa-temple-lotus-seed-lantern (32x32):
    A broad stone lantern tilts its flat seedpod top toward the viewer,
    showing three amber-lit holes above a short green stem and round foot.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = random.Random(101)

    stone = PAL["stone"]
    midori = PAL["midori"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the round foot (shifted slightly bottom-right)
    for y in range(25, 31):
        for x in range(6, 26):
            d = ((x - 16.2) / 9.2) ** 2 + ((y - 27.8) / 2.5) ** 2
            if d <= 0.65:
                set_px(img, x, y, asphalt[0])
            elif d <= 1.0:
                set_px(img, x, y, asphalt[1])

    # 2. Round stone foot (y=23..29, x=8..23)
    foot_mask = make_mask()
    foot_top_mask = make_mask()
    for y in range(22, 30):
        for x in range(7, 25):
            u = abs(x - 15.5) / 7.6
            if u <= 1.0:
                d_top = ((x - 15.5) / 7.6) ** 2 + ((y - 25.0) / 2.4) ** 2
                y_front_bot = 25.0 + 2.4 * math.sqrt(max(0.0, 1.0 - u * u)) + 2.1 * ((1.0 - u * u) ** 0.35)
                if d_top <= 1.0:
                    foot_mask[y][x] = True
                    foot_top_mask[y][x] = True
                elif 25.0 <= y <= y_front_bot:
                    foot_mask[y][x] = True

    for y in range(22, 30):
        for x in range(7, 25):
            if not foot_mask[y][x]:
                continue
            if is_edge_4(foot_mask, x, y):
                set_px(img, x, y, stone[0])
                continue
            if foot_top_mask[y][x]:
                # Cast shadow under green stem
                d_stem_sh = ((x - 15.8) / 4.8) ** 2 + ((y - 24.8) / 1.7) ** 2
                if d_stem_sh <= 1.0:
                    set_px(img, x, y, stone[1] if x > 15 else stone[2])
                else:
                    nx = (x - 15.5) / 7.6
                    ny = (y - 25.0) / 2.4
                    lit = -0.65 * nx - 0.55 * ny
                    if lit > 0.35:
                        col = stone[5]
                    elif lit > 0.0:
                        col = stone[4]
                    elif lit > -0.35:
                        col = stone[3]
                    else:
                        col = stone[2]
                    # Bright front-left bevel lip
                    if y >= 26 and x <= 15:
                        col = stone[5]
                    set_px(img, x, y, col)
            else:
                # Carved petal lobes along front edge of round foot
                nx = (x - 15.5) / 7.6
                groove = (x in (11, 14, 17, 20))
                if groove:
                    col = stone[1] if nx > 0 else stone[2]
                else:
                    if nx < -0.45:
                        col = stone[5]
                    elif nx < -0.05:
                        col = stone[4]
                    elif nx < 0.35:
                        col = stone[3]
                    elif nx < 0.7:
                        col = stone[2]
                    else:
                        col = stone[1]
                set_px(img, x, y, col)

    # 3. Short green stem (x=11..20, y=19..25)
    stem_mask = make_mask()
    for y in range(19, 26):
        for x in range(10, 22):
            hw = 3.7 + (0.6 if y >= 24 else 0.0) + (0.4 if y <= 20 else 0.0)
            u = abs(x - 15.5) / hw
            if u <= 1.0:
                y_bot = 24.4 + 1.15 * math.sqrt(max(0.0, 1.0 - u * u))
                if y <= y_bot:
                    stem_mask[y][x] = True

    for y in range(19, 26):
        for x in range(10, 22):
            if not stem_mask[y][x]:
                continue
            if is_edge_4(stem_mask, x, y):
                set_px(img, x, y, midori[0])
                continue
            nx = (x - 15.5) / 4.0
            if y <= 21:
                # Overhang shadow beneath seedpod head
                col = midori[1] if nx > -0.2 else midori[2]
            elif y == 23:
                # Carved stem ring nodule
                if nx < -0.35:
                    col = midori[6]
                elif nx < 0.15:
                    col = midori[5]
                elif nx < 0.55:
                    col = midori[3]
                else:
                    col = midori[2]
            else:
                if nx < -0.4:
                    col = midori[5]
                elif nx < 0.0:
                    col = midori[4]
                elif nx < 0.4:
                    col = midori[3]
                else:
                    col = midori[2]
            set_px(img, x, y, col)

    # 4. Broad stone lantern seedpod head (tilted flat seedpod top + ribbed pod cup)
    cx_top, cy_top = 15.5, 9.2
    rx_top, ry_top = 12.2, 5.5
    pod_mask = make_mask()
    top_mask = make_mask()

    for y in range(3, 23):
        for x in range(2, 30):
            d_top = ((x - cx_top) / rx_top) ** 2 + ((y - cy_top) / ry_top) ** 2
            u = abs(x - cx_top) / rx_top
            if d_top <= 1.0:
                pod_mask[y][x] = True
                top_mask[y][x] = True
            elif u <= 1.0 and y >= cy_top:
                y_pod_bot = cy_top + 12.1 * ((1.0 - u * u) ** 0.58)
                if y <= y_pod_bot:
                    pod_mask[y][x] = True

    for y in range(3, 23):
        for x in range(2, 30):
            if not pod_mask[y][x]:
                continue
            if is_edge_4(pod_mask, x, y):
                set_px(img, x, y, stone[0])
                continue

            if top_mask[y][x]:
                d_top = ((x - cx_top) / rx_top) ** 2 + ((y - cy_top) / ry_top) ** 2
                nx = (x - cx_top) / rx_top
                ny = (y - cy_top) / ry_top
                if d_top > 0.74:
                    # Raised outer bevel rim of tilted seedpod top
                    lit = -0.6 * nx - 0.5 * ny
                    if lit > 0.35:
                        col = stone[6]
                    elif lit > -0.05:
                        col = stone[5]
                    elif lit > -0.45:
                        col = stone[4]
                    else:
                        col = stone[3]
                else:
                    # Flat recessed seedpod receptacle surface
                    d_shift = ((x - (cx_top + 0.5)) / (rx_top * 0.85)) ** 2 + ((y - (cy_top + 0.6)) / (ry_top * 0.85)) ** 2
                    if d_shift > 0.96 and (nx < 0.3 or ny < 0.1):
                        # Inner step shadow along top-left rim overhang
                        col = stone[2]
                    else:
                        lit = -0.45 * nx - 0.45 * ny + (0.08 if rng.random() < 0.25 else 0.0)
                        if lit > 0.22:
                            col = stone[5]
                        elif lit > -0.18:
                            col = stone[4]
                        else:
                            col = stone[3]
                set_px(img, x, y, col)
            else:
                # Sculpted lotus-pod front bowl with radial ribs
                u = abs(x - cx_top) / rx_top
                y_rim_front = cy_top + ry_top * math.sqrt(max(0.0, 1.0 - u * u))
                y_pod_bot = cy_top + 12.1 * ((1.0 - u * u) ** 0.58)
                nx = (x - cx_top) / rx_top
                v_depth = (y - y_rim_front) / max(1.0, (y_pod_bot - y_rim_front))

                ang = math.atan2(y - 7.5, x - cx_top)
                rib = math.cos(ang * 12.0)

                if y - y_rim_front < 1.15:
                    # Sharp under-rim crease separating top face from curved pod bowl
                    col = stone[2] if nx < 0.25 else stone[1]
                else:
                    lit = -0.68 * nx - 0.38 * v_depth + 0.18 * rib
                    if lit > 0.42:
                        col = stone[6]
                    elif lit > 0.16:
                        col = stone[5]
                    elif lit > -0.12:
                        col = stone[4]
                    elif lit > -0.38:
                        col = stone[3]
                    elif lit > -0.62:
                        col = stone[2]
                    else:
                        col = stone[1]
                set_px(img, x, y, col)

    # 5. Three amber-lit holes on the tilted seedpod top
    holes = [
        (10.5, 7.6, 2.45, 1.68),
        (20.5, 7.6, 2.45, 1.68),
        (15.5, 11.4, 2.55, 1.72),
    ]
    for hcx, hcy, hrx, hry in holes:
        for y in range(int(hcy - 3), int(hcy + 4)):
            for x in range(int(hcx - 4), int(hcx + 5)):
                d = ((x - hcx) / hrx) ** 2 + ((y - hcy) / hry) ** 2
                if d <= 1.0:
                    # Inside amber-lit hole: dark upper socket wall + bright glowing core
                    rel_y = (y - hcy) / hry
                    d_glow = ((x - (hcx + 0.15)) / (hrx * 0.72)) ** 2 + ((y - (hcy + 0.32)) / (hry * 0.72)) ** 2
                    if rel_y < -0.42:
                        col = orange[0] if x < hcx else orange[1]
                    elif d_glow <= 0.28:
                        col = yellow[5]
                    elif d_glow <= 0.68:
                        col = yellow[4]
                    elif d_glow <= 1.05:
                        col = orange[4]
                    else:
                        col = orange[3] if rel_y > 0 else orange[2]
                    set_px(img, x, y, col)
                elif d <= 1.52 and top_mask[y][x] and not is_edge_4(pod_mask, x, y):
                    # Subtle warm bounce light on the stone lip around each glowing hole
                    if y >= hcy:
                        set_px(img, x, y, cream[4])
                    else:
                        set_px(img, x, y, stone[5])

    # Subtle carved detail dots on top face between holes
    draw.point([(15, 7), (16, 7)], fill=stone[5])
    draw.point([(15, 8)], fill=stone[3])

    return img


def pear_sdf(x, z):
    d1 = math.hypot(x - 9.6, z) - 7.5
    d2 = math.hypot(x - 16.8, z) - 5.0
    d3 = math.hypot(x - 22.2, z) - 3.2
    return smin(smin(d1, d2, 3.6), d3, 3.2)


def foot_sdf(x, z):
    d1 = math.hypot(x - 10.6, z) - 6.1
    d2 = math.hypot(x - 19.2, z) - 3.3
    return smin(d1, d2, 3.5)


def draw_stone_pear_font():
    """
    fa-temple-stone-pear-font (32x32):
    A pear-shaped green stone basin lies lengthwise on a low foot,
    with blue water in its cut upper face and a thick stem at the narrow end.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(202)

    midori = PAL["midori"]
    moss = PAL["moss"]
    blue = PAL["blue"]
    glass = PAL["glass"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow beneath the low foot
    for y in range(23, 31):
        for x in range(4, 26):
            z = (y - 26.3) / 0.46
            d = foot_sdf(x - 0.6, z)
            if d <= -0.2:
                set_px(img, x, y, asphalt[0])
            elif d <= 1.2:
                set_px(img, x, y, asphalt[1])

    # 2. Low stone foot under the lengthwise pear basin (y=21..28, x=4..23)
    foot_mask = make_mask()
    y_foot_top = 24.0
    fs_foot = 0.46

    foot_zmax = [0.0] * 32
    for x in range(32):
        zm = 0.0
        for step in range(160):
            zt = step * 0.05
            if foot_sdf(x, zt) <= 0.0:
                zm = zt
        foot_zmax[x] = zm

    for y in range(20, 30):
        for x in range(3, 25):
            zm = foot_zmax[x]
            if zm <= 0.05:
                continue
            z = (y - y_foot_top) / fs_foot
            if foot_sdf(x, z) <= 0.0:
                foot_mask[y][x] = True
            else:
                y_front = y_foot_top + fs_foot * zm
                drop = 2.4 * ((zm / 6.1) ** 0.65)
                if y_foot_top <= y <= y_front + drop:
                    foot_mask[y][x] = True

    for y in range(20, 30):
        for x in range(3, 25):
            if not foot_mask[y][x]:
                continue
            if is_edge_4(foot_mask, x, y):
                set_px(img, x, y, midori[0])
                continue
            nx = (x - 13.0) / 9.5
            if y <= 24:
                col = midori[1]
            else:
                if nx < -0.35:
                    col = midori[3]
                elif nx < 0.25:
                    col = midori[2]
                else:
                    col = midori[1]
            set_px(img, x, y, col)

    # 3. Thick stem at the narrow right end (x=23..30, y=8..17)
    # Sample stem curve from narrow end (24.0, 13.4) curving slightly up-right to (29.2, 10.6)
    stem_pts = []
    p0, p1, p2, p3 = (23.6, 13.6), (26.2, 13.2), (27.8, 11.8), (29.1, 10.6)
    for i in range(81):
        t = i / 80.0
        pt = cubic_bezier(p0, p1, p2, p3, t)
        rad = 2.25 - 0.35 * t
        stem_pts.append((pt[0], pt[1], rad, t))

    stem_mask = make_mask()
    stem_info = {}
    for y in range(7, 19):
        for x in range(22, 32):
            best_n = 999.0
            best_data = None
            for sx, sy, rad, t in stem_pts:
                d = math.hypot(x - sx, y - sy) / rad
                if d < best_n:
                    best_n = d
                    best_data = (sx, sy, rad, t)
            # 3/4 cut end-cap oval at tip (29.1, 10.6)
            d_cap = math.sqrt(((x - 29.2) / 1.35) ** 2 + ((y - 10.7) / 1.95) ** 2)
            if best_n <= 1.0 or d_cap <= 1.0:
                stem_mask[y][x] = True
                stem_info[(x, y)] = (best_n, best_data, d_cap)

    for y in range(7, 19):
        for x in range(22, 32):
            if not stem_mask[y][x]:
                continue
            if is_edge_4(stem_mask, x, y):
                set_px(img, x, y, moss[0])
                continue
            best_n, (sx, sy, rad, t), d_cap = stem_info[(x, y)]
            if d_cap <= 0.85 and x >= 28:
                # 3/4 stem tip face
                col = moss[4] if y <= 10.7 else moss[3]
            else:
                dy = (y - sy) / rad
                if dy < -0.32:
                    col = moss[5] if x < 28 else moss[4]
                elif dy < 0.15:
                    col = moss[3]
                elif dy < 0.55:
                    col = moss[2]
                else:
                    col = moss[1]
            set_px(img, x, y, col)

    # 4. Pear-shaped green stone basin body + cut upper face (x=2..26, y=6..26)
    y_top_center = 12.0
    fs = 0.56
    pear_zmax = [0.0] * 32
    for x in range(32):
        zm = 0.0
        for step in range(180):
            zt = step * 0.05
            if pear_sdf(x, zt) <= 0.0:
                zm = zt
        pear_zmax[x] = zm

    pear_mask = make_mask()
    pear_top_mask = make_mask()

    for y in range(5, 27):
        for x in range(1, 27):
            zm = pear_zmax[x]
            if zm <= 0.05:
                continue
            z = (y - y_top_center) / fs
            if pear_sdf(x, z) <= 0.0:
                pear_mask[y][x] = True
                pear_top_mask[y][x] = True
            else:
                y_rim_front = y_top_center + fs * zm
                drop = 8.7 * ((zm / 7.5) ** 0.80)
                if y_top_center <= y <= y_rim_front + drop:
                    pear_mask[y][x] = True

    for y in range(5, 27):
        for x in range(1, 27):
            if not pear_mask[y][x]:
                continue
            if is_edge_4(pear_mask, x, y):
                # Dark green-stone outline (also separates narrow nose cleanly from thick stem)
                set_px(img, x, y, midori[0])
                continue

            if pear_top_mask[y][x]:
                z = (y - y_top_center) / fs
                d_pear = pear_sdf(x, z)
                if d_pear > -1.95:
                    # Cut upper stone rim around the basin
                    nx = (x - 13.0) / 11.5
                    nz = z / 7.5
                    lit = -0.55 * nx - 0.50 * nz
                    if lit > 0.35:
                        col = midori[7] if (x <= 8 and y <= 10) else midori[6]
                    elif lit > 0.0:
                        col = midori[5]
                    elif lit > -0.35:
                        col = midori[4]
                    else:
                        col = midori[3]
                    # Bright front-left bevel highlight
                    if z > 0 and x < 14 and d_pear > -0.9:
                        col = midori[5]
                    set_px(img, x, y, col)
                else:
                    # Inside the recessed pear-shaped water cavity
                    z_water = (y - (y_top_center + 1.15)) / fs
                    d_water = pear_sdf(x, z_water)
                    if d_pear > -2.55 and y < y_top_center:
                        # 1px inner stone lip crease along northern back edge
                        set_px(img, x, y, midori[2] if x < 13 else midori[1])
                    elif d_water > -1.95:
                        # Wet shaded inner stone wall above water level
                        set_px(img, x, y, midori[1] if x > 14 else midori[2])
                    else:
                        # Blue water filling the pear-shaped hollow
                        d_edge = abs(d_water - (-1.95))
                        if d_edge < 0.75 and (y < y_top_center + 1.2 or x < 7):
                            col = blue[1]
                        elif d_edge < 1.35 and y < y_top_center + 1.6:
                            col = blue[2]
                        else:
                            # Gentle concentric water depth + surface ripples
                            nx_w = (x - 11.5) / 8.0
                            ny_w = (y - 12.6) / 3.0
                            ripple = math.sin(x * 0.85 + y * 1.3)
                            if (x in (8, 9, 10) and y == 11) or (x in (14, 15) and y == 13):
                                col = glass[6]
                            elif (x in (7, 11, 12) and y == 11) or (x in (13, 16, 19) and y == 12):
                                col = blue[5]
                            elif ripple > 0.35 and ny_w > -0.2:
                                col = blue[4]
                            elif nx_w + ny_w > 0.45:
                                col = blue[4]
                            else:
                                col = blue[3]
                        set_px(img, x, y, col)
            else:
                # Curved front belly of green stone pear basin
                zm = pear_zmax[x]
                y_rim_front = y_top_center + fs * zm
                drop = max(1.0, 8.7 * ((zm / 7.5) ** 0.80))
                v = (y - y_rim_front) / drop
                nx = (x - 12.5) / 11.5

                # Subtle stone carving grain & top-left lighting
                tex = 0.07 if rng.random() < 0.22 else (-0.06 if rng.random() < 0.18 else 0.0)
                if y - y_rim_front < 1.05:
                    col = midori[3] if nx < 0.1 else midori[2]
                else:
                    lit = -0.62 * nx - 0.52 * (v - 0.25) + tex
                    if lit > 0.42:
                        col = midori[6]
                    elif lit > 0.16:
                        col = midori[5]
                    elif lit > -0.10:
                        col = midori[4]
                    elif lit > -0.36:
                        col = midori[3]
                    elif lit > -0.62:
                        col = midori[2]
                    else:
                        col = midori[1]
                set_px(img, x, y, col)

    return img


def draw_twin_handled_chalice():
    """
    fa-temple-twin-handled-chalice (32x32):
    A floor-standing silver chalice has a wide gold-lined mouth,
    two high loop handles and a short flared foot beneath its blue bowl.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    blue = PAL["blue"]
    glass = PAL["glass"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the flared silver foot
    for y in range(25, 31):
        for x in range(6, 26):
            d = ((x - 16.0) / 8.6) ** 2 + ((y - 28.0) / 2.3) ** 2
            if d <= 0.62:
                set_px(img, x, y, asphalt[0])
            elif d <= 1.0:
                set_px(img, x, y, asphalt[1])

    # 2. Short flared silver foot (y=21..29, x=8..23)
    foot_mask = make_mask()
    for y in range(21, 30):
        for x in range(7, 25):
            # Base ellipse at y=26.4, rx=7.4, ry=2.4
            d_base = ((x - 15.5) / 7.4) ** 2 + ((y - 26.4) / 2.4) ** 2
            if d_base <= 1.0:
                foot_mask[y][x] = True
            elif 21 <= y <= 27:
                # Flared trumpet profile from stem waist (hw=3.1 at y=22) out to base (hw=7.4 at y=26.4)
                t = max(0.0, min(1.0, (y - 21.8) / 4.6))
                hw = 3.1 + 4.3 * (t ** 1.45)
                if abs(x - 15.5) <= hw:
                    foot_mask[y][x] = True

    for y in range(21, 30):
        for x in range(7, 25):
            if not foot_mask[y][x]:
                continue
            if is_edge_4(foot_mask, x, y):
                set_px(img, x, y, steel[0])
                continue
            t = max(0.0, min(1.0, (y - 21.8) / 4.6))
            hw = max(3.0, 3.1 + 4.3 * (t ** 1.45))
            nx = (x - 15.5) / hw
            if y <= 22:
                # Shadow directly under blue bowl collar
                col = steel[2] if nx < 0 else steel[1]
            elif y == 23 and abs(x - 15.5) <= 3.6:
                # Raised silver knop ring
                col = coolwhite[5] if nx < -0.25 else (steel[5] if nx < 0.25 else steel[3])
            else:
                # Anisotropic metallic sheen across flared cone
                if -0.58 <= nx <= -0.22:
                    col = coolwhite[5] if y < 27 else steel[6]
                elif nx < -0.58:
                    col = steel[5]
                elif nx < 0.12:
                    col = steel[5] if y >= 26 else steel[4]
                elif nx < 0.45:
                    col = steel[3]
                elif nx < 0.72:
                    col = steel[1]
                else:
                    # Slight rim bounce light on far right
                    col = steel[2]
            set_px(img, x, y, col)

    # 3. Two high silver loop handles (drawn with explicit outer outline + continuous metallic core)
    # Left handle rises from upper rim (7.4, 7.6) up to y=2..3, sweeps out to x=2..3, and curls into bowl (8.3, 17.0)
    handle_samples = []
    for side in (-1.0, 1.0):
        # Segment A: upper rim attachment -> high loop peak -> outer vertical apex
        a0 = (15.5 + side * 7.8, 7.8)
        a1 = (15.5 + side * 6.5, 1.4)
        a2 = (15.5 + side * 12.6, 1.6)
        a3 = (15.5 + side * 12.8, 8.2)
        for i in range(80):
            t = i / 79.0
            pt = cubic_bezier(a0, a1, a2, a3, t)
            handle_samples.append((pt[0], pt[1], side))
        # Segment B: outer vertical apex -> sweeping lower loop -> lower bowl attachment
        b0 = a3
        b1 = (15.5 + side * 13.0, 13.6)
        b2 = (15.5 + side * 10.6, 17.2)
        b3 = (15.5 + side * 7.6, 16.8)
        for i in range(80):
            t = i / 79.0
            pt = cubic_bezier(b0, b1, b2, b3, t)
            handle_samples.append((pt[0], pt[1], side))

    r_h_outer = 1.48
    r_h_inner = 0.84
    for y in range(1, 21):
        for x in range(0, 32):
            best_d = 999.0
            best_pt = None
            for hx, hy, side in handle_samples:
                d = math.hypot(x - hx, y - hy)
                if d < best_d:
                    best_d = d
                    best_pt = (hx, hy, side)
            if best_d <= r_h_inner:
                hx, hy, side = best_pt
                # Top-left metallic specular along the high silver arches
                dx = x - hx
                dy = y - hy
                lit = -0.65 * dx - 0.65 * dy + (-0.25 if y <= 5 else 0.0)
                if y <= 4 and dx <= 0.3:
                    col = coolwhite[5]
                elif lit > 0.25:
                    col = steel[6]
                elif lit > -0.15:
                    col = steel[5]
                elif lit > -0.45:
                    col = steel[4]
                else:
                    col = steel[3]
                set_px(img, x, y, col)
            elif best_d <= r_h_outer:
                set_px(img, x, y, steel[0])

    # 4. Blue bowl + wide gold-lined silver-rimmed mouth (x=6..25, y=5..22)
    cx_m, cy_m = 15.5, 9.0
    rx_m, ry_m = 8.9, 4.1

    chalice_body_mask = make_mask()
    mouth_mask = make_mask()

    for y in range(4, 23):
        for x in range(5, 27):
            d_m = ((x - cx_m) / rx_m) ** 2 + ((y - cy_m) / ry_m) ** 2
            u = abs(x - cx_m) / rx_m
            if d_m <= 1.0:
                chalice_body_mask[y][x] = True
                mouth_mask[y][x] = True
            elif u <= 1.0 and y >= cy_m:
                y_bowl_bot = cy_m + 12.8 * ((1.0 - u * u) ** 0.56)
                if y <= y_bowl_bot:
                    chalice_body_mask[y][x] = True

    for y in range(4, 23):
        for x in range(5, 27):
            if not chalice_body_mask[y][x]:
                continue

            u = abs(x - cx_m) / rx_m
            y_mouth_front = cy_m + ry_m * math.sqrt(max(0.0, 1.0 - min(1.0, u * u)))
            y_bowl_bot = cy_m + 12.8 * ((1.0 - min(1.0, u * u)) ** 0.56)

            if is_edge_4(chalice_body_mask, x, y):
                # Material-matched outline: steel[0] on silver mouth rim & base calyx, blue[0] on blue bowl
                if mouth_mask[y][x] or y <= y_mouth_front + 0.9 or (y >= 20 and abs(x - cx_m) <= 4.5):
                    set_px(img, x, y, steel[0])
                else:
                    set_px(img, x, y, blue[0])
                continue

            if mouth_mask[y][x]:
                # Silver outer mouth lip + wide concave gold-lined interior
                d_gold = ((x - cx_m) / (rx_m - 1.25)) ** 2 + ((y - (cy_m + 0.1)) / (ry_m - 0.85)) ** 2
                nx = (x - cx_m) / rx_m
                ny = (y - cy_m) / ry_m
                if d_gold > 1.0:
                    # Silver outer rim framing the gold lining
                    lit = -0.6 * nx - 0.4 * ny
                    if lit > 0.25:
                        col = coolwhite[5]
                    elif lit > -0.15:
                        col = steel[6]
                    elif lit > -0.45:
                        col = steel[5]
                    else:
                        col = steel[3]
                    set_px(img, x, y, col)
                else:
                    # Gold-lined concave cup mouth: left inner wall in shadow, right/back wall catches top-left light
                    if d_gold > 0.76 and (nx < 0.05 and ny < 0.35):
                        col = yellow[0] if nx < -0.45 else yellow[1]
                    else:
                        concave_lit = 0.72 * nx - 0.28 * ny
                        if concave_lit > 0.42:
                            col = yellow[5]
                        elif concave_lit > 0.12:
                            col = yellow[4]
                        elif concave_lit > -0.18:
                            col = yellow[3] if ny < 0.35 else orange[4]
                        elif concave_lit > -0.46:
                            col = yellow[2] if ny < 0.45 else orange[3]
                        else:
                            col = yellow[1]
                    set_px(img, x, y, col)
            else:
                # Front of bowl beneath the wide mouth
                nx = (x - cx_m) / rx_m
                if y <= y_mouth_front + 1.05:
                    # Exterior silver rim collar band
                    if nx < -0.35:
                        col = steel[6]
                    elif nx < 0.15:
                        col = steel[5]
                    elif nx < 0.55:
                        col = steel[4]
                    else:
                        col = steel[2]
                    set_px(img, x, y, col)
                elif y >= y_bowl_bot - 1.45 and abs(x - cx_m) <= 4.6:
                    # Silver calyx cradling the bottom of the blue bowl
                    if nx < -0.18:
                        col = steel[5]
                    elif nx < 0.2:
                        col = steel[4]
                    else:
                        col = steel[2]
                    set_px(img, x, y, col)
                else:
                    # Glossy blue bowl with top-left specular & spherical shading
                    v = (y - (y_mouth_front + 1.0)) / max(1.0, y_bowl_bot - (y_mouth_front + 1.0))
                    if y <= y_mouth_front + 1.95:
                        # Subtle shadow directly beneath overhanging silver lip
                        col = blue[1] if nx > -0.1 else blue[2]
                    else:
                        d_spec = ((x - 11.2) / 2.2) ** 2 + ((y - 14.8) / 1.6) ** 2
                        if d_spec <= 0.38:
                            col = glass[6]
                        elif d_spec <= 1.05:
                            col = blue[5]
                        else:
                            lit = -0.68 * nx - 0.48 * (v - 0.25)
                            if lit > 0.25:
                                col = blue[4]
                            elif lit > -0.08:
                                col = blue[3]
                            elif lit > -0.42:
                                col = blue[2]
                            else:
                                col = blue[1]
                    set_px(img, x, y, col)

    # Crisp silver handle-bracket rivets where handles join the bowl & rim
    for bx, by, bcol in [
        (7, 8, steel[5]), (7, 17, steel[5]),
        (24, 8, steel[3]), (24, 17, steel[3]),
    ]:
        set_px(img, bx, by, bcol)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-temple-lotus-seed-lantern": draw_lotus_seed_lantern(),
        "fa-temple-stone-pear-font": draw_stone_pear_font(),
        "fa-temple-twin-handled-chalice": draw_twin_handled_chalice(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()