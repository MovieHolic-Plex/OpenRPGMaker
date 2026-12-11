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
ALLOWED_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def is_boundary(pt, pts):
    x, y = pt
    return (
        (x - 1, y) not in pts
        or (x + 1, y) not in pts
        or (x, y - 1) not in pts
        or (x, y + 1) not in pts
    )


def dist_point_to_segment(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    seg_len2 = vx * vx + vy * vy
    if seg_len2 <= 1e-9:
        return math.hypot(px - ax, py - ay), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / seg_len2))
    proj_x = ax + t * vx
    proj_y = ay + t * vy
    return math.hypot(px - proj_x, py - proj_y), t


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color {(r, g, b)} at ({x},{y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_berry_4(img, x0, y0, shaded=False):
    navy = PAL["navy"]
    outline = [
        (x0 + 1, y0),
        (x0 + 2, y0),
        (x0, y0 + 1),
        (x0 + 3, y0 + 1),
        (x0, y0 + 2),
        (x0 + 3, y0 + 2),
        (x0 + 1, y0 + 3),
        (x0 + 2, y0 + 3),
    ]
    for px, py in outline:
        put(img, px, py, navy[0])
    if shaded:
        put(img, x0 + 1, y0 + 1, navy[4])
        put(img, x0 + 2, y0 + 1, navy[3])
        put(img, x0 + 1, y0 + 2, navy[2])
        put(img, x0 + 2, y0 + 2, navy[1])
    else:
        put(img, x0 + 1, y0 + 1, navy[5])
        put(img, x0 + 2, y0 + 1, navy[4])
        put(img, x0 + 1, y0 + 2, navy[3])
        put(img, x0 + 2, y0 + 2, navy[2])


def draw_berry_5(img, x0, y0):
    navy = PAL["navy"]
    mask = set()
    for dy in range(5):
        for dx in range(5):
            if (dx in (0, 4)) and (dy in (0, 4)):
                continue
            mask.add((x0 + dx, y0 + dy))
    for pt in mask:
        if is_boundary(pt, mask):
            put(img, pt[0], pt[1], navy[0])
    put(img, x0 + 1, y0 + 1, navy[5])
    put(img, x0 + 2, y0 + 1, navy[4])
    put(img, x0 + 3, y0 + 1, navy[3])
    put(img, x0 + 1, y0 + 2, navy[4])
    put(img, x0 + 2, y0 + 2, navy[3])
    put(img, x0 + 3, y0 + 2, navy[2])
    put(img, x0 + 1, y0 + 3, navy[3])
    put(img, x0 + 2, y0 + 3, navy[2])
    put(img, x0 + 3, y0 + 3, navy[1])


def draw_leaf(img, interior_colors):
    fol = PAL["foliage"]
    interior_pts = set(interior_colors.keys())
    all_pts = set(interior_pts)
    for x, y in interior_pts:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            all_pts.add((x + dx, y + dy))
    for x, y in all_pts:
        if (x, y) not in interior_pts:
            put(img, x, y, fol[0])
    for (x, y), col in interior_colors.items():
        put(img, x, y, col)


def build_bilberry_sack():
    # Exact required dimensions for fa-hillside-berry-bilberry-sack: 32x16
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    fol = PAL["foliage"]
    cedar = PAL["cedar"]

    # 1. Hillside grass cushion and soft opaque contact shadow underneath sack and spilled berries
    grass_pts = set()
    grass_rows = {
        9: [(23, 26)],
        10: [(18, 28)],
        11: [(13, 30)],
        12: [(9, 30)],
        13: [(4, 30)],
        14: [(6, 29)],
        15: [(11, 16), (18, 24), (26, 28)],
    }
    for y, spans in grass_rows.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                grass_pts.add((x, y))
    # Upward grass blade tufts at outer edges
    grass_pts.update([(9, 11), (28, 9), (30, 10)])

    for x, y in grass_pts:
        if is_boundary((x, y), grass_pts):
            put(img, x, y, fol[0])
        else:
            if x <= 12:
                # Contact shadow under sack and left turf transition
                put(img, x, y, fol[1] if x >= 9 else fol[0])
            elif 13 <= x <= 25 and 11 <= y <= 13:
                # Contact shadow directly beneath the spilled bilberries
                put(img, x, y, fol[1])
            else:
                shade = fol[4] if (x + y) % 2 == 0 else fol[3]
                put(img, x, y, shade)

    # Crisp lit grass blade accents on the outer turf
    for bx, by, idx in [
        (10, 12, 4),
        (11, 13, 3),
        (25, 10, 4),
        (27, 10, 5),
        (28, 11, 4),
        (29, 12, 5),
        (28, 13, 4),
        (20, 14, 4),
        (22, 14, 3),
    ]:
        put(img, bx, by, fol[idx])

    # Soft dark burlap contact shadow right under sack belly
    for sx in range(4, 12):
        put(img, sx, 13, cedar[0])

    # 2. Tipped burlap sack lying on its side (left), pinched ear on far left, rolled open mouth (front-right)
    sack_rows = {
        1: (7, 12),
        2: (5, 17),
        3: (4, 18),
        4: (3, 19),
        5: (1, 19),
        6: (1, 19),
        7: (1, 19),
        8: (2, 18),
        9: (3, 18),
        10: (3, 18),
        11: (4, 17),
        12: (5, 16),
        13: (12, 15),
    }
    sack_pts = set()
    for y, (x1, x2) in sack_rows.items():
        for x in range(x1, x2 + 1):
            sack_pts.add((x, y))
    # Cinch dip before the rolled mouth collar so silhouette clearly shows sack + rolled rim
    sack_pts.discard((13, 2))
    sack_pts.discard((1, 5))

    for x, y in sack_pts:
        if is_boundary((x, y), sack_pts):
            put(img, x, y, cedar[0])
            continue
        # Pinched left bottom corner ear (x <= 3)
        if x == 2:
            put(img, x, y, cedar[5] if y == 6 else cedar[3])
        elif x == 3 and y in (6, 7):
            put(img, x, y, cedar[2] if y == 6 else cedar[1])
        # Hollow dark interior of open mouth (right of rolled cuff)
        elif x >= 14 and 4 <= y <= 10:
            if x == 18 and 5 <= y <= 7:
                put(img, x, y, cedar[3])  # Far right lip catching light
            elif y == 4 and 15 <= x <= 17:
                put(img, x, y, cedar[1])  # Upper inner burlap wall
            else:
                put(img, x, y, cedar[0])
        # Main sack body (top plane y=2..6, shaded front/bottom y=7..11)
        else:
            if y <= 4:
                col = cedar[6] if (x + y) % 2 == 1 else cedar[5]
            elif y <= 6:
                col = cedar[5] if (x + y) % 2 == 0 else cedar[4]
            elif y <= 8:
                col = cedar[4] if (x + y) % 2 == 1 else cedar[3]
            elif y <= 10:
                col = cedar[3] if (x + y) % 2 == 0 else cedar[2]
            else:
                col = cedar[1]
            put(img, x, y, col)

    # Radial gather creases from left pinched corner ear and cinch groove behind rolled cuff
    for gx, gy, idx in [
        (4, 5, 3),
        (5, 5, 3),
        (4, 7, 2),
        (5, 8, 2),
        (6, 8, 2),
        (13, 4, 2),
        (12, 5, 2),
        (11, 6, 2),
        (10, 7, 2),
        (10, 8, 1),
        (11, 9, 1),
        (11, 10, 1),
    ]:
        put(img, gx, gy, cedar[idx])

    def paint_front_rolled_cuff():
        cuff_pixels = [
            (14, 3, 6),
            (15, 3, 6),
            (16, 3, 5),
            (17, 3, 4),
            (14, 4, 5),
            (13, 5, 5),
            (13, 6, 4),
            (12, 6, 5),
            (12, 7, 4),
            (11, 7, 4),
            (11, 8, 4),
            (12, 8, 3),
            (11, 9, 3),
            (12, 9, 3),
            (12, 10, 2),
            (13, 11, 3),
            (14, 11, 2),
            (15, 11, 2),
            (13, 12, 2),
            (14, 12, 1),
        ]
        for cx, cy, idx in cuff_pixels:
            put(img, cx, cy, cedar[idx])
        # Crisp inner lip shadow edge
        for ix, iy in [(14, 5), (13, 7), (13, 8), (13, 9)]:
            put(img, ix, iy, cedar[0])

    # 3. Deep berries tucked inside the open sack mouth, overlapped by the front rolled cuff
    draw_berry_4(img, 14, 5, shaded=True)
    draw_berry_4(img, 16, 5, shaded=True)
    draw_berry_4(img, 13, 7, shaded=True)
    paint_front_rolled_cuff()

    # 4. Green bilberry leaves & cascading mound of round dark-blue bilberries (back-to-front)
    # Upper-right leaf poking from top of berry mound
    draw_leaf(
        img,
        {
            (21, 4): fol[6],
            (22, 4): fol[5],
            (23, 4): fol[4],
            (21, 5): fol[4],
            (22, 5): fol[3],
        },
    )

    # Back-slope berries
    draw_berry_4(img, 18, 5, shaded=False)
    draw_berry_4(img, 21, 6, shaded=True)

    # Right-side green leaf among spilled berries
    draw_leaf(
        img,
        {
            (25, 7): fol[5],
            (26, 7): fol[6],
            (27, 7): fol[4],
            (25, 8): fol[4],
            (26, 8): fol[3],
        },
    )

    # Mid overflowing berries
    draw_berry_5(img, 15, 6)
    draw_berry_4(img, 19, 7, shaded=False)
    draw_berry_4(img, 22, 8, shaded=False)

    # Front-left green leaf on grass beside lower mouth lip
    draw_leaf(
        img,
        {
            (10, 12): fol[6],
            (11, 12): fol[5],
            (11, 13): fol[4],
            (12, 13): fol[3],
        },
    )

    # Front berries spilling right over the lower burlap lip and rolling onto the grass
    draw_berry_4(img, 13, 9, shaded=False)
    draw_berry_5(img, 16, 9)
    draw_berry_4(img, 20, 10, shaded=False)
    draw_berry_4(img, 23, 9, shaded=False)
    draw_berry_4(img, 26, 10, shaded=False)

    return img


def draw_stone_34(img, cx, cy, rx, ry, fire_x=15.5, fire_y=21.5):
    stone = PAL["stone"]
    rooftile = PAL["rooftile"]
    pts = set()
    x_min = max(0, int(math.floor(cx - rx - 1)))
    x_max = min(img.size[0] - 1, int(math.ceil(cx + rx + 1)))
    y_min = max(0, int(math.floor(cy - ry - 1)))
    y_max = min(img.size[1] - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                pts.add((x, y))

    fx, fy = fire_x - cx, fire_y - cy
    flen = max(1e-6, math.hypot(fx, fy))
    fx, fy = fx / flen, fy / flen

    for x, y in pts:
        if is_boundary((x, y), pts):
            put(img, x, y, stone[0])
            continue
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        fire_dot = nx * fx + ny * fy
        # Warm firelit rim on inner stone faces closest to campfire flames
        if fire_dot > 0.52 and cy > fire_y:
            put(img, x, y, rooftile[4])
        elif ny < -0.15:
            # Top plane of stone (3/4 view, top-left light)
            if nx < -0.15 and cy > fire_y:
                put(img, x, y, stone[6])
            elif nx < 0.25:
                put(img, x, y, stone[5])
            else:
                put(img, x, y, stone[4])
        else:
            # Shaded front face
            val = nx * 0.6 + ny * 0.8
            if val < 0.15:
                put(img, x, y, stone[3])
            elif val < 0.55:
                put(img, x, y, stone[2])
            else:
                put(img, x, y, stone[1])


def draw_charred_log(img, x1, y1, x2, y2, radius):
    dw = PAL["darkwood"]
    red = PAL["red"]
    org = PAL["orange"]
    pts = set()
    for y in range(17, 27):
        for x in range(8, 24):
            d, _ = dist_point_to_segment(x, y, x1, y1, x2, y2)
            if d <= radius:
                pts.add((x, y))
    for x, y in pts:
        if is_boundary((x, y), pts):
            put(img, x, y, dw[0])
        else:
            dist_center = math.hypot(x - 15.5, y - 22.0)
            if dist_center < 2.2 and (x + y) % 2 == 0:
                put(img, x, y, org[3] if x % 2 == 0 else red[3])
            elif y <= 21:
                put(img, x, y, dw[3])
            else:
                put(img, x, y, dw[2])


def draw_bread_coil_stick(img, x_bot, y_bot, x_top, y_top, is_left):
    fol = PAL["foliage"]
    yel = PAL["yellow"]
    cha = PAL["cha"]
    org = PAL["orange"]

    dx = x_top - x_bot
    dy = y_top - y_bot
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    # Right-pointing perpendicular vector
    nx, ny = -uy, ux

    def to_world(s_val, d_val):
        return (x_bot + s_val * ux + d_val * nx, y_bot + s_val * uy + d_val * ny)

    s_centers = [6.8, 11.2, 15.6, 20.0] if is_left else [6.5, 10.9, 15.3, 19.7]
    slant = 0.50 if is_left else -0.50

    # Pass A: Shaded back-turns of dough wrapping behind the green stick
    back_pts = set()
    for k in range(len(s_centers) - 1):
        sa, da = s_centers[k] + slant, 2.0 if is_left else -2.0
        sb, db = s_centers[k + 1] - slant, -2.0 if is_left else 2.0
        ax, ay = to_world(sa, da)
        bx, by = to_world(sb, db)
        for y in range(2, 30):
            for x in range(1, 31):
                dist, _ = dist_point_to_segment(x, y, ax, ay, bx, by)
                if dist <= 1.65:
                    back_pts.add((x, y))

    for x, y in back_pts:
        if is_boundary((x, y), back_pts):
            put(img, x, y, yel[0])
        else:
            d_val = (x - x_bot) * nx + (y - y_bot) * ny
            put(img, x, y, yel[2] if d_val < 0 else yel[1])

    # Pass B: Continuous green sapling stick pushed into ground and poking out the top
    stick_pts = set()
    ax, ay = to_world(0.0, 0.0)
    bx, by = to_world(length, 0.0)
    # Small cut green side-twig stub near lower shaft
    twig_s = 3.6
    tx1, ty1 = to_world(twig_s, 0.0)
    tx2, ty2 = to_world(twig_s + 1.1, -2.1 if is_left else 2.1)

    for y in range(1, 31):
        for x in range(1, 31):
            dist, _ = dist_point_to_segment(x, y, ax, ay, bx, by)
            if dist <= 1.52:
                stick_pts.add((x, y))
            tdist, _ = dist_point_to_segment(x, y, tx1, ty1, tx2, ty2)
            if tdist <= 1.05:
                stick_pts.add((x, y))

    for x, y in stick_pts:
        s_val = (x - x_bot) * ux + (y - y_bot) * uy
        d_val = (x - x_bot) * nx + (y - y_bot) * ny
        if is_boundary((x, y), stick_pts):
            put(img, x, y, fol[0])
        else:
            if s_val > length - 1.6:
                put(img, x, y, fol[6])  # Freshly cut greenwood tip
            elif d_val <= 0.05:
                put(img, x, y, fol[5] if int(round(s_val)) % 4 != 0 else fol[4])
            else:
                put(img, x, y, fol[3])

    # Pass C: 4 plump helical front-turns of golden bread dough crossing over the green stick
    coil_sets = []
    for sc in s_centers:
        ax, ay = to_world(sc - slant, -2.05)
        bx, by = to_world(sc + slant, 2.05)
        cset = set()
        for y in range(2, 28):
            for x in range(1, 31):
                dist, _ = dist_point_to_segment(x, y, ax, ay, bx, by)
                if dist <= 1.78:
                    cset.add((x, y))
        coil_sets.append((sc, ax, ay, bx, by, cset))

    all_dough_pts = set(back_pts)
    for _, _, _, _, _, cset in coil_sets:
        all_dough_pts.update(cset)

    for idx_c, (sc, ax, ay, bx, by, cset) in enumerate(coil_sets):
        for x, y in cset:
            if is_boundary((x, y), cset):
                # Outer silhouette gets dark crust outline yel[0]; inner spiral crease gets warm yel[1]
                if is_boundary((x, y), all_dough_pts):
                    put(img, x, y, yel[0])
                else:
                    put(img, x, y, yel[1])
                continue

            s_val = (x - x_bot) * ux + (y - y_bot) * uy
            d_val = (x - x_bot) * nx + (y - y_bot) * ny
            # Signed offset along stick relative to this slanted coil's centerline
            s_center_at_d = sc + (slant / 2.05) * max(-2.05, min(2.05, d_val))
            ds = s_val - s_center_at_d  # positive = upper face of coil, negative = lower face

            fire_side = (is_left and d_val > 0.8) or ((not is_left) and d_val < -0.8)

            if ds >= 0.25 and d_val < -0.3:
                put(img, x, y, yel[5])  # Top-left bright buttery dough highlight
            elif ds >= 0.0 and d_val < 0.7:
                put(img, x, y, yel[4] if (x + y) % 2 == 0 else cha[7])
            elif fire_side and ds < -0.05 and idx_c <= 2:
                put(img, x, y, org[3])  # Warm fire-toasted golden-orange browning
            elif d_val > 0.9 or ds < -0.35:
                put(img, x, y, yel[2])
            else:
                put(img, x, y, yel[3] if (x + y) % 2 == 0 else cha[6])


def build_bread_dough_coil_sticks():
    # Exact required dimensions for fa-bread-dough-coil-sticks: 32x32
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    soil = PAL["soil"]
    fol = PAL["foliage"]
    dw = PAL["darkwood"]
    red = PAL["red"]
    org = PAL["orange"]
    yel = PAL["yellow"]

    # 1. Opaque ground contact shadow under campfire and turf/soil mounds where sticks enter ground
    for y in range(21, 31):
        for x in range(5, 27):
            nx = (x - 15.5) / 10.2
            ny = (y - 25.0) / 4.6
            if nx * nx + ny * ny <= 1.0:
                put(img, x, y, soil[0] if nx * nx + ny * ny > 0.65 else soil[1])

    def draw_turf_mound(cx, cy):
        mound_pts = set()
        for y in range(25, 31):
            for x in range(1, 31):
                nx = (x - cx) / 3.2
                ny = (y - cy) / 2.2
                if nx * nx + ny * ny <= 1.0:
                    mound_pts.add((x, y))
        for x, y in mound_pts:
            if is_boundary((x, y), mound_pts):
                put(img, x, y, fol[0] if y <= cy else soil[0])
            else:
                if y <= cy:
                    put(img, x, y, fol[3] if (x + y) % 2 == 0 else fol[2])
                else:
                    put(img, x, y, soil[2] if x < cx else soil[1])

    draw_turf_mound(3.4, 28.0)
    draw_turf_mound(27.6, 28.0)

    # 2. Campfire back cobble stones (3/4 top-down ring)
    draw_stone_34(img, 9.0, 20.0, 2.4, 2.0)
    draw_stone_34(img, 13.0, 18.6, 2.8, 2.0)
    draw_stone_34(img, 18.0, 18.6, 2.8, 2.0)
    draw_stone_34(img, 22.0, 20.0, 2.4, 2.0)

    # 3. Dark ash pit & glowing embers
    for y in range(19, 26):
        for x in range(9, 23):
            nx = (x - 15.5) / 6.6
            ny = (y - 22.4) / 3.1
            if nx * nx + ny * ny <= 1.0:
                put(img, x, y, dw[0] if (x + y) % 3 != 0 else dw[1])

    # Crisscrossed charred firewood logs inside pit
    draw_charred_log(img, 10, 24, 20, 20, 1.45)
    draw_charred_log(img, 11, 20, 21, 24, 1.45)

    for ex, ey, col in [
        (12, 23, red[3]),
        (14, 23, org[3]),
        (16, 23, org[4]),
        (18, 23, red[3]),
        (15, 24, red[2]),
    ]:
        put(img, ex, ey, col)

    # 4. Roaring campfire flames (explicit pixel art tongues + sparks)
    put(img, 14, 9, org[3])
    put(img, 17, 10, red[3])

    flame_rows = {
        11: [(15, red[2]), (16, red[3])],
        12: [(14, red[2]), (15, org[4]), (16, org[3]), (17, red[2])],
        13: [(14, red[2]), (15, yel[4]), (16, org[4]), (17, red[2])],
        14: [
            (12, red[2]),
            (14, red[3]),
            (15, yel[4]),
            (16, org[4]),
            (17, red[3]),
            (19, red[2]),
        ],
        15: [
            (11, red[1]),
            (12, org[3]),
            (13, red[2]),
            (14, org[4]),
            (15, yel[5]),
            (16, yel[4]),
            (17, org[3]),
            (18, red[2]),
            (19, org[3]),
            (20, red[1]),
        ],
        16: [
            (11, red[1]),
            (12, org[4]),
            (13, org[3]),
            (14, yel[4]),
            (15, yel[5]),
            (16, yel[5]),
            (17, org[4]),
            (18, org[3]),
            (19, org[4]),
            (20, red[1]),
        ],
        17: [
            (11, red[1]),
            (12, red[3]),
            (13, org[4]),
            (14, yel[4]),
            (15, yel[5]),
            (16, yel[5]),
            (17, yel[4]),
            (18, org[4]),
            (19, red[3]),
            (20, red[1]),
        ],
        18: [
            (11, red[1]),
            (12, red[3]),
            (13, org[4]),
            (14, yel[5]),
            (15, yel[5]),
            (16, yel[5]),
            (17, yel[5]),
            (18, org[4]),
            (19, red[3]),
            (20, red[2]),
        ],
        19: [
            (11, red[2]),
            (12, org[3]),
            (13, yel[4]),
            (14, yel[5]),
            (15, yel[5]),
            (16, yel[5]),
            (17, yel[5]),
            (18, yel[4]),
            (19, org[3]),
            (20, red[2]),
        ],
        20: [
            (12, red[2]),
            (13, org[4]),
            (14, yel[5]),
            (15, yel[5]),
            (16, yel[5]),
            (17, yel[5]),
            (18, org[4]),
            (19, red[2]),
        ],
        21: [
            (12, red[3]),
            (13, org[4]),
            (14, yel[4]),
            (15, yel[4]),
            (16, yel[4]),
            (17, yel[4]),
            (18, org[3]),
            (19, red[3]),
        ],
        22: [
            (13, red[3]),
            (14, org[4]),
            (15, org[4]),
            (16, org[4]),
            (17, org[3]),
            (18, red[3]),
        ],
    }
    for fy, cols in flame_rows.items():
        for fx, col in cols:
            put(img, fx, fy, col)

    # 5. Campfire front cobble stones cupping the firepit in 3/4 view
    draw_stone_34(img, 7.8, 22.5, 2.3, 2.1)
    draw_stone_34(img, 23.2, 22.5, 2.3, 2.1)
    draw_stone_34(img, 10.8, 25.2, 2.7, 2.3)
    draw_stone_34(img, 20.2, 25.2, 2.7, 2.3)
    draw_stone_34(img, 15.5, 26.2, 3.1, 2.3)

    # 6. Two long green sticks pushed into ground and leaning inward over the campfire,
    #    each wrapped in a 4-turn helical spiral of golden bread dough
    draw_bread_coil_stick(img, 3.0, 28.0, 13.0, 2.0, is_left=True)
    draw_bread_coil_stick(img, 28.0, 28.0, 18.0, 3.0, is_left=False)

    # Grass blades overlapping the stick entry points so sticks clearly push into the ground
    grass_tufts = [
        (2, 27, fol[4]),
        (2, 28, fol[3]),
        (3, 28, fol[5]),
        (3, 29, fol[2]),
        (4, 28, fol[4]),
        (5, 28, fol[0]),
        (27, 28, fol[4]),
        (28, 28, fol[5]),
        (28, 29, fol[2]),
        (29, 27, fol[4]),
        (29, 28, fol[3]),
        (26, 28, fol[0]),
    ]
    for gx, gy, col in grass_tufts:
        put(img, gx, gy, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-hillside-berry-bilberry-sack", (32, 16), build_bilberry_sack()),
        ("fa-bread-dough-coil-sticks", (32, 32), build_bread_dough_coil_sticks()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()