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
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def draw_line(img, x0, y0, x1, y1, col):
    x0, y0 = int(round(x0)), int(round(y0))
    x1, y1 = int(round(x1)), int(round(y1))
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put_px(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def point_in_poly(x, y, poly):
    px = x + 0.50013
    py = y + 0.49987
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def fill_poly_fn(img, poly, color_fn):
    w, h = img.size
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    x_min = max(0, int(math.floor(min(xs))))
    x_max = min(w - 1, int(math.ceil(max(xs))))
    y_min = max(0, int(math.floor(min(ys))))
    y_max = min(h - 1, int(math.ceil(max(ys))))
    px = img.load()
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if point_in_poly(x, y, poly):
                c = color_fn(x, y)
                if c is not None:
                    px[x, y] = c


def add_outline_4way(layer, outline_col, predicate=None):
    w, h = layer.size
    src = layer.load()
    to_set = []
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                if predicate is not None and not predicate(x, y):
                    continue
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] == 255:
                        to_set.append((x, y))
                        break
    for x, y in to_set:
        src[x, y] = outline_col


def composite_over(dst, src):
    w, h = dst.size
    dp = dst.load()
    sp = src.load()
    for y in range(h):
        for x in range(w):
            if sp[x, y][3] == 255:
                dp[x, y] = sp[x, y]


def draw_pleated_fan(size, hub, valleys, tips, lit_shades, dark_shades, rib_shades, stop_rib_before_tip=False):
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    hx, hy = hub
    for k, tip in enumerate(tips):
        v_a = valleys[k]
        v_b = valleys[k + 1]
        tx, ty = tip
        tri1 = [hub, v_a, tip]
        tri2 = [hub, tip, v_b]
        c1_light = (hx + v_a[0] + tx) + (hy + v_a[1] + ty)
        c2_light = (hx + tx + v_b[0]) + (hy + ty + v_b[1])
        if c1_light <= c2_light:
            lit_tri, dark_tri = tri1, tri2
        else:
            lit_tri, dark_tri = tri2, tri1

        max_d = max(1.0, math.hypot(tx - hx, ty - hy))

        def lit_col(x, y, md=max_d):
            t = min(1.0, math.hypot(x - hx, y - hy) / md)
            idx = min(len(lit_shades) - 1, int(t * len(lit_shades)))
            return lit_shades[idx]

        def dark_col(x, y, md=max_d):
            t = min(1.0, math.hypot(x - hx, y - hy) / md)
            idx = min(len(dark_shades) - 1, int(t * len(dark_shades)))
            return dark_shades[idx]

        fill_poly_fn(layer, dark_tri, dark_col)
        fill_poly_fn(layer, lit_tri, lit_col)

    for tip in tips:
        tx, ty = tip
        steps = max(abs(int(round(tx - hx))), abs(int(round(ty - hy))))
        if steps == 0:
            continue
        end_step = max(1, steps - 1) if stop_rib_before_tip else steps
        for s in range(0, end_step + 1):
            t = s / float(steps)
            rx = int(round(hx + (tx - hx) * t))
            ry = int(round(hy + (ty - hy) * t))
            r_idx = min(len(rib_shades) - 1, int(t * len(rib_shades)))
            put_px(layer, rx, ry, rib_shades[r_idx])

    return layer


def make_fan_palm():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fol = PAL["foliage"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    moss = PAL["moss"]
    soil = PAL["soil"]

    # Ground contact shadow
    for y in range(25, 31):
        for x in range(7, 25):
            d = math.hypot((x - 15.5) / 8.0, (y - 27.8) / 2.4)
            if d <= 1.0:
                put_px(img, x, y, wood[0] if d < 0.65 else soil[0])
    put_px(img, 10, 28, soil[1])
    put_px(img, 21, 28, soil[1])
    put_px(img, 9, 27, soil[2])

    # Back-left pleated green fan (3/4 upper-left spread)
    bl_valleys = [(4, 19), (4, 15), (4, 11), (6, 8), (9, 6), (12, 5), (16, 6)]
    bl_tips = [(2, 17), (2, 13), (3, 8), (6, 4), (10, 2), (14, 2)]
    fan_bl = draw_pleated_fan(
        (w, h),
        (14, 15),
        bl_valleys,
        bl_tips,
        [fol[4], fol[5], fol[6]],
        [fol[2], fol[3], fol[3]],
        [moss[4], fol[5], fol[6]],
        stop_rib_before_tip=True,
    )
    add_outline_4way(fan_bl, fol[0])
    composite_over(img, fan_bl)

    # Back-right pleated green fan (3/4 upper-right spread, slightly more shaded)
    br_valleys = [(16, 6), (20, 5), (23, 6), (25, 8), (27, 11), (27, 15), (27, 19)]
    br_tips = [(18, 2), (22, 2), (26, 4), (29, 8), (29, 13), (29, 17)]
    fan_br = draw_pleated_fan(
        (w, h),
        (17, 15),
        br_valleys,
        br_tips,
        [fol[3], fol[4], fol[5]],
        [fol[1], fol[2], fol[2]],
        [fol[4], fol[4], fol[5]],
        stop_rib_before_tip=True,
    )
    add_outline_4way(fan_br, fol[0])
    composite_over(img, fan_br)

    # Squat brown fibrous trunk with diamond leaf-base scales
    trunk = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(18, 29):
        if y <= 20:
            x0, x1 = 12, 19
        elif y <= 27:
            x0, x1 = 11, 20
        else:
            x0, x1 = 12, 19
        for x in range(x0, x1 + 1):
            nx = (x - x0) / max(1.0, float(x1 - x0))
            if nx < 0.25:
                base_idx = 4
            elif nx < 0.55:
                base_idx = 3
            elif nx < 0.8:
                base_idx = 2
            else:
                base_idx = 1

            # Crisscross diamond scale texture on squat palm trunk
            if ((x + y) % 3 == 0) or ((x - y) % 3 == 0):
                idx = max(1, base_idx - 1)
            else:
                idx = min(5, base_idx + (1 if nx < 0.35 else 0))

            # Cast shadow directly under forward-hanging palm fan
            if y <= 23:
                idx = max(1, idx - 1)

            col = wood[idx]
            if y >= 24 and nx < 0.4 and ((x + y) % 3 == 1) and ((x - y) % 3 != 0):
                col = cedar[5]
            put_px(trunk, x, y, col)

    add_outline_4way(trunk, wood[0])
    composite_over(img, trunk)

    # Petiole crown junction in 3/4 top-down center
    draw = ImageDraw.Draw(img)
    draw.rectangle([13, 12, 18, 15], fill=fol[2])
    draw_line(img, 13, 12, 14, 14, wood[4])
    draw_line(img, 18, 12, 17, 14, wood[2])

    # Lowest forward-turned fan showing pale ribs and sharp sawtooth edge
    fg_valleys = [(5, 15), (7, 19), (10, 20), (14, 21), (18, 21), (22, 20), (25, 19), (26, 15)]
    fg_tips = [(4, 18), (7, 22), (11, 23), (16, 24), (20, 23), (24, 22), (27, 18)]
    fan_fg = draw_pleated_fan(
        (w, h),
        (15.5, 13.5),
        fg_valleys,
        fg_tips,
        [fol[4], fol[5], fol[5]],
        [fol[2], fol[2], fol[3]],
        [straw[5], straw[4], moss[5]],
        stop_rib_before_tip=True,
    )
    # Fill top hastula bridge of the forward fan so its 3/4 top surface is solid
    fill_poly_fn(
        fan_fg,
        [(5, 15), (11, 13), (15.5, 12.5), (20, 13), (26, 15), (15.5, 15)],
        lambda x, y: fol[5] if x < 16 else fol[3],
    )
    # Re-stamp central pale hastula hub and crisp pale ribs from hub out toward each sawtooth tip
    for hx_p, hy_p, hcol in [
        (15, 13, straw[5]),
        (16, 13, straw[4]),
        (15, 14, straw[5]),
        (16, 14, straw[4]),
    ]:
        put_px(fan_fg, hx_p, hy_p, hcol)

    for tx, ty in fg_tips:
        hx0 = 15 if tx <= 16 else 16
        hy0 = 14
        steps = max(abs(tx - hx0), abs(ty - hy0))
        for s in range(1, max(1, steps)):
            t = s / float(steps)
            rx = int(round(hx0 + (tx - hx0) * t))
            ry = int(round(hy0 + (ty - hy0) * t))
            if t < 0.42:
                rcol = straw[5]
            elif t < 0.78:
                rcol = straw[4]
            else:
                rcol = moss[5]
            put_px(fan_fg, rx, ry, rcol)

    add_outline_4way(fan_fg, fol[0])
    composite_over(img, fan_fg)

    return img


def draw_bracket_shelf(canvas, cx, cy, rx, ry, trunk_attach_x):
    w, h = canvas.size
    cha = PAL["cha"]
    cream = PAL["cream"]
    rooftile = PAL["rooftile"]
    floorwood = PAL["floorwood"]

    # Cast shadow on stump bark under shelf
    cp = canvas.load()
    for y in range(int(cy), min(h, int(cy + ry + 3))):
        for x in range(max(0, trunk_attach_x - 2), min(w, int(cx + rx))):
            d = math.hypot((x - (cx - 1.0)) / (rx * 0.95), (y - (cy + 2.2)) / (ry + 0.8))
            if d <= 1.0 and cp[x, y][3] == 255:
                cp[x, y] = cha[0] if d < 0.6 else cha[1]

    shelf = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mat_map = {}

    # Shaded cream pore underside
    for y in range(max(1, int(cy - ry - 1)), min(h - 1, int(cy + ry + 3))):
        for x in range(max(1, trunk_attach_x), min(w - 1, int(cx + rx + 2))):
            d_under = math.hypot((x - cx) / rx, (y - (cy + 1.0)) / ry)
            if d_under <= 1.0:
                col = cream[2] if x < cx + 1 else cream[1]
                put_px(shelf, x, y, col)
                mat_map[(x, y)] = "cream"

    # Broad cream outer lip + zoned warm amber-brown upper cap (3/4 top plane)
    for y in range(max(1, int(cy - ry - 1)), min(h - 1, int(cy + ry + 2))):
        for x in range(max(1, trunk_attach_x - 1), min(w - 1, int(cx + rx + 2))):
            d_top = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d_top <= 1.0:
                # Distance relative to trunk attachment point for concentric bracket zones
                d_cap = math.hypot((x - (cx - 1.1)) / max(1.5, rx - 1.3), (y - (cy - 0.35)) / max(1.0, ry - 0.85))
                if d_cap > 1.0 and x >= trunk_attach_x:
                    # Broad cream-edged margin
                    if (x - cx) + (y - cy) < -0.5:
                        col = cream[6]
                    elif x < cx + rx * 0.45:
                        col = cream[5]
                    else:
                        col = cream[4]
                    put_px(shelf, x, y, col)
                    mat_map[(x, y)] = "cream"
                else:
                    # Zoned polypore upper surface
                    if d_cap < 0.42:
                        col = rooftile[2]
                    elif d_cap < 0.72:
                        col = rooftile[5] if (x < cx and y <= cy) else rooftile[4]
                    else:
                        col = rooftile[3]
                    put_px(shelf, x, y, col)
                    mat_map[(x, y)] = "cap"

    # Outline shelf according to adjacent material (cap vs cream rim)
    sp = shelf.load()
    outlines = []
    for y in range(h):
        for x in range(w):
            if sp[x, y][3] == 0:
                adj_mats = []
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and sp[nx, ny][3] == 255:
                        adj_mats.append(mat_map.get((nx, ny), "cream"))
                if adj_mats:
                    if x < trunk_attach_x:
                        ocol = cha[0]
                    elif "cap" in adj_mats and y <= cy:
                        ocol = floorwood[0]
                    else:
                        ocol = cream[0]
                    outlines.append((x, y, ocol))
    for x, y, ocol in outlines:
        sp[x, y] = ocol

    composite_over(canvas, shelf)


def make_stump_shelves():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cha = PAL["cha"]
    cream = PAL["cream"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]

    # Soft ground contact shadow under roots and overhanging shelves
    for y in range(23, 31):
        for x in range(2, 30):
            d1 = math.hypot((x - 13.0) / 11.2, (y - 26.8) / 3.2)
            d2 = math.hypot((x - 21.5) / 6.8, (y - 26.5) / 2.6)
            d = min(d1, d2)
            if d <= 1.0:
                put_px(img, x, y, darkwood[0] if d < 0.68 else cha[0])

    stump = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Main low chestnut stump cylinder & flaring root buttresses
    trunk_poly = [(5, 9), (21, 9), (22, 23), (19, 27), (7, 27), (4, 23)]
    root_left = [(5, 19), (3, 26), (6, 28), (10, 24)]
    root_front = [(10, 21), (10, 28), (15, 29), (17, 24)]
    root_right = [(17, 20), (20, 28), (24, 26), (22, 19)]

    def bark_shader(x, y):
        nx = (x - 4.0) / 19.0
        if nx < 0.22:
            idx = 5
        elif nx < 0.48:
            idx = 4
        elif nx < 0.74:
            idx = 3
        else:
            idx = 2

        # Organic vertical craggy bark furrows curving outward toward roots
        flare = int(round((y - 12) * (x - 13) * 0.06))
        grove = (x - flare) % 4
        if grove == 0:
            idx = max(1, idx - 1)
        elif grove == 2 and nx < 0.55 and y > 14:
            idx = min(6, idx + 1)

        if y > 25:
            idx = max(1, idx - 1)
        return cha[idx]

    for poly in (trunk_poly, root_left, root_front, root_right):
        fill_poly_fn(stump, poly, bark_shader)

    # Highlight left root ridge and carve deep root crevices
    draw_line(stump, 5, 21, 4, 26, cha[5])
    draw_line(stump, 11, 22, 11, 27, cha[5])
    draw_line(stump, 9, 22, 8, 26, cha[1])
    draw_line(stump, 16, 22, 18, 27, cha[1])

    # Broken jagged upper bark collar & splintered back rim
    splinters = [
        [(6, 7), (8, 4), (10, 6)],
        [(11, 6), (13, 3), (15, 6)],
        [(17, 6), (19, 4), (20, 7)],
    ]
    for sp_poly in splinters:
        fill_poly_fn(stump, sp_poly, lambda x, y: cha[4] if x < 14 else cha[2])

    # 3/4 Broken Top Plane (occupying ~38% of stump height, y=4..14)
    cx_top, cy_top = 13.0, 9.2
    rx_outer, ry_outer = 8.2, 4.2
    rx_inner, ry_inner = 6.9, 3.3

    for y in range(4, 15):
        for x in range(5, 22):
            d_out = math.hypot((x - cx_top) / rx_outer, (y - cy_top) / ry_outer)
            if d_out <= 1.0:
                d_in = math.hypot((x - cx_top) / rx_inner, (y - cy_top) / ry_inner)
                if d_in > 1.0:
                    put_px(stump, x, y, cha[4] if x < 13 else cha[2])
                else:
                    r_px = d_in * 6.9
                    top_left_lit = (x - cx_top) + (y - cy_top) < 0.0
                    if r_px < 0.95:
                        col = cedar[3]
                    elif r_px < 2.05:
                        col = cream[5] if top_left_lit else cream[4]
                    elif r_px < 2.85:
                        col = cream[2] if top_left_lit else cedar[4]
                    elif r_px < 4.25:
                        col = cream[5] if top_left_lit else cream[4]
                    elif r_px < 5.0:
                        col = cream[2] if top_left_lit else cedar[3]
                    elif r_px < 6.15:
                        col = cream[6] if top_left_lit else cream[4]
                    else:
                        col = cedar[4]
                    put_px(stump, x, y, col)

    # Pale wood tips inside the jagged broken back splinters
    put_px(stump, 8, 5, cream[5])
    put_px(stump, 13, 4, cream[6])
    put_px(stump, 13, 5, cream[5])
    put_px(stump, 18, 5, cream[4])

    # Radial age split / broken front-left notch across the cut top
    draw_line(stump, 13, 9, 9, 13, cha[1])
    put_px(stump, 9, 14, cha[1])
    put_px(stump, 11, 11, cream[6])

    add_outline_4way(stump, cha[0])
    composite_over(img, stump)

    # Three broad cream-edged bracket fungi stepping down the right side (bottom -> top for 3/4 overhang)
    draw_bracket_shelf(img, cx=20.8, cy=22.5, rx=5.4, ry=2.5, trunk_attach_x=17)
    draw_bracket_shelf(img, cx=23.5, cy=16.5, rx=5.6, ry=2.6, trunk_attach_x=19)
    draw_bracket_shelf(img, cx=21.0, cy=10.8, rx=4.9, ry=2.3, trunk_attach_x=18)

    return img


def draw_pebble(img, x, y, w_p, h_p, ramp):
    for dy in range(h_p):
        for dx in range(w_p):
            if dx == 0 and dy == 0:
                col = ramp[5]
            elif dx == w_p - 1 and dy == h_p - 1:
                col = ramp[1]
            else:
                col = ramp[3]
            put_px(img, x + dx, y + dy, col)
    put_px(img, x + w_p, y + h_p - 1, ramp[0])


def draw_slate_fin(canvas, btl, btr, tr, tl, bl, br, bbl, cleavage_offsets):
    w, h = canvas.size
    navy = PAL["navy"]
    kawara = PAL["kawara"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]

    fin = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mat_tag = {}

    poly_left = [bbl, btl, tl, bl]
    poly_top = [btl, btr, tr, tl]
    poly_front = [tl, tr, br, bl]

    # Left slate thickness spine (facing top-left light)
    y_top_l = btl[1]
    y_bot_l = max(btl[1] + 1, bl[1])

    def left_col(x, y):
        t = (y - y_top_l) / float(y_bot_l - y_top_l)
        if y % 4 == 0:
            c = kawara[5] if t < 0.5 else kawara[3]
        elif t < 0.35:
            c = kawara[5]
        elif t < 0.72:
            c = kawara[4]
        else:
            c = kawara[2]
        mat_tag[(x, y)] = "slate"
        return c

    fill_poly_fn(fin, poly_left, left_col)

    # 3/4 Top bevel plane of the thick slate slab
    x_left_t = btl[0]
    x_right_t = max(btl[0] + 1, tr[0])

    def top_col(x, y):
        t = (x - x_left_t) / float(x_right_t - x_left_t)
        if t < 0.35:
            c = steel[5]
        elif t < 0.72:
            c = steel[4]
        else:
            c = kawara[4]
        mat_tag[(x, y)] = "slate"
        return c

    fill_poly_fn(fin, poly_top, top_col)

    # Broad indigo front face (tilted diagonally like overlapping books)
    dx_edge = tl[0] - bl[0]
    dy_edge = tl[1] - bl[1]
    edge_len = max(1.0, math.hypot(dx_edge, dy_edge))

    def front_col(x, y):
        vy = (y - tl[1]) / max(1.0, float(br[1] - tl[1]))
        hx = (x - bl[0]) / max(1.0, float(tr[0] - bl[0]))
        shade_val = 0.62 * vy + 0.38 * hx
        if shade_val < 0.24:
            c = navy[4]
        elif shade_val < 0.54:
            c = navy[3]
        elif shade_val < 0.80:
            c = navy[2]
        else:
            c = navy[1]

        # Diagonal basalt cleavage planes parallel to the fin tilt
        cross_dist = ((x - bl[0]) * (-dy_edge) + (y - bl[1]) * dx_edge) / edge_len
        for off in cleavage_offsets:
            if -0.45 <= (cross_dist - off) < 0.45:
                c = navy[1] if vy > 0.45 else navy[2]
            elif 0.45 <= (cross_dist - off) < 1.25 and vy < 0.68:
                c = navy[4]
        mat_tag[(x, y)] = "indigo"
        return c

    fill_poly_fn(fin, poly_front, front_col)

    # Narrow gleaming silver top edges & crisp plane break ridges
    steps_back = max(abs(btr[0] - btl[0]), abs(btr[1] - btl[1]), 1)
    for s in range(steps_back + 1):
        t = s / float(steps_back)
        px = int(round(btl[0] + (btr[0] - btl[0]) * t))
        py = int(round(btl[1] + (btr[1] - btl[1]) * t))
        put_px(fin, px, py, steel[6] if t < 0.65 else coolwhite[3])
        mat_tag[(px, py)] = "slate"

    steps_front = max(abs(tr[0] - tl[0]), abs(tr[1] - tl[1]), 1)
    for s in range(steps_front + 1):
        t = s / float(steps_front)
        px = int(round(tl[0] + (tr[0] - tl[0]) * t))
        py = int(round(tl[1] + (tr[1] - tl[1]) * t))
        put_px(fin, px, py, coolwhite[5] if t < 0.58 else steel[6])
        mat_tag[(px, py)] = "slate"
        # Subtle mineral glint immediately beneath the narrow silver top edge
        if py + 1 < br[1] - 2 and s % 3 == 1:
            put_px(fin, px, py + 1, navy[5])
            mat_tag[(px, py + 1)] = "indigo"

    draw_line(fin, btl[0], btl[1], tl[0], tl[1], coolwhite[4])
    steps_spine = max(abs(tl[0] - bl[0]), abs(tl[1] - bl[1]), 1)
    for s in range(1, steps_spine):
        t = s / float(steps_spine)
        px = int(round(bl[0] + (tl[0] - bl[0]) * t))
        py = int(round(bl[1] + (tl[1] - bl[1]) * t))
        put_px(fin, px, py, steel[5] if t > 0.55 else kawara[5])
        mat_tag[(px, py)] = "slate"

    # Material-specific dark outlines (steel[0] on slate/silver planes, navy[0] on indigo face)
    fp = fin.load()
    out_px = []
    for y in range(h):
        for x in range(w):
            if fp[x, y][3] == 0:
                adj = []
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and fp[nx, ny][3] == 255:
                        adj.append(mat_tag.get((nx, ny), "indigo"))
                if adj:
                    ocol = steel[0] if "slate" in adj else navy[0]
                    out_px.append((x, y, ocol))
    for x, y, ocol in out_px:
        fp[x, y] = ocol

    composite_over(canvas, fin)


def cast_fin_overlap_shadow(canvas, bbl, btl, width_px=3):
    cp = canvas.load()
    navy = PAL["navy"]
    steps = max(abs(btl[0] - bbl[0]), abs(btl[1] - bbl[1]), 1)
    for s in range(steps + 1):
        t = s / float(steps)
        sx = int(round(bbl[0] + (btl[0] - bbl[0]) * t))
        sy = int(round(bbl[1] + (btl[1] - bbl[1]) * t))
        for off in range(1, width_px + 1):
            tx = sx - off
            for dy in (0, 1):
                ty = sy + dy
                if 0 <= tx < canvas.size[0] and 0 <= ty < canvas.size[1]:
                    if cp[tx, ty][3] == 255:
                        cp[tx, ty] = navy[0] if off == 1 else navy[1]


def make_basalt_fan():
    w, h = 48, 32
    rng = random.Random(2026)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pavement = PAL["pavement"]
    stone = PAL["stone"]
    asphalt = PAL["asphalt"]

    # Ground contact shadow underneath the gravel bed
    for y in range(21, 31):
        for x in range(2, 46):
            ang = math.atan2(y - 25.0, x - 24.0)
            rmod = 1.0 + 0.04 * math.sin(ang * 5.0)
            d = math.hypot((x - 24.0) / (21.5 * rmod), (y - 25.6) / (4.9 * rmod))
            if d <= 1.0:
                put_px(img, x, y, asphalt[0] if d < 0.78 else pavement[0])

    # Single unified gravel bed base
    bed = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(19, 30):
        for x in range(3, 45):
            ang = math.atan2(y - 24.5, x - 24.0)
            rmod = 1.0 + 0.05 * math.sin(ang * 5.0) + 0.03 * math.cos(ang * 3.0)
            d = math.hypot((x - 24.0) / (20.4 * rmod), (y - 24.5) / (4.6 * rmod))
            if d <= 1.0:
                noise = rng.randint(0, 3)
                if y < 23 and x < 28:
                    col = pavement[4] if noise == 0 else pavement[3]
                elif y < 26:
                    col = pavement[3] if noise == 0 else (asphalt[3] if noise == 1 else pavement[2])
                else:
                    col = pavement[2] if noise == 0 else (asphalt[2] if noise == 1 else pavement[1])
                put_px(bed, x, y, col)

    add_outline_4way(bed, pavement[0])
    composite_over(img, bed)

    # Background gravel clasts on upper rim of bed
    bg_pebbles = [
        (5, 22, 2, 2, pavement),
        (9, 20, 2, 2, stone),
        (18, 20, 2, 1, pavement),
        (28, 20, 2, 2, stone),
        (39, 21, 3, 2, pavement),
        (41, 23, 2, 2, stone),
    ]
    for px_x, px_y, pw, ph, pramp in bg_pebbles:
        draw_pebble(img, px_x, px_y, pw, ph, pramp)

    # Fin 1 (Back-left thick slate fin jutting diagonally up-right)
    draw_slate_fin(
        img,
        btl=(10, 3),
        btr=(22, 6),
        tr=(25, 10),
        tl=(13, 7),
        bl=(7, 22),
        br=(19, 24),
        bbl=(4, 19),
        cleavage_offsets=[3.6, 8.2],
    )

    # Overlap shadow + Fin 2 (Middle centerpiece fin leaning over Fin 1)
    cast_fin_overlap_shadow(img, bbl=(13, 20), btl=(21, 2), width_px=3)
    draw_slate_fin(
        img,
        btl=(21, 2),
        btr=(34, 6),
        tr=(37, 10),
        tl=(24, 6),
        bl=(16, 23),
        br=(29, 25),
        bbl=(13, 20),
        cleavage_offsets=[4.0, 9.2],
    )

    # Overlap shadow + Fin 3 (Front-right fin completing the overlapping book fan)
    cast_fin_overlap_shadow(img, bbl=(22, 22), btl=(31, 6), width_px=3)
    draw_slate_fin(
        img,
        btl=(31, 6),
        btr=(42, 11),
        tr=(45, 15),
        tl=(34, 10),
        bl=(25, 25),
        br=(37, 26),
        bbl=(22, 22),
        cleavage_offsets=[3.8, 8.0],
    )

    # Foreground gravel clasts overlapping fin bases so all 3 erupt from one gravel bed
    fg_pebbles = [
        (4, 21, 2, 2, stone),
        (6, 22, 3, 2, pavement),
        (9, 23, 2, 2, stone),
        (12, 22, 3, 2, pavement),
        (15, 24, 2, 2, stone),
        (18, 24, 3, 2, pavement),
        (21, 23, 2, 2, stone),
        (24, 25, 3, 2, pavement),
        (27, 26, 2, 2, stone),
        (30, 25, 3, 2, pavement),
        (34, 26, 3, 2, stone),
        (37, 25, 2, 2, pavement),
        (40, 24, 2, 2, pavement),
        (11, 26, 3, 2, pavement),
        (16, 27, 2, 2, stone),
        (22, 27, 3, 2, stone),
        (29, 27, 2, 2, pavement),
        (35, 27, 2, 1, pavement),
    ]
    for px_x, px_y, pw, ph, pramp in fg_pebbles:
        draw_pebble(img, px_x, px_y, pw, ph, pramp)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wilds-fan-palm", (32, 32), make_fan_palm()),
        ("fa-wilds-stump-shelves", (32, 32), make_stump_shelves()),
        ("fa-wilds-basalt-fan", (48, 32), make_basalt_fan()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()