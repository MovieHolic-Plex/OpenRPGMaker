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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def fill_rect(img, x0, y0, x1, y1, col):
    if x0 > x1:
        x0, x1 = x1, x0
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, col)


def draw_line(img, x0, y0, x1, y1, col):
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_ellipse(img, cx, cy, rx, ry, col):
    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / max(rx, 0.001)
            ny = (y - cy) / max(ry, 0.001)
            if nx * nx + ny * ny <= 1.0:
                put(img, x, y, col)


def build_sledgehead_layer(w, h, ax, ay, bx, by, hole_cx, hole_cy):
    kaw = PAL["kawara"]
    til = PAL["tile"]
    stl = PAL["steel"]
    ink = PAL["ink"]

    dx = bx - ax
    dy = by - ay
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux
    if ny < 0:
        nx, ny = -nx, -ny

    def half_width(s):
        a = abs(s)
        if a > 1.02:
            return -1.0
        if a <= 0.48:
            return 2.25
        if a <= 0.86:
            t = (a - 0.48) / 0.38
            return 2.25 + 0.45 * t
        t = (a - 0.86) / 0.16
        return 2.70 * (1.0 - t) + 1.45 * t

    top_meta = {}
    for y in range(h):
        for x in range(w):
            rx = x - ax
            ry = y - ay
            proj = rx * ux + ry * uy
            t = proj / length
            s = 2.0 * t - 1.0
            perp = rx * nx + ry * ny
            hw = half_width(s)
            if hw > 0 and abs(perp) <= hw:
                top_meta[(x, y)] = (s, perp, hw)

    extrude_h = 3
    front_meta = {}
    for y in range(h):
        for x in range(w):
            if (x, y) in top_meta:
                continue
            for dh in range(1, extrude_h + 1):
                if (x, y - dh) in top_meta:
                    s, perp, hw = top_meta[(x, y - dh)]
                    front_meta[(x, y)] = (s, perp, hw, dh)
                    break

    body = set(top_meta.keys()) | set(front_meta.keys())
    pixels = {}

    for (x, y) in body:
        is_outline = False
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + ox, y + oy) not in body:
                is_outline = True
                break
        if is_outline:
            pixels[(x, y)] = kaw[0]
            continue

        if (x, y) in top_meta:
            s, perp, hw = top_meta[(x, y)]
            is_front_crease = (x, y + 1) in front_meta
            is_end_zone = abs(s) >= 0.72
            near_back = perp < -0.55
            near_left_end = (s < -0.72 and ux > 0) or (s < -0.72)

            if is_end_zone:
                if abs(s) >= 0.84 or is_front_crease or abs(perp) >= hw - 1.05:
                    if perp <= 0.35 or s < 0:
                        pixels[(x, y)] = kaw[7] if (perp < 0.0 and s < 0.85) else kaw[6]
                    else:
                        pixels[(x, y)] = kaw[6]
                else:
                    pixels[(x, y)] = kaw[5]
            else:
                if is_front_crease:
                    pixels[(x, y)] = kaw[5] if s < 0.25 else kaw[4]
                elif near_back:
                    pixels[(x, y)] = kaw[5] if s < 0.3 else til[4]
                else:
                    if (x + y) % 5 == 0:
                        pixels[(x, y)] = til[4]
                    else:
                        pixels[(x, y)] = kaw[4]
            if near_left_end and perp < 0.2 and abs(s) >= 0.80:
                pixels[(x, y)] = stl[6]
        else:
            s, perp, hw, dh = front_meta[(x, y)]
            if abs(s) >= 0.78:
                is_end_bevel = (dh == 1) or (abs(perp) >= hw - 1.05 and perp < 0.3)
                if is_end_bevel:
                    pixels[(x, y)] = kaw[6] if s < 0 else kaw[5]
                else:
                    if s < 0:
                        pixels[(x, y)] = kaw[3] if dh <= 2 else kaw[2]
                    else:
                        pixels[(x, y)] = kaw[2] if dh <= 2 else kaw[1]
            else:
                if dh == 1:
                    pixels[(x, y)] = kaw[3] if s < 0.1 else kaw[2]
                elif dh == 2:
                    pixels[(x, y)] = kaw[2] if s < -0.1 else kaw[1]
                else:
                    pixels[(x, y)] = kaw[1]

    # Stamp crisp 3x2 square handle hole in the blue-gray top plane
    for hx in range(hole_cx - 1, hole_cx + 2):
        for hy in range(hole_cy, hole_cy + 2):
            if (hx, hy) in top_meta:
                if hy == hole_cy and hx == hole_cx + 1:
                    pixels[(hx, hy)] = kaw[1]
                elif hx == hole_cx and hy == hole_cy + 1:
                    pixels[(hx, hy)] = ink[0]
                else:
                    pixels[(hx, hy)] = kaw[0]

    # Rim bevel catchlights around the square handle hole
    for rx, ry, col in (
        (hole_cx - 1, hole_cy - 1, kaw[3]),
        (hole_cx, hole_cy - 1, kaw[3]),
        (hole_cx, hole_cy + 2, kaw[6]),
        (hole_cx + 1, hole_cy + 2, kaw[6]),
        (hole_cx + 2, hole_cy + 1, kaw[5]),
    ):
        if (rx, ry) in top_meta and pixels.get((rx, ry)) != kaw[0]:
            pixels[(rx, ry)] = col

    return pixels, top_meta, front_meta


def make_crossed_sledgeheads():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ink = PAL["ink"]
    asp = PAL["asphalt"]
    kaw = PAL["kawara"]

    # Lower sledgehead (bottom-left to top-right) and crossing upper sledgehead (top-left to bottom-right)
    p1, top1, _ = build_sledgehead_layer(w, h, 2.8, 8.8, 22.8, 2.3, 10, 6)
    p2, top2, _ = build_sledgehead_layer(w, h, 12.6, 2.3, 28.8, 9.0, 21, 5)

    # Soft grounded contact shadow underneath both resting heads
    all_ground = set(p1.keys()) | {(x, y) for (x, y) in p2.keys() if x >= 20 or y >= 9}
    for (x, y) in all_ground:
        for sx, sy, scol in (
            (x, y + 1, ink[0]),
            (x + 1, y + 1, asp[0]),
            (x - 1, y + 1, asp[0]),
        ):
            if 0 <= sx < w and 0 <= sy < h - 1:
                cur = img.getpixel((sx, sy))
                if cur[3] == 0:
                    put(img, sx, sy, scol)
                elif scol == ink[0]:
                    put(img, sx, sy, ink[0])

    # Composite lower sledgehead
    for (x, y), col in p1.items():
        put(img, x, y, col)

    # Cast shadow from upper sledgehead across lower sledgehead
    for (x, y) in p2:
        for dx, dy in ((-1, 1), (0, 1), (1, 1), (0, 2)):
            tx, ty = x + dx, y + dy
            if (tx, ty) in p1 and (tx, ty) not in p2:
                cur = img.getpixel((tx, ty))
                if cur != kaw[0]:
                    put(img, tx, ty, kaw[1] if (tx, ty) in top1 else kaw[0])

    # Composite upper sledgehead
    for (x, y), col in p2.items():
        put(img, x, y, col)

    return img


def make_copper_helmet_plumestand():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ink = PAL["ink"]
    asp = PAL["asphalt"]
    stl = PAL["steel"]
    kur = PAL["kuro"]
    aka = PAL["aka"]
    org = PAL["orange"]
    yel = PAL["yellow"]

    # 1. Soft contact shadow under central rear base and two splayed front feet
    fill_ellipse(img, 15.5, 41.2, 6.2, 1.8, asp[0])
    fill_ellipse(img, 15.5, 41.0, 4.5, 1.2, ink[0])
    fill_ellipse(img, 6.8, 44.5, 4.6, 1.7, asp[0])
    fill_ellipse(img, 6.8, 44.3, 3.3, 1.1, ink[0])
    fill_ellipse(img, 24.2, 44.5, 4.6, 1.7, asp[0])
    fill_ellipse(img, 24.2, 44.3, 3.3, 1.1, ink[0])

    # 2. Forged iron under-yoke and two splayed iron feet in front
    # Central iron yoke & subtle rear heel
    fill_rect(img, 11, 35, 20, 39, stl[0])
    fill_rect(img, 12, 36, 19, 38, stl[2])
    hline(img, 13, 18, 36, stl[3])
    fill_rect(img, 14, 39, 17, 40, stl[0])
    hline(img, 15, 16, 39, stl[1])
    put(img, 15, 37, stl[5])
    put(img, 16, 37, stl[3])

    # Build left and right splayed front iron feet
    foot_top = set()
    foot_front = set()
    for step in range(28):
        t = step / 27.0
        # Left foot sweeps from (12.5, 36.2) out-left to (5.2, 42.0)
        lx = 12.5 * (1.0 - t) + 5.2 * t
        ly = 36.2 * (1.0 - t) + 42.0 * t
        rx_pad = 1.4 + 1.5 * (t * t)
        ry_pad = 1.1 + 0.8 * (t * t)
        for y in range(35, 45):
            for x in range(2, 30):
                if ((x - lx) / rx_pad) ** 2 + ((y - ly) / ry_pad) ** 2 <= 1.0:
                    foot_top.add((x, y))
                    foot_top.add((31 - x, y))

    # Upturned scroll toes at front outer tips
    for tx, ty in ((4, 41), (5, 41), (4, 42)):
        foot_top.add((tx, ty))
        foot_top.add((31 - tx, ty))

    for (x, y) in list(foot_top):
        for dh in (1, 2):
            if (x, y + dh) not in foot_top and y + dh <= 45:
                foot_front.add((x, y + dh))

    foot_all = foot_top | foot_front
    for (x, y) in foot_all:
        is_out = any((x + ox, y + oy) not in foot_all for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_out:
            put(img, x, y, stl[0])
        elif (x, y) in foot_top:
            if x < 16:
                put(img, x, y, stl[5] if (x + y) % 3 != 0 else stl[4])
            else:
                put(img, x, y, stl[4] if (x + y) % 3 == 0 else stl[3])
        else:
            put(img, x, y, stl[2] if x < 16 else stl[1])

    # Toe scroll specular glints
    put(img, 4, 41, stl[6])
    put(img, 5, 41, stl[5])
    put(img, 27, 41, stl[5])

    # 3. Black leather seat (3/4 top padded saddle deck + studded front bolster)
    seat_top = set()
    seat_front = set()
    for y in range(22, 33):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.8
            ny = (y - 26.8) / 4.8
            if nx * nx + ny * ny <= 1.0:
                seat_top.add((x, y))

    for (x, y) in list(seat_top):
        for dh in range(1, 6):
            if (x, y + dh) not in seat_top and y + dh <= 36:
                seat_front.add((x, y + dh))

    seat_all = seat_top | seat_front
    for (x, y) in seat_all:
        is_out = any((x + ox, y + oy) not in seat_all for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_out:
            put(img, x, y, kur[0])
        elif (x, y) in seat_top:
            dx = x - 15.5
            dy = y - 26.8
            is_rim = (x, y + 1) in seat_front
            if is_rim:
                put(img, x, y, kur[4] if dx < 3 else kur[3])
            elif dx < -2 and dy < 1.5:
                put(img, x, y, kur[4] if (x + y) % 2 == 0 else kur[3])
            elif dx < 4:
                put(img, x, y, kur[3] if dy > 0 else kur[2])
            else:
                put(img, x, y, kur[2] if dy > 1.0 else kur[1])
        else:
            dx = x - 15.5
            top_edge = (x, y - 1) in seat_top
            if top_edge:
                put(img, x, y, kur[3] if dx < 0 else kur[2])
            elif dx < -2:
                put(img, x, y, kur[2])
            else:
                put(img, x, y, kur[1])

    # Brass upholstery tacks & stitched leather piping along front bolster
    for sx in (7, 10, 14, 17, 21, 24):
        sy = 33 if 10 <= sx <= 21 else 32
        if (sx, sy) in seat_front:
            put(img, sx, sy, yel[3] if sx < 18 else yel[2])
            if (sx, sy + 1) in seat_front:
                put(img, sx, sy + 1, kur[0])

    # Dark recessed seating groove where copper crest anchors into leather cushion
    fill_ellipse(img, 15.5, 25.5, 8.8, 3.0, kur[0])
    fill_ellipse(img, 15.5, 25.2, 8.0, 2.4, kur[1])

    # 4. Broad copper helmet crest rising above the leather seat
    crest_top = set()
    crest_front = set()
    for x in range(3, 29):
        dx = abs(x - 15.5)
        y_back = int(round(6.0 + 0.046 * dx * dx))
        y_crease = int(round(13.0 + 0.040 * dx * dx))
        if dx <= 8.6:
            y_bot = int(round(27.0 - 0.035 * dx * dx))
        else:
            t = (dx - 8.6) / 3.9
            y_bot = int(round(24.4 * (1.0 - t) + 20.2 * t))

        for y in range(y_back, y_crease + 1):
            crest_top.add((x, y))
        for y in range(y_crease + 1, y_bot + 1):
            crest_front.add((x, y))

    crest_all = crest_top | crest_front
    for (x, y) in crest_all:
        is_out = any((x + ox, y + oy) not in crest_all for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        dx = x - 15.5
        adx = abs(dx)
        if is_out:
            # Seated bottom edge against black leather uses dark copper outline
            put(img, x, y, aka[0])
            continue

        if (x, y) in crest_top:
            is_crease = (x, y + 1) in crest_front
            if is_crease:
                if dx < -1:
                    put(img, x, y, aka[7])
                elif dx < 5:
                    put(img, x, y, aka[6])
                else:
                    put(img, x, y, aka[5])
            else:
                if dx < -3:
                    put(img, x, y, aka[6] if (x + y) % 3 != 0 else org[4])
                elif dx < 3:
                    put(img, x, y, aka[5] if y < 11 else org[3])
                elif dx < 8:
                    put(img, x, y, org[3] if y < 12 else aka[4])
                else:
                    put(img, x, y, aka[3])
        else:
            # Front sculpted copper face with vertical hammered flutes and lower riveted collar
            y_bot_local = max(yy for (xx, yy) in crest_all if xx == x)
            in_collar = (adx <= 8.6) and (y >= y_bot_local - 2)
            if in_collar:
                if y == y_bot_local - 2:
                    put(img, x, y, aka[5] if dx < 2 else aka[4])
                else:
                    put(img, x, y, org[2] if dx < 1 else aka[2])
            else:
                flute = int(round(dx)) % 3 == 0
                if dx < -4:
                    put(img, x, y, aka[4] if flute else org[3])
                elif dx < 2:
                    put(img, x, y, aka[3] if flute else aka[4])
                elif dx < 7:
                    put(img, x, y, aka[2] if flute else org[2])
                else:
                    put(img, x, y, aka[1] if flute else aka[2])

    # Copper collar rivets along the base above the leather seat
    for rx in (9, 12, 15, 16, 19, 22):
        if rx in (15, 16):
            continue
    for rx in (9, 12, 15, 18, 21):
        y_b = max(yy for (xx, yy) in crest_all if xx == rx)
        put(img, rx, y_b - 1, aka[6] if rx < 16 else aka[5])

    # Specular sheen along upper-left broad copper wing
    put(img, 7, 10, aka[7])
    put(img, 8, 10, aka[7])
    put(img, 9, 9, aka[7])

    # 5. Stepped brass ridge along the top of the copper crest
    # 4 stepped tiers (symmetric pairs stepping up to central apex x=14..17)
    def brass_tier_bounds(x):
        if 14 <= x <= 17:
            return (2, 4, 8)   # y_out_top, y_top_end, y_front_end
        if 11 <= x <= 13 or 18 <= x <= 20:
            return (4, 6, 10)
        if 8 <= x <= 10 or 21 <= x <= 23:
            return (6, 8, 12)
        if 6 <= x <= 7 or 24 <= x <= 25:
            return (8, 10, 13)
        return None

    brass_top = set()
    brass_front = set()
    for x in range(6, 26):
        b = brass_tier_bounds(x)
        if b is not None:
            y0, yt, yf = b
            for y in range(y0, yt + 1):
                brass_top.add((x, y))
            for y in range(yt + 1, yf + 1):
                brass_front.add((x, y))

    brass_all = brass_top | brass_front
    # Expand 1px side/top/bottom dark brass outline around the stepped ridge
    outline_candidates = set()
    for (x, y) in brass_all:
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (x + ox, y + oy)
            if nb not in brass_all and 0 <= nb[0] < w and 1 <= nb[1] < h:
                outline_candidates.add(nb)

    for (x, y) in outline_candidates:
        put(img, x, y, yel[0])

    for (x, y) in brass_all:
        b = brass_tier_bounds(x)
        y0, yt, yf = b
        dx = x - 15.5
        if (x, y) in brass_top:
            if y == yt:
                put(img, x, y, yel[5] if dx < 2 else yel[4])
            else:
                put(img, x, y, yel[4] if dx < 3 else yel[3])
        else:
            # Step vertical riser highlights & shading
            is_step_left_edge = x in (6, 8, 11, 14)
            is_step_right_edge = x in (17, 20, 23, 25)
            if y == yf:
                put(img, x, y, yel[1])
            elif is_step_left_edge and dx < 0:
                put(img, x, y, yel[4])
            elif is_step_right_edge and dx > 0:
                put(img, x, y, yel[1])
            else:
                put(img, x, y, yel[3] if dx < 1 else yel[2])

    # Crisp internal step drop risers where higher tiers step down to lower tiers
    for sx, y_hi, y_lo, col in (
        (13, 5, 6, yel[1]),
        (10, 7, 8, yel[1]),
        (7, 9, 10, yel[1]),
        (18, 5, 8, yel[0]),
        (21, 7, 10, yel[0]),
        (24, 9, 12, yel[0]),
    ):
        vline(img, sx, y_hi, y_lo, col)

    # Top-left brass apex gleam
    put(img, 14, 3, yel[5])
    put(img, 15, 3, yel[5])

    return img


def make_smiths_cantilever_toolbox():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ink = PAL["ink"]
    asp = PAL["asphalt"]
    brk = PAL["brick"]
    red = PAL["red"]
    kur = PAL["kuro"]
    stl = PAL["steel"]

    # 1. Grounded contact shadow strictly under the lower toolbox base
    fill_rect(img, 9, 28, 38, 30, asp[0])
    hline(img, 10, 37, 29, ink[0])
    hline(img, 11, 36, 30, ink[0])
    put(img, 8, 29, asp[0])
    put(img, 39, 29, asp[0])

    # 2. Main lower brick-red chest: open top rim + DEEP BLACK CENTER + riveted front panel
    # Outer silhouette box of main lower chest (x=10..37, y=9..28)
    fill_rect(img, 10, 9, 37, 28, brk[0])

    # Rear top rim of chest (visible between the two swung-out wing trays)
    hline(img, 11, 25, 10, brk[5])
    hline(img, 26, 36, 10, brk[4])
    vline(img, 11, 10, 17, brk[5])
    vline(img, 36, 10, 17, brk[3])

    # Deep black center (cavernous exposed interior x=12..35, y=11..17)
    fill_rect(img, 12, 11, 35, 17, ink[0])
    fill_rect(img, 13, 12, 34, 17, kur[0])
    # Subtle rear wall top shadow transition descending into pure black pit
    hline(img, 12, 35, 11, brk[1])
    hline(img, 13, 34, 12, kur[1])
    vline(img, 12, 11, 17, brk[1])
    vline(img, 35, 11, 17, kur[0])
    # Pure deepest black core across center pit
    fill_rect(img, 13, 13, 34, 17, kur[0])
    fill_rect(img, 15, 14, 32, 17, ink[0])

    # Riveted front panel (x=10..37, y=18..28)
    # Top front lip bevel at y=18
    hline(img, 11, 24, 18, brk[6])
    hline(img, 25, 36, 18, brk[5])

    # Main brick-red front face shading (top-left lit)
    for y in range(19, 28):
        for x in range(11, 37):
            if x < 19 and y < 23:
                col = brk[4]
            elif x < 29 and y < 26:
                col = brk[3]
            elif x < 33 and y < 27:
                col = red[2] if (x + y) % 4 == 0 else brk[2]
            else:
                col = brk[2] if y < 27 else brk[1]
            put(img, x, y, col)

    # Stamped recessed inner front panel (x=14..33, y=21..25)
    hline(img, 14, 33, 21, brk[1])
    vline(img, 14, 21, 25, brk[1])
    hline(img, 15, 33, 25, brk[4])
    vline(img, 33, 22, 25, brk[4])
    for y in range(22, 25):
        for x in range(15, 33):
            put(img, x, y, brk[3] if x < 24 else brk[2])

    # Central forged steel latch/hasp plate on front panel
    fill_rect(img, 22, 18, 25, 22, stl[0])
    fill_rect(img, 23, 18, 24, 21, stl[4])
    put(img, 23, 18, stl[6])
    put(img, 23, 20, stl[2])

    # Steel rivets across the front panel perimeter
    front_rivets = [
        (12, 20), (17, 20), (20, 20), (27, 20), (30, 20), (35, 20),
        (12, 23), (35, 23),
        (12, 26), (17, 26), (22, 26), (25, 26), (30, 26), (35, 26),
    ]
    for rx, ry in front_rivets:
        put(img, rx, ry, stl[5] if rx < 28 else stl[4])
        put(img, rx, ry + 1, brk[1])

    # 3. Two shallow trays swung out like wings (Left: x=2..15, Right: x=32..45, y=4..14)
    def draw_wing_tray(x0, x1, is_left):
        # Drop shadow cast by overhanging inner corner onto chest rim
        if is_left:
            fill_rect(img, 10, 15, 15, 15, kur[0])
        else:
            fill_rect(img, 32, 15, 37, 15, kur[0])

        # Tray outer box (top plane y=4..9, shallow front wall y=10..14)
        fill_rect(img, x0, 4, x1, 14, brk[0])

        # Top rim bevels of shallow tray (y=4..9)
        top_lit = brk[6] if is_left else brk[5]
        side_lit = brk[5] if is_left else brk[4]
        hline(img, x0 + 1, x1 - 1, 5, top_lit)
        hline(img, x0 + 1, x1 - 1, 9, top_lit)
        vline(img, x0 + 1, 5, 9, top_lit if is_left else side_lit)
        vline(img, x1 - 1, 5, 9, side_lit if is_left else brk[3])

        # Shallow tray interior (y=6..8) showing painted dark brick-red floor & divider
        for ty in range(6, 9):
            for tx in range(x0 + 2, x1 - 1):
                if ty == 6:
                    put(img, tx, ty, brk[1])
                else:
                    put(img, tx, ty, brk[2] if (tx < (x0 + x1) // 2 or is_left) else brk[1])

        # Center compartment divider inside shallow tray
        mid_x = (x0 + x1) // 2
        vline(img, mid_x, 6, 8, brk[4] if is_left else brk[3])
        put(img, mid_x + 1, 7, brk[1])

        # Shallow front wall of tray (y=10..13, 4px interior height)
        for ty in range(10, 14):
            for tx in range(x0 + 1, x1):
                if is_left:
                    col = brk[4] if (ty < 12 and tx < x1 - 3) else (brk[3] if ty < 13 else brk[2])
                else:
                    col = brk[3] if (ty < 12 and tx < x1 - 4) else (brk[2] if ty < 13 else brk[1])
                put(img, tx, ty, col)

        # Corner rivets on shallow tray front face
        for rtx in (x0 + 2, x1 - 2):
            put(img, rtx, 11, stl[5] if is_left else stl[4])
            put(img, rtx, 12, brk[1])

        # Upturned outer wing-lip lid flange at outer edge (wingtip silhouette)
        if is_left:
            fill_rect(img, 1, 3, 2, 12, brk[0])
            vline(img, 1, 4, 11, brk[5])
            put(img, 1, 3, brk[0])
            put(img, 2, 3, brk[6])
            vline(img, 2, 4, 10, brk[4])
        else:
            fill_rect(img, 45, 3, 46, 12, brk[0])
            vline(img, 46, 4, 11, brk[3])
            put(img, 46, 3, brk[0])
            put(img, 45, 3, brk[5])
            vline(img, 45, 4, 10, brk[4])

        # Parted steel grab-handle bar along inner rim of each swung-out wing
        hx = x1 - 1 if is_left else x0 + 1
        vline(img, hx, 4, 9, stl[0])
        vline(img, hx, 5, 8, stl[5] if is_left else stl[4])
        put(img, hx, 5, stl[6] if is_left else stl[5])

    draw_wing_tray(2, 15, True)
    draw_wing_tray(32, 45, False)

    # 4. Diagonal steel cantilever linkage struts connecting lower chest to swung-out wings
    def draw_strut(x0, y0, x1, y1, bright_col, mid_col):
        draw_line(img, x0, y0 + 1, x1, y1 + 1, stl[0])
        draw_line(img, x0, y0 - 1, x1, y1 - 1, stl[0])
        draw_line(img, x0, y0, x1, y1, mid_col)
        # Highlight upper half of bar
        mx, my = (x0 + x1) // 2, (y0 + y1) // 2
        draw_line(img, x1, y1, mx, my, bright_col)
        # Pivot rivets at both ends
        put(img, x0, y0, stl[6])
        put(img, x1, y1, stl[6])

    # Left wing pair of parallel cantilever struts
    draw_strut(11, 21, 5, 14, stl[5], stl[4])
    draw_strut(15, 20, 10, 14, stl[5], stl[3])

    # Right wing pair of parallel cantilever struts
    draw_strut(36, 21, 42, 14, stl[4], stl[3])
    draw_strut(32, 20, 37, 14, stl[4], stl[2])

    return img


def validate_sprite(name, img, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected mode RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{name}: expected size {(expected_w, expected_h)}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: off-palette color {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-crossed-sledgeheads", (32, 16), make_crossed_sledgeheads()),
        ("fa-copper-helmet-plumestand", (32, 48), make_copper_helmet_plumestand()),
        ("fa-smiths-cantilever-toolbox", (48, 32), make_smiths_cantilever_toolbox()),
    ]

    for sprite_id, (ew, eh), img in sprites:
        validate_sprite(sprite_id, img, ew, eh)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()