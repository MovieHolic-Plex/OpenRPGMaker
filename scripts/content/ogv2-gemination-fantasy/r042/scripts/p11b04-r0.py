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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for ramp in PALETTE.values()
    for c in ramp
}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def dist_to_segment(px, py, ax, ay, bx, by, ra, rb):
    vx = bx - ax
    vy = by - ay
    wx = px - ax
    wy = py - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        t = 0.0
    else:
        t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    cx = ax + t * vx
    cy = ay + t * vy
    dx = px - cx
    dy = py - cy
    d = math.hypot(dx, dy)
    r = ra + t * (rb - ra)
    return d, r, dx, dy


def min_strand_hit(px, py, pts):
    best_margin = -999.0
    best_info = None
    for i in range(len(pts) - 1):
        ax, ay, ra = pts[i]
        bx, by, rb = pts[i + 1]
        d, r, dx, dy = dist_to_segment(px, py, ax, ay, bx, by, ra, rb)
        margin = r - d
        if margin > best_margin:
            best_margin = margin
            best_info = (d, r, dx, dy)
    return best_margin, best_info


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: palette violation RGB({r},{g},{b}) at ({x}, {y})"
                )


def draw_pretzel_chair():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cedar = RAMP["cedar"]
    pretzel = RAMP["floorwood"]
    red = RAMP["red"]
    cream = RAMP["cream"]
    pavement = RAMP["pavement"]
    asphalt = RAMP["asphalt"]

    # 1. Soft opaque contact shadows under each of the four straight legs
    foot_shadows = [
        (8, 41, 12, 42),
        (19, 41, 23, 42),
        (2, 45, 7, 46),
        (24, 45, 29, 46),
    ]
    for x0, y0, x1, y1 in foot_shadows:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and y == y0:
                    continue
                is_edge = (x in (x0, x1)) or (y == y1 and (x <= x0 + 1 or x >= x1 - 1))
                put_px(img, x, y, pavement[1] if is_edge else asphalt[0])

    # 2. Rear straight wooden legs (x=9..11 and x=20..22, y=34..41)
    for y in range(34, 42):
        # Rear-left leg
        put_px(img, 9, y, cedar[0])
        put_px(img, 11, y, cedar[0])
        if y == 41:
            put_px(img, 10, y, cedar[0])
        elif y <= 36:
            put_px(img, 10, y, cedar[1])
        else:
            put_px(img, 10, y, cedar[3] if y < 40 else cedar[2])

        # Rear-right leg (shaded slightly darker from top-left light)
        put_px(img, 20, y, cedar[0])
        put_px(img, 22, y, cedar[0])
        if y == 41:
            put_px(img, 21, y, cedar[0])
        elif y <= 36:
            put_px(img, 21, y, cedar[1])
        else:
            put_px(img, 21, y, cedar[2])

    # Rear vertical chair stiles anchoring the pretzel backrest to the seat (y=19..24)
    for y in range(19, 25):
        put_px(img, 8, y, cedar[0])
        put_px(img, 9, y, cedar[4])
        put_px(img, 10, y, cedar[3])
        put_px(img, 11, y, cedar[0])

        put_px(img, 20, y, cedar[0])
        put_px(img, 21, y, cedar[3])
        put_px(img, 22, y, cedar[2])
        put_px(img, 23, y, cedar[0])

    # 3. Front straight wooden legs (x=3..6 and x=25..28, y=34..45)
    for y in range(34, 46):
        # Front-left leg
        put_px(img, 3, y, cedar[0])
        put_px(img, 6, y, cedar[0])
        if y == 45:
            put_px(img, 4, y, cedar[0])
            put_px(img, 5, y, cedar[0])
        elif y == 35:
            put_px(img, 4, y, cedar[3])
            put_px(img, 5, y, cedar[2])
        else:
            put_px(img, 4, y, cedar[5] if y < 43 else cedar[4])
            put_px(img, 5, y, cedar[3] if y in (39, 43) else cedar[4])

        # Front-right leg
        put_px(img, 25, y, cedar[0])
        put_px(img, 28, y, cedar[0])
        if y == 45:
            put_px(img, 26, y, cedar[0])
            put_px(img, 27, y, cedar[0])
        elif y == 35:
            put_px(img, 26, y, cedar[2])
            put_px(img, 27, y, cedar[1])
        else:
            put_px(img, 26, y, cedar[4] if y < 42 else cedar[3])
            put_px(img, 27, y, cedar[1] if y in (40, 44) else cedar[2])

    # 4. Wooden chair seat in 3/4 top-down perspective (y=23..35)
    for y in range(23, 33):
        t = (y - 23) / 9.0
        half_w = int(round(8.5 + t * 5.0))
        if y == 32:
            half_w = 13
        x_left = 15 - half_w
        x_right = 16 + half_w
        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right or y == 23:
                put_px(img, x, y, cedar[0])
            elif y == 32:
                put_px(img, x, y, cedar[6] if x < 14 else (cedar[5] if x < 23 else cedar[4]))
            else:
                if (y in (26, 29)) and (x_left + 2 <= x <= x_right - 2):
                    col = cedar[4] if x < 14 else cedar[3]
                else:
                    col = cedar[5] if x < 14 else (cedar[4] if x < 23 else cedar[3])
                put_px(img, x, y, col)

    # Wooden seat front apron / thickness face (y=33..35, x=3..28)
    for x in range(3, 29):
        if x in (3, 28):
            put_px(img, x, 33, cedar[0])
            put_px(img, x, 34, cedar[0])
            put_px(img, x, 35, cedar[0])
        else:
            put_px(img, x, 33, cedar[4] if x < 12 else (cedar[3] if x < 22 else cedar[2]))
            put_px(img, x, 34, cedar[2] if x < 16 else cedar[1])
            put_px(img, x, 35, cedar[0])

    # Subtle cushion contact shadow on right/front of wooden seat top
    for y in range(25, 33):
        for x in range(6, 27):
            dx = (x + 0.5 - 16.3) / 9.6
            dy = (y + 0.5 - 28.6) / 4.2
            if dx * dx + dy * dy <= 1.0 and y <= 31:
                if img.getpixel((x, y)) != cedar[0]:
                    put_px(img, x, y, cedar[2])

    # 5. Plump round seat cushion (3/4 top ellipse + side bolster, y=23..33)
    c_top = set()
    c_bolster = set()
    for y in range(22, 35):
        for x in range(4, 28):
            xm = min(x, 31 - x)
            dx = (xm + 0.5 - 15.5) / 9.2
            dy_top = (y + 0.5 - 27.0) / 4.1
            dy_bot = (y + 0.5 - 28.9) / 4.1
            if dx * dx + dy_top * dy_top <= 1.0:
                c_top.add((x, y))
            if dx * dx + dy_bot * dy_bot <= 1.0 or (
                abs(dx) <= 1.0 and 27.0 <= y + 0.5 <= 28.9
            ):
                c_bolster.add((x, y))

    c_union = c_top | c_bolster
    for x, y in c_union:
        is_outline = any(
            (x + ox, y + oy) not in c_union for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            put_px(img, x, y, red[0])
        elif (x, y) in c_top:
            # Check if lower rim seam between top cushion plane and front bolster
            if (x, y + 1) not in c_top and (x, y + 1) in c_union:
                put_px(img, x, y, red[4] if x < 16 else red[2])
            else:
                lx = (x - 11.5) / 8.0
                ly = (y - 25.0) / 3.8
                ld = math.hypot(lx, ly)
                if ld < 0.48:
                    col = red[5]
                elif ld < 1.05:
                    col = red[4]
                elif ld < 1.65:
                    col = red[3]
                else:
                    col = red[2]
                put_px(img, x, y, col)
        else:
            put_px(img, x, y, red[2] if x < 14 else red[1])

    # Central cushion button tuft
    put_px(img, 15, 27, cream[5])
    put_px(img, 16, 27, red[1])
    for tx, ty in ((14, 26), (17, 26), (14, 28), (17, 28), (15, 28)):
        put_px(img, tx, ty, red[2])

    # 6. Big brown baked pretzel backrest (y=2..22, x=2..29)
    # Strand 1: Outer lobes + bottom arch
    outer_loop = [
        (9.0, 4.3, 2.15),
        (6.0, 5.4, 2.18),
        (4.3, 8.6, 2.18),
        (4.3, 12.6, 2.18),
        (6.2, 16.5, 2.12),
        (10.0, 19.7, 2.08),
        (15.5, 20.5, 2.08),
        (21.0, 19.7, 2.08),
        (24.8, 16.5, 2.12),
        (26.7, 12.6, 2.18),
        (26.7, 8.6, 2.18),
        (25.0, 5.4, 2.18),
        (22.0, 4.3, 2.15),
    ]
    # Strand 2: Right lobe down-left through twist to left resting dough tip
    strand_rl = [
        (22.0, 4.3, 2.12),
        (18.5, 5.6, 2.02),
        (16.5, 8.3, 1.95),
        (15.5, 11.4, 1.92),
        (11.3, 14.5, 1.88),
        (6.4, 17.3, 1.72),
    ]
    # Strand 3: Left lobe down-right OVER twist to right resting dough tip
    strand_lr = [
        (9.0, 4.3, 2.12),
        (12.5, 5.6, 2.02),
        (14.5, 8.3, 1.95),
        (15.5, 11.4, 1.92),
        (19.7, 14.5, 1.88),
        (24.6, 17.3, 1.72),
    ]

    front_mask = set()
    pixel_info = {}
    s_rl_mask = set()
    s_lr_mask = set()
    outer_mask = set()

    for y in range(1, 24):
        for x in range(1, 31):
            px, py = x + 0.5, y + 0.5
            # Evaluate symmetric mask using mirrored x around 15.5
            px_sym = min(x, 31 - x) + 0.5
            m_sym_1, _ = min_strand_hit(px_sym, py, outer_loop)
            m_sym_2, _ = min_strand_hit(px_sym, py, strand_rl)
            m_sym_3, _ = min_strand_hit(px_sym, py, strand_lr)
            if max(m_sym_1, m_sym_2, m_sym_3) >= 0.0:
                front_mask.add((x, y))

            # Actual directional normal & layer ownership at (px, py)
            m1, info1 = min_strand_hit(px, py, outer_loop)
            m2, info2 = min_strand_hit(px, py, strand_rl)
            m3, info3 = min_strand_hit(px, py, strand_lr)
            if m1 >= 0.0:
                outer_mask.add((x, y))
            if m2 >= 0.0:
                s_rl_mask.add((x, y))
            if m3 >= 0.0:
                s_lr_mask.add((x, y))

            # Topmost visible strand determines cylindrical normal
            if m3 >= 0.0:
                pixel_info[(x, y)] = (3, info3)
            elif m2 >= 0.0:
                pixel_info[(x, y)] = (2, info2)
            elif m1 >= 0.0:
                pixel_info[(x, y)] = (1, info1)

    # Add 1px vertical 3/4 slab thickness behind the pretzel dough
    back_mask = {(x, y + 1) for (x, y) in front_mask if y + 1 <= 22}
    total_pretzel = front_mask | back_mask

    for x, y in total_pretzel:
        is_outline = any(
            (x + ox, y + oy) not in total_pretzel
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            put_px(img, x, y, pretzel[0])
            continue

        if (x, y) not in front_mask:
            put_px(img, x, y, pretzel[1])
            continue

        layer_id, info = pixel_info.get((x, y), (1, (0.0, 2.0, 0.0, -1.0)))
        d, r, dx, dy = info

        # Over-under knot creases for braided pretzel readability
        # 1) Strand LR crossing OVER Strand RL in center knot
        if (
            layer_id == 3
            and 9 <= y <= 14
            and 12 <= x <= 19
            and any((x + ox, y + oy) not in s_lr_mask and (x + ox, y + oy) in s_rl_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        ):
            put_px(img, x, y, pretzel[0])
            continue

        # 2) Both dough ends resting OVER bottom outer arch at left & right
        if (
            layer_id == 2
            and 15 <= y <= 19
            and x <= 9
            and any((x + ox, y + oy) not in s_rl_mask and (x + ox, y + oy) in outer_mask for ox, oy in ((-1, 0), (0, 1), (1, 0)))
        ):
            put_px(img, x, y, pretzel[0])
            continue
        if (
            layer_id == 3
            and 15 <= y <= 19
            and x >= 22
            and any((x + ox, y + oy) not in s_lr_mask and (x + ox, y + oy) in outer_mask for ox, oy in ((-1, 0), (0, 1), (1, 0)))
        ):
            put_px(img, x, y, pretzel[0])
            continue

        nx = dx / max(r, 0.01)
        ny = dy / max(r, 0.01)
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
        # Top-left directional light + strong top-plane bias for 3/4 view
        light = (-0.48 * nx) + (-0.68 * ny) + (0.55 * nz)
        if x > 18:
            light -= 0.08

        if light > 0.78:
            col = pretzel[5]
        elif light > 0.52:
            col = pretzel[4]
        elif light > 0.25:
            col = pretzel[3]
        elif light > 0.0:
            col = pretzel[2]
        else:
            col = pretzel[1]
        put_px(img, x, y, col)

    # Coarse white/cream pretzel salt crystals placed strictly on interior dough
    rng = random.Random(1337)
    salt_candidates = [
        (8, 3),
        (11, 5),
        (4, 8),
        (5, 13),
        (15, 11),
        (13, 19),
        (18, 20),
        (21, 4),
        (24, 5),
        (26, 9),
        (25, 14),
        (11, 14),
        (20, 14),
    ]
    for sx, sy in salt_candidates:
        if (sx, sy) in front_mask:
            curr = img.getpixel((sx, sy))
            if curr != pretzel[0]:
                put_px(img, sx, sy, cream[6] if rng.random() > 0.3 else cream[5])

    return img


def draw_bowler_nest():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    kuro = RAMP["kuro"]
    aka = RAMP["aka"]
    cream = RAMP["cream"]
    red = RAMP["red"]
    pavement = RAMP["pavement"]
    asphalt = RAMP["asphalt"]

    # 1. Soft opaque ground contact shadow under the small round box (y=13..15)
    put_px(img, 4, 13, pavement[1])
    put_px(img, 27, 13, pavement[1])
    put_px(img, 5, 14, pavement[0])
    put_px(img, 26, 14, pavement[0])
    for x in range(6, 26):
        if x in (6, 7, 24, 25):
            put_px(img, x, 15, pavement[0])
        else:
            put_px(img, x, 15, asphalt[0])

    # 2. Small round hatbox in 3/4 top-down view (x=4..27, y=9..14)
    # Visible elliptical top surface back rim & side wings (y=9..10)
    for x in (6, 7, 24, 25):
        put_px(img, x, 9, cream[0])
    put_px(img, 5, 10, cream[0])
    put_px(img, 6, 10, cream[6])
    put_px(img, 7, 10, cream[5])
    put_px(img, 24, 10, cream[3])
    put_px(img, 25, 10, cream[3])
    put_px(img, 26, 10, cream[0])

    # Continuous visible front crescent of the round box's top lid plane (y=11)
    put_px(img, 4, 11, cream[0])
    put_px(img, 27, 11, cream[0])
    for x in range(5, 27):
        if x < 12:
            col = cream[6]
        elif x < 19:
            col = cream[5]
        elif x < 24:
            col = cream[4]
        else:
            col = cream[3]
        put_px(img, x, 11, col)

    # Round box overhanging lid trim band in crimson (y=12)
    put_px(img, 4, 12, red[0])
    put_px(img, 27, 12, red[0])
    for x in range(5, 27):
        if x < 11:
            col = red[4]
        elif x < 18:
            col = red[3]
        elif x < 23:
            col = red[2]
        else:
            col = red[1]
        put_px(img, x, 12, col)

    # Curved cylindrical front wall of the small round box with stripe detail (y=13)
    put_px(img, 5, 13, cream[0])
    put_px(img, 26, 13, cream[0])
    for x in range(6, 26):
        is_stripe = (x in (8, 12, 16, 20, 23))
        if x < 11:
            col = cream[3] if is_stripe else cream[5]
        elif x < 18:
            col = cream[2] if is_stripe else cream[4]
        elif x < 23:
            col = cream[2] if is_stripe else cream[3]
        else:
            col = cream[1] if is_stripe else cream[2]
        put_px(img, x, 13, col)

    # Curved bottom outline of the round box (y=14)
    for x in range(6, 26):
        put_px(img, x, 14, cream[0])

    # 3. Three round black bowler hats stacked inside each other (y=0..10)
    # Top bowler hat dome crown (y=0..4, x=9..22)
    for x in range(12, 20):
        put_px(img, x, 0, kuro[0])

    # Row y=1 (top-plane dome curvature & top-left felt sheen)
    put_px(img, 10, 1, kuro[0])
    put_px(img, 11, 1, kuro[0])
    put_px(img, 12, 1, kuro[5])
    put_px(img, 13, 1, kuro[6])
    put_px(img, 14, 1, kuro[6])
    put_px(img, 15, 1, kuro[5])
    put_px(img, 16, 1, kuro[4])
    put_px(img, 17, 1, kuro[3])
    put_px(img, 18, 1, kuro[2])
    put_px(img, 19, 1, kuro[1])
    put_px(img, 20, 1, kuro[0])
    put_px(img, 21, 1, kuro[0])

    # Row y=2 (round dome crown body)
    put_px(img, 9, 2, kuro[0])
    put_px(img, 10, 2, kuro[4])
    put_px(img, 11, 2, kuro[6])
    put_px(img, 12, 2, kuro[7])
    put_px(img, 13, 2, kuro[6])
    put_px(img, 14, 2, kuro[5])
    put_px(img, 15, 2, kuro[4])
    put_px(img, 16, 2, kuro[3])
    put_px(img, 17, 2, kuro[3])
    put_px(img, 18, 2, kuro[2])
    put_px(img, 19, 2, kuro[2])
    put_px(img, 20, 2, kuro[1])
    put_px(img, 21, 2, kuro[1])
    put_px(img, 22, 2, kuro[0])

    # Row y=3 (lower dome crown + top outline of upturned curled Brim #1 tips)
    put_px(img, 6, 3, kuro[0])
    put_px(img, 7, 3, kuro[0])
    put_px(img, 9, 3, kuro[0])
    put_px(img, 10, 3, kuro[3])
    put_px(img, 11, 3, kuro[5])
    put_px(img, 12, 3, kuro[5])
    put_px(img, 13, 3, kuro[4])
    put_px(img, 14, 3, kuro[4])
    put_px(img, 15, 3, kuro[3])
    put_px(img, 16, 3, kuro[2])
    put_px(img, 17, 3, kuro[2])
    put_px(img, 18, 3, kuro[2])
    put_px(img, 19, 3, kuro[1])
    put_px(img, 20, 3, kuro[1])
    put_px(img, 21, 3, kuro[1])
    put_px(img, 22, 3, kuro[0])
    put_px(img, 24, 3, kuro[0])
    put_px(img, 25, 3, kuro[0])

    # Row y=4 (Hat #1 ribbon band + upturned curled ends of Brim #1)
    put_px(img, 5, 4, kuro[0])
    put_px(img, 6, 4, kuro[6])
    put_px(img, 7, 4, kuro[3])
    put_px(img, 8, 4, kuro[0])
    put_px(img, 9, 4, kuro[0])
    for x in range(10, 22):
        if x < 14:
            rcol = aka[4] if x in (11, 12) else aka[3]
        elif x < 18:
            rcol = aka[2]
        else:
            rcol = aka[1]
        put_px(img, x, 4, rcol)
    put_px(img, 22, 4, kuro[0])
    put_px(img, 23, 4, kuro[0])
    put_px(img, 24, 4, kuro[2])
    put_px(img, 25, 4, kuro[4])
    put_px(img, 26, 4, kuro[0])

    # Helper to draw each of the 3 stacked short curled brims (front rows y=5, 7, 9)
    brim_rows = [5, 7, 9]
    for idx, by in enumerate(brim_rows):
        # Upturned outer curl tips for next hat or current hat framing
        if idx > 0:
            # Upturned curl tips at y = by - 1 (y=6 for Hat #2, y=8 for Hat #3)
            ty = by - 1
            put_px(img, 5, ty, kuro[0])
            put_px(img, 6, ty, kuro[6])
            put_px(img, 7, ty, kuro[0])
            # Nested hat crown/ribbon peek under upper brim (x=8..23 at y=ty)
            for x in range(8, 24):
                if x in (8, 9, 22, 23):
                    put_px(img, x, ty, kuro[0])
                elif 11 <= x <= 14:
                    put_px(img, x, ty, aka[2])
                elif 10 <= x <= 16:
                    put_px(img, x, ty, aka[1])
                else:
                    put_px(img, x, ty, kuro[0])
            put_px(img, 24, ty, kuro[0])
            put_px(img, 25, ty, kuro[4])
            put_px(img, 26, ty, kuro[0])

        # Lit front curled brim curve at y = by
        put_px(img, 6, by, kuro[0])
        put_px(img, 7, by, kuro[5])
        for x in range(8, 24):
            if x < 11:
                bcol = kuro[5]
            elif x < 15:
                bcol = kuro[6]
            elif x < 19:
                bcol = kuro[4]
            elif x < 22:
                bcol = kuro[3]
            else:
                bcol = kuro[2]
            put_px(img, x, by, bcol)
        put_px(img, 24, by, kuro[3])
        put_px(img, 25, by, kuro[0])

    # Bottom outline of Hat #3 resting cleanly on the round box's top plane (y=10, x=7..24)
    for x in range(7, 25):
        put_px(img, x, 10, kuro[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-pretzel-chair", (32, 48), draw_pretzel_chair()),
        ("fa-market-bowler-nest", (32, 16), draw_bowler_nest()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()