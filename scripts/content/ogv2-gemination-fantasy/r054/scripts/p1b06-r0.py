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


def put(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def make_mask(w, h):
    return [[False] * h for _ in range(w)]


def is_border4(mask, w, h, x, y):
    if not mask[x][y]:
        return False
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[nx][ny]:
            return True
    return False


def dist_to_seg(px_x, px_y, x1, y1, x2, y2):
    vx, vy = x2 - x1, y2 - y1
    wx, wy = px_x - x1, px_y - y1
    len2 = vx * vx + vy * vy
    if len2 == 0:
        return math.hypot(px_x - x1, px_y - y1)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / len2))
    proj_x = x1 + t * vx
    proj_y = y1 + t * vy
    return math.hypot(px_x - proj_x, px_y - proj_y)


def add_capsule_to_mask(mask, w, h, x1, y1, x2, y2, radius):
    xmin = max(0, int(math.floor(min(x1, x2) - radius - 1)))
    xmax = min(w - 1, int(math.ceil(max(x1, x2) + radius + 1)))
    ymin = max(0, int(math.floor(min(y1, y2) - radius - 1)))
    ymax = min(h - 1, int(math.ceil(max(y1, y2) + radius + 1)))
    for x in range(xmin, xmax + 1):
        for y in range(ymin, ymax + 1):
            if dist_to_seg(x, y, x1, y1, x2, y2) <= radius:
                mask[x][y] = True


def shade_twig_mask(px, mask, w, h, ramp):
    for x in range(w):
        for y in range(h):
            if not mask[x][y]:
                continue
            if is_border4(mask, w, h, x, y):
                px[x, y] = ramp[0]
                continue
            up_out = (y - 1 < 0) or (not mask[x][y - 1]) or is_border4(mask, w, h, x, y - 1)
            dn_out = (y + 1 >= h) or (not mask[x][y + 1]) or is_border4(mask, w, h, x, y + 1)
            lf_out = (x - 1 < 0) or (not mask[x - 1][y]) or is_border4(mask, w, h, x - 1, y)
            rt_out = (x + 1 >= w) or (not mask[x + 1][y]) or is_border4(mask, w, h, x + 1, y)
            left_bias = 1 if x < w * 0.5 else 0
            if (up_out or lf_out) and not dn_out and not rt_out:
                idx = 5 + left_bias
            elif up_out:
                idx = 4 + left_bias
            elif dn_out or rt_out:
                idx = 2 if left_bias else 1
            else:
                idx = 4 if ((x + y * 2) % 4 != 0) else 3
            px[x, y] = ramp[min(len(ramp) - 1, idx)]


def draw_petal_drum_cart():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    pink = PAL["pink"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]
    cha = PAL["cha"]

    # 1. Soft opaque ground contact shadow under wheels and cart frame
    for x in range(3, 45):
        for y in range(27, 31):
            dl = ((x - 10.0) / 5.4) ** 2 + ((y - 29.1) / 1.55) ** 2
            dr = ((x - 37.0) / 5.4) ** 2 + ((y - 29.1) / 1.55) ** 2
            dc = ((x - 23.5) / 11.5) ** 2 + ((y - 28.4) / 1.25) ** 2
            d = min(dl, dr, dc * 1.15)
            if d <= 0.52:
                px[x, y] = ink[0]
            elif d <= 1.0:
                px[x, y] = pavement[0]

    # 2. Back twig cart side-branches & forked twig tips behind the drum
    back_twig = make_mask(w, h)
    add_capsule_to_mask(back_twig, w, h, 3.0, 14.0, 13.0, 15.0, 1.55)
    add_capsule_to_mask(back_twig, w, h, 2.0, 12.0, 5.5, 13.8, 1.15)
    add_capsule_to_mask(back_twig, w, h, 4.0, 16.5, 7.0, 14.5, 1.05)
    add_capsule_to_mask(back_twig, w, h, 34.0, 15.0, 44.0, 14.0, 1.55)
    add_capsule_to_mask(back_twig, w, h, 41.5, 13.8, 45.0, 12.0, 1.15)
    add_capsule_to_mask(back_twig, w, h, 40.0, 14.5, 43.0, 16.5, 1.05)
    shade_twig_mask(px, back_twig, w, h, wood)

    # 3. Pink petal-sided bass drum in 3/4 top-down perspective
    drum_mask = make_mask(w, h)
    drum_t = [[-1.0] * h for _ in range(w)]
    drum_th = [[0.0] * h for _ in range(w)]

    steps = 44
    for s in range(steps + 1):
        t = s / float(steps)
        cx_t = 23.5
        cy_t = 7.7 + 6.9 * t
        rx_t = 10.9 + 2.8 * t
        ry_t = 5.7 + 2.0 * t
        for x in range(8, 40):
            for y in range(2, 23):
                dx = (x - cx_t) / rx_t
                dy = (y - cy_t) / ry_t
                th = math.atan2(dy, dx)
                if math.sin(th) > 0.45:
                    lobe = 0.96
                else:
                    petal_wave = max(0.0, math.cos(7.0 * th))
                    lobe = 1.0 + (0.04 + 0.06 * t) * petal_wave
                if dx * dx + dy * dy <= lobe * lobe:
                    if t >= drum_t[x][y]:
                        drum_mask[x][y] = True
                        drum_t[x][y] = t
                        drum_th[x][y] = th

    for x in range(8, 40):
        for y in range(2, 23):
            if not drum_mask[x][y]:
                continue
            if is_border4(drum_mask, w, h, x, y):
                px[x, y] = pink[0]
                continue

            t = drum_t[x][y]
            th = drum_th[x][y]

            # Two overlapping tiers of petals along the barrel depth
            tier_split = 0.50 + 0.08 * math.cos(7.0 * th + 0.45)
            front_tier = t >= tier_split
            ang_for_seams = (7.0 * th) if front_tier else (7.0 * (th + math.pi / 7.0))
            seam_closeness = abs(math.sin(ang_for_seams * 0.5))

            # Top-left directional lighting across cylindrical normal
            nx = math.cos(th)
            ny = math.sin(th)
            light = -0.58 * nx - 0.68 * ny + 0.25 * (1.0 - t)

            if light > 0.48:
                shade = 5
            elif light > 0.16:
                shade = 4
            elif light > -0.18:
                shade = 3
            elif light > -0.46:
                shade = 2
            else:
                shade = 1

            # Overlap edge shadow & highlight between back and front petal tiers
            if abs(t - tier_split) < 0.055 and ny < 0.35:
                shade = max(1, shade - 2)
            elif 0.055 <= (t - tier_split) < 0.12 and ny < 0.25:
                shade = min(5, shade + 1)

            # Longitudinal petal creases between adjacent overlapping petals
            if seam_closeness > 0.955 and ny < 0.45:
                shade = max(1, shade - 1)
            elif 0.86 < seam_closeness <= 0.92 and nx < 0.25 and ny < 0.2:
                shade = min(5, shade + 1)

            px[x, y] = pink[shade]

    # 4. Forward-facing wooden hoop & taut cream drumhead
    hoop_cx, hoop_cy = 23.5, 14.9
    hoop_rx, hoop_ry = 10.3, 6.7
    head_rx, head_ry = 8.6, 5.3

    hoop_mask = make_mask(w, h)
    head_mask = make_mask(w, h)
    for x in range(12, 36):
        for y in range(7, 23):
            dh = ((x - hoop_cx) / hoop_rx) ** 2 + ((y - hoop_cy) / hoop_ry) ** 2
            dc = ((x - hoop_cx) / head_rx) ** 2 + ((y - hoop_cy) / head_ry) ** 2
            if dh <= 1.0:
                hoop_mask[x][y] = True
            if dc <= 1.0:
                head_mask[x][y] = True

    for x in range(12, 36):
        for y in range(7, 23):
            if hoop_mask[x][y] and not head_mask[x][y]:
                if is_border4(hoop_mask, w, h, x, y) and y >= 19:
                    px[x, y] = cedar[0]
                else:
                    nx = (x - hoop_cx) / hoop_rx
                    ny = (y - hoop_cy) / hoop_ry
                    l_val = -0.6 * nx - 0.7 * ny
                    if l_val > 0.35:
                        px[x, y] = cedar[5]
                    elif l_val > 0.0:
                        px[x, y] = cedar[4]
                    elif l_val > -0.35:
                        px[x, y] = cedar[3]
                    else:
                        px[x, y] = cedar[1]

    # Tension cord knots spaced around the wooden drum hoop
    for deg in (25, 70, 115, 160, 205, 250, 295, 340):
        rad = math.radians(deg)
        kx = int(round(hoop_cx + (hoop_rx - 0.8) * math.cos(rad)))
        ky = int(round(hoop_cy + (hoop_ry - 0.7) * math.sin(rad)))
        if hoop_mask[kx][ky] and not head_mask[kx][ky]:
            px[kx, ky] = straw[4] if deg in (160, 205, 250) else straw[2]

    # Taut cream drumhead shading
    for x in range(13, 35):
        for y in range(8, 22):
            if not head_mask[x][y]:
                continue
            nx = (x - hoop_cx) / head_rx
            ny = (y - hoop_cy) / head_ry
            r_norm = math.hypot(nx, ny)

            # Inset rim bevel shadow along top-left under the wooden hoop
            if is_border4(head_mask, w, h, x, y):
                if nx + ny < 0.15:
                    px[x, y] = cream[1]
                else:
                    px[x, y] = cream[2]
                continue

            d_hi = math.hypot((x - 21.0) / 5.5, (y - 13.0) / 3.6)
            d_ring = abs(math.hypot((x - hoop_cx) / 1.2, y - hoop_cy) - 2.3)

            if d_ring < 0.42:
                px[x, y] = cream[4] if (nx + ny < 0) else cream[3]
            elif d_hi < 0.52:
                px[x, y] = cream[6]
            elif d_hi < 1.05:
                px[x, y] = cream[5]
            elif nx * 0.55 + ny * 0.65 < 0.25 and r_norm < 0.88:
                px[x, y] = cream[4]
            else:
                px[x, y] = cream[3]

    # 5. Front twig cart cradle, main horizontal axle cross-bar & short front shafts
    cart_twig = make_mask(w, h)
    # Main crooked horizontal twig axle spanning full width
    add_capsule_to_mask(cart_twig, w, h, 2.0, 23.8, 15.0, 23.0, 1.45)
    add_capsule_to_mask(cart_twig, w, h, 15.0, 23.0, 32.0, 23.0, 1.45)
    add_capsule_to_mask(cart_twig, w, h, 32.0, 23.0, 45.0, 23.8, 1.45)
    # Side cradle arms hugging the lower sides of the drum
    add_capsule_to_mask(cart_twig, w, h, 10.5, 17.5, 15.5, 22.5, 1.35)
    add_capsule_to_mask(cart_twig, w, h, 36.5, 17.5, 31.5, 22.5, 1.35)
    # Short forward-pointing twig shafts / rest pegs
    add_capsule_to_mask(cart_twig, w, h, 15.5, 22.5, 16.5, 26.5, 1.35)
    add_capsule_to_mask(cart_twig, w, h, 31.5, 22.5, 30.5, 26.5, 1.35)

    # Carve out wheel areas so the seed wheels sit cleanly on the axle
    shade_twig_mask(px, cart_twig, w, h, wood)
    # Bright end-grain bark highlights on front twig shaft tips
    put(px, w, h, 16, 25, wood[6])
    put(px, w, h, 16, 26, wood[5])
    put(px, w, h, 30, 25, wood[5])
    put(px, w, h, 31, 25, wood[4])

    # Twine lashings where cradle meets axle
    for lx in (14, 15):
        put(px, w, h, lx, 22, straw[4])
        put(px, w, h, lx, 23, straw[2])
    for rx_l in (32, 33):
        put(px, w, h, rx_l, 22, straw[3])
        put(px, w, h, rx_l, 23, straw[1])

    # 6. Pair of dark seed wheels below the drum (left cx=10, right cx=37)
    for side, w_cx, tread_shift in ((-1, 9.6, 1.6), (1, 37.4, -1.6)):
        wheel_mask = make_mask(w, h)
        front_mask = make_mask(w, h)
        for x in range(5, 43):
            for y in range(18, 30):
                # Slight ovate seed taper towards top
                taper_f = 1.0 - 0.05 * ((23.8 - y) / 5.2)
                df = ((x - w_cx) / (3.45 * taper_f)) ** 2 + ((y - 23.9) / 5.15) ** 2
                dt = ((x - (w_cx + tread_shift)) / (3.25 * taper_f)) ** 2 + ((y - 23.7) / 4.95) ** 2
                if df <= 1.0:
                    front_mask[x][y] = True
                    wheel_mask[x][y] = True
                elif dt <= 1.0:
                    wheel_mask[x][y] = True

        for x in range(5, 43):
            for y in range(18, 30):
                if not wheel_mask[x][y]:
                    continue
                if is_border4(wheel_mask, w, h, x, y):
                    px[x, y] = darkwood[0]
                    continue

                if not front_mask[x][y]:
                    # 3/4 cylindrical seed tread thickness
                    px[x, y] = darkwood[3] if y <= 21 else (darkwood[2] if y <= 24 else darkwood[1])
                else:
                    nx = (x - w_cx) / 3.5
                    ny = (y - 23.9) / 5.1
                    ang = math.atan2(ny, nx)
                    ridge = math.sin(ang * 5.0)
                    l_seed = -0.6 * nx - 0.65 * ny + 0.14 * ridge
                    if l_seed > 0.42:
                        px[x, y] = darkwood[5]
                    elif l_seed > 0.12:
                        px[x, y] = darkwood[4]
                    elif l_seed > -0.20:
                        px[x, y] = darkwood[3]
                    elif l_seed > -0.45:
                        px[x, y] = darkwood[2]
                    else:
                        px[x, y] = darkwood[1]

        # Seed hilum scar & wooden axle peg cap
        hx = int(round(w_cx))
        hy = 24
        put(px, w, h, hx - 1, hy - 1, cha[6])
        put(px, w, h, hx, hy - 1, wood[5])
        put(px, w, h, hx, hy, wood[4])
        put(px, w, h, hx - 1, hy, wood[2])

    # Outer twig axle tips protruding just outside the left and right wheels
    draw.rectangle([2, 23, 5, 25], fill=wood[0])
    put(px, w, h, 3, 24, wood[5])
    put(px, w, h, 4, 24, wood[4])
    put(px, w, h, 5, 24, wood[3])

    draw.rectangle([42, 23, 45, 25], fill=wood[0])
    put(px, w, h, 42, 24, wood[4])
    put(px, w, h, 43, 24, wood[3])
    put(px, w, h, 44, 24, wood[2])

    return img


def draw_walnut_spectacle_stand():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    cha = PAL["cha"]
    blue = PAL["blue"]
    coolwhite = PAL["coolwhite"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque ground contact shadow
    for x in range(5, 27):
        for y in range(28, 31):
            d = ((x - 15.5) / 9.4) ** 2 + ((y - 29.1) / 1.55) ** 2
            if d <= 0.52:
                px[x, y] = ink[0]
            elif d <= 1.0:
                px[x, y] = pavement[0]

    # 2. Forked twig stand (3/4 root-disk base, stem, and Y-fork branches)
    base_mask = make_mask(w, h)
    top_base_mask = make_mask(w, h)
    for x in range(6, 26):
        for y in range(24, 30):
            dt = ((x - 15.5) / 8.1) ** 2 + ((y - 26.2) / 2.2) ** 2
            db = ((x - 15.5) / 8.1) ** 2 + ((y - 27.2) / 2.2) ** 2
            if dt <= 1.0:
                top_base_mask[x][y] = True
                base_mask[x][y] = True
            elif db <= 1.0 and y >= 26:
                base_mask[x][y] = True

    # Small gnarled root toes on the base
    add_capsule_to_mask(base_mask, w, h, 7.0, 27.5, 9.5, 26.8, 1.05)
    add_capsule_to_mask(base_mask, w, h, 22.0, 26.8, 24.5, 27.5, 1.05)

    for x in range(6, 26):
        for y in range(24, 30):
            if not base_mask[x][y]:
                continue
            if is_border4(base_mask, w, h, x, y):
                px[x, y] = wood[0]
            elif top_base_mask[x][y] and y <= 26:
                if x < 13:
                    px[x, y] = wood[6] if y == 25 else wood[5]
                elif x < 18:
                    px[x, y] = wood[4]
                else:
                    px[x, y] = wood[3]
            else:
                if x < 12:
                    px[x, y] = wood[3]
                elif x < 19:
                    px[x, y] = wood[2]
                else:
                    px[x, y] = wood[1]

    # Central twig stem & forked Y-branches cradling the two barrels
    fork_mask = make_mask(w, h)
    add_capsule_to_mask(fork_mask, w, h, 15.5, 26.0, 15.5, 20.6, 1.75)
    add_capsule_to_mask(fork_mask, w, h, 14.8, 20.8, 11.2, 19.2, 1.45)
    add_capsule_to_mask(fork_mask, w, h, 11.2, 19.2, 7.8, 17.4, 1.35)
    add_capsule_to_mask(fork_mask, w, h, 16.2, 20.8, 19.8, 19.2, 1.45)
    add_capsule_to_mask(fork_mask, w, h, 19.8, 19.2, 23.2, 17.4, 1.35)

    # Keep clear vertical gap x in (15, 16) for y <= 19
    for gx in (15, 16):
        for gy in range(0, 20):
            fork_mask[gx][gy] = False

    shade_twig_mask(px, fork_mask, w, h, wood)
    # Connect stem seamlessly into wooden base
    put(px, w, h, 15, 26, wood[4])
    put(px, w, h, 16, 26, wood[3])
    put(px, w, h, 16, 23, wood[1])  # bark knot

    # 3. Two hollow walnut shell binocular barrels with a clear gap (x=15..16)
    for b_cx, x_min, x_max in ((8.0, 2, 14), (23.0, 17, 29)):
        shell_mask = make_mask(w, h)
        shell_t = [[-1.0] * h for _ in range(w)]
        shell_th = [[0.0] * h for _ in range(w)]

        steps = 32
        for s in range(steps + 1):
            t = s / float(steps)
            cy_t = 7.9 + 4.7 * t
            rx_t = 5.2 + 0.95 * t
            ry_t = 4.6 + 0.95 * t
            for x in range(x_min, x_max + 1):
                for y in range(3, 19):
                    dx = (x - b_cx) / rx_t
                    dy = (y - cy_t) / ry_t
                    th = math.atan2(dy, dx)
                    # Raised walnut suture flange at top center
                    flange = 1.06 if (abs(x - b_cx) <= 0.6 and dy < -0.6) else 1.0
                    if dx * dx + dy * dy <= flange * flange:
                        if t >= shell_t[x][y]:
                            shell_mask[x][y] = True
                            shell_t[x][y] = t
                            shell_th[x][y] = th

        lens_cx, lens_cy = b_cx, 12.7
        lens_rx, lens_ry = 4.35, 3.95
        lens_mask = make_mask(w, h)
        for x in range(x_min + 2, x_max - 1):
            for y in range(9, 17):
                if ((x - lens_cx) / lens_rx) ** 2 + ((y - lens_cy) / lens_ry) ** 2 <= 1.0:
                    lens_mask[x][y] = True

        # Render corrugated walnut shell exterior & hollow front rim
        for x in range(x_min, x_max + 1):
            for y in range(3, 19):
                if not shell_mask[x][y] or lens_mask[x][y]:
                    continue
                if is_border4(shell_mask, w, h, x, y):
                    px[x, y] = cha[0]
                    continue

                t = shell_t[x][y]
                th = shell_th[x][y]
                nx = math.cos(th)
                ny = math.sin(th)

                # Front cut woody rim around the hollow walnut opening
                near_lens = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if 0 <= x + dx < w and 0 <= y + dy < h and lens_mask[x + dx][y + dy]:
                        near_lens = True
                        break

                if near_lens:
                    if x + y < int(b_cx) + 13:
                        px[x, y] = cha[2]
                    else:
                        px[x, y] = cha[6]
                    continue

                # Raised central walnut seam along top plane
                if x == int(b_cx) and y <= 7:
                    px[x, y] = cha[7] if y <= 5 else cha[6]
                    continue
                if x == int(b_cx) + 1 and y <= 7:
                    px[x, y] = cha[3]
                    continue

                # Wrinkled walnut shell bumps & dimples
                wrinkle = math.sin(x * 1.9 + y * 1.3) * math.cos(x * 1.1 - y * 2.1)
                light = -0.58 * nx - 0.68 * ny + 0.22 * (1.0 - t) + 0.22 * wrinkle

                if light > 0.56:
                    idx = 7
                elif light > 0.32:
                    idx = 6
                elif light > 0.08:
                    idx = 5
                elif light > -0.16:
                    idx = 4
                elif light > -0.38:
                    idx = 3
                elif light > -0.58:
                    idx = 2
                else:
                    idx = 1
                px[x, y] = cha[idx]

        # 4. Broad blue lenses facing forward
        for x in range(x_min + 2, x_max - 1):
            for y in range(9, 17):
                if not lens_mask[x][y]:
                    continue
                nx = (x - lens_cx) / lens_rx
                ny = (y - lens_cy) / lens_ry

                if is_border4(lens_mask, w, h, x, y):
                    px[x, y] = blue[0] if (nx + ny < 0.25) else blue[1]
                    continue

                # Diagonal glass refraction gradient (darker top-left cavity, glowing bottom-right)
                diag = nx * 0.65 + ny * 0.75
                if diag < -0.25:
                    px[x, y] = blue[2]
                elif diag < 0.25:
                    px[x, y] = blue[3]
                elif diag < 0.65:
                    px[x, y] = blue[4]
                else:
                    px[x, y] = blue[5]

        # Crisp top-left convex lens specular reflection & secondary glint
        ix = int(b_cx)
        put(px, w, h, ix - 2, 10, coolwhite[5])
        put(px, w, h, ix - 1, 10, blue[5])
        put(px, w, h, ix - 2, 11, blue[5])
        put(px, w, h, ix, 12, blue[5])

    return img


def draw_tulip_ballet_skirt():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    pink = PAL["pink"]
    foliage = PAL["foliage"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque ground contact shadow under the round wooden foot
    for x in range(7, 25):
        for y in range(28, 31):
            d = ((x - 15.5) / 7.8) ** 2 + ((y - 29.1) / 1.55) ** 2
            if d <= 0.52:
                px[x, y] = ink[0]
            elif d <= 1.0:
                px[x, y] = pavement[0]

    # 2. Round wooden foot below & lower short stand column
    foot_mask = make_mask(w, h)
    foot_top = make_mask(w, h)
    for x in range(8, 24):
        for y in range(24, 30):
            dt = ((x - 15.5) / 6.6) ** 2 + ((y - 26.2) / 2.2) ** 2
            db = ((x - 15.5) / 6.6) ** 2 + ((y - 27.2) / 2.2) ** 2
            if dt <= 1.0:
                foot_top[x][y] = True
                foot_mask[x][y] = True
            elif db <= 1.0 and y >= 26:
                foot_mask[x][y] = True

    for x in range(8, 24):
        for y in range(24, 30):
            if not foot_mask[x][y]:
                continue
            if is_border4(foot_mask, w, h, x, y):
                px[x, y] = wood[0]
            elif foot_top[x][y] and y <= 26:
                if x < 13:
                    px[x, y] = wood[6] if y == 25 else wood[5]
                elif x < 18:
                    px[x, y] = wood[4]
                else:
                    px[x, y] = wood[3]
            else:
                if x < 13:
                    px[x, y] = wood[3]
                elif x < 18:
                    px[x, y] = wood[2]
                else:
                    px[x, y] = wood[1]

    # Back hollow underside rim of the flared tulip skirt peeking behind the post
    back_hem = make_mask(w, h)
    for x in range(3, 29):
        for y in range(18, 23):
            if ((x - 15.5) / 12.0) ** 2 + ((y - 19.3) / 2.6) ** 2 <= 1.0:
                back_hem[x][y] = True
    for x in range(3, 29):
        for y in range(18, 23):
            if back_hem[x][y]:
                px[x, y] = pink[0] if is_border4(back_hem, w, h, x, y) else pink[1]

    # Lower wooden stand post rising from the round foot into the hollow skirt
    for y in range(20, 27):
        put(px, w, h, 14, y, wood[0] if y <= 25 else wood[3])
        put(px, w, h, 15, y, wood[2] if y <= 22 else wood[5])
        put(px, w, h, 16, y, wood[1] if y <= 22 else wood[3])
        put(px, w, h, 17, y, wood[0] if y <= 25 else wood[2])

    # 3. Upside-down pink tulip forming a flared ballet skirt with scalloped hem
    skirt_mask = make_mask(w, h)
    petal_id = [[2] * h for _ in range(w)]

    # 5 overlapping tulip petals: (center_u, half_width_u, hem_base_y, scallop_drop, priority)
    petals = [
        (-0.80, 0.25, 17.8, 2.3, 0),  # far-left wing petal
        (0.80, 0.25, 17.8, 2.3, 4),   # far-right wing petal
        (-0.42, 0.27, 18.6, 2.9, 1),  # mid-left petal
        (0.42, 0.27, 18.6, 2.9, 3),   # mid-right petal
        (0.00, 0.27, 19.2, 3.2, 2),   # center-front overlapping tulip petal
    ]

    for y in range(9, 24):
        v = max(0.0, (y - 9.0) / 10.5)
        half_w = 5.1 + 8.0 * (v ** 0.85)
        for x in range(2, 30):
            u = (x - 15.5) / half_w
            if abs(u) > 1.02:
                continue
            best_pri_order = -1
            chosen_pid = 2
            inside = False
            for idx_order, (cu, wu, y_base, y_drop, pid) in enumerate(petals):
                du = (u - cu) / wu
                if abs(du) <= 1.0:
                    y_lim = y_base + y_drop * math.sqrt(max(0.0, 1.0 - du * du))
                    if y <= y_lim:
                        inside = True
                        if idx_order >= best_pri_order:
                            best_pri_order = idx_order
                            chosen_pid = pid
            if inside:
                skirt_mask[x][y] = True
                petal_id[x][y] = chosen_pid

    for x in range(2, 30):
        for y in range(9, 24):
            if not skirt_mask[x][y]:
                continue
            if is_border4(skirt_mask, w, h, x, y):
                px[x, y] = pink[0]
                continue

            pid = petal_id[x][y]
            v = max(0.0, min(1.3, (y - 9.0) / 11.5))
            half_w = 5.1 + 8.0 * (max(0.0, (y - 9.0) / 10.5) ** 0.85)
            u = (x - 15.5) / half_w

            # Base 3/4 cone-bell lighting: top-left flared slope bright, right & lower hem shaded
            light = -0.62 * u + 0.45 * (1.0 - v)

            # Local convex curvature on each individual tulip petal
            centers = {0: -0.80, 1: -0.42, 2: 0.0, 3: 0.42, 4: 0.80}
            local_u = (u - centers[pid]) / 0.26
            light += -0.18 * local_u + 0.10 * (1.0 - local_u * local_u)

            if light > 0.46:
                shade = 5
            elif light > 0.16:
                shade = 4
            elif light > -0.14:
                shade = 3
            elif light > -0.42:
                shade = 2
            else:
                shade = 1

            # Overlapping petal fold creases radiating from waistband to scallop notches
            if x - 1 >= 0 and skirt_mask[x - 1][y] and petal_id[x - 1][y] != pid:
                if pid == 2:
                    shade = min(5, shade + 1)
                else:
                    shade = max(1, shade - 1)
            elif x + 1 < w and skirt_mask[x + 1][y] and petal_id[x + 1][y] != pid:
                if pid == 2:
                    shade = max(1, shade - 1)
                elif petal_id[x + 1][y] == 2:
                    shade = max(1, shade - 1)

            # Tucked shadow just under the green waistband
            if y <= 11:
                shade = max(1, shade - 1)

            px[x, y] = pink[shade]

    # 4. Green waistband (3/4 tulip calyx collar & pointed sepal scallops) above the skirt
    waist_mask = make_mask(w, h)
    waist_top = make_mask(w, h)
    for x in range(9, 23):
        for y in range(6, 12):
            dt = ((x - 15.5) / 5.3) ** 2 + ((y - 7.5) / 1.85) ** 2
            if dt <= 1.0:
                waist_top[x][y] = True
                waist_mask[x][y] = True
            elif abs(x - 15.5) <= 5.5:
                sepal_wave = 10.1 + 0.95 * abs(math.cos((x - 15.5) * 0.82))
                if 7.5 <= y <= sepal_wave:
                    waist_mask[x][y] = True

    for x in range(9, 23):
        for y in range(6, 12):
            if not waist_mask[x][y]:
                continue
            if is_border4(waist_mask, w, h, x, y):
                px[x, y] = foliage[0]
                continue
            if waist_top[x][y] and y <= 8:
                if x < 14:
                    px[x, y] = foliage[6]
                elif x < 18:
                    px[x, y] = foliage[5]
                else:
                    px[x, y] = foliage[3]
            else:
                if x < 13:
                    px[x, y] = foliage[5]
                elif x < 16:
                    px[x, y] = foliage[4]
                elif x < 19:
                    px[x, y] = foliage[3]
                else:
                    px[x, y] = foliage[2]

    # 5. Upper short wooden stand neck & turned 3/4 top knob emerging from waistband
    knob_mask = make_mask(w, h)
    for x in range(12, 20):
        for y in range(2, 8):
            dk = ((x - 15.5) / 3.6) ** 2 + ((y - 3.9) / 1.95) ** 2
            if dk <= 1.0:
                knob_mask[x][y] = True
            elif 14 <= x <= 17 and 5 <= y <= 7:
                knob_mask[x][y] = True

    for x in range(12, 20):
        for y in range(2, 8):
            if not knob_mask[x][y]:
                continue
            if y == 7 and 14 <= x <= 17:
                # Neck tucked cleanly into the green waistband collar opening
                if x == 14 or x == 17:
                    px[x, y] = foliage[1]
                elif x == 15:
                    px[x, y] = wood[4]
                else:
                    px[x, y] = wood[2]
                continue
            if is_border4(knob_mask, w, h, x, y):
                px[x, y] = wood[0]
            else:
                if y <= 3 and x <= 16:
                    px[x, y] = wood[6]
                elif x <= 15 and y <= 5:
                    px[x, y] = wood[5]
                elif x <= 16:
                    px[x, y] = wood[4]
                else:
                    px[x, y] = wood[3] if y <= 4 else wood[2]

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    opaque_count = 0
    for x in range(w):
        for y in range(h):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-petal-drum-cart", (48, 32), draw_petal_drum_cart),
        ("fa-fairy-walnut-spectacle-stand", (32, 32), draw_walnut_spectacle_stand),
        ("fa-fairy-tulip-ballet-skirt", (32, 32), draw_tulip_ballet_skirt),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()