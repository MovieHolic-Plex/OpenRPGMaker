import math
import os
import random
import sys
from PIL import Image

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
VALID_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def is_border_4(mask, x, y, w=32, h=32):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def draw_contact_shadow(img, cx, cy, rx, ry):
    sh = RAMPS["asphalt"]
    for y in range(img.height):
        for x in range(img.width):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                put_px(img, x, y, sh[0] if d <= 0.72 else sh[1])


def build_copper_funnel_nest():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cu = RAMPS["orange"]  # 6 copper shades from dark #4a2028 to bright #f6cc7c

    # Soft opaque ground contact shadow shifted slightly bottom-right
    draw_contact_shadow(img, cx=16.0, cy=26.6, rx=13.5, ry=3.8)

    def draw_rim(cy_top, cy_bot, rx, ry, is_top_rim=False):
        mask = set()
        steps = 16
        for y in range(32):
            for x in range(32):
                for s in range(steps + 1):
                    t = s / steps
                    cy = cy_top + (cy_bot - cy_top) * t
                    rx_t = rx - 0.35 * abs(2.0 * t - 1.0)
                    if ((x - 15.5) / rx_t) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                        mask.add((x, y))
                        break

        border = {(x, y) for (x, y) in mask if is_border_4(mask, x, y)}
        for (x, y) in mask:
            if (x, y) in border:
                put_px(img, x, y, cu[0])
                continue

            nx = (x - 15.5) / rx
            y_front = cy_bot + ry * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))
            d_bot = y_front - y

            if not is_top_rim:
                if d_bot <= 1.6:
                    # Curved lower roll of rim
                    if nx < -0.25:
                        col = cu[3]
                    elif nx < 0.35:
                        col = cu[2]
                    else:
                        col = cu[1]
                elif d_bot <= 2.75:
                    # Bright metallic rim ledge
                    if nx < 0.05:
                        col = cu[5]
                    elif nx < 0.50:
                        col = cu[4]
                    else:
                        col = cu[3]
                else:
                    # Shadow cast by the nested funnel resting directly above
                    col = cu[2] if nx < -0.55 else cu[1]
            else:
                # Uppermost broad rim shows its full 3/4 top elliptical ledge
                r_top = math.sqrt(((x - 15.5) / rx) ** 2 + ((y - cy_top) / ry) ** 2)
                if y > cy_top and d_bot <= 1.55:
                    if nx < -0.25:
                        col = cu[3]
                    elif nx < 0.35:
                        col = cu[2]
                    else:
                        col = cu[1]
                elif y > cy_top and d_bot <= 2.75:
                    if nx < 0.10:
                        col = cu[5]
                    elif nx < 0.52:
                        col = cu[4]
                    else:
                        col = cu[3]
                else:
                    # Upper horizontal copper ledge encircling the cone
                    angle_l = -nx * 0.7 - ((y - cy_top) / ry) * 0.5
                    if angle_l > 0.22 and r_top > 0.72:
                        col = cu[5]
                    elif angle_l > -0.18:
                        col = cu[4]
                    elif angle_l > -0.52:
                        col = cu[3]
                    else:
                        col = cu[2]
            put_px(img, x, y, col)

    # Three nested broad copper rims from ground upward
    draw_rim(cy_top=23.5, cy_bot=25.3, rx=13.6, ry=4.0, is_top_rim=False)
    draw_rim(cy_top=19.5, cy_bot=21.3, rx=12.8, ry=3.9, is_top_rim=False)
    draw_rim(cy_top=15.6, cy_bot=17.3, rx=12.0, ry=3.8, is_top_rim=True)

    # Conical body of the uppermost inverted funnel
    cone_info = {}
    steps = 64
    for s in range(steps + 1):
        t = s / steps
        cy = 15.4 * (1.0 - t) + 8.5 * t
        rx = 9.7 * (1.0 - t) + 3.2 * t
        ry = 3.0 * (1.0 - t) + 1.1 * t
        for y in range(6, 20):
            for x in range(4, 28):
                val = ((x - 15.5) / rx) ** 2 + ((y - cy) / ry) ** 2
                if val <= 1.0:
                    nx = (x - 15.5) / rx
                    ny = (y - cy) / ry
                    cone_info[(x, y)] = (t, nx, ny)

    cone_mask = set(cone_info.keys())
    for (x, y), (t, nx, ny) in cone_info.items():
        # Outline outer slanted cone walls and base crease
        left_out = (x - 1, y) not in cone_mask
        right_out = (x + 1, y) not in cone_mask
        bot_out = (x, y + 1) not in cone_mask
        top_out = (x, y - 1) not in cone_mask

        if left_out or right_out or top_out:
            put_px(img, x, y, cu[0])
            continue
        if bot_out:
            # Crease where cone meets the bright horizontal rim ledge
            if nx < -0.25:
                put_px(img, x, y, cu[2])
            elif nx < 0.35:
                put_px(img, x, y, cu[1])
            else:
                put_px(img, x, y, cu[0])
            continue

        # Diagonal metallic sheen from top-left across the conical surface
        if -0.56 <= nx <= -0.34 and ny > -0.35:
            col = cu[5]
        elif -0.74 <= nx <= -0.16:
            col = cu[4]
        elif nx < -0.74:
            col = cu[3]
        elif nx <= 0.22:
            col = cu[3]
        elif nx <= 0.58:
            col = cu[2]
        elif nx <= 0.84:
            col = cu[1]
        else:
            col = cu[2]  # Subtle metallic bounce along right edge

        put_px(img, x, y, col)

    # Riveted lap-seam detail along right-front of the copper cone
    for rx_p, ry_p in ((18, 11), (19, 13), (20, 15)):
        if (rx_p, ry_p) in cone_mask:
            put_px(img, rx_p, ry_p, cu[1])
            put_px(img, rx_p - 1, ry_p, cu[4])

    # Reinforced copper neck collar at base of spout (y = 8..9)
    collar_cols = {12: cu[0], 13: cu[4], 14: cu[5], 15: cu[4], 16: cu[3], 17: cu[2], 18: cu[1], 19: cu[0]}
    for x, c in collar_cols.items():
        put_px(img, x, 8, c)
    for x in range(13, 19):
        put_px(img, x, 9, cu[1] if x >= 16 else cu[2])
    put_px(img, 12, 9, cu[0])
    put_px(img, 19, 9, cu[0])

    # Short vertical cylindrical spout pointing straight up (y = 2..7, x = 13..18)
    for y in range(4, 8):
        put_px(img, 13, y, cu[0])
        put_px(img, 14, y, cu[4])
        put_px(img, 15, y, cu[5])
        put_px(img, 16, y, cu[3])
        put_px(img, 17, y, cu[1])
        put_px(img, 18, y, cu[0])

    # 3/4 circular spout top rim and dark interior opening
    for x in range(14, 18):
        put_px(img, x, 2, cu[0])
    put_px(img, 13, 3, cu[0])
    put_px(img, 14, 3, cu[5])
    put_px(img, 15, 3, cu[0])  # Dark spout opening
    put_px(img, 16, 3, cu[0])  # Dark spout opening
    put_px(img, 17, 3, cu[3])
    put_px(img, 18, 3, cu[0])

    put_px(img, 13, 4, cu[0])
    put_px(img, 14, 4, cu[5])
    put_px(img, 15, 4, cu[5])  # Bright front lip of spout opening
    put_px(img, 16, 4, cu[4])
    put_px(img, 17, 4, cu[2])
    put_px(img, 18, 4, cu[0])

    return img


def build_walnut_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dw = RAMPS["darkwood"]   # Low wooden foot
    sh = RAMPS["cha"]        # Carved walnut-shell bin (8 shades)
    nut = RAMPS["floorwood"] # Chunky brown nuts

    # Ground contact shadow
    draw_contact_shadow(img, cx=16.0, cy=27.2, rx=12.4, ry=3.1)

    # 1. Low wooden foot cradling the shell
    foot_mask = set()
    for y in range(23, 30):
        for x in range(5, 27):
            in_ring = y >= 24 and y <= 28 and (((x - 15.5) / 10.6) ** 2 + ((y - 25.3) / 3.4) ** 2 <= 1.0)
            in_left_foot = (5 <= x <= 10 and 24 <= y <= 28) or (6 <= x <= 10 and y == 29)
            in_right_foot = (21 <= x <= 26 and 24 <= y <= 28) or (21 <= x <= 25 and y == 29)
            if in_ring or in_left_foot or in_right_foot:
                foot_mask.add((x, y))

    for (x, y) in foot_mask:
        if is_border_4(foot_mask, x, y):
            put_px(img, x, y, dw[0])
        else:
            if x <= 10:
                if y == 25:
                    col = dw[5] if x <= 8 else dw[4]
                elif y <= 27:
                    col = dw[4] if x <= 8 else dw[3]
                else:
                    col = dw[2]
            elif x <= 20:
                col = dw[3] if (y == 26 and x <= 15) else (dw[2] if y <= 27 else dw[1])
            else:
                col = dw[3] if y == 25 else (dw[2] if y <= 27 else dw[1])
            put_px(img, x, y, col)

    # 2. Upright deeply grooved back half of the carved walnut shell (y = 1..16)
    def back_half_width(y):
        widths = {
            1: 1.6,
            2: 3.8,
            3: 6.1,
            4: 7.9,
            5: 9.2,
            6: 10.0,
            7: 10.5,
            8: 10.6,
            9: 10.6,
            10: 10.5,
            11: 10.4,
            12: 10.2,
            13: 9.9,
            14: 9.6,
            15: 9.2,
            16: 8.8,
        }
        return widths.get(y, 0.0)

    back_mask = set()
    for y in range(1, 17):
        hw = back_half_width(y)
        for x in range(32):
            if abs(x - 15.5) <= hw:
                back_mask.add((x, y))

    cavity_mask = set()
    for (x, y) in back_mask:
        hw = back_half_width(y)
        if 5 <= y <= 14 and abs(x - 15.5) <= hw - 2.3 and (x, y - 3) in back_mask:
            cavity_mask.add((x, y))

    for (x, y) in back_mask:
        if is_border_4(back_mask, x, y):
            put_px(img, x, y, sh[0])
            continue

        # Visible 3/4 top dome thickness curving over the upright shell
        is_top_dome = (x, y - 2) not in back_mask and y <= 8
        if is_top_dome:
            if abs(x - 15.5) in (3.5, 6.5) and y >= 3:
                col = sh[3] if x < 15.5 else sh[2]
            else:
                if x < 13:
                    col = sh[7]
                elif x <= 16:
                    col = sh[6]
                elif x <= 20:
                    col = sh[5]
                else:
                    col = sh[4]
            put_px(img, x, y, col)
            continue

        # Central vertical walnut septum ridge
        if x in (15, 16) and 4 <= y <= 14:
            put_px(img, x, y, sh[6] if x == 15 else sh[3])
            continue

        # Deeply grooved concave walnut chambers on left and right of septum
        if (x, y) in cavity_mask:
            if x < 15:
                dx = 15 - x
                v = (y - 4) - (dx // 2)
                if v % 3 == 0:
                    col = sh[0] if dx >= 3 else sh[1]
                elif v % 3 == 1:
                    col = sh[6] if (y <= 7 and dx <= 4) else sh[5]
                else:
                    col = sh[3]
            else:
                dx = x - 16
                v = (y - 4) - (dx // 2)
                if v % 3 == 0:
                    col = sh[0] if dx >= 2 else sh[1]
                elif v % 3 == 1:
                    col = sh[4]
                else:
                    col = sh[2]
            put_px(img, x, y, col)
        else:
            # Thick carved woody shell wall around the upright perimeter
            if x < 15.5:
                col = sh[6] if y <= 9 else sh[5]
            else:
                col = sh[5] if y <= 8 else (sh[4] if y <= 12 else sh[3])
            put_px(img, x, y, col)

    # 3. Lower horizontal carved walnut-shell bowl (y = 13..26)
    def rim_ry(x):
        return 3.9 + 0.65 * max(0.0, 1.0 - abs(x - 15.5) / 3.5)

    bowl_mask = set()
    for y in range(12, 27):
        for x in range(2, 30):
            ry_e = rim_ry(x)
            in_rim = ((x - 15.5) / 13.1) ** 2 + ((y - 16.5) / ry_e) ** 2 <= 1.0
            in_belly = y >= 16 and (((x - 15.5) / 12.6) ** 2 + ((y - 17.5) / 8.8) ** 2 <= 1.0)
            if in_rim or in_belly:
                bowl_mask.add((x, y))

    for (x, y) in bowl_mask:
        # Let upright back half stay visible where it rises above the back inner bowl
        if (x, y) in back_mask and y <= 15 and abs(x - 15.5) <= 9.2:
            continue

        if is_border_4(bowl_mask, x, y):
            put_px(img, x, y, sh[0])
            continue

        ry_e = rim_ry(x)
        r_rim = math.sqrt(((x - 15.5) / 13.1) ** 2 + ((y - 16.5) / ry_e) ** 2)
        y_rim_front = 16.5 + ry_e * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - 15.5) / 13.1) ** 2)))

        if y <= y_rim_front:
            if r_rim >= 0.78:
                col = sh[7] if x < 11 else (sh[6] if x < 18 else sh[5])
            else:
                col = sh[1]  # Dark interior of bin before filling with nuts
        else:
            # Carved exterior walnut belly with deep vertical/radial grooves
            nx = (x - 15.5) / 12.6
            if nx < -0.38:
                base = 5
            elif nx < 0.12:
                base = 4
            elif nx < 0.55:
                base = 3
            else:
                base = 2

            if (x, y + 2) not in bowl_mask:
                base = max(1, base - 1)

            g = int(round((x - 15.5) * (1.0 + 0.045 * (y - 18))))
            if g in (-10, -7, -4, -1, 2, 5, 8, 11):
                idx = max(1, base - 2)
            elif g in (-11, -8, -5, -2, 1, 4, 7, 10):
                idx = min(6, base + 1)
            else:
                idx = base
            col = sh[idx]
        put_px(img, x, y, col)

    # 4. Heaped scoop of chunky brown nuts filling the walnut bowl
    nuts_spec = [
        (10.2, 13.6, 2.2, 1.6),
        (13.8, 12.9, 2.4, 1.7),
        (17.4, 13.0, 2.3, 1.7),
        (20.8, 13.8, 2.2, 1.6),
        (8.0, 15.2, 2.3, 1.6),
        (11.8, 14.6, 2.5, 1.8),
        (15.6, 14.1, 2.6, 1.9),
        (19.3, 14.7, 2.4, 1.7),
        (22.8, 15.4, 2.2, 1.6),
        (6.6, 16.7, 2.1, 1.5),
        (10.0, 16.7, 2.5, 1.7),
        (13.8, 16.9, 2.6, 1.8),
        (17.6, 16.8, 2.5, 1.8),
        (21.1, 16.7, 2.3, 1.6),
        (24.2, 16.6, 2.0, 1.5),
    ]

    for cx_n, cy_n, rx_n, ry_n in nuts_spec:
        x0 = int(math.floor(cx_n - rx_n - 1))
        x1 = int(math.ceil(cx_n + rx_n + 1))
        y0 = int(math.floor(cy_n - ry_n - 1))
        y1 = int(math.ceil(cy_n + ry_n + 1))
        n_mask = set()
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx_n) / rx_n) ** 2 + ((y - cy_n) / ry_n) ** 2 <= 1.0:
                    n_mask.add((x, y))

        for (x, y) in n_mask:
            if is_border_4(n_mask, x, y):
                # Dark crevice around each individual chunky nut
                col = nut[0] if (x >= cx_n or y >= cy_n) else nut[1]
            else:
                dx = (x - cx_n) / rx_n
                dy = (y - cy_n) / ry_n
                if dx + dy < -0.35:
                    col = nut[5] if cy_n < 15.5 else nut[4]
                elif dx + dy < 0.20:
                    col = nut[4] if cx_n < 18.0 else nut[3]
                elif dx + dy < 0.60:
                    col = nut[3]
                else:
                    col = nut[2]
            put_px(img, x, y, col)

    # 5. Re-draw front carved rim lip of the lower walnut shell over bottom edge of nuts
    for y in range(17, 22):
        for x in range(3, 29):
            if (x, y) not in bowl_mask or is_border_4(bowl_mask, x, y):
                continue
            ry_e = rim_ry(x)
            y_rim_front = 16.5 + ry_e * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - 15.5) / 13.1) ** 2)))
            y_inner_front = 16.3 + (ry_e - 1.4) * math.sqrt(
                max(0.0, 1.0 - min(1.0, ((x - 15.5) / 11.2) ** 2))
            )
            if y_inner_front <= y <= y_rim_front + 0.45:
                if y < y_inner_front + 0.85:
                    put_px(img, x, y, sh[0])  # Crisp inner bowl rim line holding the nuts
                else:
                    if x < 12:
                        col = sh[7]
                    elif x < 18:
                        col = sh[6]
                    elif x < 23:
                        col = sh[5]
                    else:
                        col = sh[4]
                    put_px(img, x, y, col)

    return img


def build_cane_stool_stack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    hn = RAMPS["yellow"]  # Honey-colored woven cane rims
    wd = RAMPS["wood"]    # Cane poles, inner frame & cross-braces
    cd = RAMPS["cedar"]   # Pale cane end-grain caps on upturned short legs

    # Ground contact shadow
    draw_contact_shadow(img, cx=16.0, cy=26.8, rx=13.0, ry=3.6)

    def draw_woven_rim(cy_top, cy_bot, rx, ry, is_upper=False):
        mask = set()
        steps = 16
        for y in range(32):
            for x in range(32):
                for s in range(steps + 1):
                    t = s / steps
                    cy = cy_top + (cy_bot - cy_top) * t
                    # Slight barrel bulge so left/right silhouette shows 3 distinct stacked rims
                    rx_t = rx - 0.65 * ((2.0 * t - 1.0) ** 2)
                    if ((x - 15.5) / rx_t) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                        mask.add((x, y))
                        break

        border = {(x, y) for (x, y) in mask if is_border_4(mask, x, y)}
        for (x, y) in mask:
            if (x, y) in border:
                put_px(img, x, y, hn[0])
                continue

            nx = (x - 15.5) / rx
            y_bot_curve = cy_bot + ry * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))
            row_in_rim = int(round(y_bot_curve - y))

            if x <= 9:
                light_idx = 4
            elif x <= 15:
                light_idx = 3
            elif x <= 21:
                light_idx = 2
            else:
                light_idx = 1

            is_over = ((x // 2) + row_in_rim) % 2 == 0
            idx = light_idx + (1 if is_over else 0)

            if not is_upper and row_in_rim >= 3:
                idx = max(1, idx - 1)

            put_px(img, x, y, hn[min(5, max(1, idx))])
        return mask

    # Three nested honey-colored woven rims across the front
    draw_woven_rim(cy_top=22.2, cy_bot=25.5, rx=12.7, ry=3.9, is_upper=False)
    draw_woven_rim(cy_top=18.2, cy_bot=21.5, rx=12.7, ry=3.9, is_upper=False)
    top_mask = draw_woven_rim(cy_top=13.8, cy_bot=17.5, rx=12.7, ry=4.0, is_upper=True)

    # Upper inverted seat plane (3/4 top view of seat underside at cy = 13.8)
    for y in range(9, 19):
        for x in range(3, 29):
            if (x, y) not in top_mask or is_border_4(top_mask, x, y):
                continue
            r_top = math.sqrt(((x - 15.5) / 12.1) ** 2 + ((y - 13.8) / 3.9) ** 2)
            if r_top > 1.0:
                continue

            if r_top >= 0.76:
                # Rolled braided top edge of the uppermost honey rim
                braid = (x + y) % 2 == 0
                if x + y < 28:
                    col = hn[5] if braid else hn[4]
                elif x < 21:
                    col = hn[4] if braid else hn[3]
                else:
                    col = hn[3] if braid else hn[2]
                put_px(img, x, y, col)
            elif r_top >= 0.63:
                # Inner wooden seat apron ring
                col = wd[1] if (x + y < 29) else wd[3]
                put_px(img, x, y, col)
            else:
                # Recessed underside of woven cane seat + diagonal wooden cross-braces
                dx = x - 15.5
                dy = (y - 13.8) * 3.0
                d_brace1 = abs(dx - dy)
                d_brace2 = abs(dx + dy)
                if min(d_brace1, d_brace2) <= 1.35:
                    col = wd[4] if x < 16 else wd[3]
                elif min(d_brace1, d_brace2) <= 2.15:
                    col = wd[1]
                else:
                    weave = (x + y) % 2 == 0
                    if x > 14 and y > 13:
                        col = hn[3] if weave else hn[2]
                    else:
                        col = hn[2] if weave else hn[1]
                put_px(img, x, y, col)

    # Four short cane legs projecting straight up above the upper inverted seat
    def draw_short_leg(x0, y_top, y_bot, is_left_side):
        # Rounded 2px top outline
        put_px(img, x0 + 1, y_top, wd[0])
        put_px(img, x0 + 2, y_top, wd[0])

        # 3/4 circular upturned foot end-grain cap
        put_px(img, x0, y_top + 1, wd[0])
        put_px(img, x0 + 1, y_top + 1, cd[6] if is_left_side else cd[5])
        put_px(img, x0 + 2, y_top + 1, cd[5] if is_left_side else cd[4])
        put_px(img, x0 + 3, y_top + 1, wd[0])

        # Cylindrical cane leg shaft
        c_lit = wd[6] if is_left_side else wd[5]
        c_shd = wd[4] if is_left_side else wd[3]
        y_node = (y_top + y_bot) // 2
        for y in range(y_top + 2, y_bot - 2):
            put_px(img, x0, y, wd[0])
            if y == y_node:
                put_px(img, x0 + 1, y, wd[4] if is_left_side else wd[3])
                put_px(img, x0 + 2, y, wd[2])
            else:
                put_px(img, x0 + 1, y, c_lit)
                put_px(img, x0 + 2, y, c_shd)
            put_px(img, x0 + 3, y, wd[0])

        # Honey-colored rattan lashing collar where each leg joins the upper seat
        for y in (y_bot - 2, y_bot - 1):
            put_px(img, x0, y, hn[0])
            put_px(img, x0 + 1, y, hn[5] if is_left_side else hn[4])
            put_px(img, x0 + 2, y, hn[3] if is_left_side else hn[2])
            put_px(img, x0 + 3, y, hn[0])

        # Rounded socket base and small cast shadow on the seat underside
        put_px(img, x0 + 1, y_bot, wd[0])
        put_px(img, x0 + 2, y_bot, wd[0])
        put_px(img, x0 + 3, y_bot, wd[1])

    # Back pair then front pair (all 4 cleanly separated in 3/4 perspective)
    draw_short_leg(x0=6, y_top=2, y_bot=12, is_left_side=True)
    draw_short_leg(x0=22, y_top=2, y_bot=12, is_left_side=False)
    draw_short_leg(x0=10, y_top=5, y_bot=15, is_left_side=True)
    draw_short_leg(x0=18, y_top=5, y_bot=15, is_left_side=False)

    return img


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-copper-funnel-nest": build_copper_funnel_nest(),
        "fa-market-walnut-bin": build_walnut_bin(),
        "fa-market-cane-stool-stack": build_cane_stool_stack(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, expected_size=(32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()