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


def set_px(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    px0, py0 = poly[-1]
    for i in range(n):
        px1, py1 = poly[i]
        if ((py1 > y) != (py0 > y)) and (x < (px0 - px1) * (y - py1) / (py0 - py1 + 1e-12) + px1):
            inside = not inside
        px0, py0 = px1, py1
    return inside


def draw_granite_petal(px, w, h, bx, by, tx, ty, half_w, shade_shift, rng_salt):
    P = PAL["pink"]
    K = PAL["kinari"]
    S = PAL["stone"]

    # Pale pink granite ramp from dark carved shadow to bright blush-stone highlight
    granite_ramp = [
        P[1],  # #6a3050 deep rose-stone crevice
        K[1],  # #94808a cool rosy granite shadow
        P[2],  # #984c6a warm rose granite shadow
        K[2],  # #b8a49e rosy-taupe mid-dark
        P[4],  # #e09aa8 pale pink granite mid-light
        K[3],  # #d6c4b4 pale warm stone light
        K[4],  # #ecd6c6 very pale blush granite
        P[5],  # #f4c8cc pale pink highlight
        K[5],  # #f6ead8 top-left specular rim glint
    ]

    dx = tx - bx
    dy = ty - by
    length = math.hypot(dx, dy)
    if length < 1e-6:
        return
    ux, uy = dx / length, dy / length
    vx, vy = -uy, ux

    lx, ly = -0.72, -0.69

    min_x = max(0, int(math.floor(min(bx, tx) - half_w - 2)))
    max_x = min(w - 1, int(math.ceil(max(bx, tx) + half_w + 2)))
    min_y = max(0, int(math.floor(min(by, ty) - half_w - 2)))
    max_y = min(h - 1, int(math.ceil(max(by, ty) + half_w + 2)))

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            rx = x - bx
            ry = y - by
            t = (rx * ux + ry * uy) / length
            if t < -0.05 or t > 1.02:
                continue
            tc = max(0.0, min(1.0, t))
            s = rx * vx + ry * vy

            pw = half_w * ((1.0 - (tc ** 1.45)) * (0.78 + 0.42 * math.sin(math.pi * tc)) + 0.12 * (1.0 - tc))
            margin = pw - abs(s)
            if margin < 0.0:
                continue

            tip_dist = (1.0 - t) * length
            is_border = (margin < 0.96 or tip_dist < 1.05) and (t > 0.06)

            if is_border:
                if abs(s) > 0.25:
                    nx, ny = (vx if s > 0 else -vx), (vy if s > 0 else -vy)
                else:
                    nx, ny = ux, uy
                edot = nx * lx + ny * ly
                if edot > 0.35:
                    px[x, y] = K[0]
                else:
                    px[x, y] = P[0]
            else:
                slope = s / max(0.6, pw)
                nx = 0.48 * ux + 0.75 * slope * vx
                ny = 0.48 * uy + 0.75 * slope * vy
                illum = nx * lx + ny * ly + shade_shift

                if abs(s) < 0.65 and 0.14 < tc < 0.86:
                    illum += 0.22

                norm_val = (illum + 0.75) / 1.55
                idx = int(round(norm_val * (len(granite_ramp) - 1)))
                idx = max(0, min(len(granite_ramp) - 1, idx))

                hval = (x * 73 + y * 37 + rng_salt * 19) % 23
                if hval == 0 and idx >= 2:
                    col = S[3] if idx < 5 else P[3]
                elif hval == 7 and idx < len(granite_ramp) - 1:
                    col = granite_ramp[idx + 1]
                else:
                    col = granite_ramp[idx]
                px[x, y] = col

    tip_ix = int(round(tx))
    tip_iy = int(round(ty))
    if 0 <= tip_ix < w and 0 <= tip_iy < h:
        px[tip_ix, tip_iy] = P[0]


def make_lotus_bud_seat():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    rng = random.Random(101)

    P = PAL["pink"]
    K = PAL["kinari"]
    S = PAL["stone"]
    SH0 = PAL["pavement"][0]
    SH1 = PAL["pavement"][1]

    # 1. Soft opaque ground contact shadow
    for y in range(25, 31):
        for x in range(3, 29):
            d_out = ((x - 16.0) / 11.4) ** 2 + ((y - 28.2) / 2.5) ** 2
            d_in = ((x - 16.0) / 9.5) ** 2 + ((y - 28.0) / 1.8) ** 2
            if d_in <= 1.0:
                px[x, y] = SH0
            elif d_out <= 1.0:
                px[x, y] = SH1

    # 2. Carved stone circular base plinth under the lotus stool
    for x in range(7, 25):
        dx = (x - 15.5) / 8.8
        if abs(dx) > 1.0:
            continue
        y_bot = int(round(26.4 + 1.9 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        for y in range(23, y_bot + 1):
            is_side = abs(dx) > 0.87
            if y == y_bot or is_side:
                px[x, y] = P[0] if dx >= -0.35 or y == y_bot else K[0]
            elif y == y_bot - 1:
                if dx < -0.38:
                    col = K[3]
                elif dx < 0.05:
                    col = K[2]
                elif dx < 0.45:
                    col = K[1]
                else:
                    col = K[0]
                if x in (10, 14, 17, 21):
                    col = K[1] if dx < 0.0 else S[2]
                px[x, y] = col
            else:
                px[x, y] = P[1] if dx >= 0 else K[0]

    # 3. Solid granite core so deep petal crevices have zero transparent gaps
    for y in range(11, 26):
        for x in range(5, 27):
            d_core = ((x - 15.5) / 9.8) ** 2 + ((y - 18.2) / 7.2) ** 2
            if d_core <= 1.0:
                px[x, y] = P[0] if (x > 15 or y > 20) else P[1]

    # 4. Lower sculpted lotus-petal stool barrel (cupping upward/outward above the base plinth)
    lower_petals = [
        (8.8, 17.5, 3.8, 21.8, 2.7, -0.14, 1),
        (22.2, 17.5, 27.2, 21.8, 2.7, -0.30, 2),
        (10.8, 18.2, 7.8, 24.4, 2.9, -0.18, 3),
        (20.2, 18.2, 23.2, 24.4, 2.9, -0.32, 4),
        (13.8, 18.8, 12.6, 25.4, 3.0, -0.22, 5),
        (17.2, 18.8, 18.4, 25.4, 3.0, -0.28, 6),
    ]
    for bx, by, tx, ty, hw, sh, salt in lower_petals:
        draw_granite_petal(px, w, h, bx, by, tx, ty, hw, sh, salt)

    # 5. Upper full 360-degree radial crown of 12 pointed lotus petals opening evenly outward
    upper_back_and_sides = [
        (8.5, 9.8, 2.8, 6.8, 2.9, 0.06, 10),     # 10:00
        (22.5, 9.8, 28.2, 6.8, 2.9, -0.10, 11),  # 2:00
        (11.5, 8.8, 8.6, 3.4, 3.0, 0.08, 12),    # 11:00
        (19.5, 8.8, 22.4, 3.4, 3.0, -0.06, 13),  # 1:00
        (15.5, 8.4, 15.5, 2.4, 3.1, 0.04, 14),   # 12:00 (center-back)
        (7.6, 11.2, 1.5, 11.5, 2.9, 0.05, 15),   # 9:00
        (23.4, 11.2, 29.5, 11.5, 2.9, -0.14, 16),# 3:00
        (8.5, 12.8, 2.8, 16.4, 2.9, 0.0, 17),    # 8:00
        (22.5, 12.8, 28.2, 16.4, 2.9, -0.18, 18),# 4:00
    ]
    for bx, by, tx, ty, hw, sh, salt in upper_back_and_sides:
        draw_granite_petal(px, w, h, bx, by, tx, ty, hw, sh, salt)

    upper_front = [
        (11.2, 13.6, 7.8, 19.8, 3.1, -0.04, 19), # 7:00
        (19.8, 13.6, 23.2, 19.8, 3.1, -0.18, 20),# 5:00
        (15.5, 14.0, 15.5, 21.2, 3.2, -0.10, 21),# 6:00 (center-front)
    ]
    for bx, by, tx, ty, hw, sh, salt in upper_front:
        draw_granite_petal(px, w, h, bx, by, tx, ty, hw, sh, salt)

    # 6. Flat circular pale-pink granite seat plane on top (3/4 perspective horizontal ellipse)
    scx, scy = 15.5, 10.8
    srx, sry = 8.7, 3.9

    # 1px carved stone lip underneath front edge of the flat seat
    for y in range(10, 17):
        for x in range(6, 26):
            d_lip = ((x - scx) / srx) ** 2 + ((y - (scy + 1.0)) / sry) ** 2
            d_top = ((x - scx) / srx) ** 2 + ((y - scy) / sry) ** 2
            if d_lip <= 1.0 and d_top > 1.0 and y > scy:
                px[x, y] = P[1] if x < 15 else P[0]

    seat_mask = [[False] * w for _ in range(h)]
    for y in range(6, 16):
        for x in range(6, 26):
            if ((x - scx) / srx) ** 2 + ((y - scy) / sry) ** 2 <= 1.0:
                seat_mask[y][x] = True

    for y in range(6, 16):
        for x in range(6, 26):
            if not seat_mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not seat_mask[ny][nx]:
                    is_edge = True
                    break

            dx = (x - scx) / srx
            dy = (y - scy) / sry

            if is_edge:
                if y < scy - 0.3:
                    px[x, y] = K[0] if x < 16 else P[1]
                else:
                    # Chamfered horizontal stone seat front rim catching top-left light
                    if x < 14:
                        px[x, y] = K[5]
                    elif x < 19:
                        px[x, y] = P[5]
                    else:
                        px[x, y] = K[3]
            else:
                # Flat polished pale-pink granite seat top
                planar = -0.55 * dx - 0.45 * dy
                if planar > 0.36:
                    col = K[5]
                elif planar > 0.14:
                    col = P[5]
                elif planar > -0.06:
                    col = K[4]
                elif planar > -0.26:
                    col = P[4]
                else:
                    col = K[3]

                # Inscribed circular stone relief groove inside the flat seat
                r_ring = math.hypot((x - scx) / 5.4, (y - scy) / 2.3)
                if 0.84 <= r_ring <= 1.08:
                    if (x - scx) + (y - scy) * 1.6 < 0.0:
                        col = K[2] if x < 15 else P[3]
                    else:
                        col = K[5]

                px[x, y] = col

    # Subtle granite mineral speckles on the flat seat interior
    for _ in range(14):
        sx = rng.randint(9, 22)
        sy = rng.randint(8, 13)
        r_chk = math.hypot((sx - scx) / 7.2, (sy - scy) / 2.9)
        r_ring = math.hypot((sx - scx) / 5.4, (sy - scy) / 2.3)
        if r_chk < 0.92 and not (0.80 <= r_ring <= 1.12):
            px[sx, sy] = rng.choice([K[2], P[3], K[4], S[4]])

    # 7. Final outer silhouette check: guarantee non-shadow granite outline uses ramp[0]
    shadow_set = {SH0, SH1}
    snap = [[px[x, y] for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            c = snap[y][x]
            if c[3] == 0 or c in shadow_set:
                continue
            touches_outside = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or snap[ny][nx][3] == 0:
                    touches_outside = True
                    break
            if touches_outside and c not in (P[0], K[0], S[0]):
                px[x, y] = K[0] if (x + y < 22) else P[0]

    return img


def make_seedpod_incense_burner():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    _ = random.Random(202)

    B = PAL["cha"]
    CW = PAL["coolwhite"]
    SH0 = PAL["asphalt"][0]
    SH1 = PAL["pavement"][0]
    SH2 = PAL["pavement"][1]

    # 1. Soft opaque ground contact shadow under the tripod feet
    for y in range(26, 31):
        for x in range(4, 28):
            d_out = ((x - 16.0) / 10.6) ** 2 + ((y - 28.6) / 2.2) ** 2
            d_mid = ((x - 16.0) / 8.8) ** 2 + ((y - 28.5) / 1.7) ** 2
            d_in = ((x - 16.0) / 6.6) ** 2 + ((y - 28.4) / 1.2) ** 2
            if d_in <= 1.0:
                px[x, y] = SH0
            elif d_mid <= 1.0:
                px[x, y] = SH1
            elif d_out <= 1.0:
                px[x, y] = SH2

    # 2. Round poppy seed-pod bronze vessel body (ribbed globular capsule)
    rx_by_y = {
        15: 7.0,
        16: 9.0,
        17: 10.4,
        18: 11.2,
        19: 11.5,
        20: 11.6,
        21: 11.5,
        22: 11.1,
        23: 10.3,
        24: 9.0,
        25: 7.2,
        26: 4.8,
    }
    cx = 15.5
    body_mask = [[False] * w for _ in range(h)]
    for y, rx in rx_by_y.items():
        for x in range(w):
            if abs(x - cx) <= rx:
                body_mask[y][x] = True

    for y, rx in rx_by_y.items():
        for x in range(w):
            if not body_mask[y][x]:
                continue
            is_outline = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1)):
                if ny > 26 or not (0 <= nx < w) or not body_mask[ny][nx]:
                    is_outline = True
                    break
            if is_outline:
                px[x, y] = B[0]
                continue

            u = (x - cx) / rx
            v = (y - 20.3) / 5.8
            nz = math.sqrt(max(0.06, 1.0 - 0.84 * u * u - 0.68 * v * v))
            base_lit = -0.60 * u - 0.50 * v + 0.62 * nz

            # Vertical poppy capsule ribs curving along 3D sphere meridians
            phi = math.asin(max(-0.99, min(0.99, u)))
            rib_phase = (phi + math.pi * 0.5) / math.pi * 6.0
            frac = rib_phase - math.floor(rib_phase)
            if frac < 0.14 or frac > 0.90:
                rib_mod = -0.19
            elif 0.18 <= frac <= 0.48:
                rib_mod = 0.14
            elif 0.56 <= frac <= 0.86:
                rib_mod = -0.07
            else:
                rib_mod = 0.02

            if y <= 16 or y >= 25:
                rib_mod *= 0.45

            # Overhang shadow cast by the wide flat star cap above
            cap_occ = -0.44 if y == 15 else (-0.26 if y == 16 else (-0.08 if y == 17 else 0.0))

            # Subtle cast-bronze basal ring at bottom of pod
            ring_boost = 0.08 if (y == 25 and abs(u) < 0.65) else 0.0

            lit = base_lit + rib_mod + cap_occ + ring_boost
            if lit < -0.14:
                col = B[1]
            elif lit < 0.06:
                col = B[2]
            elif lit < 0.25:
                col = B[3]
            elif lit < 0.44:
                col = B[4]
            elif lit < 0.63:
                col = B[5]
            elif lit < 0.79:
                col = B[6]
            else:
                col = B[7]
            px[x, y] = col

    # 3. Three short cast-bronze tripod feet (left, front-center, right)
    left_foot = [
        (6, 24, B[0]), (7, 24, B[5]), (8, 24, B[3]),
        (5, 25, B[0]), (6, 25, B[6]), (7, 25, B[5]), (8, 25, B[1]),
        (5, 26, B[0]), (6, 26, B[6]), (7, 26, B[4]), (8, 26, B[0]),
        (5, 27, B[0]), (6, 27, B[5]), (7, 27, B[3]), (8, 27, B[0]),
        (5, 28, B[0]), (6, 28, B[0]), (7, 28, B[0]),
    ]
    right_foot = [
        (23, 24, B[2]), (24, 24, B[3]), (25, 24, B[0]),
        (23, 25, B[1]), (24, 25, B[3]), (25, 25, B[2]), (26, 25, B[0]),
        (23, 26, B[0]), (24, 26, B[3]), (25, 26, B[1]), (26, 26, B[0]),
        (23, 27, B[0]), (24, 27, B[2]), (25, 27, B[1]), (26, 27, B[0]),
        (24, 28, B[0]), (25, 28, B[0]), (26, 28, B[0]),
    ]
    center_foot = [
        (14, 25, B[1]), (15, 25, B[5]), (16, 25, B[3]), (17, 25, B[1]),
        (14, 26, B[0]), (15, 26, B[6]), (16, 26, B[4]), (17, 26, B[0]),
        (14, 27, B[0]), (15, 27, B[6]), (16, 27, B[3]), (17, 27, B[0]),
        (14, 28, B[0]), (15, 28, B[5]), (16, 28, B[2]), (17, 28, B[0]),
        (14, 29, B[0]), (15, 29, B[0]), (16, 29, B[0]), (17, 29, B[0]),
    ]
    for fx, fy, fc in left_foot + right_foot + center_foot:
        set_px(px, w, h, fx, fy, fc)

    # 4. Flat horizontal 8-pointed star-shaped poppy cap in 3/4 view
    cap_cx, cap_cy = 15.5, 12.0
    rx_out, ry_out = 11.2, 4.4
    rx_in, ry_in = 7.8, 3.1

    star_top_poly = []
    star_under_poly = []
    for k in range(16):
        ang = k * (math.pi / 8.0)
        rx_k = rx_out if (k % 2 == 0) else rx_in
        ry_k = ry_out if (k % 2 == 0) else ry_in
        vx = cap_cx + rx_k * math.cos(ang)
        vy = cap_cy + ry_k * math.sin(ang)
        star_top_poly.append((vx, vy))
        star_under_poly.append((vx, vy + 1.0))

    under_mask = [[False] * w for _ in range(h)]
    top_mask = [[False] * w for _ in range(h)]
    for y in range(6, 19):
        for x in range(3, 29):
            if point_in_poly(float(x), float(y), star_under_poly):
                under_mask[y][x] = True
            if point_in_poly(float(x), float(y), star_top_poly):
                top_mask[y][x] = True

    # Draw 1px underside rim thickness of the star cap
    for y in range(6, 19):
        for x in range(3, 29):
            if under_mask[y][x] and not top_mask[y][x]:
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1)):
                    if not under_mask[ny][nx]:
                        is_edge = True
                        break
                if is_edge:
                    px[x, y] = B[0]
                else:
                    px[x, y] = B[2] if x < 16 else B[1]

    # Draw flat top plane of the star-shaped poppy cap
    for y in range(6, 18):
        for x in range(3, 29):
            if not top_mask[y][x]:
                continue
            is_top_edge = False
            touches_air = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not top_mask[ny][nx]:
                    is_top_edge = True
                    if not under_mask[ny][nx] and not body_mask[ny][nx]:
                        touches_air = True

            dx = (x - cap_cx) / rx_out
            dy = (y - cap_cy) / ry_out

            if touches_air:
                px[x, y] = B[0]
            elif is_top_edge and y > cap_cy:
                # Front horizontal edge bevel above the 1px dark bronze thickness
                if x < 14:
                    px[x, y] = B[6]
                elif x < 20:
                    px[x, y] = B[5]
                else:
                    px[x, y] = B[4]
            elif is_top_edge:
                px[x, y] = B[0]
            else:
                planar = -0.58 * dx - 0.50 * dy
                # Radial poppy-disc ridges toward the 8 star points
                ang = math.atan2((y - cap_cy) / ry_out, (x - cap_cx) / rx_out)
                r_norm = math.hypot(dx, dy)
                ray_dist = abs(((ang / (math.pi / 4.0) + 0.5) % 1.0) - 0.5)
                if ray_dist < 0.13 and 0.22 < r_norm < 0.88:
                    planar += 0.14

                if planar > 0.36:
                    col = B[7]
                elif planar > 0.14:
                    col = B[6]
                elif planar > -0.10:
                    col = B[5]
                elif planar > -0.32:
                    col = B[4]
                else:
                    col = B[3]
                px[x, y] = col

    # Small central bronze hub on the flat star cap
    set_px(px, w, h, 15, 12, B[7])
    set_px(px, w, h, 16, 12, B[5])

    # 5. Ring of 8 tiny incense holes evenly arranged around the top of the star cap
    top_holes = [
        (15, 10),  # N (smoke rises out of this vent)
        (19, 11),  # NE
        (20, 12),  # E
        (19, 14),  # SE
        (15, 14),  # S
        (12, 14),  # SW
        (11, 12),  # W
        (12, 11),  # NW
    ]
    for hx, hy in top_holes:
        set_px(px, w, h, hx, hy, B[0])

    # 6. Thin curling line of smoke rising from the top vent hole (15, 10)
    smoke_core = [
        (15, 9, CW[2]),
        (15, 8, CW[4]),
        (15, 7, CW[3]),
        (14, 7, CW[5]),
        (14, 6, CW[5]),
        (14, 5, CW[3]),
        (15, 5, CW[5]),
        (15, 4, CW[3]),
        (16, 4, CW[4]),
        (16, 3, CW[5]),
        (16, 2, CW[2]),
        (15, 2, CW[3]),
    ]
    for sx, sy, sc in smoke_core:
        set_px(px, w, h, sx, sy, sc)

    # Outline open-air smoke thread cleanly with coolwhite[0]
    smoke_coords = {(sx, sy) for sx, sy, _ in smoke_core}
    for sx, sy in smoke_coords:
        for nx, ny in ((sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)):
            if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] == 0:
                px[nx, ny] = CW[0]

    return img


def validate_sprite(img, sprite_id, expected_size):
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
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to confirm availability per Pillow contract
    _ = ImageDraw

    sprites = {
        "fa-temple-stone-lotus-bud-seat": make_lotus_bud_seat(),
        "fa-temple-seedpod-incense-burner": make_seedpod_incense_burner(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()