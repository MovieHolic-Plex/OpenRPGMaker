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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_ellipse_mask(w, h, cx, cy, rx, ry):
    pts = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def quad_bezier_points(p0, p1, p2, steps=80):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        pts.append((x, y, t))
    return pts


def tube_mask(w, h, p0, p1, p2, r0, r1, steps=90):
    curve = quad_bezier_points(p0, p1, p2, steps)
    pts = set()
    for y in range(h):
        for x in range(w):
            for cx, cy, t in curve:
                r = r0 + (r1 - r0) * t
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    pts.add((x, y))
                    break
    return pts


def mask_boundary(mask, w, h):
    b = set()
    for x, y in mask:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
                b.add((x, y))
                break
    return b


def draw_shadow_oval(img, cx, cy, rx, ry, outer_col, inner_col):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.48:
                set_px(img, x, y, inner_col)
            elif d <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    set_px(img, x, y, outer_col)


def draw_magnolia_petal_desk():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadows under branch legs and span
    draw_shadow_oval(img, 23.5, 27.2, 16.5, 2.1, PAL["pavement"][0], PAL["ink"][0])
    draw_shadow_oval(img, 6.8, 28.6, 4.2, 1.8, PAL["pavement"][0], PAL["ink"][0])
    draw_shadow_oval(img, 40.2, 28.6, 4.2, 1.8, PAL["pavement"][0], PAL["ink"][0])
    draw_shadow_oval(img, 11.5, 25.5, 3.0, 1.4, PAL["pavement"][0], PAL["ink"][0])
    draw_shadow_oval(img, 35.5, 25.5, 3.0, 1.4, PAL["pavement"][0], PAL["ink"][0])

    # 2. Recessed back branch legs & under-desk arched branch stretcher
    back_legs = set()
    back_legs |= tube_mask(w, h, (12.0, 18.0), (11.2, 22.0), (11.0, 25.5), 1.5, 1.2)
    back_legs |= tube_mask(w, h, (35.0, 18.0), (35.8, 22.0), (36.0, 25.5), 1.5, 1.2)
    back_legs |= tube_mask(w, h, (7.5, 23.2), (23.5, 19.6), (39.5, 23.2), 1.35, 1.35)
    back_legs |= tube_mask(w, h, (17.0, 21.5), (20.0, 22.8), (22.5, 23.2), 1.0, 0.8)
    back_b = mask_boundary(back_legs, w, h)
    for x, y in back_legs:
        if (x, y) in back_b:
            set_px(img, x, y, PAL["wood"][0])
        else:
            if y <= 21 and 13 <= x <= 33:
                set_px(img, x, y, PAL["wood"][4])
            elif x < 24:
                set_px(img, x, y, PAL["wood"][3])
            else:
                set_px(img, x, y, PAL["wood"][2])

    # Small sprouting green leaf buds on the branch stretcher
    for lx, ly in ((15, 20), (14, 21), (32, 20), (33, 21)):
        set_px(img, lx, ly, PAL["foliage"][0])
    set_px(img, 15, 21, PAL["foliage"][5])
    set_px(img, 32, 21, PAL["foliage"][4])

    # 3. Front organic branch legs with root toes
    left_leg = set()
    left_leg |= tube_mask(w, h, (9.5, 18.5), (6.8, 23.5), (6.0, 28.2), 1.9, 1.5)
    left_leg |= tube_mask(w, h, (6.2, 27.2), (4.8, 28.4), (3.8, 28.8), 1.2, 0.8)
    left_leg |= tube_mask(w, h, (6.5, 27.0), (7.8, 28.0), (8.6, 28.4), 1.1, 0.8)
    lb = mask_boundary(left_leg, w, h)
    for x, y in left_leg:
        if (x, y) in lb:
            set_px(img, x, y, PAL["wood"][0])
        else:
            # Left-lit organic bark shading
            if x <= 6:
                set_px(img, x, y, PAL["wood"][6] if y < 25 else PAL["wood"][5])
            elif x == 7:
                set_px(img, x, y, PAL["wood"][4])
            else:
                set_px(img, x, y, PAL["wood"][3])

    right_leg = set()
    right_leg |= tube_mask(w, h, (37.5, 18.5), (40.2, 23.5), (41.0, 28.2), 1.9, 1.5)
    right_leg |= tube_mask(w, h, (40.8, 27.2), (42.2, 28.4), (43.2, 28.8), 1.2, 0.8)
    right_leg |= tube_mask(w, h, (40.5, 27.0), (39.2, 28.0), (38.4, 28.4), 1.1, 0.8)
    rb = mask_boundary(right_leg, w, h)
    for x, y in right_leg:
        if (x, y) in rb:
            set_px(img, x, y, PAL["wood"][0])
        else:
            if x <= 39:
                set_px(img, x, y, PAL["wood"][5] if y < 24 else PAL["wood"][4])
            elif x == 40:
                set_px(img, x, y, PAL["wood"][3])
            else:
                set_px(img, x, y, PAL["wood"][2])

    # 4. Flat Ivory Magnolia Petal (lying flat as the 3/4 work surface + thick front lip)
    flat_petal = set()
    col_bounds = {}
    for x in range(3, 46):
        t = (x - 3) / 42.0
        yc = 14.3 - 0.5 * math.sin(math.pi * t) - 0.7 * (t ** 2.4)
        envelope = math.sin(math.pi * (t ** 0.82)) ** 0.68
        hh = 0.8 + 4.9 * envelope
        wave = 0.35 * math.sin(2.2 * math.pi * t)
        y_top = int(round(yc - hh * 0.92))
        y_lip = int(round(yc + hh * 0.88 + wave))
        thick = 3 if 0.10 < t < 0.90 else (2 if 0.04 < t < 0.96 else 1)
        y_bot = y_lip + thick
        col_bounds[x] = (y_top, y_lip, y_bot)
        for y in range(y_top, y_bot + 1):
            flat_petal.add((x, y))

    fp_b = mask_boundary(flat_petal, w, h)
    for x, y in flat_petal:
        y_top, y_lip, y_bot = col_bounds[x]
        if (x, y) in fp_b:
            set_px(img, x, y, PAL["cream"][0])
            continue

        if y > y_lip:
            # Thick 3D front face of the plush ivory petal
            dy = y - y_lip
            if dy == 1:
                if x < 20:
                    c = PAL["cream"][4]
                elif x < 34:
                    c = PAL["cream"][3]
                else:
                    c = PAL["cream"][2]
            else:
                if x < 18:
                    c = PAL["cream"][3]
                elif x < 31:
                    c = PAL["cream"][2]
                else:
                    c = PAL["cream"][1]
            # Subtle central magnolia petal cleft shadow on front edge
            if 24 <= x <= 26 and dy >= 1:
                c = PAL["cream"][2] if dy == 1 else PAL["cream"][1]
            set_px(img, x, y, c)
        elif y == y_lip:
            # Crisp upper catchlight of the rolled front petal lip
            if x < 28:
                set_px(img, x, y, PAL["cream"][6])
            elif x < 38:
                set_px(img, x, y, PAL["cream"][5])
            else:
                set_px(img, x, y, PAL["cream"][4])
        else:
            # 3/4 Top plane of the flat magnolia petal work surface
            if x <= 9:
                # Warm magnolia blush near the stem calyx
                set_px(img, x, y, PAL["kinari"][4] if (x + y) % 2 == 0 else PAL["kinari"][3])
            elif x <= 12 and 12 <= y <= 16:
                set_px(img, x, y, PAL["kinari"][5] if y <= 14 else PAL["kinari"][4])
            elif x < 31 and y <= y_lip - 2:
                set_px(img, x, y, PAL["cream"][6])
            elif x < 37:
                set_px(img, x, y, PAL["cream"][5])
            elif x < 42:
                set_px(img, x, y, PAL["cream"][4])
            else:
                set_px(img, x, y, PAL["cream"][3])

    # Delicate longitudinal petal veins across the flat desktop top plane
    for x in range(11, 41):
        t = (x - 11) / 30.0
        v_mid = int(round(14.6 - 0.8 * t))
        v_low = int(round(16.2 + 0.9 * math.sin(math.pi * t) - 0.7 * t))
        for vy in (v_mid, v_low):
            y_top, y_lip, _ = col_bounds[x]
            if y_top + 1 < vy < y_lip and (x, vy) not in fp_b:
                if x % 3 != 0:
                    set_px(img, x, vy, PAL["cream"][4] if x < 33 else PAL["cream"][3])

    # Ambient occlusion shadow on flat desktop right in front of the upright folded petal
    for x in range(9, 36):
        if (x, 13) in flat_petal and (x, 13) not in fp_b:
            set_px(img, x, 13, PAL["cream"][3] if x < 26 else PAL["cream"][2])
        if 11 <= x <= 34 and (x, 14) in flat_petal and (x, 14) not in fp_b:
            set_px(img, x, 14, PAL["cream"][4] if x < 28 else PAL["cream"][3])

    # 5. Upright Folded Ivory Magnolia Petal (back/left-center hood, y=1..13, x=7..37)
    up_petal = set()
    up_cols = {}
    for x in range(7, 38):
        u = (x - 22.0) / 15.5
        if abs(u) <= 1.0:
            arch = math.sqrt(max(0.0, 1.0 - u * u))
            y_top = int(round(10.5 - 9.5 * (arch ** 0.78)))
            y_bot = 12 if 9 <= x <= 35 else 11
            if x in (7, 37):
                y_top = max(y_top, 6)
                y_bot = 10
            if y_top <= y_bot:
                up_cols[x] = (y_top, y_bot)
                for y in range(y_top, y_bot + 1):
                    up_petal.add((x, y))

    up_b = mask_boundary(up_petal, w, h)
    for x, y in up_petal:
        y_top, y_bot = up_cols[x]
        if (x, y) in up_b:
            # Dark ivory ramp outline around folded upright petal
            set_px(img, x, y, PAL["cream"][0])
            continue

        # Thick forward-curled ivory top crest (3/4 top plane of folded petal) & rolled lateral wings
        if y <= y_top + 2:
            if x < 25:
                set_px(img, x, y, PAL["cream"][6])
            elif x < 31:
                set_px(img, x, y, PAL["cream"][5])
            else:
                set_px(img, x, y, PAL["cream"][4])
        elif y == y_top + 3:
            # Underside roll of the folded top crest
            set_px(img, x, y, PAL["cream"][3] if x < 26 else PAL["cream"][2])
        else:
            # Rolled left and right ivory petal wings framing the inner pocket
            if x <= 11:
                if x <= 9:
                    set_px(img, x, y, PAL["cream"][6] if y < 9 else PAL["cream"][5])
                else:
                    set_px(img, x, y, PAL["cream"][4])
            elif x >= 33:
                if x == 34:
                    set_px(img, x, y, PAL["cream"][5])
                elif x == 35:
                    set_px(img, x, y, PAL["cream"][3])
                else:
                    set_px(img, x, y, PAL["cream"][2])
            else:
                set_px(img, x, y, PAL["cream"][3])

    # 6. Exposed Green Inner Pocket inside the upright folded petal (x=11..33, y=5..12)
    pocket = set()
    p_cols = {}
    for x in range(11, 34):
        u = (x - 22.0) / 11.5
        arch = math.sqrt(max(0.0, 1.0 - u * u))
        py_top = int(round(8.2 - 3.2 * arch))
        py_bot = 12 if 12 <= x <= 32 else 11
        p_cols[x] = (py_top, py_bot)
        for y in range(py_top, py_bot + 1):
            pocket.add((x, y))

    pk_b = mask_boundary(pocket, w, h)
    for x, y in pocket:
        py_top, py_bot = p_cols[x]
        if (x, y) in pk_b:
            set_px(img, x, y, PAL["green"][0])
            continue

        # Curved pocket mouth dip (3/4 view looking slightly down into open green pocket)
        lip_y = 8 + (1 if 16 <= x <= 28 else 0)
        if y < lip_y - 1:
            # Upper green inner lining under the ivory petal fold
            set_px(img, x, y, PAL["green"][2] if x < 24 else PAL["green"][1])
        elif y == lip_y - 1:
            # Dark open pocket slot/mouth
            set_px(img, x, y, PAL["green"][0])
        elif y == lip_y:
            # Bright top-lit rolled green pocket rim
            if x < 23:
                set_px(img, x, y, PAL["green"][5])
            elif x < 29:
                set_px(img, x, y, PAL["green"][4])
            else:
                set_px(img, x, y, PAL["midori"][4])
        else:
            # Plump pleated green pocket pouch belly below the rim
            if x in (17, 22, 27):
                # Botanical pocket pleats
                set_px(img, x, y, PAL["green"][2] if y < 11 else PAL["green"][1])
            elif x in (18, 23) and y == lip_y + 1:
                set_px(img, x, y, PAL["midori"][6])
            elif y == py_bot - 1 or x >= 30:
                set_px(img, x, y, PAL["green"][2] if x < 27 else PAL["green"][1])
            elif x < 20 and y == lip_y + 1:
                set_px(img, x, y, PAL["green"][4])
            else:
                set_px(img, x, y, PAL["green"][3])

    # 7. Woody green sepal/calyx cup clasping the left stem base of both petals (x=3..8, y=11..17)
    calyx = set()
    calyx |= fill_ellipse_mask(w, h, 5.8, 14.2, 2.8, 3.0)
    calyx |= {(8, 13), (8, 15)}
    cb = mask_boundary(calyx, w, h)
    for x, y in calyx:
        if (x, y) in cb:
            set_px(img, x, y, PAL["moss"][0])
        else:
            if y <= 13:
                set_px(img, x, y, PAL["moss"][4])
            elif y <= 15:
                set_px(img, x, y, PAL["moss"][3])
            else:
                set_px(img, x, y, PAL["moss"][2])

    return img


def draw_droplet_mandolin():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the forked silverwood foot
    draw_shadow_oval(img, 16.0, 43.2, 12.2, 2.8, PAL["pavement"][0], PAL["ink"][0])

    # 2. Silverwood Foot Base (wide 3/4 oval root-pad sitting flat on ground, y=35..45, x=4..27)
    foot_base = set()
    for y in range(35, 46):
        for x in range(4, 28):
            # Top plane ellipse centered at (15.5, 39.5) rx=11.4, ry=4.2 + 2px front thickness
            d_top = ((x - 15.5) / 11.4) ** 2 + ((y - 39.5) / 4.2) ** 2
            d_bot = ((x - 15.5) / 11.4) ** 2 + ((y - 41.2) / 4.2) ** 2
            if d_top <= 1.0 or (y >= 39 and d_bot <= 1.0):
                # Subtle scalloped elven notch in front center edge
                if y == 45 and 14 <= x <= 17:
                    continue
                foot_base.add((x, y))

    fb_b = mask_boundary(foot_base, w, h)
    for x, y in foot_base:
        if (x, y) in fb_b:
            set_px(img, x, y, PAL["kawara"][0])
            continue
        d_top = ((x - 15.5) / 10.6) ** 2 + ((y - 39.3) / 3.4) ** 2
        if y >= 43 and d_top > 0.92:
            # Front 2px thickness bevel of silverwood foot
            if x < 13:
                set_px(img, x, y, PAL["kawara"][5])
            elif x < 20:
                set_px(img, x, y, PAL["kawara"][4])
            else:
                set_px(img, x, y, PAL["kawara"][2])
        else:
            # 3/4 Top plane of silverwood foot base
            if x < 12 and y < 41:
                set_px(img, x, y, PAL["coolwhite"][5])
            elif x < 17 and y < 42:
                set_px(img, x, y, PAL["coolwhite"][4])
            elif x < 22:
                set_px(img, x, y, PAL["coolwhite"][3] if y < 41 else PAL["kawara"][6])
            else:
                set_px(img, x, y, PAL["kawara"][5] if y < 41 else PAL["kawara"][4])

    # Cast shadow of the mandolin bowl onto the silverwood foot top plane
    for y in range(38, 43):
        for x in range(10, 22):
            if (x, y) in foot_base and (x, y) not in fb_b:
                if ((x - 16.0) / 5.8) ** 2 + ((y - 40.0) / 2.2) ** 2 <= 1.0:
                    set_px(img, x, y, PAL["kawara"][3] if x < 17 else PAL["kawara"][2])

    # 3. Pear-shaped Blue Mandolin Body (y=15..39, x=6..25)
    # Includes 3/4 vaulted top shoulder dome (y=15..21) + curved 3D right gourd side + front pear face
    body = set()
    body_rows = {}
    for y in range(15, 40):
        t = (y - 15) / 24.0
        # Classic droplet / pear profile: narrow top shoulder -> plump lower belly
        if t < 0.15:
            hw = 3.2 + 16.0 * t
        else:
            u = (t - 0.15) / 0.85
            hw = 5.6 + 4.3 * math.sin(math.pi * (u ** 0.72))
            if u > 0.72:
                hw *= math.sqrt(max(0.0, 1.0 - ((u - 0.72) / 0.30) ** 2)) + 0.18
        # Slight 3/4 shift: front face centered at 14.8, 3D gourd bowl extends +1.5px to right
        x_left = int(round(15.0 - hw * 0.92))
        x_right = int(round(15.6 + hw * 1.02))
        if y == 15:
            x_left, x_right = 13, 18
        if y == 39:
            x_left, x_right = 12, 19
        if x_left <= x_right:
            body_rows[y] = (x_left, x_right)
            for x in range(x_left, x_right + 1):
                body.add((x, y))

    body_b = mask_boundary(body, w, h)
    for x, y in body:
        xl, xr = body_rows[y]
        if (x, y) in body_b:
            set_px(img, x, y, PAL["blue"][0])
            continue

        # Soundboard front face boundary vs vaulted upper dome (y <= 19) & 3D right gourd bowl (x >= xr - 2)
        sb_top = 19 + (1 if abs(x - 14.5) > 3.5 else 0)
        sb_right = xr - (3 if 22 <= y <= 35 else 2)

        if y < sb_top:
            # 3/4 Vaulted top dome of the blue droplet bowl (clearly visible from above!)
            if x <= 14:
                set_px(img, x, y, PAL["glass"][6] if y <= 17 else PAL["blue"][5])
            elif x <= 18:
                set_px(img, x, y, PAL["blue"][5] if y <= 17 else PAL["blue"][4])
            else:
                set_px(img, x, y, PAL["blue"][3])
        elif y == sb_top and x <= sb_right:
            # Bright curved top rim binding separating top dome from front soundboard
            set_px(img, x, y, PAL["blue"][5] if x <= 17 else PAL["blue"][4])
        elif x > sb_right:
            # 3D curved right side wall of the blue gourd bowl with subtle lute ribs
            if (x + y // 3) % 2 == 0 and x == sb_right + 1:
                set_px(img, x, y, PAL["blue"][2])
            else:
                set_px(img, x, y, PAL["blue"][1])
        elif x == sb_right:
            # Soundboard right seam
            set_px(img, x, y, PAL["blue"][2])
        else:
            # Pear-shaped blue front soundboard face
            if x == xl + 1 and y < 33:
                # Top-left rim catchlight
                set_px(img, x, y, PAL["blue"][5])
            elif x <= 13 and y <= 28:
                set_px(img, x, y, PAL["blue"][4])
            elif y >= 35 or (x >= 18 and y >= 31):
                set_px(img, x, y, PAL["blue"][2])
            else:
                set_px(img, x, y, PAL["blue"][3])

    # Dark sound hole facing forward (centered around x=14.5, y=26.5) with elven silver rosette
    for y in range(23, 31):
        for x in range(11, 19):
            dist = math.hypot(x - 14.5, y - 26.5)
            if dist <= 1.9:
                set_px(img, x, y, PAL["ink"][0])
            elif dist <= 2.6:
                set_px(img, x, y, PAL["blue"][0])
            elif 2.75 <= dist <= 3.55:
                if (x + y) % 2 == 0:
                    set_px(img, x, y, PAL["coolwhite"][4] if x <= 14 else PAL["blue"][5])

    # Bridge & tailpiece on lower blue pear belly
    for x in range(11, 19):
        set_px(img, x, 34, PAL["darkwood"][1] if x >= 15 else PAL["darkwood"][3])
    for x in range(12, 18):
        set_px(img, x, 33, PAL["cream"][5] if 13 <= x <= 16 else PAL["darkwood"][4])
    set_px(img, 10, 34, PAL["darkwood"][0])
    set_px(img, 19, 34, PAL["darkwood"][0])
    for x in (14, 15):
        set_px(img, x, 37, PAL["coolwhite"][3])
        set_px(img, x, 38, PAL["kawara"][4])

    # 4. Short Neck (y=10..18, x=13..19) with 3D right side thickness
    for y in range(10, 19):
        set_px(img, 12, y, PAL["darkwood"][0])
        set_px(img, 19, y, PAL["kawara"][0])
        # Right 3D neck thickness in silverwood
        set_px(img, 18, y, PAL["kawara"][5] if y < 14 else PAL["kawara"][4])
        # Fretboard face
        for x in range(13, 18):
            if y == 11:
                # Ivory nut bar
                set_px(img, x, y, PAL["cream"][5] if x < 16 else PAL["cream"][3])
            elif y in (13, 15, 17):
                set_px(img, x, y, PAL["kawara"][4])
            else:
                set_px(img, x, y, PAL["darkwood"][2] if x < 16 else PAL["darkwood"][1])

    # Fine strings from nut (y=12) over dark sound hole to bridge (y=32)
    for y in range(12, 33):
        for sx in (14, 16):
            if 25 <= y <= 28:
                # Subtle dark glint so the dark sound hole stays unmistakably dark
                set_px(img, sx, y, PAL["ink"][2])
            elif y < 19:
                set_px(img, sx, y, PAL["coolwhite"][4])
            else:
                set_px(img, sx, y, PAL["blue"][5] if sx == 14 else PAL["coolwhite"][3])

    # 5. Broad Leaf-Shaped Peghead (y=1..11, x=9..22, tilted back showing broad 3/4 top plane)
    # Tuning pegs sticking out on left and right sides first
    for py in (4, 7):
        # Left pegs (x=7..9)
        set_px(img, 7, py, PAL["cream"][0])
        set_px(img, 8, py - 1, PAL["cream"][0])
        set_px(img, 8, py + 1, PAL["cream"][0])
        set_px(img, 8, py, PAL["cream"][6])
        set_px(img, 9, py, PAL["cream"][4])
        # Right pegs (x=22..24)
        set_px(img, 24, py, PAL["cream"][0])
        set_px(img, 23, py - 1, PAL["cream"][0])
        set_px(img, 23, py + 1, PAL["cream"][0])
        set_px(img, 23, py, PAL["cream"][4])
        set_px(img, 22, py, PAL["cream"][2])

    peghead = set()
    ph_rows = {
        1: (15, 16),
        2: (13, 18),
        3: (11, 20),
        4: (10, 21),
        5: (9, 22),
        6: (9, 22),
        7: (10, 21),
        8: (10, 21),
        9: (11, 20),
        10: (12, 19),
    }
    for y, (xl, xr) in ph_rows.items():
        for x in range(xl, xr + 1):
            peghead.add((x, y))

    ph_b = mask_boundary(peghead, w, h)
    for x, y in peghead:
        xl, xr = ph_rows[y]
        if (x, y) in ph_b:
            set_px(img, x, y, PAL["kawara"][0])
            continue
        # Right/lower bevel showing thick carved leaf peghead depth
        if x == xr - 1 or y == 9:
            set_px(img, x, y, PAL["kawara"][4] if x < 17 else PAL["kawara"][3])
        elif x in (15, 16) and 3 <= y <= 8:
            # Central elven emerald-teal leaf midrib inlay
            set_px(img, x, y, PAL["teal"][4] if x == 15 else PAL["teal"][2])
        elif (y == 5 and x in (13, 18)) or (y == 7 and x in (13, 18)):
            # Lateral leaf veins
            set_px(img, x, y, PAL["teal"][3])
        elif x <= 15:
            # Bright top-left lit silverwood leaf top plane
            set_px(img, x, y, PAL["coolwhite"][5] if y <= 6 else PAL["coolwhite"][4])
        else:
            set_px(img, x, y, PAL["coolwhite"][3] if y <= 5 else PAL["kawara"][6])

    # 6. Forked Silverwood Cradle Arms rising from central stem crotch (y=26..41)
    forks = set()
    # Left fork branch curving up around left lower pear flank + curled bud finial
    forks |= tube_mask(w, h, (13.5, 40.2), (6.5, 38.0), (4.6, 27.5), 1.65, 1.35)
    forks |= fill_ellipse_mask(w, h, 4.2, 27.0, 1.6, 1.5)
    # Right fork branch curving up around right lower gourd flank + curled bud finial
    forks |= tube_mask(w, h, (17.5, 40.2), (24.5, 38.0), (26.4, 27.5), 1.65, 1.35)
    forks |= fill_ellipse_mask(w, h, 26.8, 27.0, 1.6, 1.5)
    # Central U-crotch saddle under mandolin bottom
    forks |= tube_mask(w, h, (11.5, 39.2), (15.5, 41.2), (19.5, 39.2), 1.5, 1.5)

    fk_b = mask_boundary(forks, w, h)
    for x, y in forks:
        if (x, y) in fk_b:
            set_px(img, x, y, PAL["kawara"][0])
            continue
        if x < 11:
            # Left silverwood fork prong (top-left lit)
            if x <= 5 or y <= 28:
                set_px(img, x, y, PAL["coolwhite"][5])
            else:
                set_px(img, x, y, PAL["coolwhite"][4] if y < 36 else PAL["coolwhite"][3])
        elif x > 20:
            # Right silverwood fork prong (lit on inner/top edge, shaded on right)
            if y <= 27 or x <= 25:
                set_px(img, x, y, PAL["coolwhite"][4] if y < 33 else PAL["kawara"][6])
            else:
                set_px(img, x, y, PAL["kawara"][4] if y < 35 else PAL["kawara"][3])
        else:
            # Central fork crotch cradling bottom of mandolin
            set_px(img, x, y, PAL["coolwhite"][3] if x < 16 else PAL["kawara"][5])

    return img


def draw_silver_beech_cupboard():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft scalloped opaque contact shadow under the broad fan-shaped root feet
    draw_shadow_oval(img, 7.8, 43.6, 6.2, 2.5, PAL["pavement"][0], PAL["ink"][0])
    draw_shadow_oval(img, 23.2, 43.6, 6.2, 2.5, PAL["pavement"][0], PAL["ink"][0])
    draw_shadow_oval(img, 15.5, 42.6, 6.5, 2.2, PAL["pavement"][0], PAL["ink"][0])

    # 2. Broad Fan-Shaped Root Feet + Main Pale Silver-Beech Cupboard Silhouette
    cupboard = set()

    # Top plane & main cupboard body (y=2..39)
    for y in range(2, 40):
        if y == 2:
            xl, xr = 8, 23
        elif y == 3:
            xl, xr = 6, 25
        elif y <= 5:
            xl, xr = 5, 26
        else:
            xl, xr = 4, 27
        # Arched opening under center root bridge at y=39
        for x in range(xl, xr + 1):
            if y == 39 and 13 <= x <= 18:
                continue
            cupboard.add((x, y))

    # Broad fan-shaped root feet flaring radially at bottom (y=36..45, x=2..29)
    left_ribs = [
        ((7.2, 37.0), (4.2, 39.2), (2.5, 42.0), 1.7, 1.35),
        ((7.5, 37.2), (5.6, 40.8), (4.8, 43.8), 1.8, 1.45),
        ((8.2, 37.4), (8.2, 41.2), (8.4, 44.2), 1.8, 1.45),
        ((9.2, 37.5), (10.8, 40.5), (11.8, 43.0), 1.6, 1.30),
    ]
    right_ribs = [
        ((21.8, 37.5), (20.2, 40.5), (19.2, 43.0), 1.6, 1.30),
        ((22.8, 37.4), (22.8, 41.2), (22.6, 44.2), 1.8, 1.45),
        ((23.5, 37.2), (25.4, 40.8), (26.2, 43.8), 1.8, 1.45),
        ((23.8, 37.0), (26.8, 39.2), (28.5, 42.0), 1.7, 1.35),
    ]

    rib_centers = []
    for p0, p1, p2, r0, r1 in left_ribs + right_ribs:
        cupboard |= tube_mask(w, h, p0, p1, p2, r0, r1)
        rib_centers.append(quad_bezier_points(p0, p1, p2, 40))

    # Fan webbing connecting adjacent root ribs into broad fan-shaped feet
    for y in range(37, 44):
        for x in range(3, 13):
            if ((x - 7.5) / 5.2) ** 2 + ((y - 38.5) / 5.2) ** 2 <= 1.0:
                cupboard.add((x, y))
        for x in range(19, 29):
            if ((x - 23.5) / 5.2) ** 2 + ((y - 38.5) / 5.2) ** 2 <= 1.0:
                cupboard.add((x, y))

    cb_b = mask_boundary(cupboard, w, h)

    for x, y in cupboard:
        if (x, y) in cb_b:
            set_px(img, x, y, PAL["stone"][0])
            continue

        # Bowed front cornice line separating 3/4 top plane from front face
        bow = 1 if 9 <= x <= 22 else 0
        top_edge_y = 12 + bow

        if y < top_edge_y:
            # 3/4 Top plane of the pale silver-beech cupboard (y=3..12, ~27% top height!)
            if x <= 19 and y <= 10:
                c = PAL["concrete"][6]
            elif x <= 23:
                c = PAL["stone"][6]
            else:
                c = PAL["stone"][5]
            # Subtle organic silver-beech woodgrain arcs on top plane
            if (y == 5 and 9 <= x <= 20) or (y == 8 and 7 <= x <= 18) or (y == 10 and 12 <= x <= 23):
                if x % 4 != 0:
                    c = PAL["stone"][5] if x <= 19 else PAL["stone"][4]
            set_px(img, x, y, c)
        elif y == top_edge_y:
            # Bright front bullnose catchlight of the bowed cupboard top
            if x <= 16:
                set_px(img, x, y, PAL["cream"][6])
            elif x <= 23:
                set_px(img, x, y, PAL["concrete"][6])
            else:
                set_px(img, x, y, PAL["stone"][5])
        elif y <= 14 + bow:
            # Sculpted upper beech brow molding above open shelf
            if x <= 14:
                set_px(img, x, y, PAL["stone"][6] if y == top_edge_y + 1 else PAL["stone"][5])
            elif x <= 22:
                set_px(img, x, y, PAL["stone"][5] if y == top_edge_y + 1 else PAL["stone"][4])
            else:
                set_px(img, x, y, PAL["stone"][3])
        elif y >= 37:
            # Broad fan-shaped root feet: compute distance to nearest root rib ridge crest!
            min_d = 99.0
            for pts in rib_centers:
                for cx, cy, _ in pts:
                    d = math.hypot(x - cx, y - cy)
                    if d < min_d:
                        min_d = d
            is_left_fan = x < 16
            if min_d <= 0.68:
                # Raised 3/4 top ridge of each fanning root lobe
                set_px(img, x, y, PAL["concrete"][6] if is_left_fan else PAL["stone"][5])
            elif min_d <= 1.15:
                set_px(img, x, y, PAL["stone"][6] if is_left_fan else PAL["stone"][4])
            else:
                # Radial fan valley / flute crease between root toes
                set_px(img, x, y, PAL["stone"][3] if is_left_fan else PAL["stone"][2])
        else:
            # Left and right pale silver-beech side trunks (stiles) & shelf divider
            if x <= 6:
                c = PAL["concrete"][6] if x == 5 else PAL["stone"][5]
                if y in (19, 31) and x == 5:
                    c = PAL["stone"][4]  # Silver-beech bark lenticel fleck
                set_px(img, x, y, c)
            elif x >= 25:
                c = PAL["stone"][4] if x == 25 else PAL["stone"][3]
                if y in (22, 33) and x == 26:
                    c = PAL["stone"][2]
                set_px(img, x, y, c)
            else:
                set_px(img, x, y, PAL["stone"][5] if x < 16 else PAL["stone"][4])

    # 3. Open Upper Shelf Alcove (x=7..24, y=15..27) + 4 Cream Plates Standing on Edge
    for y in range(15, 28):
        for x in range(7, 25):
            # Rounded upper elven arch corners at y=15
            if y == 15 and x in (7, 8, 23, 24):
                set_px(img, x, y, PAL["stone"][2])
                continue
            if y <= 16:
                # Deep top overhang shadow inside open shelf
                set_px(img, x, y, PAL["wood"][1])
            elif y <= 23:
                # Shadowed cupboard back wall (plus 3/4 visible left inner wall at x=7..8)
                if x <= 8:
                    set_px(img, x, y, PAL["stone"][2])
                else:
                    set_px(img, x, y, PAL["stone"][1] if x < 18 else PAL["wood"][1])
            elif y <= 26:
                # Visible 3/4 horizontal shelf floor plane inside open cupboard
                set_px(img, x, y, PAL["stone"][4] if x < 16 else PAL["stone"][3])
            else:
                # Bowed shelf front divider edge (y=27)
                bow = 1 if 10 <= x <= 21 else 0
                set_px(img, x, y, PAL["concrete"][6] if (bow == 0 and x < 16) else PAL["stone"][5])

    # 4 Cream plates standing vertically on edge in rack slots (angled slightly in 3/4 view)
    plate_specs = [
        (8, 17, 25),   # Left medium cream plate
        (12, 16, 25),  # Center-left tall cream dinner plate
        (16, 16, 25),  # Center-right tall cream dinner plate
        (20, 17, 25),  # Right medium cream plate
    ]
    for px0, py0, py1 in plate_specs:
        for y in range(py0, py1 + 1):
            if y == py0:
                # Rounded circular top edge of standing plate
                set_px(img, px0 + 1, y, PAL["cream"][6])
                set_px(img, px0 + 2, y, PAL["cream"][4])
            elif y == py1:
                # Rounded bottom edge resting in shelf rack groove
                set_px(img, px0 + 1, y, PAL["cream"][4])
                set_px(img, px0 + 2, y, PAL["cream"][2])
                set_px(img, px0 + 3, y, PAL["cream"][0])
            else:
                # Left/front upright rim highlight
                set_px(img, px0, y, PAL["cream"][6] if y <= py0 + 4 else PAL["cream"][5])
                # Concave dish well visible in 3/4 angle
                if py0 + 2 <= y <= py1 - 2:
                    set_px(img, px0 + 1, y, PAL["cream"][3])
                    set_px(img, px0 + 2, y, PAL["cream"][4] if y <= py0 + 4 else PAL["cream"][5])
                else:
                    set_px(img, px0 + 1, y, PAL["cream"][5])
                    set_px(img, px0 + 2, y, PAL["cream"][4])
                # Crisp dark separation slot / back rim of standing plate
                set_px(img, px0 + 3, y, PAL["cream"][0])

    # Shelf front divider bar below open shelf (y=27..28, bowed +1px in center)
    for x in range(6, 26):
        bow = 1 if 10 <= x <= 21 else 0
        sy = 27 + bow
        set_px(img, x, sy, PAL["concrete"][6] if x < 17 else PAL["stone"][5])

    # 4. Curved Green Drawer Below (x=6..25, bowed +1px forward across x=10..21)
    for x in range(6, 26):
        bow = 1 if 10 <= x <= 21 else 0
        dy_top = 28 + bow
        dy_bot = 36 + bow
        for y in range(dy_top, dy_bot + 1):
            if x in (6, 25) or y in (dy_top, dy_bot):
                # Material-locked dark green outline of curved drawer
                set_px(img, x, y, PAL["green"][0])
                continue

            ry = y - dy_top  # 1..7 inside drawer face
            if ry == 1:
                # Curved top bevel highlight of bow-fronted green drawer
                if x <= 16:
                    set_px(img, x, y, PAL["green"][5])
                elif x <= 21:
                    set_px(img, x, y, PAL["green"][4])
                else:
                    set_px(img, x, y, PAL["midori"][4])
            elif ry == 7:
                # Lower curve roll shadow
                set_px(img, x, y, PAL["green"][2] if x <= 16 else PAL["green"][1])
            else:
                # Cylindrical horizontal shading across the curved green drawer front
                if 8 <= x <= 13 and ry in (2, 3):
                    c = PAL["green"][4]
                elif x <= 18:
                    c = PAL["green"][3]
                elif x <= 21:
                    c = PAL["midori"][3] if ry == 2 else PAL["green"][2]
                else:
                    c = PAL["green"][1]
                # Subtle carved elven arch inset line on drawer face
                if ry == 5 and 9 <= x <= 22 and x not in (15, 16):
                    c = PAL["green"][2] if x <= 18 else PAL["green"][1]
                set_px(img, x, y, c)

    # Golden-wood leaf/seed drawer pull knob centered on curved green drawer
    set_px(img, 15, 32, PAL["yellow"][5])
    set_px(img, 16, 32, PAL["yellow"][4])
    set_px(img, 15, 33, PAL["yellow"][3])
    set_px(img, 16, 33, PAL["yellow"][1])
    set_px(img, 16, 34, PAL["green"][0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at pixel index {idx}"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-magnolia-petal-desk", (48, 32), draw_magnolia_petal_desk),
        ("fa-elven-droplet-mandolin", (32, 48), draw_droplet_mandolin),
        ("fa-elven-silver-beech-cupboard", (32, 48), draw_silver_beech_cupboard),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()