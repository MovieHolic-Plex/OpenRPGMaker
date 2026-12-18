import math
import os
from pathlib import Path
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": [
        "#3a3452",
        "#544c68",
        "#706a80",
        "#908a94",
        "#b0aaa6",
        "#cdc8ba",
        "#e6e2d0",
    ],
    "pavement": [
        "#2a2640",
        "#403a56",
        "#5a546c",
        "#767084",
        "#948e98",
        "#b2aca8",
        "#cec8bc",
    ],
    "asphalt": [
        "#1c1a2c",
        "#2a2838",
        "#3a3848",
        "#4c4a5a",
        "#615f6e",
        "#787684",
    ],
    "steel": [
        "#1c1c2c",
        "#30303f",
        "#484a58",
        "#646874",
        "#848a92",
        "#a8aeb0",
        "#cdd2d0",
    ],
    "tile": [
        "#1e2440",
        "#2c3858",
        "#3e5070",
        "#546a88",
        "#7088a0",
        "#92a8b8",
        "#b8c8d0",
    ],
    "glass": [
        "#0e1630",
        "#162a4a",
        "#224868",
        "#346a86",
        "#5490a8",
        "#86b8c8",
        "#c4e0e4",
    ],
    "white": [
        "#6e6a84",
        "#9490a4",
        "#b4b0be",
        "#d0ccd4",
        "#e4e0e2",
        "#f2eeea",
        "#fcfaf4",
    ],
    "coolwhite": [
        "#5c6480",
        "#8088a0",
        "#a4acbe",
        "#c4cad6",
        "#dde2e8",
        "#eef2f2",
    ],
    "cream": [
        "#5e4f5c",
        "#857466",
        "#ab9a78",
        "#cdbd92",
        "#e4d6a8",
        "#f2e8c4",
        "#faf3dc",
    ],
    "kinari": [
        "#6e5a6a",
        "#94808a",
        "#b8a49e",
        "#d6c4b4",
        "#ecd6c6",
        "#f6ead8",
    ],
    "stone": [
        "#2b203f",
        "#4a3a52",
        "#6d6363",
        "#928484",
        "#aa9a94",
        "#c4b8ac",
        "#dcd4c4",
    ],
    "flagstone": [
        "#2a2a30",
        "#44443e",
        "#605f52",
        "#7e7c68",
        "#9c9a82",
        "#bab8a0",
    ],
    "wood": [
        "#1e1420",
        "#33202a",
        "#4a2e2c",
        "#633f2e",
        "#7e5536",
        "#9b6f44",
        "#b88c5c",
    ],
    "cedar": [
        "#3b2634",
        "#5a3b38",
        "#7a543e",
        "#9a7048",
        "#b88e5c",
        "#d2ac78",
        "#e6c898",
    ],
    "darkwood": [
        "#140c14",
        "#22141c",
        "#331e22",
        "#462a28",
        "#5c3a30",
        "#744e3c",
    ],
    "floorwood": [
        "#3c1e24",
        "#5c3020",
        "#804818",
        "#a4662c",
        "#c48a48",
        "#dcb070",
    ],
    "rooftile": [
        "#2b203f",
        "#562945",
        "#7a3440",
        "#a04a38",
        "#c67832",
        "#e0a04c",
        "#ecdb95",
    ],
    "brick": [
        "#2e1830",
        "#4a2236",
        "#6b2c2b",
        "#893437",
        "#a8503e",
        "#c47452",
        "#dc9c74",
    ],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": [
        "#0e2024",
        "#163428",
        "#204c2c",
        "#2f6a36",
        "#4b8c3c",
        "#73b83e",
        "#a4d468",
    ],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": [
        "#4a2028",
        "#783420",
        "#a85420",
        "#d07a2c",
        "#e8a448",
        "#f6cc7c",
    ],
    "yellow": [
        "#4a3020",
        "#7a5420",
        "#aa8024",
        "#d4ac38",
        "#ecd060",
        "#f8eca0",
    ],
    "green": [
        "#0e2a2c",
        "#164838",
        "#247048",
        "#3c9858",
        "#68bc74",
        "#a0dca0",
    ],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": [
        "#2a2838",
        "#3a3848",
        "#434151",
        "#4c4a5a",
        "#565464",
        "#615f6e",
    ],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": [
        "#1b1a33",
        "#2a2c4a",
        "#3b4263",
        "#51597c",
        "#6a7592",
        "#8a94a8",
        "#adb3ba",
        "#d2d2cc",
    ],
    "ibushi": [
        "#1f1c2e",
        "#302e42",
        "#464558",
        "#5f5f70",
        "#7c7d88",
        "#9c9ca0",
        "#bdbcb6",
        "#dcd9cc",
    ],
    "kuro": [
        "#14121f",
        "#201e30",
        "#2f2e42",
        "#414257",
        "#575a6c",
        "#727685",
        "#949aa2",
        "#b9bdbc",
    ],
    "cha": [
        "#24142a",
        "#3d1f30",
        "#5a2e33",
        "#77423a",
        "#95593f",
        "#b47a4c",
        "#d0a068",
        "#e8c890",
    ],
    "midori": [
        "#12222c",
        "#1c3638",
        "#2a4e48",
        "#3d6a5a",
        "#588868",
        "#7ea67e",
        "#a8c49a",
        "#d0dcb8",
    ],
    "aka": [
        "#2b1430",
        "#4a1c34",
        "#6e2a36",
        "#8e3c38",
        "#ac5640",
        "#c87850",
        "#e0a070",
        "#f0cc9c",
    ],
}


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGBS = {
    hex_to_rgb(color) for shades in PALETTE.values() for color in shades
}


def set_px(img, x, y, hex_color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def fill_rect(draw, x0, y0, x1, y1, hex_color):
    draw.rectangle([x0, y0, x1, y1], fill=hex_to_rgba(hex_color))


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGBS:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(
                    f"Disallowed RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


def build_star_tier_masks(w, h, cx, cy_top, rx_out, ry_out, ratio_in, n_pts, phase, height_px):
    top_mask = set()
    body_mask = set()
    for y in range(h):
        for x in range(w):
            px = x + 0.5
            py = y + 0.5
            dx = (px - cx) / rx_out
            dy = (py - cy_top) / ry_out
            dist = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            u = ((theta - phase) * n_pts / (2.0 * math.pi)) % 1.0
            tri = abs(2.0 * u - 1.0) ** 0.85
            r_max = ratio_in + (1.0 - ratio_in) * tri
            if dist <= r_max:
                top_mask.add((x, y))

    for step in range(height_px + 1):
        flare = 1.0 + 0.045 * step
        cy_layer = cy_top + step
        for y in range(h):
            for x in range(w):
                px = x + 0.5
                py = y + 0.5
                dx = (px - cx) / (rx_out * flare)
                dy = (py - cy_layer) / (ry_out * flare)
                dist = math.hypot(dx, dy)
                theta = math.atan2(dy, dx)
                u = ((theta - phase) * n_pts / (2.0 * math.pi)) % 1.0
                tri = abs(2.0 * u - 1.0) ** 0.85
                r_max = ratio_in + (1.0 - ratio_in) * tri
                if dist <= r_max:
                    body_mask.add((x, y))

    body_mask |= top_mask
    return top_mask, body_mask


def draw_star_tier(img, top_mask, body_mask, cx, cy_top, rx_out, ry_out, n_pts, phase, tip_indices):
    g = PALETTE["green"]
    wh = PALETTE["white"]

    y_front_top = {}
    for x, y in top_mask:
        if x not in y_front_top or y > y_front_top[x]:
            y_front_top[x] = y

    outline_set = set()
    for x, y in body_mask:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in body_mask:
                outline_set.add((x, y))
                break

    for x, y in body_mask:
        if (x, y) in outline_set:
            set_px(img, x, y, g[0])
            continue

        if (x, y) in top_mask:
            is_front_fold = (x, y + 1) not in top_mask and (x, y + 1) in body_mask
            light = ((cx - x) / rx_out) * 0.55 + ((cy_top - y) / ry_out) * 0.45
            if is_front_fold:
                if x <= cx + 1:
                    col = g[5] if x < cx - 2 else g[4]
                else:
                    col = g[4] if x < cx + 5 else g[3]
            else:
                if light > 0.35:
                    col = g[5]
                elif light > -0.05:
                    col = g[4]
                elif light > -0.45:
                    col = g[3]
                else:
                    col = g[2]
            set_px(img, x, y, col)
        else:
            yl = y_front_top.get(x - 1, y_front_top.get(x, int(cy_top)))
            yr = y_front_top.get(x + 1, y_front_top.get(x, int(cy_top)))
            yc = y_front_top.get(x, int(cy_top))
            slope = yr - yl
            is_ridge = yc >= yl and yc >= yr and (yc > yl or yc > yr)
            is_valley = yc <= yl and yc <= yr and (yc < yl or yc < yr)

            if is_valley:
                col = g[1]
            elif is_ridge:
                col = g[4] if x <= cx + 2 else g[3]
            elif slope > 0:
                col = g[4] if x < cx else g[3]
            elif slope < 0:
                col = g[2] if x < cx - 2 else g[1]
            else:
                col = g[3] if x <= cx else g[2]
            set_px(img, x, y, col)

    # Dust projecting star tips with powdered sugar
    for k in tip_indices:
        theta = phase + k * (2.0 * math.pi / n_pts)
        tx = cx + (rx_out - 0.9) * math.cos(theta)
        ty = cy_top + (ry_out - 0.5) * math.sin(theta)
        shaded_side = math.cos(theta) > 0.35

        candidates = []
        for x, y in body_mask:
            d = math.hypot((x + 0.5) - tx, (y + 0.5) - ty)
            if d <= 1.85:
                candidates.append((d, x, y))
        candidates.sort()

        for rank, (d, x, y) in enumerate(candidates[:6]):
            touches_outside = any(
                (nx, ny) not in body_mask
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            if touches_outside:
                # Preserve dark outline on underside; use white[0] on upper/outer sugar cap edge
                if (x, y + 1) not in body_mask:
                    set_px(img, x, y, g[0])
                elif d <= 1.05:
                    set_px(img, x, y, wh[0])
                continue

            if rank <= 1:
                set_px(img, x, y, wh[5] if shaded_side else wh[6])
            elif rank <= 3:
                set_px(img, x, y, wh[4] if shaded_side else wh[5])
            else:
                set_px(img, x, y, wh[3] if shaded_side else wh[4])


def draw_fir_cone_sugarloaf():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wd = PALETTE["wood"]
    gr = PALETTE["green"]
    wh = PALETTE["white"]

    # 1. Soft opaque contact shadow under the wooden board
    scx, scy, srx, sry = 16.2, 25.5, 13.6, 5.3
    for y in range(18, 32):
        for x in range(1, 31):
            d = math.hypot((x + 0.5 - scx) / srx, (y + 0.5 - scy) / sry)
            if d <= 1.0:
                col = PALETTE["asphalt"][0] if d < 0.88 else PALETTE["pavement"][0]
                set_px(img, x, y, col)

    # 2. Wooden serving board in 3/4 top-down view
    bcx, bcy, brx, bry = 15.5, 23.2, 13.3, 4.9
    board_top = set()
    board_body = set()
    for y in range(16, 31):
        for x in range(1, 31):
            d_top = math.hypot((x + 0.5 - bcx) / brx, (y + 0.5 - bcy) / bry)
            if d_top <= 1.0:
                board_top.add((x, y))
                board_body.add((x, y))
            for dy in (1.0, 2.0):
                if math.hypot((x + 0.5 - bcx) / brx, (y + 0.5 - (bcy + dy)) / bry) <= 1.0:
                    board_body.add((x, y))

    board_outline = {
        (x, y)
        for (x, y) in board_body
        if any(
            (nx, ny) not in board_body
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
    }

    for x, y in board_body:
        if (x, y) in board_outline:
            set_px(img, x, y, wd[0])
        elif (x, y) in board_top:
            is_rim = (x, y + 1) not in board_top and (x, y + 1) in board_body
            grain = ((y * 3 + x // 4) % 3 == 0)
            if is_rim:
                col = wd[6] if x < 16 else wd[5]
            elif x < 10 and y < 23:
                col = wd[6] if not grain else wd[5]
            elif x < 20:
                col = wd[5] if not grain else wd[4]
            else:
                col = wd[4] if not grain else wd[3]
            set_px(img, x, y, col)
        else:
            # Front thickness of the wooden board
            if x < 11:
                col = wd[3]
            elif x < 21:
                col = wd[2]
            else:
                col = wd[1]
            set_px(img, x, y, col)

    # Cast shadow of bottom star loaf onto wooden board top surface
    for x, y in board_top:
        if (x, y) not in board_outline:
            d_cast = math.hypot((x + 0.5 - 16.3) / 11.4, (y + 0.5 - 23.4) / 4.3)
            if d_cast <= 1.0:
                set_px(img, x, y, wd[1] if d_cast < 0.85 else wd[2])

    # 3. Tier 1: Bottom green-glazed star loaf (8 points)
    t1_top, t1_body = build_star_tier_masks(
        w, h, cx=15.5, cy_top=18.8, rx_out=11.7, ry_out=4.8,
        ratio_in=0.58, n_pts=8, phase=0.0, height_px=4
    )
    draw_star_tier(
        img, t1_top, t1_body, cx=15.5, cy_top=18.8, rx_out=11.7, ry_out=4.8,
        n_pts=8, phase=0.0, tip_indices=[0, 1, 2, 3, 4, 5, 7]
    )

    # Cast shadow under Tier 2 onto Tier 1 top
    for x, y in t1_top:
        if math.hypot((x + 0.5 - 16.0) / 8.3, (y + 0.5 - 17.8) / 3.5) <= 1.0:
            if (x, y + 1) in t1_body and (x - 1, y) in t1_body and (x + 1, y) in t1_body:
                set_px(img, x, y, gr[1])

    # 4. Tier 2: Middle green-glazed star loaf (8 points, offset by 22.5 deg like fir branches)
    p2 = math.pi / 8.0
    t2_top, t2_body = build_star_tier_masks(
        w, h, cx=15.5, cy_top=13.3, rx_out=8.9, ry_out=3.8,
        ratio_in=0.58, n_pts=8, phase=p2, height_px=4
    )
    draw_star_tier(
        img, t2_top, t2_body, cx=15.5, cy_top=13.3, rx_out=8.9, ry_out=3.8,
        n_pts=8, phase=p2, tip_indices=[0, 1, 2, 3, 4, 7]
    )

    # Cast shadow under Tier 3 onto Tier 2 top
    for x, y in t2_top:
        if math.hypot((x + 0.5 - 16.0) / 5.9, (y + 0.5 - 12.1) / 2.5) <= 1.0:
            if (x, y + 1) in t2_body and (x - 1, y) in t2_body and (x + 1, y) in t2_body:
                set_px(img, x, y, gr[1])

    # 5. Tier 3: Top green-glazed star loaf (6 points) narrowing into fir-tree peak
    p3 = math.pi / 2.0
    t3_top, t3_body = build_star_tier_masks(
        w, h, cx=15.5, cy_top=7.9, rx_out=6.3, ry_out=2.8,
        ratio_in=0.57, n_pts=6, phase=p3, height_px=4
    )
    draw_star_tier(
        img, t3_top, t3_body, cx=15.5, cy_top=7.9, rx_out=6.3, ry_out=2.8,
        n_pts=6, phase=p3, tip_indices=[0, 1, 2, 4, 5]
    )

    # Crowned fir-tree sugarloaf apex rising from center of Tier 3 (y = 2..7)
    # Outlined in white[0] at the snowy cap and green[0] along glazed sides
    apex_pixels = [
        (15, 2, wh[0]), (16, 2, wh[0]),
        (14, 3, wh[0]), (15, 3, wh[6]), (16, 3, wh[5]), (17, 3, wh[0]),
        (13, 4, gr[0]), (14, 4, wh[6]), (15, 4, wh[6]), (16, 4, wh[4]), (17, 4, wh[3]), (18, 4, gr[0]),
        (13, 5, gr[0]), (14, 5, gr[5]), (15, 5, wh[5]), (16, 5, gr[4]), (17, 5, gr[3]), (18, 5, gr[0]),
        (13, 6, gr[4]), (14, 6, gr[5]), (15, 6, gr[4]), (16, 6, wh[4]), (17, 6, gr[3]), (18, 6, gr[2]),
        (14, 7, gr[5]), (15, 7, gr[4]), (16, 7, gr[4]), (17, 7, gr[3]),
    ]
    for x, y, col in apex_pixels:
        set_px(img, x, y, col)

    # Extra crisp powdered sugar flecks on prominent projecting front/side tips & board crumbs
    sugar_accents = [
        # Tier 1 projecting tips
        (4, 19, wh[6]), (5, 19, wh[5]),
        (7, 22, wh[6]), (8, 22, wh[5]), (7, 23, wh[5]),
        (15, 23, wh[6]), (16, 23, wh[5]), (15, 24, wh[5]), (16, 24, wh[4]),
        (23, 22, wh[5]), (24, 22, wh[4]), (23, 23, wh[4]),
        (26, 19, wh[4]), (27, 19, wh[3]),
        # Tier 2 projecting tips
        (8, 14, wh[6]), (9, 14, wh[5]),
        (12, 16, wh[6]), (12, 17, wh[5]), (13, 16, wh[5]),
        (18, 16, wh[5]), (19, 16, wh[4]), (19, 17, wh[4]),
        (22, 14, wh[4]), (23, 14, wh[3]),
        # Tier 3 projecting tips
        (10, 6, wh[6]), (11, 8, wh[6]), (11, 9, wh[5]),
        (15, 10, wh[6]), (16, 10, wh[5]), (15, 11, wh[5]),
        (20, 8, wh[5]), (20, 9, wh[4]), (21, 6, wh[4]),
        # Fallen powdered sugar crumbs on the wooden board
        (6, 25, wh[5]), (11, 26, wh[4]), (20, 27, wh[4]), (25, 24, wh[3]),
    ]
    for x, y, col in sugar_accents:
        set_px(img, x, y, col)

    return img


def draw_sleigh_bell_footstool():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    yl = PALETTE["yellow"]
    rd = PALETTE["red"]
    ink = PALETTE["ink"]

    # 1. Soft opaque contact shadow at bottom (y = 12..15)
    for y in range(12, 16):
        for x in range(5, 27):
            d = math.hypot((x + 0.5 - 16.0) / 11.2, (y + 0.5 - 13.6) / 2.2)
            if d <= 1.0:
                set_px(img, x, y, PALETTE["asphalt"][0] if d < 0.84 else PALETTE["pavement"][0])

    # 2. Giant squat brass sleigh bell body (y = 3..14, x = 3..28)
    bell_spans = {
        3: (6, 25),
        4: (5, 26),
        5: (4, 27),
        6: (3, 28),
        7: (3, 28),
        8: (3, 28),
        9: (3, 28),
        10: (4, 27),
        11: (5, 26),
        12: (6, 25),
        13: (8, 23),
        14: (11, 20),
    }
    bell_mask = set()
    for y, (x0, x1) in bell_spans.items():
        for x in range(x0, x1 + 1):
            bell_mask.add((x, y))

    for x, y in bell_mask:
        is_outline = any(
            (nx, ny) not in bell_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outline:
            set_px(img, x, y, yl[0])
            continue

        # 3D spherical brass shading with top-left light source
        nx = (x - 15.5) / 12.5
        ny = (y - 8.5) / 6.0
        light = -nx * 0.65 - ny * 0.55

        if light > 0.48:
            col = yl[5]
        elif light > 0.20:
            col = yl[4]
        elif light > -0.10:
            col = yl[3]
        elif light > -0.38:
            col = yl[2]
        else:
            col = yl[1]
        set_px(img, x, y, col)

    # Raised equatorial sleigh-bell brass band on left and right sides (y = 8..9)
    for x in range(4, 9):
        set_px(img, x, 8, yl[5] if x <= 6 else yl[4])
        set_px(img, x, 9, yl[2] if x <= 6 else yl[1])
    for x in range(23, 28):
        set_px(img, x, 8, yl[3] if x <= 25 else yl[2])
        set_px(img, x, 9, yl[1])

    # Specular brass gleams on upper-left curved shoulder
    for x, y in ((5, 6), (6, 6), (5, 7), (7, 7)):
        set_px(img, x, y, yl[5])

    # 3. Round red felt footpad supported on top (3/4 top plane y = 0..5, cushioned side y = 5..7)
    pad_top_spans = {
        0: (11, 20),
        1: (8, 23),
        2: (7, 24),
        3: (6, 25),
        4: (7, 24),
        5: (9, 22),
    }
    pad_full_spans = {
        0: (11, 20),
        1: (8, 23),
        2: (7, 24),
        3: (6, 25),
        4: (6, 25),
        5: (7, 24),
        6: (8, 23),
        7: (11, 20),
    }
    pad_top_mask = {
        (x, y) for y, (x0, x1) in pad_top_spans.items() for x in range(x0, x1 + 1)
    }
    pad_mask = {
        (x, y) for y, (x0, x1) in pad_full_spans.items() for x in range(x0, x1 + 1)
    }

    for x, y in pad_mask:
        is_outline = any(
            (nx, ny) not in pad_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outline:
            set_px(img, x, y, rd[0])
            continue

        if (x, y) in pad_top_mask:
            # Matte plush felt shading
            lx = (14.5 - x) / 10.0
            ly = (3.0 - y) / 3.0
            felt_l = lx * 0.55 + ly * 0.45
            if felt_l > 0.42:
                col = rd[5]
            elif felt_l > 0.08:
                col = rd[4]
            elif felt_l > -0.28:
                col = rd[3]
            else:
                col = rd[2]
            set_px(img, x, y, col)
        else:
            # Plush vertical cushion side wall above brass rim
            if x < 12:
                col = rd[3]
            elif x < 19:
                col = rd[2]
            else:
                col = rd[1]
            set_px(img, x, y, col)

    # Subtle tufted felt stitch detail & piping welt on the red footpad
    for x, y, col in (
        (12, 3, rd[2]), (13, 3, rd[5]),
        (18, 3, rd[2]), (19, 3, rd[4]),
        (15, 2, rd[3]), (16, 4, rd[2]),
        (10, 5, rd[4]), (11, 5, rd[4]), (14, 5, rd[3]), (17, 5, rd[3]),
    ):
        set_px(img, x, y, col)

    # Polished brass collar rim hugging directly under the red felt cushion
    for x in range(8, 11):
        set_px(img, x, 7, yl[4])
    for x in range(11, 16):
        set_px(img, x, 8, yl[4])
    for x in range(16, 21):
        set_px(img, x, 8, yl[3])
    for x in range(21, 24):
        set_px(img, x, 7, yl[2])

    # 4. Dark forked slit cut into the curved front of the brass bell (y = 8..13)
    slit_dark = [
        # Left fork prong + keyhole end
        (9, 8), (10, 8),
        (9, 9), (10, 9), (11, 9),
        (11, 10), (12, 10), (13, 10),
        (13, 11), (14, 11),
        # Right fork prong + keyhole end
        (21, 8), (22, 8),
        (20, 9), (21, 9), (22, 9),
        (18, 10), (19, 10), (20, 10),
        (17, 11), (18, 11),
        # Central fork junction & lower vertical stem
        (15, 11), (16, 11),
        (15, 12), (16, 12),
        (15, 13), (16, 13),
    ]
    slit_set = set(slit_dark)

    # Cut-brass thickness bevel around the forked slit
    upper_bevel = [
        (9, 7), (10, 7), (11, 8), (12, 9), (13, 9), (14, 10),
        (17, 10), (18, 9), (19, 9), (20, 8), (21, 7), (22, 7),
    ]
    for x, y in upper_bevel:
        if (x, y) not in pad_mask and (x, y) not in slit_set:
            set_px(img, x, y, yl[0])

    # Bright brass lower-edge catchlight on the cut thickness
    lower_lip_glints = [
        (9, 10, yl[4]), (10, 10, yl[4]), (11, 11, yl[5]), (12, 11, yl[4]),
        (13, 12, yl[4]), (14, 12, yl[4]), (14, 13, yl[3]),
        (17, 12, yl[3]), (18, 12, yl[3]), (19, 11, yl[3]), (21, 10, yl[2]),
    ]
    for x, y, col in lower_lip_glints:
        if (x, y) not in slit_set:
            set_px(img, x, y, col)

    # Fill the forked slit cavity with deep dark ink shades
    for x, y in slit_dark:
        set_px(img, x, y, ink[0])
    # Subtle inner cavity depth pixel while keeping slit unmistakably dark
    set_px(img, 16, 11, ink[1])

    return img


def draw_icicle_pipe_rack():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cd = PALETTE["cedar"]
    bl = PALETTE["blue"]
    gl = PALETTE["glass"]
    wh = PALETTE["white"]

    # 1. Soft opaque contact shadow under the low cedar stand (y = 29..31)
    fill_rect(draw, 3, 30, 28, 31, PALETTE["pavement"][0])
    fill_rect(draw, 2, 30, 29, 30, PALETTE["asphalt"][0])
    fill_rect(draw, 5, 31, 26, 31, PALETTE["asphalt"][0])
    set_px(img, 2, 31, PALETTE["pavement"][0])
    set_px(img, 29, 31, PALETTE["pavement"][0])

    # 2. Low cedar stand in 3/4 top-down view (y = 21..30, x = 1..30)
    # Main stand horizontal top deck (y = 22..26) & front apron (y = 27..29)
    fill_rect(draw, 1, 22, 30, 29, cd[0])

    # Top plane of cedar deck (y = 23..26)
    for y in range(23, 27):
        for x in range(2, 30):
            grain = ((x + y * 2) % 5 == 0)
            if y == 26:
                # Front bevel highlight of top plane
                col = cd[6] if x < 14 else (cd[5] if x < 24 else cd[4])
            else:
                if x < 12:
                    col = cd[5] if not grain else cd[4]
                elif x < 22:
                    col = cd[4] if not grain else cd[3]
                else:
                    col = cd[3] if not grain else cd[2]
            set_px(img, x, y, col)

    # Front vertical face of cedar stand (y = 27..28)
    for y in (27, 28):
        for x in range(2, 30):
            grain = ((x // 3 + y) % 3 == 0)
            if x < 11:
                col = cd[4] if not grain else cd[3]
            elif x < 22:
                col = cd[3] if not grain else cd[2]
            else:
                col = cd[2] if not grain else cd[1]
            set_px(img, x, y, col)

    # Two sturdy cedar block feet at left (x = 2..7) and right (x = 24..29) at y = 29..30
    fill_rect(draw, 2, 29, 7, 30, cd[0])
    for x in range(3, 7):
        set_px(img, x, 29, cd[3] if x < 5 else cd[2])
    fill_rect(draw, 24, 29, 29, 30, cd[0])
    for x in range(25, 29):
        set_px(img, x, 29, cd[2] if x < 27 else cd[1])

    # Low raised cedar end-cheeks cradling left (x = 1..3) and right (x = 28..30) ends
    # Left cheek (top plane y = 21..22, front y = 23..28)
    fill_rect(draw, 1, 20, 3, 28, cd[0])
    set_px(img, 2, 21, cd[6])
    set_px(img, 2, 22, cd[5])
    for y in range(23, 29):
        set_px(img, 2, y, cd[4] if y < 26 else cd[3])

    # Right cheek (top plane y = 21..22, front y = 23..28)
    fill_rect(draw, 28, 20, 30, 28, cd[0])
    set_px(img, 29, 21, cd[5])
    set_px(img, 29, 22, cd[4])
    for y in range(23, 29):
        set_px(img, 29, y, cd[2] if y < 26 else cd[1])

    # 3. Five hollow blue ice pipes rising in descending height (left tallest -> right shortest)
    # Each pipe i (0..4) spans 6 columns: x0 .. x0+5, sharing seam columns 8, 13, 18, 23
    top_ys = [0, 3, 6, 9, 12]

    for i, yt in enumerate(top_ys):
        x0 = 3 + 5 * i
        y_base = 24

        # Socket ring in the cedar top deck around each pipe base
        set_px(img, x0 + 1, y_base, cd[0])
        set_px(img, x0 + 2, y_base + 1, cd[0])
        set_px(img, x0 + 3, y_base + 1, cd[0])
        set_px(img, x0 + 4, y_base, cd[1])

        # Cylindrical blue ice shaft (from yt + 4 down to y_base)
        for y in range(yt + 4, y_base + 1):
            if y == y_base:
                # Curved cylinder bottom sitting in socket
                set_px(img, x0 + 2, y, bl[4])
                set_px(img, x0 + 3, y, bl[3])
                continue

            # Left boundary / shared vertical groove
            if i == 0:
                set_px(img, x0, y, bl[0] if y < 20 else cd[0])
            else:
                set_px(img, x0, y, bl[1])

            # Right boundary (drawn on rightmost pipe; intermediate seams handled by next pipe's x0)
            if i == 4:
                set_px(img, x0 + 5, y, bl[0] if y < 20 else cd[0])
            else:
                set_px(img, x0 + 5, y, bl[0])

            # 4 interior columns of translucent blue ice cylinder
            frost_glint = ((y + i * 2) % 6 in (0, 1))
            refract = ((y - i) % 5 == 0)

            c1 = bl[4] if y < 22 else bl[3]
            c2 = gl[6] if frost_glint else bl[5]
            c3 = bl[5] if refract else (bl[4] if y < yt + 11 else bl[3])
            c4 = bl[3] if refract else bl[2]

            set_px(img, x0 + 1, y, c1)
            set_px(img, x0 + 2, y, c2)
            set_px(img, x0 + 3, y, c3)
            set_px(img, x0 + 4, y, c4)

        # Broad 3/4 oval opening at the top of pipe i (6px wide x 5px tall: yt .. yt+4)
        # Row yt: top outer dark-blue ice outline
        for dx in range(1, 5):
            set_px(img, x0 + dx, yt, bl[0])

        # Row yt+1: upper outer corners + back inner icy rim + top of hollow opening
        set_px(img, x0, yt + 1, bl[0] if i == 0 else bl[1])
        set_px(img, x0 + 1, yt + 1, bl[4])
        set_px(img, x0 + 2, yt + 1, bl[0])
        set_px(img, x0 + 3, yt + 1, bl[0])
        set_px(img, x0 + 4, yt + 1, bl[3])
        set_px(img, x0 + 5, yt + 1, bl[0])

        # Row yt+2: widest 4px dark hollow interior of the oval pipe mouth
        set_px(img, x0, yt + 2, bl[0] if i == 0 else bl[2])
        set_px(img, x0 + 1, yt + 2, bl[0])
        set_px(img, x0 + 2, yt + 2, bl[0])
        set_px(img, x0 + 3, yt + 2, bl[1])
        set_px(img, x0 + 4, yt + 2, bl[1])
        set_px(img, x0 + 5, yt + 2, bl[0])

        # Row yt+3: lower hollow interior curving into bright front-side rims
        set_px(img, x0, yt + 3, bl[0] if i == 0 else bl[2])
        set_px(img, x0 + 1, yt + 3, bl[5])
        set_px(img, x0 + 2, yt + 3, bl[1])
        set_px(img, x0 + 3, yt + 3, bl[1])
        set_px(img, x0 + 4, yt + 3, bl[4])
        set_px(img, x0 + 5, yt + 3, bl[0])

        # Row yt+4: gleaming broad front oval ice lip
        set_px(img, x0, yt + 4, bl[0] if i == 0 else bl[1])
        set_px(img, x0 + 1, yt + 4, gl[6])
        set_px(img, x0 + 2, yt + 4, gl[6])
        set_px(img, x0 + 3, yt + 4, bl[5])
        set_px(img, x0 + 4, yt + 4, bl[4])
        set_px(img, x0 + 5, yt + 4, bl[0])

    # 4. Crisp white binding lashed horizontally across the front of all 5 pipes (y = 18..20)
    # Outer left and right wrap edges outlined in white[0]
    for y in (18, 19, 20):
        set_px(img, 3, y, wh[0])
        set_px(img, 28, y, wh[0])

    for i in range(5):
        x0 = 3 + 5 * i
        shade_shift = 1 if i >= 3 else 0

        # Curved 3-row white lashing band across each cylindrical pipe front
        set_px(img, x0 + 1, 18, wh[1])
        set_px(img, x0 + 2, 18, wh[5 - shade_shift])
        set_px(img, x0 + 3, 18, wh[4 - shade_shift])
        set_px(img, x0 + 4, 18, wh[1])

        set_px(img, x0 + 1, 19, wh[5 - shade_shift])
        set_px(img, x0 + 2, 19, wh[6 - shade_shift])
        set_px(img, x0 + 3, 19, wh[5 - shade_shift])
        set_px(img, x0 + 4, 19, wh[3 - shade_shift])

        set_px(img, x0 + 1, 20, wh[3 - shade_shift])
        set_px(img, x0 + 2, 20, wh[4 - shade_shift])
        set_px(img, x0 + 3, 20, wh[3 - shade_shift])
        set_px(img, x0 + 4, 20, wh[0])

        # Subtle shadow cast by binding onto the blue ice row directly below (y = 21)
        set_px(img, x0 + 1, 21, bl[2])
        set_px(img, x0 + 2, 21, bl[3])
        set_px(img, x0 + 3, 21, bl[2])
        set_px(img, x0 + 4, 21, bl[1])

    # Vertical cross-lashing knots cinching the binding between adjacent pipes
    for seam_x in (8, 13, 18, 23):
        is_right = seam_x >= 18
        set_px(img, seam_x, 17, wh[0])
        set_px(img, seam_x, 18, wh[5] if not is_right else wh[4])
        set_px(img, seam_x, 19, wh[6] if not is_right else wh[5])
        set_px(img, seam_x, 20, wh[4] if not is_right else wh[3])
        set_px(img, seam_x, 21, wh[0])

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fir-cone-sugarloaf", (32, 32), draw_fir_cone_sugarloaf()),
        ("fa-sleigh-bell-footstool", (32, 16), draw_sleigh_bell_footstool()),
        ("fa-icicle-pipe-rack", (32, 32), draw_icicle_pipe_rack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()