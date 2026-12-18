import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put_px(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at pixel {idx}")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def make_lidded_stein_seat():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    wood = RAMPS["wood"]
    cedar = RAMPS["cedar"]
    steel = RAMPS["steel"]
    kuro = RAMPS["kuro"]
    ink = RAMPS["ink"]
    asphalt = RAMPS["asphalt"]

    cx = 13.0

    # 1. Soft opaque contact shadow under tankard and handle
    for y in range(25, 31):
        for x in range(3, 29):
            d_main = ((x - 13.8) / 10.6) ** 2 + ((y - 27.6) / 3.1) ** 2
            d_hand = ((x - 24.5) / 4.2) ** 2 + ((y - 26.8) / 2.0) ** 2
            if d_main <= 1.0 or d_hand <= 1.0:
                if d_main <= 0.72:
                    put_px(px, w, h, x, y, ink[0])
                else:
                    put_px(px, w, h, x, y, asphalt[1])

    # 2. Broad squared oak handle on right side (3D top plane + vertical outer post + bottom return)
    # Top arm: x=21..28, y=9..12; Outer vertical post: x=26..29, y=10..24; Bottom arm: x=21..28, y=21..25
    draw.rectangle([21, 9, 28, 12], fill=wood[0])
    draw.rectangle([26, 10, 29, 24], fill=wood[0])
    draw.rectangle([21, 21, 28, 25], fill=wood[0])

    # Top plane & front face of top handle strut
    for x in range(22, 28):
        put_px(px, w, h, x, 10, wood[6] if x < 26 else wood[5])
        put_px(px, w, h, x, 11, wood[4] if x < 26 else wood[3])
    put_px(px, w, h, 28, 10, wood[5])
    put_px(px, w, h, 28, 11, wood[3])

    # Vertical post shading (4px broad: inner outline x=26, lit bevel x=27, shaded face x=28, outer outline x=29)
    for y in range(11, 24):
        put_px(px, w, h, 27, y, wood[5] if y < 18 else wood[4])
        put_px(px, w, h, 28, y, wood[3] if y < 17 else wood[2])
    put_px(px, w, h, 27, 11, wood[6])

    # Bottom strut with visible 3/4 top ledge inside the handle window
    for x in range(22, 27):
        put_px(px, w, h, x, 22, wood[5] if x < 25 else wood[4])
    for x in range(22, 29):
        put_px(px, w, h, x, 23, wood[3])
        put_px(px, w, h, x, 24, wood[2])

    # Chamfer outer corners cleanly
    px[29, 10] = (0, 0, 0, 0)
    px[28, 9] = wood[0]
    px[28, 10] = wood[0]
    px[29, 24] = (0, 0, 0, 0)
    px[28, 24] = wood[0]

    # 3. Staved oak belly (y=10..28, swelling gently at mid-belly)
    def barrel_rx(yf):
        t = max(0.0, min(1.0, (yf - 10.0) / 17.5))
        return 9.1 + 1.25 * math.sin(math.pi * t)

    stave_u = [-0.66, -0.32, 0.03, 0.37, 0.70]

    for y in range(10, 29):
        rx = barrel_rx(y)
        x_min = int(math.ceil(cx - rx))
        x_max = int(math.floor(cx + rx))
        stave_xs = [int(round(cx + su * rx)) for su in stave_u]

        for x in range(x_min, x_max + 1):
            u = (x - cx) / rx
            y_bot = 25.8 + 2.7 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 9.4) ** 2))
            y_bot_i = int(round(y_bot))
            if y > y_bot_i:
                continue

            if x == x_min or x == x_max or y == y_bot_i:
                put_px(px, w, h, x, y, wood[0])
                continue

            # Cylindrical oak lighting from top-left
            if u < -0.78:
                shade = 4
            elif u < -0.32:
                shade = 6
            elif u < 0.12:
                shade = 5
            elif u < 0.48:
                shade = 4
            elif u < 0.78:
                shade = 3
            else:
                shade = 2

            # Subtle wood grain and vertical rounding near base/lid
            if y == y_bot_i - 1:
                shade = max(1, shade - 1)
            if (x * 7 + y * 3) % 11 == 0 and shade >= 3:
                shade -= 1

            col = wood[shade]
            if shade == 6 and y < 21 and (x + y) % 4 != 0:
                if u > -0.60 and u < -0.38:
                    col = cedar[5]

            # Stave vertical seam lines & adjacent stave bevel highlights
            if x in stave_xs:
                seam_shade = max(1, shade - 2)
                col = wood[seam_shade]
            elif (x - 1) in stave_xs and u < 0.35:
                col = cedar[5] if shade >= 6 else wood[min(6, shade + 1)]

            put_px(px, w, h, x, y, col)

    # 4. Two dark iron bands curving around the staved belly
    band_specs = [
        (14.0, 2.2),  # Upper band
        (21.0, 2.3),  # Lower band
    ]
    rivet_u = [-0.82, -0.49, -0.15, 0.20, 0.53, 0.84]

    for y_base, sag in band_specs:
        rx_b = barrel_rx(y_base + 1.0) + 0.35
        x_min = int(math.ceil(cx - rx_b))
        x_max = int(math.floor(cx + rx_b))
        rivet_xs = {int(round(cx + ru * rx_b)) for ru in rivet_u}

        for x in range(x_min, x_max + 1):
            u = max(-1.0, min(1.0, (x - cx) / rx_b))
            yc = int(round(y_base + sag * math.sqrt(max(0.0, 1.0 - u * u))))

            # Top and bottom edges of the 3px iron hoop
            put_px(px, w, h, x, yc - 1, kuro[0])
            put_px(px, w, h, x, yc + 1, kuro[0])

            # 1px subtle drop shadow on oak stave directly beneath band
            if x_min < x < x_max and yc + 2 < h:
                below = px[x, yc + 2]
                if below in wood[2:]:
                    b_idx = wood.index(below)
                    put_px(px, w, h, x, yc + 2, wood[max(1, b_idx - 1)])

            # Hoop metal center row + rivets
            if x == x_min or x == x_max:
                put_px(px, w, h, x, yc, kuro[0])
            else:
                if u < -0.72:
                    m_col = kuro[3]
                elif u < -0.22:
                    m_col = kuro[4]
                elif u < 0.22:
                    m_col = kuro[3]
                elif u < 0.62:
                    m_col = kuro[2]
                else:
                    m_col = kuro[1]

                if x in rivet_xs:
                    m_col = kuro[6] if u < 0.05 else kuro[4]
                put_px(px, w, h, x, yc, m_col)

    # 5. Flat pewter seat lid (clear 3/4 top plane ~35% height + sturdy vertical bevel rim + thumb hinge)
    lid_cy = 6.5
    lid_rx = 9.8
    lid_ry = 4.3
    lip_h = 1.7

    # Cast 1px under-lid shadow onto top of oak staves
    for x in range(3, 24):
        u = (x - cx) / lid_rx
        if abs(u) <= 1.0:
            y_lip_bot = int(round(lid_cy + lid_ry * math.sqrt(1.0 - u * u) + lip_h))
            if y_lip_bot + 1 < h and px[x, y_lip_bot + 1] in wood[2:]:
                put_px(px, w, h, x, y_lip_bot + 1, wood[1])

    # Vertical pewter skirt of lid
    for y in range(2, 14):
        for x in range(3, 24):
            u = (x - cx) / lid_rx
            if abs(u) > 1.0:
                continue
            y_front = lid_cy + lid_ry * math.sqrt(max(0.0, 1.0 - u * u))
            y_top_back = lid_cy - lid_ry * math.sqrt(max(0.0, 1.0 - u * u))
            if y_top_back <= y <= y_front + lip_h:
                is_edge = (
                    abs(u) > 0.91
                    or y >= int(round(y_front + lip_h))
                    or y <= int(round(y_top_back))
                )
                if is_edge:
                    put_px(px, w, h, x, y, steel[0])
                else:
                    if u < -0.35:
                        sc = steel[5]
                    elif u < 0.15:
                        sc = steel[4]
                    elif u < 0.58:
                        sc = steel[3]
                    else:
                        sc = steel[2]
                    put_px(px, w, h, x, y, sc)

    # Flat moulded pewter seat top plane
    for y in range(2, 12):
        for x in range(3, 24):
            dx = (x - cx) / lid_rx
            dy = (y - lid_cy) / lid_ry
            dist = math.hypot(dx, dy)
            if dist > 1.0:
                continue

            # Outer 1px outline of top ellipse
            out_n = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if math.hypot((nx - cx) / lid_rx, (ny - lid_cy) / lid_ry) > 1.0:
                    out_n = True
                    break
            if out_n:
                if dy > 0.15:
                    # Front top bevel edge catching top-left light
                    put_px(px, w, h, x, y, steel[6] if dx < -0.05 else (steel[5] if dx < 0.45 else steel[3]))
                else:
                    put_px(px, w, h, x, y, steel[0])
                continue

            light = -0.55 * dx - 0.65 * dy
            if dist >= 0.74:
                # Raised outer seat rim
                col = steel[6] if light > 0.18 else (steel[5] if light > -0.20 else steel[4])
            elif dist >= 0.61:
                # Recessed turned seat groove (inverted inner wall lighting reads as flat dished seat)
                col = steel[2] if light > 0.10 else (steel[5] if light < -0.15 else steel[3])
            else:
                # Broad flat brushed pewter seat center
                sheen = dx * 0.7 + dy * 0.9
                if -0.28 < sheen < 0.05 and dx < 0.25:
                    col = steel[6]
                elif light > 0.05:
                    col = steel[5]
                elif light > -0.32:
                    col = steel[4]
                else:
                    col = steel[3]
            put_px(px, w, h, x, y, col)

    # Pewter hinge plate & upright thumb-lever joining lid to handle
    draw.rectangle([22, 6, 25, 9], fill=steel[0])
    put_px(px, w, h, 22, 7, steel[5])
    put_px(px, w, h, 23, 7, steel[5])
    put_px(px, w, h, 24, 7, steel[4])
    put_px(px, w, h, 23, 8, steel[3])
    put_px(px, w, h, 24, 8, steel[2])
    # Upright thumbpiece
    draw.rectangle([23, 4, 25, 6], fill=steel[0])
    put_px(px, w, h, 24, 5, steel[6])
    put_px(px, w, h, 24, 6, steel[4])

    return img


def make_sausage_coil_platter():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = RAMPS["wood"]
    cedar = RAMPS["cedar"]
    brick = RAMPS["brick"]
    rooftile = RAMPS["rooftile"]
    ink = RAMPS["ink"]
    asphalt = RAMPS["asphalt"]

    pcx, pcy = 13.8, 7.6
    prx, pry = 12.6, 5.4
    rim_drop = 1.7

    # 1. Contact shadow under oval wooden platter and projecting sausage end
    for y in range(4, 16):
        for x in range(1, 31):
            dp = ((x - (pcx + 0.6)) / (prx + 0.4)) ** 2 + ((y - (pcy + 2.2)) / (pry + 0.2)) ** 2
            ds = ((x - 27.8) / 3.2) ** 2 + ((y - 13.6) / 1.5) ** 2
            if dp <= 1.0 or ds <= 1.0:
                put_px(px, w, h, x, y, ink[0] if dp <= 0.80 else asphalt[1])

    # 2. Low oval wooden platter (front rim thickness + raised oval wooden rim + recessed well)
    for y in range(2, 16):
        for x in range(1, 28):
            u = (x - pcx) / prx
            if abs(u) > 1.0:
                continue
            y_top_b = pcy - pry * math.sqrt(max(0.0, 1.0 - u * u))
            y_top_f = pcy + pry * math.sqrt(max(0.0, 1.0 - u * u))
            y_bot_f = y_top_f + rim_drop
            if y < int(round(y_top_b)) or y > int(round(y_bot_f)):
                continue

            if y == int(round(y_bot_f)) or abs(u) > 0.94:
                put_px(px, w, h, x, y, wood[0])
            elif y > y_top_f:
                # Front vertical face of low wooden platter
                if u < -0.35:
                    fc = cedar[3]
                elif u < 0.20:
                    fc = cedar[2]
                elif u < 0.62:
                    fc = wood[3]
                else:
                    fc = wood[2]
                put_px(px, w, h, x, y, fc)

    # Platter top plane
    for y in range(2, 14):
        for x in range(1, 28):
            dx = (x - pcx) / prx
            dy = (y - pcy) / pry
            dist = math.hypot(dx, dy)
            if dist > 1.0:
                continue

            is_outer = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if math.hypot((nx - pcx) / prx, (ny - pcy) / pry) > 1.0:
                    is_outer = True
                    break

            if is_outer:
                if dy > 0.25:
                    put_px(px, w, h, x, y, cedar[5] if dx < 0.15 else cedar[3])
                else:
                    put_px(px, w, h, x, y, wood[0])
                continue

            light = -0.55 * dx - 0.65 * dy
            if dist >= 0.80:
                # Raised oval wooden platter rim
                if light > 0.25:
                    col = cedar[6] if (x + y) % 3 == 0 else cedar[5]
                elif light > -0.15:
                    col = cedar[4]
                else:
                    col = cedar[3]
            else:
                # Recessed wooden platter well with subtle grain
                grain = ((x // 3) + y) % 4
                if light > 0.10:
                    col = wood[4] if grain != 0 else wood[3]
                else:
                    col = wood[3] if grain == 1 else wood[2]
            put_px(px, w, h, x, y, col)

    # 3. Thick russet sausage curling twice around the platter, one browned end projecting past rim
    # Build continuous spiral centerline (2 full revolutions + projecting tail out to x=30)
    scx, scy = 13.6, 6.75
    phi_start = -0.30 * math.pi
    phi_spiral_end = 3.66 * math.pi  # ~2 full turns before projecting straight past right-front rim

    samples = []
    n_spiral = 220
    for i in range(n_spiral + 1):
        t = i / float(n_spiral)
        phi = phi_start + t * (phi_spiral_end - phi_start)
        turns = (phi - phi_start) / (2.0 * math.pi)
        rx_s = 1.25 + 4.85 * turns
        ry_s = 0.20 + 2.45 * turns
        sx = scx + rx_s * math.cos(phi)
        sy = scy - ry_s * math.sin(phi)
        rad = 1.68
        if i < 10:
            rad = 1.05 + 0.63 * (i / 10.0)
        samples.append((sx, sy, rad, t * 0.85))

    # Projecting browned end sweeping past the right-front rim of the platter (x=20..30, y=10.8..11.8)
    x_tail_0, y_tail_0 = samples[-1][0], samples[-1][1]
    x_prev, y_prev = samples[-2][0], samples[-2][1]
    vx0 = (x_tail_0 - x_prev) * 26.0
    vy0 = (y_tail_0 - y_prev) * 26.0
    x_tail_1, y_tail_1 = 29.8, 11.7

    n_tail = 45
    for j in range(1, n_tail + 1):
        u = j / float(n_tail)
        # Smooth cubic Hermite continuation past rim
        h00 = 2 * u ** 3 - 3 * u ** 2 + 1
        h10 = u ** 3 - 2 * u ** 2 + u
        h01 = -2 * u ** 3 + 3 * u ** 2
        h11 = u ** 3 - u ** 2
        sx = h00 * x_tail_0 + h10 * vx0 + h01 * x_tail_1 + h11 * 8.5
        sy = h00 * y_tail_0 + h10 * vy0 + h01 * y_tail_1 + h11 * 1.2
        rad = 1.72
        if u > 0.72:
            taper = (u - 0.72) / 0.28
            rad = 1.72 * (1.0 - 0.52 * (taper ** 1.4))
        samples.append((sx, sy, rad, 0.85 + 0.15 * u))

    total_pts = len(samples)

    # Evaluate closest branch hits per pixel so front/outer loops overlap cleanly
    hit_map = {}
    for py in range(h):
        for px_i in range(w):
            # Collect local minima along the curve within tube radius
            in_run = False
            best_k = -1
            best_d = 999.0
            branches = []
            for k, (sx, sy, rad, prog) in enumerate(samples):
                d = math.hypot(px_i - sx, py - sy)
                if d <= rad:
                    if not in_run:
                        in_run = True
                        best_k = k
                        best_d = d
                    elif d < best_d:
                        best_k = k
                        best_d = d
                else:
                    if in_run:
                        branches.append((best_k, best_d))
                        in_run = False
            if in_run:
                branches.append((best_k, best_d))

            if branches:
                # Choose front-most branch in 3/4 view (higher sy; tie-break toward outer/projecting turn)
                chosen_k, chosen_d = max(
                    branches,
                    key=lambda item: samples[item[0]][1] + 0.004 * item[0],
                )
                hit_map[(px_i, py)] = (chosen_k, chosen_d)

    # Cast dark contact shadow onto platter directly beneath the sausage coil
    for (px_i, py), _ in hit_map.items():
        if py + 1 < h and (px_i, py + 1) not in hit_map:
            under = px[px_i, py + 1]
            if under in wood[2:] or under in cedar[2:]:
                put_px(px, w, h, px_i, py + 1, wood[1])

    # Render sausage pixels with 1px inter-coil creases, savory russet shading, and browned projecting end
    for (px_i, py), (k, d) in hit_map.items():
        sx, sy, rad, prog = samples[k]
        is_outer_outline = False
        is_coil_crease = False

        for nx, ny in ((px_i - 1, py), (px_i + 1, py), (px_i, py - 1), (px_i, py + 1)):
            nhit = hit_map.get((nx, ny))
            if nhit is None:
                is_outer_outline = True
            else:
                nk = nhit[0]
                if nk < k - 28:
                    is_coil_crease = True

        # Browned gradient on the end projecting past the rim (prog > 0.84) and inner tip (prog < 0.03)
        brown_end = max(0.0, (prog - 0.83) / 0.17)
        inner_tip = max(0.0, (0.04 - prog) / 0.04)
        char = max(brown_end, 0.65 * inner_tip)

        if is_outer_outline or is_coil_crease:
            outline_col = wood[0] if brown_end > 0.55 else brick[0]
            put_px(px, w, h, px_i, py, outline_col)
            continue

        # 3D tube surface normal lighting from top-left
        nx_t = (px_i - sx) / max(0.8, rad)
        ny_t = (py - sy) / max(0.8, rad)
        nz_t = math.sqrt(max(0.05, 1.0 - min(0.95, nx_t * nx_t + ny_t * ny_t)))
        light = -0.38 * nx_t - 0.62 * ny_t + 0.68 * nz_t

        # Subtle sear/casing texture bands along sausage length
        sear = (k // 7) % 4 == 0

        if char > 0.62:
            # Deeply browned projecting tip
            if light > 0.58:
                col = brick[3]
            elif light > 0.25:
                col = brick[2]
            else:
                col = brick[1]
        elif char > 0.25:
            # Transition into browned roasted end over rim
            if light > 0.65:
                col = brick[4]
            elif light > 0.32:
                col = brick[3] if not sear else brick[2]
            elif light > 0.0:
                col = brick[2]
            else:
                col = brick[1]
        else:
            # Plump savory russet sausage body
            if light > 0.72 and not sear and (px_i + py) % 3 == 0:
                col = brick[6]
            elif light > 0.52:
                col = brick[5] if not sear else brick[4]
            elif light > 0.20:
                col = brick[4] if not sear else rooftile[3]
            elif light > -0.10:
                col = brick[3]
            else:
                col = brick[2]

        put_px(px, w, h, px_i, py, col)

    # Pinched casing tie pixel right at the projecting browned tip (x=30, y=12)
    put_px(px, w, h, 30, 11, wood[0])
    put_px(px, w, h, 30, 12, brick[1])

    return img


def draw_drone_pipe(px, w, h, x0, y0, x1, y1, r_shaft):
    darkwood = RAMPS["darkwood"]
    yellow = RAMPS["yellow"]
    maple = RAMPS["maple"]

    dx_line = x1 - x0
    dy_line = y1 - y0
    length = math.hypot(dx_line, dy_line)
    ux = dx_line / length
    uy = dy_line / length
    # Perpendicular axis pointing right across pipe shaft
    px_u = -uy
    py_u = ux

    # 1. Gathered dark fabric socket on bag around collar base
    for y in range(int(y0) - 2, int(y0) + 3):
        for x in range(int(x0) - 3, int(x0) + 4):
            d_sock = ((x - x0) / (r_shaft + 1.4)) ** 2 + ((y - (y0 + 0.4)) / 1.7) ** 2
            if d_sock <= 1.0 and 0 <= x < w and 0 <= y < h and px[x, y][3] == 255:
                put_px(px, w, h, x, y, maple[0])

    # 2. Scan bounding region for brass collar + dark wooden pipe + mid ferrule + flared bell top
    collar_len = 3.8
    mid_joint_t = length * 0.55

    pipe_pixels = {}
    for y in range(0, h):
        for x in range(0, w):
            rx_v = x - x0
            ry_v = y - y0
            t = rx_v * ux + ry_v * uy
            s = rx_v * px_u + ry_v * py_u

            # Elliptical base curve of brass collar seated into bag
            t_min = -0.75 * math.sqrt(max(0.0, 1.0 - (s / (r_shaft + 0.9)) ** 2))
            if t < t_min or t > length + 0.6:
                continue

            if t <= collar_len:
                mat = "brass"
                rad = r_shaft + 0.62 + (0.25 if abs(t - (collar_len - 0.6)) < 0.7 else 0.0)
            elif abs(t - mid_joint_t) <= 0.85:
                mat = "brass"
                rad = r_shaft + 0.48
            elif abs(t - (mid_joint_t - 1.3)) <= 0.8:
                mat = "wood"
                rad = r_shaft + 0.42
            elif t >= length - 2.3:
                mat = "wood"
                flare = (t - (length - 2.3)) / 2.3
                rad = r_shaft + 0.68 * flare
            else:
                mat = "wood"
                rad = r_shaft

            if abs(s) <= rad:
                pipe_pixels[(x, y)] = (mat, s / max(0.6, rad), t, rad)

    # Render shaft & collars with material-matched outlines
    for (x, y), (mat, u_perp, t, rad) in pipe_pixels.items():
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in pipe_pixels:
                is_edge = True
                break
            n_mat = pipe_pixels[(nx, ny)][0]
            if mat == "brass" and n_mat == "wood" and ny < y:
                # Top lip bevel of brass collar
                pass

        if mat == "brass":
            if is_edge:
                col = yellow[0]
            else:
                if u_perp < -0.25:
                    col = yellow[5] if abs(t - (collar_len - 0.7)) < 0.8 else yellow[4]
                elif u_perp < 0.22:
                    col = yellow[3]
                elif u_perp < 0.62:
                    col = yellow[2]
                else:
                    col = yellow[1]
        else:
            if is_edge:
                col = darkwood[0]
            else:
                is_bulb = abs(t - (mid_joint_t - 1.3)) <= 0.85 or t >= length - 2.0
                if u_perp < -0.62:
                    col = darkwood[3]
                elif u_perp < -0.12:
                    col = darkwood[5] if is_bulb else darkwood[4]
                elif u_perp < 0.32:
                    col = darkwood[3]
                else:
                    col = darkwood[2] if u_perp < 0.68 else darkwood[1]

        put_px(px, w, h, x, y, col)

    # 3. 3/4 elliptical bell top plane and dark wooden bore hole at (x1, y1)
    bell_rx = r_shaft + 0.95
    bell_ry = 1.45
    bcx = x1
    bcy = y1 + 0.35
    for y in range(max(0, int(bcy - 3)), min(h, int(bcy + 4))):
        for x in range(max(0, int(bcx - 4)), min(w, int(bcx + 5))):
            dx_b = (x - bcx) / bell_rx
            dy_b = (y - bcy) / bell_ry
            db = math.hypot(dx_b, dy_b)
            if db <= 1.0:
                out_b = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if math.hypot((nx - bcx) / bell_rx, (ny - bcy) / bell_ry) > 1.0:
                        out_b = True
                        break
                if db <= 0.36:
                    # Bore opening inside top of pipe
                    put_px(px, w, h, x, y, darkwood[0])
                elif out_b:
                    if dy_b > 0.25:
                        put_px(px, w, h, x, y, darkwood[5] if dx_b < 0.15 else darkwood[3])
                    else:
                        put_px(px, w, h, x, y, darkwood[0])
                else:
                    put_px(px, w, h, x, y, darkwood[5] if (dx_b + dy_b) < 0.1 else darkwood[4])


def make_tavern_bagpipes():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    red = RAMPS["red"]
    maple = RAMPS["maple"]
    foliage = RAMPS["foliage"]
    yellow = RAMPS["yellow"]
    ink = RAMPS["ink"]
    asphalt = RAMPS["asphalt"]

    # Smooth plump kidney-cushion heightfield for the bag resting on the floor (x=3..27, y=15..29)
    def bag_height(xf, yf):
        # Gently arched kidney centerline
        d1 = ((xf - 12.6) / 9.6) ** 2 + ((yf - 22.3) / 6.7) ** 2
        d2 = ((xf - 20.2) / 7.0) ** 2 + ((yf - 22.7) / 5.5) ** 2
        s1 = max(0.0, 1.0 - d1)
        s2 = max(0.0, 1.0 - d2)
        val = (s1 ** 1.45) + 0.78 * (s2 ** 1.45)
        if val <= 0.045:
            return 0.0
        return min(1.0, math.sqrt((val - 0.045) / 0.955))

    # 1. Soft opaque contact shadow on floor beneath the plump bag
    for y in range(20, 31):
        for x in range(3, 29):
            if bag_height(x - 0.8, y - 1.5) > 0.0:
                h_inner = bag_height(x - 0.6, y - 1.2)
                put_px(px, w, h, x, y, ink[0] if h_inner > 0.26 else asphalt[1])

    # 2. Plump red plaid (tartan) bag with clear 3/4 top plane and curved 3D volume
    bag_mask = {}
    for y in range(14, 30):
        for x in range(2, 29):
            hv = bag_height(x, y)
            if hv > 0.0:
                bag_mask[(x, y)] = hv

    for (x, y), hv in bag_mask.items():
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in bag_mask:
                is_outline = True
                break

        if is_outline:
            # Material-matched dark crimson outline
            put_px(px, w, h, x, y, maple[0] if (x + y > 38) else red[0])
            continue

        # 3D surface normal from smooth cushion heightfield
        hx_m = bag_height(x - 1.0, y)
        hx_p = bag_height(x + 1.0, y)
        hy_m = bag_height(x, y - 1.0)
        hy_p = bag_height(x, y + 1.0)
        nx_s = -(hx_p - hx_m) * 1.35
        ny_s = -(hy_p - hy_m) * 1.55
        nz_s = 0.78
        n_len = math.sqrt(nx_s * nx_s + ny_s * ny_s + nz_s * nz_s)
        nx_s /= n_len
        ny_s /= n_len
        nz_s /= n_len

        # Top-left directional light -> clear lit top plane (y=16..22) and shaded front/right belly
        light = -0.40 * nx_s - 0.58 * ny_s + 0.71 * nz_s
        if light > 0.80:
            lvl = 4
        elif light > 0.63:
            lvl = 3
        elif light > 0.42:
            lvl = 2
        elif light > 0.20:
            lvl = 1
        else:
            lvl = 0

        # Warp tartan plaid coordinates smoothly around the 3D plump dome
        warp = 1.0 + 0.24 * (1.0 - hv)
        u_plaid = (x - 14.5) * warp
        v_plaid = (y - 21.5) * warp + 0.04 * ((x - 14.5) ** 2)

        um = int(round(u_plaid)) % 5
        vm = int(round(v_plaid)) % 5

        # Dominant crimson red field crossed by dark green tartan bands and thin gold overcheck threads
        if um == 0 and vm == 0:
            # Tartan band intersection
            col = foliage[2] if lvl >= 3 else (foliage[1] if lvl == 2 else foliage[0])
        elif um == 0 or vm == 0:
            # Dark Highland green tartan stripe
            if lvl >= 4:
                col = foliage[3]
            elif lvl == 3:
                col = foliage[2]
            elif lvl == 2:
                col = foliage[1]
            else:
                col = foliage[0]
        elif (um == 3 and vm % 2 == 1) or (vm == 3 and um % 2 == 1):
            # Fine gold/yellow tartan overcheck thread
            if lvl >= 4:
                col = yellow[4]
            elif lvl == 3:
                col = yellow[3]
            elif lvl == 2:
                col = yellow[2]
            else:
                col = yellow[1]
        else:
            # Plump crimson red wool body (5 shades + small specular highlight)
            if lvl == 4:
                col = red[5] if (hv > 0.78 and x < 13 and y < 20) else red[4]
            elif lvl == 3:
                col = red[3]
            elif lvl == 2:
                col = red[2]
            elif lvl == 1:
                col = red[1]
            else:
                col = maple[1]

        put_px(px, w, h, x, y, col)

    # Small gathered brass neck ferrule & crimson cord knot at right end of bag (x=25..28, y=22..25)
    put_px(px, w, h, 26, 22, yellow[0])
    put_px(px, w, h, 26, 23, yellow[4])
    put_px(px, w, h, 26, 24, yellow[2])
    put_px(px, w, h, 26, 25, yellow[0])
    put_px(px, w, h, 27, 23, red[3])
    put_px(px, w, h, 27, 24, red[1])
    put_px(px, w, h, 28, 23, red[0])
    put_px(px, w, h, 28, 24, red[0])
    put_px(px, w, h, 27, 22, red[0])
    put_px(px, w, h, 27, 25, red[0])

    # 3. Three dark wooden pipes fanning upward from brass collars along the back of the bag
    # Left pipe (bass drone, slightly thicker & tallest, fanning up-left)
    draw_drone_pipe(px, w, h, 9.2, 16.8, 4.0, 2.2, 1.55)
    # Middle pipe (inner tenor drone, fanning straight upward)
    draw_drone_pipe(px, w, h, 15.5, 16.0, 15.5, 2.0, 1.45)
    # Right pipe (outer tenor drone, fanning up-right)
    draw_drone_pipe(px, w, h, 21.5, 17.0, 27.2, 3.2, 1.45)

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tavern-lidded-stein-seat", (32, 32), make_lidded_stein_seat()),
        ("fa-sausage-coil-platter", (32, 16), make_sausage_coil_platter()),
        ("fa-tavern-bagpipes", (32, 32), make_tavern_bagpipes()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()