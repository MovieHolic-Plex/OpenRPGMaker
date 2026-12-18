import math
import os
import random
import sys
from PIL import Image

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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
CLEAR = (0, 0, 0, 0)


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def get_a(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))[3]
    return 0


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def cubic_bezier(p0, p1, p2, p3, t):
    u = 1.0 - t
    return (
        u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0],
        u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1],
        u * u * u * p0[2] + 3 * u * u * t * p1[2] + 3 * u * t * t * p2[2] + t * t * t * p3[2],
    )


def draw_snow_mound(img, cx, cy, rx, ry):
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.78:
                    col = cw[0] if (dx + dy > 0.15) else cw[2]
                else:
                    light = -0.55 * dx - 0.85 * dy
                    if light > 0.42:
                        col = wh[6]
                    elif light > 0.12:
                        col = cw[5]
                    elif light > -0.18:
                        col = cw[4]
                    elif light > -0.45:
                        col = cw[3]
                    else:
                        col = cw[2]
                put(img, x, y, col)


def build_ice_festival_tuba():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), CLEAR)
    gl = PAL["glass"]
    wd = PAL["wood"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tl = PAL["tile"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow beneath cradle and snow
    fill_ellipse(img, 15.5, 44.3, 12.2, 2.2, tl[1])
    fill_ellipse(img, 15.5, 44.0, 9.8, 1.5, tl[0])

    # 2. Rear wooden cradle frame & packed back snow (3/4 depth)
    fill_rect(img, 6, 30, 8, 35, wd[0])
    fill_rect(img, 7, 30, 8, 31, wd[5])
    fill_rect(img, 7, 32, 8, 34, wd[3])

    fill_rect(img, 23, 30, 25, 35, wd[0])
    fill_rect(img, 23, 30, 24, 31, wd[4])
    fill_rect(img, 23, 32, 24, 34, wd[2])

    # Rear cross-slat
    fill_rect(img, 8, 31, 23, 34, wd[0])
    fill_rect(img, 9, 31, 22, 32, wd[4])
    fill_rect(img, 9, 33, 22, 33, wd[2])

    # Side cradle rails connecting back posts to front posts
    for i in range(4):
        fill_rect(img, 5 + (i // 2), 32 + i, 8, 33 + i, wd[0])
        put(img, 6, 32 + i, wd[5])
        put(img, 7, 32 + i, wd[4])
        fill_rect(img, 23, 32 + i, 26 - (i // 2), 33 + i, wd[0])
        put(img, 24, 32 + i, wd[4])
        put(img, 25, 32 + i, wd[2])

    # Snow bed inside back of cradle
    draw_snow_mound(img, 15.5, 34.5, 8.2, 3.0)

    # 3. Dark opening cavity between the tuba bends (recessed rear bore/shadow)
    for y in range(14, 33):
        for x in range(11, 23):
            dx = (x - 16.8) / 5.2
            dy = (y - 23.0) / 8.5
            if dx * dx + dy * dy <= 1.0:
                if dx * dx + dy * dy < 0.55:
                    put(img, x, y, ink[0])
                else:
                    put(img, x, y, gl[0])

    # Subtle dark rear valve-slide tubes glimpsed at left edge of the dark opening
    for y in range(19, 29):
        put(img, 14, y, gl[1])
        if y in (21, 24, 27):
            put(img, 15, y, gl[2])
            put(img, 16, y, gl[1])

    # 4. Continuous thick looping translucent blue ice tube
    samples = []
    # Left trunk from bell throat down to bottom bend
    for i in range(30):
        t = i / 29.0
        samples.append((9.6, 17.5 + t * 11.0, 3.3 - 0.1 * t))
    # Bottom thick U-bend resting inside the cradle
    for i in range(45):
        t = i / 44.0
        samples.append(
            cubic_bezier((9.6, 28.5, 3.2), (9.6, 36.6, 3.15), (24.6, 36.6, 3.0), (24.6, 28.0, 2.9), t)
        )
    # Right ascending tube
    for i in range(30):
        t = i / 29.0
        samples.append((24.6, 28.0 - t * 9.5, 2.9 - 0.15 * t))
    # Top-right arch looping over the dark opening into the inner upper bend
    for i in range(45):
        t = i / 44.0
        samples.append(
            cubic_bezier((24.6, 18.5, 2.75), (24.6, 10.6, 2.65), (13.2, 10.6, 2.55), (12.4, 17.5, 2.45), t)
        )

    tube_mask = {}
    for y in range(9, 39):
        for x in range(4, 29):
            best_u = 999.0
            best_nx = 0.0
            best_ny = 0.0
            for sx, sy, sr in samples:
                dx = x - sx
                dy = y - sy
                d = math.hypot(dx, dy)
                u = d / sr
                if u < best_u:
                    best_u = u
                    if d > 1e-5:
                        best_nx = dx / sr
                        best_ny = dy / sr
                    else:
                        best_nx, best_ny = 0.0, 0.0
            if best_u <= 1.0:
                tube_mask[(x, y)] = (best_u, best_nx, best_ny)

    # Flared bell cone merging seamlessly from top bell rim (y=6) to left trunk (y=18)
    bell_mask = {}
    for y in range(6, 19):
        t = (18.0 - y) / 12.0
        cx = 9.6 + 1.9 * (t ** 1.45)
        rx = 3.3 + 4.3 * (t ** 2.05)
        for x in range(3, 21):
            nx = (x - cx) / rx
            if abs(nx) <= 1.0:
                ny = -0.25 * t
                u = abs(nx)
                bell_mask[(x, y)] = (u, nx, ny)

    combined = dict(tube_mask)
    for k, v in bell_mask.items():
        if k not in combined or v[0] < combined[k][0]:
            combined[k] = v

    # Shade ice body with translucent refraction & subsurface bounce highlight
    for (x, y), (u, nx, ny) in combined.items():
        is_border = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in combined:
                is_border = True
                break
        light = -0.62 * nx - 0.78 * ny
        if is_border:
            col = gl[1] if (light > 0.25 and y < 34) else gl[0]
        else:
            if light > 0.52 and u < 0.72:
                col = wh[6] if (light > 0.68 and (x + y) % 3 == 0) else gl[6]
            elif light > 0.22:
                col = gl[5]
            elif light > -0.12:
                col = gl[4]
            elif u > 0.74 and light < -0.22:
                # Subsurface translucent rim glow inside shadow edge
                col = gl[4]
            elif light > -0.45:
                col = gl[3]
            else:
                col = gl[2]
            # Faint cradle tint refracting through bottom bend
            if 32 <= y <= 35 and 12 <= x <= 21 and col in (gl[2], gl[3]):
                col = tl[2]
        put(img, x, y, col)

    # Mouthpiece & leadpipe jutting from right side
    fill_rect(img, 26, 18, 28, 20, gl[0])
    put(img, 27, 18, gl[5])
    put(img, 28, 18, gl[6])
    put(img, 27, 19, gl[3])
    put(img, 29, 17, gl[0])
    put(img, 29, 18, wh[6])
    put(img, 29, 19, gl[2])

    # 5. Wide upward 3/4 bell mouth (top plane clearly open at y=2..10, x=4..19)
    bcx, bcy, brx, bry = 11.5, 6.0, 7.7, 3.9
    for y in range(1, 12):
        for x in range(3, 21):
            dx = (x - bcx) / brx
            dy = (y - bcy) / bry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.76:
                    # Outer outline of bell rim
                    col = gl[1] if (dx + dy < -0.3) else gl[0]
                elif d2 > 0.50:
                    # Thick glistening icy bell lip
                    if dx + dy < -0.45:
                        col = wh[6]
                    elif dx + dy < 0.15:
                        col = gl[6]
                    else:
                        col = gl[5]
                else:
                    # Deep recessed bell throat opening (dark left-bottom bore, lit far inner wall)
                    tdx = (x - (bcx - 0.7)) / (brx * 0.68)
                    tdy = (y - (bcy + 0.4)) / (bry * 0.68)
                    td = tdx * tdx + tdy * tdy
                    if td < 0.28:
                        col = ink[0]
                    elif td < 0.58:
                        col = gl[0]
                    elif dx > 0.15:
                        col = gl[3] if dy > 0 else gl[2]
                    else:
                        col = gl[1]
                put(img, x, y, col)

    # Crisp specular ice glints along main bends
    for gx, gy in ((8, 15), (8, 16), (8, 22), (8, 23), (19, 12), (20, 12), (23, 19), (23, 20)):
        put(img, gx, gy, wh[6])

    # 6. Packed snow nestling the lower tuba bend + front wooden cradle
    draw_snow_mound(img, 11.5, 36.5, 4.2, 2.3)
    draw_snow_mound(img, 19.5, 36.8, 4.2, 2.2)
    draw_snow_mound(img, 15.5, 37.2, 4.5, 2.0)

    # Front wooden cradle cross-plank with U-curved saddle notch
    for x in range(7, 25):
        notch = 1 if 11 <= x <= 20 else 0
        top_y = 38 + notch
        bot_y = 43
        for y in range(top_y, bot_y + 1):
            if y == top_y or y == bot_y:
                put(img, x, y, wd[0])
            elif y == top_y + 1:
                put(img, x, y, wd[6] if x < 16 else wd[5])
            elif y == top_y + 2:
                put(img, x, y, wd[4] if (x % 4 != 0) else wd[5])
            else:
                put(img, x, y, wd[3] if x < 18 else wd[2])

    # Front-left wooden corner post (x: 4..7, y: 34..44) with 3/4 top face
    fill_rect(img, 4, 34, 7, 44, wd[0])
    fill_rect(img, 5, 34, 6, 35, wd[6])
    put(img, 5, 35, wd[5])
    for y in range(36, 44):
        put(img, 5, y, wd[5] if y < 41 else wd[4])
        put(img, 6, y, wd[3] if y < 41 else wd[2])

    # Front-right wooden corner post (x: 24..27, y: 34..44) with 3/4 top face
    fill_rect(img, 24, 34, 27, 44, wd[0])
    fill_rect(img, 25, 34, 26, 35, wd[5])
    for y in range(36, 44):
        put(img, 25, y, wd[4] if y < 41 else wd[3])
        put(img, 26, y, wd[2] if y < 41 else wd[1])

    # Spillover snow puffs clinging to the cradle rim and around the feet
    draw_snow_mound(img, 11.0, 38.2, 2.6, 1.5)
    draw_snow_mound(img, 20.5, 38.5, 2.3, 1.4)
    draw_snow_mound(img, 6.0, 44.0, 2.8, 1.5)
    draw_snow_mound(img, 25.2, 44.2, 2.6, 1.4)

    return img


def build_snowbound_apple_press():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), CLEAR)
    rd = PAL["red"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    st = PAL["steel"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tl = PAL["tile"]
    sr = PAL["straw"]
    gr = PAL["green"]

    # 1. Wide ground contact shadow under the snowdrift
    fill_ellipse(img, 24.0, 28.8, 20.5, 2.1, tl[1])
    fill_ellipse(img, 24.0, 28.5, 16.0, 1.5, cw[0])

    # 2. Rear snowdrifts banking up around left and right sides of the press
    draw_snow_mound(img, 10.5, 22.0, 8.2, 5.2)
    draw_snow_mound(img, 37.5, 22.5, 8.0, 4.8)
    draw_snow_mound(img, 24.0, 24.0, 14.0, 4.5)

    # 3. Red wooden/iron upright frame posts (x: 12..15 and 32..35)
    for px0, is_left in ((12, True), (32, False)):
        fill_rect(img, px0, 7, px0 + 3, 23, rd[0])
        for y in range(8, 23):
            put(img, px0 + 1, y, rd[4] if is_left else rd[3])
            put(img, px0 + 2, y, rd[2] if is_left else rd[1])

    # 4. Round slatted basket (x: 16..31, y: 11..22)
    # Cylindrical front wall made of vertical cedar slats with dark 1px gaps
    fill_rect(img, 16, 13, 31, 22, wd[0])
    slat_cols = {
        17: cd[4],
        18: wd[0],
        19: cd[6],
        20: cd[5],
        21: wd[0],
        22: cd[5],
        23: cd[4],
        24: wd[0],
        25: cd[4],
        26: cd[3],
        27: wd[0],
        28: cd[3],
        29: cd[2],
        30: cd[1],
    }
    for y in range(13, 23):
        for x in range(17, 31):
            col = slat_cols[x]
            if y >= 21 and col != wd[0]:
                # Darken slightly near catch-basin shadow
                idx = max(1, cd.index(col) - 1)
                col = cd[idx]
            put(img, x, y, col)

    # Curved steel hoops binding the round slatted basket
    for base_y in (15, 19):
        for x in range(16, 32):
            dip = 1 if 19 <= x <= 28 else 0
            hy = base_y + dip
            if x in (16, 31):
                put(img, x, hy, st[0])
            elif x < 21:
                put(img, x, hy, st[5])
            elif x < 26:
                put(img, x, hy, st[4])
            elif x < 29:
                put(img, x, hy, st[2])
            else:
                put(img, x, hy, st[1])
            put(img, x, hy + 1, st[0] if x in (16, 31) else wd[0])

    # 3/4 Top elliptical opening of the round slatted basket (y: 11..14)
    for y in range(11, 16):
        for x in range(16, 32):
            dx = (x - 23.5) / 7.8
            dy = (y - 13.0) / 2.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.72:
                    # Top ends of wooden staves around rim
                    if y <= 12:
                        col = cd[0]
                    elif (x % 3 == 0):
                        col = cd[0]
                    else:
                        col = cd[6] if x < 24 else cd[4]
                else:
                    # Inner wooden pressing plate & crushed apple mash
                    if d2 > 0.45:
                        col = sr[4] if (x + y) % 2 == 0 else rd[3]
                    else:
                        col = wd[4] if x < 24 else wd[3]
                put(img, x, y, col)
    # Outline back edge of basket opening
    for x in range(18, 30):
        if get_a(img, x, 11) == 0:
            put(img, x, 11, cd[0])

    # 5. Red top crossbeam / bridge (x: 11..36, y: 6..10) with clear 3/4 top plane
    fill_rect(img, 11, 6, 36, 10, rd[0])
    # 3/4 Top plane of crossbeam (y: 7..8)
    for x in range(12, 36):
        put(img, x, 7, rd[5] if x < 24 else rd[4])
        put(img, x, 8, rd[4] if x < 26 else rd[3])
    # Front face of crossbeam (y: 9)
    for x in range(12, 36):
        put(img, x, 9, rd[3] if x < 25 else rd[2])
    # Frame bolt heads on front face
    put(img, 13, 9, st[5])
    put(img, 34, 9, st[4])
    # Little cap of snow perched on top-left corner of red crossbeam
    put(img, 12, 6, cw[0])
    put(img, 13, 6, wh[6])
    put(img, 14, 6, cw[5])
    put(img, 12, 7, wh[6])
    put(img, 13, 7, cw[5])
    put(img, 14, 7, cw[3])

    # 6. Central threaded steel screw & 3/4 crossed screw handle (y: 1..13)
    # Lower screw shaft below crossbeam pressing into basket
    for y in range(10, 14):
        put(img, 22, y, st[0])
        put(img, 23, y, st[5] if y % 2 == 0 else st[3])
        put(img, 24, y, st[3] if y % 2 == 0 else st[1])
        put(img, 25, y, st[0])
    # Thrust collar on basket press plate
    fill_rect(img, 21, 13, 26, 14, st[0])
    put(img, 22, 13, st[5])
    put(img, 23, 13, st[6])
    put(img, 24, 13, st[4])
    put(img, 25, 13, st[2])

    # Threaded collar nut on top of red crossbeam
    fill_rect(img, 21, 6, 26, 8, st[0])
    fill_rect(img, 22, 6, 25, 7, st[4])
    put(img, 22, 6, st[6])
    put(img, 25, 7, st[2])

    # Upper screw shaft rising to crossed handle
    for y in range(3, 6):
        put(img, 22, y, st[0])
        put(img, 23, y, st[6] if y % 2 == 1 else st[4])
        put(img, 24, y, st[4] if y % 2 == 1 else st[2])
        put(img, 25, y, st[0])

    # 4-arm crossed screw handle in 3/4 perspective (X shape from x=15..32, y=1..6)
    arm_pixels = set()
    for step in range(-8, 9):
        ax = int(round(23.5 + step))
        ay1 = int(round(3.5 + step * 0.30))
        ay2 = int(round(3.5 - step * 0.30))
        arm_pixels.add((ax, ay1))
        arm_pixels.add((ax, ay2))

    # Outline all crossed handle arms first with steel[0]
    for ax, ay in list(arm_pixels):
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            put(img, ax + ox, ay + oy, st[0])

    # Fill metallic highlight along crossed handle arms
    for ax, ay in sorted(arm_pixels):
        put(img, ax, ay, st[6] if ax < 24 else st[4])
        if get_a(img, ax, ay + 1) == 255 and (ax, ay + 1) not in arm_pixels:
            put(img, ax, ay + 1, st[1] if ax > 24 else st[2])

    # Rounded end-knobs on all 4 tips of the crossed handle + central hub cap
    for kx, ky in ((15, 1), (32, 1), (15, 6), (32, 6)):
        fill_rect(img, kx - 1, ky - 1, kx + 1, ky + 1, st[0])
        put(img, kx - 1, ky, st[5])
        put(img, kx, ky - 1, st[6])
        put(img, kx, ky, st[5])
        put(img, kx + 1, ky, st[3])
        put(img, kx, ky + 1, st[1])

    fill_rect(img, 22, 2, 25, 4, st[0])
    put(img, 23, 2, st[6])
    put(img, 24, 2, st[5])
    put(img, 23, 3, st[5])
    put(img, 24, 3, st[3])

    # 7. Exposed red front catch-pan lip jutting out in front of the basket (x: 13..34, y: 21..25)
    for y in range(20, 26):
        for x in range(13, 35):
            dx = (x - 23.5) / 10.8
            dy = (y - 22.4) / 2.9
            d2 = dx * dx + dy * dy
            if d2 <= 1.0 and y >= 21:
                if d2 > 0.80 or y == 25:
                    col = rd[0]
                elif y == 21:
                    # Dark recessed juice trough behind front lip
                    col = rd[1] if abs(dx) < 0.7 else rd[3]
                elif y == 22:
                    # Bright 3/4 top edge of exposed red front lip
                    col = rd[5] if x < 23 else (rd[4] if x < 29 else rd[3])
                elif y == 23:
                    col = rd[4] if x < 22 else (rd[3] if x < 29 else rd[2])
                else:
                    col = rd[2] if x < 25 else rd[1]
                put(img, x, y, col)

    # 8. Foreground snowbanks half-burying the lower frame, sides, and under the front lip
    draw_snow_mound(img, 8.5, 25.5, 7.2, 4.2)
    draw_snow_mound(img, 14.5, 26.8, 5.8, 3.2)
    draw_snow_mound(img, 24.0, 27.4, 7.5, 2.5)
    draw_snow_mound(img, 33.5, 26.6, 6.0, 3.3)
    draw_snow_mound(img, 39.5, 25.8, 6.8, 4.0)

    # Small wisp of snow on left end of front lip for depth
    put(img, 15, 22, cw[5])
    put(img, 16, 22, wh[6])
    put(img, 16, 23, cw[3])

    # 9. One glossy red apple sitting prominently on the exposed front lip (x: 18..23, y: 18..23)
    # Subtle contact shadow of apple on lip
    put(img, 19, 23, rd[0])
    put(img, 22, 23, rd[0])
    # Apple silhouette & dark material outline (separates cleanly from golden slats behind & lip below)
    apple_shape = [
        (19, 19), (20, 19), (22, 19), (23, 19),
        (18, 20), (19, 20), (20, 20), (21, 20), (22, 20), (23, 20),
        (18, 21), (19, 21), (20, 21), (21, 21), (22, 21), (23, 21),
        (18, 22), (19, 22), (20, 22), (21, 22), (22, 22), (23, 22),
        (19, 23), (20, 23), (21, 23), (22, 23),
    ]
    apple_set = set(apple_shape)
    for ax, ay in apple_shape:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (ax + ox, ay + oy) not in apple_set:
                put(img, ax + ox, ay + oy, rd[0])

    for ax, ay in apple_shape:
        if (ax, ay) == (19, 20):
            col = wh[6]
        elif ax <= 20 and ay <= 21:
            col = rd[5] if ay == 19 else rd[4]
        elif ax <= 21 and ay <= 22:
            col = rd[3]
        else:
            col = rd[2] if ay < 23 else rd[1]
        put(img, ax, ay, col)

    # Apple stem & tiny green leaf at top
    put(img, 21, 18, wd[0])
    put(img, 21, 19, wd[2])
    put(img, 22, 17, gr[1])
    put(img, 23, 17, gr[1])
    put(img, 22, 18, gr[4])
    put(img, 23, 18, gr[3])
    put(img, 24, 18, gr[1])

    return img


def build_frost_fair_rosette():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), CLEAR)
    bl = PAL["blue"]
    nv = PAL["navy"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    cr = PAL["cream"]
    wd = PAL["wood"]
    sn = PAL["stone"]
    tl = PAL["tile"]

    # 1. Soft opaque contact shadow & snow bed at bottom (y: 23..30, x: 2..29)
    fill_ellipse(img, 15.5, 29.0, 13.0, 2.0, tl[1])
    draw_snow_mound(img, 15.5, 26.5, 13.2, 3.6)
    draw_snow_mound(img, 7.5, 27.2, 5.5, 2.5)
    draw_snow_mound(img, 23.5, 27.2, 5.5, 2.5)

    # 2. Split birch block stand (x: 6..25, y: 19..27)
    # Contact shadow of birch block on snow
    fill_rect(img, 7, 27, 24, 28, cw[1])

    # Curved white birch bark front face (y: 22..27, x: 6..25)
    for y in range(21, 28):
        for x in range(6, 26):
            if x in (6, 25) or y == 27:
                put(img, x, y, sn[0])
            else:
                if x < 11:
                    col = wh[5]
                elif x < 17:
                    col = wh[6] if y < 25 else wh[5]
                elif x < 21:
                    col = wh[4]
                elif x < 23:
                    col = wh[3]
                else:
                    col = wh[2]
                put(img, x, y, col)

    # Characteristic dark horizontal birch bark lenticels across exposed bark
    for lx, ly in ((13, 23), (14, 23), (15, 23), (17, 25), (18, 25), (13, 26), (14, 26), (7, 24), (23, 24), (24, 24)):
        put(img, lx, ly, wd[0] if (lx + ly) % 2 == 0 else sn[1])

    # 3/4 Split pale-wood top plane of the birch block (y: 19..22, x: 6..25)
    for y in range(19, 23):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.8
            dy = (y - 20.6) / 2.0
            if dx * dx + dy * dy <= 1.0:
                if dx * dx + dy * dy > 0.78:
                    col = wd[0] if y <= 20 else sn[1]
                elif y == 20 and 8 <= x <= 23:
                    # Deep lengthwise split cleft holding the rosette upright
                    col = wd[0] if 10 <= x <= 21 else wd[2]
                elif y < 20:
                    col = cr[5] if x < 17 else cr[4]
                else:
                    col = cr[6] if x < 16 else (cr[4] if x < 21 else cr[3])
                put(img, x, y, col)
    # Visible vertical V-split notch cracking slightly down center front of the birch block
    put(img, 15, 22, wd[0])
    put(img, 16, 22, wd[2])
    put(img, 15, 23, wd[1])

    # 3. Two broad notched blue ribbon tails draping over left/right of block & touching snow
    # Left ribbon tail (flaring from x=9..13 at y=17 out to x=4..11 at y=28..29)
    for y in range(17, 30):
        t = (y - 17) / 12.0
        lx = int(round(9.0 - 5.0 * t))
        rx = int(round(13.5 - 2.2 * t))
        mid = 0.5 * (lx + rx)
        for x in range(lx, rx + 1):
            # Inverted V-notch cut out at bottom touching snow
            notch_depth = 3 - int(round(abs(x - (mid - 0.2)) * 1.15))
            if y >= 29 - max(0, notch_depth):
                continue
            is_edge = (x == lx or x == rx)
            next_notch = 3 - int(round(abs(x - (mid - 0.2)) * 1.15))
            is_bot_tip = (y + 1 >= 29 - max(0, next_notch))
            if is_edge or is_bot_tip:
                col = bl[0]
            elif y <= 19:
                col = nv[1]
            elif 21 <= y <= 24:
                col = bl[5] if x < mid else bl[4]
            elif y <= 26:
                col = bl[4] if x < mid else bl[3]
            else:
                col = bl[3]
            put(img, x, y, col)
    # Contact shadow where left notched ribbon tips touch the snow
    put(img, 4, 29, cw[0])
    put(img, 5, 29, cw[1])
    put(img, 10, 29, cw[0])
    put(img, 11, 29, cw[1])

    # Right ribbon tail (flaring from x=18..22 at y=17 out to x=20..27 at y=28..29)
    for y in range(17, 30):
        t = (y - 17) / 12.0
        lx = int(round(17.5 + 2.2 * t))
        rx = int(round(22.0 + 5.0 * t))
        mid = 0.5 * (lx + rx)
        for x in range(lx, rx + 1):
            notch_depth = 3 - int(round(abs(x - (mid + 0.2)) * 1.15))
            if y >= 29 - max(0, notch_depth):
                continue
            is_edge = (x == lx or x == rx)
            next_notch = 3 - int(round(abs(x - (mid + 0.2)) * 1.15))
            is_bot_tip = (y + 1 >= 29 - max(0, next_notch))
            if is_edge or is_bot_tip:
                col = bl[0]
            elif y <= 19:
                col = nv[1]
            elif 21 <= y <= 24:
                col = bl[4] if x < mid else bl[3]
            elif y <= 26:
                col = bl[3] if x < mid else bl[2]
            else:
                col = bl[2]
            put(img, x, y, col)
    # Contact shadow where right notched ribbon tips touch the snow
    put(img, 20, 29, cw[1])
    put(img, 21, 29, cw[0])
    put(img, 26, 29, cw[1])
    put(img, 27, 29, cw[0])

    # 4. Large pleated blue paper rosette (cx=15.5, cy=10.5, spanning x: 5..26, y: 1..20)
    rcx, rcy = 15.5, 10.5
    num_pleats = 14

    def rosette_radius(ang):
        # Triangle-wave zig-zag outer perimeter matching radial paper folds
        phase = (ang + math.pi) / (2.0 * math.pi) * num_pleats
        frac = phase - math.floor(phase)
        tri = 1.0 - abs(2.0 * frac - 1.0)
        return 0.86 + 0.14 * tri, frac

    # 3/4 Back depth thickness shifted (+1, +1) on bottom/right so paper folds show 3D volume
    for y in range(1, 22):
        for x in range(4, 28):
            dx = (x - (rcx + 0.8)) / 10.4
            dy = (y - (rcy + 1.0)) / 9.4
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            rmax, _ = rosette_radius(ang)
            if r <= rmax:
                put(img, x, y, bl[0] if r > rmax - 0.11 else nv[1])

    # Front pleated rosette face
    rosette_px = set()
    pleat_info = {}
    for y in range(1, 21):
        for x in range(4, 27):
            dx = (x - rcx) / 10.4
            dy = (y - rcy) / 9.3
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            rmax, frac = rosette_radius(ang)
            if r <= rmax:
                rosette_px.add((x, y))
                pleat_info[(x, y)] = (dx, dy, r, rmax, frac)

    for (x, y), (dx, dy, r, rmax, frac) in pleat_info.items():
        is_border = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in rosette_px:
                is_border = True
                break
        light = -0.65 * dx - 0.75 * dy
        if is_border:
            col = bl[1] if light > 0.45 else bl[0]
        else:
            # Each pleat has an upward/lit paper facet (frac < 0.5) and a folded shadow facet (frac >= 0.5)
            lit_facet = frac < 0.5
            if light > 0.30:
                col = bl[5] if lit_facet else bl[3]
            elif light > -0.15:
                col = bl[4] if lit_facet else bl[2]
            else:
                col = bl[3] if lit_facet else bl[1]
            # Crisp top-left folded paper highlight edge
            if r > rmax - 0.14 and light > 0.35 and lit_facet:
                col = bl[5]
        put(img, x, y, col)

    # 5. Raised 3/4 white central disk (cx=15.5, cy=10.5, rx=4.4, ry=4.0)
    # Recessed crease ring where pleats meet central disk
    fill_ellipse(img, rcx + 0.4, rcy + 0.5, 4.7, 4.3, bl[0])
    # Raised disk 3/4 side bevel & white face
    for y in range(6, 16):
        for x in range(10, 21):
            dx = (x - rcx) / 4.3
            dy = (y - rcy) / 3.9
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.74:
                    col = cw[0] if (dx + dy < 0.1) else wh[1]
                elif dx + dy > 0.55:
                    # 3/4 lower-right disk thickness bevel
                    col = wh[3]
                elif dx + dy < -0.35:
                    col = wh[6]
                elif 0.24 < d2 < 0.44 and (dx + dy > 0.0):
                    # Subtle embossed inner medallion ring
                    col = wh[4]
                else:
                    col = wh[5]
                put(img, x, y, col)

    return img


def validate_sprite(sprite_id, img, expected_size):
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
                        f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in the locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    random.seed(2026)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ice-festival-tuba", (32, 48), build_ice_festival_tuba()),
        ("fa-snowbound-apple-press", (48, 32), build_snowbound_apple_press()),
        ("fa-frost-fair-rosette", (32, 32), build_frost_fair_rosette()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()