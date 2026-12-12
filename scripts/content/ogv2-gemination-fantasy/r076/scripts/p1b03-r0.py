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
ALLOWED_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}
TRANSPARENT = (0, 0, 0, 0)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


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


def dist_to_segment(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-12:
        return math.hypot(wx, wy), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    projx, projy = ax + t * vx, ay + t * vy
    return math.hypot(px - projx, py - projy), t


def is_mask_boundary(mask, x, y, w, h):
    if not mask[y][x]:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def draw_contact_shadow(img, cx, cy, rx, ry):
    asphalt = PAL["asphalt"]
    w, h = img.size
    for y in range(h):
        for x in range(w):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d <= 0.55:
                put(img, x, y, asphalt[0])
            elif d <= 0.82:
                put(img, x, y, asphalt[1])
            elif d <= 1.0:
                put(img, x, y, asphalt[2])


def build_pastry_sunburst():
    """fa-court-pastry-sunburst: 32x16 px.
    Low blue serving stand holding a golden apricot tart with broad pointed
    pastry rays, one wedge pulled forward to expose the orange filling.
    """
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    blue = PAL["blue"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow beneath pedestal and pulled-out wedge
    draw_contact_shadow(img, 14.5, 14.2, 8.8, 1.45)
    for x in range(19, 27):
        put(img, x, 14, asphalt[1] if 20 <= x <= 25 else asphalt[2])
    for x in range(20, 26):
        put(img, x, 15, asphalt[1] if 21 <= x <= 24 else asphalt[2])

    # 2. Low blue serving stand: flared pedestal foot (y=11..14, x=8..21)
    hline(img, 9, 20, 14, blue[0])
    put(img, 8, 13, blue[0])
    put(img, 9, 13, blue[4])
    put(img, 10, 13, blue[4])
    hline(img, 11, 13, 13, blue[3])
    hline(img, 14, 17, 13, blue[2])
    hline(img, 18, 19, 13, blue[1])
    put(img, 20, 13, blue[1])
    put(img, 21, 13, blue[0])

    put(img, 9, 12, blue[0])
    hline(img, 10, 13, 12, blue[2])
    hline(img, 14, 19, 12, blue[1])
    put(img, 20, 12, blue[0])

    # 3. Low blue oval platter (top plane + 2px front rim thickness)
    pcx, pcy, prx, pry = 14.5, 6.7, 13.6, 4.3
    top_plate = [[False] * w for _ in range(h)]
    full_plate = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            dt = math.hypot((x - pcx) / prx, (y - pcy) / pry)
            db = math.hypot((x - pcx) / prx, (y - (pcy + 1.45)) / pry)
            if dt <= 1.0:
                top_plate[y][x] = True
                full_plate[y][x] = True
            elif db <= 1.0 and y > pcy:
                full_plate[y][x] = True

    for y in range(h):
        for x in range(w):
            if not full_plate[y][x]:
                continue
            if is_mask_boundary(full_plate, x, y, w, h):
                put(img, x, y, blue[0])
            elif not top_plate[y][x] or (y + 1 < h and not top_plate[y + 1][x] and y >= 9):
                # Front vertical thickness of platter rim
                if x < 7:
                    put(img, x, y, blue[3])
                elif x < 13:
                    put(img, x, y, blue[4])
                elif x < 18:
                    put(img, x, y, blue[3])
                elif x < 23:
                    put(img, x, y, blue[2])
                else:
                    put(img, x, y, blue[1])
            else:
                dt = math.hypot((x - pcx) / prx, (y - pcy) / pry)
                if dt >= 0.78:
                    # Raised blue platter rim
                    if x < 13 and y <= 6:
                        put(img, x, y, blue[5] if (4 <= x <= 10 and y <= 4) else blue[4])
                    elif x < 16:
                        put(img, x, y, blue[4])
                    elif y <= 6:
                        put(img, x, y, blue[3])
                    else:
                        put(img, x, y, blue[2])
                else:
                    # Recessed platter well
                    put(img, x, y, blue[2] if x < 13 else blue[1])

    # 4. Golden apricot sunburst tart (8 broad pointed rays, SE ray pulled forward)
    tcx, tcy = 14.2, 6.1
    tips = []
    valleys = []
    for k in range(8):
        ang_t = k * (math.pi / 4.0)
        tips.append((tcx + 11.7 * math.cos(ang_t), tcy + 4.55 * math.sin(ang_t)))
        ang_v = ang_t + (math.pi / 8.0)
        valleys.append((tcx + 6.4 * math.cos(ang_v), tcy + 2.55 * math.sin(ang_v)))

    # Main tart polygon excludes ray k=1 (between valleys[0] and valleys[1])
    main_poly = [
        (tcx, tcy),
        valleys[1],
        tips[2], valleys[2],
        tips[3], valleys[3],
        tips[4], valleys[4],
        tips[5], valleys[5],
        tips[6], valleys[6],
        tips[7], valleys[7],
        tips[0], valleys[0],
    ]

    tart_top = [[False] * w for _ in range(h)]
    tart_ext = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            px, py = x + 0.05, y + 0.05
            if point_in_poly(px, py, main_poly):
                tart_top[y][x] = True
                tart_ext[y][x] = True
            elif (
                point_in_poly(px, py - 1.0, main_poly)
                or point_in_poly(px, py - 1.6, main_poly)
            ) and y >= 6:
                tart_ext[y][x] = True

    # Draw main tart body + exposed apricot filling along the two cut walls
    for y in range(h):
        for x in range(w):
            if not tart_ext[y][x]:
                continue
            d_cut_left, _ = dist_to_segment(x, y, tcx, tcy + 0.8, valleys[1][0], valleys[1][1] + 1.4)
            d_cut_back, _ = dist_to_segment(x, y, tcx, tcy + 0.8, valleys[0][0], valleys[0][1] + 1.2)
            in_cut_wall = (not tart_top[y][x]) and (
                (d_cut_left <= 1.65 and x >= 13 and x <= 18)
                or (d_cut_back <= 1.55 and x >= 14 and x <= 21)
            )

            if is_mask_boundary(tart_ext, x, y, w, h):
                if in_cut_wall or (
                    (d_cut_left <= 1.3 or d_cut_back <= 1.3) and x >= 14 and y >= 6
                ):
                    put(img, x, y, orange[0])
                else:
                    put(img, x, y, yellow[0])
            elif in_cut_wall:
                # Exposed thick orange apricot filling layer inside the cut tart walls
                if d_cut_left <= 1.65 and x <= 17:
                    put(img, x, y, orange[4] if y <= 8 else orange[3])
                else:
                    put(img, x, y, orange[3] if x <= 17 else orange[2])
            elif not tart_top[y][x]:
                # Front baked golden crust thickness
                put(img, x, y, yellow[2] if x < 13 else yellow[1])
            else:
                # Top surface of sunburst tart: central glazed apricot dome + golden rays
                dr = math.hypot((x - tcx) / 4.9, (y - tcy) / 2.05)
                if dr <= 0.86:
                    if x <= 13 and y <= 5:
                        put(img, x, y, orange[5] if (x == 12 and y == 5) else orange[4])
                    elif x <= 15 and y <= 6:
                        put(img, x, y, orange[3])
                    else:
                        put(img, x, y, orange[2])
                elif dr <= 1.04:
                    put(img, x, y, orange[1] if (x > 15 or y > 6) else orange[2])
                else:
                    # Golden pastry ray shading from top-left light
                    if x < 13 and y <= 6:
                        put(img, x, y, yellow[5] if (y <= 4 or x <= 7) else yellow[4])
                    elif x < 17 and y <= 5:
                        put(img, x, y, yellow[4])
                    elif x < 14:
                        put(img, x, y, yellow[4] if y <= 8 else yellow[3])
                    elif y <= 5:
                        put(img, x, y, yellow[3])
                    else:
                        put(img, x, y, yellow[2])

    # Crisp golden inner highlights on the 7 main pointed ray tips
    ray_highlights = [
        (14, 2, yellow[5]), (14, 3, yellow[4]),
        (7, 3, yellow[5]), (8, 4, yellow[4]),
        (4, 6, yellow[5]), (5, 6, yellow[4]),
        (7, 9, yellow[4]), (8, 8, yellow[4]),
        (14, 10, yellow[3]), (14, 9, yellow[4]),
        (21, 3, yellow[4]), (20, 4, yellow[4]),
        (24, 6, yellow[3]), (23, 6, yellow[4]),
    ]
    for rx_p, ry_p, col in ray_highlights:
        put(img, rx_p, ry_p, col)

    # Reinforce juicy orange filling exposed right at the V-cut interior walls
    put(img, 15, 7, orange[4])
    put(img, 15, 8, orange[3])
    put(img, 16, 8, orange[4])
    put(img, 16, 9, orange[3])
    put(img, 17, 7, orange[3])
    put(img, 18, 7, orange[2])
    put(img, 19, 7, orange[2])
    # Clear dark blue platter gap behind the pulled-forward wedge
    put(img, 17, 8, blue[1])
    put(img, 18, 8, blue[1])
    put(img, 19, 8, blue[1])
    put(img, 17, 9, blue[1])

    # 5. Pulled-forward wedge (ray k=1 shifted forward/down-right over the front platter rim)
    dx_w, dy_w = 4.0, 2.7
    w_apex = (tcx + dx_w, tcy + dy_w)
    w_v0 = (valleys[0][0] + dx_w - 0.3, valleys[0][1] + dy_w - 0.2)
    w_tip = (tips[1][0] + dx_w + 0.4, tips[1][1] + dy_w + 0.4)
    w_v1 = (valleys[1][0] + dx_w - 0.2, valleys[1][1] + dy_w + 0.1)
    wedge_poly = [w_apex, w_v0, w_tip, w_v1]

    w_top = [[False] * w for _ in range(h)]
    w_ext = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            px, py = x + 0.05, y + 0.05
            if point_in_poly(px, py, wedge_poly):
                w_top[y][x] = True
                w_ext[y][x] = True
            elif (
                point_in_poly(px, py - 1.0, wedge_poly)
                or point_in_poly(px, py - 1.8, wedge_poly)
            ):
                w_ext[y][x] = True

    for y in range(h):
        for x in range(w):
            if not w_ext[y][x]:
                continue
            d_side, _ = dist_to_segment(x, y, w_apex[0], w_apex[1] + 1.0, w_v1[0], w_v1[1] + 1.4)
            is_filling_side = (d_side <= 1.75 and x <= 22)

            if is_mask_boundary(w_ext, x, y, w, h):
                put(img, x, y, orange[0] if (is_filling_side and not w_top[y][x]) else yellow[0])
            elif not w_top[y][x]:
                if is_filling_side:
                    put(img, x, y, orange[4] if x <= 20 else orange[3])
                else:
                    put(img, x, y, yellow[2] if x <= 23 else yellow[1])
            else:
                dw = math.hypot((x - w_apex[0]) / 3.6, (y - w_apex[1]) / 1.8)
                if dw <= 0.95:
                    put(img, x, y, orange[4] if y <= 9 else orange[3])
                else:
                    if y <= 10 and x <= 23:
                        put(img, x, y, yellow[5] if x <= 21 else yellow[4])
                    elif x <= 24:
                        put(img, x, y, yellow[4] if y <= 11 else yellow[3])
                    else:
                        put(img, x, y, yellow[3])

    # Fine hand-tuned pixel polish on the pulled wedge so its filling & pointed ray read sharply
    put(img, 18, 9, orange[0])
    put(img, 19, 9, orange[5])
    put(img, 20, 9, orange[4])
    put(img, 19, 10, orange[4])
    put(img, 20, 10, orange[3])
    put(img, 20, 11, orange[4])
    put(img, 21, 11, orange[3])
    put(img, 19, 11, orange[0])
    put(img, 20, 12, orange[0])
    put(img, 22, 10, yellow[5])
    put(img, 23, 11, yellow[4])
    put(img, 24, 11, yellow[4])
    put(img, 25, 12, yellow[3])
    put(img, 26, 12, yellow[0])

    return img


def draw_striped_mallet_head(img, p0, p1, radius, light_side=1):
    """Draws a stout 3/4 cylindrical striped lawn mallet head from inner back end p0
    to outer front circular face center p1.
    """
    wood = PAL["wood"]
    cream = PAL["cream"]
    blue = PAL["blue"]
    w, h = img.size

    ax, ay = p0
    bx, by = p1
    dx, dy = bx - ax, by - ay
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    # Upward-facing normal (with negative ny so s < 0 is top/lit surface)
    nx, ny = -uy, ux
    if ny > 0:
        nx, ny = -nx, -ny

    cap_aspect = 0.56
    mask = [[False] * w for _ in range(h)]
    meta = [[None] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            rx_p, ry_p = x - ax, y - ay
            t = rx_p * ux + ry_p * uy
            s = rx_p * nx + ry_p * ny

            # Outer front circular striking face centered at p1 (t = length)
            d_front = math.hypot((t - length) / (radius * cap_aspect), s / radius)
            # Inner back rounded cap centered at p0 (t = 0)
            d_back = math.hypot(t / (radius * cap_aspect), s / radius)

            in_front = d_front <= 1.03
            in_body = (0.0 <= t <= length and abs(s) <= radius) or (t < 0.0 and d_back <= 1.0)

            if in_front or in_body:
                mask[y][x] = True
                meta[y][x] = (t / length, s / radius, in_front, d_front)

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            tn, sn, in_front, d_front = meta[y][x]

            # Determine stripe ramp along cylinder length
            if in_front:
                ramp = wood
            else:
                # Account for curved elliptical stripe wrap across cylinder cross-section
                t_curved = tn - 0.10 * math.sqrt(max(0.0, 1.0 - min(1.0, sn * sn)))
                if t_curved < 0.16 or t_curved > 0.84:
                    ramp = wood
                elif t_curved < 0.34 or t_curved > 0.66:
                    ramp = cream
                else:
                    ramp = blue

            if is_mask_boundary(mask, x, y, w, h):
                put(img, x, y, ramp[0])
                continue

            if in_front:
                # 3/4 oval striking face of cylinder
                if d_front >= 0.78:
                    put(img, x, y, wood[1] if sn > 0.1 else wood[2])
                elif d_front >= 0.52:
                    if light_side > 0:
                        put(img, x, y, wood[5] if sn < 0.0 else wood[4])
                    else:
                        put(img, x, y, wood[4] if sn < 0.0 else wood[3])
                else:
                    put(img, x, y, wood[4] if (light_side > 0 and sn < 0.1) else wood[3])
            else:
                # Cylindrical barrel shading perpendicular to axis
                hi = len(ramp) - 1
                if sn < -0.78:
                    idx = max(2, hi - 2)
                elif sn < -0.32:
                    idx = hi if light_side > 0 else hi - 1
                elif sn < 0.15:
                    idx = hi - 1 if light_side > 0 else hi - 2
                elif sn < 0.58:
                    idx = max(1, hi - 3)
                else:
                    idx = 1
                put(img, x, y, ramp[idx])


def draw_striped_shaft(img, x0, y0, x1, y1, half_w):
    wood = PAL["wood"]
    cream = PAL["cream"]
    blue = PAL["blue"]
    w, h = img.size

    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux
    if ny > 0:
        nx, ny = -nx, -ny

    for y in range(h):
        for x in range(w):
            d, t = dist_to_segment(x, y, x0, y0, x1, y1)
            if d > half_w:
                continue
            s = (x - x0) * nx + (y - y0) * ny

            # Lower shaft court stripes
            if 0.66 <= t <= 0.77:
                ramp = cream
            elif 0.77 < t <= 0.88:
                ramp = blue
            else:
                ramp = wood

            if d > half_w - 0.88:
                put(img, x, y, ramp[0])
            else:
                hi = len(ramp) - 1
                if s < -0.15:
                    put(img, x, y, ramp[hi - 1])
                elif s < 0.35:
                    put(img, x, y, ramp[max(2, hi - 2)])
                else:
                    put(img, x, y, ramp[max(1, hi - 4)])


def build_crown_mallet_rack():
    """fa-court-crown-mallet-rack: 32x32 px.
    Two stout striped lawn mallets cross in a low gilded cradle, with their
    cylindrical heads projecting sideways above a large red ball nestled at the front.
    """
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    gold = PAL["yellow"]
    red = PAL["red"]

    # 1. Ground contact shadow under cradle and front ball pocket
    draw_contact_shadow(img, 15.5, 27.6, 11.2, 2.2)
    draw_contact_shadow(img, 15.5, 28.6, 6.2, 1.9)

    # 2. Low gilded cradle — rear arch, central crown finial, and rear yoke prongs
    # Central crown crest at back of cradle (x=12..19, y=12..18)
    crown_mask = [[False] * w for _ in range(h)]
    crown_poly = [
        (11, 18), (11, 14), (13, 15), (15.5, 11.5), (18, 15), (20, 14), (20, 18)
    ]
    for y in range(11, 20):
        for x in range(10, 22):
            if point_in_poly(x + 0.1, y + 0.1, crown_poly):
                crown_mask[y][x] = True
    # Rear curved golden rail connecting left and right posts (y=16..20, x=6..25)
    for y in range(16, 22):
        for x in range(6, 26):
            yc = 17.5 + 1.3 * ((x - 15.5) / 10.0) ** 2
            if abs(y - yc) <= 1.35:
                crown_mask[y][x] = True
    # Rear prongs of left and right U-cradle supports + lower floor ring
    for y in range(13, 25):
        for x in (5, 6, 7):
            if 13 <= y <= 24:
                crown_mask[y][x] = True
        for x in (24, 25, 26):
            if 13 <= y <= 24:
                crown_mask[y][x] = True
    for y in range(21, 27):
        for x in range(6, 26):
            d_ring = math.hypot((x - 15.5) / 10.2, (y - 23.8) / 2.6)
            if 0.65 <= d_ring <= 1.0:
                crown_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not crown_mask[y][x]:
                continue
            if is_mask_boundary(crown_mask, x, y, w, h):
                put(img, x, y, gold[0])
            else:
                if y <= 14 and x <= 16:
                    put(img, x, y, gold[5])
                elif x < 14:
                    put(img, x, y, gold[4] if y < 19 else gold[3])
                elif x < 19:
                    put(img, x, y, gold[3] if y < 19 else gold[2])
                else:
                    put(img, x, y, gold[2] if y < 20 else gold[1])

    # Crown jewel/finial glints
    put(img, 15, 13, gold[5])
    put(img, 12, 15, gold[4])
    put(img, 19, 15, gold[3])

    # 3. Crossed stout striped mallet shafts resting inside the cradle
    # Shaft 1: upper-left head joint (8.5, 8.8) down-right into right cradle rest (22.5, 24.2)
    draw_striped_shaft(img, 8.5, 8.8, 22.5, 24.2, 1.85)
    # Shaft 2: upper-right head joint (22.5, 8.8) down-left into left cradle rest (8.5, 24.2)
    draw_striped_shaft(img, 22.5, 8.8, 8.5, 24.2, 1.85)

    # 4. Stout striped cylindrical heads projecting sideways left & right
    draw_striped_mallet_head(img, (11.6, 5.2), (3.4, 11.2), radius=3.6, light_side=1)
    draw_striped_mallet_head(img, (19.4, 5.2), (27.6, 11.2), radius=3.6, light_side=-1)

    # 5. Low gilded cradle — front pillars (locking shafts inside U-notches) & back ball cup
    front_cradle = [[False] * w for _ in range(h)]
    for y in range(15, 27):
        # Left front gilded pillar with crown point at y=15..16
        for x in range(4, 10):
            if y == 15 and x in (5, 6):
                front_cradle[y][x] = True
            elif y == 16 and 5 <= x <= 7:
                front_cradle[y][x] = True
            elif 17 <= y <= 25 and 5 <= x <= 8:
                front_cradle[y][x] = True
            elif y == 26 and 6 <= x <= 9:
                front_cradle[y][x] = True
        # Right front gilded pillar with crown point at y=15..16
        for x in range(22, 28):
            if y == 15 and x in (25, 26):
                front_cradle[y][x] = True
            elif y == 16 and 24 <= x <= 26:
                front_cradle[y][x] = True
            elif 17 <= y <= 25 and 23 <= x <= 26:
                front_cradle[y][x] = True
            elif y == 26 and 22 <= x <= 25:
                front_cradle[y][x] = True

    # Curved gilded front rails sweeping from side pillars toward the center ball cradle
    for y in range(22, 28):
        for x in range(7, 25):
            yc = 24.0 + 2.4 * (1.0 - ((x - 15.5) / 9.5) ** 2)
            if abs(y - yc) <= 1.25:
                front_cradle[y][x] = True

    for y in range(h):
        for x in range(w):
            if not front_cradle[y][x]:
                continue
            if is_mask_boundary(front_cradle, x, y, w, h):
                put(img, x, y, gold[0])
            else:
                # 3/4 top-left lit golden surfaces on left & right pillars + connecting rail
                if x <= 8:
                    if y <= 18 or x == 6:
                        put(img, x, y, gold[5] if y <= 17 else gold[4])
                    else:
                        put(img, x, y, gold[3])
                elif x >= 23:
                    if y <= 18 and x == 24:
                        put(img, x, y, gold[4])
                    elif x == 24:
                        put(img, x, y, gold[3])
                    else:
                        put(img, x, y, gold[2] if y <= 22 else gold[1])
                else:
                    put(img, x, y, gold[4] if x < 15 else gold[2])

    # 6. Large glossy red lawn ball nestled at the front center (x=10..21, y=18..28)
    bcx, bcy, br = 15.5, 23.0, 5.35
    ball_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if math.hypot(x - bcx, y - bcy) <= br:
                ball_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not ball_mask[y][x]:
                continue
            if is_mask_boundary(ball_mask, x, y, w, h):
                put(img, x, y, red[0])
            else:
                # Top-left spherical light source at (bcx - 1.9, bcy - 2.0)
                dl = math.hypot(x - (bcx - 1.9), y - (bcy - 2.0)) / br
                if dl <= 0.30:
                    put(img, x, y, red[5])
                elif dl <= 0.62:
                    put(img, x, y, red[4])
                elif dl <= 0.95:
                    put(img, x, y, red[3])
                elif dl <= 1.25:
                    put(img, x, y, red[2])
                else:
                    put(img, x, y, red[1])

    # 7. Front low gilded cradling clasp embracing the bottom-front of the red ball
    clasp_coords = [
        (9, 26, gold[0]), (10, 26, gold[4]), (11, 26, gold[0]),
        (9, 27, gold[0]), (10, 27, gold[4]), (11, 27, gold[5]), (12, 27, gold[0]),
        (10, 28, gold[0]), (11, 28, gold[3]), (12, 28, gold[4]), (13, 28, gold[4]),
        (14, 28, gold[0]), (17, 28, gold[0]),
        (18, 28, gold[3]), (19, 28, gold[2]), (20, 28, gold[2]), (21, 28, gold[0]),
        (19, 27, gold[0]), (20, 27, gold[3]), (21, 27, gold[2]), (22, 27, gold[0]),
        (20, 26, gold[0]), (21, 26, gold[2]), (22, 26, gold[0]),
        (11, 29, gold[0]), (12, 29, gold[0]), (13, 29, gold[3]),
        (14, 29, gold[3]), (15, 29, gold[3]), (16, 29, gold[2]),
        (17, 29, gold[2]), (18, 29, gold[2]), (19, 29, gold[0]), (20, 29, gold[0]),
        (13, 30, gold[0]), (14, 30, gold[0]), (15, 30, gold[0]),
        (16, 30, gold[0]), (17, 30, gold[0]), (18, 30, gold[0]),
    ]
    for cx_p, cy_p, col in clasp_coords:
        put(img, cx_p, cy_p, col)

    return img


def build_plume_linen_basket():
    """fa-court-plume-linen-basket: 32x32 px.
    Tall oval wicker linen hamper with a blue lid cut like a broad curling
    feather, and a stack of folded cream towels lifting one edge above the front rim.
    """
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    wicker = PAL["cedar"]
    towel = PAL["cream"]
    blue = PAL["blue"]

    # 1. Soft opaque contact shadow under the oval wicker base
    draw_contact_shadow(img, 15.5, 29.0, 9.6, 1.75)

    # 2. Tall oval wicker hamper body (tapered oval cylinder y=9..29, x=5..26)
    top_y, bot_y = 11.8, 26.2
    rx_top, ry_top = 10.2, 3.6
    rx_bot, ry_bot = 8.7, 2.55

    body_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            # Top ellipse, bottom ellipse, and tapered vertical body between them
            dt = math.hypot((x - 15.5) / rx_top, (y - top_y) / ry_top)
            db = math.hypot((x - 15.5) / rx_bot, (y - bot_y) / ry_bot)
            if dt <= 1.0 or db <= 1.0:
                body_mask[y][x] = True
            elif top_y <= y <= bot_y:
                frac = (y - top_y) / (bot_y - top_y)
                rx_y = rx_top + frac * (rx_bot - rx_top)
                if abs(x - 15.5) <= rx_y:
                    body_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not body_mask[y][x]:
                continue
            if is_mask_boundary(body_mask, x, y, w, h):
                put(img, x, y, wicker[0])
                continue

            # Dark interior hollow near the top opening
            dt_inner = math.hypot((x - 15.5) / (rx_top - 1.2), (y - top_y) / (ry_top - 0.8))
            if dt_inner <= 1.0 and y <= 14:
                put(img, x, y, wicker[1] if x < 15 else wicker[0])
                continue

            frac = max(0.0, min(1.0, (y - top_y) / (bot_y - top_y)))
            rx_y = rx_top + frac * (rx_bot - rx_top)
            ry_y = ry_top + frac * (ry_bot - ry_top)
            u = max(-1.0, min(1.0, (x - 15.5) / rx_y))

            # Cylindrical lighting from top-left
            if u < -0.78:
                base = 3
            elif u < -0.18:
                base = 5
            elif u < 0.28:
                base = 4
            elif u < 0.65:
                base = 3
            elif u < 0.86:
                base = 2
            else:
                base = 1

            # Curved scanline coordinate matching 3/4 oval perspective
            y_curve = y - ry_y * math.sqrt(max(0.0, 1.0 - u * u))
            y_bot_front = bot_y + ry_bot * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - 15.5) / rx_bot) ** 2)))

            if y >= y_bot_front - 2.1:
                # Braided wicker base trim band
                if abs(y - (y_bot_front - 2.1)) < 0.55:
                    idx = max(1, base - 1)
                else:
                    idx = min(6, base + 1) if (x + y) % 2 == 0 else max(1, base - 1)
            else:
                # Staggered woven wicker reed pattern
                yi = int(round(y_curve))
                row = yi // 2
                cell = (x + (row % 2) * 2) % 4
                if cell == 0:
                    idx = max(1, base - 1)
                elif yi % 2 == 0:
                    idx = min(6, base + 1)
                else:
                    idx = base

            put(img, x, y, wicker[idx])

    # Rolled braided front wicker rim along the front arc of the hamper opening
    rim_mask = [[False] * w for _ in range(h)]
    for y in range(11, 18):
        for x in range(4, 28):
            u = (x - 15.5) / 10.6
            if abs(u) <= 1.0:
                y_arc = 11.9 + 3.7 * math.sqrt(max(0.0, 1.0 - u * u))
                if y_arc - 1.1 <= y <= y_arc + 1.25:
                    rim_mask[y][x] = True

    for y in range(11, 18):
        for x in range(4, 28):
            if not rim_mask[y][x]:
                continue
            if is_mask_boundary(rim_mask, x, y, w, h):
                put(img, x, y, wicker[0])
            else:
                u = (x - 15.5) / 10.6
                if u < -0.2:
                    b = 5
                elif u < 0.35:
                    b = 4
                else:
                    b = 2
                idx = min(6, b + 1) if (x + y) % 2 == 0 else b
                put(img, x, y, wicker[idx])

    # 3. Stack of 3 folded cream towels wedged on front-right rim (x=10..26, y=8..16)
    # Leaves front-left wicker rim (x=5..10) uncovered so the lifted lid edge reads clearly
    towel_layers = [
        # (x_left, x_right, y_center_base, fold_left)
        (11, 25, 13.7, True),   # Bottom folded towel resting over front-right wicker rim
        (11, 25, 11.7, False),  # Middle folded towel
        (12, 24, 9.8, True),    # Top folded towel directly propping up the blue feather lid
    ]

    for xl, xr, yc_base, fold_left in towel_layers:
        t_mask = [[False] * w for _ in range(h)]
        for y in range(6, 18):
            for x in range(xl, xr + 1):
                # Gentle 3/4 oval curve following the front-right basket contour
                u = (x - 15.5) / 10.5
                y_mid = yc_base + 1.35 * math.sqrt(max(0.0, 1.0 - min(1.0, u * u))) - 1.0
                if y_mid - 1.25 <= y <= y_mid + 1.35:
                    t_mask[y][x] = True

        for y in range(6, 18):
            for x in range(xl, xr + 1):
                if not t_mask[y][x]:
                    continue
                if is_mask_boundary(t_mask, x, y, w, h):
                    put(img, x, y, towel[0])
                else:
                    u = (x - 15.5) / 10.5
                    y_mid = yc_base + 1.35 * math.sqrt(max(0.0, 1.0 - min(1.0, u * u))) - 1.0
                    is_upper = y <= y_mid + 0.15
                    if x <= 15:
                        col = towel[6] if is_upper else towel[5]
                    elif x <= 20:
                        col = towel[5] if is_upper else towel[4]
                    elif x <= 23:
                        col = towel[4] if is_upper else towel[3]
                    else:
                        col = towel[3] if is_upper else towel[2]
                    put(img, x, y, col)

        # Inner U-fold crease pixel to accentuate folded towel loop
        if fold_left:
            put(img, xl + 2, int(round(yc_base)) + 1, towel[2])
            put(img, xl + 3, int(round(yc_base)) + 1, towel[1])
        else:
            put(img, xr - 2, int(round(yc_base)), towel[2])
            put(img, xr - 3, int(round(yc_base)), towel[1])

    # 4. Blue lid cut like a broad curling feather, tilted up over the towel stack
    lid_mask = [[False] * w for _ in range(h)]

    def spine_y(xf):
        # Sweeps from left quill stem (x=2, y=10.2) up across the tilted hamper top
        # to the broad curling plume apex on the right (x=24..27)
        if xf <= 23.0:
            t = (xf - 3.0) / 20.0
            return 10.0 - 6.3 * math.sin(max(0.0, min(1.0, t)) * (math.pi * 0.52))
        else:
            return 3.7 + 0.22 * ((xf - 23.0) ** 2)

    for y in range(h):
        for x in range(w):
            # Short quill stem projecting on the left (x=2..5, y=9..11)
            if 2 <= x <= 5:
                ys = spine_y(x)
                if abs(y - ys) <= (0.85 if x <= 3 else 1.35):
                    lid_mask[y][x] = True

            # Broad oval feather vanes spanning x=4..25
            if 4 <= x <= 25:
                u = (x - 14.8) / 11.2
                if abs(u) <= 1.0:
                    ys = spine_y(x)
                    half_vane = 4.4 * math.sqrt(max(0.0, 1.0 - u * u)) + 0.6
                    y_top = ys - half_vane * 0.92
                    y_bot = ys + half_vane * 1.08
                    if y_top <= y <= y_bot:
                        lid_mask[y][x] = True

            # Broad inward-curling plume tip on the right (x=21..29, y=2..10)
            dc_outer = math.hypot((x - 24.5) / 4.8, (y - 5.6) / 3.9)
            if dc_outer <= 1.0 and x >= 21:
                lid_mask[y][x] = True

    # Carve distinct feather V-notches and the inward curl cleft so the plume silhouette pops
    notches = [
        # Upper vane feather notches
        (11, 1), (11, 2), (11, 3),
        (18, 1), (18, 2),
        # Lower lifted vane feather notches
        (9, 12), (10, 11), (10, 12),
        (17, 9), (17, 10),
        # Under-curl cleft inside the broad curling right plume tip
        (23, 8), (24, 8), (24, 7), (23, 9), (24, 9), (25, 9), (22, 9),
    ]
    for nx_p, ny_p in notches:
        if 0 <= nx_p < w and 0 <= ny_p < h:
            lid_mask[ny_p][nx_p] = False

    # Emphasize curled plume hook tip on front-right (x=25..28, y=7..9)
    curl_hook = [(26, 7), (27, 7), (28, 7), (25, 8), (26, 8), (27, 8)]
    for hx_p, hy_p in curl_hook:
        lid_mask[hy_p][hx_p] = True

    for y in range(h):
        for x in range(w):
            if not lid_mask[y][x]:
                continue
            if is_mask_boundary(lid_mask, x, y, w, h):
                put(img, x, y, blue[0])
                continue

            # 1px solid lid edge thickness along the lifted front rim
            if y + 1 < h and not lid_mask[y + 1][x] and y >= 7 and x >= 5:
                put(img, x, y, blue[1])
                continue

            ys = spine_y(x)
            # Central feather quill ridge (rachis) curving into the plume tip
            on_spine = (
                (3 <= x <= 25 and abs(y - ys) <= 0.55)
                or (x == 26 and y in (5, 6))
                or (x == 26 and y == 7)
            )
            under_spine = 4 <= x <= 25 and 0.55 < (y - ys) <= 1.45

            if on_spine:
                put(img, x, y, blue[5])
            elif under_spine:
                put(img, x, y, blue[2])
            elif y < ys:
                # Upper top-left lit feather vane with diagonal barb texture
                barb = (x - y) % 3
                if x <= 16:
                    put(img, x, y, blue[5] if (barb == 0 and y <= 4) else (blue[4] if barb != 2 else blue[3]))
                elif x <= 23:
                    put(img, x, y, blue[4] if barb != 2 else blue[3])
                else:
                    put(img, x, y, blue[4] if y <= 4 else blue[3])
            else:
                # Lower tilted feather vane & inward-curling tip
                barb = (x + y) % 3
                if x <= 14:
                    put(img, x, y, blue[4] if barb == 0 else blue[3])
                elif x <= 23:
                    put(img, x, y, blue[3] if barb != 2 else blue[2])
                else:
                    put(img, x, y, blue[2] if y >= 7 else blue[3])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-pastry-sunburst", (32, 16), build_pastry_sunburst()),
        ("fa-court-crown-mallet-rack", (32, 32), build_crown_mallet_rack()),
        ("fa-court-plume-linen-basket", (32, 32), build_plume_linen_basket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()