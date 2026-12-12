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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def rgba(rgb):
    return (rgb[0], rgb[1], rgb[2], 255)


def set_px(img, x, y, rgb):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba(rgb))


def wrap_outline(fill_map, outline_rgb, w, h, skip_fn=None):
    out = dict(fill_map)
    for (x, y) in list(fill_map.keys()):
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in fill_map:
                if skip_fn is not None and skip_fn(nx, ny):
                    continue
                out[(nx, ny)] = outline_rgb
    return out


def blit_map(img, px_map):
    w, h = img.size
    px = img.load()
    for (x, y), rgb in px_map.items():
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = (rgb[0], rgb[1], rgb[2], 255)


def dist_to_segment(px, py, x0, y0, x1, y1):
    vx, vy = x1 - x0, y1 - y0
    wx, wy = px - x0, py - y0
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(wx, wy), 0.0, 0.0
    u = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    cx = x0 + u * vx
    cy = y0 + u * vy
    length = math.sqrt(l2)
    nx, ny = -vy / length, vx / length
    signed_d = (px - cx) * nx + (py - cy) * ny
    # Ensure negative signed_d is always left/top side of upward-pointing segment
    if nx < 0 or (abs(nx) < 1e-6 and ny < 0):
        pass
    else:
        signed_d = -signed_d
    return math.hypot(px - cx, py - cy), u, signed_d


def rot_ellipse_coords(cx, cy, rx, ry, angle_deg, w, h):
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    pts = []
    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = y - cy
            ux = (dx * ca + dy * sa) / rx
            uy = (-dx * sa + dy * ca) / ry
            d2 = ux * ux + uy * uy
            if d2 <= 1.0:
                pts.append((x, y, ux, uy, d2))
    return pts


def draw_fan_mushroom_basket():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    straw = PAL["straw"]
    cream = PAL["cream"]
    cha = PAL["cha"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Contact shadow under basket
    for y in range(26, 31):
        for x in range(5, 27):
            ux = (x - 15.5) / 10.6
            uy = (y - 28.3) / 2.2
            d2 = ux * ux + uy * uy
            if d2 <= 1.0:
                set_px(img, x, y, ink[0] if d2 < 0.62 else pave[0])

    # 2. Basket back rim and dark interior hollow
    back_basket = {}
    for y in range(14, 22):
        for x in range(4, 28):
            ux = (x - 15.5) / 11.6
            uy = (y - 18.0) / 3.7
            d2 = ux * ux + uy * uy
            if d2 <= 1.0:
                ix = (x - 15.5) / 9.8
                iy = (y - 18.6) / 2.5
                if ix * ix + iy * iy <= 1.0:
                    back_basket[(x, y)] = straw[0] if y < 18 else straw[1]
                else:
                    if x < 13:
                        c = straw[5] if (x + y) % 3 != 0 else straw[3]
                    elif x < 20:
                        c = straw[4] if (x + y) % 3 != 0 else straw[2]
                    else:
                        c = straw[3] if (x + y) % 3 != 0 else straw[1]
                    back_basket[(x, y)] = c
    blit_map(img, wrap_outline(back_basket, straw[0], w, h))

    # Helper to draw one king oyster mushroom (stout cream stem + broad tan cap)
    def render_mushroom(bx, by, tx, ty, r_base, r_mid, r_top, cap_cx, cap_cy, cap_rx, cap_ry, cap_ang):
        stem_fill = {}
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                d, u, sd = dist_to_segment(x, y, bx, by, tx, ty)
                # Club-shaped king oyster stem profile (stout belly in lower-middle)
                belly = math.sin(u * math.pi) * 0.45
                rad = r_base * (1.0 - u) + r_top * u + belly * (r_mid - 0.5 * (r_base + r_top) + 0.55)
                if d <= rad:
                    v = sd / max(0.5, rad)  # -1 left-lit side, +1 right-shaded side
                    if u > 0.80:
                        # Under-cap shadow & decurrent gill ridges
                        gill = ((x + y) % 2 == 0)
                        if u > 0.90:
                            c = cream[1] if not gill else cream[2]
                        else:
                            c = cream[2] if (v > 0.2 or not gill) else cream[3]
                    elif y >= 20:
                        # Tucked into basket shadow
                        c = cream[3] if v < 0.0 else cream[2]
                    else:
                        if v < -0.52:
                            c = cream[5]
                        elif v < -0.10:
                            c = cream[6]
                        elif v < 0.30:
                            c = cream[5]
                        elif v < 0.68:
                            c = cream[4]
                        else:
                            c = cream[3] if u < 0.65 else cream[2]
                    stem_fill[(x, y)] = c
        blit_map(img, wrap_outline(stem_fill, cream[0], w, h))

        cap_fill = {}
        for (x, y, ux, uy, d2) in rot_ellipse_coords(cap_cx, cap_cy, cap_rx, cap_ry, cap_ang, w - 1, h - 1):
            if x < 1 or y < 1:
                continue
            # Top-left directional light on broad gently-depressed tan cap
            light = -0.62 * ux - 0.78 * uy
            center_dimple = d2 < 0.14 and uy > -0.25
            if center_dimple:
                c = cha[4]
            elif light > 0.58 and d2 < 0.72:
                c = cha[7]
            elif light > 0.22:
                c = cha[6]
            elif light > -0.18:
                c = cha[5]
            elif light > -0.52:
                c = cha[4]
            elif light > -0.78:
                c = cha[3]
            else:
                c = cha[2]
            cap_fill[(x, y)] = c
        blit_map(img, wrap_outline(cap_fill, cha[0], w, h))

    # 3. Three king oyster mushrooms fanning out (outer pair first, center hero slightly proud)
    render_mushroom(
        bx=10.5, by=20.5, tx=7.6, ty=9.8,
        r_base=2.2, r_mid=2.6, r_top=2.0,
        cap_cx=7.2, cap_cy=8.2, cap_rx=5.1, cap_ry=2.5, cap_ang=-20.0
    )
    render_mushroom(
        bx=20.5, by=20.5, tx=23.4, ty=10.2,
        r_base=2.2, r_mid=2.6, r_top=2.0,
        cap_cx=23.8, cap_cy=8.6, cap_rx=5.1, cap_ry=2.5, cap_ang=20.0
    )
    render_mushroom(
        bx=15.5, by=21.2, tx=15.5, ty=7.6,
        r_base=2.7, r_mid=3.2, r_top=2.5,
        cap_cx=15.5, cap_cy=5.0, cap_rx=6.3, cap_ry=2.7, cap_ang=0.0
    )

    # 4. Shallow split-cane basket front rim and woven front wall
    front_basket = {}
    for x in range(4, 28):
        dx = (x - 15.5) / 11.6
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_rim_top = int(round(18.0 + 3.2 * arc))
        y_rim_bot = y_rim_top + 1

        dx_b = (x - 15.5) / 10.6
        if abs(dx_b) <= 1.0:
            y_wall_bot = int(round(24.6 + 2.5 * math.sqrt(max(0.0, 1.0 - dx_b * dx_b))))
        else:
            y_wall_bot = y_rim_bot

        # Rolled split-cane front rim with diagonal binding wraps
        wrap_tick = (x % 4 == 0)
        for y in range(y_rim_top, y_rim_bot + 1):
            if y == y_rim_top:
                if wrap_tick:
                    c = straw[3] if x < 16 else straw[2]
                else:
                    c = straw[5] if x < 15 else (straw[4] if x < 22 else straw[3])
            else:
                if wrap_tick:
                    c = straw[2] if x < 16 else straw[1]
                else:
                    c = straw[4] if x < 13 else (straw[3] if x < 21 else straw[2])
            front_basket[(x, y)] = c

        # Woven split-cane shallow bowl below rim
        for y in range(y_rim_bot + 1, min(28, y_wall_bot + 1)):
            # Horizontal split-cane strips interwoven over vertical stakes
            base_l = 3.8 - 2.1 * ((x - 4) / 23.0)
            if y == y_rim_bot + 1:
                base_l -= 0.9  # Rim overhang crease
            if y >= y_wall_bot - 1:
                base_l -= 0.7  # Lower bowl turn
            checker = ((y % 2 == 0) and ((x // 2) % 2 == 0)) or ((y % 2 == 1) and ((x // 2) % 2 == 1))
            shade = int(round(base_l + (0.65 if checker else -0.55)))
            shade = max(1, min(5, shade))
            front_basket[(x, y)] = straw[shade]

    blit_map(img, wrap_outline(front_basket, straw[0], w, h))
    return img


def draw_stuffed_pepper_pan():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    kuro = PAL["kuro"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    foliage = PAL["foliage"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow
    draw.line([(6, 15), (25, 15)], fill=rgba(ink[0]))
    for sx in (4, 5, 26, 27):
        set_px(img, sx, 15, pave[0])
    for sx in (3, 4, 27, 28):
        set_px(img, sx, 14, pave[0])

    # 2. Black oval pan back rim, floor cavity, and base silhouette
    pan_back = {}
    for y in range(4, 14):
        for x in range(2, 30):
            ux = (x - 15.5) / 13.6
            # Top oval plane centered at y=7.8, plus 2.4px vertical wall depth
            top_in = (ux * ux + ((y - 7.8) / 4.0) ** 2) <= 1.0
            bot_in = (ux * ux + ((y - 10.0) / 3.8) ** 2) <= 1.0 and y >= 8
            if top_in or bot_in:
                ix = (x - 15.5) / 12.1
                iy = (y - 8.1) / 3.0
                if ix * ix + iy * iy <= 1.0:
                    pan_back[(x, y)] = kuro[0] if y <= 5 else kuro[1]
                elif y <= 8:
                    pan_back[(x, y)] = kuro[4] if x < 14 else (kuro[3] if x < 22 else kuro[2])
                else:
                    pan_back[(x, y)] = kuro[2] if x < 15 else kuro[1]
    blit_map(img, wrap_outline(pan_back, kuro[0], w, h))

    # 3. Three large yellow pepper halves (lobed cut-rims + orange filling + outward green stems)
    rng = random.Random(107)

    def paint_stuffing(coords, cx_s, cy_s):
        cset = set(coords)
        for (x, y) in coords:
            # Recessed rim shadow on top/left edge under lobed yellow cut-rim
            top_in = (x, y - 1) not in cset
            left_in = (x - 1, y) not in cset
            dx = x - cx_s
            dy = y - cy_s
            n = rng.randint(0, 2)
            if top_in and left_in:
                c = orange[1]
            elif (dx + dy <= -1.2) or (n == 0 and dy <= 0 and not top_in):
                c = orange[5]
            elif dx + dy <= 0.6:
                c = orange[4]
            elif top_in or dx + dy >= 2.0:
                c = orange[2]
            else:
                c = orange[3]
            set_px(img, x, y, c)
        # Add 1-2 deep roasted seasoning flecks (orange[0]/orange[1]) & bright highlight
        cx_i, cy_i = int(round(cx_s)), int(round(cy_s))
        if (cx_i - 1, cy_i) in cset:
            set_px(img, cx_i - 1, cy_i, orange[5])
        if (cx_i + 1, cy_i + 1) in cset:
            set_px(img, cx_i + 1, cy_i + 1, orange[1])
        if (cx_i, cy_i - 1) in cset:
            set_px(img, cx_i, cy_i - 1, orange[4])
        if (cx_i + 1, cy_i - 1) in cset:
            set_px(img, cx_i + 1, cy_i - 1, orange[0])

    # --- Left Pepper Half (stem pointing outward LEFT) ---
    left_pep = {}
    for y in range(4, 11):
        for x in range(4, 11):
            # Lobed bell-pepper half silhouette: indented stem cleft at (4,6), 2 lobes on right (x=10 at y=4..5 & y=7..8)
            if x == 4 and y in (6, 10):
                continue
            if x == 10 and y in (6, 9, 10):
                continue
            if y == 10 and x in (4, 9, 10):
                continue
            if y <= 5:
                c = yellow[5] if x <= 8 else yellow[4]
            elif y <= 8:
                c = yellow[5] if x <= 5 else yellow[4]
            elif y == 9:
                c = yellow[3] if x <= 7 else yellow[2]
            else:
                c = yellow[2] if x <= 7 else yellow[1]
            left_pep[(x, y)] = c
    blit_map(img, wrap_outline(left_pep, yellow[0], w, h))

    left_fill = [
        (5, 5), (6, 5), (7, 5), (8, 5), (9, 5),
        (6, 6), (7, 6), (8, 6),
        (5, 7), (6, 7), (7, 7), (8, 7), (9, 7),
    ]
    paint_stuffing(left_fill, 7.0, 6.0)

    # Thick green stem pointing outward left (x=0..4)
    left_stem = {
        (1, 5): foliage[6], (2, 5): foliage[5], (3, 5): foliage[4],
        (1, 6): foliage[4], (2, 6): foliage[3], (3, 6): foliage[4], (4, 6): foliage[2],
        (3, 7): foliage[2],
    }
    blit_map(img, wrap_outline(left_stem, foliage[0], w, h))

    # --- Right Pepper Half (stem pointing outward RIGHT) ---
    right_pep = {}
    for y in range(4, 11):
        for x in range(21, 28):
            if x == 27 and y in (6, 10):
                continue
            if x == 21 and y in (6, 9, 10):
                continue
            if y == 10 and x in (21, 22, 27):
                continue
            if y <= 5:
                c = yellow[5] if x <= 24 else yellow[4]
            elif y <= 8:
                c = yellow[4] if x <= 25 else yellow[3]
            elif y == 9:
                c = yellow[3] if x <= 24 else yellow[2]
            else:
                c = yellow[2] if x <= 24 else yellow[1]
            right_pep[(x, y)] = c
    blit_map(img, wrap_outline(right_pep, yellow[0], w, h))

    right_fill = [
        (22, 5), (23, 5), (24, 5), (25, 5), (26, 5),
        (23, 6), (24, 6), (25, 6),
        (22, 7), (23, 7), (24, 7), (25, 7), (26, 7),
    ]
    paint_stuffing(right_fill, 24.0, 6.0)

    # Thick green stem pointing outward right (x=27..31)
    right_stem = {
        (28, 5): foliage[5], (29, 5): foliage[6], (30, 5): foliage[5],
        (27, 6): foliage[3], (28, 6): foliage[4], (29, 6): foliage[3], (30, 6): foliage[2],
        (28, 7): foliage[2],
    }
    blit_map(img, wrap_outline(right_stem, foliage[0], w, h))

    # --- Center Pepper Half (largest, stem pointing outward UP/BACK) ---
    center_pep = {}
    for y in range(3, 11):
        for x in range(12, 20):
            # Top stem cleft at (15..16, 3), double-lobed bottom cleft at (15..16, 10)
            if y == 3 and x in (12, 15, 16, 19):
                continue
            if y == 10 and x in (12, 15, 16, 19):
                continue
            if y <= 4:
                c = yellow[5] if x <= 16 else yellow[4]
            elif y <= 7:
                c = yellow[5] if x <= 13 else yellow[4]
            elif y == 8:
                c = yellow[5] if x <= 15 else yellow[4]
            elif y == 9:
                c = yellow[3] if x <= 16 else yellow[2]
            else:
                c = yellow[2] if x <= 16 else yellow[1]
            center_pep[(x, y)] = c
    # Lobed bottom cleft highlight on cut-rim
    center_pep[(15, 8)] = yellow[5]
    center_pep[(16, 8)] = yellow[4]
    blit_map(img, wrap_outline(center_pep, yellow[0], w, h))

    center_fill = []
    for y in range(4, 8):
        for x in range(13, 19):
            if y == 4 and x in (15, 16):
                continue
            if y == 7 and x in (15, 16):
                continue
            center_fill.append((x, y))
    center_fill.extend([(15, 5), (16, 5), (15, 6), (16, 6)])
    center_fill = sorted(set(center_fill))
    paint_stuffing(center_fill, 15.5, 5.5)

    # Thick green stem pointing outward up/back (y=0..3)
    center_stem = {
        (16, 1): foliage[6], (17, 1): foliage[5],
        (15, 2): foliage[5], (16, 2): foliage[4],
        (15, 3): foliage[4], (16, 3): foliage[2],
    }
    blit_map(img, wrap_outline(center_stem, foliage[0], w, h))

    # 4. Black oval pan front rim and 3/4 vertical front wall cradling the peppers
    pan_front = {}
    for x in range(3, 29):
        dx = (x - 15.5) / 13.5
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_rim = int(round(7.6 + 3.4 * arc))
        y_bot = min(13, y_rim + 2)
        if y_rim <= 8:
            continue
        # Gleaming cast-iron front rim
        if 6 <= x <= 14:
            rim_c = kuro[5]
        elif x <= 21:
            rim_c = kuro[4]
        else:
            rim_c = kuro[3]
        pan_front[(x, y_rim)] = rim_c
        for y in range(y_rim + 1, y_bot + 1):
            if x < 12:
                wall_c = kuro[3] if y == y_rim + 1 else kuro[2]
            elif x < 21:
                wall_c = kuro[2] if y == y_rim + 1 else kuro[1]
            else:
                wall_c = kuro[1]
            pan_front[(x, y)] = wall_c

    # Outline only bottom/sides and subtle dark inner crease without overwriting outward stems
    def skip_pan_outline(nx, ny):
        return ny < 8 and (nx <= 4 or nx >= 27)

    blit_map(img, wrap_outline(pan_front, kuro[0], w, h, skip_fn=skip_pan_outline))
    return img


def draw_celery_handcart():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    steel = PAL["steel"]
    foliage = PAL["foliage"]
    midori = PAL["midori"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow under wheels and cart undercarriage
    for y in range(28, 31):
        for x in range(4, 44):
            in_left_w = (4 <= x <= 11) and (y <= 30)
            in_right_w = (36 <= x <= 43) and (y <= 30)
            in_mid = (11 < x < 36) and (28 <= y <= 30) and (abs(x - 23.5) <= 12.5)
            if in_left_w or in_right_w or in_mid:
                edge = (y == 30 and (x <= 5 or x >= 42 or (12 <= x <= 35))) or (y == 28 and 18 <= x <= 29)
                set_px(img, x, y, pave[0] if edge else ink[0])

    # 2. Rear wooden push-handle bar and twin vertical shafts
    handle_wood = {}
    for x in range(14, 34):
        handle_wood[(x, 2)] = wood[6] if x < 24 else wood[5]
        handle_wood[(x, 3)] = wood[4] if x < 24 else wood[3]
    for y in range(4, 10):
        handle_wood[(15, y)] = wood[5]
        handle_wood[(16, y)] = wood[3]
        handle_wood[(31, y)] = wood[4]
        handle_wood[(32, y)] = wood[2]
    blit_map(img, wrap_outline(handle_wood, wood[0], w, h))

    # Steel handle joint collars
    collars = {}
    for sx in (15, 16, 31, 32):
        collars[(sx, 2)] = steel[5] if sx in (15, 31) else steel[4]
        collars[(sx, 3)] = steel[3] if sx in (15, 31) else steel[2]
    blit_map(img, wrap_outline(collars, steel[0], w, h))

    # 3. Iron axle bar and wooden front prop legs under cart bed
    axle_map = {}
    for x in range(9, 39):
        axle_map[(x, 25)] = steel[3] if x < 22 else steel[2]
        axle_map[(x, 26)] = steel[1]
    blit_map(img, wrap_outline(axle_map, steel[0], w, h))

    legs_map = {}
    for y in range(25, 29):
        legs_map[(15, y)] = wood[4] if y < 28 else wood[3]
        legs_map[(16, y)] = wood[2]
        legs_map[(31, y)] = wood[3] if y < 28 else wood[2]
        legs_map[(32, y)] = wood[1]
    blit_map(img, wrap_outline(legs_map, wood[0], w, h))

    # 4. Low two-wheeled handcart wheels (left x=4..10, right x=37..43, plus protruding hubs)
    def build_wheel(is_left):
        tire = {}
        felloe = {}
        hub = {}
        for y in range(14, 28):
            # Rounded top/bottom profile of 3/4 foreshortened wheel
            taper = 1 if y in (14, 27) else 0
            if is_left:
                tx0, tx1 = 5 + taper, 6
                wx0, wx1 = 7, 9 - taper
            else:
                wx0, wx1 = 38 + taper, 40
                tx0, tx1 = 41, 42 - taper

            # Steel tire tread shaded top-left to bottom-right
            for x in range(tx0, tx1 + 1):
                if y <= 16:
                    c = steel[5] if is_left else steel[4]
                elif y <= 19:
                    c = steel[4] if is_left else steel[3]
                elif y <= 23:
                    c = steel[3] if is_left else steel[2]
                else:
                    c = steel[2] if (is_left and y <= 25) else steel[1]
                tire[(x, y)] = c

            # Wooden wheel rim (felloe) with dark spoke cutouts
            for x in range(wx0, wx1 + 1):
                spoke_gap = y in (17, 18, 23, 24) and x == (wx0 if is_left else wx1)
                if spoke_gap:
                    c = wood[0]
                elif y <= 17:
                    c = wood[5] if is_left else wood[4]
                elif y <= 22:
                    c = wood[4] if is_left else wood[3]
                else:
                    c = wood[3] if is_left else wood[2]
                felloe[(x, y)] = c

        blit_map(img, wrap_outline(felloe, wood[0], w, h))
        blit_map(img, wrap_outline(tire, steel[0], w, h))

        # Protruding steel axle hubcap on outer wheel center
        hx_range = range(3, 6) if is_left else range(42, 45)
        for hx in hx_range:
            hub[(hx, 20)] = steel[5] if is_left else steel[4]
            hub[(hx, 21)] = steel[3] if is_left else steel[2]
        blit_map(img, wrap_outline(hub, steel[0], w, h))

    build_wheel(is_left=True)
    build_wheel(is_left=False)

    # 5. Low wooden handcart bed (3/4 top plane + front wooden plank + steel corner brackets)
    cart_bed = {}
    for y in range(8, 25):
        t = (y - 8) / 13.0
        t_clamped = max(0.0, min(1.0, t))
        x_left = int(round(12 - 2 * t_clamped))
        x_right = int(round(35 + 2 * t_clamped))
        for x in range(x_left, x_right + 1):
            if y < 20:
                # 3/4 top deck and side/back low rails
                on_rail = (y <= 9) or (x <= x_left + 1) or (x >= x_right - 1)
                if on_rail:
                    c = wood[5] if x < 24 else wood[4]
                else:
                    plank_seam = ((x - 12) % 4 == 0)
                    c = wood[2] if plank_seam else (wood[4] if x < 22 else wood[3])
                cart_bed[(x, y)] = c
            elif y == 20:
                # Top bevel lip of front wooden apron
                cart_bed[(x, y)] = wood[6] if x < 25 else wood[5]
            else:
                # Front face plank showing thickness and wood grain
                grain = ((x + y * 3) % 7 == 0)
                if y == 24:
                    c = wood[2] if x < 25 else wood[1]
                elif x < 23:
                    c = wood[5] if grain else wood[4]
                else:
                    c = wood[2] if grain else wood[3]
                cart_bed[(x, y)] = c
    blit_map(img, wrap_outline(cart_bed, wood[0], w, h))

    # Steel corner reinforcement brackets on front face
    brackets = {}
    for y in range(20, 25):
        for bx in (10, 11, 36, 37):
            if y == 20:
                c = steel[5] if bx < 20 else steel[4]
            elif y <= 22:
                c = steel[4] if bx in (10, 36) else steel[3]
            else:
                c = steel[2] if bx < 20 else steel[1]
            brackets[(bx, y)] = c
    blit_map(img, wrap_outline(brackets, steel[0], w, h))

    # 6. Leafy celery tops spread wide across the fan and over BOTH wheels
    leaf_fill = {}
    # Plume centers follow a broad arc draping right over left wheel (x=3..11) and right wheel (x=36..44)
    plumes = [
        (4.2, 14.8, 3.2, 2.4, -28),
        (6.8, 12.2, 3.6, 2.6, -22),
        (10.0, 9.8, 3.8, 2.7, -15),
        (14.0, 8.2, 4.0, 2.6, -8),
        (18.5, 7.3, 4.0, 2.5, -4),
        (23.5, 7.0, 4.2, 2.5, 0),
        (28.5, 7.3, 4.0, 2.5, 4),
        (33.0, 8.2, 4.0, 2.6, 8),
        (37.0, 9.8, 3.8, 2.7, 15),
        (40.2, 12.2, 3.6, 2.6, 22),
        (42.8, 14.8, 3.2, 2.4, 28),
        # Second inner tier of lush celery leaf clusters
        (8.2, 14.5, 3.4, 2.3, -18),
        (13.0, 11.5, 3.8, 2.5, -10),
        (18.5, 10.2, 4.0, 2.5, -3),
        (23.5, 9.8, 4.2, 2.5, 0),
        (28.5, 10.2, 4.0, 2.5, 3),
        (34.0, 11.5, 3.8, 2.5, 10),
        (38.8, 14.5, 3.4, 2.3, 18),
    ]

    for idx, (pcx, pcy, prx, pry, pang) in enumerate(plumes):
        for (x, y, ux, uy, d2) in rot_ellipse_coords(pcx, pcy, prx, pry, pang, w - 1, h - 1):
            if x < 2 or x > w - 3 or y < 5 or y > 17:
                continue
            # Serrated tri-lobed celery leaf notch pattern along outer rim
            theta = math.atan2(uy, ux)
            notch = 0.80 + 0.20 * math.cos(theta * 5.0 + idx * 1.1)
            if d2 > notch:
                continue
            # Combine local cluster volume + global top-left illumination
            glob_l = -0.35 * ((x - 23.5) / 21.0) - 0.35 * ((y - 11.0) / 6.5)
            loc_l = -0.55 * ux - 0.70 * uy
            val = loc_l * 0.72 + glob_l * 0.45
            if d2 > notch - 0.16 and uy > 0.15:
                c = foliage[2] if x < 30 else foliage[1]
            elif val > 0.56:
                c = foliage[6]
            elif val > 0.22:
                c = foliage[5]
            elif val > -0.12:
                c = foliage[4]
            elif val > -0.44:
                c = foliage[3]
            else:
                c = foliage[2] if x < 34 else foliage[1]
            leaf_fill[(x, y)] = c

    blit_map(img, wrap_outline(leaf_fill, foliage[0], w, h))

    # 7. Cast shadow from projecting celery stalks onto the cart's front wooden plank
    for x in range(14, 34):
        dx = abs(x - 23.5) / 10.0
        y_sh = int(round(24.5 - 1.8 * dx))
        for y in range(21, min(25, y_sh + 1)):
            set_px(img, x, y, wood[1] if y < y_sh else wood[0])

    # 8. Single broad fan of thick ribbed pale celery stalks projecting over the front
    # Defined from outermost pair inward to center hero stalk so inner stalks clasp cleanly in front
    stalk_specs = [
        (16.2, 21.6, 8.2, 14.5, 1.75, 1.45, -1.0),
        (30.8, 21.6, 38.8, 14.5, 1.75, 1.45, 1.0),
        (18.2, 22.6, 12.2, 12.0, 1.90, 1.60, -0.65),
        (28.8, 22.6, 34.8, 12.0, 1.90, 1.60, 0.65),
        (20.8, 23.5, 17.5, 10.5, 2.05, 1.75, -0.32),
        (26.2, 23.5, 29.5, 10.5, 2.05, 1.75, 0.32),
        (23.5, 24.2, 23.5, 10.0, 2.25, 1.85, 0.0),
    ]

    all_stalks = {}
    for bx, by, tx, ty, rb, rt, fan_pos in stalk_specs:
        for y in range(9, 26):
            for x in range(6, 42):
                d, u, sd = dist_to_segment(x, y, bx, by, tx, ty)
                rad = rb * (1.0 - u) + rt * u
                if d <= rad:
                    v = sd / max(0.5, rad)  # -1 left edge, +1 right edge of stalk
                    # Thick longitudinal celery ribs + pale blanched front heart
                    blanched = (u < 0.38)
                    if u < 0.12:
                        # Projecting cut U-shaped celery stalk ends hanging over front plank
                        c = midori[7] if abs(v) < 0.58 else midori[6]
                    elif v < -0.66:
                        # Left overlap/separation crease
                        c = midori[3] if fan_pos <= 0 else midori[2]
                    elif v < -0.14:
                        # Lit left raised rib ridge
                        if fan_pos > 0.5 and u > 0.55:
                            c = midori[6]
                        else:
                            c = midori[7]
                    elif v < 0.22:
                        # Central longitudinal rib groove
                        if blanched and fan_pos <= 0.35:
                            c = midori[6]
                        else:
                            c = midori[5] if fan_pos <= 0.4 else midori[4]
                    elif v < 0.66:
                        # Right raised rib ridge
                        if blanched and fan_pos <= 0.0:
                            c = midori[7]
                        elif fan_pos <= 0.35:
                            c = midori[6]
                        else:
                            c = midori[5]
                    else:
                        # Shaded right edge of stalk
                        c = midori[4] if fan_pos < 0.0 else midori[3]

                    # Upper petiole blend into leafy green canopy
                    if u > 0.88:
                        c = midori[4] if v < 0.2 else midori[3]
                    all_stalks[(x, y)] = c

    # Broad blanched clasping heart tying the base of the fan together at the front lip
    for y in range(19, 24):
        for x in range(17, 31):
            ux = (x - 23.5) / 6.8
            uy = (y - 21.0) / 2.6
            if ux * ux + uy * uy <= 1.0 and (x, y) not in all_stalks:
                all_stalks[(x, y)] = midori[7] if x < 24 else midori[6]

    # Skip dark outline only along the upper boundary where stalks merge directly into foliage
    def skip_stalk_top_into_leaves(nx, ny):
        return ny <= 14 and (nx, ny) in leaf_fill

    blit_map(img, wrap_outline(all_stalks, midori[0], w, h, skip_fn=skip_stalk_top_into_leaves))

    # Crisp feathered leaflet tips overlapping just onto the upper stalk junctions
    leaf_tufts = [
        (8, 13, foliage[5]), (9, 13, foliage[4]),
        (12, 11, foliage[6]), (13, 11, foliage[4]),
        (17, 10, foliage[5]), (18, 10, foliage[3]),
        (23, 9, foliage[6]), (24, 10, foliage[4]),
        (29, 10, foliage[5]), (30, 10, foliage[3]),
        (34, 11, foliage[5]), (35, 11, foliage[3]),
        (38, 13, foliage[4]), (39, 13, foliage[2]),
    ]
    for lx, ly, lc in leaf_tufts:
        set_px(img, lx, ly, lc)

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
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
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-fan-mushroom-basket", (32, 32), draw_fan_mushroom_basket()),
        ("fa-market-stuffed-pepper-pan", (32, 16), draw_stuffed_pepper_pan()),
        ("fa-market-rhubarb-free-rhubarb", (48, 32), draw_celery_handcart()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()