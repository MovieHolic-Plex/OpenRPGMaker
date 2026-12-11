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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in P.values() for c in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    if rx <= 0 or ry <= 0:
        return
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)


def validate_image(img, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: Image mode must be RGBA, got {img.mode}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_leaf_pad(img, cx, cy, r=2):
    fol = P["foliage"]
    if r == 2:
        pts = [
            (-1, -2), (0, -2), (1, -2),
            (-2, -1), (-1, -1), (0, -1), (1, -1), (2, -1),
            (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0),
            (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1),
            (-1, 2), (0, 2), (1, 2)
        ]
        pt_set = set(pts)
        for dx, dy in pts:
            is_edge = any((dx + nx, dy + ny) not in pt_set for nx, ny in [(-1, 0), (1, 0), (0, -1), (0, 1)])
            if is_edge:
                c = fol[1] if (dx + dy < 0) else fol[0]
            else:
                if dx <= 0 and dy <= 0:
                    c = fol[5] if (dx == -1 and dy == -1) else fol[4]
                elif dx == 0 and dy == 0:
                    c = fol[3]
                else:
                    c = fol[2]
            put_px(img, cx + dx, cy + dy, c)
    else:
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if abs(dx) + abs(dy) == 2:
                    c = fol[0]
                elif dx == 0 and dy == 0:
                    c = fol[5]
                elif dx + dy < 0:
                    c = fol[4]
                else:
                    c = fol[1]
                put_px(img, cx + dx, cy + dy, c)


def draw_nasturtium(img, cx, cy, big=True):
    org = P["orange"]
    yel = P["yellow"]
    red = P["red"]
    if big:
        pts = [
            (-1, -2), (0, -2), (1, -2),
            (-2, -1), (-1, -1), (0, -1), (1, -1), (2, -1),
            (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0),
            (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1),
            (-1, 2), (0, 2), (1, 2)
        ]
        for dx, dy in pts:
            dist = abs(dx) + abs(dy)
            if dx == 0 and dy == 0:
                c = yel[4]
            elif (dx, dy) in [(-1, 0), (0, -1)]:
                c = red[3]
            elif dist >= 3 or dy == 2 or dx == 2:
                c = org[1] if (dx + dy > 1) else org[2]
            elif dx <= 0 and dy <= 0:
                c = org[5] if (dx == -1 and dy == -1) else org[4]
            else:
                c = org[3]
            put_px(img, cx + dx, cy + dy, c)
        # Trumpet petal notches
        put_px(img, cx - 2, cy - 2, org[0])
        put_px(img, cx + 2, cy + 2, org[0])
        put_px(img, cx, cy - 3, org[1])
        put_px(img, cx - 3, cy, org[1])
    else:
        pts = [
            (0, -2), (-1, -1), (0, -1), (1, -1),
            (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0),
            (-1, 1), (0, 1), (1, 1), (0, 2)
        ]
        for dx, dy in pts:
            if dx == 0 and dy == 0:
                c = yel[4]
            elif abs(dx) + abs(dy) == 2:
                c = org[0] if (dx + dy > 0) else org[1]
            elif dx <= 0 and dy <= 0:
                c = org[4]
            else:
                c = org[3]
            put_px(img, cx + dx, cy + dy, c)


def make_cornucopia_planter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ced = P["cedar"]
    strw = P["straw"]
    soil = P["soil"]
    pave = P["pavement"]
    asph = P["asphalt"]

    # 1. Soft opaque contact shadow under horn & spilling flowers
    fill_ellipse(img, 15.5, 25.0, 13.0, 4.2, pave[1])
    fill_ellipse(img, 15.5, 25.0, 10.5, 3.0, asph[1])
    fill_ellipse(img, 20.5, 26.8, 7.8, 2.8, pave[1])
    fill_ellipse(img, 7.5, 21.0, 4.5, 2.2, pave[1])

    # 2. Horn wicker body via sweeping 3D cross-section rings from curled back tip to front mouth
    # Path goes from curled tip (right-mid-back) -> loops left-back -> sweeps down-right to broad mouth
    spine = [
        (10.5, 8.0, 1.3, 1.1),
        (8.5, 7.5, 1.6, 1.3),
        (6.6, 8.2, 2.0, 1.7),
        (5.2, 9.8, 2.5, 2.2),
        (4.5, 11.8, 3.1, 2.7),
        (4.6, 14.0, 3.8, 3.3),
        (5.5, 16.0, 4.5, 4.0),
        (7.0, 17.6, 5.2, 4.6),
        (9.0, 18.8, 5.9, 5.3),
        (11.4, 19.6, 6.6, 5.9),
        (14.0, 20.0, 7.2, 6.5),
        (16.6, 20.2, 7.8, 7.1),
    ]

    wicker_mask = {}
    for idx, (cx, cy, rx, ry) in enumerate(spine):
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(31, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(31, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    # Top-left lighting normal across cylindrical cross-section
                    ny = dy
                    nx = dx * 0.45
                    light = -0.65 * ny - 0.35 * nx
                    wicker_mask[(x, y)] = (idx, light, dx, dy)

    # Extra tight spiral tip curl at back-top
    tip_pts = [
        (11, 8, 0.2), (12, 9, 0.0), (12, 10, -0.2), (11, 10, -0.3)
    ]
    for tx, ty, tl in tip_pts:
        if (tx, ty) not in wicker_mask:
            wicker_mask[(tx, ty)] = (0, tl, 0.0, 0.0)

    # Render wicker body with outline + woven rib texture
    for (x, y), (ring_idx, light, dx, dy) in wicker_mask.items():
        is_outline = any((x + nx, y + ny) not in wicker_mask for nx, ny in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_outline:
            put_px(img, x, y, ced[0])
        else:
            # Wicker weave pattern: alternating ribs and basket check
            rib = (ring_idx % 2 == 0)
            weave = ((x + y) % 2 == 0)
            if light > 0.32:
                col = strw[4] if (weave and rib) else (ced[5] if weave else ced[4])
            elif light > 0.08:
                col = ced[4] if (weave or rib) else ced[3]
            elif light > -0.22:
                col = ced[3] if weave else ced[2]
            else:
                col = ced[2] if (weave and rib) else ced[1]
            put_px(img, x, y, col)

    # Reinforce distinct transverse wicker ribs across the horn's top/front curve
    for rib_i in [3, 6, 9]:
        cx, cy, rx, ry = spine[rib_i]
        for deg in range(110, 315, 12):
            rad = math.radians(deg)
            px_x = int(round(cx + (rx - 0.9) * math.cos(rad) * 0.55))
            py_y = int(round(cy + (ry - 0.9) * math.sin(rad)))
            if (px_x, py_y) in wicker_mask:
                has_all_nb = all((px_x + nx, py_y + ny) in wicker_mask for nx, ny in [(-1, 0), (1, 0), (0, -1), (0, 1)])
                if has_all_nb:
                    if py_y < cy - 1:
                        put_px(img, px_x, py_y, strw[4])
                    elif py_y < cy + 2:
                        put_px(img, px_x, py_y, ced[4])
                    else:
                        put_px(img, px_x, py_y, ced[2])

    # 3. Braided wicker mouth rim facing right / front-right (3/4 view opening)
    mouth_cx, mouth_cy = 18.2, 20.2
    mouth_rx, mouth_ry = 5.2, 6.8
    rim_pixels = set()
    for y in range(11, 29):
        for x in range(11, 26):
            dx = (x - mouth_cx) / mouth_rx
            dy = (y - mouth_cy) / mouth_ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                rim_pixels.add((x, y))

    for (x, y) in rim_pixels:
        dx = (x - mouth_cx) / mouth_rx
        dy = (y - mouth_cy) / mouth_ry
        d2 = dx * dx + dy * dy
        is_rim_edge = any((x + nx, y + ny) not in rim_pixels for nx, ny in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_rim_edge:
            put_px(img, x, y, ced[0])
        elif d2 > 0.56:
            # Thick braided wicker collar
            braid = ((x + y * 2) % 3 == 0)
            if dy < -0.25:
                put_px(img, x, y, strw[5] if braid else ced[5])
            elif dy < 0.25:
                put_px(img, x, y, ced[4] if braid else ced[3])
            else:
                put_px(img, x, y, ced[2] if braid else ced[1])
        else:
            # Rich dark potting soil inside open mouth
            if dx < -0.1 or dy < -0.2:
                put_px(img, x, y, soil[0])
            elif (x * 3 + y) % 4 == 0:
                put_px(img, x, y, soil[3])
            else:
                put_px(img, x, y, soil[1] if dy < 0.2 else soil[2])

    # 4. Broad round nasturtium foliage & trailing stems spilling out of the mouth
    # Trailing dark green vines onto ground
    vine_pts = [
        (20, 24), (21, 25), (22, 26), (24, 27), (26, 27),
        (22, 22), (24, 23), (26, 24), (28, 24),
        (17, 25), (16, 27), (18, 28)
    ]
    for vx, vy in vine_pts:
        put_px(img, vx, vy, P["foliage"][1])

    # Peltate round nasturtium leaf pads spilling from mouth onto right/bottom-right ground
    leaf_positions = [
        (18, 16, 2), (22, 17, 2), (16, 20, 2), (25, 20, 2),
        (19, 24, 2), (24, 25, 2), (28, 23, 2), (15, 26, 2),
        (21, 27, 2), (26, 17, 1), (14, 23, 1), (27, 27, 1)
    ]
    for lx, ly, lr in leaf_positions:
        draw_leaf_pad(img, lx, ly, lr)
        # Pale green central leaf vein dot characteristic of peltate nasturtium leaves
        if lr == 2:
            put_px(img, lx, ly, P["foliage"][6])

    # 5. Vibrant broad orange nasturtium blossoms spilling abundantly
    flowers = [
        (20, 18, True),
        (24, 21, True),
        (17, 23, True),
        (23, 26, True),
        (27, 19, False),
        (16, 16, False),
        (28, 25, False),
        (19, 28, False),
    ]
    for fx, fy, is_big in flowers:
        draw_nasturtium(img, fx, fy, is_big)

    return img


def make_bowling_green_topiary():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pave = P["pavement"]
    asph = P["asphalt"]
    wood = P["wood"]
    soil = P["soil"]
    fol = P["foliage"]
    lwn = P["lawn"]

    # 1. Ground contact shadow + small manicured soil/moss base collar
    fill_ellipse(img, 15.5, 28.0, 8.5, 2.8, pave[1])
    fill_ellipse(img, 15.5, 28.0, 6.0, 2.0, asph[1])

    # Soil base mound around trunk root
    base_pts = set()
    for y in range(26, 30):
        for x in range(11, 21):
            dx = (x - 15.5) / 4.5
            dy = (y - 27.8) / 1.7
            if dx * dx + dy * dy <= 1.0:
                base_pts.add((x, y))
    for (x, y) in base_pts:
        is_edge = any((x + nx, y + ny) not in base_pts for nx, ny in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge:
            put_px(img, x, y, soil[0])
        else:
            if y <= 27 and x <= 15:
                put_px(img, x, y, soil[3])
            elif (x + y) % 2 == 0:
                put_px(img, x, y, soil[2])
            else:
                put_px(img, x, y, soil[1])

    # 2. Visible brown boxwood trunk (y = 22..28, x = 13..18)
    for y in range(21, 28):
        for x in range(13, 19):
            if x == 13 or x == 18 or y == 27:
                put_px(img, x, y, wood[0])
            elif y <= 23:
                # Cast shadow right under pointed lower crown
                put_px(img, x, y, wood[1] if x >= 15 else wood[2])
            else:
                if x == 14:
                    put_px(img, x, y, wood[5] if y % 2 == 0 else wood[4])
                elif x == 15:
                    put_px(img, x, y, wood[4])
                elif x == 16:
                    put_px(img, x, y, wood[3])
                else:
                    put_px(img, x, y, wood[1])
    # Root flare pixels
    put_px(img, 12, 27, wood[0])
    put_px(img, 13, 27, wood[3])
    put_px(img, 18, 27, wood[1])
    put_px(img, 19, 27, wood[0])

    # 3. Spinning-top clipped boxwood crown (wide shoulder + pointed lower cone + 3/4 visible top deck)
    # Construct main body silhouette + 3D surface regions
    # In 3/4 view:
    # - Broad upper top plane ellipse centered around (15.5, 10.8), rx=11.5, ry=4.8 (y ~ 6..15)
    # - Wide circular shoulder around y=11..13 (width ~ 24 px: x=4..27)
    # - Pointed lower conical crown tapering down from shoulder (y=12..24) to sharp bottom tip at (15.5, 24)
    body_pixels = {}

    # Conical lower crown + wide shoulder slices from y=7 down to y=24
    for y in range(6, 25):
        if y <= 11:
            # Upper dome curve into wide shoulder
            t = (11.0 - y) / 5.2
            if t > 1.0:
                continue
            rx = 11.8 * math.sqrt(max(0.0, 1.0 - t * t * 0.88))
        elif y <= 13:
            # Maximum spinning-top shoulder girth
            rx = 11.8 - (y - 11) * 0.35
        else:
            # Pointed conical taper down to tip at y=24
            prog = (y - 13.0) / 11.2  # 0 at y=13, ~1 at y=24
            # Slight concave/straight spinning-top point
            rx = 11.1 * ((1.0 - prog) ** 1.08) + 0.6

        for x in range(2, 30):
            dx = x - 15.5
            if abs(dx) <= rx:
                nx = dx / max(1.0, rx)
                body_pixels[(x, y)] = nx

    # Ensure crisp spinning-top pointed lower tip at (15..16, 24)
    body_pixels[(15, 24)] = -0.2
    body_pixels[(16, 24)] = 0.2

    rng = random.Random(4201)

    # Shade main spinning-top body: clearly separated 3/4 top plane vs conical front/under face
    for (x, y), nx in body_pixels.items():
        is_outline = any((x + ox, y + oy) not in body_pixels for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_outline:
            # Darkest foliage shade outline (slightly softer dark on top-left rim)
            if y < 10 and x < 15:
                put_px(img, x, y, fol[1])
            else:
                put_px(img, x, y, fol[0])
            continue

        # Check if pixel lies on the 3/4 top plane of the wide spinning-top shoulder
        # Top deck ellipse: center (15.5, 10.6), rx=10.6, ry=4.4 -> covers ~8-9px height (35% of crown height!)
        tdx = (x - 15.5) / 10.6
        tdy = (y - 10.6) / 4.4
        top_dist = tdx * tdx + tdy * tdy

        leaf_noise = ((x * 7 + y * 13) % 5 == 0) or (rng.random() < 0.14)

        if top_dist <= 1.0:
            # Visible clipped top plane of the spinning-top shoulder
            light = -0.55 * tdx - 0.55 * tdy
            if top_dist > 0.78 and tdy > 0.25:
                # Crisp clipped shoulder ridge edge facing viewer
                col = fol[6] if tdx < 0.15 else fol[5]
            elif light > 0.22:
                col = fol[6] if leaf_noise else fol[5]
            elif light > -0.18:
                col = fol[5] if not leaf_noise else lwn[4]
            else:
                col = fol[4] if not leaf_noise else fol[3]
            put_px(img, x, y, col)
        else:
            # Pointed lower conical front face below the shoulder ridge
            vert_prog = (y - 11.0) / 13.0  # 0 near shoulder, 1 at bottom point
            light = -0.65 * nx - 0.38 * vert_prog
            if y <= 14 and nx < 0.1:
                # Upper shoulder overhang catch-light
                col = fol[4] if not leaf_noise else fol[5]
            elif light > 0.18:
                col = fol[4] if leaf_noise else fol[3]
            elif light > -0.15:
                col = fol[3] if not leaf_noise else fol[2]
            elif light > -0.45:
                col = fol[2] if not leaf_noise else fol[1]
            else:
                col = fol[1]
            put_px(img, x, y, col)

    # Cast subtle shadow on the wide top deck directly right/below the upper leafy knob
    for y in range(7, 11):
        for x in range(15, 22):
            dx = (x - 17.2) / 4.2
            dy = (y - 8.8) / 2.0
            if dx * dx + dy * dy <= 1.0 and (x, y) in body_pixels:
                put_px(img, x, y, fol[2] if dx + dy > 0 else fol[3])

    # 4. Short leafy knob / finial at top center of the spinning top (x ~ 11..20, y ~ 2..9)
    knob_pixels = {}
    for y in range(2, 10):
        for x in range(11, 21):
            dx = (x - 15.5) / 4.2
            dy = (y - 5.6) / 3.3
            if dx * dx + dy * dy <= 1.0:
                knob_pixels[(x, y)] = (dx, dy)

    for (x, y), (dx, dy) in knob_pixels.items():
        is_k_edge = any((x + ox, y + oy) not in knob_pixels for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_k_edge:
            if dy > 0.35:
                # Neck crease where knob sits on wide top shoulder
                put_px(img, x, y, fol[1] if dx < -0.2 else fol[0])
            elif dx < 0 and dy < 0:
                put_px(img, x, y, fol[1])
            else:
                put_px(img, x, y, fol[0])
        else:
            # Top plane of the knob itself (y <= 5) vs front of knob (y >= 6)
            k_top_d = ((x - 15.3) / 3.0) ** 2 + ((y - 4.3) / 1.5) ** 2
            if k_top_d <= 1.0:
                put_px(img, x, y, fol[6] if (dx + dy < -0.1) else fol[5])
            else:
                light = -0.6 * dx - 0.4 * dy
                if light > 0.15:
                    put_px(img, x, y, fol[5])
                elif light > -0.2:
                    put_px(img, x, y, fol[4])
                else:
                    put_px(img, x, y, fol[2])

    # Tiny clipped boxwood leaf tufts along silhouette to break sterile geometry while keeping manicured look
    tufts = [
        (5, 10, fol[1]), (26, 10, fol[0]), (4, 13, fol[1]), (27, 13, fol[0]),
        (7, 17, fol[1]), (24, 17, fol[0]), (10, 20, fol[1]), (21, 20, fol[0]),
        (13, 3, fol[5]), (12, 10, fol[6]), (9, 11, fol[6])
    ]
    for tx, ty, tc in tufts:
        if (tx, ty) in body_pixels or (tx, ty) in knob_pixels:
            put_px(img, tx, ty, tc)

    return img


def draw_lemon(img, cx, cy, orientation="v"):
    yel = P["yellow"]
    # Plump bright yellow lemon with 3D shading + dark outline so heavy fruit pops against green foliage
    if orientation == "v":
        # 4x5 plump vertical lemon with tiny nipple tip at bottom
        pts = [
            (0, -2), (1, -2),
            (-1, -1), (0, -1), (1, -1), (2, -1),
            (-1, 0), (0, 0), (1, 0), (2, 0),
            (-1, 1), (0, 1), (1, 1), (2, 1),
            (0, 2), (1, 2)
        ]
        pt_set = set(pts)
        for dx, dy in pts:
            is_edge = any((dx + nx, dy + ny) not in pt_set for nx, ny in [(-1, 0), (1, 0), (0, -1), (0, 1)])
            if is_edge:
                if dx <= 0 and dy <= -1:
                    c = yel[2]
                elif dx + dy >= 2:
                    c = yel[0]
                else:
                    c = yel[1]
            else:
                if dx == 0 and dy == -1:
                    c = yel[5]
                elif dx == 0 and dy == 0:
                    c = yel[4]
                else:
                    c = yel[3]
            put_px(img, cx + dx, cy + dy, c)
        # Bright specular highlight & bottom tip
        put_px(img, cx, cy - 1, yel[5])
        put_px(img, cx, cy, yel[4])
        put_px(img, cx + 1, cy, yel[3])
        put_px(img, cx + 1, cy + 1, yel[2])
    else:
        # Compact 3x4 lemon
        pts = [
            (0, -1), (1, -1),
            (-1, 0), (0, 0), (1, 0), (2, 0),
            (-1, 1), (0, 1), (1, 1), (2, 1),
            (0, 2), (1, 2)
        ]
        for dx, dy in pts:
            if (dx, dy) == (0, 0):
                c = yel[5]
            elif (dx, dy) in [(1, 0), (0, 1)]:
                c = yel[4]
            elif (dx, dy) == (1, 1):
                c = yel[3]
            elif dx + dy <= 0:
                c = yel[2]
            else:
                c = yel[0] if (dy == 2 or dx == 2) else yel[1]
            put_px(img, cx + dx, cy + dy, c)


def make_forked_lemon_pair():
    # id: "fa-garden-redcurrant-standard-pair", exact 32x48 px
    # Two short lemon trunks fork low from one root mound, with heavy yellow fruit pulling the two leafy crowns apart into a wide V.
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    pave = P["pavement"]
    asph = P["asphalt"]
    soil = P["soil"]
    earth = P["earth"]
    wood = P["wood"]
    fol = P["foliage"]
    grn = P["green"]

    # 1. Wide ground contact shadow reflecting both splayed crowns & central root mound
    fill_ellipse(img, 15.5, 43.0, 13.0, 3.6, pave[1])
    fill_ellipse(img, 15.5, 43.0, 9.5, 2.5, asph[1])
    fill_ellipse(img, 7.5, 42.2, 5.5, 2.2, pave[1])
    fill_ellipse(img, 23.5, 42.5, 5.5, 2.2, pave[1])

    # 2. Central earthen root mound with 3/4 top plane and gnarled surface roots (y = 37..45, x = 7..24)
    mound_pts = {}
    for y in range(37, 46):
        for x in range(6, 26):
            dx = (x - 15.5) / 8.8
            dy = (y - 41.5) / 3.6
            # Slightly flatter bottom, rounded mound top
            eff_dy = dy * (1.15 if dy < 0 else 0.95)
            d2 = dx * dx + eff_dy * eff_dy
            if d2 <= 1.0:
                mound_pts[(x, y)] = (dx, dy)

    for (x, y), (dx, dy) in mound_pts.items():
        is_edge = any((x + ox, y + oy) not in mound_pts for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge:
            put_px(img, x, y, soil[0])
        else:
            # Top plane of soil mound vs darker front face
            top_m = ((x - 15.5) / 7.2) ** 2 + ((y - 39.8) / 1.9) ** 2
            tex = ((x * 5 + y * 3) % 4 == 0)
            if top_m <= 1.0:
                if dx < -0.15:
                    put_px(img, x, y, earth[4] if tex else soil[4])
                else:
                    put_px(img, x, y, soil[3] if not tex else soil[2])
            else:
                if dx < -0.25 and dy < 0.35:
                    put_px(img, x, y, soil[3])
                elif dx < 0.25:
                    put_px(img, x, y, soil[2] if not tex else soil[1])
                else:
                    put_px(img, x, y, soil[1])

    # Small mossy grass tufts around root mound collar
    moss_tufts = [(9, 41), (10, 42), (21, 42), (22, 41), (14, 43), (15, 43)]
    for mx, my in moss_tufts:
        put_px(img, mx, my, P["moss"][2] if mx < 16 else P["moss"][1])

    # 3. Low-forking twin short lemon trunks forming a wide V from the single root collar
    # Root collar merges at (15.5, 39.5), splits immediately at y=37:
    # Left trunk leans strongly left-upward from (14.5, 39) -> (7.5, 25)
    # Right trunk leans strongly right-upward from (16.5, 39) -> (23.8, 26)
    trunk_pixels = {}  # (x, y) -> (nx_local, side)

    # Shared low root collar & surface roots
    for t_step in range(20):
        t = t_step / 19.0
        # Left root flare
        rx_l = 14.5 - 3.5 * t
        ry_l = 39.0 + 2.2 * t
        fill_r = 1.6 * (1.0 - 0.4 * t)
        for y in range(37, 43):
            for x in range(9, 22):
                if (x - rx_l) ** 2 + (y - ry_l) ** 2 <= fill_r ** 2:
                    trunk_pixels[(x, y)] = ((x - rx_l) / max(1.0, fill_r), "collar")
        # Right root flare
        rx_r = 16.5 + 3.5 * t
        ry_r = 39.0 + 2.2 * t
        for y in range(37, 43):
            for x in range(10, 23):
                if (x - rx_r) ** 2 + (y - ry_r) ** 2 <= fill_r ** 2:
                    trunk_pixels[(x, y)] = ((x - rx_r) / max(1.0, fill_r), "collar")

    # Left leaning short trunk (bowed slightly outward under fruit weight)
    for step in range(45):
        t = step / 44.0
        # Quadratic bezier: (14.8, 39.0) -> (11.2, 33.0) -> (7.2, 24.5)
        cx = (1 - t) ** 2 * 14.8 + 2 * (1 - t) * t * 10.8 + t ** 2 * 7.2
        cy = (1 - t) ** 2 * 39.0 + 2 * (1 - t) * t * 32.5 + t ** 2 * 24.5
        rad = 2.15 - 0.55 * t
        for y in range(int(cy - rad - 1), int(cy + rad + 2)):
            for x in range(int(cx - rad - 1), int(cx + rad + 2)):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if d2 <= rad * rad:
                    trunk_pixels[(x, y)] = ((x - cx) / rad, "left")

    # Right leaning short trunk (bowed outward to right into wide V)
    for step in range(45):
        t = step / 44.0
        # Quadratic bezier: (16.2, 39.0) -> (20.4, 33.0) -> (24.0, 25.5)
        cx = (1 - t) ** 2 * 16.2 + 2 * (1 - t) * t * 20.6 + t ** 2 * 24.0
        cy = (1 - t) ** 2 * 39.0 + 2 * (1 - t) * t * 33.0 + t ** 2 * 25.5
        rad = 2.15 - 0.55 * t
        for y in range(int(cy - rad - 1), int(cy + rad + 2)):
            for x in range(int(cx - rad - 1), int(cx + rad + 2)):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if d2 <= rad * rad:
                    trunk_pixels[(x, y)] = ((x - cx) / rad, "right")

    # Carve clean open V-crotch notch above y=36 between the two diverging trunks so the low fork reads unmistakably
    for y in range(25, 37):
        half_gap = (36.8 - y) * 0.42
        for x in range(int(math.ceil(15.5 - half_gap)), int(math.floor(15.5 + half_gap)) + 1):
            if (x, y) in trunk_pixels:
                del trunk_pixels[(x, y)]

    # Render trunks with bark texture, top-left lighting, and wood[0] outline
    for (x, y), (nx, side) in trunk_pixels.items():
        is_edge = any((x + ox, y + oy) not in trunk_pixels for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge:
            put_px(img, x, y, wood[0])
        else:
            bark_grain = ((x + y * 2) % 3 == 0)
            under_crown_shadow = (y < 29)
            if under_crown_shadow:
                put_px(img, x, y, wood[2] if nx < -0.1 else wood[1])
            elif nx < -0.25:
                put_px(img, x, y, wood[5] if bark_grain else wood[4])
            elif nx < 0.2:
                put_px(img, x, y, wood[4] if bark_grain else wood[3])
            else:
                put_px(img, x, y, wood[2] if bark_grain else wood[1])

    # 4. Twin leafy crowns pulled wide apart into a broad V, leaving clear open sky V-gap in upper center!
    # Left crown: centered around (7.5, 17.5), drooping slightly outer-left/downward under heavy fruit
    # Right crown: centered around (24.0, 18.5), drooping slightly outer-right/downward under heavy fruit
    rng = random.Random(7731)

    def build_crown(blobs, top_center, top_rx, top_ry):
        c_pixels = {}
        for bx, by, brx, bry in blobs:
            for y in range(max(0, int(by - bry - 1)), min(47, int(by + bry + 2))):
                for x in range(max(0, int(bx - brx - 1)), min(31, int(bx + brx + 2))):
                    dx = (x - bx) / brx
                    dy = (y - by) / bry
                    if dx * dx + dy * dy <= 1.0:
                        c_pixels[(x, y)] = (dx, dy)

        tcx, tcy = top_center
        for (x, y) in c_pixels:
            is_edge = any((x + ox, y + oy) not in c_pixels for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
            if is_edge:
                if y < tcy and x < tcx:
                    put_px(img, x, y, fol[1])
                else:
                    put_px(img, x, y, fol[0])
                continue

            # Overall normalized coords relative to crown center
            gx = (x - tcx) / (top_rx * 1.15)
            gy = (y - (tcy + 2.5)) / (top_ry * 1.65)

            # 3/4 top plane check (~38% of crown vertical height)
            tdx = (x - tcx) / top_rx
            tdy = (y - tcy) / top_ry
            in_top = (tdx * tdx + tdy * tdy <= 1.0)

            dapple = ((x * 11 + y * 7) % 5 == 0) or (rng.random() < 0.16)
            cluster_hi = ((x // 2 + y // 2) % 3 == 0)

            if in_top:
                light = -0.55 * tdx - 0.55 * tdy
                if light > 0.18:
                    col = fol[6] if (dapple or cluster_hi) else fol[5]
                elif light > -0.25:
                    col = fol[5] if not dapple else grn[4]
                else:
                    col = fol[4] if cluster_hi else fol[3]
                put_px(img, x, y, col)
            else:
                light = -0.58 * gx - 0.45 * gy
                if light > 0.22:
                    col = fol[5] if dapple else fol[4]
                elif light > -0.08:
                    col = fol[4] if cluster_hi else fol[3]
                elif light > -0.38:
                    col = fol[3] if dapple else fol[2]
                else:
                    col = fol[1] if not dapple else fol[2]
                put_px(img, x, y, col)

        return c_pixels

    # Left crown sub-foliage clusters (x spans ~ 1..14, y spans ~ 7..29; drooping outer-left & bottom)
    left_blobs = [
        (7.5, 15.5, 6.2, 6.2),   # main upper canopy dome
        (4.8, 19.5, 4.2, 5.8),   # heavy outer-left drooping bough
        (9.5, 20.5, 4.4, 5.2),   # inner-front lower foliage cluster
        (6.8, 12.0, 4.8, 3.8),   # upper 3/4 crown cap
        (3.8, 23.2, 3.0, 3.8),   # low weeping outer tip pulled down by lemons
        (11.2, 16.5, 3.2, 4.0),  # inner shoulder (stops at x=14 so x=15..16 stays wide open V)
    ]
    build_crown(left_blobs, top_center=(7.4, 13.0), top_rx=5.3, top_ry=3.3)

    # Right crown sub-foliage clusters (x spans ~ 17..30, y spans ~ 8..30; drooping outer-right & bottom)
    right_blobs = [
        (24.0, 16.5, 6.2, 6.2),  # main upper canopy dome
        (26.8, 20.5, 4.2, 5.8),  # heavy outer-right drooping bough
        (21.8, 21.5, 4.4, 5.2),  # inner-front lower foliage cluster
        (24.5, 13.0, 4.8, 3.8),  # upper 3/4 crown cap
        (27.8, 24.2, 3.0, 3.8),  # low weeping outer tip pulled down by lemons
        (20.2, 17.5, 3.2, 4.0),  # inner shoulder (starts at x=17 so central V cleft is crisp!)
    ]
    build_crown(right_blobs, top_center=(24.2, 14.0), top_rx=5.3, top_ry=3.3)

    # 5. Leafy highlight clusters over top-left surfaces of each crown for crisp RPG readability
    leaf_accents = [
        (5, 10, fol[6]), (6, 10, fol[6]), (8, 11, fol[6]), (4, 13, fol[6]),
        (3, 17, fol[5]), (7, 16, fol[5]), (10, 14, fol[5]),
        (22, 11, fol[6]), (23, 11, fol[6]), (25, 12, fol[6]), (20, 14, fol[5]),
        (22, 17, fol[5]), (26, 16, fol[4])
    ]
    for lx, ly, lc in leaf_accents:
        put_px(img, lx, ly, lc)

    # 6. Heavy yellow lemons hanging prominently on outer & lower boughs, visually weighing both crowns outward
    # Small woody/green fruit stems first
    fruit_list = [
        # Left crown heavy hanging lemons (concentrated on outer-left & lower drooping rim)
        (2, 23, "v"),
        (6, 25, "v"),
        (10, 23, "c"),
        (4, 17, "v"),
        (9, 17, "c"),
        (6, 12, "c"),
        # Right crown heavy hanging lemons (concentrated on outer-right & lower drooping rim)
        (28, 24, "v"),
        (24, 26, "v"),
        (20, 23, "c"),
        (27, 18, "v"),
        (22, 18, "c"),
        (25, 13, "c"),
    ]

    for fx, fy, orient in fruit_list:
        put_px(img, fx, fy - 2 if orient == "c" else fy - 3, fol[1])
        draw_lemon(img, fx, fy, orient)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-garden-cornucopia-planter": (make_cornucopia_planter(), (32, 32)),
        "fa-garden-bowling-green-topiary": (make_bowling_green_topiary(), (32, 32)),
        "fa-garden-redcurrant-standard-pair": (make_forked_lemon_pair(), (32, 48)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()