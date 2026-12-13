import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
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
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def render_mask(img, mask, outline_color, shade_fn):
    for x, y in mask:
        is_border = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        if is_border:
            put(img, x, y, outline_color)
        else:
            put(img, x, y, shade_fn(x, y))


def rotated_ellipse_dist(x, y, cx, cy, rx, ry, angle_deg=0.0):
    rad = math.radians(angle_deg)
    ca = math.cos(rad)
    sa = math.sin(rad)
    dx = x - cx
    dy = y - cy
    ux = dx * ca + dy * sa
    uy = -dx * sa + dy * ca
    return math.hypot(ux / rx, uy / ry)


def point_seg_dist(px, py, ax, ay, bx, by):
    vx = bx - ax
    vy = by - ay
    wx = px - ax
    wy = py - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(px - ax, py - ay), ax, ay, 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    cx = ax + t * vx
    cy = ay + t * vy
    return math.hypot(px - cx, py - cy), cx, cy, t


def cubic_bezier_points(p0, p1, p2, p3, steps=80):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (
            mt * mt * mt * p0[0]
            + 3.0 * mt * mt * t * p1[0]
            + 3.0 * mt * t * t * p2[0]
            + t * t * t * p3[0]
        )
        y = (
            mt * mt * mt * p0[1]
            + 3.0 * mt * mt * t * p1[1]
            + 3.0 * mt * t * t * p2[1]
            + t * t * t * p3[1]
        )
        pts.append((x, y))
    return pts


def draw_strapped_banquet_platters():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    blue = PAL["blue"]
    cw = PAL["coolwhite"]
    straw = PAL["straw"]
    cha = PAL["cha"]
    yel = PAL["yellow"]
    shd = PAL["asphalt"]

    # Soft ground contact shadow under straw shoe
    draw.line([(5, 15), (26, 15)], fill=shd[0])
    put(img, 4, 15, shd[1])
    put(img, 27, 15, shd[1])
    put(img, 3, 14, shd[1])
    put(img, 28, 14, shd[1])

    # Back rim of straw shoe cupping the platters on left & right shoulders
    back_straw = set()
    for y in range(5, 11):
        for x in range(2, 7):
            if rotated_ellipse_dist(x, y, 5.2, 8.2, 3.3, 3.0) <= 1.0:
                back_straw.add((x, y))
        for x in range(25, 30):
            if rotated_ellipse_dist(x, y, 26.8, 8.2, 3.3, 3.0) <= 1.0:
                back_straw.add((x, y))

    def shade_back_straw(x, y):
        if x < 16:
            return straw[3] if y <= 7 else straw[2]
        return straw[2] if y <= 7 else straw[1]

    render_mask(img, back_straw, straw[0], shade_back_straw)

    # Three stacked oval blue pottery platters standing on edge (stepped rims at top)
    p3_mask = {
        (x, y)
        for y in range(0, 13)
        for x in range(5, 27)
        if ((x - 15.5) / 10.0) ** 2 + ((y - 6.0) / 5.7) ** 2 <= 1.0
    }
    render_mask(
        img,
        p3_mask,
        blue[0],
        lambda x, y: blue[5] if x < 14 else (blue[4] if x < 20 else blue[3]),
    )

    p2_mask = {
        (x, y)
        for y in range(2, 14)
        for x in range(4, 28)
        if ((x - 15.5) / 10.9) ** 2 + ((y - 7.6) / 5.4) ** 2 <= 1.0
    }
    render_mask(
        img,
        p2_mask,
        blue[0],
        lambda x, y: blue[5] if x < 15 else (blue[4] if x < 21 else blue[3]),
    )

    p1_mask = {
        (x, y)
        for y in range(4, 15)
        for x in range(4, 28)
        if ((x - 15.5) / 11.5) ** 2 + ((y - 9.2) / 5.0) ** 2 <= 1.0
    }

    def shade_front_platter(x, y):
        well_d = ((x - 15.5) / 8.8) ** 2 + ((y - 9.5) / 3.2) ** 2
        if well_d > 1.0:
            # Stepped glazed outer flange of front platter
            if y <= 6 and (x in (9, 13, 17, 21)):
                return cw[4]
            if x < 13 and y <= 8:
                return blue[5]
            if x < 20:
                return blue[4]
            return blue[3] if y <= 8 else blue[2]
        # Recessed oval dish well (top-left inner bevel is in shadow, lower-right catches light)
        if y == 6 or (y == 7 and x < 17):
            return blue[1] if x < 13 else blue[2]
        if (x, y) in ((12, 10), (15, 10), (19, 10)):
            return cw[3]
        if x > 17 and y >= 9:
            return blue[4]
        return blue[3] if y >= 8 else blue[2]

    render_mask(img, p1_mask, blue[0], shade_front_platter)

    # Extra glaze gleam dots along stepped upper platter rims
    for gx, gy in ((12, 1), (13, 1), (10, 3), (11, 3), (12, 3), (10, 5), (11, 5)):
        put(img, gx, gy, cw[5])

    # Wide leather strap stretched across the front of the platters
    strap_mask = set()
    for x in range(3, 29):
        dx = abs(x - 15.5)
        y_shift = 0 if dx >= 6.0 else 1
        y0 = 6 + y_shift if dx >= 10.0 else 7 + y_shift
        if dx < 6.0:
            y0 = 7
        elif dx < 10.5:
            y0 = 7
        else:
            y0 = 6
        # Gentle 3/4 oval belly curve across front
        yc = 7 if dx < 8.5 else 6
        for y in range(yc, yc + 3):
            strap_mask.add((x, y))
        if dx < 5.0:
            strap_mask.add((x, 10))
            strap_mask.discard((x, 7))

    def shade_strap(x, y):
        top_inner = (x, y - 1) not in strap_mask or (x, y - 2) not in strap_mask
        if x < 14:
            return cha[6] if top_inner else cha[5]
        if x < 22:
            return cha[5] if top_inner else cha[4]
        return cha[4] if top_inner else cha[3]

    render_mask(img, strap_mask, cha[0], shade_strap)
    # Stitch / bevel detail along wide strap
    for x in range(5, 27):
        dx = abs(x - 15.5)
        ym = 8 if dx < 5.0 else (7 if dx < 8.5 else 7)
        if (x, ym) in strap_mask and (x, ym - 1) in strap_mask and (x, ym + 1) in strap_mask:
            c = cha[6] if x < 13 else (cha[5] if x < 21 else cha[4])
            put(img, x, ym, c)
            if x % 2 == 0 and (x, ym + 1) in strap_mask and (x, ym + 2) in strap_mask:
                put(img, x, ym + 1, cha[3] if x < 18 else cha[2])

    # Small brass cinch buckle on the front leather strap
    for bx in range(18, 22):
        for by in range(7, 11):
            is_edge = bx in (18, 21) or by in (7, 10)
            if is_edge:
                if (bx, by) in ((18, 7), (19, 7)):
                    put(img, bx, by, yel[5])
                elif bx == 18 or by == 7:
                    put(img, bx, by, yel[4])
                elif bx == 21 and by == 10:
                    put(img, bx, by, yel[0])
                else:
                    put(img, bx, by, yel[3])
            else:
                put(img, bx, by, cha[2] if bx == 19 else yel[4])
    put(img, 17, 7, yel[0])
    put(img, 17, 10, yel[0])
    put(img, 22, 8, yel[0])
    put(img, 22, 9, yel[0])

    # Woven straw shoe cradling bottom and lower flanks of the platters
    straw_mask = set()
    for x in range(2, 30):
        dx = abs(x - 15.5)
        if dx >= 12.5:
            y_top, y_bot = 7, 13
        elif dx >= 10.5:
            y_top, y_bot = 8, 14
        elif dx >= 8.0:
            y_top, y_bot = 10, 14
        elif dx >= 5.0:
            y_top, y_bot = 11, 14
        else:
            y_top, y_bot = 11, 14
        for y in range(y_top, y_bot + 1):
            if not (dx >= 13.0 and y == 13):
                straw_mask.add((x, y))

    def shade_straw_shoe(x, y):
        is_top_lip = (x, y - 2) not in straw_mask
        weave = (x + y * 2) % 4
        if is_top_lip:
            if x < 14:
                return straw[5] if x % 2 == 0 else straw[4]
            if x < 22:
                return straw[4] if x % 2 == 0 else straw[3]
            return straw[3] if x % 2 == 0 else straw[2]
        # Herringbone braided straw texture
        if x < 12:
            return (straw[5], straw[4], straw[2], straw[3])[weave]
        if x < 21:
            return (straw[4], straw[3], straw[1], straw[3])[weave]
        return (straw[3], straw[2], straw[1], straw[2])[weave]

    render_mask(img, straw_mask, straw[0], shade_straw_shoe)

    return img


def draw_sailmakers_cloth_shears_seat():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    dw = PAL["darkwood"]
    crm = PAL["cream"]
    yel = PAL["yellow"]
    shd = PAL["asphalt"]

    # Ground contact shadows under rear feet and front great scissor loops
    draw.line([(7, 26), (12, 26)], fill=shd[0])
    draw.line([(19, 26), (24, 26)], fill=shd[0])
    put(img, 6, 26, shd[1])
    put(img, 25, 26, shd[1])

    draw.line([(4, 30), (12, 30)], fill=shd[0])
    draw.line([(19, 30), (27, 30)], fill=shd[0])
    for sx in (3, 13, 18, 28):
        put(img, sx, 30, shd[1])
    put(img, 3, 29, shd[1])
    put(img, 28, 29, shd[1])

    # Rear crossed dark-oak frame & rear loop feet (receded in 3/4 depth)
    rear_mask = set()
    for y in range(6, 26):
        for x in range(5, 27):
            d1, _, _, _ = point_seg_dist(x, y, 8.0, 6.5, 21.0, 20.5)
            d2, _, _, _ = point_seg_dist(x, y, 23.0, 6.5, 10.0, 20.5)
            in_shank = d1 <= 1.35 or d2 <= 1.35
            rl_outer = rotated_ellipse_dist(x, y, 9.5, 22.0, 3.6, 3.2, -18.0) <= 1.0
            rl_inner = rotated_ellipse_dist(x, y, 9.5, 22.2, 1.5, 1.3, -18.0) <= 1.0
            rr_outer = rotated_ellipse_dist(x, y, 21.5, 22.0, 3.6, 3.2, 18.0) <= 1.0
            rr_inner = rotated_ellipse_dist(x, y, 21.5, 22.2, 1.5, 1.3, 18.0) <= 1.0
            if (in_shank or rl_outer or rr_outer) and not (rl_inner or rr_inner):
                rear_mask.add((x, y))

    render_mask(
        img,
        rear_mask,
        dw[0],
        lambda x, y: dw[2] if (x < 15 and y < 21) else dw[1],
    )

    # Front-to-back oak side stretcher rails supporting the square canvas seat edges
    rail_l = {
        (x, y)
        for y in range(2, 13)
        for x in range(2, 10)
        if point_seg_dist(x, y, 7.0, 3.0, 4.0, 11.2)[0] <= 1.6
    }
    rail_r = {
        (x, y)
        for y in range(2, 13)
        for x in range(22, 30)
        if point_seg_dist(x, y, 24.0, 3.0, 27.0, 11.2)[0] <= 1.6
    }
    render_mask(img, rail_l, dw[0], lambda x, y: dw[5] if x <= 5 else dw[4])
    render_mask(img, rail_r, dw[0], lambda x, y: dw[3] if x <= 26 else dw[2])

    # Helper to build one crossed dark-oak shear blade + great lower scissor loop
    def build_shear_member(top_x, loop_cx, spur_x, tilt_deg):
        m = set()
        hole = set()
        for y in range(18, 30):
            for x in range(1, 31):
                if rotated_ellipse_dist(x, y, loop_cx, 24.3, 2.7, 2.35, tilt_deg) <= 1.0:
                    hole.add((x, y))
        for y in range(10, 30):
            for x in range(1, 31):
                if (x, y) in hole:
                    continue
                # Upper oak shear shank from seat corner through brass pivot
                d_up, _, _, _ = point_seg_dist(x, y, top_x, 11.0, 15.5, 17.5)
                # Widening neck from pivot into great lower scissor loop
                neck_x = 12.2 if loop_cx < 16 else 18.8
                d_neck, _, _, _ = point_seg_dist(x, y, 15.5, 17.5, neck_x, 20.5)
                in_loop = (
                    rotated_ellipse_dist(x, y, loop_cx, 24.2, 5.6, 4.85, tilt_deg)
                    <= 1.0
                )
                # Classic sailmaker's shear outer finger-rest spur
                in_spur = math.hypot(x - spur_x, y - 25.2) <= 1.35
                if d_up <= 1.85 or d_neck <= 2.05 or in_loop or in_spur:
                    m.add((x, y))
        return m, hole

    # Member B (top-right to bottom-left great scissor loop) drawn behind Member A
    mem_b, hole_b = build_shear_member(25.5, 8.2, 2.4, -24.0)
    # Member A (top-left to bottom-right great scissor loop) crosses over Member B
    mem_a, hole_a = build_shear_member(5.5, 22.8, 28.6, 24.0)

    def make_oak_shader(top_x, loop_cx, hole_set):
        def shader(x, y):
            if y <= 18:
                _, cx, cy, _ = point_seg_dist(x, y, top_x, 11.0, 15.5, 17.5)
                lit = (x - cx) * (-0.7) + (y - cy) * (-0.7)
                if lit > 0.45:
                    return dw[5]
                if lit > -0.15:
                    return dw[4]
                if lit > -0.65:
                    return dw[3]
                return dw[2]
            # Great scissor loop: highlight top-left outer arc AND 3/4 top rim below inner hole
            below_hole = (x, y - 1) in hole_set or (x, y - 2) in hole_set
            if below_hole and y >= 26:
                return dw[5] if x < loop_cx + 1 else dw[4]
            dx = x - loop_cx
            dy = y - 24.2
            lit = dx * (-0.7) + dy * (-0.7)
            grain = (x + y * 2) % 5 == 0
            if lit > 2.2:
                return dw[5]
            if lit > 0.3:
                return dw[4] if not grain else dw[5]
            if lit > -1.8:
                return dw[3] if not grain else dw[2]
            return dw[2] if lit > -3.4 else dw[1]

        return shader

    render_mask(img, mem_b, dw[0], make_oak_shader(25.5, 8.2, hole_b))
    render_mask(img, mem_a, dw[0], make_oak_shader(5.5, 22.8, hole_a))

    # Prominent round brass pivot uniting the crossed dark-oak shear blades
    pivot_mask = {
        (x, y)
        for y in range(14, 22)
        for x in range(12, 20)
        if math.hypot(x - 15.5, y - 17.5) <= 2.65
    }

    def shade_pivot(x, y):
        if (x, y) in ((15, 18), (16, 17)):
            return yel[1]
        lit = (x - 15.5) * (-0.7) + (y - 17.5) * (-0.7)
        if lit > 0.7:
            return yel[5]
        if lit > 0.1:
            return yel[4]
        if lit > -0.6:
            return yel[3]
        return yel[2]

    render_mask(img, pivot_mask, yel[0], shade_pivot)

    # Square cream canvas seat in strict 3/4 top-down perspective (top plane y=2..10 + front hem y=10..13)
    canvas_mask = set()
    front_crease = {}
    for x in range(4, 28):
        dip = 1 if 10 <= x <= 21 else 0
        front_crease[x] = 10 + dip

    for y in range(2, 14):
        t = min(1.0, max(0.0, (y - 2.0) / 8.0))
        xl = int(round(7.0 - 3.0 * t))
        xr = int(round(24.0 + 3.0 * t))
        for x in range(xl, xr + 1):
            back_dip = 3 if (10 <= x <= 21) else 2
            fc = front_crease.get(x, 10)
            if back_dip <= y <= fc + 2:
                canvas_mask.add((x, y))

    def shade_canvas(x, y):
        fc = front_crease.get(x, 10)
        t = min(1.0, max(0.0, (y - 2.0) / 8.0))
        xl = int(round(7.0 - 3.0 * t))
        xr = int(round(24.0 + 3.0 * t))

        # Front vertical folded hem / stitched apron
        if y == fc:
            return crm[6] if x < 16 else crm[5]
        if y > fc:
            if x % 2 == 1 and y == fc + 1:
                return crm[1]
            return crm[3] if x < 15 else (crm[2] if x < 23 else crm[1])

        # Rolled side wraps over left & right dark-oak rails
        if x <= xl + 2:
            return crm[6] if y <= 7 else crm[5]
        if x >= xr - 2:
            return crm[4] if x == xr - 2 else crm[3]

        # Taut saddle-dipped top plane with subtle cloth weave & corner tension creases
        dish = rotated_ellipse_dist(x, y, 16.5, 6.6, 6.5, 2.7)
        on_crease = abs((x - 6) - (y - 3) * 1.1) < 0.65 and y <= 6
        weave = (x + y) % 3 == 0
        if on_crease or (y <= 4 and x < 14):
            return crm[6]
        if dish <= 0.62:
            return crm[3] if (x > 16 or weave) else crm[4]
        if dish <= 1.0:
            return crm[4] if (x > 15 or weave) else crm[5]
        return crm[5] if x < 20 else crm[4]

    render_mask(img, canvas_mask, crm[0], shade_canvas)

    # Brass corner tack rivets fastening canvas apron to front oak rail ends
    put(img, 5, 11, yel[4])
    put(img, 26, 11, yel[3])

    return img


def draw_brass_speaking_tube():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    yel = PAL["yellow"]
    shd = PAL["asphalt"]

    # Ground contact shadow under low oak foot and front-projecting lower brass bend
    draw.line([(6, 28), (25, 28)], fill=shd[0])
    put(img, 5, 28, shd[1])
    put(img, 26, 28, shd[1])
    put(img, 4, 27, shd[1])
    put(img, 27, 27, shd[1])

    draw.line([(11, 30), (20, 30)], fill=shd[0])
    put(img, 10, 30, shd[1])
    put(img, 21, 30, shd[1])
    draw.line([(10, 29), (21, 29)], fill=shd[0])

    # Low oak foot in strict 3/4 view: wide wood-grained top plane (y=19..24) + front vertical face (y=25..27)
    foot_mask = set()
    for y in range(19, 28):
        if y <= 24:
            t = (y - 19.0) / 5.0
            xl = int(round(7.0 - 3.0 * t))
            xr = int(round(24.0 + 3.0 * t))
        else:
            xl, xr = 4, 27
        for x in range(xl, xr + 1):
            if (y == 19 or y == 27) and (x == xl or x == xr):
                continue
            foot_mask.add((x, y))

    def shade_oak_foot(x, y):
        # Cast shadow from front-projecting lower brass S-bend across front edge of oak foot
        in_pipe_shadow = (10 <= x <= 23) and (23 <= y <= 26)
        if y == 24:
            # Beveled front ridge separating top plane and front vertical plank face
            if in_pipe_shadow:
                return wood[2]
            return wood[6] if x < 15 else (wood[5] if x < 22 else wood[4])
        if y < 24:
            # Top plane of low oak foot
            if in_pipe_shadow and y >= 23:
                return wood[2]
            grain = (x // 3 + y * 2) % 4
            if x < 14 and y <= 22:
                return wood[6] if grain == 0 else wood[5]
            if x < 21:
                return wood[5] if grain < 2 else wood[4]
            return wood[4] if grain == 0 else wood[3]
        # Front vertical face (y=25..26)
        if in_pipe_shadow:
            return wood[1]
        return wood[3] if x < 10 else (wood[2] if x < 22 else wood[1])

    render_mask(img, foot_mask, wood[0], shade_oak_foot)

    # Bolted brass mounting flange anchored on the oak foot's top plane
    flange_mask = {
        (x, y)
        for y in range(19, 24)
        for x in range(7, 17)
        if rotated_ellipse_dist(x, y, 11.5, 21.3, 4.3, 2.0) <= 1.0
    }

    def shade_flange(x, y):
        if (x, y) in ((8, 21), (15, 21)):
            return yel[5] if x < 12 else yel[1]
        return yel[5] if x < 11 else (yel[4] if x < 13 else yel[2])

    render_mask(img, flange_mask, yel[0], shade_flange)

    # Thick S-curved brass speaking tube:
    # B1 projects forward & down past the front edge (y=24..27) of the oak foot to y=29,
    # B2 sweeps up-left diagonally across the center,
    # B3 rounds the upper-left bend into the flared mouth neck.
    pts_b1 = cubic_bezier_points(
        (11.5, 21.3), (9.0, 27.6), (21.6, 29.3), (23.2, 22.4), steps=60
    )
    pts_b2 = cubic_bezier_points(
        (23.2, 22.4), (24.2, 17.9), (7.4, 13.5), (8.8, 8.8), steps=60
    )
    pts_b3 = cubic_bezier_points(
        (8.8, 8.8), (9.8, 5.2), (14.0, 5.0), (17.2, 5.5), steps=45
    )
    spine = pts_b1 + pts_b2[1:] + pts_b3[1:]
    n_spine = len(spine)

    def tube_radius_at(idx):
        u = idx / max(1, n_spine - 1)
        r = 2.48
        # Raised decorative brass coupling ferrules along the S-tube
        if abs(u - 0.30) < 0.025 or abs(u - 0.63) < 0.025:
            r += 0.62
        return r

    tube_info = {}
    for y in range(1, 31):
        for x in range(4, 29):
            best_score = 999.0
            best_data = None
            for idx, (sx, sy) in enumerate(spine):
                rad = tube_radius_at(idx)
                d = math.hypot(x - sx, y - sy)
                score = d - rad
                if score < best_score:
                    best_score = score
                    best_data = (d, rad, sx, sy, idx)
            if best_score <= 0.0 and best_data is not None:
                tube_info[(x, y)] = best_data

    tube_mask = set(tube_info.keys())

    def shade_s_tube(x, y):
        _, rad, sx, sy, idx = tube_info[(x, y)]
        u = idx / max(1, n_spine - 1)
        is_ferrule_groove = (
            0.025 <= abs(u - 0.30) < 0.042 or 0.025 <= abs(u - 0.63) < 0.042
        )
        lit = ((x - sx) * (-0.707) + (y - sy) * (-0.707)) / max(1.0, rad)
        if is_ferrule_groove and lit < 0.35:
            return yel[1]
        if 0.38 <= lit <= 0.80:
            return yel[5]
        if lit >= 0.10:
            return yel[4]
        if lit >= -0.25:
            return yel[3]
        if lit >= -0.60:
            return yel[2]
        return yel[1]

    render_mask(img, tube_mask, yel[0], shade_s_tube)

    # Flared trumpet mouth tilted upward: concave cone flaring from neck (16.6, 5.6)
    # up to a broad 3/4 upward-facing oval bell rim centered at (22.2, 4.4)
    bell_mask = set()
    for step in range(25):
        s = step / 24.0
        flare = s ** 1.45
        cx = 16.6 + 5.6 * s
        cy = 5.6 - 1.2 * s
        rx = 1.85 + 3.95 * flare
        ry = 2.55 + 0.85 * flare
        ang = -10.0 * s
        for y in range(1, 11):
            for x in range(14, 30):
                if rotated_ellipse_dist(x, y, cx, cy, rx, ry, ang) <= 1.0:
                    bell_mask.add((x, y))

    def shade_bell_exterior(x, y):
        # Brass neck collar ring where flared bell joins S-tube
        if x <= 17:
            return yel[5] if y <= 4 else (yel[4] if y <= 6 else yel[2])
        lit = (x - 21.0) * (-0.35) + (y - 5.2) * (-0.85)
        if lit > 0.9:
            return yel[5]
        if lit > -0.2:
            return yel[4]
        if lit > -1.3:
            return yel[3]
        if lit > -2.3:
            return yel[2]
        return yel[1]

    render_mask(img, bell_mask, yel[0], shade_bell_exterior)

    # Upward-tilted flared mouth oval top plane (wide rolled brass lip + deep acoustic throat)
    mouth_mask = {
        (x, y)
        for y in range(1, 9)
        for x in range(16, 29)
        if rotated_ellipse_dist(x, y, 22.3, 4.3, 5.5, 3.15, -10.0) <= 1.0
    }

    for x, y in mouth_mask:
        is_rim_outline = (
            (x - 1, y) not in mouth_mask
            or (x + 1, y) not in mouth_mask
            or (x, y - 1) not in mouth_mask
            or (x, y + 1) not in mouth_mask
        )
        if is_rim_outline:
            # Exterior outline at top/right, warm dark rim crease along front lip
            on_outer = (
                (x - 1, y) not in bell_mask
                or (x + 1, y) not in bell_mask
                or (x, y - 1) not in bell_mask
                or (x, y + 1) not in bell_mask
            )
            put(img, x, y, yel[0] if on_outer else yel[2])
            continue

        d_rim = rotated_ellipse_dist(x, y, 22.3, 4.3, 5.5, 3.15, -10.0)
        d_bore = rotated_ellipse_dist(x, y, 21.6, 4.6, 3.6, 2.0, -10.0)
        if d_rim >= 0.66 or d_bore >= 1.0:
            # Gleaming upward-facing rolled brass lip
            if x < 23 and y <= 4:
                put(img, x, y, yel[5])
            elif y <= 5 or x < 20:
                put(img, x, y, yel[4])
            else:
                put(img, x, y, yel[3])
        elif d_bore >= 0.62:
            # Inner funnel slope (catches bounce light on far right inner wall)
            put(img, x, y, yel[3] if x >= 23 else yel[2])
        elif d_bore >= 0.34:
            put(img, x, y, yel[1])
        else:
            put(img, x, y, yel[0])

    return img


def verify_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(
            f"{sprite_id}: expected size {expected_size}, got {img.size}"
        )
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(
                    f"{sprite_id}: non-binary alpha {a} at ({x}, {y})"
                )
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        (
            "fa-strapped-banquet-platters",
            (32, 16),
            draw_strapped_banquet_platters(),
        ),
        (
            "fa-sailmakers-cloth-shears-seat",
            (32, 32),
            draw_sailmakers_cloth_shears_seat(),
        ),
        (
            "fa-brass-speaking-tube",
            (32, 32),
            draw_brass_speaking_tube(),
        ),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()