import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


PALETTE = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGBS = {c[:3] for ramp in PALETTE.values() for c in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_ellipse_px(img, cx, cy, rx, ry, color):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx if rx > 0 else (0 if x == cx else 999)
            dy = (y - cy) / ry if ry > 0 else (0 if y == cy else 999)
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, color)


def validate_image(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: invalid RGB {(r,g,b)} at ({x},{y})")


def draw_cypress_spire(img, cx_top, y_top, cx_bot, y_bot, max_rx, ramp, rng):
    """Draws a narrow dark 3/4 top-down cypress spire composed of dense overlapping foliage tufts."""
    height = y_bot - y_top
    num_tiers = max(6, height // 3)
    mask = set()

    # Continuous inner core
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / max(1, height)
        cx = cx_top + (cx_bot - cx_top) * t
        if t < 0.2:
            w = max_rx * (t / 0.2) * 0.45
        elif t < 0.72:
            w = max_rx * (0.45 + 0.55 * math.sin(((t - 0.2) / 0.52) * (math.pi / 2)))
        else:
            w = max_rx * (1.0 - 0.28 * ((t - 0.72) / 0.28))
        x0 = int(round(cx - w))
        x1 = int(round(cx + w))
        for x in range(x0, x1 + 1):
            if 0 <= x < img.width and 0 <= y < img.height:
                mask.add((x, y))

    # Organic lateral tuft bumps for cypress scale clusters
    for i in range(num_tiers):
        t = (i + 0.5) / num_tiers
        if t < 0.12:
            continue
        cy = int(round(y_top + t * height))
        cx = cx_top + (cx_bot - cx_top) * t
        if t < 0.72:
            w = max_rx * (0.40 + 0.60 * math.sin(min(1.0, (t - 0.1) / 0.62) * (math.pi / 2)))
        else:
            w = max_rx * (1.0 - 0.25 * ((t - 0.72) / 0.28))
        bump_l = int(round(cx - w - (1 if (i % 2 == 0 and w > 2.2) else 0)))
        bump_r = int(round(cx + w + (1 if (i % 2 == 1 and w > 2.2) else 0)))
        for x in range(bump_l, bump_r + 1):
            if 0 <= x < img.width and 0 <= cy < img.height:
                mask.add((x, cy))
                if cy + 1 <= y_bot and 0 <= cy + 1 < img.height and x > bump_l and x < bump_r:
                    mask.add((x, cy + 1))

    # Sharp 1px pointed tip
    tip_x = int(round(cx_top))
    mask.add((tip_x, y_top))
    if y_top + 1 <= y_bot:
        mask.add((tip_x, y_top + 1))
        if max_rx >= 4.0:
            mask.add((tip_x - 1, y_top + 2))
            mask.add((tip_x, y_top + 2))
            mask.add((tip_x + 1, y_top + 2))

    # Row bounds for shading
    row_bounds = {}
    for (x, y) in mask:
        if y not in row_bounds:
            row_bounds[y] = [x, x]
        else:
            if x < row_bounds[y][0]:
                row_bounds[y][0] = x
            if x > row_bounds[y][1]:
                row_bounds[y][1] = x

    # Paint base volume + tiered 3/4 bough clusters
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        is_edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        min_x, max_x = row_bounds[y]
        span = max(1, max_x - min_x)
        nx = (x - min_x) / span
        ny = (y - y_top) / max(1, height)

        if is_edge:
            put_px(img, x, y, ramp[0])
            continue

        whorl_period = 4
        wy = (y - y_top + int(abs(nx - 0.42) * 3.0)) % whorl_period
        light = (1.0 - nx) * 0.58 + (1.0 - ny) * 0.34
        if wy == 0:
            light += 0.20
        elif wy == 1:
            light += 0.08
        elif wy == 3:
            light -= 0.18

        jitter = ((x * 17 + y * 31) % 7 - 3) * 0.03
        light += jitter

        if light > 0.78:
            col = ramp[4]
        elif light > 0.58:
            col = ramp[3]
        elif light > 0.38:
            col = ramp[2]
        elif light > 0.22:
            col = ramp[1]
        else:
            col = ramp[0]

        put_px(img, x, y, col)

    # Accentuate distinct 3/4 top-facing crown planes and overlapping scale clusters
    for tier_y in range(y_top + 2, y_bot - 2, 4):
        if tier_y not in row_bounds:
            continue
        min_x, max_x = row_bounds[tier_y]
        w = max_x - min_x
        if w < 3:
            continue
        ny = (tier_y - y_top) / max(1, height)
        hx = min_x + 1 + (0 if w < 5 else 1)
        if (hx, tier_y) in mask and (hx - 1, tier_y) in mask:
            put_px(img, hx, tier_y, ramp[4] if ny < 0.55 else ramp[3])
        if hx + 1 < max_x and (hx + 1, tier_y) in mask:
            put_px(img, hx + 1, tier_y, ramp[3] if ny < 0.65 else ramp[2])
        if tier_y + 2 in row_bounds:
            for sx in range(hx, min(max_x, hx + 3)):
                if (sx, tier_y + 2) in mask and sx < row_bounds[tier_y + 2][1]:
                    put_px(img, sx, tier_y + 2, ramp[1] if sx == hx else ramp[0])

    # Tiny top-crown specular needle highlight near the top-left of the spire
    for dy in (2, 3, 4):
        ty = y_top + dy
        if ty in row_bounds:
            min_x, max_x = row_bounds[ty]
            if max_x - min_x >= 2:
                put_px(img, min_x + 1, ty, ramp[4])
                if dy == 3 and max_x - min_x >= 3:
                    put_px(img, min_x + 1, ty, ramp[5])


def make_twin_cypress():
    """
    fa-twin-cypress: 32x48 px.
    Two narrow dark cypress spires grow from a single low fork, one much shorter than the other,
    with a wedge of sky between their pointed crowns.
    """
    rng = random.Random(101)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    foliage = PALETTE["foliage"]
    wood = PALETTE["wood"]
    soil = PALETTE["soil"]
    moss = PALETTE["moss"]

    # 1. Opaque soft contact shadow on the ground plane
    fill_ellipse_px(img, 15.5, 45.0, 9.5, 2.2, soil[1])
    fill_ellipse_px(img, 15.5, 44.8, 7.5, 1.6, soil[0])

    for rx, ry, c in [
        (9, 44, moss[0]), (10, 44, moss[2]), (10, 45, moss[1]),
        (20, 45, moss[0]), (21, 44, moss[1]), (19, 45, soil[0]),
    ]:
        put_px(img, rx, ry, c)

    # 2. Single low trunk rising from base (y=39..45) and splitting into a low Y-fork (y=34..40)
    trunk_pixels = set()
    for y in range(39, 46):
        x0 = 13 if y >= 44 else 14
        x1 = 19 if y >= 44 else 18
        for x in range(x0, x1 + 1):
            trunk_pixels.add((x, y))

    # Left branch of low fork toward tall spire
    for step in range(0, 8):
        t = step / 7.0
        cy = int(round(40 - step * 0.9))
        cx = 15.2 - t * 4.5
        for dx in (-1.6, -0.8, 0.0, 0.8, 1.5):
            trunk_pixels.add((int(round(cx + dx)), cy))

    # Right branch of low fork toward shorter spire
    for step in range(0, 7):
        t = step / 6.0
        cy = int(round(40 - step * 0.75))
        cx = 16.8 + t * 4.7
        for dx in (-1.3, -0.5, 0.3, 1.2):
            trunk_pixels.add((int(round(cx + dx)), cy))

    # Carve clean notch inside the Y-fork so the low split reads clearly
    for ny in range(34, 39):
        trunk_pixels.discard((15, ny))
        trunk_pixels.discard((16, ny))
    trunk_pixels.discard((17, 35))
    trunk_pixels.discard((14, 35))

    t_rows = {}
    for (x, y) in trunk_pixels:
        t_rows.setdefault(y, []).append(x)

    for (x, y) in trunk_pixels:
        is_edge = (
            (x - 1, y) not in trunk_pixels
            or (x + 1, y) not in trunk_pixels
            or (x, y - 1) not in trunk_pixels
            or (x, y + 1) not in trunk_pixels
        )
        if is_edge:
            put_px(img, x, y, wood[0])
        else:
            if y <= 39 and x > 16:
                branch_left = min(px for px in t_rows[y] if px > 16)
                branch_right = max(px for px in t_rows[y] if px > 16)
            elif y <= 39 and x < 15:
                branch_left = min(px for px in t_rows[y] if px < 15)
                branch_right = max(px for px in t_rows[y] if px < 15)
            else:
                branch_left = min(t_rows[y])
                branch_right = max(t_rows[y])
            span = max(1, branch_right - branch_left)
            nx = (x - branch_left) / span
            if nx < 0.35:
                col = wood[4] if (y % 2 == 0) else wood[3]
            elif nx < 0.68:
                col = wood[2]
            else:
                col = wood[1]
            put_px(img, x, y, col)

    # Highlight top-facing saddle of the fork crotch
    put_px(img, 15, 39, wood[4])
    put_px(img, 16, 39, wood[3])
    put_px(img, 15, 40, wood[3])

    # 3. Tall left cypress spire
    draw_cypress_spire(
        img,
        cx_top=9.5,
        y_top=2,
        cx_bot=10.8,
        y_bot=36,
        max_rx=5.1,
        ramp=foliage,
        rng=rng,
    )

    # 4. Much shorter right cypress spire
    draw_cypress_spire(
        img,
        cx_top=22.5,
        y_top=16,
        cx_bot=21.5,
        y_bot=38,
        max_rx=4.2,
        ramp=foliage,
        rng=rng,
    )

    # 5. Crisp wedge of sky between the two pointed crowns
    for y in range(0, 32):
        if y >= 27:
            put_px(img, 16, y, (0, 0, 0, 0))
            for adj_x in (15, 17):
                if img.getpixel((adj_x, y))[3] == 255:
                    put_px(img, adj_x, y, foliage[0])

    # Foliage overhang shadow onto trunk arms
    for bx in (9, 10, 11, 12):
        if img.getpixel((bx, 37))[3] == 255:
            put_px(img, bx, 37, wood[0] if bx in (9, 12) else wood[1])
    for bx in (20, 21, 22):
        if img.getpixel((bx, 39))[3] == 255:
            put_px(img, bx, 39, wood[1])

    return img


def make_hollow_reed_stump():
    """
    fa-hollow-reed-stump: 16x16 px.
    A single wrist-thick golden reed stump rises from the mud, with a slanted broken lip
    exposing its dark hollow and one raised joint across the front.
    """
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    straw = PALETTE["straw"]
    yellow = PALETTE["yellow"]
    soil = PALETTE["soil"]
    dark = PALETTE["darkwood"]

    # 1. Mud mound & contact shadow at base
    mud_coords = [
        (3, 12, soil[0]), (4, 12, soil[2]), (11, 12, soil[1]), (12, 12, soil[0]),
        (2, 13, soil[0]), (3, 13, soil[3]), (4, 13, soil[4]), (5, 13, soil[2]),
        (10, 13, soil[1]), (11, 13, soil[2]), (12, 13, soil[1]), (13, 13, soil[0]),
        (2, 14, soil[0]), (3, 14, soil[2]), (4, 14, soil[3]), (5, 14, soil[2]),
        (6, 14, soil[1]), (7, 14, soil[2]), (8, 14, soil[1]), (9, 14, soil[1]),
        (10, 14, soil[1]), (11, 14, soil[0]), (12, 14, soil[0]),
        (4, 15, soil[0]), (5, 15, soil[0]), (6, 15, soil[0]), (7, 15, soil[0]),
        (8, 15, soil[0]), (9, 15, soil[0]), (10, 15, soil[0]), (11, 15, soil[0]),
    ]
    for x, y, c in mud_coords:
        put_px(img, x, y, c)

    # 2. Cylindrical golden reed shaft
    for y in range(5, 14):
        xs = range(5, 11) if y == 13 else range(4, 12)
        for x in xs:
            if x == 4 or x == 11 or (y == 13 and x in (5, 10)):
                col = straw[0]
            elif y == 13:
                col = straw[0] if x >= 8 else straw[1]
            else:
                if x == 5:
                    col = yellow[4]
                elif x == 6:
                    col = straw[5]
                elif x == 7:
                    col = yellow[4] if (y % 2 == 0) else straw[4]
                elif x == 8:
                    col = yellow[3]
                elif x == 9:
                    col = straw[2]
                else:
                    col = straw[1]
            put_px(img, x, y, col)

    # 3. Raised joint (node ring) across the front
    put_px(img, 3, 8, straw[0])
    put_px(img, 3, 9, straw[0])
    put_px(img, 12, 8, straw[0])
    put_px(img, 12, 9, straw[0])

    put_px(img, 4, 8, yellow[4])
    put_px(img, 4, 9, yellow[3])
    put_px(img, 11, 8, straw[2])
    put_px(img, 11, 9, straw[1])

    joint_top = [
        (5, 9, straw[5]),
        (6, 9, yellow[5]),
        (7, 9, straw[5]),
        (8, 9, yellow[4]),
        (9, 9, yellow[3]),
        (10, 9, straw[2]),
    ]
    for x, y, c in joint_top:
        put_px(img, x, y, c)

    joint_under = [
        (4, 10, straw[0]),
        (5, 10, yellow[2]),
        (6, 10, yellow[3]),
        (7, 10, yellow[2]),
        (8, 10, straw[1]),
        (9, 10, straw[1]),
        (10, 10, straw[0]),
        (11, 10, straw[0]),
    ]
    for x, y, c in joint_under:
        put_px(img, x, y, c)

    # 4. Slanted broken top lip & dark hollow interior (y=1..6)
    for y in range(0, 5):
        for x in range(4, 12):
            put_px(img, x, y, (0, 0, 0, 0))

    rim_and_hollow = [
        (5, 1, straw[0]), (6, 1, straw[0]),
        (4, 2, straw[0]), (5, 2, straw[5]), (6, 2, yellow[4]), (7, 2, straw[0]), (8, 2, straw[0]), (9, 2, straw[0]),
        (4, 3, straw[0]),
        (5, 3, straw[5]),
        (6, 3, dark[0]),
        (7, 3, dark[0]),
        (8, 3, dark[1]),
        (9, 3, straw[4]),
        (10, 3, straw[0]),
        (4, 4, straw[0]),
        (5, 4, straw[4]),
        (6, 4, dark[0]),
        (7, 4, dark[0]),
        (8, 4, dark[0]),
        (9, 4, dark[2]),
        (10, 4, straw[4]),
        (11, 4, straw[0]),
        (4, 5, straw[0]),
        (5, 5, yellow[4]),
        (6, 5, straw[5]),
        (7, 5, dark[0]),
        (8, 5, dark[1]),
        (9, 5, straw[5]),
        (10, 5, straw[4]),
        (11, 5, straw[0]),
        (7, 6, straw[5]),
        (8, 6, straw[4]),
        (9, 6, yellow[3]),
    ]
    for x, y, c in rim_and_hollow:
        put_px(img, x, y, c)

    return img


def draw_kidney_leaf(img, cx, cy, rx, ry, notch_dx, notch_dy, green_ramp, foliage_ramp):
    """Draws a glossy 3/4 top-down kidney-shaped marsh marigold leaf with dark ramp outline and wet specular highlight."""
    leaf_px = set()
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            if not (0 <= x < img.width and 0 <= y < img.height):
                continue
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                ndx = x - (cx + notch_dx)
                ndy = y - (cy + notch_dy)
                if ndx * ndx + ndy * ndy <= 1.45:
                    continue
                leaf_px.add((x, y))

    for (x, y) in leaf_px:
        is_edge = (
            (x - 1, y) not in leaf_px
            or (x + 1, y) not in leaf_px
            or (x, y - 1) not in leaf_px
            or (x, y + 1) not in leaf_px
        )
        if is_edge:
            put_px(img, x, y, foliage_ramp[0])
        else:
            lx = (x - (cx - rx)) / max(1.0, 2.0 * rx)
            ly = (y - (cy - ry)) / max(1.0, 2.0 * ry)
            val = (1.0 - lx) * 0.55 + (1.0 - ly) * 0.45
            if val > 0.72:
                col = green_ramp[4]
            elif val > 0.50:
                col = green_ramp[3]
            elif val > 0.30:
                col = green_ramp[2]
            else:
                col = green_ramp[1]
            put_px(img, x, y, col)

    gx = int(round(cx - rx * 0.32))
    gy = int(round(cy - ry * 0.28))
    if (gx, gy) in leaf_px and (gx - 1, gy) in leaf_px and (gx, gy - 1) in leaf_px:
        put_px(img, gx, gy, green_ramp[5])


def draw_cup_flower(img, cx, cy, rx, ry, tilt_toward_viewer, yellow_ramp, orange_ramp):
    """Draws a broad yellow cup flower with 5 rounded cupped tepals, concave golden bowl, and stamen cluster."""
    cup_px = set()
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            if not (0 <= x < img.width and 0 <= y < img.height):
                continue
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            lobe = 1.0 + 0.11 * math.cos(5.0 * theta - 0.4)
            if r <= lobe:
                cup_px.add((x, y))

    front_wall = set()
    for (x, y) in list(cup_px):
        if y >= cy and (x, y + 1) not in cup_px and 0 <= y + 1 < img.height:
            cup_px.add((x, y + 1))
            front_wall.add((x, y + 1))

    for (x, y) in cup_px:
        is_edge = (
            (x - 1, y) not in cup_px
            or (x + 1, y) not in cup_px
            or (x, y - 1) not in cup_px
            or (x, y + 1) not in cup_px
        )
        if is_edge:
            put_px(img, x, y, yellow_ramp[0])
            continue

        dx = (x - cx) / max(0.5, rx)
        dy = (y - (cy - (0.15 if not tilt_toward_viewer else 0.0))) / max(0.5, ry)
        r = math.hypot(dx, dy)

        if (x, y - 1) in cup_px and (x, y + 1) in front_wall and y > cy + ry * 0.35:
            col = yellow_ramp[2] if dx > 0.1 else yellow_ramp[3]
            put_px(img, x, y, col)
            continue

        if r < 0.36:
            col = orange_ramp[3] if (x + y) % 2 == 0 else yellow_ramp[3]
        elif r < 0.62:
            if dx < 0 and dy < 0:
                col = yellow_ramp[3]
            else:
                col = yellow_ramp[4]
        else:
            if dx < 0.25 and dy < 0.25:
                col = yellow_ramp[5]
            elif dx < 0.45 and dy < 0.5:
                col = yellow_ramp[4]
            else:
                col = yellow_ramp[3]

        put_px(img, x, y, col)

    icx, icy = int(round(cx)), int(round(cy + (0.3 if tilt_toward_viewer else -0.2)))
    put_px(img, icx, icy, orange_ramp[2])
    put_px(img, icx - 1, icy, yellow_ramp[5])
    if rx >= 4.0:
        put_px(img, icx, icy - 1, yellow_ramp[5])
        put_px(img, icx + 1, icy, orange_ramp[4])
        put_px(img, icx, icy + 1, orange_ramp[3])


def make_marsh_marigold():
    """
    fa-marsh-marigold: 32x16 px.
    Three broad yellow cup flowers sit just above a spreading mound of glossy kidney-shaped leaves,
    the largest cup turned toward the viewer.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    foliage = PALETTE["foliage"]
    green = PALETTE["green"]
    yellow = PALETTE["yellow"]
    orange = PALETTE["orange"]
    soil = PALETTE["soil"]

    # 1. Soft opaque contact shadow under the spreading leaf mound
    fill_ellipse_px(img, 15.5, 13.8, 13.5, 1.8, soil[0])
    fill_ellipse_px(img, 15.5, 13.2, 11.5, 1.5, foliage[0])

    # 2. Spreading mound of overlapping glossy kidney-shaped leaves
    back_leaves = [
        (6.0, 9.0, 4.6, 2.8, -2.5, -1.2),
        (15.5, 7.8, 5.2, 2.8, 0.0, -2.0),
        (25.0, 9.0, 4.6, 2.8, 2.5, -1.2),
    ]
    for (cx, cy, rx, ry, ndx, ndy) in back_leaves:
        draw_kidney_leaf(img, cx, cy, rx, ry, ndx, ndy, foliage, foliage)

    front_leaves = [
        (4.8, 11.6, 4.2, 2.6, -2.6, 0.5),
        (26.8, 11.6, 4.2, 2.6, 2.6, 0.5),
        (10.2, 11.8, 4.6, 2.8, -1.5, 1.8),
        (21.2, 11.8, 4.6, 2.8, 1.5, 1.8),
        (15.8, 12.4, 4.8, 2.7, 0.2, 2.0),
    ]
    for (cx, cy, rx, ry, ndx, ndy) in front_leaves:
        draw_kidney_leaf(img, cx, cy, rx, ry, ndx, ndy, green, foliage)

    stems = [
        (8, 8, foliage[2]), (9, 8, green[3]),
        (23, 8, foliage[2]), (22, 8, green[2]),
        (15, 10, green[3]), (16, 10, foliage[2]),
    ]
    for sx, sy, sc in stems:
        put_px(img, sx, sy, sc)

    # Dark leaf-surface contact shadow beneath the three flower cups
    fill_ellipse_px(img, 8.0, 7.8, 4.2, 2.2, foliage[0])
    fill_ellipse_px(img, 23.5, 7.6, 4.0, 2.1, foliage[0])
    fill_ellipse_px(img, 15.5, 8.6, 5.4, 3.0, foliage[0])

    # 3. Three broad yellow cup flowers sitting just above the leaf mound
    draw_cup_flower(img, cx=8.0, cy=5.2, rx=3.9, ry=2.6, tilt_toward_viewer=False, yellow_ramp=yellow, orange_ramp=orange)
    draw_cup_flower(img, cx=23.5, cy=5.0, rx=3.7, ry=2.5, tilt_toward_viewer=False, yellow_ramp=yellow, orange_ramp=orange)
    draw_cup_flower(img, cx=15.5, cy=5.5, rx=5.0, ry=4.0, tilt_toward_viewer=True, yellow_ramp=yellow, orange_ramp=orange)

    # Crisp forward-tilted cup rim and stamen cluster details on the largest central cup
    put_px(img, 14, 3, yellow[3])
    put_px(img, 15, 3, yellow[3])
    put_px(img, 16, 3, yellow[3])
    put_px(img, 15, 5, yellow[5])
    put_px(img, 16, 5, orange[3])
    put_px(img, 14, 6, yellow[5])
    put_px(img, 15, 6, orange[2])
    put_px(img, 16, 6, yellow[5])
    put_px(img, 17, 6, orange[3])
    put_px(img, 14, 8, yellow[4])
    put_px(img, 15, 8, yellow[5])
    put_px(img, 16, 8, yellow[4])
    put_px(img, 17, 8, yellow[3])
    put_px(img, 14, 9, yellow[2])
    put_px(img, 15, 9, yellow[2])
    put_px(img, 16, 9, yellow[2])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-twin-cypress": (make_twin_cypress(), (32, 48)),
        "fa-hollow-reed-stump": (make_hollow_reed_stump(), (16, 16)),
        "fa-marsh-marigold": (make_marsh_marigold(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()