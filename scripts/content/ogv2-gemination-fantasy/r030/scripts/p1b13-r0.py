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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def C(ramp, idx):
    return PAL[ramp][idx]


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def is_border_4(mask, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def dist_to_segment_proj(px_x, px_y, x0, y0, x1, y1):
    vx = x1 - x0
    vy = y1 - y0
    seg_len2 = vx * vx + vy * vy
    if seg_len2 == 0:
        return 0.0, 0.0, math.hypot(px_x - x0, px_y - y0)
    t = ((px_x - x0) * vx + (px_y - y0) * vy) / seg_len2
    seg_len = math.sqrt(seg_len2)
    nx = -vy / seg_len
    ny = vx / seg_len
    # Ensure normal points down-right (toward shadow direction)
    if nx + ny < 0:
        nx, ny = -nx, -ny
    d = (px_x - x0) * nx + (px_y - y0) * ny
    return t, seg_len, d


def build_bread_bowl_stack():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque contact shadow under the low oval serving board
    for y in range(12, 16):
        for x in range(2, 30):
            dx = (x - 15.5) / 14.0
            dy = (y - 13.3) / 2.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put(px, w, h, x, y, C("ink", 0 if d2 < 0.72 else 1))

    # 2. Low oval serving board (3/4 top plane + front rim)
    board_top = set()
    board_all = set()
    for y in range(6, 15):
        for x in range(1, 31):
            dx = (x - 15.5) / 14.5
            dy_top = (y - 10.0) / 3.4
            dy_bot = (y - 11.1) / 3.4
            in_top = (dx * dx + dy_top * dy_top) <= 1.0
            in_bot = (dx * dx + dy_bot * dy_bot) <= 1.0 and y >= 10
            if in_top:
                board_top.add((x, y))
            if in_top or in_bot:
                board_all.add((x, y))

    for (x, y) in board_all:
        if is_border_4(board_all, x, y):
            put(px, w, h, x, y, C("darkwood", 0))
        elif (x, y) not in board_top or (x, y + 1) not in board_top:
            # Front bevel / vertical rim of board
            shade = 3 if x < 11 else (2 if x < 21 else 1)
            put(px, w, h, x, y, C("darkwood", shade))
        else:
            # Wood-grained top plane lit from top-left
            light = (15.5 - x) * 0.06 + (10.0 - y) * 0.12
            grain = ((x // 3 + y) % 2) * 0.18
            val = light + grain
            if val > 0.45:
                col = C("darkwood", 5)
            elif val > 0.05:
                col = C("darkwood", 4)
            else:
                col = C("darkwood", 3)
            put(px, w, h, x, y, col)

    def draw_rye_loaf(cx, cy_top, rx_top, ry_top, cy_belly, rx_belly, ry_belly, y_min, y_max, slash_pts):
        loaf_mask = set()
        top_mask = set()
        hollow_mask = set()

        for y in range(y_min, y_max + 1):
            for x in range(0, w):
                d_top = ((x - cx) / rx_top) ** 2 + ((y - cy_top) / ry_top) ** 2
                d_bel = ((x - cx) / rx_belly) ** 2 + ((y - cy_belly) / ry_belly) ** 2
                if d_top <= 1.0:
                    top_mask.add((x, y))
                    loaf_mask.add((x, y))
                elif d_bel <= 1.0 and y >= cy_top:
                    loaf_mask.add((x, y))

                d_hol = ((x - cx) / (rx_top - 1.35)) ** 2 + ((y - (cy_top + 0.15)) / (ry_top - 0.85)) ** 2
                if d_hol <= 1.0:
                    hollow_mask.add((x, y))

        # Cast contact shadow onto board bottom-right
        for (x, y) in loaf_mask:
            sx, sy = x + 1, y + 1
            if (sx, sy) in board_all and not is_border_4(board_all, sx, sy):
                put(px, w, h, sx, sy, C("darkwood", 1))

        # Paint loaf body and cut-away top
        for (x, y) in loaf_mask:
            if is_border_4(loaf_mask, x, y):
                put(px, w, h, x, y, C("cha", 0))
                continue

            if (x, y) in hollow_mask:
                # Cream-lined hollow: overhanging top-left inner wall is shaded, bowl floor/right catches top-left light
                nx = (x - cx) / max(1.0, rx_top - 1.35)
                ny = (y - cy_top) / max(1.0, ry_top - 0.85)
                illum = nx * 0.45 + ny * 0.75
                if illum < -0.25:
                    col = C("cream", 1)
                elif illum < 0.05:
                    col = C("cream", 2)
                elif illum < 0.32:
                    col = C("cream", 4)
                elif illum < 0.62:
                    col = C("cream", 5)
                else:
                    col = C("cream", 6)
                put(px, w, h, x, y, col)
            elif (x, y) in top_mask:
                # Cut crumb & crusty top lip surrounding the hollow
                if (x - cx) + (y - cy_top) < 0:
                    put(px, w, h, x, y, C("cream", 4))
                else:
                    put(px, w, h, x, y, C("cha", 6))
            else:
                # Rounded rye crust front face
                nx = (x - cx) / rx_belly
                ny = (y - cy_belly) / ry_belly
                illum = -nx * 0.68 - ny * 0.48
                if illum > 0.35:
                    col = C("cha", 6)
                elif illum > 0.12:
                    col = C("cha", 5)
                elif illum > -0.15:
                    col = C("cha", 4)
                elif illum > -0.42:
                    col = C("cha", 3)
                elif illum > -0.68:
                    col = C("cha", 2)
                else:
                    col = C("cha", 1)
                put(px, w, h, x, y, col)

        # Baker's score slash on front crust
        for sx, sy in slash_pts:
            if (sx, sy) in loaf_mask and not is_border_4(loaf_mask, sx, sy):
                put(px, w, h, sx, sy, C("cha", 2))
            if (sx + 1, sy) in loaf_mask and not is_border_4(loaf_mask, sx + 1, sy):
                put(px, w, h, sx + 1, sy, C("cha", 6))

        return loaf_mask

    # 3. Back-left round rye loaf
    loaf1_mask = draw_rye_loaf(
        cx=9.2, cy_top=3.2, rx_top=5.2, ry_top=2.25,
        cy_belly=6.4, rx_belly=6.0, ry_belly=4.7,
        y_min=1, y_max=11,
        slash_pts=[(6, 7), (7, 8)]
    )

    # Shadow cast by front loaf onto back loaf
    for y in range(4, 11):
        for x in range(11, 15):
            if (x, y) in loaf1_mask and not is_border_4(loaf1_mask, x, y):
                if ((x - 18.8) / 6.8) ** 2 + ((y - 7.6) / 5.2) ** 2 <= 1.15:
                    put(px, w, h, x, y, C("cha", 1))

    # 4. Front-right round rye loaf
    loaf2_mask = draw_rye_loaf(
        cx=18.8, cy_top=4.2, rx_top=5.4, ry_top=2.3,
        cy_belly=7.5, rx_belly=6.3, ry_belly=4.8,
        y_min=2, y_max=12,
        slash_pts=[(15, 8), (16, 9), (17, 10)]
    )

    # 5. One crusty cap leaning diagonally against the front loaf
    cap_mask = set()
    angle = math.radians(52)
    ca, sa = math.cos(angle), math.sin(angle)
    cap_cx, cap_cy = 25.2, 9.4
    for y in range(5, 14):
        for x in range(21, 30):
            dx = x - cap_cx
            dy = y - cap_cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            # Dome profile: thicker toward upper-right crust, flatter on left cut face
            if (u / 3.9) ** 2 + (v / 2.25) ** 2 <= 1.0:
                cap_mask.add((x, y))

    # Shadow of leaning cap onto front loaf and board
    for (x, y) in cap_mask:
        if (x - 1, y) in loaf2_mask and not is_border_4(loaf2_mask, x - 1, y):
            put(px, w, h, x - 1, y, C("cha", 1))
        if (x, y + 1) in board_all and not is_border_4(board_all, x, y + 1):
            put(px, w, h, x, y + 1, C("darkwood", 1))

    for (x, y) in cap_mask:
        if is_border_4(cap_mask, x, y):
            put(px, w, h, x, y, C("cha", 0))
            continue
        dx = x - cap_cx
        dy = y - cap_cy
        u = dx * ca + dy * sa
        v = -dx * sa + dy * ca
        if v < -0.55:
            # Cut pale crumb edge facing up-left against the loaf
            put(px, w, h, x, y, C("cream", 5 if u < 0 else 3))
        else:
            # Domed golden rye crust
            illum = -u * 0.25 - v * 0.2 + (25.5 - x) * 0.1 + (9.0 - y) * 0.12
            if illum > 0.22:
                col = C("cha", 7)
            elif illum > 0.0:
                col = C("cha", 6)
            elif illum > -0.25:
                col = C("cha", 5)
            else:
                col = C("cha", 3)
            put(px, w, h, x, y, col)

    # Small crusty score slash on the leaning cap
    if (26, 9) in cap_mask and not is_border_4(cap_mask, 26, 9):
        put(px, w, h, 26, 9, C("cha", 2))
    if (25, 9) in cap_mask and not is_border_4(cap_mask, 25, 9):
        put(px, w, h, 25, 9, C("cha", 7))

    return img


def build_corn_husk_basket():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque contact shadow under the willow basket
    for y in range(25, 31):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.8
            dy = (y - 27.6) / 2.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put(px, w, h, x, y, C("ink", 0 if d2 < 0.72 else 1))

    # 2. Back rim and dark interior of the low willow basket
    for y in range(12, 22):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.0
            dy = (y - 16.5) / 4.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.78:
                    put(px, w, h, x, y, C("cedar", 0 if d2 >= 0.90 else 2))
                else:
                    put(px, w, h, x, y, C("wood", 0 if y > 15 else 1))

    # Helper to draw pointed green husk leaves
    def draw_husk_leaf(pts, shade_bias=0, cast_shadow_on=None):
        poly_img = Image.new("L", (w, h), 0)
        ImageDraw.Draw(poly_img).polygon(pts, fill=255)
        p_load = poly_img.load()
        mask = {(x, y) for y in range(h) for x in range(w) if p_load[x, y] > 0}
        if not mask:
            return mask

        if cast_shadow_on is not None:
            for (x, y) in mask:
                for sx, sy in ((x + 1, y + 1), (x, y + 1)):
                    if (sx, sy) in cast_shadow_on and (sx, sy) not in mask:
                        if not is_border_4(cast_shadow_on, sx, sy):
                            put(px, w, h, sx, sy, C("cedar", 1))

        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        cx_leaf = sum(xs) / len(xs)
        cy_leaf = min(ys) + (max(ys) - min(ys)) * 0.35

        for (x, y) in mask:
            if is_border_4(mask, x, y):
                put(px, w, h, x, y, C("foliage", 0))
            else:
                # Central rib highlight & top-left illumination
                dist_mid = abs(x - cx_leaf)
                illum = (cx_leaf - x) * 0.14 + (cy_leaf - y) * 0.12 + shade_bias * 0.22
                if dist_mid < 1.0 and y < max(ys) - 2 and shade_bias >= 0:
                    idx = 6
                elif illum > 0.30:
                    idx = 5
                elif illum > 0.02:
                    idx = 4
                elif illum > -0.28:
                    idx = 3
                else:
                    idx = 2
                idx = max(1, min(6, idx + shade_bias))
                put(px, w, h, x, y, C("foliage", idx))
        return mask

    # 3. Rear cradling green husk leaves behind & between the three cobs
    draw_husk_leaf([(2, 9), (7, 12), (10, 17), (5, 17)], shade_bias=-1)
    draw_husk_leaf([(11, 5), (14, 11), (13, 17), (9, 15)], shade_bias=-1)
    draw_husk_leaf([(20, 5), (22, 15), (18, 17), (17, 11)], shade_bias=-1)
    draw_husk_leaf([(29, 10), (26, 17), (21, 17), (24, 12)], shade_bias=-1)

    # 4. Three golden corn cobs leaning outward
    def draw_corn_cob(x0, y0, x1, y1, r_base):
        cob_mask = set()
        meta = {}
        for y in range(0, h):
            for x in range(0, w):
                t, seg_len, d = dist_to_segment_proj(x, y, x0, y0, x1, y1)
                if -0.06 <= t <= 1.02:
                    tc = max(0.0, min(1.0, t))
                    # Plump barrel taper to rounded cob tip
                    barrel = 1.0 + 0.10 * math.sin(tc * math.pi)
                    tip_cap = math.sqrt(max(0.0, 1.0 - max(0.0, (tc - 0.68) / 0.33) ** 2))
                    rad = r_base * (1.0 - 0.18 * tc) * barrel * tip_cap
                    if rad > 0.4 and abs(d) <= rad:
                        cob_mask.add((x, y))
                        meta[(x, y)] = (tc, seg_len, d, rad)

        for (x, y) in cob_mask:
            if is_border_4(cob_mask, x, y):
                put(px, w, h, x, y, C("yellow", 0))
                continue
            tc, seg_len, d, rad = meta[(x, y)]
            nd = d / max(0.5, rad)  # -1 = top-left lit edge, +1 = bottom-right shaded edge
            u = tc * seg_len
            row_idx = int(math.floor(u / 2.0))
            col_shift = 0.7 if (row_idx % 2 == 1) else 0.0
            v_groove = abs(((d + col_shift + 10.0) % 1.9) - 0.95) < 0.28
            u_groove = abs((u % 2.0) - 1.0) > 0.72
            is_crevice = u_groove or v_groove

            if nd < -0.35:
                col = C("yellow", 3 if is_crevice else 5)
            elif nd < 0.15:
                col = C("yellow", 2 if is_crevice else 4)
            elif nd < 0.58:
                col = C("orange", 3) if is_crevice else C("yellow", 3)
            else:
                col = C("yellow", 1) if is_crevice else C("orange", 3)
            put(px, w, h, x, y, col)

    # Center-back cob, then left outward-leaning cob, then right outward-leaning cob
    draw_corn_cob(15.5, 18.0, 15.5, 2.2, r_base=3.7)
    draw_corn_cob(10.8, 19.0, 4.8, 5.2, r_base=3.55)
    draw_corn_cob(20.2, 19.0, 26.2, 5.5, r_base=3.55)

    # 5. Low willow basket front wall, woven foot-ring, and braided front rim
    basket_front = set()
    rim_front = set()
    for y in range(15, 29):
        for x in range(2, 30):
            # Front arc of the 3/4 rim ellipse
            dx_norm = (x - 15.5) / 12.2
            if abs(dx_norm) <= 1.0:
                y_rim = 16.3 + 4.1 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
                # Tapered basket wall down to elliptical base at y ~ 26..28
                t_wall = max(0.0, min(1.0, (y - 17.0) / 10.5))
                half_w = 12.0 * (1.0 - 0.24 * t_wall)
                dx_body = (x - 15.5) / half_w
                if abs(dx_body) <= 1.0:
                    y_bot = 25.4 + 2.7 * math.sqrt(max(0.0, 1.0 - dx_body * dx_body))
                    if y_rim - 1.0 <= y <= y_bot:
                        basket_front.add((x, y))
                        if y <= y_rim + 1.3:
                            rim_front.add((x, y))

            # Small braided willow side loop handles
            if (2 <= x <= 4 or 27 <= x <= 29) and 15 <= y <= 18:
                basket_front.add((x, y))
                rim_front.add((x, y))

    for (x, y) in basket_front:
        if is_border_4(basket_front, x, y):
            put(px, w, h, x, y, C("cedar", 0))
            continue

        light = (15.5 - x) / 12.0  # +1 left lit, -1 right shaded
        if (x, y) in rim_front:
            # Thick twisted willow rim braid
            twist = (x + y) % 3
            if twist == 0:
                idx = 2 if light < -0.2 else 3
            elif twist == 1:
                idx = 5 if light > 0.1 else 4
            else:
                idx = 6 if light > 0.25 else (4 if light > -0.3 else 3)
            put(px, w, h, x, y, C("cedar", idx))
        else:
            # Horizontal & vertical woven willow wicker ribs
            rib_row = (y % 2 == 0)
            stagger = 1 if ((y // 2) % 2 == 1) else 0
            weave_knot = ((x + stagger) % 3 == 0)
            if weave_knot:
                idx = 2 if light > -0.2 else 1
            elif rib_row:
                idx = 5 if light > 0.25 else (4 if light > -0.25 else 3)
            else:
                idx = 4 if light > 0.25 else (3 if light > -0.25 else 2)
            put(px, w, h, x, y, C("cedar", idx))

    # 6. Broad green husks peeled back in pointed flaps over the front rim
    draw_husk_leaf([(6, 16), (9, 17), (6, 20), (1, 19), (4, 16)], shade_bias=0, cast_shadow_on=basket_front)
    draw_husk_leaf([(25, 16), (27, 16), (30, 19), (25, 20), (22, 17)], shade_bias=-1, cast_shadow_on=basket_front)

    # Three broad pointed front flaps draping cleanly over the willow rim
    draw_husk_leaf([(7, 17), (12, 18), (11, 21), (7, 25), (6, 20)], shade_bias=0, cast_shadow_on=basket_front)
    draw_husk_leaf([(13, 18), (18, 18), (18, 22), (15, 26), (13, 22)], shade_bias=0, cast_shadow_on=basket_front)
    draw_husk_leaf([(19, 18), (24, 17), (25, 20), (24, 25), (20, 21)], shade_bias=0, cast_shadow_on=basket_front)

    return img


def build_tilt_top_table():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque contact shadow under the three-footed pedestal
    shadow_lobes = [
        (7.2, 26.8, 4.0, 1.7),
        (23.8, 26.8, 4.0, 1.7),
        (14.8, 29.3, 3.8, 1.6),
        (15.5, 26.3, 6.2, 1.9),
    ]
    for y in range(24, 32):
        for x in range(2, 30):
            min_d2 = min(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 for cx, cy, rx, ry in shadow_lobes)
            if min_d2 <= 1.0:
                put(px, w, h, x, y, C("ink", 0 if min_d2 < 0.68 else 1))

    def paint_oak_part(mask, top_depth=2, light_bias=0):
        for (x, y) in mask:
            if is_border_4(mask, x, y):
                put(px, w, h, x, y, C("wood", 0))
                continue
            # Check vertical distance from upper outline -> top plane vs front face
            dist_from_top = 0
            for k in range(1, top_depth + 2):
                if (x, y - k) not in mask:
                    dist_from_top = k
                    break
            if 1 <= dist_from_top <= top_depth:
                idx = 6 if x < 16 else 5
            else:
                idx = 4 if x < 15 else (3 if x < 20 else 2)
            idx = max(1, min(6, idx + light_bias))
            put(px, w, h, x, y, C("wood", idx))

    def make_poly_mask(pts):
        m_img = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m_img).polygon(pts, fill=255)
        ml = m_img.load()
        return {(x, y) for y in range(h) for x in range(w) if ml[x, y] > 0}

    # 2. Three-footed pedestal: left leg, right leg, central turned column, front-center leg
    left_leg = make_poly_mask([(14, 21), (9, 23), (5, 25), (5, 27), (9, 27), (14, 25)])
    right_leg = make_poly_mask([(17, 21), (22, 23), (26, 25), (26, 27), (22, 27), (17, 25)])
    paint_oak_part(left_leg, top_depth=2, light_bias=0)
    paint_oak_part(right_leg, top_depth=2, light_bias=-1)

    # Central turned oak column
    col_mask = set()
    for y in range(18, 27):
        half_w = 3.6 if 21 <= y <= 23 else 2.8
        for x in range(11, 21):
            if abs(x - 15.5) <= half_w:
                col_mask.add((x, y))
    for (x, y) in col_mask:
        if is_border_4(col_mask, x, y):
            put(px, w, h, x, y, C("wood", 0))
        else:
            nx = (x - 15.5) / 3.5
            if y == 20:
                idx = 1  # shadow under tilted tabletop
            elif nx < -0.35:
                idx = 6 if y == 21 else 5
            elif nx < 0.25:
                idx = 4
            else:
                idx = 2
            put(px, w, h, x, y, C("wood", idx))

    # Third splayed leg projecting toward front-center in 3/4 view
    front_leg = make_poly_mask([(14, 23), (17, 23), (18, 28), (17, 30), (12, 30), (12, 27)])
    paint_oak_part(front_leg, top_depth=2, light_bias=0)

    # 3. Round oak tabletop tilted nearly upright (~70 deg) exposing its underside
    top_rim_mask = set()
    under_mask = set()
    table_all = set()
    cx_t, rx_t, ry_t = 15.5, 11.6, 8.6
    for y in range(1, 21):
        for x in range(3, 29):
            d_rim = ((x - cx_t) / rx_t) ** 2 + ((y - 9.6) / ry_t) ** 2
            d_und = ((x - cx_t) / rx_t) ** 2 + ((y - 11.4) / ry_t) ** 2
            if d_rim <= 1.0:
                top_rim_mask.add((x, y))
                table_all.add((x, y))
            if d_und <= 1.0:
                under_mask.add((x, y))
                table_all.add((x, y))

    for (x, y) in table_all:
        if is_border_4(table_all, x, y):
            put(px, w, h, x, y, C("wood", 0))
            continue

        if (x, y) not in under_mask:
            # Clearly visible 3/4 top rim / thick edge plane of the tilted oak tabletop
            put(px, w, h, x, y, C("wood", 6 if x < 17 else (5 if x < 22 else 4)))
        elif is_border_4(under_mask, x, y):
            # Bevel seam separating top thickness from exposed underside
            put(px, w, h, x, y, C("wood", 2 if y < 11 else 0))
        else:
            # Molded outer lip + planked oak underside field
            d_inner = ((x - cx_t) / (rx_t - 1.8)) ** 2 + ((y - 11.4) / (ry_t - 1.5)) ** 2
            illum = (15.5 - x) * 0.045 + (11.4 - y) * 0.055
            if d_inner > 1.0:
                # Molded rim around underside
                idx = 5 if illum > 0.1 else (4 if illum > -0.2 else 2)
            else:
                # Recessed underside planks with vertical joinery seams
                if x in (11, 20):
                    idx = 2
                else:
                    grain = ((y // 3 + x) % 4 == 0)
                    if illum > 0.22:
                        idx = 5 if not grain else 4
                    elif illum > -0.15:
                        idx = 4 if not grain else 3
                    else:
                        idx = 3 if not grain else 2
            put(px, w, h, x, y, C("wood", idx))

    # 4. Broad underside brace (projecting H-batten oak cleat assembly)
    brace_mask = set()
    for y in range(7, 17):
        for x in range(9, 23):
            in_left_batten = (9 <= x <= 12) and (7 <= y <= 16)
            in_right_batten = (19 <= x <= 22) and (7 <= y <= 16)
            in_cross_block = (9 <= x <= 22) and (9 <= y <= 15)
            if in_left_batten or in_right_batten or in_cross_block:
                brace_mask.add((x, y))

    # Drop shadow from projecting brace onto underside planks
    for (x, y) in brace_mask:
        for sx, sy in ((x + 1, y + 1), (x, y + 1)):
            if (sx, sy) in under_mask and (sx, sy) not in brace_mask:
                if not is_border_4(table_all, sx, sy):
                    put(px, w, h, sx, sy, C("wood", 1))

    dowel_pts = {(10, 9), (20, 9), (10, 14), (20, 14)}
    for (x, y) in brace_mask:
        if is_border_4(brace_mask, x, y):
            # Lit top edge bevel vs dark bottom/right outline
            if (x, y - 1) not in brace_mask and (x, y + 1) in brace_mask and 9 < x < 22:
                put(px, w, h, x, y, C("wood", 1))
            else:
                put(px, w, h, x, y, C("wood", 0))
        elif (x, y) in dowel_pts:
            put(px, w, h, x, y, C("wood", 1))
        elif (x, y - 2) not in brace_mask:
            # Visible 3/4 top ledge plane of the projecting underside brace
            put(px, w, h, x, y, C("wood", 6 if x < 18 else 5))
        else:
            # Front face of the broad oak brace
            put(px, w, h, x, y, C("wood", 5 if (x < 14 and y < 13) else (4 if x < 19 else 3)))

    # 5. Hinged brass catch near the front (lower) edge of the tilted tabletop
    brass_pixels = {
        # Upper outline
        (14, 15): 0, (15, 15): 0, (16, 15): 0, (17, 15): 0,
        # Upper brass mounting plate
        (13, 16): 0, (14, 16): 5, (15, 16): 4, (16, 16): 4, (17, 16): 2, (18, 16): 0,
        # Horizontal hinge barrel & knuckle seam
        (13, 17): 0, (14, 17): 2, (15, 17): 5, (16, 17): 1, (17, 17): 4, (18, 17): 0,
        # Lower hinged brass flap
        (13, 18): 0, (14, 18): 4, (15, 18): 3, (16, 18): 3, (17, 18): 2, (18, 18): 0,
        # Protruding brass latch tongue at the front edge
        (14, 19): 0, (15, 19): 4, (16, 19): 2, (17, 19): 0,
        (15, 20): 0, (16, 20): 0,
    }
    for (bx, by), shade_idx in brass_pixels.items():
        put(px, w, h, bx, by, C("yellow", shade_idx))

    return img


def validate_sprite(img, sprite_id, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")

    px = img.load()
    opaque_pixels = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_pixels += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                    )
    if opaque_pixels == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-bread-bowl-stack", 32, 16, build_bread_bowl_stack()),
        ("fa-tavern-corn-husk-basket", 32, 32, build_corn_husk_basket()),
        ("fa-tavern-tilt-top-table", 32, 32, build_tilt_top_table()),
    ]

    for sprite_id, exp_w, exp_h, img in sprites:
        validate_sprite(img, sprite_id, exp_w, exp_h)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()