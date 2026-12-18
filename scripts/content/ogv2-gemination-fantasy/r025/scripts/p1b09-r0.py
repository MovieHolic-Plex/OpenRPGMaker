import math
import os
import pathlib
import random
import sys
from PIL import Image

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
ALLOWED_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    w, h = img.size
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        dy = (y - cy) / ry
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), col)


def stamp_gold_pattern(img, ox, oy, rows, gold_ramp):
    pts = set()
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                pts.add((ox + dx, oy + dy))

    min_x = min(p[0] for p in pts)
    max_x = max(p[0] for p in pts)
    min_y = min(p[1] for p in pts)
    max_y = max(p[1] for p in pts)
    span = max(1.0, float((max_x - min_x) + (max_y - min_y)))

    for x, y in pts:
        # Check bottom/right edge for embossed dark gold bevel
        is_br_edge = ((x + 1, y) not in pts and (x, y + 1) not in pts) or (
            (x, y + 1) not in pts and (x - 1, y) in pts
        )
        is_tl_edge = (x - 1, y) not in pts and (x, y - 1) not in pts
        norm = ((x - min_x) + (y - min_y)) / span

        if is_tl_edge and norm < 0.45:
            col = gold_ramp[5]
        elif is_br_edge and norm > 0.48:
            col = gold_ramp[1]
        elif norm < 0.28:
            col = gold_ramp[5]
        elif norm < 0.58:
            col = gold_ramp[4]
        elif norm < 0.80:
            col = gold_ramp[3]
        else:
            col = gold_ramp[2]
        put_px(img, x, y, col)


def draw_velvet_card_fan():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cream = PAL["cream"]
    gold = PAL["yellow"]
    plum = PAL["pink"]
    deep_plum = PAL["rooftile"][1]
    sh_outer = PAL["pavement"][0]
    sh_inner = PAL["asphalt"][0]

    # 1. Soft opaque contact shadow under the floor stand
    fill_ellipse(img, 24.0, 28.8, 15.2, 2.1, sh_outer)
    fill_ellipse(img, 24.0, 28.7, 12.2, 1.4, sh_inner)

    # 2. Plum velvet floor stand (3/4 view bolster pedestal: top plane + front bolster)
    cx, cy_top = 24.0, 22.0
    rx_s, ry_s = 13.6, 3.2
    front_h = 5

    stand_top = set()
    stand_front = set()
    y_bot_top = {}

    for x in range(10, 39):
        dx = (x - cx) / rx_s
        if abs(dx) <= 1.0:
            half_y = ry_s * math.sqrt(max(0.0, 1.0 - dx * dx))
            yt = int(round(cy_top - half_y))
            yb = int(round(cy_top + half_y))
            y_bot_top[x] = yb
            for y in range(yt, yb + 1):
                stand_top.add((x, y))
            for y in range(yb + 1, yb + front_h + 1):
                stand_front.add((x, y))

    stand_all = stand_top | stand_front

    # Fill top plane of velvet stand (~40% of stand height)
    for x, y in stand_top:
        if x < 18 and y <= 21:
            col = plum[3]
        elif x < 26 and y <= 22:
            col = plum[2]
        elif x < 32:
            col = plum[1]
        else:
            col = deep_plum
        put_px(img, x, y, col)

    # Velvet plush sheen on top-left
    for px, py in [(14, 20), (15, 20), (16, 20), (15, 21), (17, 21)]:
        if (px, py) in stand_top:
            put_px(img, px, py, plum[4])

    # Recessed dark velvet slot on top plane
    for x in range(14, 35):
        put_px(img, x, 21, plum[0])
        put_px(img, x, 22, plum[0])

    # Fill front bolster face of velvet stand with plush pleats
    for x, y in stand_front:
        yb = y_bot_top[x]
        dy = y - yb
        is_tuft = x in (18, 24, 30)
        if dy == 1:
            col = plum[3] if x < 23 else plum[2]
            if is_tuft:
                col = plum[1]
        elif dy <= 3:
            if is_tuft:
                col = deep_plum if x >= 24 else plum[1]
            elif x < 17:
                col = plum[2]
            elif x < 26:
                col = plum[2] if dy == 2 else plum[1]
            elif x < 33:
                col = plum[1]
            else:
                col = deep_plum
        else:
            col = deep_plum if x < 28 else plum[0]
        put_px(img, x, y, col)

    # Outline stand perimeter with darkest shade of plum ramp
    for x, y in stand_all:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in stand_all:
                put_px(img, x, y, plum[0])
                break

    # Ornate gold clasps/feet on the front face of the stand
    for fx in (14, 24, 34):
        fy = y_bot_top[fx] + front_h - 1
        put_px(img, fx - 1, fy, gold[0])
        put_px(img, fx + 1, fy, gold[0])
        put_px(img, fx, fy + 1, gold[0])
        put_px(img, fx - 1, fy - 1, gold[3])
        put_px(img, fx, fy - 1, gold[4] if fx <= 24 else gold[3])
        put_px(img, fx, fy, gold[2])
        put_px(img, fx + 1, fy - 1, gold[1])

    # 3. Left & Right angled ivory fortune cards (clean 1:3 / 3:1 pixel-art slopes)
    left_face = set()
    left_bevel = set()
    for y in range(1, 23):
        for x in range(2, 23):
            y_top = 6.0 - (x - 3) / 3.0
            x_left = 3.0 + (y - 6) / 3.0
            x_right = 15.0 + (y - 2) / 3.0
            yt_i = int(round(y_top))
            xl_i = int(round(x_left))
            xr_i = int(round(x_right))
            if xl_i <= x <= xr_i:
                if y == yt_i - 1:
                    left_bevel.add((x, y))
                elif y >= yt_i:
                    left_face.add((x, y))

    def render_angled_card(face_set, bevel_set, mirror=False):
        def tx(px):
            return (48 - px) if mirror else px

        body = { (tx(x), y) for x, y in (face_set | bevel_set) }
        f_pts = { (tx(x), y) for x, y in face_set }
        b_pts = { (tx(x), y) for x, y in bevel_set }

        # Ivory face shading (top-left lit)
        for x, y in f_pts:
            if not mirror:
                if x >= 15:
                    col = cream[3]
                elif x + y < 19:
                    col = cream[5]
                elif x + y < 29:
                    col = cream[4]
                else:
                    col = cream[3]
            else:
                if x <= 33:
                    col = cream[2]
                elif x + y < 48:
                    col = cream[5]
                elif x + y < 57:
                    col = cream[4]
                else:
                    col = cream[3]
            put_px(img, x, y, col)

        # 3/4 top edge thickness bevel
        for x, y in b_pts:
            put_px(img, x, y, cream[6] if not mirror or x < 41 else cream[5])

        # Material-matched card outline (except bottom buried in slot)
        for x, y in body:
            if y >= 22:
                continue
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if ny < 22 and (nx, ny) not in body:
                    put_px(img, x, y, cream[0])
                    break

    render_angled_card(left_face, left_bevel, mirror=False)
    render_angled_card(left_face, left_bevel, mirror=True)

    # Bold gold CRESCENT on left card
    crescent_rows = [
        "..XXXX..",
        ".XXX....",
        "XXX.....",
        "XXX.....",
        "XXX.....",
        ".XXX...X",
        ".XXXX.XX",
        "..XXXXX.",
    ]
    stamp_gold_pattern(img, 6, 8, crescent_rows, gold)

    # Bold gold DROP on right card
    drop_rows = [
        "....X..",
        "...XX..",
        "..XXXX.",
        "..XXXX.",
        ".XXXXXX",
        "XXXXXXX",
        "XXXXXXX",
        "XXXXXXX",
        ".XXXXX.",
        "..XXX..",
    ]
    stamp_gold_pattern(img, 34, 7, drop_rows, gold)

    # Cast soft overlap shadow from center card onto side cards
    for y in range(4, 22):
        if img.getpixel((16, y))[3] == 255 and img.getpixel((16, y)) != cream[0]:
            put_px(img, 16, y, cream[2])
        if img.getpixel((32, y))[3] == 255 and img.getpixel((32, y)) != cream[0]:
            put_px(img, 32, y, cream[2])

    # 4. Center upright ivory fortune card (frontmost)
    for y in range(1, 23):
        for x in range(17, 32):
            if y == 1 and x in (17, 31):
                continue
            if y == 1 or x in (17, 31) or (y == 2 and x in (17, 31)):
                put_px(img, x, y, cream[0])
            elif y == 2:
                put_px(img, x, y, cream[6])
            else:
                if x + y < 31:
                    col = cream[5]
                elif x + y < 42:
                    col = cream[4]
                else:
                    col = cream[3]
                put_px(img, x, y, col)

    # Subtle inner corner filigree dots on center card
    for cx_d, cy_d in ((19, 4), (29, 4), (19, 20), (29, 20)):
        put_px(img, cx_d, cy_d, cream[3])

    # Bold gold SUN on center card (11x11 centered at (24, 12))
    sun_rows = [
        ".....X.....",
        ".X...X...X.",
        "..X.XXX.X..",
        "...XXXXX...",
        "..XXXXXXX..",
        "XXXXXXXXXXX",
        "..XXXXXXX..",
        "...XXXXX...",
        "..X.XXX.X..",
        ".X...X...X.",
        ".....X.....",
    ]
    stamp_gold_pattern(img, 19, 7, sun_rows, gold)

    # 5. Front velvet slot lip overlapping base of the three cards
    for x in range(14, 35):
        put_px(img, x, 22, plum[0])
        if 15 <= x <= 33:
            put_px(img, x, 23, plum[3] if x < 24 else plum[2])
            if x in (16, 17, 18):
                put_px(img, x, 23, plum[4])

    return img


def bezier2(p0, p1, p2, t):
    mt = 1.0 - t
    x = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
    y = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
    tx = 2.0 * mt * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
    ty = 2.0 * mt * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
    length = max(1e-6, math.hypot(tx, ty))
    return x, y, tx / length, ty / length


def draw_quill_leaf(img, p0, p1, p2, max_w, notches, indigo, rib_ramp):
    samples = []
    steps = 240
    for i in range(steps + 1):
        t = i / steps
        sx, sy, tx, ty = bezier2(p0, p1, p2, t)
        nx, ny = -ty, tx
        samples.append((t, sx, sy, nx, ny))

    xs = [s[1] for s in samples]
    ys = [s[2] for s in samples]
    x0 = max(0, int(math.floor(min(xs) - max_w - 2)))
    x1 = min(img.size[0] - 1, int(math.ceil(max(xs) + max_w + 2)))
    y0 = max(0, int(math.floor(min(ys) - max_w - 2)))
    y1 = min(img.size[1] - 1, int(math.ceil(max(ys) + max_w + 2)))

    inside = {}
    light_dir = (-0.7071, -0.7071)

    for py in range(y0, y1 + 1):
        for px in range(x0, x1 + 1):
            best_d2 = 1e9
            best_s = None
            for s in samples:
                dx = px - s[1]
                dy = py - s[2]
                d2 = dx * dx + dy * dy
                if d2 < best_d2:
                    best_d2 = d2
                    best_s = s
            t, sx, sy, nx, ny = best_s
            dist = math.sqrt(best_d2)
            signed_d = (px - sx) * nx + (py - sy) * ny

            if t < 0.10:
                hw = 0.85
            else:
                u = (t - 0.10) / 0.90
                hw = max_w * (math.sin(math.pi * (u ** 0.72)))
                # Quill feather barb V-notches
                for n_u, n_side in notches:
                    if (signed_d * n_side) > 0:
                        barb_u = u - 0.16 * (abs(signed_d) / max(1.0, max_w))
                        if abs(barb_u - n_u) < 0.042:
                            hw *= 0.48

            if dist <= hw:
                side_vec = (nx, ny) if signed_d >= 0 else (-nx, -ny)
                lit = (side_vec[0] * light_dir[0] + side_vec[1] * light_dir[1]) > -0.05
                inside[(px, py)] = (t, dist, hw, lit)

    # Indigo blade fill with feather-barb grain
    for (px, py), (t, dist, hw, lit) in inside.items():
        barb_stripe = ((px + py * 2) % 4 == 0)
        frac = dist / max(0.5, hw)
        if lit:
            if frac > 0.68 and t > 0.22:
                col = indigo[5] if barb_stripe else indigo[4]
            elif barb_stripe and t > 0.18:
                col = indigo[4]
            else:
                col = indigo[3]
        else:
            if frac < 0.38 or t < 0.22:
                col = indigo[1]
            elif barb_stripe:
                col = indigo[3]
            else:
                col = indigo[2]
        put_px(img, px, py, col)

    # Crisp dark indigo outline around leaf blade
    for (px, py), (t, _, _, _) in inside.items():
        if t < 0.05:
            continue
        is_edge = False
        for qx, qy in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
            if (qx, qy) not in inside:
                is_edge = True
                break
        if is_edge:
            put_px(img, px, py, indigo[0])

    # Continuous pale central rib dividing each indigo blade
    rib_pts = []
    rib_t = {}
    for t, sx, sy, _, _ in samples:
        if t > 0.91:
            break
        rp = (int(round(sx)), int(round(sy)))
        if not rib_pts or rib_pts[-1] != rp:
            rib_pts.append(rp)
            rib_t[rp] = t

    # Thin L-corners on upper blade so the rib stays a sleek 1px divider
    thin_rib = []
    for p in rib_pts:
        thin_rib.append(p)
        while len(thin_rib) >= 3:
            a, b, c = thin_rib[-3], thin_rib[-2], thin_rib[-1]
            if rib_t[b] >= 0.16 and abs(a[0] - c[0]) == 1 and abs(a[1] - c[1]) == 1:
                thin_rib.pop(-2)
            else:
                break

    for rx, ry in thin_rib:
        t = rib_t[(rx, ry)]
        if t < 0.14:
            col = rib_ramp[2]
        elif t < 0.28:
            col = rib_ramp[4]
        elif t < 0.74:
            col = rib_ramp[5]
        elif t < 0.85:
            col = rib_ramp[4]
        else:
            col = rib_ramp[2]
        put_px(img, rx, ry, col)


def draw_ink_quill_planter():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    kuro = PAL["kuro"]
    soil = PAL["soil"]
    indigo = PAL["navy"]
    rib_ramp = PAL["coolwhite"]
    sh_outer = PAL["pavement"][0]
    sh_inner = PAL["asphalt"][0]

    # 1. Ground contact shadow
    fill_ellipse(img, 15.5, 44.8, 10.6, 1.9, sh_outer)
    fill_ellipse(img, 15.5, 44.6, 8.4, 1.2, sh_inner)

    # 2. Squat ink-black ceramic pot (3/4 view: wide elliptical top opening + squat belly)
    cx = 15.5
    pot_body = set()
    row_rx = {
        31: 10.5,
        32: 10.6,
        33: 10.2,
        34: 10.5,
        35: 10.9,
        36: 11.2,
        37: 11.3,
        38: 11.2,
        39: 10.9,
        40: 10.4,
        41: 9.7,
        42: 8.8,
        43: 7.8,
        44: 6.8,
    }

    for y, rx in row_rx.items():
        x_min = int(math.ceil(cx - rx))
        x_max = int(math.floor(cx + rx))
        for x in range(x_min, x_max + 1):
            pot_body.add((x, y))
    # Curved 3/4 cylindrical foot base at y=45
    for x in range(11, 21):
        pot_body.add((x, 45))

    # Top rim ellipse (y: 27..35 -> ~40% of total pot height y: 27..45)
    rim_pts = set()
    cy_rim, rx_rim, ry_rim = 31.0, 10.6, 3.8
    for y in range(27, 36):
        for x in range(4, 28):
            dx = (x - cx) / rx_rim
            dy = (y - cy_rim) / ry_rim
            if dx * dx + dy * dy <= 1.0:
                rim_pts.add((x, y))

    pot_all = pot_body | rim_pts

    # Shade squat pot belly
    for x, y in pot_body:
        rx = row_rx.get(y, 6.0)
        nx = (x - cx) / max(1.0, rx)
        is_neck_groove = (y == 35 and abs(nx) < 0.78) or (y == 34 and abs(nx) > 0.72)
        if is_neck_groove or y >= 44:
            col = kuro[1] if nx < 0.2 else kuro[0]
        elif -0.68 <= nx <= -0.35:
            if 36 <= y <= 40 and -0.58 <= nx <= -0.44:
                col = kuro[6] if y in (36, 37) else kuro[5]
            else:
                col = kuro[4]
        elif -0.82 <= nx < -0.68:
            col = kuro[3]
        elif -0.35 < nx <= 0.15:
            col = kuro[3] if y <= 39 else kuro[2]
        elif 0.15 < nx <= 0.58:
            col = kuro[2] if y <= 37 else kuro[1]
        else:
            col = kuro[1]
        put_px(img, x, y, col)

    # Subtle glazed horizontal decorative groove on pot belly
    for x in range(7, 25):
        if (x, 40) in pot_body:
            nx = (x - cx) / 10.4
            put_px(img, x, 40, kuro[3] if nx < -0.3 else (kuro[1] if nx < 0.35 else kuro[0]))

    # Shade top ceramic rim collar
    for x, y in rim_pts:
        nx = (x - cx) / rx_rim
        ny = (y - cy_rim) / ry_rim
        if nx + ny < -0.45:
            col = kuro[5]
        elif nx < 0.15:
            col = kuro[4] if ny > 0.2 else kuro[3]
        elif nx < 0.62:
            col = kuro[2]
        else:
            col = kuro[1]
        put_px(img, x, y, col)

    # Rim specular highlight on front-left lip
    for gx, gy in ((8, 33), (9, 34), (10, 34)):
        put_px(img, gx, gy, kuro[6])

    # Outer outline of pot
    for x, y in pot_all:
        for qx, qy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (qx, qy) not in pot_all:
                put_px(img, x, y, kuro[0])
                break

    # Dark soil bed inside pot opening
    rx_soil, ry_soil = 8.2, 2.3
    soil_pts = set()
    for y in range(28, 34):
        for x in range(7, 25):
            dx = (x - cx) / rx_soil
            dy = (y - cy_rim) / ry_soil
            if dx * dx + dy * dy <= 1.0:
                soil_pts.add((x, y))

    for x, y in soil_pts:
        if y <= 29 or (x > 20 and y <= 30):
            col = soil[0]
        elif (x + y * 3) % 5 == 0 and x < 19:
            col = soil[2]
        else:
            col = soil[1]
        put_px(img, x, y, col)

    for px, py in ((11, 31), (14, 32), (17, 31), (19, 32)):
        if (px, py) in soil_pts:
            put_px(img, px, py, soil[3])

    # Inner rim ring outline separating glaze lip from soil
    for x, y in soil_pts:
        for qx, qy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (qx, qy) not in soil_pts and qy <= 30:
                put_px(img, x, y, soil[0])

    # 3. Three broad quill-shaped indigo leaves with pale central ribs
    # Back-center tall quill leaf
    draw_quill_leaf(
        img,
        p0=(15.5, 30.5),
        p1=(13.6, 15.0),
        p2=(16.0, 1.5),
        max_w=5.3,
        notches=[(0.42, 1), (0.66, -1)],
        indigo=indigo,
        rib_ramp=rib_ramp,
    )
    # Left arching quill leaf
    draw_quill_leaf(
        img,
        p0=(12.2, 31.2),
        p1=(7.4, 20.0),
        p2=(1.5, 7.5),
        max_w=4.4,
        notches=[(0.46, 1), (0.68, -1)],
        indigo=indigo,
        rib_ramp=rib_ramp,
    )
    # Right-front arching quill leaf
    draw_quill_leaf(
        img,
        p0=(18.8, 31.4),
        p1=(23.6, 21.2),
        p2=(29.8, 9.8),
        max_w=4.4,
        notches=[(0.44, -1), (0.66, 1)],
        indigo=indigo,
        rib_ramp=rib_ramp,
    )

    # Root clods around quill bases & crisp front pot lip overlap
    for sx, sy in ((11, 32), (13, 32), (15, 31), (16, 31), (18, 32), (20, 32)):
        put_px(img, sx, sy, soil[0] if sx % 2 == 0 else soil[1])

    for x in range(8, 24):
        dx = (x - cx) / rx_rim
        y_front_in = int(round(cy_rim + ry_soil * math.sqrt(max(0.0, 1.0 - ((x - cx) / max(0.1, rx_soil)) ** 2))))
        if 9 <= x <= 22 and y_front_in >= 33:
            put_px(img, x, 33, kuro[4] if x < 16 else kuro[2])
            if x in (9, 10):
                put_px(img, x, 34, kuro[6])

    return img


def eval_polyline(pts, t):
    n = len(pts) - 1
    scaled = min(float(n), max(0.0, t * n))
    idx = min(n - 1, int(scaled))
    lt = scaled - idx
    p0 = pts[idx]
    p1 = pts[idx + 1]
    return p0[0] + (p1[0] - p0[0]) * lt, p0[1] + (p1[1] - p0[1]) * lt


def draw_sewn_tail(img, spine_pts, r_start, r_end, wall_h, blue_ramp):
    samples = []
    steps = 160
    for i in range(steps + 1):
        t = i / steps
        x, y = eval_polyline(spine_pts, t)
        r = r_start * (1.0 - 0.55 * (t ** 1.4)) + r_end * (0.55 * (t ** 1.4))
        samples.append((t, x, y, r))

    top_face = {}
    for py in range(0, 16):
        for px in range(12, 32):
            best_ratio = 1e9
            best_t = 0.0
            best_dy = 0.0
            for t, sx, sy, r in samples:
                dx = px - sx
                dy = (py - sy) * 1.18
                dist = math.hypot(dx, dy)
                ratio = dist / max(0.4, r)
                if ratio < best_ratio:
                    best_ratio = ratio
                    best_t = t
                    best_dy = py - sy
            if best_ratio <= 1.0:
                top_face[(px, py)] = (best_t, best_dy)

    front_wall = {}
    for (px, py), (t, _) in top_face.items():
        drop = wall_h if t < 0.82 else max(1, wall_h - 1)
        for dy in range(1, drop + 1):
            ny = py + dy
            if ny < 16 and (px, ny) not in top_face:
                front_wall[(px, ny)] = (dy, drop)

    all_pts = set(top_face.keys()) | set(front_wall.keys())

    # Shade front bolster wall of sewn blue tail
    for (px, py), (dy, drop) in front_wall.items():
        if dy == 1 and px < 26:
            col = blue_ramp[2]
        else:
            col = blue_ramp[1]
        put_px(img, px, py, col)

    # Shade 3/4 top face of sewn blue tail + quilted stitch dashes
    for (px, py), (t, dy_c) in top_face.items():
        is_front_seam = (px, py + 1) in front_wall
        if is_front_seam:
            col = blue_ramp[5] if (px + py) % 2 == 0 else blue_ramp[2]
        elif dy_c < -0.35:
            col = blue_ramp[5] if px < 25 else blue_ramp[4]
        elif dy_c < 0.35:
            col = blue_ramp[4]
        else:
            col = blue_ramp[3]
        put_px(img, px, py, col)

    # Material-matched dark blue outline around tail
    for px, py in all_pts:
        for qx, qy in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
            if (qx, qy) not in all_pts:
                put_px(img, px, py, blue_ramp[0])
                break


def draw_comet_cushion():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    gold = PAL["yellow"]
    blue = PAL["blue"]
    sh_outer = PAL["pavement"][0]
    sh_inner = PAL["asphalt"][0]

    # 1. Opaque floor contact shadows under cushion and curling tails
    for sx in range(17, 29):
        put_px(img, sx, 13, sh_outer)
    for sx in range(19, 27):
        put_px(img, sx, 12, sh_inner)
    for sx in range(4, 17):
        put_px(img, sx, 14, sh_outer)
    for sx in (5, 6, 7, 13, 14, 15):
        put_px(img, sx, 15, sh_outer)
        put_px(img, sx, 14, sh_inner)
    for sx in range(8, 13):
        put_px(img, sx, 13, sh_inner)

    # 2. Two thick sewn blue tails curling together behind the star cushion
    # Back/upper tail: sweeps along top-back and curls down around the right
    tail_a_spine = [
        (14.0, 4.2),
        (19.0, 2.4),
        (24.5, 2.5),
        (28.0, 4.2),
        (28.6, 6.8),
        (27.2, 8.8),
    ]
    draw_sewn_tail(img, tail_a_spine, r_start=1.65, r_end=0.95, wall_h=2, blue_ramp=blue)

    # Lower/inner tail: sweeps out behind right cleft and curls UP into Tail A's curl
    tail_b_spine = [
        (14.8, 8.8),
        (19.5, 9.8),
        (23.2, 9.3),
        (25.0, 7.5),
        (24.0, 5.8),
    ]
    draw_sewn_tail(img, tail_b_spine, r_start=1.65, r_end=0.95, wall_h=2, blue_ramp=blue)

    # 3. Plump five-pointed gold star cushion (3/4 top plane + 3px bolstered front face)
    star_top_rows = {
        2: [10],
        3: [9, 10, 11],
        4: [3, 4, 8, 9, 10, 11, 12, 16, 17],
        5: list(range(2, 19)),
        6: list(range(3, 18)),
        7: list(range(6, 15)),
        8: list(range(5, 16)),
        9: [4, 5, 6, 7, 8, 12, 13, 14, 15, 16],
        10: [5, 6, 7, 13, 14, 15],
    }

    star_top = set()
    for y, xs in star_top_rows.items():
        for x in xs:
            star_top.add((x, y))

    # Solid 3D vertical extrusion (3px front cushion bolster below top face)
    wall_depth = 3
    star_wall = {}
    for x, y in star_top:
        for dy in range(1, wall_depth + 1):
            ny = y + dy
            if (x, ny) not in star_top:
                prev = star_wall.get((x, ny), 99)
                star_wall[(x, ny)] = min(prev, dy)

    star_body = star_top | set(star_wall.keys())

    # Outer 4-neighbor dark gold outline around entire cushion volume
    star_outline = set()
    for x, y in star_body:
        for qx, qy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (qx, qy) not in star_body and 0 <= qx < w and 0 <= qy < h:
                star_outline.add((qx, qy))

    for x, y in star_outline:
        put_px(img, x, y, gold[0])

    # Shade plump front bolster wall of the gold star cushion
    for (x, y), dy in star_wall.items():
        in_cleft = 9 <= x <= 11
        on_right_slope = x in (7, 8, 15, 16, 17, 18)
        is_pleat = x in (6, 10, 14) and dy >= 2
        if in_cleft:
            col = gold[1] if dy >= 2 else gold[2]
        elif on_right_slope:
            col = gold[1] if (dy == 3 or x >= 16) else gold[2]
        elif is_pleat:
            col = gold[1]
        else:
            col = gold[3] if (dy == 1 and x <= 6) else gold[2]
        put_px(img, x, y, col)

    # Shade top plane of the plump 5-pointed gold cushion
    for x, y in star_top:
        is_piping_edge = (x, y + 1) in star_wall
        if is_piping_edge:
            # Welted gold piping seam between top plane and front face
            if x <= 8:
                col = gold[4] if x % 2 == 0 else gold[3]
            elif x <= 12:
                col = gold[3] if x % 2 == 0 else gold[2]
            else:
                col = gold[3] if x % 2 == 0 else gold[1]
        else:
            dist_c = math.hypot(x - 10.0, (y - 6.0) * 1.3)
            if x + y <= 13 and dist_c > 1.6:
                col = gold[5]
            elif x <= 11 and y <= 8:
                col = gold[4]
            elif x <= 8 and y >= 8:
                col = gold[4]
            else:
                col = gold[3]
        put_px(img, x, y, col)

    # Puffed pillow highlights on the top-left lobes
    for hx, hy in ((9, 3), (10, 3), (4, 5), (5, 5), (6, 5), (7, 5), (6, 8)):
        if (hx, hy) in star_top:
            put_px(img, hx, hy, gold[5])

    # Central tufted cushion button & radial gather creases
    put_px(img, 10, 6, gold[1])
    put_px(img, 9, 6, gold[3])
    put_px(img, 11, 6, gold[2])
    put_px(img, 10, 5, gold[3])
    put_px(img, 10, 7, gold[2])

    # Overlap depth creases where front star points jut in front of side wings
    put_px(img, 4, 8, gold[0])
    put_px(img, 5, 7, gold[1])
    put_px(img, 16, 8, gold[0])
    put_px(img, 15, 7, gold[1])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGBS:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(
                f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
            )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-velvet-card-fan", (48, 32), draw_velvet_card_fan),
        ("fa-ink-quill-planter", (32, 48), draw_ink_quill_planter),
        ("fa-comet-cushion", (32, 16), draw_comet_cushion),
    ]

    for sprite_id, expected_size, builder in sprites:
        sprite = builder()
        validate_sprite(sprite, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()