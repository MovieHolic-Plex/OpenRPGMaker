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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def draw_line_px(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def draw_contact_ellipse(img, cx, cy, rx, ry, c_outer, c_inner):
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.58:
                px(img, x, y, c_inner)
            elif d <= 1.0:
                px(img, x, y, c_outer)


def draw_thimble_bin():
    """fa-giants-dented-thimble-bin: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cha = PAL["cha"]
    kuro = PAL["kuro"]
    shd = PAL["asphalt"]
    rng = random.Random(101)

    # 1. Soft opaque ground contact shadow under dented crown
    draw_contact_ellipse(img, 16.5, 28.3, 9.2, 2.3, shd[1], shd[0])

    # 2. Upright bronze thimble body standing mouth-up on its dented crown
    cx = 17.0
    body_bounds = {}
    for y in range(10, 29):
        if y <= 14:
            hw = 10.4 - (y - 10) * 0.20
        elif y <= 23:
            hw = 9.6 - (y - 14) * 0.22
        elif y == 24:
            hw = 7.4
        elif y == 25:
            hw = 6.9
        elif y == 26:
            hw = 6.1
        elif y == 27:
            hw = 4.9
        else:
            hw = 3.1

        xl = int(round(cx - hw))
        xr = int(round(cx + hw))

        # Asymmetry from the crushed/dented lower-right crown
        if 22 <= y <= 26:
            xr -= 1
        if y == 27:
            xr -= 2
        if y == 28:
            xl = 13
            xr = 18
        body_bounds[y] = (xl, xr, hw)

    def in_body(x, y):
        if y not in body_bounds:
            return False
        xl, xr, _ = body_bounds[y]
        return xl <= x <= xr

    base_idx_map = {}
    for y in range(10, 29):
        xl, xr, hw = body_bounds[y]
        for x in range(xl, xr + 1):
            is_edge = (
                x == xl
                or x == xr
                or (y == 28)
                or (not in_body(x, y + 1))
                or (not in_body(x - 1, y))
                or (not in_body(x + 1, y))
            )
            if is_edge and y >= 12:
                px(img, x, y, cha[0])
                continue

            nx = (x - cx) / max(1.0, hw)
            if nx < -0.78:
                idx = 3
            elif nx < -0.48:
                idx = 6
            elif nx < -0.16:
                idx = 5
            elif nx < 0.20:
                idx = 4
            elif nx < 0.54:
                idx = 3
            elif nx < 0.80:
                idx = 2
            else:
                idx = 1

            # Downward crown rounding near base
            if y >= 26:
                idx = max(1, idx - 1)
            if y == 27 and nx > 0.1:
                idx = max(1, idx - 1)

            base_idx_map[(x, y)] = idx
            px(img, x, y, cha[idx])

    # Decorative neck groove below the rolled collar
    for x in range(7, 27):
        nx = (x - cx) / 9.8
        if abs(nx) <= 0.92:
            yg = int(round(13.6 + 1.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if (x, yg) in base_idx_map:
                b = base_idx_map[(x, yg)]
                px(img, x, yg, cha[max(1, b - 2)])
            if (x, yg + 1) in base_idx_map:
                b = base_idx_map[(x, yg + 1)]
                px(img, x, yg + 1, cha[min(6, b + 1)])

    # Classic stamped thimble dimples (skipping the crushed lower-right crown dent)
    for row_i, y0 in enumerate([16, 19, 22]):
        offset_x = 9 + (row_i % 2) * 2
        for x0 in range(offset_x, 25, 3):
            xl, xr, _ = body_bounds.get(y0 + 1, (0, 0, 1))
            if x0 < xl + 2 or x0 + 1 > xr - 2:
                continue
            # Skip big dent area on lower-right crown
            dent_dist = ((x0 + 0.5 - 19.0) / 4.2) ** 2 + ((y0 + 0.5 - 23.8) / 3.4) ** 2
            if dent_dist <= 1.05:
                continue
            for dy in (0, 1):
                for dx in (0, 1):
                    xx, yy = x0 + dx, y0 + dy
                    if (xx, yy) not in base_idx_map:
                        continue
                    b = base_idx_map[(xx, yy)]
                    if dx == 0 and dy == 0:
                        c = cha[max(1, b - 2)]
                    elif dx == 1 and dy == 1:
                        c = cha[min(6, b + 1)]
                    else:
                        c = cha[max(1, b - 1)]
                    px(img, xx, yy, c)

    # Pronounced concave dent on the lower-right/front crown
    for y in range(20, 28):
        for x in range(14, 25):
            if (x, y) not in base_idx_map:
                continue
            dx = (x - 19.0) / 3.9
            dy = (y - 23.8) / 3.1
            d = dx * dx + dy * dy
            slope = dx * 0.72 + dy * 0.68
            if 0.88 <= d <= 1.32 and slope < -0.15:
                # Sharp outer top-left ridge crease catching light
                px(img, x, y, cha[min(6, base_idx_map[(x, y)] + 2)])
            elif d < 0.88:
                # Caved-in pocket: dark upper-left overhang, bright lower-right inner bounce
                if slope < -0.22:
                    px(img, x, y, cha[1])
                elif slope < 0.12:
                    px(img, x, y, cha[2])
                elif slope < 0.42:
                    px(img, x, y, cha[4])
                else:
                    px(img, x, y, cha[5])

    # Secondary small flatten-crimp dent on lower-left base
    for (xx, yy, sh) in [(11, 25, 2), (12, 25, 2), (11, 26, 4), (12, 26, 5), (13, 27, 4)]:
        if (xx, yy) in base_idx_map:
            px(img, xx, yy, cha[sh])

    # 3. Rolled bronze rim + front-left bent pouring lip
    rcx, rcy = 17.0, 8.8
    rx_out, ry_out = 11.2, 4.5
    rx_in, ry_in = 8.8, 3.1

    # Rolled front collar vertical thickness under front rim
    for y in range(9, 16):
        for x in range(5, 29):
            if y < rcy:
                continue
            d1 = ((x - rcx) / rx_out) ** 2 + ((y - 1.0 - rcy) / ry_out) ** 2
            d2 = ((x - rcx) / rx_out) ** 2 + ((y - 2.0 - rcy) / ry_out) ** 2
            d0 = ((x - rcx) / rx_out) ** 2 + ((y - rcy) / ry_out) ** 2
            if d0 > 1.0 and (d1 <= 1.0 or d2 <= 1.0):
                nx = (x - rcx) / rx_out
                if d2 <= 1.0 and d1 > 1.0:
                    # Under-collar shadow/outline edge
                    c = cha[0] if abs(nx) > 0.86 else cha[1]
                else:
                    if abs(nx) > 0.90:
                        c = cha[0]
                    elif nx < -0.35:
                        c = cha[6]
                    elif nx < 0.15:
                        c = cha[5]
                    elif nx < 0.55:
                        c = cha[3]
                    else:
                        c = cha[2]
                px(img, x, y, c)

    # Under-wall of bent pouring lip protruding to front-left (x=3..11, y=9..15)
    draw.polygon([(3, 11), (8, 8), (12, 13), (7, 15), (4, 13)], fill=cha[0])
    draw.polygon([(4, 11), (8, 9), (11, 13), (7, 14), (4, 12)], fill=cha[5])
    hline(img, 5, 8, 13, cha[6])
    hline(img, 6, 9, 14, cha[3])
    px(img, 4, 12, cha[6])
    px(img, 5, 12, cha[6])

    # Top plane of rim ellipse + inner bronze wall
    for y in range(3, 15):
        for x in range(5, 29):
            do = ((x - rcx) / rx_out) ** 2 + ((y - rcy) / ry_out) ** 2
            di = ((x - rcx) / rx_in) ** 2 + ((y - (rcy + 0.2)) / ry_in) ** 2
            if do <= 1.0:
                nx = (x - rcx) / rx_out
                ny = (y - rcy) / ry_out
                if do >= 0.84:
                    px(img, x, y, cha[0])
                elif di >= 1.0:
                    if nx + ny < -0.35:
                        px(img, x, y, cha[6])
                    elif nx < 0.0:
                        px(img, x, y, cha[5])
                    elif nx < 0.55:
                        px(img, x, y, cha[4])
                    else:
                        px(img, x, y, cha[3])
                else:
                    # Inner thimble throat wall before ore fill
                    if nx < -0.1:
                        px(img, x, y, cha[1])
                    elif nx < 0.4:
                        px(img, x, y, cha[2])
                    else:
                        px(img, x, y, cha[3])

    # Carve the V-shaped bent pouring lip channel into the front-left rim
    # Upper lip flange (x=3..9, y=8..11) and lower lip flange (x=3..11, y=11..14)
    draw.polygon([(3, 10), (9, 7), (10, 8), (4, 11)], fill=cha[6])
    draw_line_px(img, 3, 10, 8, 7, cha[0])
    px(img, 3, 11, cha[0])
    draw_line_px(img, 4, 10, 9, 8, cha[7])
    # Dark inner V-trough of pouring spout
    draw.polygon([(5, 11), (10, 8), (11, 11), (7, 12)], fill=cha[1])
    draw_line_px(img, 5, 11, 9, 9, cha[2])

    # 4. Angular black ore mound heaped above the back rim
    ore_chunks = [
        # (outline_poly, lit_top_left_poly, mid_poly, highlight_pts)
        (
            [(9, 8), (9, 4), (12, 3), (15, 5), (14, 8)],
            [(10, 7), (10, 4), (12, 4), (12, 6)],
            [(12, 4), (14, 5), (13, 7), (11, 7)],
            [(10, 4), (11, 4), (12, 4)],
        ),
        (
            [(13, 8), (14, 3), (17, 2), (20, 4), (19, 8)],
            [(14, 6), (15, 3), (17, 3), (16, 6)],
            [(17, 3), (19, 4), (18, 7), (16, 7)],
            [(15, 3), (16, 2), (16, 3)],
        ),
        (
            [(19, 9), (19, 4), (22, 3), (25, 5), (25, 9)],
            [(20, 7), (20, 4), (22, 4), (22, 6)],
            [(22, 4), (24, 5), (24, 8), (21, 8)],
            [(20, 4), (21, 4)],
        ),
        (
            [(7, 10), (7, 7), (10, 5), (13, 7), (12, 10)],
            [(8, 9), (8, 7), (10, 6), (10, 8)],
            [(10, 6), (12, 7), (11, 9), (9, 9)],
            [(8, 7), (9, 6), (10, 6)],
        ),
        (
            [(12, 11), (12, 6), (16, 5), (19, 7), (18, 11)],
            [(13, 9), (13, 7), (16, 6), (15, 9)],
            [(16, 6), (18, 7), (17, 10), (15, 10)],
            [(13, 7), (14, 6), (15, 6)],
        ),
        (
            [(18, 11), (19, 7), (23, 6), (26, 8), (24, 11)],
            [(19, 9), (20, 7), (22, 7), (21, 9)],
            [(22, 7), (25, 8), (23, 10), (21, 10)],
            [(20, 7), (21, 7)],
        ),
        # Front-left angular chunk sitting right behind the pouring lip channel
        (
            [(6, 11), (6, 9), (9, 8), (11, 9), (10, 11)],
            [(7, 10), (7, 9), (9, 8), (9, 10)],
            [(9, 9), (10, 9), (10, 10)],
            [(7, 9), (8, 8)],
        ),
        # Front-center & front-right chunks tucked behind front rim
        (
            [(10, 12), (11, 8), (14, 8), (16, 10), (15, 12)],
            [(11, 10), (12, 9), (14, 9), (13, 11)],
            [(14, 9), (15, 10), (14, 11)],
            [(12, 9), (13, 8)],
        ),
        (
            [(15, 12), (16, 9), (20, 8), (22, 10), (21, 12)],
            [(16, 10), (17, 9), (19, 9), (18, 11)],
            [(19, 9), (21, 10), (20, 11)],
            [(17, 9), (18, 9)],
        ),
    ]

    for poly_all, poly_lit, poly_mid, glints in ore_chunks:
        draw.polygon(poly_all, fill=kuro[0])
        # Inset dark shadow core
        inner_dark = [(x, y) for (x, y) in poly_all]
        draw.polygon(poly_mid, fill=kuro[1])
        # Shrink mid slightly toward top-left for mid-tone facet
        mid_shift = [(x, max(2, y - 1)) for (x, y) in poly_mid]
        draw.polygon(mid_shift, fill=kuro[2])
        draw.polygon(poly_lit, fill=kuro[3])
        # Upper half of lit facet gets kuro[4]
        if len(poly_lit) >= 3:
            draw.polygon(poly_lit[:3], fill=kuro[4])
        for gx, gy in glints:
            px(img, gx, gy, kuro[5])

    # Crisp dark facet crevices between major ore blocks
    for x0, y0, x1, y1 in [
        (13, 4, 12, 7),
        (19, 4, 18, 8),
        (11, 8, 16, 7),
        (17, 7, 21, 8),
        (15, 9, 16, 11),
    ]:
        draw_line_px(img, x0, y0, x1, y1, kuro[0])

    # Small random-seeded glint specks on sharp ore corners
    for _ in range(3):
        gx = rng.choice([11, 15, 20])
        gy = rng.choice([4, 6, 7])
        px(img, gx, gy, kuro[5])

    # 5. Re-establish front rim & lower pouring-lip flange cleanly in front of the ore
    for y in range(10, 15):
        for x in range(8, 28):
            if y < rcy + 1.1:
                continue
            do = ((x - rcx) / rx_out) ** 2 + ((y - rcy) / ry_out) ** 2
            di = ((x - rcx) / rx_in) ** 2 + ((y - (rcy + 0.2)) / ry_in) ** 2
            if di >= 0.96 and do <= 1.0:
                nx = (x - rcx) / rx_out
                if do >= 0.85:
                    px(img, x, y, cha[0])
                elif di <= 1.14:
                    px(img, x, y, cha[7] if nx < -0.15 else cha[5])
                else:
                    px(img, x, y, cha[6] if nx < -0.1 else (cha[4] if nx < 0.45 else cha[3]))

    # Lower pouring lip bright rim edge wrapping from front rim out to tip (x=4..11, y=11..13)
    draw_line_px(img, 4, 12, 10, 12, cha[6])
    px(img, 5, 12, cha[7])
    px(img, 6, 12, cha[7])
    px(img, 7, 12, cha[6])
    px(img, 3, 11, cha[0])
    px(img, 3, 12, cha[0])
    px(img, 4, 13, cha[0])

    return img


def draw_shield_handbarrow():
    """fa-shield-handbarrow: 48x32 px."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    steel = PAL["steel"]
    wood = PAL["wood"]
    brick = PAL["brick"]
    shd = PAL["asphalt"]

    # 1. Ground contact shadows under front wheel, barrow belly, and both resting oak handle ends
    draw_contact_ellipse(img, 8.0, 27.0, 4.6, 1.5, shd[1], shd[0])
    draw_contact_ellipse(img, 23.5, 26.2, 7.2, 1.4, shd[1], shd[0])
    draw_contact_ellipse(img, 42.5, 22.8, 3.6, 1.1, shd[1], shd[0])
    draw_contact_ellipse(img, 41.5, 28.0, 4.4, 1.2, shd[1], shd[0])

    # 2. Far oak fork (left) and far oak handle sloping down to ground behind iron rim (right)
    # Far front fork strut connecting wheel axle to upper-left underside of shield
    draw.polygon([(8, 17), (15, 14), (15, 17), (8, 19)], fill=wood[0])
    draw_line_px(img, 9, 17, 14, 15, wood[4])
    draw_line_px(img, 9, 18, 14, 16, wood[2])

    # Far oak handle emerging behind right iron rim (x=34..46, sloping to ground at y=22)
    for x in range(34, 46):
        yc = 14.8 + (x - 34) * (6.8 / 11.0)
        yt = int(round(yc - 1.3))
        yb = int(round(yc + 1.5))
        px(img, x, yt, wood[0])
        px(img, x, yt + 1, wood[5] if 37 <= x <= 42 else wood[4])
        if yt + 2 < yb:
            px(img, x, yt + 2, wood[2])
        px(img, x, yb, wood[0])
    # Rounded resting tip of far oak handle at x=46
    px(img, 46, 21, wood[0])
    px(img, 46, 22, wood[0])
    px(img, 45, 22, wood[2])

    # 3. Single front wheel in 3/4 view (x=2..14, y=11..27)
    wcx, wcy = 8.2, 19.0
    wrx, wry = 5.2, 7.6

    # Left-side 3D tire tread thickness (offset -1.2 px in X)
    for y in range(11, 28):
        for x in range(2, 14):
            d_shift = ((x + 1.1 - wcx) / wrx) ** 2 + ((y - wcy) / wry) ** 2
            if 0.60 <= d_shift <= 1.04:
                if d_shift >= 0.84 or x == 2:
                    px(img, x, y, steel[0])
                else:
                    px(img, x, y, steel[4] if y < 18 else (steel[2] if y < 23 else steel[1]))

    # Spokes inside wheel (leaving clean alpha=0 gaps between spokes)
    spoke_lines = [
        (8, 13, 8, 25),
        (4, 19, 12, 19),
        (5, 14, 11, 24),
        (5, 24, 11, 14),
    ]
    for x0, y0, x1, y1 in spoke_lines:
        draw_line_px(img, x0, y0, x1, y1, wood[0])
        draw_line_px(img, x0, y0 - 1, x1, y1 - 1, wood[0])
    for x0, y0, x1, y1 in spoke_lines:
        draw_line_px(img, x0, y0, x1, y1, wood[4])

    # Wheel wooden felloe + outer forged iron tire ring
    for y in range(11, 28):
        for x in range(2, 15):
            d = ((x - wcx) / wrx) ** 2 + ((y - wcy) / wry) ** 2
            nx = (x - wcx) / wrx
            ny = (y - wcy) / wry
            if 0.74 <= d <= 1.04:
                if d >= 0.88:
                    px(img, x, y, steel[0])
                else:
                    if nx + ny < -0.35:
                        px(img, x, y, steel[5])
                    elif nx + ny < 0.25:
                        px(img, x, y, steel[3])
                    else:
                        px(img, x, y, steel[2])
            elif 0.50 <= d < 0.74:
                if d < 0.58:
                    px(img, x, y, wood[0])
                else:
                    px(img, x, y, wood[5] if nx + ny < -0.2 else (wood[3] if ny < 0.4 else wood[2]))

    # Central wheel hub & iron axle band
    for y in range(17, 22):
        for x in range(6, 11):
            dh = ((x - 8.0) / 2.1) ** 2 + ((y - 19.0) / 2.2) ** 2
            if dh <= 1.0:
                if dh >= 0.68:
                    px(img, x, y, wood[0])
                else:
                    px(img, x, y, wood[5] if x <= 8 and y <= 19 else wood[3])
    px(img, 7, 19, steel[5])
    px(img, 8, 19, steel[3])
    px(img, 8, 20, steel[1])

    # 4. Oak cross-brace behind the shield + near front fork strut
    # Rear cross-brace tying the two oak handles together (x=36..40, y=17..24)
    draw.polygon([(38, 17), (40, 18), (38, 24), (36, 23)], fill=wood[0])
    draw_line_px(img, 38, 18, 37, 23, wood[4])
    draw_line_px(img, 39, 18, 38, 23, wood[2])

    # Near front fork arm from axle (7, 19) to lower-left cradle under shield (16, 22)
    draw.polygon([(7, 19), (16, 21), (16, 24), (7, 21)], fill=wood[0])
    draw_line_px(img, 8, 20, 15, 22, wood[5])
    draw_line_px(img, 8, 21, 15, 23, wood[3])
    # Iron axle bracket clamping fork to wheel hub
    px(img, 7, 19, steel[0])
    px(img, 7, 20, steel[5])
    px(img, 8, 20, steel[3])

    # 5. Curved convex lower belly of the inverted round shield + peeking iron boss underneath
    for x in range(14, 35):
        nx = (x - 24.0) / 10.5
        if abs(nx) <= 1.0:
            yb = int(round(20.5 + 3.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            for y in range(19, yb + 1):
                if y == yb or abs(nx) > 0.92:
                    px(img, x, y, brick[0])
                else:
                    if nx < -0.35:
                        c = brick[4]
                    elif nx < 0.15:
                        c = brick[3]
                    elif nx < 0.55:
                        c = brick[2]
                    else:
                        c = brick[1]
                    if y == yb - 1:
                        c = brick[max(1, brick.index(c) - 1)]
                    px(img, x, y, c)

    # Central exterior iron shield boss (umbo) peeking at the bottom of the shield belly
    for x in range(21, 27):
        px(img, x, 24, steel[4] if x <= 23 else steel[2])
        px(img, x, 25, steel[0])
    px(img, 20, 24, steel[0])
    px(img, 27, 24, steel[0])
    px(img, 22, 24, steel[5])

    # 6. Near oak handle emerging behind/under the iron rim and resting on the ground (x=31..45, y=19..28)
    for x in range(31, 45):
        yc = 20.0 + (x - 31) * (7.2 / 13.0)
        yt = int(round(yc - 1.6))
        yb = int(round(yc + 1.8))
        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                px(img, x, y, wood[0])
            elif y == yt + 1:
                px(img, x, y, wood[6] if 35 <= x <= 41 else wood[5])
            elif y == yt + 2:
                px(img, x, y, wood[4] if x <= 39 else wood[3])
            else:
                px(img, x, y, wood[2])
    # Carved oak handle end resting on ground at x=45, y=26..28
    for y in range(26, 29):
        px(img, 45, y, wood[0])
    px(img, 44, 27, wood[3])
    px(img, 44, 28, wood[0])

    # Small oak cradle block under front-left and front-right shield belly
    for bx in (15, 16, 30, 31):
        px(img, bx, 22, wood[4])
        px(img, bx, 23, wood[2])
        px(img, bx, 24, wood[0])

    # 7. Concave round shield bed + thick riveted iron rim (x=11..37, y=4..22)
    scx = 24.0
    rx_out, ry_out = 13.0, 8.1
    rx_in, ry_in = 10.3, 6.0

    def shield_cy(x):
        return 12.1 + 0.10 * (x - scx)

    # Front vertical lip thickness of the iron rim along bottom arc
    for y in range(12, 23):
        for x in range(11, 38):
            cy = shield_cy(x)
            if y <= cy:
                continue
            d0 = ((x - scx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
            d1 = ((x - scx) / rx_out) ** 2 + ((y - 1.0 - cy) / ry_out) ** 2
            d2 = ((x - scx) / rx_out) ** 2 + ((y - 2.0 - cy) / ry_out) ** 2
            if d0 > 1.0 and (d1 <= 1.0 or d2 <= 1.0):
                nx = (x - scx) / rx_out
                if d2 <= 1.0 and d1 > 1.0:
                    px(img, x, y, steel[0])
                else:
                    if abs(nx) > 0.90:
                        px(img, x, y, steel[0])
                    elif nx < -0.35:
                        px(img, x, y, steel[4])
                    elif nx < 0.25:
                        px(img, x, y, steel[3])
                    else:
                        px(img, x, y, steel[1])

    # Top face of iron rim + concave shield interior dish
    dish_idx_map = {}
    for y in range(3, 22):
        for x in range(11, 38):
            cy = shield_cy(x)
            do = ((x - scx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
            di = ((x - scx) / rx_in) ** 2 + ((y - (cy + 0.3)) / ry_in) ** 2
            if do > 1.0:
                continue

            nx = (x - scx) / rx_out
            ny = (y - cy) / ry_out

            if di >= 1.0:
                # Forged iron rim around shield perimeter
                if do >= 0.86:
                    px(img, x, y, steel[0])
                elif di <= 1.15:
                    px(img, x, y, steel[0] if (nx + ny < 0.1) else steel[1])
                else:
                    if nx + ny < -0.45:
                        px(img, x, y, steel[6])
                    elif nx + ny < 0.05:
                        px(img, x, y, steel[5])
                    elif nx + ny < 0.55:
                        px(img, x, y, steel[4])
                    else:
                        px(img, x, y, steel[2])
            else:
                # Concave bowl interior: inner top-left wall overhangs into shadow;
                # inner bottom-right bowl slopes up toward top-left light!
                ux = (x - scx) / rx_in
                uy = (y - (cy + 0.3)) / ry_in
                s = ux * 0.72 + uy * 0.78

                if di > 0.76 and (ux + uy) < -0.25:
                    idx = 0 if di > 0.88 else 1
                elif s < -0.52:
                    idx = 1
                elif s < -0.12:
                    idx = 2
                elif s < 0.30:
                    idx = 3
                elif s < 0.72:
                    idx = 4
                else:
                    idx = 5

                dish_idx_map[(x, y)] = idx
                px(img, x, y, brick[idx])

    # Curved concave plank seams sweeping downward across the shield hollow
    for seam_off in (-2.8, 0.2, 3.0):
        for x in range(14, 35):
            ux = (x - scx) / rx_in
            if abs(ux) < 0.96:
                ys = int(round(shield_cy(x) + 0.3 + seam_off + 1.3 * (1.0 - ux * ux)))
                if (x, ys) in dish_idx_map:
                    b = dish_idx_map[(x, ys)]
                    px(img, x, ys, brick[max(0, b - 1)])

    # Sunlit inner-bowl highlight sheen on bottom-right concave slope
    for (hx, hy) in [(28, 15), (29, 15), (30, 15), (27, 16), (28, 16), (29, 16)]:
        if (hx, hy) in dish_idx_map:
            px(img, hx, hy, brick[6])

    # Two internal iron grip/strap mounts riveted inside the shield back
    for sx in (18, 30):
        for sy_off in (-1, 0, 1):
            yy = int(round(shield_cy(sx) + sy_off))
            if (sx, yy) in dish_idx_map:
                px(img, sx, yy, steel[2] if sy_off == -1 else (steel[4] if sy_off == 0 else steel[1]))

    # Central sunken iron boss cavity (inverted umbo socket at center of concave dish)
    bcx, bcy = 24.0, 12.6
    for y in range(10, 16):
        for x in range(21, 28):
            db = ((x - bcx) / 2.7) ** 2 + ((y - bcy) / 1.8) ** 2
            if db <= 1.05:
                if db >= 0.68:
                    px(img, x, y, steel[0] if (x + y < 36) else steel[3])
                else:
                    # Concave metal socket: dark top-left, bright bottom-right
                    if (x - bcx) + (y - bcy) < -0.2:
                        px(img, x, y, steel[1])
                    elif (x - bcx) + (y - bcy) < 0.6:
                        px(img, x, y, steel[3])
                    else:
                        px(img, x, y, steel[5])

    # Rivets spaced evenly around the broad iron rim
    for i in range(10):
        ang = (2.0 * math.pi * i) / 10.0 + 0.25
        rx_p = int(round(scx + 11.6 * math.cos(ang)))
        ry_p = int(round(shield_cy(rx_p) + 7.0 * math.sin(ang)))
        px(img, rx_p, ry_p, steel[6])
        if math.sin(ang) > -0.2:
            px(img, rx_p + 1, ry_p, steel[1])

    return img


def draw_folded_spectacles():
    """fa-giants-folded-spectacles: 32x16 px."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    brass = PAL["yellow"]
    blue = PAL["blue"]
    shd = PAL["asphalt"]

    # 1. Ground contact shadows beneath angled lens bezels and bridge
    for x in range(3, 14):
        px(img, x, 14, shd[0] if 5 <= x <= 11 else shd[1])
    for x in range(5, 12):
        px(img, x, 15, shd[0] if 6 <= x <= 10 else shd[1])

    for x in range(18, 29):
        px(img, x, 12, shd[0] if 20 <= x <= 26 else shd[1])
    for x in range(20, 27):
        px(img, x, 13, shd[0] if 21 <= x <= 25 else shd[1])

    # Subtle shadow on ground directly beneath the raised high bridge
    px(img, 15, 11, shd[1])
    px(img, 16, 11, shd[1])

    # 2. One folded brass temple arm crossing the back from right hinge (x=29, y=5)
    # across behind the bridge to a curved ear-hook tip behind the left lens (x=4..7, y=2..5)
    for x in range(6, 30):
        if x >= 27:
            yc = 3.0 + (x - 26) * 0.75
        elif x >= 17:
            yc = 2.6
        else:
            yc = 2.6 + (17 - x) * 0.06
        yt = int(round(yc - 1.0))
        px(img, x, yt, brass[0])
        px(img, x, yt + 1, brass[5] if (9 <= x <= 13 or 20 <= x <= 24) else brass[4])
        px(img, x, yt + 2, brass[0])

    # Curved ear-piece hook tip at the left end of the folded arm (x=4..6, y=3..5)
    px(img, 5, 2, brass[0])
    px(img, 4, 3, brass[0])
    px(img, 5, 3, brass[4])
    px(img, 6, 3, brass[3])
    px(img, 4, 4, brass[0])
    px(img, 5, 4, brass[2])
    px(img, 6, 4, brass[0])
    px(img, 5, 5, brass[0])

    # 3. Helper to draw each angled lens-down chunky giant brass bezel + broad blue oval
    def draw_lens_unit(cx, cy):
        rx_o, ry_o = 6.4, 3.4
        rx_i, ry_i = 4.6, 2.2

        # Chunky 2px front vertical brass bezel wall (3/4 top-down depth)
        for y in range(int(cy), int(cy + ry_o + 3)):
            for x in range(int(cx - rx_o - 1), int(cx + rx_o + 2)):
                d0 = ((x - cx) / rx_o) ** 2 + ((y - cy) / ry_o) ** 2
                d1 = ((x - cx) / rx_o) ** 2 + ((y - 1.0 - cy) / ry_o) ** 2
                d2 = ((x - cx) / rx_o) ** 2 + ((y - 2.0 - cy) / ry_o) ** 2
                if d0 > 1.0 and (d1 <= 1.0 or d2 <= 1.0):
                    nx = (x - cx) / rx_o
                    if d2 <= 1.0 and d1 > 1.0:
                        px(img, x, y, brass[0])
                    else:
                        if abs(nx) >= 0.86:
                            px(img, x, y, brass[0])
                        elif nx < -0.30:
                            px(img, x, y, brass[3])
                        elif nx < 0.25:
                            px(img, x, y, brass[2])
                        else:
                            px(img, x, y, brass[1])

        # Top plane of brass rim + broad blue oval lens
        for y in range(int(cy - ry_o - 1), int(cy + ry_o + 2)):
            for x in range(int(cx - rx_o - 1), int(cx + rx_o + 2)):
                do = ((x - cx) / rx_o) ** 2 + ((y - cy) / ry_o) ** 2
                di = ((x - cx) / rx_i) ** 2 + ((y - cy) / ry_i) ** 2
                if do > 1.0:
                    continue
                nx = (x - cx) / rx_o
                ny = (y - cy) / ry_o
                if di >= 1.0:
                    if do >= 0.76:
                        px(img, x, y, brass[0])
                    else:
                        if nx + ny < -0.45:
                            px(img, x, y, brass[5])
                        elif nx + ny < 0.15:
                            px(img, x, y, brass[4])
                        elif nx < 0.45:
                            px(img, x, y, brass[3])
                        else:
                            px(img, x, y, brass[2])
                else:
                    # Broad blue glass oval lying lens-down
                    ux = (x - cx) / rx_i
                    uy = (y - cy) / ry_i
                    if di >= 0.72 and (ux + uy < -0.15 or di >= 0.86):
                        c = blue[0] if (ux + uy < -0.1) else blue[1]
                    elif ux + uy < -0.25:
                        c = blue[3]
                    elif ux + uy < 0.35:
                        c = blue[4] if (ux < 0.1) else blue[3]
                    elif ux + uy < 0.85:
                        c = blue[2]
                    else:
                        c = blue[1]
                    px(img, x, y, c)

        # Crisp diagonal specular glass highlight across each broad blue oval
        cx_i = int(round(cx))
        cy_i = int(round(cy))
        px(img, cx_i - 2, cy_i - 1, blue[5])
        px(img, cx_i - 1, cy_i - 1, blue[5])
        px(img, cx_i - 2, cy_i, blue[5])
        px(img, cx_i - 1, cy_i, blue[4])
        px(img, cx_i + 1, cy_i - 1, blue[4])

    # Right lens (slightly higher/further back) & Left lens (closer/lower-left)
    draw_lens_unit(23.0, 6.8)
    draw_lens_unit(8.0, 8.8)

    # Outer brass hinge blocks on left (x=1..2) and right (x=29..30, joining folded arm)
    for hy, hc in [(7, brass[0]), (8, brass[5]), (9, brass[3]), (10, brass[0])]:
        px(img, 1, hy, brass[0])
        px(img, 2, hy, hc)

    for hy, hc in [(4, brass[0]), (5, brass[4]), (6, brass[3]), (7, brass[1]), (8, brass[0])]:
        px(img, 29, hy, hc)
        px(img, 30, hy, brass[0])

    # 4. High arched brass bridge rising up between the two broad blue ovals (x=13..18, y=2..10)
    # Arch peak rises to y=2..5 in front of the folded arm, leaving open air/shadow underneath at y=6..10
    px(img, 15, 2, brass[0])
    px(img, 16, 2, brass[0])

    px(img, 14, 3, brass[0])
    px(img, 15, 3, brass[5])
    px(img, 16, 3, brass[4])
    px(img, 17, 3, brass[0])

    px(img, 13, 4, brass[0])
    px(img, 14, 4, brass[5])
    px(img, 15, 4, brass[3])
    px(img, 16, 4, brass[2])
    px(img, 17, 4, brass[4])
    px(img, 18, 4, brass[0])

    # Under-arch outline at peak + descending bridge legs soldering into inner rims
    px(img, 15, 5, brass[0])
    px(img, 16, 5, brass[0])

    # Left bridge leg descending to left inner rim (x=13..14, y=5..9)
    px(img, 13, 5, brass[0])
    px(img, 14, 5, brass[4])
    px(img, 13, 6, brass[4])
    px(img, 14, 6, brass[2])
    px(img, 13, 7, brass[4])
    px(img, 14, 7, brass[1])
    px(img, 14, 8, brass[0])

    # Right bridge leg descending to right inner rim (x=17..18, y=5..8)
    px(img, 17, 5, brass[3])
    px(img, 18, 5, brass[2])
    px(img, 17, 6, brass[2])
    px(img, 18, 6, brass[3])
    px(img, 17, 7, brass[0])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in locked palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-giants-dented-thimble-bin", (32, 32), draw_thimble_bin()),
        ("fa-shield-handbarrow", (48, 32), draw_shield_handbarrow()),
        ("fa-giants-folded-spectacles", (32, 16), draw_folded_spectacles()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()