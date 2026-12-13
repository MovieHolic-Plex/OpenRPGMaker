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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def draw_giants_spanner():
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    kaw = PAL["kawara"]
    kur = PAL["kuro"]
    til = PAL["tile"]
    ink = PAL["ink"]

    # Column-wise top-face intervals: list of (y_start, y_end) inclusive per x
    top_cols = {
        1: [(1, 2)],
        2: [(1, 3), (9, 10)],
        3: [(0, 3), (8, 10)],
        4: [(0, 3), (8, 11)],
        5: [(0, 3), (8, 11)],
        6: [(0, 3), (8, 11)],
        7: [(0, 3), (8, 11)],
        8: [(0, 4), (7, 11)],
        9: [(0, 11)],
        10: [(0, 11)],
        11: [(0, 11)],
        12: [(1, 10)],
        13: [(1, 10)],
        14: [(2, 9)],
        15: [(3, 8)],
    }
    for x in range(16, 32):
        top_cols[x] = [(3, 8)]
    top_cols.update({
        32: [(3, 8)],
        33: [(2, 9)],
        34: [(1, 10)],
        35: [(1, 10)],
        36: [(0, 11)],
        37: [(0, 11)],
        38: [(0, 11)],
        39: [(0, 4), (7, 11)],
        40: [(0, 3), (8, 11)],
        41: [(0, 3), (8, 11)],
        42: [(0, 3), (8, 11)],
        43: [(0, 3), (8, 11)],
        44: [(1, 3), (8, 11)],
        45: [(1, 2), (8, 10)],
        46: [(8, 10)],
    })

    top_set = set()
    for x, spans in top_cols.items():
        for y0, y1 in spans:
            for y in range(y0, y1 + 1):
                top_set.add((x, y))

    # 1. Soft floor contact shadow (opaque dark shade shifted 1px down-right)
    for x, spans in top_cols.items():
        y_low = spans[-1][1]
        is_inner_prong_edge = (x <= 7 and len(spans) == 1)
        if not is_inner_prong_edge:
            sy = y_low + 4
            if sy < h and 2 <= x <= 46:
                put_px(img, x + 1 if x < 46 else x, sy, ink[0])

    # 2. Extrude thick black lower edge (3px vertical thickness beneath every bottom contour of top face)
    lower_set = set()
    for x, spans in top_cols.items():
        for idx, (y0, y1) in enumerate(spans):
            # Inside the jaw overhang (upper prong), extrude 2px so a clear 2px open gap remains
            depth = 2 if (len(spans) == 2 and idx == 0) else 3
            if (x == 1 and idx == 0) or (x == 46 and idx == 0 and y1 <= 3):
                depth = 2
            for dy in range(1, depth + 1):
                ny = y1 + dy
                if ny < h and (x, ny) not in top_set:
                    lower_set.add((x, ny))
                    if dy == depth:
                        col = kur[0]
                    elif dy == 1:
                        # Subtle top-left metallic catch along the upper lip of the black edge
                        col = kur[2] if (x < 34 and idx == len(spans) - 1) else kur[1]
                    else:
                        col = kur[1] if x < 38 else kur[0]
                    put_px(img, x, ny, col)

    # Dark vertical side closures on far left/right tips of the extruded edge
    for (x, y) in list(lower_set):
        if (x - 1, y) not in lower_set and (x - 1, y) not in top_set and x in (1, 2, 39):
            put_px(img, x, y, kur[0])
        if (x + 1, y) not in lower_set and (x + 1, y) not in top_set and x in (8, 45, 46):
            put_px(img, x, y, kur[0])

    # 3. Render blue-gray forged iron top face
    for (x, y) in sorted(top_set):
        up_out = (x, y - 1) not in top_set
        dn_out = (x, y + 1) not in top_set
        lt_out = (x - 1, y) not in top_set
        rt_out = (x + 1, y) not in top_set

        if up_out or lt_out:
            # Darkest blue-iron ramp outline on outer top/left perimeter, inner jaw top-lit edge exception
            if up_out and y >= 7 and (x <= 8 or x >= 39):
                # Lower jaw inner rim catches light from top-left on right jaw, dark outline on outer start
                col = kaw[2] if x <= 8 else kaw[5]
            else:
                col = kaw[0]
        elif rt_out:
            col = kaw[1] if x >= 39 else kaw[2]
        elif dn_out:
            # Crisp front bevel separating blue-gray top plane from thick black lower edge
            col = kaw[3] if x < 35 else kaw[2]
        else:
            # Interior blue-gray forged iron surface shaded from top-left to bottom-right
            light_bias = (46 - x) / 46.0 - (y / 14.0) * 0.35
            if (x, y - 1) in top_set and (x, y - 2) not in top_set:
                col = kaw[6] if x < 28 else kaw[5]
            elif light_bias > 0.45:
                col = kaw[5]
            elif light_bias > 0.15:
                col = til[4] if (x + y) % 5 == 0 else kaw[4]
            else:
                col = kaw[3]

        put_px(img, x, y, col)

    # 4. Forged recessed fuller groove along the central shaft & hammer-forged facets on heads
    for x in range(16, 32):
        put_px(img, x, 4, kaw[6] if x < 25 else kaw[5])
        put_px(img, x, 5, kaw[2])
        put_px(img, x, 6, til[3] if x < 24 else kaw[2])
        put_px(img, x, 7, kaw[5] if x < 27 else kaw[4])
    put_px(img, 16, 5, kaw[3])
    put_px(img, 31, 6, kaw[2])

    # Specular glints and forged cheek stamps
    for gx, gy in [(4, 1), (5, 1), (6, 1), (36, 1), (37, 1)]:
        put_px(img, gx, gy, kaw[7] if gx < 10 else kaw[6])

    # Left & right jaw forged facet details
    for fx, fy, fc in [
        (10, 4, kaw[5]), (11, 4, kaw[6]), (10, 5, kaw[3]), (11, 5, kaw[2]),
        (10, 6, kaw[4]), (11, 6, kaw[5]), (12, 5, kaw[3]),
        (36, 4, kaw[5]), (37, 4, kaw[5]), (36, 5, kaw[2]), (37, 5, kaw[2]),
        (36, 6, kaw[4]), (37, 6, kaw[4]), (35, 5, kaw[3]),
    ]:
        put_px(img, fx, fy, fc)

    return img


def draw_braided_iron_brazier():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    kur = PAL["kuro"]
    ora = PAL["orange"]
    red = PAL["red"]
    yel = PAL["yellow"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    cx = 15.5

    # 1. Ground contact shadow under squat bowl and tripod feet
    for y in range(26, 31):
        for x in range(4, 28):
            nx = (x - cx) / 11.8
            ny = (y - 28.2) / 2.3
            if nx * nx + ny * ny <= 1.0:
                put_px(img, x, y, ink[0] if ny < 0.55 else asp[0])

    # 2. Three stout black-iron feet at the base
    feet_specs = [
        (5, 8, 25, 28, True),    # front-left foot
        (14, 17, 26, 29, True),  # front-center foot
        (23, 26, 25, 28, False), # front-right foot
    ]
    for x0, x1, y0, y1, lit_left in feet_specs:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1 or y == y1:
                    col = kur[0]
                elif x == x0 + 1 and lit_left and y < y1:
                    col = kur[3]
                else:
                    col = kur[2] if x < cx else kur[1]
                put_px(img, x, y, col)
        # Extra 1px contact shadow beneath each foot
        for sx in range(x0 + 1, x1 + 1):
            if y1 + 1 < h:
                put_px(img, sx, y1 + 1, ink[0])

    # Helper functions for squat bowl geometry
    def bowl_half_width(y):
        if y < 6:
            return 12.8
        elif y <= 18:
            return 13.3 - 0.04 * abs(y - 14)
        else:
            t = (y - 18) / 9.0
            return 13.1 - 3.6 * (t * t)

    def y_curve(x):
        nx = (x - cx) / 12.5
        return -3.0 * (nx * nx)

    # 3. Glowing orange coals inside the squat bowl cavity (visible through diamond gaps in front)
    diamond_centers = [
        (7.5, 21.0),
        (11.5, 16.0),
        (15.5, 21.8),
        (19.5, 16.0),
        (23.5, 21.0),
    ]
    for y in range(10, 27):
        hw = bowl_half_width(y) - 1.2
        y_bot = 25.8 + y_curve(cx) + (y_curve(4) if False else 0)
        for x in range(3, 29):
            if abs(x - cx) <= hw and y <= 25.5 + y_curve(x):
                # Distance to nearest diamond gap center creates glowing ember cores inside every gap
                d_min = min(math.hypot((x - dx) * 0.95, (y - dy) * 1.05) for dx, dy in diamond_centers)
                flicker = ((x * 7 + y * 13) % 5) * 0.18
                d = d_min + flicker
                if d < 1.15:
                    col = yel[5] if (x in (15, 16) and y == 22) else ora[5]
                elif d < 2.0:
                    col = ora[4]
                elif d < 2.85:
                    col = ora[3]
                elif d < 3.6:
                    col = ora[2]
                else:
                    col = ora[1] if (x + y) % 2 == 0 else ora[0]
                put_px(img, x, y, col)

    # 4. Squat bowl lower iron pan/base collar
    for x in range(4, 28):
        yb = int(round(25.8 + y_curve(x)))
        hw = bowl_half_width(yb)
        if abs(x - cx) <= hw:
            put_px(img, x, yb - 1, kur[3] if x < 16 else kur[2])
            put_px(img, x, yb, kur[1] if x < 18 else kur[0])
            put_px(img, x, yb + 1, kur[0])

    # 5. Three thick black iron bands braiding over/under around the front of the squat bowl
    def tri_wave(t):
        return 1.0 - abs(2.0 * (t % 1.0) - 1.0)

    def strand_y(s_idx, x):
        # Phase-shifted by 1/3 of 24px period -> crossings every 4px, diamond centers every 4px
        phases = [3.5, 19.5, 11.5]
        t = (x - phases[s_idx]) / 24.0
        y0 = 11.2 + y_curve(x)
        span = 14.0
        return int(round(y0 + span * tri_wave(t)))

    # Strict over/under braid permutation across each 4px crossing interval:
    # Crossing centers at x = 7.5, 11.5, 15.5, 19.5, 23.5
    # Interval midpoints at x = 5.5, 9.5, 13.5, 17.5, 21.5, 25.5
    def braid_order_at(x):
        if x < 9.5:
            # Crossing x=7.5: Strand 2 (/) OVER Strand 0 (\)
            return [1, 0, 2]
        elif x < 13.5:
            # Crossing x=11.5: Strand 0 (\) OVER Strand 1 (/)
            return [2, 1, 0]
        elif x < 17.5:
            # Crossing x=15.5: Strand 1 (/) OVER Strand 2 (\)
            return [0, 2, 1]
        elif x < 21.5:
            # Crossing x=19.5: Strand 2 (\) OVER Strand 0 (/)
            return [1, 0, 2]
        else:
            # Crossing x=23.5: Strand 0 (/) OVER Strand 1 (\)
            return [2, 1, 0]

    for x in range(2, 30):
        order = braid_order_at(x)
        for s_idx in order:
            yc = strand_y(s_idx, x)
            yc_prev = strand_y(s_idx, x - 1)
            going_up = yc < yc_prev
            # 4px thick iron band: [yc-1, yc, yc+1, yc+2]
            for dy in (-1, 0, 1, 2):
                py = yc + dy
                hw = bowl_half_width(py)
                if abs(x - cx) > hw:
                    continue
                if abs(x - cx) >= hw - 1.0:
                    col = kur[0]
                elif dy == -1 or dy == 2:
                    col = kur[0]
                elif dy == 0:
                    if x < 14:
                        col = kur[5] if going_up else kur[4]
                    elif x < 21:
                        col = kur[4] if going_up else kur[3]
                    else:
                        col = kur[3] if going_up else kur[2]
                else:  # dy == 1
                    if x < 15:
                        col = kur[2]
                    elif x < 23:
                        col = kur[1]
                    else:
                        col = kur[1] if going_up else kur[0]
                put_px(img, x, py, col)

    # Clean left/right outer silhouette outline of the braided bowl sides
    for y in range(7, 26):
        hw = bowl_half_width(y)
        xl = int(math.ceil(cx - hw))
        xr = int(math.floor(cx + hw))
        if y <= int(round(26.0 + y_curve(xl))):
            put_px(img, xl, y, kur[0])
            if xl + 1 < cx:
                cur = img.getpixel((xl + 1, y))
                if cur[3] == 255 and (cur[0], cur[1], cur[2]) in {(c[0], c[1], c[2]) for c in ora}:
                    put_px(img, xl + 1, y, kur[2])
        if y <= int(round(26.0 + y_curve(xr))):
            put_px(img, xr, y, kur[0])
            if xr - 1 > cx:
                cur = img.getpixel((xr - 1, y))
                if cur[3] == 255 and (cur[0], cur[1], cur[2]) in {(c[0], c[1], c[2]) for c in ora}:
                    put_px(img, xr - 1, y, kur[1])

    # 6. Open elliptical top of the squat bowl (3/4 top-down view: ~36% of height)
    top_cy = 6.6
    rx_out, ry_out = 13.0, 5.1
    rx_in, ry_in = 10.8, 3.6

    # Outer iron rim of open top
    for y in range(1, 14):
        for x in range(2, 30):
            d_out = math.hypot((x - cx) / rx_out, (y - top_cy) / ry_out)
            d_in = math.hypot((x - cx) / rx_in, (y - top_cy) / ry_in)
            if d_out <= 1.0 and d_in >= 0.92:
                # Outer/inner edge of iron top lip
                d_out_up = math.hypot((x - cx) / rx_out, (y - 1 - top_cy) / ry_out)
                d_out_dn = math.hypot((x - cx) / rx_out, (y + 1 - top_cy) / ry_out)
                d_out_lt = math.hypot((x - 1 - cx) / rx_out, (y - top_cy) / ry_out)
                d_out_rt = math.hypot((x + 1 - cx) / rx_out, (y - top_cy) / ry_out)
                if d_out_up > 1.0 or d_out_dn > 1.0 or d_out_lt > 1.0 or d_out_rt > 1.0:
                    col = kur[0]
                elif d_in < 1.05:
                    # Inner rim bevel warmed slightly or dark iron outline
                    col = kur[0] if y < top_cy else kur[2]
                else:
                    # Top plane of the thick black-iron rim lit from top-left
                    if x < 15 and y <= 8:
                        col = kur[5] if x < 10 else kur[4]
                    elif x < 21:
                        col = kur[3]
                    else:
                        col = kur[2]
                put_px(img, x, y, col)

    # 7. Bed of glowing orange coals heaped inside the open top
    coal_chunks = [
        (8.0, 6.5, 1.9),
        (11.5, 5.6, 2.0),
        (15.2, 5.3, 2.1),
        (19.2, 5.8, 2.0),
        (22.5, 6.7, 1.8),
        (10.2, 8.0, 2.0),
        (14.0, 7.6, 2.2),
        (17.8, 7.8, 2.1),
        (21.0, 8.2, 1.8),
        (15.8, 9.0, 1.9),
    ]
    for y in range(3, 11):
        for x in range(5, 27):
            d_in = math.hypot((x - cx) / rx_in, (y - top_cy) / ry_in)
            if d_in < 0.96:
                # Back inner iron shadow along far upper wall
                if y == 3 or (y == 4 and d_in > 0.78):
                    put_px(img, x, y, ora[0] if y == 4 else kur[1])
                    continue
                # Faceted chunks: crevices between chunks glow white-orange hot, chunk tops have ember shading
                dists = sorted(math.hypot((x - ccx), (y - ccy) * 1.25) / cr for ccx, ccy, cr in coal_chunks)
                d0 = dists[0]
                crevice = dists[1] - dists[0]
                center_heat = 1.0 - math.hypot((x - cx) / 10.5, (y - 7.0) / 3.5)

                if crevice < 0.22:
                    # Hot glowing fissure between coal chunks
                    col = yel[5] if center_heat > 0.48 else (ora[5] if center_heat > 0.2 else ora[4])
                elif d0 < 0.42:
                    # Charred / dark-crimson top crust on select outer coal lumps, hot orange on inner lumps
                    col = ora[1] if (center_heat < 0.35 and (x + y) % 2 == 0) else ora[2]
                elif d0 < 0.72:
                    col = ora[4] if center_heat > 0.4 else ora[3]
                else:
                    col = ora[5] if center_heat > 0.45 else red[4]
                put_px(img, x, y, col)

    # Extra crisp hot coal highlights in top bed and front diamond windows
    for hx, hy, hc in [
        (13, 6, yel[5]), (16, 7, yel[5]), (12, 8, ora[5]), (18, 6, ora[5]), (15, 8, ora[5]),
        (11, 16, ora[5]), (12, 16, ora[4]),
        (15, 22, yel[5]), (16, 22, ora[5]), (15, 21, ora[4]), (16, 23, ora[4]),
        (19, 16, ora[5]), (20, 16, ora[4]),
    ]:
        put_px(img, hx, hy, hc)

    return img


def draw_copper_tub_handles():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    aka = PAL["aka"]
    ink = PAL["ink"]

    cx = 15.5

    # Three nested broad copper rainbow handles (drawn outer -> middle -> inner)
    # Each tuple specifies: (y_base, sx, r_in, r_out, y_arch_max, foot_left_xs, foot_right_xs, foot_ys, rivet_y)
    handle_specs = [
        (11.0, 1.20, 8.55, 10.45, 10, [1, 2, 3], [28, 29, 30], [10, 11], 11),
        (12.0, 1.15, 5.55, 7.45, 11, [5, 6, 7], [24, 25, 26], [11, 12], 12),
        (12.6, 1.08, 2.35, 4.15, 12, [9, 10, 11], [20, 21, 22], [12, 13], 13),
    ]

    # 1. Floor contact shadows under fanned mounting feet and outer arch bases
    for sx in [1, 2, 3, 28, 29, 30]:
        put_px(img, sx, 14, ink[0])
    for sx in [5, 6, 7, 8, 24, 25, 26, 27]:
        put_px(img, sx, 15, ink[0])

    # 2. Build and render each handle back-to-front in strict 3/4 top-down view
    for idx, (y_base, sx_scale, r_in, r_out, y_arch_max, fl_xs, fr_xs, f_ys, riv_y) in enumerate(handle_specs):
        top_face = set()

        # Rainbow arch top plane
        for y in range(0, y_arch_max + 1):
            dy = y_base - y
            if dy < 0:
                continue
            for x in range(1, 31):
                dx = (x - cx) / sx_scale
                r = math.hypot(dx, dy)
                if r_in <= r <= r_out:
                    top_face.add((x, y))

        # Flat mounting feet fanning out along the near edge + bridge pixels into arch legs
        for fx in fl_xs:
            for fy in f_ys:
                top_face.add((fx, fy))
        for fx in fr_xs:
            for fy in f_ys:
                top_face.add((fx, fy))

        # Smooth neck join between arch leg and outward-flared mounting foot
        if idx == 0:
            top_face.update({(4, 10), (27, 10)})
        elif idx == 1:
            top_face.update({(8, 11), (23, 11)})
        else:
            top_face.update({(12, 12), (19, 12)})

        # Front vertical copper face (1px downward 3D thickness below top plane)
        front_face = set()
        for (x, y) in top_face:
            if (x, y + 1) not in top_face and y + 1 < h - (0 if idx == 2 else 1):
                front_face.add((x, y + 1))

        body = top_face | front_face

        # Outline in darkest shade of copper ramp (aka[0]) around 4-neighbors
        outline = set()
        for (x, y) in body:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in body:
                    outline.add((nx, ny))

        for (ox, oy) in outline:
            put_px(img, ox, oy, aka[0])

        # Shaded 3D front face (darker on right/bottom per top-left lighting)
        for (fx, fy) in front_face:
            if fx < 12:
                col = aka[3]
            elif fx < 21:
                col = aka[2]
            else:
                col = aka[1]
            put_px(img, fx, fy, col)

        # Broad hammered copper top face with directional top-left sheen
        for (tx, ty) in top_face:
            dx = tx - cx
            dy = y_base - ty
            angle = math.atan2(dy, dx)  # pi on left, pi/2 at apex, 0 on right
            is_upper_rim = (tx, ty - 1) not in top_face

            if ty in f_ys and (tx in fl_xs or tx in fr_xs):
                # Flat mounting foot surface
                if tx in fl_xs:
                    col = aka[6] if (ty == f_ys[0] and tx == fl_xs[0]) else aka[5]
                else:
                    col = aka[4] if ty == f_ys[0] else aka[3]
            else:
                # Curved rainbow copper strap
                # Peak reflection on upper-left arc (around 110..145 degrees)
                sheen = math.cos(angle - 2.22)
                if sheen > 0.88 and is_upper_rim:
                    col = aka[7]
                elif sheen > 0.55:
                    col = aka[6] if is_upper_rim else aka[5]
                elif sheen > 0.0:
                    col = aka[5]
                elif sheen > -0.55:
                    col = aka[4]
                else:
                    col = aka[3]
            put_px(img, tx, ty, col)

        # Dark copper rivet holes centered on each flat mounting foot
        riv_lx = fl_xs[1]
        riv_rx = fr_xs[1]
        put_px(img, riv_lx, riv_y, aka[1])
        put_px(img, riv_rx, riv_y, aka[1])
        # Tiny rim highlight beside each rivet hole
        put_px(img, riv_lx - 1, riv_y, aka[6] if idx < 2 else aka[5])
        put_px(img, riv_rx - 1, riv_y, aka[5] if idx < 2 else aka[4])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB ({r}, {g}, {b}) #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giants-spanner", (48, 16), draw_giants_spanner()),
        ("fa-braided-iron-brazier", (32, 32), draw_braided_iron_brazier()),
        ("fa-copper-tub-handles", (32, 16), draw_copper_tub_handles()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()