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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_allowed_rgbs():
    allowed = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            allowed.add(rgba[:3])
    return allowed


ALLOWED_RGBS = build_allowed_rgbs()


def px(img, x, y, hex_color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def hline(img, x0, x1, y, hex_color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, hex_color)


def vline(img, x, y0, y1, hex_color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, hex_color)


def fill_ellipse_mask(w, h, cx, cy, rx, ry, y_min=0, y_max=None):
    if y_max is None:
        y_max = h - 1
    pts = set()
    for y in range(max(0, y_min), min(h - 1, y_max) + 1):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: pure black #000000 forbidden at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in locked palette"
                    )


def draw_folding_card_table():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    w_ramp = PALETTE["wood"]
    dw_ramp = PALETTE["darkwood"]
    g_ramp = PALETTE["green"]
    y_ramp = PALETTE["yellow"]
    shd_soft = PALETTE["pavement"][0]
    shd_core = PALETTE["ink"][0]

    # 1. Grounded contact shadow under footprint and legs
    for y in range(26, 31):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.2
            dy = (y - 28.3) / 2.2
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, shd_soft)
    for lx in (8, 23):
        hline(img, lx - 2, lx + 2, 29, shd_core)
        hline(img, lx - 1, lx + 1, 30, shd_core)
    hline(img, 5, 7, 27, shd_core)
    hline(img, 24, 26, 27, shd_core)

    # 2. Rear support legs tucked in shadow behind curved apron
    for rx, is_left in ((5, True), (25, False)):
        for y in range(19, 27):
            if is_left:
                px(img, rx, y, dw_ramp[0])
                px(img, rx + 1, y, dw_ramp[3] if y in (22, 23) else dw_ramp[2])
                px(img, rx + 2, y, dw_ramp[0])
            else:
                px(img, rx - 1, y, dw_ramp[0])
                px(img, rx, y, dw_ramp[2] if y in (22, 23) else dw_ramp[1])
                px(img, rx + 1, y, dw_ramp[0])
        hline(img, rx - (0 if is_left else 1), rx + (2 if is_left else 1), 26, dw_ramp[0])

    # 3. Recessed curved walnut apron below horizontal tabletop
    apron_pts = fill_ellipse_mask(32, 32, 15.5, 15.5, 10.8, 8.6, y_min=16, y_max=24)
    for x, y in sorted(apron_pts):
        is_edge = any(
            (x + dx, y + dy) not in apron_pts for dx, dy in ((-1, 0), (1, 0), (0, 1))
        )
        if is_edge:
            px(img, x, y, w_ramp[0])
        else:
            if x < 10:
                col = w_ramp[4]
            elif x < 15:
                col = w_ramp[3]
            elif x < 20:
                col = w_ramp[2]
            else:
                col = w_ramp[1]
            px(img, x, y, col)

    # 4. Horizontal semicircular playing surface + front lip thickness
    horiz_top = fill_ellipse_mask(32, 32, 15.5, 13.0, 12.6, 8.3, y_min=13, y_max=22)
    horiz_lip = {(x, y + 1) for (x, y) in horiz_top} | {(x, y + 2) for (x, y) in horiz_top}

    # Draw front lip thickness first
    for x, y in sorted(horiz_lip):
        if (x, y) in horiz_top:
            continue
        is_bottom_outline = (x, y + 1) not in horiz_lip or x in (3, 28)
        if is_bottom_outline:
            px(img, x, y, w_ramp[0])
        else:
            if x < 10:
                px(img, x, y, w_ramp[4])
            elif x < 16:
                px(img, x, y, w_ramp[3])
            elif x < 22:
                px(img, x, y, w_ramp[2])
            else:
                px(img, x, y, w_ramp[1])

    # 5. Two turned front walnut legs (5px bulbs / 3px necks)
    for cx, is_left in ((8, True), (23, False)):
        hi = w_ramp[6] if is_left else w_ramp[5]
        lit = w_ramp[5] if is_left else w_ramp[4]
        mid = w_ramp[4] if is_left else w_ramp[3]
        shd = w_ramp[2] if is_left else w_ramp[1]

        # y=21: upper collar block under tabletop lip
        row21 = [w_ramp[0], mid, shd, dw_ramp[2], w_ramp[0]]
        for i, c in enumerate(row21):
            px(img, cx - 2 + i, 21, c)
        # y=22: upper turned neck pinch (3px)
        for i, c in enumerate([w_ramp[0], mid, w_ramp[0]]):
            px(img, cx - 1 + i, 22, c)
        # y=23: turned baluster bulb top (5px)
        for i, c in enumerate([w_ramp[0], hi, lit, mid, w_ramp[0]]):
            px(img, cx - 2 + i, 23, c)
        # y=24: turned baluster bulb belly (5px)
        for i, c in enumerate([w_ramp[0], lit, mid, shd, w_ramp[0]]):
            px(img, cx - 2 + i, 24, c)
        # y=25: lower turned neck pinch (3px)
        for i, c in enumerate([w_ramp[0], mid, w_ramp[0]]):
            px(img, cx - 1 + i, 25, c)
        # y=26: turned bun ring (5px)
        for i, c in enumerate([w_ramp[0], lit, mid, shd, w_ramp[0]]):
            px(img, cx - 2 + i, 26, c)
        # y=27: tapered ankle (3px)
        for i, c in enumerate([w_ramp[0], mid, w_ramp[0]]):
            px(img, cx - 1 + i, 27, c)
        # y=28: foot tip (3px)
        for i, c in enumerate([w_ramp[0], shd, w_ramp[0]]):
            px(img, cx - 1 + i, 28, c)
        # y=29: dark wood toe cap
        px(img, cx, 29, w_ramp[0])

    # Draw horizontal tabletop surface (walnut rim + green baize playing surface)
    horiz_baize = fill_ellipse_mask(32, 32, 15.5, 13.3, 9.8, 5.7, y_min=14, y_max=20)
    for x, y in sorted(horiz_top):
        is_outer = any(
            (x + dx, y + dy) not in horiz_top and (y + dy) >= 13
            for dx, dy in ((-1, 0), (1, 0), (0, 1))
        )
        if is_outer:
            px(img, x, y, w_ramp[0])
        elif (x, y) in horiz_baize and y >= 14:
            if y == 14:
                px(img, x, y, g_ramp[1] if x < 20 else g_ramp[0])
            else:
                light_score = (18 - x) * 0.7 + (18 - y) * 0.9
                if light_score > 4.5:
                    col = g_ramp[4]
                elif light_score > -1.5:
                    col = g_ramp[3]
                else:
                    col = g_ramp[2]
                if (x + y) % 5 == 0 and col == g_ramp[4]:
                    col = g_ramp[3]
                if (x, y - 1) not in horiz_baize or (x - 1, y) not in horiz_baize:
                    if x < 12 and y < 17:
                        col = g_ramp[2]
                px(img, x, y, col)
        else:
            # Walnut top rim border
            if x < 10:
                col = w_ramp[6] if y >= 16 else w_ramp[5]
            elif x < 17:
                col = w_ramp[5]
            elif x < 23:
                col = w_ramp[4]
            else:
                col = w_ramp[3]
            px(img, x, y, col)

    # 6. Upright semicircular half standing at back (y=1..13) showing green baize lining
    upright_all = fill_ellipse_mask(32, 32, 15.5, 13.0, 12.6, 12.1, y_min=1, y_max=13)
    upright_baize = fill_ellipse_mask(32, 32, 15.5, 12.4, 9.5, 8.8, y_min=3, y_max=11)

    for x, y in sorted(upright_all):
        is_arch_outline = any(
            (x + dx, y + dy) not in upright_all and (y + dy) <= 13
            for dx, dy in ((-1, 0), (1, 0), (0, -1))
        )
        if is_arch_outline:
            px(img, x, y, w_ramp[0])
        elif y == 13:
            # Fold seam line
            px(img, x, y, w_ramp[0] if x in (3, 28) else w_ramp[1])
        elif (x, y - 1) not in upright_all or any(
            (x + dx, y - 1 + dy) not in upright_all for dx, dy in ((0, -1),)
        ):
            # 3/4 top edge bevel along arch crest
            if x < 14:
                px(img, x, y, w_ramp[6])
            elif x < 20:
                px(img, x, y, w_ramp[5])
            else:
                px(img, x, y, w_ramp[4])
        elif (x, y) in upright_baize:
            is_top_left_bezel = (x, y - 1) not in upright_baize or (x - 1, y) not in upright_baize
            is_bot_bezel = (x, y + 1) not in upright_baize
            if is_top_left_bezel:
                px(img, x, y, g_ramp[0])
            elif is_bot_bezel:
                px(img, x, y, g_ramp[1])
            else:
                v_score = (16 - x) * 0.6 + (9 - y) * 0.8
                if v_score > 3.2:
                    col = g_ramp[3]
                elif v_score > -2.5:
                    col = g_ramp[2]
                else:
                    col = g_ramp[1]
                if (x * 3 + y) % 7 == 0 and col == g_ramp[3]:
                    col = g_ramp[4]
                px(img, x, y, col)
        else:
            # Upright walnut frame face
            if y == 12 and 6 <= x <= 25:
                px(img, x, y, w_ramp[4] if x < 16 else w_ramp[3])
            elif x < 11:
                px(img, x, y, w_ramp[5] if y < 8 else w_ramp[4])
            elif x < 19:
                px(img, x, y, w_ramp[4] if y < 7 else w_ramp[3])
            else:
                px(img, x, y, w_ramp[3] if y < 6 else w_ramp[2])

    # 7. Brass hinges bridging the fold line at x=8..9 and x=22..23
    for hx, bright in ((8, True), (22, False)):
        px(img, hx, 12, y_ramp[3] if bright else y_ramp[2])
        px(img, hx + 1, 12, y_ramp[2] if bright else y_ramp[1])
        px(img, hx, 13, y_ramp[5] if bright else y_ramp[4])
        px(img, hx + 1, 13, y_ramp[4] if bright else y_ramp[3])
        px(img, hx, 14, y_ramp[3] if bright else y_ramp[2])
        px(img, hx + 1, 14, y_ramp[1])

    # Unused draw guard check (explicit shape touch if needed)
    _ = draw
    return img


def draw_crown_planter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ocher stone ramp (dark umber-ocher outline -> sunlit golden ocher)
    st_out = PALETTE["yellow"][0]    # #4a3020
    st_shd2 = PALETTE["yellow"][1]   # #7a5420
    st_shd1 = PALETTE["straw"][2]    # #857644
    st_mid = PALETTE["yellow"][2]    # #aa8024
    st_lit = PALETTE["yellow"][3]    # #d4ac38
    st_hi = PALETTE["yellow"][4]     # #ecd060
    st_spec = PALETTE["straw"][5]    # #e4dca4
    st_tex = PALETTE["cream"][3]     # #cdbd92

    soil_r = PALETTE["soil"]
    lf_r = PALETTE["foliage"]

    # Violet flower palette
    fl_out = PALETTE["ink"][1]       # #2b203f
    fl_deep = PALETTE["rooftile"][1] # #562945
    fl_mid = PALETTE["navy"][3]      # #3a468c
    fl_lit = PALETTE["navy"][4]      # #5a68a8
    fl_hi = PALETTE["navy"][5]       # #8690c4
    fl_pale = PALETTE["white"][2]    # #b4b0be
    fl_ctr = PALETTE["yellow"][4]    # #ecd060

    # 1. Soft opaque contact shadow under circular foot
    for y in range(27, 31):
        for x in range(5, 27):
            dx = (x - 15.8) / 10.2
            dy = (y - 28.6) / 2.1
            if dx * dx + dy * dy <= 1.0:
                core = ((x - 16.2) / 7.2) ** 2 + ((y - 28.6) / 1.4) ** 2 <= 1.0
                px(img, x, y, PALETTE["ink"][0] if core else PALETTE["pavement"][0])

    # 2. Circular stone foot (y=24..29) + waist stem (y=22..24)
    foot_bot = fill_ellipse_mask(32, 32, 15.5, 27.0, 8.6, 2.3, y_min=25, y_max=29)
    foot_top = fill_ellipse_mask(32, 32, 15.5, 25.7, 8.2, 2.0, y_min=24, y_max=28)
    foot_all = foot_bot | foot_top
    for x, y in sorted(foot_all):
        is_edge = any(
            (x + dx, y + dy) not in foot_all for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, st_out)
        elif y <= 25:
            if x < 12:
                px(img, x, y, st_hi)
            elif x < 17:
                px(img, x, y, st_lit)
            elif x < 21:
                px(img, x, y, st_mid)
            else:
                px(img, x, y, st_shd1)
        else:
            if x < 11:
                px(img, x, y, st_lit)
            elif x < 16:
                px(img, x, y, st_mid)
            elif x < 20:
                px(img, x, y, st_shd1)
            else:
                px(img, x, y, st_shd2)

    # Pedestal waist tucked under bowl overhang
    for y in range(22, 25):
        hline(img, 10, 21, y, st_out)
        for x in range(11, 21):
            if y == 22:
                px(img, x, y, st_shd2)
            else:
                px(img, x, y, st_mid if x < 14 else (st_shd1 if x < 18 else st_shd2))

    # 3. Back half of crown rim & 3 rear/flank blunt crown points
    # Point 1: Back-Center blunt point (x=12..19, blunt top at y=1..2)
    p1_rows = {
        1: (14, 17),
        2: (13, 18),
        3: (13, 18),
        4: (12, 19),
        5: (12, 19),
        6: (11, 20),
        7: (11, 20),
    }
    for y, (x0, x1) in p1_rows.items():
        for x in range(x0, x1 + 1):
            if y == 1 or x in (x0, x1):
                px(img, x, y, st_out)
            elif y == 2:
                px(img, x, y, st_hi if x <= 15 else st_lit)
            elif x == x0 + 1:
                px(img, x, y, st_lit)
            else:
                px(img, x, y, st_mid if x < 16 else st_shd1)

    # Point 2: Left-Flank blunt point (x=2..8, blunt top at y=3..4)
    p2_rows = {
        3: (3, 6),
        4: (3, 7),
        5: (2, 7),
        6: (2, 8),
        7: (2, 8),
        8: (2, 9),
        9: (2, 9),
        10: (2, 9),
    }
    for y, (x0, x1) in p2_rows.items():
        for x in range(x0, x1 + 1):
            if y == 3 or x in (x0, x1):
                px(img, x, y, st_out)
            elif y == 4:
                px(img, x, y, st_spec if x <= 5 else st_hi)
            elif x <= x0 + 2:
                px(img, x, y, st_hi if x == x0 + 1 else st_lit)
            else:
                px(img, x, y, st_shd1 if y < 8 else st_shd2)

    # Point 3: Right-Flank blunt point (x=23..29, blunt top at y=3..4)
    p3_rows = {
        3: (25, 28),
        4: (24, 28),
        5: (24, 29),
        6: (23, 29),
        7: (23, 29),
        8: (22, 29),
        9: (22, 29),
        10: (22, 29),
    }
    for y, (x0, x1) in p3_rows.items():
        for x in range(x0, x1 + 1):
            if y == 3 or x in (x0, x1):
                px(img, x, y, st_out)
            elif y == 4:
                px(img, x, y, st_lit if x <= 26 else st_mid)
            elif x >= x1 - 1:
                px(img, x, y, st_shd2)
            else:
                px(img, x, y, st_lit if x <= 25 else st_mid)

    # Back rim saddles connecting Point 2 -> Point 1 (x=8..12) and Point 1 -> Point 3 (x=19..23)
    for x in range(8, 13):
        px(img, x, 6, st_out)
        px(img, x, 7, st_hi)
        px(img, x, 8, st_shd1)
    for x in range(19, 24):
        px(img, x, 6, st_out)
        px(img, x, 7, st_lit)
        px(img, x, 8, st_mid)

    # 4. Open rim interior: dark rich soil + lush foliage bed + nestled back blooms
    basin = fill_ellipse_mask(32, 32, 15.5, 10.6, 11.2, 3.6, y_min=7, y_max=14)
    for x, y in sorted(basin):
        if y <= 8 and (x < 9 or x > 22):
            px(img, x, y, soil_r[0])
        elif y <= 9:
            px(img, x, y, soil_r[1] if (x + y) % 2 == 0 else soil_r[0])
        else:
            px(img, x, y, soil_r[1])

    # Foliage mound inside open crown rim
    foliage_mound = fill_ellipse_mask(32, 32, 15.5, 10.8, 9.5, 3.0, y_min=8, y_max=13)
    for x, y in sorted(foliage_mound):
        if y == 8 or x in (6, 25):
            px(img, x, y, lf_r[0])
        else:
            lscore = (16 - x) * 0.5 + (11 - y) * 1.1
            if lscore > 2.5:
                px(img, x, y, lf_r[5] if (x + y) % 3 == 0 else lf_r[4])
            elif lscore > -1.5:
                px(img, x, y, lf_r[3])
            else:
                px(img, x, y, lf_r[2])

    # Small violet blooms nestled inside upper planter basin
    for bx, by in ((10, 9), (15, 8), (21, 9)):
        px(img, bx, by, fl_hi)
        px(img, bx + 1, by, fl_lit)
        px(img, bx, by + 1, fl_mid)
        px(img, bx - 1, by, fl_pale)

    # 5. Foreground bowl body, carved crown circlet, and 2 front blunt points
    # Main lower stone bowl (y=13..22) with central front notch at x=12..19 dipping to y=14
    bowl_bounds = {
        11: (3, 28),
        12: (3, 28),
        13: (3, 28),
        14: (3, 28),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (4, 27),
        20: (5, 26),
        21: (7, 24),
        22: (9, 22),
    }

    def shade_bowl_stone(x, y):
        if x <= 6:
            c = st_lit
        elif x <= 10:
            c = st_hi
        elif x <= 16:
            c = st_lit
        elif x <= 21:
            c = st_mid
        elif x <= 24:
            c = st_shd1
        else:
            c = st_shd2
        # Royal crown circlet molding band at y=17..19
        if y == 17:
            if x <= 11:
                c = st_spec if 6 <= x <= 9 else st_hi
            elif x <= 19:
                c = st_hi
            elif x <= 24:
                c = st_lit
            else:
                c = st_mid
        elif y == 18:
            # Carved crown band relief bosses on left and right
            if x in (7, 8):
                c = st_spec
            elif x == 9:
                c = st_mid
            elif x in (22, 23):
                c = st_lit
            elif x == 24:
                c = st_shd2
        elif y == 19:
            if x <= 12:
                c = st_mid
            elif x <= 20:
                c = st_shd1
            else:
                c = st_shd2
        elif (x, y) in ((8, 15), (21, 15), (10, 20)):
            c = st_tex if x < 15 else st_shd1
        return c

    for y, (x0, x1) in bowl_bounds.items():
        for x in range(x0, x1 + 1):
            # Carve open side valleys (x=4..5 & x=26..27 above y=12) and central front notch (x=12..19 above y=14)
            if y < 12 and (x <= 5 or x >= 26):
                continue
            if y < 14 and 12 <= x <= 19:
                continue
            is_left_or_right = x in (x0, x1)
            is_bot = y == 22 or (y < 22 and (x < bowl_bounds[y + 1][0] or x > bowl_bounds[y + 1][1]))
            if is_left_or_right or is_bot:
                px(img, x, y, st_out)
            elif y == 12 and x in (4, 5, 26, 27):
                px(img, x, y, st_out)
            elif y == 14 and 12 <= x <= 19:
                px(img, x, y, st_out)
            else:
                px(img, x, y, shade_bowl_stone(x, y))

    # Point 4: Front-Left blunt crown point (x=6..11, rising in foreground to blunt top at y=7..8)
    p4_rows = {
        7: (7, 10),
        8: (6, 11),
        9: (6, 11),
        10: (6, 11),
        11: (6, 11),
        12: (6, 11),
        13: (6, 11),
    }
    for y, (x0, x1) in p4_rows.items():
        for x in range(x0, x1 + 1):
            if y == 7:
                px(img, x, y, st_out)
            elif x in (x0, x1) and y <= 12:
                px(img, x, y, st_out)
            elif x == x1 and y == 13:
                px(img, x, y, st_out)
            elif y == 8:
                px(img, x, y, st_spec if x <= 8 else st_hi)
            else:
                px(img, x, y, st_hi if x <= 9 else st_lit)

    # Point 5: Front-Right blunt crown point (x=20..25, rising in foreground to blunt top at y=7..8)
    p5_rows = {
        7: (21, 24),
        8: (20, 25),
        9: (20, 25),
        10: (20, 25),
        11: (20, 25),
        12: (20, 25),
        13: (20, 25),
    }
    for y, (x0, x1) in p5_rows.items():
        for x in range(x0, x1 + 1):
            if y == 7:
                px(img, x, y, st_out)
            elif x in (x0, x1) and y <= 12:
                px(img, x, y, st_out)
            elif x == x0 and y == 13:
                px(img, x, y, st_out)
            elif y == 8:
                px(img, x, y, st_hi if x <= 22 else st_lit)
            else:
                px(img, x, y, st_mid if x <= 22 else st_shd1)

    # 6. Trailing foliage & violet flowers spilling through the front notch (x=11..20, y=11..23)
    # Stone cast shadow immediately bottom-right of flower spill
    spill_shadow = [
        (19, 15), (20, 16), (20, 17), (19, 18), (19, 19),
        (18, 20), (18, 21), (17, 22), (16, 23), (15, 23),
    ]
    for sx, sy in spill_shadow:
        px(img, sx, sy, st_shd2 if sx < 19 else st_out)

    # Trailing green vine & leaves cascading over front notch
    leaf_pixels = [
        # Dark leaf outline silhouette
        (11, 13, lf_r[0]), (11, 15, lf_r[0]), (12, 18, lf_r[0]), (13, 21, lf_r[0]),
        (14, 22, lf_r[0]), (15, 23, lf_r[0]), (17, 21, lf_r[0]), (19, 17, lf_r[0]),
        (20, 14, lf_r[0]),
        # Shaded & mid leaves
        (12, 12, lf_r[3]), (13, 12, lf_r[4]), (14, 11, lf_r[4]), (15, 11, lf_r[3]),
        (16, 11, lf_r[3]), (17, 12, lf_r[2]), (18, 12, lf_r[2]), (19, 13, lf_r[2]),
        (12, 14, lf_r[4]), (15, 14, lf_r[3]), (16, 15, lf_r[2]), (19, 15, lf_r[2]),
        (12, 17, lf_r[3]), (13, 17, lf_r[4]), (15, 17, lf_r[3]), (16, 18, lf_r[2]),
        (13, 19, lf_r[3]), (14, 21, lf_r[3]), (15, 22, lf_r[2]), (16, 21, lf_r[2]),
        # Bright leaf highlights on top-left
        (12, 13, lf_r[5]), (16, 12, lf_r[4]), (13, 16, lf_r[5]), (14, 18, lf_r[4]),
    ]
    for lx, ly, lcol in leaf_pixels:
        px(img, lx, ly, lcol)

    def draw_violet_bloom(cx, cy, hero=True):
        # Dark petal outline corners where needed for crisp separation
        for ox, oy in ((cx, cy - 2), (cx - 2, cy), (cx + 2, cy), (cx, cy + 2)):
            if hero and (ox + oy) % 2 == 0:
                px(img, ox, oy, fl_out)
        # 3x3 lush violet blossom with top-left lavender highlight
        px(img, cx - 1, cy - 1, fl_pale if hero else fl_hi)
        px(img, cx, cy - 1, fl_hi)
        px(img, cx + 1, cy - 1, fl_lit)
        px(img, cx - 1, cy, fl_hi)
        px(img, cx, cy, fl_ctr if hero else fl_deep)
        px(img, cx + 1, cy, fl_mid)
        px(img, cx - 1, cy + 1, fl_lit)
        px(img, cx, cy + 1, fl_mid)
        px(img, cx + 1, cy + 1, fl_deep)
        px(img, cx, cy + 2, fl_out)

    # Cascade of violet flowers spilling right through the front notch
    draw_violet_bloom(14, 13, hero=True)
    draw_violet_bloom(18, 14, hero=False)
    draw_violet_bloom(12, 16, hero=False)
    draw_violet_bloom(17, 17, hero=True)
    draw_violet_bloom(15, 20, hero=True)

    # Extra trailing violet bud at bottom tip of cascade
    px(img, 16, 21, fl_hi)
    px(img, 16, 22, fl_mid)
    px(img, 17, 22, fl_out)

    return img


def draw_jesters_shoe_stool():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Plum velvet ramp
    pl_out = PALETTE["rooftile"][0]  # #2b203f
    pl_shd = PALETTE["pink"][0]      # #3c1c38
    pl_deep = PALETTE["rooftile"][1] # #562945
    pl_mid = PALETTE["pink"][1]      # #6a3050
    pl_lit = PALETTE["pink"][2]      # #984c6a
    pl_hi = PALETTE["pink"][3]       # #c47088

    # Carved wood ramp for base and upturned jester shoes
    wd = PALETTE["wood"]
    cd = PALETTE["cedar"]

    # Brass bell ramp
    br = PALETTE["yellow"]

    shd_soft = PALETTE["pavement"][0]
    shd_core = PALETTE["ink"][0]

    # 1. Grounded contact shadow under the two front shoes and rear heels
    hline(img, 6, 14, 15, shd_soft)
    hline(img, 8, 13, 15, shd_core)
    px(img, 14, 14, shd_soft)

    hline(img, 17, 25, 15, shd_soft)
    hline(img, 18, 23, 15, shd_core)
    px(img, 25, 14, shd_soft)

    # Soft shadow tucked under center arch and rear heels
    hline(img, 15, 16, 13, shd_soft)
    px(img, 6, 11, shd_soft)
    px(img, 25, 11, shd_soft)

    # 2. Stubby rear wooden heels tucked under back corners of stool (y=8..10)
    for y in range(8, 11):
        px(img, 7, y, wd[0])
        px(img, 8, y, wd[2] if y < 10 else wd[0])
        px(img, 23, y, wd[1] if y < 10 else wd[0])
        px(img, 24, y, wd[0])

    # 3. Wooden under-frame apron beneath cushion (x=8..23, y=8..10)
    hline(img, 8, 23, 8, wd[0])
    for x in range(8, 24):
        if x in (8, 23):
            px(img, x, 9, wd[0])
        elif x < 14:
            px(img, x, 9, wd[4])
        elif x < 19:
            px(img, x, 9, wd[3])
        else:
            px(img, x, 9, wd[2])
    hline(img, 8, 23, 10, wd[0])

    # 4. Low footstool plum velvet cushion top (y=1..8, x=7..24)
    # Top plane: y=1..5 (5px tall top plane out of 14px stool height -> ~36%)
    hline(img, 9, 22, 1, pl_out)

    # y=2: back plush curve
    px(img, 8, 2, pl_out)
    for x in range(9, 23):
        px(img, x, 2, pl_hi if x < 14 else (pl_lit if x < 19 else pl_mid))
    px(img, 23, 2, pl_out)

    # y=3..5: broad velvet top plane with two button tufts
    for y in range(3, 6):
        px(img, 7, y, pl_out)
        for x in range(8, 24):
            if y == 5:
                # Front bolster top highlight ridge
                col = pl_hi if x < 16 else (pl_lit if x < 21 else pl_mid)
            else:
                score = (18 - x) * 0.6 + (5 - y) * 0.8
                if score > 3.5:
                    col = pl_hi
                elif score > -0.5:
                    col = pl_lit
                else:
                    col = pl_mid
            px(img, x, y, col)
        px(img, 24, y, pl_out)

    # Two subtle velvet button-tuft dimples & plush catchlights on top plane
    px(img, 12, 3, pl_shd)
    px(img, 11, 3, pl_mid)
    px(img, 13, 4, pl_hi)

    px(img, 19, 3, pl_shd)
    px(img, 18, 3, pl_deep)
    px(img, 20, 4, pl_lit)

    # y=6..7: front vertical bolster face of velvet cushion (shaded darker for 3/4 depth)
    for y in (6, 7):
        px(img, 7, y, pl_out)
        for x in range(8, 24):
            if y == 6:
                col = pl_mid if x < 13 else (pl_deep if x < 20 else pl_shd)
            else:
                col = pl_deep if x < 14 else pl_shd
            px(img, x, y, col)
        px(img, 24, y, pl_out)

    # y=8: bottom velvet piping seam
    hline(img, 8, 23, 8, pl_out)

    # 5. Two broad upturned wooden shoe toes emerging at the front (y=7..14)
    # Left broad shoe (x=3..14, y=7..14): broad 3/4 vamp on x=6..14, curling up at x=3..6
    left_shoe = {
        7: [(5, wd[0])],
        8: [(4, wd[0]), (5, cd[5]), (6, wd[0])],
        9: [(3, wd[0]), (4, cd[5]), (5, wd[5]), (6, wd[0]), (9, wd[0]), (10, wd[5]), (11, wd[4]), (12, wd[4]), (13, wd[3]), (14, wd[0])],
        10: [(3, wd[0]), (4, wd[6]), (5, wd[5]), (6, wd[4]), (7, wd[0]), (8, wd[0]), (9, wd[5]), (10, cd[5]), (11, wd[6]), (12, wd[5]), (13, wd[4]), (14, wd[0])],
        11: [(4, wd[0]), (5, wd[5]), (6, wd[6]), (7, cd[5]), (8, cd[5]), (9, wd[6]), (10, wd[6]), (11, wd[5]), (12, wd[4]), (13, wd[3]), (14, wd[0])],
        12: [(4, wd[0]), (5, wd[4]), (6, wd[5]), (7, wd[5]), (8, wd[5]), (9, wd[4]), (10, wd[4]), (11, wd[3]), (12, wd[3]), (13, wd[2]), (14, wd[0])],
        13: [(5, wd[0]), (6, wd[3]), (7, wd[3]), (8, wd[3]), (9, wd[2]), (10, wd[2]), (11, wd[2]), (12, wd[1]), (13, wd[1]), (14, wd[0])],
        14: [(x, wd[0]) for x in range(6, 14)],
    }
    for y, row_pts in left_shoe.items():
        for x, col in row_pts:
            px(img, x, y, col)

    # Right broad shoe (x=17..28, y=7..14): symmetric silhouette, shaded for top-left light
    right_shoe = {
        7: [(26, wd[0])],
        8: [(25, wd[0]), (26, wd[5]), (27, wd[0])],
        9: [(17, wd[0]), (18, wd[4]), (19, wd[4]), (20, wd[3]), (21, wd[2]), (22, wd[0]), (25, wd[0]), (26, wd[5]), (27, wd[3]), (28, wd[0])],
        10: [(17, wd[0]), (18, wd[5]), (19, wd[6]), (20, wd[5]), (21, wd[4]), (22, wd[3]), (23, wd[0]), (24, wd[0]), (25, wd[4]), (26, wd[4]), (27, wd[3]), (28, wd[0])],
        11: [(17, wd[0]), (18, wd[5]), (19, wd[6]), (20, wd[5]), (21, wd[5]), (22, wd[4]), (23, wd[4]), (24, wd[4]), (25, wd[4]), (26, wd[3]), (27, wd[0])],
        12: [(17, wd[0]), (18, wd[4]), (19, wd[4]), (20, wd[4]), (21, wd[3]), (22, wd[3]), (23, wd[3]), (24, wd[3]), (25, wd[2]), (26, wd[2]), (27, wd[0])],
        13: [(17, wd[0]), (18, wd[2]), (19, wd[2]), (20, wd[2]), (21, wd[2]), (22, wd[1]), (23, wd[1]), (24, wd[1]), (25, wd[1]), (26, wd[0])],
        14: [(x, wd[0]) for x in range(18, 25)],
    }
    for y, row_pts in right_shoe.items():
        for x, col in row_pts:
            px(img, x, y, col)

    # 6. Round 4x4 brass bells tipping each upturned shoe toe
    def draw_round_brass_bell(bx, by):
        # Top & bottom 2px caps
        px(img, bx + 1, by, br[0])
        px(img, bx + 2, by, br[0])
        px(img, bx + 1, by + 3, br[0])
        px(img, bx + 2, by + 3, br[0])
        # Middle 4px rows with top-left specular & dark bell sound-slit
        px(img, bx, by + 1, br[0])
        px(img, bx + 1, by + 1, br[5])
        px(img, bx + 2, by + 1, br[4])
        px(img, bx + 3, by + 1, br[0])

        px(img, bx, by + 2, br[0])
        px(img, bx + 1, by + 2, br[3])
        px(img, bx + 2, by + 2, br[1])
        px(img, bx + 3, by + 2, br[0])

    draw_round_brass_bell(1, 5)
    draw_round_brass_bell(27, 5)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-folding-card-table", (32, 32), draw_folding_card_table()),
        ("fa-royal-crown-shaped-planter", (32, 32), draw_crown_planter()),
        ("fa-court-jesters-shoe-stool", (32, 16), draw_jesters_shoe_stool()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()