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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def put_px(img, x, y, rgb):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h and rgb is not None:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def new_layer(w, h):
    return [[None for _ in range(w)] for _ in range(h)]


def composite_layer(img, layer, outline_rgb):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            c = layer[y][x]
            if c is None:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h) or layer[ny][nx] is None:
                    is_edge = True
                    break
            final_c = outline_rgb if is_edge else c
            img.putpixel((x, y), (final_c[0], final_c[1], final_c[2], 255))


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def dist_to_seg(px, py, x1, y1, x2, y2):
    vx, vy = x2 - x1, y2 - y1
    wx, wy = px - x1, py - y1
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(px - x1, py - y1), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    projx = x1 + t * vx
    projy = y1 + t * vy
    return math.hypot(px - projx, py - projy), t


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal color {(r, g, b)} at ({x},{y})")


def draw_viewing_cone():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    orange = PAL["orange"]
    kuro = PAL["kuro"]
    teal = PAL["teal"]
    asphalt = PAL["asphalt"]

    # 1. Opaque contact shadow under resting cone body and front flange
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            # Under wide front rim
            d_front = ((px - 18.8) / 10.6) ** 2 + ((py - 28.0) / 2.6) ** 2
            # Under tapered cone underside
            d_seg, t = dist_to_seg(px, py, 8.2, 8.8, 17.8, 26.8)
            cone_r = 2.0 + 3.2 * t
            in_inner = d_front <= 0.72 or (d_seg <= cone_r * 0.72 and py >= 9.0)
            in_outer = d_front <= 1.0 or (d_seg <= cone_r and py >= 8.5)
            if in_inner and py <= 30.8:
                put_px(img, x, y, asphalt[0])
            elif in_outer and py <= 30.8:
                put_px(img, x, y, asphalt[1])

    # Axis from narrow rear neck to wide front mouth
    ax0, ay0 = 9.8, 7.2
    ax1, ay1 = 18.8, 19.6
    adx, ady = ax1 - ax0, ay1 - ay0

    # 2. Padded black eyepiece at narrow rear
    eye_layer = new_layer(w, h)
    for step in range(45):
        s = -0.30 + (0.37 * step / 44.0)  # -0.30 .. +0.07
        cx = ax0 + adx * s
        cy = ay0 + ady * s
        # Two plump pleated rubber/leather cushion rolls
        roll1 = math.exp(-(((s + 0.21) / 0.11) ** 2))
        roll2 = math.exp(-(((s + 0.03) / 0.12) ** 2))
        pleat = -0.35 * math.exp(-(((s + 0.12) / 0.035) ** 2))
        rx = 3.2 + 1.15 * max(roll1, roll2) + pleat
        ry = 2.5 + 0.95 * max(roll1, roll2) + pleat * 0.8
        for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
                nx = (x + 0.5 - cx) / rx
                ny = (y + 0.5 - cy) / ry
                r2 = nx * nx + ny * ny
                if r2 <= 1.0:
                    light = (-0.65 * nx - 0.76 * ny)
                    if abs(s + 0.12) < 0.028:
                        c = kuro[1]
                    elif light > 0.52:
                        c = kuro[4]
                    elif light > 0.15:
                        c = kuro[3]
                    elif light > -0.25:
                        c = kuro[2]
                    else:
                        c = kuro[1]
                    eye_layer[y][x] = c
    composite_layer(img, eye_layer, kuro[0])
    # Small soft leather sheen pixels on top-left cushion rolls
    put_px(img, 6, 2, kuro[5])
    put_px(img, 7, 2, kuro[4])
    put_px(img, 8, 4, kuro[5])
    put_px(img, 7, 4, kuro[4])
    put_px(img, 6, 5, kuro[0])
    put_px(img, 7, 3, kuro[1])

    # Small copper carry-lug loop on upper ridge of cone
    draw.rectangle([13, 3, 16, 6], outline=orange[0] + (255,))
    put_px(img, 14, 3, orange[4])
    put_px(img, 15, 3, orange[3])
    put_px(img, 13, 4, orange[4])
    put_px(img, 16, 4, orange[2])

    # 3. Broad flaring copper cone body + rolled front mouth flange
    cone_layer = new_layer(w, h)
    for step in range(96):
        s = 0.05 + (0.95 * step / 95.0)
        cx = ax0 + adx * s
        cy = ay0 + ady * s
        rx = 3.8 + 6.7 * (s ** 1.03)
        ry = 3.0 + 5.6 * (s ** 1.03)

        # Mid-cone reinforcing band and front rolled collar lip
        is_band = 0.45 <= s <= 0.53
        is_flange = s >= 0.90
        if is_band:
            rx += 0.55
            ry += 0.45
        elif is_flange:
            rx += 0.65
            ry += 0.55

        for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
                nx = (x + 0.5 - cx) / rx
                ny = (y + 0.5 - cy) / ry
                r2 = nx * nx + ny * ny
                if r2 <= 1.0:
                    if not is_flange:
                        light = -0.62 * nx - 0.78 * ny
                        if 0.43 <= s < 0.45 or 0.53 < s <= 0.55:
                            c = orange[1]
                        elif light > 0.62:
                            c = orange[5] if is_band else orange[4]
                        elif light > 0.25:
                            c = orange[4] if is_band else orange[3]
                        elif light > -0.18:
                            c = orange[2]
                        else:
                            c = orange[1]
                        cone_layer[y][x] = c
                    else:
                        # Front face of copper mouth bezel
                        bevel_light = -0.60 * nx - 0.80 * ny
                        if r2 < 0.62:
                            # Inner recessed copper hood wall
                            c = orange[1] if bevel_light > 0.0 else orange[2]
                        else:
                            if bevel_light > 0.58:
                                c = orange[5]
                            elif bevel_light > 0.20:
                                c = orange[4]
                            elif bevel_light > -0.22:
                                c = orange[3]
                            else:
                                c = orange[1]
                        cone_layer[y][x] = c

    composite_layer(img, cone_layer, orange[0])

    # Specular ridge & longitudinal copper seam + rivets on cone & flange
    for px_x, px_y in ((11, 5), (12, 6), (13, 6), (15, 8), (16, 8), (17, 9)):
        put_px(img, px_x, px_y, orange[5])
    # Rolled seam line along right-upper slope
    for px_x, px_y in ((13, 8), (15, 9), (17, 10), (19, 11)):
        put_px(img, px_x, px_y, orange[1])
        put_px(img, px_x, px_y + 1, orange[4])
    # Rivets around copper front bezel
    bezel_rivets = [
        (19, 11, orange[5]),
        (13, 13, orange[5]),
        (10, 18, orange[4]),
        (12, 24, orange[3]),
        (19, 27, orange[2]),
        (26, 24, orange[2]),
        (28, 19, orange[3]),
        (25, 13, orange[4]),
    ]
    for rx_p, ry_p, rc in bezel_rivets:
        put_px(img, rx_p, ry_p, rc)

    # 4. Recessed disk of sea-green glass filling the wide mouth facing forward
    glass_layer = new_layer(w, h)
    gcx, gcy = 18.9, 19.8
    grx, gry = 7.9, 6.3
    for y in range(h):
        for x in range(w):
            nx = (x + 0.5 - gcx) / grx
            ny = (y + 0.5 - gcy) / gry
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                # Recessed shadow under upper-left copper lip + luminous green caustic toward bottom-right
                rim_overhang = (-0.62 * nx - 0.78 * ny)
                if rim_overhang > 0.56 and r2 > 0.48:
                    c = teal[1]
                elif rim_overhang > 0.25 and r2 > 0.42:
                    c = teal[2]
                elif (-rim_overhang) > 0.35 and 0.28 < r2 < 0.78:
                    c = teal[4]
                elif r2 < 0.35:
                    c = teal[3]
                else:
                    c = teal[3] if (-rim_overhang > -0.1) else teal[2]

                # Crisp diagonal specular glare streaks across the glass disk
                diag = x + y
                if r2 < 0.68:
                    if diag in (36, 37) and x <= 21 and y <= 22:
                        c = teal[5]
                    elif diag == 35 and x <= 20 and y <= 21:
                        c = teal[4]
                    elif diag == 40 and 17 <= x <= 22 and 18 <= y <= 23:
                        c = teal[5]
                glass_layer[y][x] = c

    composite_layer(img, glass_layer, teal[0])

    return img


def draw_rush_board_onto(
    img,
    top_quad,
    front_walls,
    rush_quad,
    loop_cx,
    loop_cy,
    cast_shadow_poly=None,
):
    w, h = img.size
    yellow = PAL["yellow"]
    straw = PAL["straw"]
    wood = PAL["wood"]

    # Build golden braid hull (top plane + thick blunt 3px front/side edges)
    braid_layer = new_layer(w, h)
    cx_avg = sum(p[0] for p in top_quad) / 4.0
    cy_avg = sum(p[1] for p in top_quad) / 4.0

    # Front/side blunt walls first
    for wall_poly, wall_facing in front_walls:
        for y in range(h):
            for x in range(w):
                px, py = x + 0.5, y + 0.5
                if point_in_poly(px, py, wall_poly):
                    # Diagonal plait twist texture on blunt braided edge
                    twist = (x + y) % 3
                    if wall_facing == "left":
                        c = yellow[4] if twist == 0 else (yellow[3] if twist == 1 else yellow[2])
                    elif wall_facing == "front":
                        c = yellow[3] if twist == 0 else (yellow[2] if twist == 1 else yellow[1])
                    else:
                        c = yellow[2] if twist == 0 else yellow[1]
                    braid_layer[y][x] = c

    # Top plane golden braid frame
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            if point_in_poly(px, py, top_quad):
                plait = (x * 2 + y) % 3
                is_top_left = (px - cx_avg) + (py - cy_avg) < 0.5
                if is_top_left:
                    c = yellow[5] if plait == 0 else (yellow[4] if plait == 1 else yellow[3])
                else:
                    c = yellow[4] if plait == 0 else (yellow[3] if plait == 1 else yellow[2])
                braid_layer[y][x] = c

    # Cast drop shadow onto lower board before compositing upper board
    if cast_shadow_poly is not None:
        for y in range(h):
            for x in range(w):
                r, g, b, a = img.getpixel((x, y))
                if a == 255 and point_in_poly(x + 0.5, y + 0.5, cast_shadow_poly):
                    if (r, g, b) in straw:
                        put_px(img, x, y, straw[0] if (r, g, b) == straw[1] else straw[1])
                    elif (r, g, b) in yellow:
                        put_px(img, x, y, yellow[0] if (r, g, b) == yellow[1] else yellow[1])
                    elif (r, g, b) in wood:
                        put_px(img, x, y, wood[0])

    composite_layer(img, braid_layer, yellow[0])

    # Highlight blunt top-front ridge of golden braid so top plane and front thickness read crisply
    fl, fr = top_quad[3], top_quad[2]
    steps = int(max(abs(fr[0] - fl[0]), abs(fr[1] - fl[1])) * 2) + 1
    for i in range(1, steps):
        t = i / float(steps)
        rx = int(round(fl[0] + (fr[0] - fl[0]) * t))
        ry = int(round(fl[1] + (fr[1] - fl[1]) * t))
        if 1 <= rx < w - 1 and 1 <= ry < h - 2:
            cur = img.getpixel((rx, ry))[:3]
            if cur != yellow[0]:
                put_px(img, rx, ry, yellow[5] if (rx % 2 == 0) else yellow[4])

    # Woven square rush deck inset inside the golden braid border
    rush_layer = new_layer(w, h)
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            if point_in_poly(px, py, rush_quad):
                # Alternating perpendicular rush-weave bundles
                checker = ((x // 2) + y) % 2
                grain = (x + y) % 2
                lit = (px - cx_avg) * 0.6 + (py - cy_avg) * 0.8
                if lit < -1.8:
                    c = straw[4] if checker == 0 else straw[3]
                    if grain == 0 and checker == 0:
                        c = straw[5]
                elif lit < 1.5:
                    c = straw[3] if checker == 0 else straw[2]
                else:
                    c = straw[2] if checker == 0 else straw[1]
                rush_layer[y][x] = c
    composite_layer(img, rush_layer, straw[0])

    # Raised arched leather foot loop on top of the rush deck
    # Dark shadowed tunnel opening underneath the raised arch first
    for sx in range(loop_cx - 1, loop_cx + 2):
        put_px(img, sx, loop_cy + 1, straw[0])
        put_px(img, sx, loop_cy + 2, straw[1])

    # Crisp pixel-art raised leather strap arch (outlined in wood[0], shaded wood[2..6])
    # Top outline of arch
    for lx in range(loop_cx - 1, loop_cx + 2):
        put_px(img, lx, loop_cy - 3, wood[0])
    put_px(img, loop_cx - 2, loop_cy - 2, wood[0])
    put_px(img, loop_cx + 2, loop_cy - 2, wood[0])
    put_px(img, loop_cx - 3, loop_cy - 1, wood[0])
    put_px(img, loop_cx + 3, loop_cy - 1, wood[0])
    put_px(img, loop_cx - 3, loop_cy, wood[0])
    put_px(img, loop_cx + 3, loop_cy, wood[0])
    put_px(img, loop_cx - 3, loop_cy + 1, wood[0])
    put_px(img, loop_cx + 3, loop_cy + 1, wood[0])
    put_px(img, loop_cx - 2, loop_cy + 2, wood[0])
    put_px(img, loop_cx + 2, loop_cy + 2, wood[0])

    # Inner bottom outline of arch bridge (leaves hollow shadow opening below!)
    for lx in range(loop_cx - 1, loop_cx + 2):
        put_px(img, lx, loop_cy, wood[0])

    # Leather strap body (top plane lit top-left + darker front edge)
    put_px(img, loop_cx - 1, loop_cy - 2, wood[6])
    put_px(img, loop_cx, loop_cy - 2, wood[5])
    put_px(img, loop_cx + 1, loop_cy - 2, wood[4])

    put_px(img, loop_cx - 2, loop_cy - 1, wood[5])
    put_px(img, loop_cx - 1, loop_cy - 1, wood[4])
    put_px(img, loop_cx, loop_cy - 1, wood[3])
    put_px(img, loop_cx + 1, loop_cy - 1, wood[2])
    put_px(img, loop_cx + 2, loop_cy - 1, wood[3])

    # Left & right strap anchor posts + tiny golden rivet pins
    put_px(img, loop_cx - 2, loop_cy, wood[4])
    put_px(img, loop_cx - 2, loop_cy + 1, yellow[4])
    put_px(img, loop_cx + 2, loop_cy, wood[2])
    put_px(img, loop_cx + 2, loop_cy + 1, yellow[3])


def draw_mudboards():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    soil = PAL["soil"]

    # Board 1 (lower-left square rush board, rotated slightly CCW in 3/4 view)
    b1_top = [(2.0, 4.5), (15.5, 2.5), (19.5, 9.5), (4.0, 11.5)]
    b1_walls = [
        ([(2.0, 4.5), (4.0, 11.5), (4.0, 14.2), (2.0, 7.2)], "left"),
        ([(4.0, 11.5), (19.5, 9.5), (19.5, 12.5), (4.0, 14.2)], "front"),
    ]
    b1_rush = [(4.0, 5.5), (14.2, 4.0), (17.0, 8.8), (5.5, 10.3)]

    # Board 2 (upper-right square rush board, crossed diagonally over Board 1)
    b2_top = [(14.5, 1.5), (29.5, 4.0), (27.0, 11.0), (11.5, 8.2)]
    b2_walls = [
        ([(14.5, 1.5), (11.5, 8.2), (11.5, 11.2), (14.5, 4.5)], "left"),
        ([(11.5, 8.2), (27.0, 11.0), (27.0, 14.0), (11.5, 11.2)], "front"),
        ([(27.0, 11.0), (29.5, 4.0), (29.5, 7.0), (27.0, 14.0)], "right"),
    ]
    b2_rush = [(15.8, 2.9), (27.2, 4.9), (25.4, 9.7), (13.8, 7.5)]

    # 1. Muddy contact shadow beneath both crossed boards
    shadow_polys = [
        [(2.0, 7.5), (4.0, 15.2), (20.2, 13.5), (19.5, 10.5)],
        [(11.0, 10.5), (11.5, 12.5), (27.5, 15.3), (30.0, 7.8)],
    ]
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            if any(point_in_poly(px, py, sp) for sp in shadow_polys):
                is_outer = (y == 15) or (x <= 2) or (x >= 29)
                put_px(img, x, y, soil[1] if is_outer else soil[0])

    # 2. Draw lower board (Board 1) with raised leather foot loop at left
    draw_rush_board_onto(
        img,
        top_quad=b1_top,
        front_walls=b1_walls,
        rush_quad=b1_rush,
        loop_cx=8,
        loop_cy=6,
        cast_shadow_poly=None,
    )

    # 3. Draw upper crossed board (Board 2) casting shadow onto Board 1
    b2_cast_shadow = [(13.2, 2.0), (10.2, 9.0), (10.2, 12.4), (20.5, 14.0), (21.0, 4.0)]
    draw_rush_board_onto(
        img,
        top_quad=b2_top,
        front_walls=b2_walls,
        rush_quad=b2_rush,
        loop_cx=21,
        loop_cy=5,
        cast_shadow_poly=b2_cast_shadow,
    )

    return img


def populate_tongs_arm_and_hook(layer, arm_pts, hook_top_poly, is_left_hook, steel):
    w, h = len(layer[0]), len(layer)

    # Helper to check if (px, py) lies on the broad flat-bar top plane of arm or hook
    def in_top_plane(px, py):
        if point_in_poly(px, py, hook_top_poly):
            return True, "hook"
        for i in range(len(arm_pts) - 1):
            x1, y1 = arm_pts[i]
            x2, y2 = arm_pts[i + 1]
            # Scale y slightly for 3/4 foreshortened flat-bar iron breadth
            d, _ = dist_to_seg(px, py * 1.18, x1, y1 * 1.18, x2, y2 * 1.18)
            if d <= 2.15:
                return True, "arm"
        return False, None

    # Front vertical forged thickness face first (extruded 1..3 px below top plane)
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            hit_below = False
            kind = None
            for dy in (1.0, 1.9, 2.8):
                ok, k = in_top_plane(px, py - dy)
                if ok:
                    hit_below = True
                    kind = k
                    break
            if hit_below:
                if kind == "hook":
                    if is_left_hook:
                        c = steel[2] if x < 10 else steel[1]
                    else:
                        c = steel[2] if x < 21 else steel[1]
                else:
                    c = steel[2] if x < 16 else steel[1]
                layer[y][x] = c

    # Top plane painted over the extruded front face
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            ok, kind = in_top_plane(px, py)
            if not ok:
                continue
            # Check if near top-left edge of the top plane for forged bevel highlight
            tl_free, _ = in_top_plane(px - 0.9, py - 0.9)
            br_free, _ = in_top_plane(px + 0.9, py + 0.9)
            if kind == "hook":
                if not tl_free:
                    c = steel[5]
                elif not br_free:
                    c = steel[3]
                else:
                    c = steel[4] if (is_left_hook or x < 23) else steel[3]
            else:
                if not tl_free:
                    c = steel[5] if x <= 20 else steel[4]
                elif not br_free:
                    c = steel[3]
                else:
                    c = steel[4] if x <= 19 else steel[3]
            layer[y][x] = c


def draw_cargo_tongs():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    steel = PAL["steel"]
    ibushi = PAL["ibushi"]
    asphalt = PAL["asphalt"]

    # 1. Quay ground contact shadows under both broad inward hooks
    for y in range(26, 31):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            d_left = ((px - 9.0) / 5.6) ** 2 + ((py - 28.7) / 1.9) ** 2
            d_right = ((px - 22.5) / 5.6) ** 2 + ((py - 28.7) / 1.9) ** 2
            d = min(d_left, d_right)
            if d <= 0.62:
                put_px(img, x, y, asphalt[0])
            elif d <= 1.0:
                put_px(img, x, y, asphalt[1])

    # 2. Lower caliper arm (upper-left eye -> pivot -> right bow -> right broad inward hook)
    arm_a_pts = [
        (12.0, 9.8),
        (15.8, 13.5),
        (22.0, 16.2),
        (26.2, 19.2),
        (27.0, 22.0),
        (25.5, 24.0),
    ]
    right_hook_top = [
        (28.0, 21.5),
        (27.0, 25.4),
        (22.0, 26.2),
        (17.5, 25.0),
        (17.5, 22.3),
        (21.2, 22.5),
        (24.8, 21.2),
    ]
    lower_arm_layer = new_layer(w, h)
    populate_tongs_arm_and_hook(lower_arm_layer, arm_a_pts, right_hook_top, False, steel)
    composite_layer(img, lower_arm_layer, steel[0])

    # Darken overlap zone on lower arm before drawing upper arm across it
    for y in range(10, 19):
        for x in range(11, 21):
            r, g, b, a = img.getpixel((x, y))
            if a == 255 and (r, g, b) in steel and (r, g, b) != steel[0]:
                d_cross, _ = dist_to_seg(x + 0.5, y + 0.5, 19.5, 9.8, 9.5, 16.2)
                if d_cross <= 3.3:
                    put_px(img, x, y, steel[1])

    # 3. Upper caliper arm (upper-right eye -> crosses OVER pivot -> left bow -> left broad inward hook)
    arm_b_pts = [
        (19.5, 9.8),
        (15.8, 13.5),
        (9.5, 16.2),
        (5.3, 19.2),
        (4.5, 22.0),
        (6.0, 24.0),
    ]
    left_hook_top = [
        (3.5, 21.5),
        (4.5, 25.4),
        (9.5, 26.2),
        (14.0, 25.0),
        (14.0, 22.3),
        (10.3, 22.5),
        (6.7, 21.2),
    ]
    upper_arm_layer = new_layer(w, h)
    populate_tongs_arm_and_hook(upper_arm_layer, arm_b_pts, left_hook_top, True, steel)
    composite_layer(img, upper_arm_layer, steel[0])

    # Crisp specular forged bevel glints on broad inward claw tips & upper-left arm
    for px_x, px_y in ((7, 17), (6, 18), (11, 23), (12, 23), (19, 23), (20, 23)):
        put_px(img, px_x, px_y, steel[6])

    # 4. Linkage shackles connecting upper lever ends of crossed arms to the oval ring
    link_layer = new_layer(w, h)
    for y in range(6, 13):
        for x in range(10, 22):
            px, py = x + 0.5, y + 0.5
            d1, _ = dist_to_seg(px, py, 12.0, 10.0, 15.0, 8.2)
            d2, _ = dist_to_seg(px, py, 19.5, 10.0, 16.5, 8.2)
            if min(d1, d2) <= 1.55:
                c = ibushi[5] if py < 9.0 else (ibushi[3] if px < 16.0 else ibushi[2])
                link_layer[y][x] = c
    composite_layer(img, link_layer, ibushi[0])

    # 5. Thick 3D oval lifting ring above the crossed arms (with clear open hole)
    ring_layer = new_layer(w, h)
    rcx, rcy = 15.8, 4.6
    orx, ory = 6.3, 3.4
    irx, iry = 3.1, 1.45

    def in_ring_top(px, py):
        do = ((px - rcx) / orx) ** 2 + ((py - rcy) / ory) ** 2
        di = ((px - rcx) / irx) ** 2 + ((py - rcy) / iry) ** 2
        return do <= 1.0 and di >= 1.0

    # Extruded 2px front vertical thickness of the heavy iron oval torus
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            if in_ring_top(px, py - 1.0) or in_ring_top(px, py - 1.9):
                ring_layer[y][x] = steel[2] if x < 16 else steel[1]

    # Top plane of the thick oval lifting ring
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            if in_ring_top(px, py):
                nx = (px - rcx) / orx
                ny = (py - rcy) / ory
                light = -0.62 * nx - 0.78 * ny
                if light > 0.48:
                    c = steel[6]
                elif light > 0.12:
                    c = steel[5]
                elif light > -0.25:
                    c = steel[4]
                else:
                    c = steel[3]
                ring_layer[y][x] = c

    # Ensure the central oval hole remains genuinely open so it reads unmistakably at 1x
    for hy in (4, 5):
        for hx in range(14, 18):
            ring_layer[hy][hx] = None

    composite_layer(img, ring_layer, steel[0])

    # Front clevis strap clasping the bottom bar of the oval ring
    clevis_layer = new_layer(w, h)
    for cy_p in range(6, 11):
        for cx_p in range(14, 18):
            if cy_p == 7:
                clevis_layer[cy_p][cx_p] = ibushi[5]
            elif cy_p == 8:
                clevis_layer[cy_p][cx_p] = ibushi[4] if cx_p == 15 else ibushi[3]
            else:
                clevis_layer[cy_p][cx_p] = ibushi[2]
    composite_layer(img, clevis_layer, ibushi[0])

    # 6. Heavy raised forged pivot bolt at the arm crossing
    bolt_layer = new_layer(w, h)
    bcx, bcy = 15.8, 13.3
    for y in range(10, 18):
        for x in range(12, 20):
            px, py = x + 0.5, y + 0.5
            d_top = ((px - bcx) / 2.3) ** 2 + ((py - bcy) / 1.7) ** 2
            d_bot = ((px - bcx) / 2.3) ** 2 + ((py - (bcy + 1.1)) / 1.7) ** 2
            if d_top <= 1.0:
                bolt_layer[y][x] = ibushi[6] if (px < bcx and py < bcy) else ibushi[4]
            elif d_bot <= 1.0:
                bolt_layer[y][x] = ibushi[2]
    composite_layer(img, bolt_layer, ibushi[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-divers-viewing-cone", (32, 32), draw_viewing_cone()),
        ("fa-harbor-braided-rush-mudboards", (32, 16), draw_mudboards()),
        ("fa-harbor-cargo-tongs", (32, 32), draw_cargo_tongs()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()