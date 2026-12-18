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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def new_layer(w=48, h=32):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def put(img, x, y, color):
    ix, iy = int(x), int(y)
    if 0 <= ix < img.width and 0 <= iy < img.height:
        img.putpixel((ix, iy), color)


def paste_opaque(dst, src):
    w, h = dst.size
    sp = src.load()
    dp = dst.load()
    for y in range(h):
        for x in range(w):
            px = sp[x, y]
            if px[3] == 255:
                dp[x, y] = px


def apply_inner_outline(layer, outline_color):
    w, h = layer.size
    px = layer.load()
    to_outline = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 255:
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if nx < 0 or nx >= w or ny < 0 or ny >= h or px[nx, ny][3] == 0:
                        to_outline.append((x, y))
                        break
    for x, y in to_outline:
        px[x, y] = outline_color
    return layer


def draw_shaded_tube(layer, x0, y0, x1, y1, radius, ramp, bow_y=0.0):
    w, h = layer.size
    px = layer.load()
    steps = 48
    pts = []
    for i in range(steps + 1):
        t = i / steps
        bx = (1 - t) * x0 + t * x1
        by = (1 - t) * y0 + t * y1 + 4.0 * t * (1.0 - t) * bow_y
        pts.append((bx, by))

    dx, dy = x1 - x0, y1 - y0
    length = max(1e-5, math.hypot(dx, dy))
    nx, ny = dy / length, -dx / length
    if ny > 0:
        nx, ny = -nx, -ny
    if ny == 0 and nx > 0:
        nx = -nx

    xmin = max(0, int(min(x0, x1) - radius - 3))
    xmax = min(w - 1, int(max(x0, x1) + radius + 3))
    ymin = max(0, int(min(y0, y1) - abs(bow_y) - radius - 3))
    ymax = min(h - 1, int(max(y0, y1) + abs(bow_y) + radius + 3))

    n_shades = len(ramp)
    for py in range(ymin, ymax + 1):
        for px_i in range(xmin, xmax + 1):
            best_d2 = 1e9
            best_pt = pts[0]
            for bx, by in pts:
                d2 = (px_i - bx) ** 2 + (py - by) ** 2
                if d2 < best_d2:
                    best_d2 = d2
                    best_pt = (bx, by)
            dist = math.sqrt(best_d2)
            if dist <= radius:
                lit = ((px_i - best_pt[0]) * nx + (py - best_pt[1]) * ny) / max(0.5, radius)
                if lit > 0.22:
                    idx = min(n_shades - 1, n_shades - 2 + (1 if lit > 0.55 else 0))
                elif lit > -0.25:
                    idx = max(1, (n_shades * 3) // 5)
                else:
                    idx = max(1, n_shades // 3)
                px[px_i, py] = ramp[idx]


def draw_shadow_oval(img, cx, cy, rx, ry):
    p_out = PAL["pavement"][0]
    p_in = PAL["asphalt"][0]
    for y in range(max(0, int(cy - ry - 1)), min(img.height, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(img.width, int(cx + rx + 2))):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d <= 0.68:
                put(img, x, y, p_in)
            elif d <= 1.0:
                if img.getpixel((x, y)) != p_in:
                    put(img, x, y, p_out)


def build_maple_seed_iron_board():
    img = new_layer(48, 32)

    # Soft opaque contact shadow beneath the crossed twig stand
    draw_shadow_oval(img, 12.0, 27.3, 5.2, 2.0)
    draw_shadow_oval(img, 33.5, 27.3, 5.2, 2.0)
    draw_shadow_oval(img, 22.8, 27.5, 9.5, 1.4)

    # Back pair of crossed twig legs + depth ground skids
    back_legs = new_layer(48, 32)
    draw_shaded_tube(back_legs, 13.5, 13.5, 32.5, 24.5, 1.18, PAL["darkwood"], bow_y=-0.5)
    draw_shaded_tube(back_legs, 31.5, 13.5, 12.5, 24.5, 1.18, PAL["darkwood"], bow_y=-0.4)
    draw_shaded_tube(back_legs, 9.5, 27.5, 12.5, 24.5, 1.12, PAL["darkwood"])
    draw_shaded_tube(back_legs, 35.5, 27.5, 32.5, 24.5, 1.12, PAL["darkwood"])
    apply_inner_outline(back_legs, PAL["darkwood"][0])
    paste_opaque(img, back_legs)

    # Front twig leg 1 (under-crossing)
    f_leg1 = new_layer(48, 32)
    draw_shaded_tube(f_leg1, 11.5, 14.5, 35.5, 27.5, 1.48, PAL["wood"], bow_y=-0.6)
    draw_shaded_tube(f_leg1, 30.8, 25.0, 33.2, 23.2, 0.95, PAL["wood"])
    apply_inner_outline(f_leg1, PAL["wood"][0])
    # Bark texture spots on leg 1
    for kx, ky, sh in ((16, 17, 6), (27, 23, 5), (32, 26, 4)):
        put(f_leg1, kx, ky, PAL["wood"][sh])
    paste_opaque(img, f_leg1)

    # Front twig leg 2 (over-crossing)
    f_leg2 = new_layer(48, 32)
    draw_shaded_tube(f_leg2, 33.5, 14.5, 9.5, 27.5, 1.48, PAL["wood"], bow_y=-0.6)
    draw_shaded_tube(f_leg2, 14.2, 25.0, 11.8, 23.2, 0.95, PAL["wood"])
    apply_inner_outline(f_leg2, PAL["wood"][0])
    for kx, ky, sh in ((29, 17, 6), (18, 22, 6), (13, 26, 5)):
        put(f_leg2, kx, ky, PAL["wood"][sh])
    paste_opaque(img, f_leg2)

    # Tiny moss buds on twig offshoots and twine lashing at the X-pivot
    put(img, 11, 22, PAL["moss"][3])
    put(img, 34, 22, PAL["moss"][3])
    lashing = [
        (22, 19, PAL["straw"][0]), (23, 19, PAL["straw"][0]),
        (21, 20, PAL["straw"][0]), (22, 20, PAL["straw"][5]), (23, 20, PAL["straw"][4]), (24, 20, PAL["straw"][0]),
        (21, 21, PAL["straw"][0]), (22, 21, PAL["straw"][3]), (23, 21, PAL["straw"][2]), (24, 21, PAL["straw"][0]),
        (22, 22, PAL["straw"][0]), (23, 22, PAL["straw"][0]),
    ]
    for lx, ly, col in lashing:
        put(img, lx, ly, col)

    # Golden maple seed wing forming the tapered ironing board
    wing = new_layer(48, 32)
    yel = PAL["yellow"]
    org = PAL["orange"]
    strw = PAL["straw"]

    bounds = {}
    for x in range(2, 38):
        t = (x - 2) / 35.0
        pinch = 1.0 - 0.14 * (max(0.0, (t - 0.76) / 0.24) ** 2)
        half_w = 0.85 + 4.45 * (t ** 0.50) * pinch
        y_mid = 9.7 - 0.85 * math.sin(t * math.pi * 0.88)
        y_top = int(round(y_mid - half_w))
        y_deck_bot = int(round(y_mid + half_w))
        thick = 1 if x < 5 else 2
        y_front_bot = y_deck_bot + thick
        bounds[x] = (y_top, y_deck_bot, y_front_bot)

        for y in range(y_top, y_front_bot + 1):
            if y == y_top + 1:
                # Thick woody leading rib along upper back edge of samara wing
                put(wing, x, y, yel[5] if x < 29 else yel[4])
            elif y == y_top + 2 and x > 10:
                put(wing, x, y, yel[3] if x < 26 else org[3])
            elif y < y_deck_bot:
                # Flat golden top ironing surface
                vy = (y - y_top) / max(1.0, y_deck_bot - y_top)
                if x > 32:
                    col = org[4] if vy < 0.55 else org[3]
                elif x > 27:
                    col = yel[4] if vy < 0.5 else yel[3]
                elif x < 14 and vy < 0.65:
                    col = yel[5]
                else:
                    col = yel[4] if (vy < 0.58 - 0.15 * t) else yel[3]
                put(wing, x, y, col)
            elif y == y_deck_bot:
                # Top-to-front crisp rim bevel highlight
                put(wing, x, y, yel[4] if x < 22 else (yel[3] if x < 31 else org[3]))
            else:
                # 3/4 front vertical board thickness
                put(wing, x, y, yel[2] if x < 18 else (yel[1] if x < 31 else org[1]))

    # Branching samara veins fanning across the ironing surface from the seed base
    vein_paths = [
        (35, 7.2, 8, 9.2),
        (35, 8.0, 13, 11.4),
        (35, 8.8, 19, 12.6),
        (35, 9.6, 25, 13.0),
        (35, 10.4, 30, 13.0),
    ]
    for vx0, vy0, vx1, vy1 in vein_paths:
        steps = abs(vx0 - vx1) * 2
        for i in range(steps + 1):
            u = i / max(1, steps)
            vx = int(round((1 - u) * vx0 + u * vx1))
            vy = int(round((1 - u) * vy0 + u * vy1 + 0.55 * math.sin(u * math.pi)))
            if vx in bounds:
                yt, ydb, _ = bounds[vx]
                if yt + 2 < vy < ydb:
                    put(wing, vx, vy, strw[3] if u > 0.45 else yel[2])
                    if vy - 1 > yt + 1 and u > 0.25 and (vx + vy) % 2 == 0:
                        put(wing, vx, vy - 1, yel[5])

    apply_inner_outline(wing, yel[0])
    paste_opaque(img, wing)

    # Round seed bulge (nutlet) projecting beyond the broad end on the right
    bulge = new_layer(48, 32)
    cx, cy = 40.2, 10.2
    rx, ry = 5.1, 5.7
    lx, ly, lz = -0.55, -0.60, 0.58
    for y in range(4, 18):
        for x in range(35, 47):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                nz = math.sqrt(max(0.0, 1.0 - r2))
                angle = math.atan2(ny, nx)
                wrinkle = 0.08 * math.sin(angle * 5.0 + 0.5) * (1.0 - nz * 0.4)
                dot = nx * lx + ny * ly + nz * lz + wrinkle
                if dot > 0.74:
                    col = yel[5]
                elif dot > 0.52:
                    col = org[5]
                elif dot > 0.26:
                    col = org[4]
                elif dot > 0.0:
                    col = org[3]
                elif dot > -0.26:
                    col = org[2]
                else:
                    col = org[1]
                put(bulge, x, y, col)

    # Tiny botanical pedicel tip at far right of seed bulge
    put(bulge, 45, 8, org[2])
    put(bulge, 46, 7, org[0])
    put(bulge, 45, 7, org[3])

    apply_inner_outline(bulge, org[0])

    # Blend fibrous root transition where seed bulge grows into the golden wing
    for y, col in ((7, org[3]), (8, org[4]), (9, org[3]), (10, org[3]), (11, org[2]), (12, org[2])):
        put(bulge, 35, y, col)
    for dx, dy, col in ((-1, 7, org[4]), (-1, 9, yel[3]), (-2, 8, yel[4]), (-1, 11, org[2])):
        put(bulge, 35 + dx, dy, col)

    paste_opaque(img, bulge)
    return img


def draw_curled_runner_pattern(img, x_origin, y_origin, flip_x=False):
    cha = PAL["cha"]
    # 18x10 crisp hand-pixeled curled runner with outer scroll, struts, and inner curl
    rows = [
        "..000.............",
        ".07760.00.....00..",
        "075.05040....040..",
        "060.00040....030..",
        "065...040....0300.",
        ".054..040...030650",
        "..0540040000300040",
        "...06665555544430.",
        "....000000000000..",
    ]
    cmap = {
        "0": cha[0],
        "3": cha[3],
        "4": cha[4],
        "5": cha[5],
        "6": cha[6],
        "7": cha[7],
    }
    h = len(rows)
    w = len(rows[0])
    for ry in range(h):
        for rx in range(w):
            ch = rows[ry][rx]
            if ch == ".":
                continue
            px = (w - 1 - rx) if flip_x else rx
            col = cmap[ch]
            if flip_x and ch in ("6", "7") and rx < 5:
                # Adjust highlight slightly on right-side outer scroll for top-left lighting
                col = cha[5] if ch == "6" else cha[6]
            put(img, x_origin + px, y_origin + ry, col)


def build_snap_pea_spectacles_bench():
    img = new_layer(48, 32)

    # Grounded soft opaque contact shadows under the two curled runners
    draw_shadow_oval(img, 14.0, 27.6, 7.6, 2.0)
    draw_shadow_oval(img, 33.5, 27.6, 7.6, 2.0)
    draw_shadow_oval(img, 23.8, 27.8, 5.0, 1.2)

    # Back-side runner skids for 3/4 top-down depth
    cha = PAL["cha"]
    for bx in range(10, 20):
        put(img, bx, 23, cha[0])
        put(img, bx, 24, cha[2] if bx < 16 else cha[1])
        put(img, bx, 25, cha[0])
    for bx in range(28, 38):
        put(img, bx, 23, cha[0])
        put(img, bx, 24, cha[2] if bx < 33 else cha[1])
        put(img, bx, 25, cha[0])

    # Two foreground curled runners (left and right)
    draw_curled_runner_pattern(img, 4, 20, flip_x=False)
    draw_curled_runner_pattern(img, 26, 20, flip_x=True)

    # Open green pea pod bath + pale oval water surface between pointed ends
    pod = new_layer(48, 32)
    fol = PAL["foliage"]
    grn = PAL["green"]
    gls = PAL["glass"]
    cw = PAL["coolwhite"]
    wht = PAL["white"]

    pod_cols = {}
    for x in range(2, 46):
        u = (x - 23.5) / 21.5
        prof = max(0.0, 1.0 - u * u) ** 0.72
        lift = 2.5 * (u * u)
        y_back = int(round(4.6 + 6.1 * (1.0 - prof) - lift * 0.55))
        y_front = int(round(14.6 - 3.9 * (1.0 - prof) - lift * 0.55))
        swell = 0.55 * math.cos((x - 23.5) * math.pi / 3.6) * (prof ** 1.5)
        y_bot = int(round(22.4 - 11.7 * (1.0 - prof) - lift * 0.55 + swell))
        y_front = max(y_back, y_front)
        y_bot = max(y_front + (0 if abs(u) > 0.96 else 1), y_bot)
        pod_cols[x] = (y_back, y_front, y_bot)

        for y in range(y_back, y_bot + 1):
            if y == y_back + 1 and y < y_front:
                # Split upper/back pod rim
                put(pod, x, y, fol[6] if x < 20 else (fol[5] if x < 35 else fol[4]))
            elif y < y_front:
                # Inner open green pod trough tapering into both pointed ends
                alcove = ((x - 5) % 7 == 0)
                if y == y_back + 2:
                    put(pod, x, y, grn[2] if alcove else grn[3])
                else:
                    put(pod, x, y, grn[3] if alcove else grn[4])
            elif y == y_front:
                # Bright split front rim of open snap-pea pod
                put(pod, x, y, fol[6] if x < 29 else (fol[5] if x < 40 else fol[4]))
            else:
                # Plump 3/4 front face of green pea pod
                vf = (y - y_front) / max(1.0, y_bot - y_front)
                hf = (x - 2) / 43.0
                pea_bump = 0.14 * math.sin((x - 7.5) * math.pi / 3.6) * math.sin(vf * math.pi)
                shade_val = 1.0 - 0.72 * vf - 0.24 * hf + pea_bump
                if shade_val > 0.86:
                    col = fol[6]
                elif shade_val > 0.64:
                    col = fol[5]
                elif shade_val > 0.42:
                    col = fol[4]
                elif shade_val > 0.22:
                    col = fol[3]
                else:
                    col = fol[2] if vf < 0.86 else fol[1]
                put(pod, x, y, col)

    # Pale oval water surface nestled between the pointed ends (x=8..39)
    wcx, wcy = 23.5, 10.6
    wrx, wry = 16.2, 3.5
    for x in range(7, 41):
        y_back, y_front, _ = pod_cols[x]
        for y in range(y_back + 2, y_front):
            enx = (x - wcx) / wrx
            eny = (y - wcy) / wry
            er = math.hypot(enx, eny)
            if er <= 1.0:
                at_wall = (y == y_back + 2) or (y == y_front - 1) or (er > 0.86)
                if at_wall:
                    col = gls[4] if (y == y_back + 2 or enx < -0.65) else gls[5]
                elif er > 0.66:
                    col = gls[6]
                elif 0.43 <= er <= 0.55 and eny < 0.45:
                    col = cw[5]
                else:
                    col = cw[4]
                put(pod, x, y, col)
                if y == y_front - 1 and y_front < pod_cols[x][2]:
                    # Crisp dark green inner lip line right along front water margin
                    put(pod, x, y_front, fol[5] if x < 30 else fol[4])

    # Crisp specular water surface ripples and pale sheen streaks
    for sx in range(13, 22):
        put(pod, sx, 9, wht[6] if sx < 19 else cw[5])
    for sx in range(25, 32):
        put(pod, sx, 11, wht[6] if sx < 29 else cw[5])
    for sx in range(17, 24):
        put(pod, sx, 12, cw[5])

    # Specular plump pea-swell highlights on upper-left front hull
    for hx in (12, 19, 26):
        put(pod, hx, 16, fol[6])
        put(pod, hx + 1, 16, fol[6])

    apply_inner_outline(pod, fol[0])
    # Tiny crisp green calyx tip at left pointed end
    put(pod, 1, 8, fol[0])
    put(pod, 2, 8, fol[4])
    put(pod, 1, 9, fol[0])

    paste_opaque(img, pod)
    return img


def draw_button_wheel(cx, cy, rx, ry, full_detail=True):
    layer = new_layer(48, 32)
    crm = PAL["cream"]

    # Slight 1px 3D button thickness offset to bottom-right
    for y in range(int(cy - ry - 1), int(cy + ry + 3)):
        for x in range(int(cx - rx - 1), int(cx + rx + 3)):
            d_back = math.hypot((x - (cx + 0.7)) / rx, (y - (cy + 0.5)) / ry)
            if d_back <= 1.0:
                put(layer, x, y, crm[1])

    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r = math.hypot(nx, ny)
            if r <= 1.0:
                if r >= 0.64:
                    # Raised outer sewing-button rim (bright top-left)
                    lit = -0.65 * nx - 0.75 * ny
                    if lit > 0.45:
                        col = crm[6]
                    elif lit > 0.0:
                        col = crm[5]
                    elif lit > -0.45:
                        col = crm[4]
                    else:
                        col = crm[3]
                else:
                    # Concave inner button dish (inverted rim shadow + lower-right catchlight)
                    lit = 0.55 * nx + 0.65 * ny
                    if lit < -0.18:
                        col = crm[2]
                    elif lit < 0.22:
                        col = crm[3]
                    else:
                        col = crm[4]
                put(layer, x, y, col)

    apply_inner_outline(layer, crm[0])

    # Classic 4 sewing-button holes (2x2)
    icx, icy = int(round(cx)), int(round(cy))
    holes = [(icx - 1, icy - 1), (icx + 1, icy - 1)]
    if full_detail:
        holes.extend([(icx - 1, icy + 1), (icx + 1, icy + 1)])
    for hx, hy in holes:
        put(layer, hx, hy, crm[0])
    if full_detail:
        put(layer, icx, icy, PAL["red"][3])

    return layer


def build_cotton_reel_road_roller():
    img = new_layer(48, 32)

    # Soft opaque ground contact shadows under reel roller, squat cart, and rear button wheels
    draw_shadow_oval(img, 9.2, 27.2, 6.8, 2.2)
    draw_shadow_oval(img, 19.5, 27.0, 5.5, 1.5)
    draw_shadow_oval(img, 28.5, 27.6, 6.2, 2.1)

    # Back steel roller yoke arm connecting cart rear-side to back of sewing reel
    back_yoke = new_layer(48, 32)
    draw_shaded_tube(back_yoke, 13.0, 9.0, 18.5, 10.5, 1.25, PAL["steel"])
    apply_inner_outline(back_yoke, PAL["steel"][0])
    paste_opaque(img, back_yoke)

    # Far (back-side) button wheel peeking clearly behind the squat pushcart
    far_wheel = draw_button_wheel(28.0, 9.8, 5.0, 4.8, full_detail=False)
    paste_opaque(img, far_wheel)

    # Broad Wooden Sewing Reel Front Roller (3 sculpted sub-layers: far flange, barrel, near flange)
    cdr = PAL["cedar"]
    flw = PAL["floorwood"]
    crm = PAL["cream"]

    # 1) Far wooden spool flange (x=2..16, y=4..14)
    far_flange = new_layer(48, 32)
    fcx, fcy, frx, fry = 9.0, 9.2, 7.0, 4.9
    for y in range(4, 15):
        for x in range(2, 17):
            d_top = math.hypot((x - fcx) / frx, (y - (fcy - 1.1)) / fry)
            d_bot = math.hypot((x - fcx) / frx, (y - fcy) / fry)
            if d_top <= 1.0 or d_bot <= 1.0:
                nx = (x - fcx) / frx
                if d_bot > 0.85 and y < fcy:
                    # Top bevel rim of far wooden flange
                    col = cdr[6] if nx < -0.1 else (cdr[5] if nx < 0.45 else cdr[4])
                else:
                    col = cdr[4] if nx < 0.0 else (cdr[3] if nx < 0.5 else cdr[2])
                put(far_flange, x, y, col)
    apply_inner_outline(far_flange, cdr[0])
    paste_opaque(img, far_flange)

    # 2) Recessed broad wooden spool barrel with residual cotton thread band (x=4..14, y=7..19)
    barrel = new_layer(48, 32)
    bcx, brx, bry = 9.0, 5.2, 3.2
    for x in range(4, 15):
        nx = (x - bcx) / brx
        if abs(nx) <= 1.0:
            arch = bry * math.sqrt(max(0.0, 1.0 - nx * nx))
            y_top_b = int(round(9.8 - arch))
            y_bot_b = int(round(18.5 + arch * 0.4))
            for y in range(y_top_b, y_bot_b + 1):
                y_curve = y + arch * 0.65
                is_thread = (12.8 <= y_curve <= 15.0)
                if x == 4 or x == 14:
                    put(barrel, x, y, cdr[0])
                elif y == y_top_b:
                    put(barrel, x, y, cdr[1])
                elif is_thread:
                    # Neat band of cotton thread wound around the wooden reel core
                    if nx < -0.25:
                        col = crm[6]
                    elif nx < 0.25:
                        col = crm[5]
                    elif nx < 0.65:
                        col = crm[3]
                    else:
                        col = crm[2]
                    put(barrel, x, y, col)
                else:
                    # Turned broad wooden spool barrel with curved grain rings
                    ring = (int(round(y_curve)) in (11, 16))
                    if nx < -0.30:
                        col = cdr[5] if ring else cdr[6]
                    elif nx < 0.15:
                        col = cdr[4] if ring else cdr[5]
                    elif nx < 0.55:
                        col = cdr[3] if ring else cdr[4]
                    else:
                        col = cdr[2] if ring else cdr[3]
                    put(barrel, x, y, col)
    paste_opaque(img, barrel)

    # 3) Near wooden spool flange (bevelled 2px rim + circular turned front face, x=2..16, y=14..27)
    near_flange = new_layer(48, 32)
    ncx, ncy, nrx, nry = 9.0, 21.3, 7.0, 5.5
    for y in range(14, 28):
        for x in range(2, 17):
            d_bevel = math.hypot((x - ncx) / nrx, (y - (ncy - 1.5)) / nry)
            nx = (x - ncx) / nrx
            ny = (y - ncy) / nry
            r_face = math.hypot(nx, ny)
            if r_face <= 1.0:
                if r_face < 0.26:
                    col = cdr[0]
                elif 0.42 <= r_face <= 0.62:
                    # Turned concentric spool ring groove on front wooden face
                    lit = -0.6 * nx - 0.7 * ny
                    col = flw[5] if lit > 0.2 else (flw[4] if lit > -0.25 else cdr[2])
                else:
                    lit = -0.6 * nx - 0.7 * ny
                    if lit > 0.42:
                        col = cdr[5]
                    elif lit > 0.0:
                        col = cdr[4]
                    elif lit > -0.42:
                        col = cdr[3]
                    else:
                        col = cdr[2]
                put(near_flange, x, y, col)
            elif d_bevel <= 1.0 and y < ncy:
                # Bright top 3/4 thickness edge of the near flange overlapping the barrel
                col = cdr[6] if nx < 0.05 else (cdr[5] if nx < 0.5 else cdr[3])
                put(near_flange, x, y, col)

    apply_inner_outline(near_flange, cdr[0])
    paste_opaque(img, near_flange)

    # Squat pushcart body behind the wooden reel roller (x=17..34, y=10..22)
    cart = new_layer(48, 32)
    wd = PAL["wood"]
    stl = PAL["steel"]
    for y in range(10, 23):
        for x in range(17, 35):
            if (x in (17, 34)) and (y in (10, 22)):
                continue
            if y <= 15:
                # Top plane of squat open wooden tray (45% of cart body height)
                on_rim = (y in (10, 11, 15)) or (x in (17, 18, 33, 34))
                if on_rim:
                    col = wd[6] if (y <= 11 and x < 29) else (wd[5] if x < 32 else wd[4])
                else:
                    # Recessed cargo bed planks
                    if y == 12 or x == 19:
                        col = wd[2]
                    elif y == 13:
                        col = wd[4]
                    else:
                        col = wd[3]
                put(cart, x, y, col)
            else:
                # Front face showing timber plank depth and steel corner hardware
                if x <= 19 or x >= 32:
                    col = stl[5] if y <= 17 else (stl[4] if y <= 19 else stl[2])
                elif y == 16:
                    col = wd[5] if x < 27 else wd[4]
                elif y in (17, 18):
                    col = wd[4] if x < 27 else wd[3]
                elif y == 19:
                    col = wd[2]
                elif y == 20:
                    col = wd[3] if x < 27 else wd[2]
                else:
                    col = wd[1]
                put(cart, x, y, col)

    apply_inner_outline(cart, wd[0])
    # Steel corner plate rivets
    put(cart, 18, 17, stl[6])
    put(cart, 18, 20, stl[5])
    put(cart, 33, 17, stl[6])
    paste_opaque(img, cart)

    # Front steel roller yoke arm & axle bearing cap bolted into center of the wooden reel
    front_yoke = new_layer(48, 32)
    draw_shaded_tube(front_yoke, 9.0, 21.2, 18.0, 20.0, 1.45, stl)
    for y in range(19, 24):
        for x in range(7, 12):
            if math.hypot(x - 9.0, y - 21.2) <= 2.1:
                put(front_yoke, x, y, stl[6] if (x <= 9 and y <= 21) else stl[4])
    apply_inner_outline(front_yoke, stl[0])
    put(front_yoke, 9, 21, stl[6])
    paste_opaque(img, front_yoke)

    # Near (front-side) button wheel mounted on rear axle of the squat pushcart
    near_wheel = draw_button_wheel(28.0, 23.0, 5.0, 5.0, full_detail=True)
    paste_opaque(img, near_wheel)

    # Steel handle socket collar on rear tailgate
    collar = new_layer(48, 32)
    for y in range(12, 16):
        for x in range(33, 36):
            put(collar, x, y, stl[5] if y <= 13 else stl[3])
    apply_inner_outline(collar, stl[0])
    paste_opaque(img, collar)

    # Red forked push-handle extending behind the squat pushcart
    handle = new_layer(48, 32)
    red = PAL["red"]
    # Central stem splitting into distinct upper (far) and lower (near) forked prongs
    draw_shaded_tube(handle, 34.5, 13.5, 37.8, 12.0, 1.55, red)
    draw_shaded_tube(handle, 37.5, 11.8, 43.5, 6.5, 1.45, red)
    draw_shaded_tube(handle, 37.5, 12.3, 44.5, 15.6, 1.50, red)

    # Thickened rounded grip knobs at tips of the forked red handle
    for gx, gy, gr in ((43.8, 6.3, 1.85), (44.7, 15.7, 1.90)):
        for y in range(int(gy - 3), int(gy + 4)):
            for x in range(int(gx - 3), int(gx + 4)):
                d = math.hypot(x - gx, y - gy)
                if d <= gr:
                    lit = -(x - gx) * 0.4 - (y - gy) * 0.8
                    put(handle, x, y, red[5] if lit > 0.3 else (red[4] if lit > -0.2 else red[2]))

    apply_inner_outline(handle, red[0])
    # Extra crisp specular highlights along top-left ridges of both red fork prongs
    for hx, hy in ((36, 12), (39, 10), (41, 8), (43, 6), (40, 13), (42, 14), (44, 15)):
        put(handle, hx, hy, red[5])
    paste_opaque(img, handle)

    return img


def validate_sprite(img, sprite_id, expected_size=(48, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    builders = [
        ("fa-maple-seed-iron-board", build_maple_seed_iron_board),
        ("fa-snap-pea-spectacles-bench", build_snap_pea_spectacles_bench),
        ("fa-cotton-reel-road-roller", build_cotton_reel_road_roller),
    ]

    for sprite_id, fn in builders:
        sprite = fn()
        validate_sprite(sprite, sprite_id, (48, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()