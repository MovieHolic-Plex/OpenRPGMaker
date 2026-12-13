import math
import os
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


def C(ramp, idx):
    return PAL[ramp][idx]


def put_px(img, x, y, color):
    ix = int(x)
    iy = int(y)
    w, h = img.size
    if 0 <= ix < w and 0 <= iy < h:
        img.putpixel((ix, iy), color)


def draw_contact_shadow(img, cx, cy, rx, ry):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 <= 0.48:
                    put_px(img, x, y, C("ink", 0))
                elif d2 <= 0.80:
                    put_px(img, x, y, C("asphalt", 0))
                else:
                    put_px(img, x, y, C("pavement", 0))


def draw_flatbread(img, cx, cy, rx, ry, blisters):
    w, h = img.size
    mask = set()
    for y in range(h):
        for x in range(w):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                mask.add((x, y))

    for (x, y) in mask:
        is_edge = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, C("cedar", 0))
            continue

        nx = (x - cx) / rx
        ny = (y - cy) / ry
        d2 = nx * nx + ny * ny
        light = -0.62 * nx - 0.78 * ny

        if d2 > 0.56:
            if light > 0.25:
                col = C("cream", 6)
            elif light > -0.10:
                col = C("cream", 5)
            elif light > -0.45:
                col = C("cream", 3)
            else:
                col = C("cedar", 4)
        else:
            if light > 0.30:
                col = C("cream", 5)
            elif light > -0.05:
                col = C("cream", 4)
            elif light > -0.40:
                col = C("cream", 3)
            else:
                col = C("cedar", 5)
        put_px(img, x, y, col)

    for bx, by, style in blisters:
        if (bx, by) in mask:
            put_px(img, bx, by, C("wood", 0) if style == 0 else C("floorwood", 1))
        if (bx - 1, by - 1) in mask:
            put_px(img, bx - 1, by - 1, C("cream", 6))
        if (bx + 1, by) in mask and not any(
            (bx + 1 + dx, by + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        ):
            put_px(img, bx + 1, by, C("cedar", 3))


def make_bread_basket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    # 1. Contact shadow under broad flat foot
    draw_contact_shadow(img, 15.5, 28.4, 10.2, 2.2)

    # 2. Broad flat woven palm foot (3/4 oval disc base)
    foot_mask = set()
    for y in range(22, 30):
        for x in range(5, 27):
            dx = (x - 15.5) / 9.4
            dy_top = (y - 24.8) / 2.1
            dy_bot = (y - 26.5) / 2.2
            in_top = (dx * dx + dy_top * dy_top) <= 1.0
            in_bot = (dx * dx + dy_bot * dy_bot) <= 1.0
            in_mid = abs(dx) <= 1.0 and 24.8 <= y <= 26.5
            if in_top or in_bot or in_mid:
                foot_mask.add((x, y))

    for (x, y) in foot_mask:
        is_edge = any((x + dx, y + dy) not in foot_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, C("straw", 0))
            continue
        nx = (x - 15.5) / 9.4
        dy_top = (y - 24.8) / 2.1
        if dy_top * dy_top + nx * nx <= 0.92 and y <= 26:
            # Top plane of broad flat foot
            if abs(x - 15.5) <= 5.2 and y <= 25:
                col = C("straw", 1)
            elif nx < -0.35:
                col = C("straw", 4)
            elif nx < 0.25:
                col = C("straw", 3)
            else:
                col = C("straw", 2)
        else:
            # Front braided edge of foot
            stitch = (x % 2 == 0)
            if nx < -0.3:
                col = C("straw", 4) if stitch else C("straw", 3)
            elif nx < 0.35:
                col = C("straw", 3) if stitch else C("straw", 2)
            else:
                col = C("straw", 2) if stitch else C("straw", 1)
        put_px(img, x, y, col)

    # 3. Crescent basket curve equations
    def crescent_bounds(x):
        u = (x - 15.5) / 14.0
        if abs(u) > 1.0:
            return None
        one_m = max(0.0, 1.0 - u * u)
        y_tip = 5.5
        y_back = int(round(y_tip + 7.2 * one_m))
        y_front = int(round(y_tip + 12.0 * one_m))
        y_bot = int(round(y_tip + 18.7 * (one_m ** 0.76)))
        return y_back, y_front, y_bot

    # Back wall / interior cavity of crescent palm basket
    back_mask = set()
    for x in range(2, 30):
        b = crescent_bounds(x)
        if b is None:
            continue
        y_back, y_front, y_bot = b
        for y in range(y_back, y_bot + 1):
            back_mask.add((x, y))

    for (x, y) in back_mask:
        b = crescent_bounds(x)
        if b is None:
            continue
        y_back, y_front, y_bot = b
        is_edge = any((x + dx, y + dy) not in back_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge or y == y_back:
            put_px(img, x, y, C("straw", 0))
        elif y == y_back + 1:
            put_px(img, x, y, C("straw", 3) if x < 16 else C("straw", 2))
        else:
            weave = ((x + y) % 2 == 0)
            if x < 15:
                put_px(img, x, y, C("straw", 1) if weave else C("straw", 0))
            else:
                put_px(img, x, y, C("straw", 2) if weave else C("straw", 1))

    # 4. Three upright rounds of blistered flatbread tucked inside the trough
    draw_flatbread(
        img, 9.7, 11.2, 4.0, 5.2,
        [(8, 9, 0), (10, 11, 1), (8, 13, 1), (11, 8, 0)]
    )
    draw_flatbread(
        img, 21.3, 11.2, 4.0, 5.2,
        [(20, 9, 1), (22, 11, 0), (20, 13, 0), (23, 9, 1)]
    )
    draw_flatbread(
        img, 15.5, 10.6, 4.3, 5.5,
        [(14, 8, 0), (17, 9, 1), (15, 12, 0), (17, 13, 1), (13, 11, 1)]
    )

    # 5. Front wall, braided front rim, and pointed crescent horns
    front_mask = set()
    for x in range(2, 30):
        b = crescent_bounds(x)
        if b is None:
            continue
        y_back, y_front, y_bot = b
        top_y = min(y_front, y_bot)
        for y in range(top_y, y_bot + 1):
            front_mask.add((x, y))
    front_mask.update({(1, 5), (2, 5), (2, 6), (30, 5), (29, 5), (29, 6)})

    for (x, y) in front_mask:
        is_edge = any((x + dx, y + dy) not in front_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        b = crescent_bounds(x)
        if is_edge or b is None:
            put_px(img, x, y, C("straw", 0))
            continue

        y_back, y_front, y_bot = b
        nx = (x - 15.5) / 13.5
        ny = (y - y_front) / max(1.0, float(y_bot - y_front))

        if y <= y_front + 1:
            braid = (x % 2 == 0)
            if nx < -0.25:
                col = C("straw", 5) if braid else C("straw", 4)
            elif nx < 0.35:
                col = C("straw", 4) if braid else C("straw", 3)
            else:
                col = C("straw", 3) if braid else C("straw", 2)
        else:
            weave = ((x + y) % 2 == 0)
            shade = -0.55 * nx - 0.50 * (ny - 0.35)
            if shade > 0.22:
                col = C("straw", 5) if weave else C("straw", 4)
            elif shade > -0.08:
                col = C("straw", 4) if weave else C("straw", 3)
            elif shade > -0.35:
                col = C("straw", 3) if weave else C("straw", 2)
            else:
                col = C("straw", 2) if weave else C("straw", 1)
        put_px(img, x, y, col)

    # Crisp horn tip highlights
    put_px(img, 2, 6, C("straw", 5))
    put_px(img, 3, 7, C("straw", 5))
    put_px(img, 29, 6, C("straw", 3))
    put_px(img, 28, 7, C("straw", 3))

    return img


def draw_fan_wedge(img, stalk_pts, hub_x, hub_y, top_y, x_left, x_right):
    # Draw curved stalk connecting trunk to fan hub
    for i in range(len(stalk_pts) - 1):
        x0, y0 = stalk_pts[i]
        x1, y1 = stalk_pts[i + 1]
        steps = int(math.ceil(max(abs(x1 - x0), abs(y1 - y0), 1.0) * 2))
        for s in range(steps + 1):
            t = s / float(steps)
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            ix = int(round(cx))
            iy = int(round(cy))
            put_px(img, ix - 2, iy, C("floorwood", 0))
            put_px(img, ix - 1, iy, C("floorwood", 5))
            put_px(img, ix, iy, C("floorwood", 3))
            put_px(img, ix + 1, iy, C("floorwood", 1))
            put_px(img, ix + 2, iy, C("floorwood", 0))

    # Filled fan wedge from hub (hub_x, hub_y) up to (x_left..x_right, top_y)
    wedge_mask = set()
    iy_top = int(round(top_y))
    iy_hub = int(round(hub_y))
    span_y = max(1, iy_hub - iy_top)
    for y in range(iy_top, iy_hub + 1):
        t = (iy_hub - y) / float(span_y)
        t_exp = t ** 0.85
        lx = int(round((hub_x - 1.5) * (1.0 - t_exp) + x_left * t_exp))
        rx = int(round((hub_x + 1.5) * (1.0 - t_exp) + x_right * t_exp))
        for x in range(lx, rx + 1):
            wedge_mask.add((x, y))

    for (x, y) in wedge_mask:
        is_edge = any((x + dx, y + dy) not in wedge_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, C("floorwood", 0))
        else:
            put_px(img, x, y, C("floorwood", 2) if x <= hub_x else C("floorwood", 1))

    # Radiating ochre fan ribs
    num_ribs = 4 if (x_right - x_left) <= 10 else 5
    for r_idx in range(num_ribs):
        frac = r_idx / float(num_ribs - 1)
        tx = int(round(x_left + 1 + frac * (x_right - x_left - 2)))
        if frac < 0.35:
            rib_col = C("floorwood", 5)
        elif frac < 0.70:
            rib_col = C("floorwood", 4)
        else:
            rib_col = C("floorwood", 3)
        steps = int(math.ceil(max(abs(tx - hub_x), abs(iy_top - iy_hub), 1.0) * 2))
        for s in range(1, steps):
            st = s / float(steps)
            px_x = int(round(hub_x + (tx - hub_x) * st))
            px_y = int(round(iy_hub + (iy_top - iy_hub) * st))
            if (px_x, px_y) in wedge_mask:
                put_px(img, px_x, px_y, rib_col)

    # Collar node ring at hub
    hx = int(round(hub_x))
    for dx, col in ((-2, 0), (-1, 5), (0, 4), (1, 2), (2, 0)):
        put_px(img, hx + dx, iy_hub, C("floorwood", col))


def draw_green_crown(img, puffs, cx, cy, rx, ry):
    w, h = img.size
    mask = set()
    for y in range(h):
        for x in range(w):
            for px, py, prx, pry in puffs:
                dx = (x - px) / prx
                dy = (y - py) / pry
                if dx * dx + dy * dy <= 1.0:
                    mask.add((x, y))
                    break

    for (x, y) in mask:
        is_edge = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, C("foliage", 0))
            continue

        nx = (x - cx) / rx
        ny = (y - cy) / ry
        global_light = -0.52 * nx - 0.80 * ny

        best_local = -2.0
        for px, py, prx, pry in puffs:
            ldx = (x - px) / prx
            ldy = (y - py) / pry
            if ldx * ldx + ldy * ldy <= 1.0:
                loc = -0.55 * ldx - 0.75 * ldy
                if loc > best_local:
                    best_local = loc

        shade = 0.65 * global_light + 0.35 * best_local
        leaf_dither = ((x * 3 + y * 5) % 4 == 0)

        if shade > 0.46:
            col = C("foliage", 6)
        elif shade > 0.20:
            col = C("foliage", 6) if leaf_dither and ny < -0.15 else C("foliage", 5)
        elif shade > -0.08:
            col = C("foliage", 4)
        elif shade > -0.34:
            col = C("foliage", 3)
        elif shade > -0.58:
            col = C("foliage", 2)
        else:
            col = C("foliage", 1)
        put_px(img, x, y, col)


def draw_apricot(img, left_x, top_y):
    pattern = [
        "..S..",
        ".OOO.",
        "OHLMO",
        "OLMDO",
        "OMDBO",
        ".OOO.",
    ]
    cmap = {
        "S": C("foliage", 5),
        "O": C("orange", 0),
        "H": C("orange", 5),
        "L": C("orange", 4),
        "M": C("orange", 3),
        "D": C("red", 3),
        "B": C("orange", 1),
    }
    for dy, row in enumerate(pattern):
        for dx, ch in enumerate(row):
            if ch != ".":
                put_px(img, left_x + dx, top_y + dy - 1, cmap[ch])


def make_apricot_fan_tree():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Contact shadow
    draw_contact_shadow(img, 15.5, 44.3, 8.8, 2.2)

    # 2. Short ochre trunk with flared root base (y=33..44)
    trunk_mask = set()
    for y in range(33, 45):
        if y <= 39:
            half_w = 3.6
        elif y == 40:
            half_w = 4.0
        elif y == 41:
            half_w = 4.6
        elif y == 42:
            half_w = 5.4
        elif y == 43:
            half_w = 6.0
        else:
            half_w = 4.5
        for x in range(int(math.ceil(15.5 - half_w)), int(math.floor(15.5 + half_w)) + 1):
            if y == 44 and x in (13, 18):
                continue
            trunk_mask.add((x, y))

    for (x, y) in trunk_mask:
        is_edge = any((x + dx, y + dy) not in trunk_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, C("floorwood", 0))
            continue
        nx = (x - 15.5) / 4.2
        bark_ring = (y in (36, 39, 42))
        if nx < -0.35:
            col = C("floorwood", 4) if bark_ring else C("floorwood", 5)
        elif nx < 0.08:
            col = C("floorwood", 3) if bark_ring else C("floorwood", 4)
        elif nx < 0.45:
            col = C("floorwood", 2) if bark_ring else C("floorwood", 3)
        else:
            col = C("floorwood", 1) if bark_ring else C("floorwood", 2)
        put_px(img, x, y, col)

    # 3. Three fan-shaped ochre branches dividing from the short trunk
    draw_fan_wedge(img, [(15.5, 34), (15.5, 28), (15.5, 22)], 15.5, 22, 14, 10, 21)
    draw_fan_wedge(img, [(13.5, 35), (9.5, 33), (7.0, 31)], 7.0, 31, 25, 2, 12)
    draw_fan_wedge(img, [(17.5, 35), (21.5, 33), (24.0, 31)], 24.0, 31, 25, 19, 29)

    # Re-blend trunk crotch smoothly where the three branches divide
    for y in range(34, 37):
        put_px(img, 14, y, C("floorwood", 5))
        put_px(img, 15, y, C("floorwood", 4))
        put_px(img, 16, y, C("floorwood", 3))
        put_px(img, 17, y, C("floorwood", 2))

    # 4. Top-center compact green crown + pair of large orange apricots
    center_puffs = [
        (15.5, 8.2, 7.6, 5.4),
        (10.0, 9.2, 4.2, 3.8),
        (21.0, 9.2, 4.2, 3.8),
        (12.2, 5.8, 4.6, 3.8),
        (18.8, 6.0, 4.4, 3.6),
    ]
    draw_green_crown(img, center_puffs, 15.5, 8.0, 9.2, 6.0)
    draw_apricot(img, 10, 10)
    draw_apricot(img, 16, 10)

    # 5. Left compact green crown + pair of large orange apricots
    left_puffs = [
        (6.5, 20.0, 4.8, 4.2),
        (4.0, 20.8, 3.1, 3.2),
        (9.2, 20.8, 3.1, 3.2),
        (6.3, 18.0, 3.8, 3.0),
    ]
    draw_green_crown(img, left_puffs, 6.5, 20.0, 5.8, 4.8)
    draw_apricot(img, 2, 21)
    draw_apricot(img, 7, 21)

    # 6. Right compact green crown + pair of large orange apricots
    right_puffs = [
        (24.5, 20.0, 4.8, 4.2),
        (21.8, 20.8, 3.1, 3.2),
        (27.0, 20.8, 3.1, 3.2),
        (24.7, 18.0, 3.8, 3.0),
    ]
    draw_green_crown(img, right_puffs, 24.5, 20.0, 5.8, 4.8)
    draw_apricot(img, 20, 21)
    draw_apricot(img, 25, 21)

    return img


def draw_fleshy_leaf(img, p0, p1, p2, side):
    w, h = img.size
    top_mask = set()
    full_mask = set()

    steps = 40
    spine = []
    for i in range(steps + 1):
        t = i / float(steps)
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        rad = 1.4 + 1.55 * math.sin(math.pi * (t ** 0.72))
        if t > 0.88:
            rad *= (1.0 - (t - 0.88) / 0.14)
        spine.append((bx, by, max(0.8, rad), t))

    for y in range(h):
        for x in range(w):
            for bx, by, rad, _ in spine:
                dx = x - bx
                dy = (y - by) * 1.15
                if dx * dx + dy * dy <= rad * rad:
                    top_mask.add((x, y))
                    full_mask.add((x, y))
                    if y + 1 < h:
                        full_mask.add((x, y + 1))
                    break

    for (x, y) in full_mask:
        is_edge = any((x + dx, y + dy) not in full_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, C("green", 0))
            continue

        if (x, y + 1) not in top_mask or ((x, y + 2) not in full_mask and y >= 11):
            if (x, y - 1) in top_mask and (x, y + 1) not in top_mask:
                put_px(img, x, y, C("green", 1) if side == 1 else C("green", 2))
                continue

        if (x, y - 1) not in full_mask or (x - 1, y - 1) not in full_mask:
            put_px(img, x, y, C("green", 5) if side == -1 else C("green", 4))
        else:
            if side == -1:
                col = C("green", 4) if y <= 11 else C("green", 3)
            else:
                col = C("green", 4) if (x < 24 and y <= 10) else C("green", 3)
            put_px(img, x, y, col)


def make_camel_bell_planter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Contact shadow under red clay foot
    draw_contact_shadow(img, 15.5, 28.5, 9.5, 2.0)

    # 2. Red clay foot (terracotta ring cradle at bottom y=22..29)
    clay_mask = set()
    for y in range(22, 30):
        for x in range(6, 26):
            dx_top = (x - 15.5) / 8.0
            dy_top = (y - 23.6) / 2.2
            dx_bot = (x - 15.5) / 8.8
            dy_bot = (y - 26.7) / 2.3
            in_top = (dx_top * dx_top + dy_top * dy_top) <= 1.0
            in_bot = (dx_bot * dx_bot + dy_bot * dy_bot) <= 1.0
            t = max(0.0, min(1.0, (y - 23.6) / 3.1))
            rx_mid = 8.0 * (1.0 - t) + 8.8 * t
            in_mid = 23.6 <= y <= 26.7 and abs(x - 15.5) <= rx_mid
            if in_top or in_bot or in_mid:
                if y == 29 and 14 <= x <= 17:
                    continue
                clay_mask.add((x, y))

    for (x, y) in clay_mask:
        is_edge = any((x + dx, y + dy) not in clay_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, C("brick", 0))
            continue
        nx = (x - 15.5) / 8.5
        if y <= 24 and abs(x - 15.5) <= 6.2:
            put_px(img, x, y, C("brick", 1))
        elif nx < -0.45:
            put_px(img, x, y, C("brick", 6))
        elif nx < -0.10:
            put_px(img, x, y, C("brick", 5))
        elif nx < 0.30:
            put_px(img, x, y, C("brick", 4))
        elif nx < 0.65:
            put_px(img, x, y, C("brick", 3))
        else:
            put_px(img, x, y, C("brick", 2))

    # 3. Overturned brass camel bell body (mouth-up, dome resting inside clay foot)
    bell_mask = set()
    for y in range(10, 26):
        for x in range(4, 28):
            dx_rim = (x - 15.5) / 11.2
            dy_rim1 = (y - 13.4) / 3.9
            dy_rim2 = (y - 14.6) / 4.0
            in_rim = (dx_rim * dx_rim + dy_rim1 * dy_rim1 <= 1.0) or (
                dx_rim * dx_rim + dy_rim2 * dy_rim2 <= 1.0
            )
            in_body = False
            if 14 <= y <= 24:
                t = (y - 14.0) / 10.0
                rx_b = 9.2 * ((1.0 - t) ** 1.35) + 5.8 * (1.0 - (1.0 - t) ** 1.35)
                if y >= 23:
                    dy_d = (y - 22.5) / 2.4
                    dx_d = (x - 15.5) / 6.0
                    in_body = (dx_d * dx_d + dy_d * dy_d) <= 1.0
                else:
                    in_body = abs(x - 15.5) <= rx_b
            if in_rim or in_body:
                bell_mask.add((x, y))

    for (x, y) in bell_mask:
        is_edge = any((x + dx, y + dy) not in bell_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, C("yellow", 0))
            continue

        dx_rim = (x - 15.5) / 11.2
        dy_rim1 = (y - 13.4) / 3.9
        dy_rim2 = (y - 14.6) / 4.0
        in_upper_rim = (dx_rim * dx_rim + dy_rim1 * dy_rim1 <= 1.0) or (
            y <= 17
            and dx_rim * dx_rim + dy_rim2 * dy_rim2 <= 1.0
            and y <= 14.6 + 3.6 * math.sqrt(max(0.0, 1.0 - dx_rim * dx_rim))
        )

        if in_upper_rim and y <= 17:
            light = -0.60 * dx_rim - 0.50 * dy_rim1
            if light > 0.32 or (-0.65 <= dx_rim <= -0.15 and y >= 15):
                col = C("yellow", 5)
            elif light > 0.0:
                col = C("yellow", 4)
            elif light > -0.32:
                col = C("yellow", 3)
            else:
                col = C("yellow", 2)
        else:
            nx = (x - 15.5) / 7.2
            engraved = (y == 20 and (x % 2 == 0)) or (y == 21 and (x % 2 == 1))
            if engraved:
                col = C("yellow", 4) if nx < -0.15 else (C("orange", 2) if nx < 0.35 else C("yellow", 1))
            else:
                if -0.62 <= nx <= -0.25:
                    col = C("yellow", 5)
                elif nx < -0.62:
                    col = C("yellow", 4)
                elif nx < 0.15:
                    col = C("yellow", 3)
                elif nx < 0.55:
                    col = C("yellow", 2)
                else:
                    col = C("yellow", 1)
        put_px(img, x, y, col)

    # Re-draw front collar rim of red clay foot overlapping bottom of brass dome
    for x in range(8, 24):
        nx = (x - 15.5) / 8.0
        y_lip = int(round(23.8 + 1.5 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        put_px(img, x, y_lip, C("brick", 0))
        if y_lip + 1 <= 27:
            if nx < -0.3:
                lip_col = C("brick", 6)
            elif nx < 0.25:
                lip_col = C("brick", 5)
            else:
                lip_col = C("brick", 3)
            put_px(img, x, y_lip + 1, lip_col)

    # 4. Dark soil cavity inside the flared brass mouth
    for y in range(10, 17):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.2
            dy = (y - 13.3) / 2.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.76:
                    put_px(img, x, y, C("yellow", 1) if y >= 14 else C("soil", 0))
                elif dy < -0.2:
                    put_px(img, x, y, C("soil", 0))
                else:
                    put_px(img, x, y, C("soil", 2) if (x + y) % 3 == 0 else C("soil", 1))

    # 5. Two fleshy succulent leaves emerging from bell mouth over left and right rim
    draw_fleshy_leaf(img, (11.5, 13.0), (6.5, 10.2), (2.2, 10.6), side=-1)
    draw_fleshy_leaf(img, (19.5, 13.0), (24.5, 10.2), (28.8, 10.6), side=1)

    for sx, sy in ((5, 14), (6, 15), (25, 15), (26, 14)):
        if (sx, sy) in bell_mask:
            put_px(img, sx, sy, C("yellow", 1))

    # 6. Single broad white flower centered in the flared rim
    petals = [
        (12.2, 5.0, 3.6, 2.6),
        (18.8, 5.0, 3.6, 2.6),
        (10.8, 8.2, 3.9, 2.6),
        (20.2, 8.2, 3.9, 2.6),
        (15.5, 10.2, 4.3, 2.5),
    ]

    flower_mask = {}
    for p_idx, (px, py, prx, pry) in enumerate(petals):
        p_set = set()
        for y in range(1, 15):
            for x in range(6, 26):
                dx = (x - px) / prx
                dy = (y - py) / pry
                if dx * dx + dy * dy <= 1.0:
                    p_set.add((x, y))
        for (x, y) in p_set:
            is_p_edge = any((x + dx, y + dy) not in p_set for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            flower_mask[(x, y)] = (p_idx, is_p_edge)

    all_flower = set(flower_mask.keys())
    for (x, y), (p_idx, is_p_edge) in flower_mask.items():
        is_outer = any((x + dx, y + dy) not in all_flower for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            put_px(img, x, y, C("white", 0))
            continue

        nx_g = (x - 15.5) / 7.5
        ny_g = (y - 7.6) / 5.2
        dist_center = math.hypot(x - 15.5, (y - 7.6) * 1.25)

        if is_p_edge and dist_center > 2.0:
            put_px(img, x, y, C("white", 2) if nx_g < 0 else C("white", 1))
            continue

        light = -0.55 * nx_g - 0.65 * ny_g + 0.12 * (dist_center - 2.5)
        if dist_center < 2.9:
            col = C("white", 3) if light > 0 else C("white", 2)
        elif light > 0.35:
            col = C("white", 6)
        elif light > 0.05:
            col = C("white", 5)
        elif light > -0.25:
            col = C("white", 4)
        else:
            col = C("white", 3)
        put_px(img, x, y, col)

    # Golden-orange stamen center
    stamen = [
        (14, 7, C("yellow", 5)),
        (15, 7, C("yellow", 4)),
        (16, 7, C("orange", 4)),
        (17, 7, C("orange", 3)),
        (15, 6, C("yellow", 5)),
        (16, 6, C("yellow", 4)),
        (14, 8, C("orange", 3)),
        (15, 8, C("orange", 2)),
        (16, 8, C("orange", 2)),
        (17, 8, C("orange", 1)),
    ]
    for sx, sy, scol in stamen:
        put_px(img, sx, sy, scol)

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    random.seed(1337)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-caravan-crescent-bread-basket", (32, 32), make_bread_basket()),
        ("fa-oasis-apricot-fan-tree", (32, 48), make_apricot_fan_tree()),
        ("fa-desert-camel-bell-planter", (32, 32), make_camel_bell_planter()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()