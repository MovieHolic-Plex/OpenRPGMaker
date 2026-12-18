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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def is_border_4(mask, x, y):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def dist_to_capsule_chain(px, py, nodes):
    best_ratio = 999.0
    best_info = None
    for i in range(len(nodes) - 1):
        x1, y1, r1 = nodes[i]
        x2, y2, r2 = nodes[i + 1]
        dx = x2 - x1
        dy = y2 - y1
        len2 = dx * dx + dy * dy
        if len2 == 0:
            t = 0.0
        else:
            t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / len2))
        cx = x1 + t * dx
        cy = y1 + t * dy
        r = r1 + t * (r2 - r1)
        dist = math.hypot(px - cx, py - cy)
        ratio = dist / r
        if ratio < best_ratio:
            best_ratio = ratio
            nx = (px - cx) / r
            ny = (py - cy) / r
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, ratio * ratio)))
            best_info = (ratio, nx, ny, nz)
    return best_ratio, best_info


def shade_brass(nx, ny, nz):
    dot = -0.62 * nx - 0.62 * ny + 0.48 * nz
    if dot > 0.80:
        return PAL["yellow"][5]
    if dot > 0.50:
        return PAL["yellow"][4]
    if dot > 0.16:
        return PAL["yellow"][3]
    if dot > -0.22:
        return PAL["yellow"][2]
    if nz < 0.42 and (nx + ny) > 0.45:
        return PAL["orange"][3]
    if dot > -0.52:
        return PAL["yellow"][1]
    return PAL["orange"][1]


def draw_bass_horn():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadow (opaque dark ramp pixels)
    for y in range(42, 47):
        for x in range(3, 29):
            d = ((x - 15.5) / 12.8) ** 2 + ((y - 44.6) / 2.2) ** 2
            if d <= 1.0:
                put_px(img, x, y, PAL["ink"][0] if d < 0.62 else PAL["asphalt"][1])

    # 2. Back oak cradle frame (recessed behind tubing)
    draw.rectangle([8, 33, 23, 36], fill=PAL["wood"][2], outline=PAL["wood"][0])
    for x in range(9, 23):
        put_px(img, x, 34, PAL["wood"][4] if x < 16 else PAL["wood"][3])
    # Back upright posts
    for bx0, bx1, lit in ((5, 9, True), (22, 26, False)):
        draw.rectangle([bx0, 31, bx1, 37], fill=PAL["wood"][2], outline=PAL["wood"][0])
        for x in range(bx0 + 1, bx1):
            put_px(img, x, 32, PAL["wood"][4] if lit else PAL["wood"][3])
            put_px(img, x, 33, PAL["wood"][3] if lit else PAL["wood"][2])

    # 3. Main loop of thick brass tubing + tapering bell trunk
    loop_nodes = [
        (10.0, 22.2, 3.1),
        (9.5, 27.5, 3.3),
        (10.0, 33.2, 3.5),
        (12.2, 37.0, 3.6),
        (15.5, 38.2, 3.7),
        (19.0, 37.0, 3.7),
        (21.2, 33.0, 3.8),
        (21.4, 27.0, 3.9),
        (20.4, 21.5, 4.2),
        (18.6, 17.0, 4.8),
    ]

    trunk_mask = {}
    for y in range(7, 43):
        for x in range(2, 30):
            ratio, info = dist_to_capsule_chain(x, y, loop_nodes)
            chosen = None
            if ratio <= 1.0:
                chosen = info
            # Bell upper conical flare (y: 8..18)
            if 8 <= y <= 18:
                t = (y - 8.0) / 10.0
                cx = 16.0 + 2.6 * (t ** 1.45)
                hw = 4.6 + 6.8 * ((1.0 - t) ** 1.55)
                dx_n = (x - cx) / hw
                if abs(dx_n) <= 1.0:
                    nz = math.sqrt(max(0.0, 1.0 - dx_n * dx_n))
                    ny = -0.25 + 0.35 * t
                    cone_info = (abs(dx_n), dx_n, ny, nz)
                    if chosen is None or cone_info[3] > chosen[3]:
                        chosen = cone_info
            if chosen is not None:
                trunk_mask[(x, y)] = chosen

    for (x, y), info in trunk_mask.items():
        if is_border_4(trunk_mask, x, y):
            put_px(img, x, y, PAL["yellow"][0])
        else:
            _, nx, ny, nz = info
            put_px(img, x, y, shade_brass(nx, ny, nz))

    # Silver tuning ferrule bands on left and right arms
    for fx0, fx1, fy in ((7, 12, 28), (18, 24, 27)):
        for x in range(fx0, fx1 + 1):
            if (x, fy) in trunk_mask and (x, fy + 1) in trunk_mask:
                t = (x - fx0) / max(1.0, float(fx1 - fx0))
                if x == fx0 or x == fx1:
                    c = PAL["steel"][0]
                elif t < 0.35:
                    c = PAL["steel"][5]
                elif t < 0.65:
                    c = PAL["steel"][4]
                else:
                    c = PAL["steel"][2]
                put_px(img, x, fy, c)
                put_px(img, x, fy + 1, PAL["steel"][1] if x in (fx0, fx1) else PAL["steel"][3] if t < 0.5 else PAL["steel"][1])

    # 4. Front-crossing upper loop arch + leadpipe
    arch_nodes = [
        (9.8, 23.2, 3.0),
        (11.6, 20.4, 2.9),
        (14.6, 19.5, 2.9),
        (17.4, 21.2, 2.8),
        (18.4, 24.4, 2.6),
    ]
    arch_mask = {}
    for y in range(15, 29):
        for x in range(5, 24):
            ratio, info = dist_to_capsule_chain(x, y, arch_nodes)
            if ratio <= 1.0:
                arch_mask[(x, y)] = info

    for (x, y), info in arch_mask.items():
        if is_border_4(arch_mask, x, y):
            # Blend smoothly into left ascending arm at x <= 11, y >= 23
            if x <= 11 and y >= 23 and (x, y) in trunk_mask and not is_border_4(trunk_mask, x, y):
                _, nx, ny, nz = info
                put_px(img, x, y, shade_brass(nx, ny, nz))
            else:
                put_px(img, x, y, PAL["yellow"][0])
        else:
            _, nx, ny, nz = info
            put_px(img, x, y, shade_brass(nx, ny, nz))

    # Leadpipe & silver cup mouthpiece on upper-left
    lead_nodes = [
        (8.8, 24.2, 1.5),
        (5.8, 20.5, 1.45),
        (4.6, 17.2, 1.35),
    ]
    lead_mask = {}
    for y in range(14, 27):
        for x in range(2, 12):
            ratio, info = dist_to_capsule_chain(x, y, lead_nodes)
            if ratio <= 1.0:
                lead_mask[(x, y)] = info

    for (x, y), info in lead_mask.items():
        if is_border_4(lead_mask, x, y):
            if x >= 8 and (x, y) in trunk_mask:
                continue
            put_px(img, x, y, PAL["yellow"][0])
        else:
            _, nx, ny, nz = info
            put_px(img, x, y, shade_brass(nx, ny, nz))

    # Flared silver mouthpiece cup at (3..6, 15..17)
    mp_pixels = {
        (3, 15): PAL["steel"][0], (4, 15): PAL["steel"][0], (5, 15): PAL["steel"][0],
        (2, 16): PAL["steel"][0], (3, 16): PAL["steel"][6], (4, 16): PAL["steel"][5], (5, 16): PAL["steel"][3], (6, 16): PAL["steel"][0],
        (3, 17): PAL["steel"][0], (4, 17): PAL["steel"][4], (5, 17): PAL["steel"][2],
    }
    for (mx, my), mc in mp_pixels.items():
        put_px(img, mx, my, mc)

    # Three compact rotary/piston valve buttons along inner-top arch
    for vx in (12, 14, 16):
        put_px(img, vx, 16, PAL["steel"][0])
        put_px(img, vx, 17, PAL["steel"][6])
        put_px(img, vx + 1, 17, PAL["steel"][2])

    # 5. Broad upward-facing brass bell top plane (3/4 ellipse opening)
    bell_mask = {}
    bcx, bcy, brx, bry = 16.0, 8.2, 11.4, 5.6
    for y in range(2, 16):
        for x in range(3, 29):
            dx = (x - bcx) / brx
            dy = (y - bcy) / bry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                bell_mask[(x, y)] = (math.sqrt(d2), dx, dy)

    for (x, y), (d, dx, dy) in bell_mask.items():
        if is_border_4(bell_mask, x, y):
            put_px(img, x, y, PAL["yellow"][0])
            continue

        # Inner throat ellipse slightly offset down for 3/4 depth
        idx = (x - 16.0) / 9.1
        idy = (y - 8.5) / 3.9
        idist = math.sqrt(idx * idx + idy * idy)

        if idist >= 1.0:
            # Rolled outer brass bell lip
            ang_light = -0.65 * dx - 0.75 * dy
            if ang_light > 0.35:
                c = PAL["yellow"][5]
            elif ang_light > -0.15 or dy > 0.55:
                c = PAL["yellow"][4]
            elif dx < 0.35:
                c = PAL["yellow"][3]
            else:
                c = PAL["yellow"][2]
            put_px(img, x, y, c)
        elif idist >= 0.86:
            # Crisp inner rim lip crease
            put_px(img, x, y, PAL["yellow"][2] if (dx + dy) > 0.1 else PAL["orange"][2])
        else:
            # Deep funnel throat interior: dark bore center + reflected flare light on lower-right wall
            tdx = (x - 16.2) / 3.4
            tdy = (y - 9.7) / 1.5
            bore_d = math.sqrt(tdx * tdx + tdy * tdy)
            if bore_d <= 0.85:
                c = PAL["orange"][0]
            elif bore_d <= 1.35:
                c = PAL["yellow"][0] if (dx + dy) < 0 else PAL["orange"][1]
            else:
                wall_catch = 0.65 * idx + 0.55 * idy
                if wall_catch > 0.48:
                    c = PAL["yellow"][4]
                elif wall_catch > 0.18:
                    c = PAL["yellow"][3]
                elif wall_catch > -0.15:
                    c = PAL["orange"][3]
                elif wall_catch > -0.45:
                    c = PAL["yellow"][1]
                else:
                    c = PAL["orange"][1]
            put_px(img, x, y, c)

    # Extra crisp specular gleam along front bell rim lip
    for x in range(10, 17):
        if (x, 12) in bell_mask and not is_border_4(bell_mask, x, 12):
            put_px(img, x, 12, PAL["yellow"][5] if x < 14 else PAL["yellow"][4])

    # 6. Front low oak cradle (sled uprights + scooped front stretcher cradling bottom bend)
    # Left upright & sled foot (x: 4..8, y: 34..45)
    for y in range(34, 46):
        for x in range(4, 9):
            if x in (4, 8) or y in (34, 45):
                c = PAL["wood"][0]
            elif y == 35:
                c = PAL["wood"][6] if x < 7 else PAL["wood"][5]
            elif y == 36:
                c = PAL["wood"][1]
            else:
                if x == 5:
                    c = PAL["wood"][5] if y < 41 else PAL["wood"][4]
                elif x == 6:
                    c = PAL["wood"][4] if y < 42 else PAL["wood"][3]
                else:
                    c = PAL["wood"][3] if y < 40 else PAL["wood"][2]
            put_px(img, x, y, c)

    # Right upright & sled foot (x: 23..27, y: 34..45)
    for y in range(34, 46):
        for x in range(23, 28):
            if x in (23, 27) or y in (34, 45):
                c = PAL["wood"][0]
            elif y == 35:
                c = PAL["wood"][5] if x < 26 else PAL["wood"][4]
            elif y == 36:
                c = PAL["wood"][1]
            else:
                if x == 24:
                    c = PAL["wood"][4] if y < 40 else PAL["wood"][3]
                elif x == 25:
                    c = PAL["wood"][3] if y < 41 else PAL["wood"][2]
                else:
                    c = PAL["wood"][2] if y < 40 else PAL["wood"][1]
            put_px(img, x, y, c)

    # Low U-scooped front oak stretcher bar (x: 8..23)
    for x in range(8, 24):
        if x in (8, 23):
            y_top = 38
        elif x in (9, 10, 21, 22):
            y_top = 39
        else:
            y_top = 40
        y_bot = 43
        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot:
                c = PAL["wood"][0]
            elif y == y_top + 1:
                c = PAL["wood"][5] if x < 17 else PAL["wood"][4]
            else:
                # Wood grain shading across front rail
                if (x + y) % 5 == 0:
                    c = PAL["wood"][2]
                elif x < 14:
                    c = PAL["wood"][4]
                elif x < 19:
                    c = PAL["wood"][3]
                else:
                    c = PAL["wood"][2]
            put_px(img, x, y, c)

    # Dark red felt saddle cushion liner peeking directly under the brass tube
    for x in range(12, 20):
        put_px(img, x, 39, PAL["red"][1] if x < 17 else PAL["red"][0])

    # Brass joinery dowels on front oak posts
    put_px(img, 6, 39, PAL["yellow"][4])
    put_px(img, 25, 39, PAL["yellow"][3])

    return img


def draw_malt_bun(img, cx, cy, rx, ry, mode="dark", pulled_torn=False):
    mask = {}
    w, h = img.size
    for y in range(max(0, int(cy - ry * 1.4) - 1), min(h, int(cy + ry * 1.2) + 2)):
        for x in range(max(0, int(cx - rx) - 2), min(w, int(cx + rx) + 2)):
            dx = (x - cx) / rx
            # Plump dome top, slightly flatter seated base
            eff_ry = ry * 1.18 if y < cy else ry * 0.86
            dy = (y - cy) / eff_ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                nz = math.sqrt(max(0.0, 1.0 - d2))
                mask[(x, y)] = (dx, dy, nz)

    outline_col = PAL["yellow"][0] if mode == "golden" else PAL["darkwood"][0]
    for (x, y), (dx, dy, nz) in mask.items():
        if is_border_4(mask, x, y):
            if mode == "golden" and dy > 0.35:
                put_px(img, x, y, PAL["orange"][0])
            else:
                put_px(img, x, y, outline_col)
            continue

        dot = -0.58 * dx - 0.65 * dy + 0.49 * nz
        if mode == "golden":
            # Exposed warm torn crumb patch on lower-right facing pulled bun
            if dx > 0.32 and dy > 0.15:
                put_px(img, x, y, PAL["cream"][5] if (x + y) % 2 == 0 else PAL["cream"][3])
            elif dot > 0.82:
                put_px(img, x, y, PAL["yellow"][5])
            elif dot > 0.56:
                put_px(img, x, y, PAL["yellow"][4])
            elif dot > 0.25:
                put_px(img, x, y, PAL["orange"][4])
            elif dot > -0.05:
                put_px(img, x, y, PAL["yellow"][3])
            elif dot > -0.35:
                put_px(img, x, y, PAL["orange"][3])
            else:
                put_px(img, x, y, PAL["orange"][2])
        else:
            if pulled_torn and dx < -0.10 and dy < 0.42:
                # Fluffy pale-golden interior bread crumb where bun pulled away from loaf
                if dx < -0.55 or dy > 0.25:
                    c = PAL["cream"][3]
                elif (x + y) % 2 == 0:
                    c = PAL["cream"][5]
                else:
                    c = PAL["cream"][4]
                put_px(img, x, y, c)
            else:
                if dot > 0.86:
                    c = PAL["cha"][6]
                elif dot > 0.64:
                    c = PAL["cha"][5]
                elif dot > 0.34:
                    c = PAL["cha"][4]
                elif dot > 0.04:
                    c = PAL["cha"][3]
                elif dot > -0.28:
                    c = PAL["darkwood"][3]
                else:
                    c = PAL["darkwood"][2]
                put_px(img, x, y, c)


def draw_malt_loaf():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the wooden board
    for y in range(10, 16):
        for x in range(1, 31):
            d = ((x - 15.3) / 14.3) ** 2 + ((y - 11.4) / 3.9) ** 2
            if d <= 1.0:
                put_px(img, x, y, PAL["ink"][0] if d < 0.72 else PAL["asphalt"][1])

    # 2. Round wooden serving board in 3/4 top-down view (top face + 2px front rim thickness)
    board_top = set()
    board_all = set()
    bcx, bcy_top, bcy_bot, brx, bry = 15.0, 8.7, 10.2, 13.8, 3.8
    for y in range(4, 15):
        for x in range(1, 30):
            dt = ((x - bcx) / brx) ** 2 + ((y - bcy_top) / bry) ** 2
            db = ((x - bcx) / brx) ** 2 + ((y - bcy_bot) / 4.0) ** 2
            if dt <= 1.0:
                board_top.add((x, y))
                board_all.add((x, y))
            elif db <= 1.0 and y >= bcy_top:
                board_all.add((x, y))

    for (x, y) in board_all:
        if is_border_4(board_all, x, y):
            put_px(img, x, y, PAL["cedar"][0])
        elif (x, y) in board_top:
            if is_border_4(board_top, x, y) and y > bcy_top:
                # Front bevel crease between top surface and front rim
                put_px(img, x, y, PAL["cedar"][3] if x < 16 else PAL["cedar"][2])
            else:
                # Warm cedar top plane with wood grain lines
                if y in (7, 10) and (x % 6 != 0):
                    c = PAL["cedar"][4]
                elif x < 12 and y < 9:
                    c = PAL["cedar"][6]
                elif x < 21:
                    c = PAL["cedar"][5]
                else:
                    c = PAL["cedar"][4]
                put_px(img, x, y, c)
        else:
            # Front edge thickness of round board
            nx = (x - bcx) / brx
            if x % 4 == 0:
                c = PAL["cedar"][1] if nx > 0.2 else PAL["cedar"][2]
            elif nx < -0.35:
                c = PAL["cedar"][4]
            elif nx < 0.25:
                c = PAL["cedar"][3]
            else:
                c = PAL["cedar"][1]
            put_px(img, x, y, c)

    # Ambient shadow ring on board under the loaf and pulled bun
    for y in range(7, 13):
        for x in range(4, 27):
            if (x, y) in board_top and not is_border_4(board_all, x, y):
                d_loaf = ((x - 14.5) / 10.5) ** 2 + ((y - 9.2) / 3.0) ** 2
                if d_loaf <= 1.0:
                    put_px(img, x, y, PAL["cedar"][2] if d_loaf < 0.75 else PAL["cedar"][3])

    # 3. Six dark malt buns joined around a tall golden center (back-to-front Z-order)
    # Bun 1 & 2: Back-left and Back-right dark buns
    draw_malt_bun(img, 10.4, 4.9, 3.5, 2.4, mode="dark")
    draw_malt_bun(img, 19.4, 4.9, 3.5, 2.4, mode="dark")

    # Bun 3 & 4: Mid-left and Mid-right dark buns
    draw_malt_bun(img, 6.6, 7.6, 3.7, 2.5, mode="dark")
    draw_malt_bun(img, 23.4, 7.5, 3.6, 2.5, mode="dark")

    # Tall Golden Center loaf crown (rises noticeably higher to y=1)
    draw_malt_bun(img, 15.0, 5.2, 4.4, 3.7, mode="golden")
    # Crisp baked cross-score & golden glaze highlight on tall center crown
    put_px(img, 14, 2, PAL["yellow"][5])
    put_px(img, 13, 3, PAL["yellow"][5])
    put_px(img, 15, 3, PAL["orange"][2])
    put_px(img, 16, 3, PAL["yellow"][4])
    put_px(img, 15, 4, PAL["orange"][3])

    # Bun 5: Front-left dark bun joined snugly against center and mid-left
    draw_malt_bun(img, 10.8, 9.8, 3.9, 2.6, mode="dark")

    # Scattered warm bread crumbs in the pulled-apart gap on the board
    put_px(img, 16, 10, PAL["cream"][4])
    put_px(img, 18, 9, PAL["cream"][3])

    # Bun 6: Front-right dark bun PULLED FORWARD onto front edge of board, showing soft torn crumb
    draw_malt_bun(img, 20.6, 11.4, 4.2, 2.7, mode="dark", pulled_torn=True)

    return img


def draw_cellar_cask_saddle():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadow under wooden chocks
    for y in range(27, 31):
        for x in range(3, 29):
            d = ((x - 15.5) / 13.0) ** 2 + ((y - 28.8) / 2.1) ** 2
            if d <= 1.0:
                put_px(img, x, y, PAL["ink"][0] if d < 0.68 else PAL["asphalt"][1])

    # 2. Wooden chocks (base sleeper beam + left & right angled wedge chocks in cedar)
    # Horizontal sleeper beam (x: 3..28, y: 25..29)
    draw.rectangle([3, 25, 28, 29], fill=PAL["cedar"][3], outline=PAL["cedar"][0])
    for x in range(4, 28):
        put_px(img, x, 26, PAL["cedar"][5] if x < 16 else PAL["cedar"][4])
        put_px(img, x, 27, PAL["cedar"][3] if (x % 5 != 0) else PAL["cedar"][2])
        put_px(img, x, 28, PAL["cedar"][2] if x < 18 else PAL["cedar"][1])

    # Left wedge chock (x: 4..12, y: 20..27)
    left_chock = {}
    for y in range(20, 28):
        x_max = 8 + max(0, y - 21)
        for x in range(4, min(13, x_max + 1)):
            left_chock[(x, y)] = True
    for (x, y) in left_chock:
        if is_border_4(left_chock, x, y):
            put_px(img, x, y, PAL["cedar"][0])
        elif y <= 21:
            put_px(img, x, y, PAL["cedar"][6] if x < 7 else PAL["cedar"][5])
        elif y == 22:
            put_px(img, x, y, PAL["cedar"][2])
        else:
            put_px(img, x, y, PAL["cedar"][4] if x < 7 else PAL["cedar"][3])

    # Right wedge chock (x: 19..27, y: 20..27)
    right_chock = {}
    for y in range(20, 28):
        x_min = 23 - max(0, y - 21)
        for x in range(max(19, x_min), 28):
            right_chock[(x, y)] = True
    for (x, y) in right_chock:
        if is_border_4(right_chock, x, y):
            put_px(img, x, y, PAL["cedar"][0])
        elif y <= 21:
            put_px(img, x, y, PAL["cedar"][5] if x < 26 else PAL["cedar"][4])
        elif y == 22:
            put_px(img, x, y, PAL["cedar"][1])
        else:
            put_px(img, x, y, PAL["cedar"][3] if x < 24 else PAL["cedar"][2])

    # Iron spike heads on front of chocks
    put_px(img, 6, 25, PAL["steel"][1])
    put_px(img, 25, 25, PAL["steel"][1])

    # 3. Short horizontal keg body receding in 3/4 view (top cylindrical staves & rear iron hoop)
    keg_body = {}
    for y in range(7, 25):
        for x in range(5, 27):
            # Interpolate slices from rear circle (15.5, 14.0, rx=8.6, ry=6.8) to front circle (15.5, 19.8, rx=8.6, ry=7.6)
            best_d = 999.0
            best_t = 0.0
            best_dx = 0.0
            best_dy = 0.0
            for step in range(13):
                t = step / 12.0
                cy_s = 14.0 + t * 5.8
                rx_s = 8.4 + 0.3 * math.sin(t * math.pi)
                ry_s = 6.8 + t * 0.8 + 0.25 * math.sin(t * math.pi)
                dx = (x - 15.5) / rx_s
                dy = (y - cy_s) / ry_s
                d = dx * dx + dy * dy
                if d < best_d:
                    best_d = d
                    best_t = t
                    best_dx = dx
                    best_dy = dy
            if best_d <= 1.0:
                keg_body[(x, y)] = (best_t, best_dx, best_dy)

    for (x, y), (t, dx, dy) in keg_body.items():
        if is_border_4(keg_body, x, y):
            # Rear iron hoop border vs oak stave border
            put_px(img, x, y, PAL["steel"][0] if y <= 11 else PAL["wood"][0])
        elif y <= 9 or (t < 0.16 and y <= 13):
            # Rear iron hoop binding the back end of the keg
            put_px(img, x, y, PAL["steel"][4] if dx < -0.15 else PAL["steel"][3] if dx < 0.3 else PAL["steel"][1])
        else:
            # Horizontal oak staves with stave seams
            if x in (10, 13, 16, 19, 22):
                c = PAL["wood"][2] if dx < 0.2 else PAL["wood"][1]
            elif dx < -0.35:
                c = PAL["floorwood"][5]
            elif dx < 0.05:
                c = PAL["wood"][6]
            elif dx < 0.42:
                c = PAL["wood"][5]
            elif dx < 0.72:
                c = PAL["wood"][3]
            else:
                c = PAL["wood"][2]
            put_px(img, x, y, c)

    # 4. Red leather saddle straddling the short horizontal keg
    # 4a. Left & right leather saddle skirts/flaps wrapping down around both sides of the keg
    left_flap = {}
    right_flap = {}
    for y in range(9, 20):
        # Left flap: x from 4..9
        x_in_l = 9 if y < 14 else 8
        x_out_l = 5 if y in (9, 19) else 4
        for x in range(x_out_l, x_in_l + 1):
            left_flap[(x, y)] = True
        # Right flap: x from 22..27
        x_in_r = 22 if y < 14 else 23
        x_out_r = 26 if y in (9, 19) else 27
        for x in range(x_in_r, x_out_r + 1):
            right_flap[(x, y)] = True

    for (x, y) in left_flap:
        if is_border_4(left_flap, x, y):
            put_px(img, x, y, PAL["red"][0])
        elif x == 5 and y < 17:
            put_px(img, x, y, PAL["red"][5] if y < 13 else PAL["red"][4])
        elif x == 6:
            put_px(img, x, y, PAL["red"][4] if y < 16 else PAL["red"][3])
        else:
            put_px(img, x, y, PAL["red"][3] if (y % 2 == 0) else PAL["red"][2])

    for (x, y) in right_flap:
        if is_border_4(right_flap, x, y):
            put_px(img, x, y, PAL["red"][0])
        elif x == 24:
            put_px(img, x, y, PAL["red"][3] if y < 14 else PAL["red"][2])
        elif x == 25:
            put_px(img, x, y, PAL["red"][2] if y < 15 else PAL["maple"][2])
        else:
            put_px(img, x, y, PAL["red"][1])

    # Golden brass stirrup rings / cinch buckles hanging below both saddle flaps
    for bx, by_top, lit in ((5, 19, True), (25, 19, False)):
        put_px(img, bx, by_top, PAL["yellow"][0])
        put_px(img, bx + 1, by_top, PAL["yellow"][0])
        put_px(img, bx, by_top + 1, PAL["yellow"][5] if lit else PAL["yellow"][3])
        put_px(img, bx + 1, by_top + 1, PAL["yellow"][3] if lit else PAL["yellow"][2])
        put_px(img, bx, by_top + 2, PAL["yellow"][0])
        put_px(img, bx + 1, by_top + 2, PAL["yellow"][0])

    # 4b. High curved back (cantle) rising above the keg and round iron-bound end (y: 2..9)
    cantle_mask = {}
    for x in range(8, 24):
        nx = (x - 15.5) / 7.8
        y_top = int(round(2.0 + 2.7 * (nx * nx)))
        y_bot = 9
        for y in range(y_top, y_bot + 1):
            cantle_mask[(x, y)] = (nx, y - y_top)

    for (x, y), (nx, dy_top) in cantle_mask.items():
        if is_border_4(cantle_mask, x, y):
            put_px(img, x, y, PAL["red"][0])
        elif dy_top == 1:
            # Thick rolled top leather rim (3/4 top plane of high curved back)
            if nx < -0.15:
                c = PAL["red"][5]
            elif nx < 0.35:
                c = PAL["red"][4]
            else:
                c = PAL["red"][3]
            put_px(img, x, y, c)
        elif dy_top == 2:
            # Seam below rolled cantle rim
            put_px(img, x, y, PAL["red"][2] if nx < 0.2 else PAL["red"][1])
        else:
            # Concave inner curved cantle wall catching top-left light on inner-right & left edge
            if nx < -0.45:
                c = PAL["red"][4]
            elif nx < 0.0:
                c = PAL["red"][2]
            elif nx < 0.45:
                c = PAL["red"][3]
            else:
                c = PAL["maple"][2]
            put_px(img, x, y, c)

    # Brass upholstery tacks along the high curved saddle back
    for sx, sy in ((11, 4), (15, 3), (20, 4)):
        put_px(img, sx, sy, PAL["yellow"][5] if sx <= 15 else PAL["yellow"][3])

    # 4c. Contoured red leather seat top plane & front pommel swell (y: 7..11)
    # Leaves 1-2px of top barrel staves exposed at y: 11..12 right behind the front iron hoop
    seat_mask = {}
    for y in range(7, 12):
        for x in range(7, 25):
            nx = (x - 15.5) / 8.5
            # Front edge dips forward at center pommel (x: 13..18)
            y_front = 11 if 13 <= x <= 18 else 10
            if 7 <= y <= y_front and abs(nx) <= 1.0:
                seat_mask[(x, y)] = nx

    for (x, y), nx in seat_mask.items():
        if y == 7:
            put_px(img, x, y, PAL["red"][1] if nx > 0.2 else PAL["red"][2])
        elif is_border_4(seat_mask, x, y):
            put_px(img, x, y, PAL["red"][0])
        elif 13 <= x <= 18 and y >= 8:
            # Raised front pommel swell
            if x <= 15 and y == 8:
                c = PAL["red"][5]
            elif x <= 16:
                c = PAL["red"][4]
            else:
                c = PAL["red"][3]
            put_px(img, x, y, c)
        else:
            # Scooped quilted leather seat top plane
            if nx < -0.25:
                c = PAL["red"][4]
            elif nx < 0.28:
                c = PAL["red"][3]
            else:
                c = PAL["maple"][3] if y == 8 else PAL["red"][2]
            put_px(img, x, y, c)

    # 5. Round iron-bound front end of the horizontal keg (cx=15.5, cy=19.8, rx=8.5, ry=7.5)
    head_mask = {}
    hcx, hcy, hrx, hry = 15.5, 19.8, 8.5, 7.5
    for y in range(12, 28):
        for x in range(7, 25):
            dx = (x - hcx) / hrx
            dy = (y - hcy) / hry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                head_mask[(x, y)] = (math.sqrt(d2), dx, dy)

    for (x, y), (d, dx, dy) in head_mask.items():
        if is_border_4(head_mask, x, y):
            put_px(img, x, y, PAL["steel"][0])
            continue

        # Outer iron chine hoop binding the round wooden end
        if d >= 0.74:
            ang = -0.65 * dx - 0.65 * dy
            if ang > 0.45:
                c = PAL["steel"][5]
            elif ang > 0.05:
                c = PAL["steel"][4]
            elif ang > -0.35:
                c = PAL["steel"][3]
            else:
                c = PAL["steel"][2] if d < 0.88 else PAL["steel"][1]
            put_px(img, x, y, c)
        elif d >= 0.64:
            # Inner iron rim edge / recessed shadow cast onto wooden barrel head
            if dx < 0.15 and dy < 0.15:
                put_px(img, x, y, PAL["wood"][1])
            else:
                put_px(img, x, y, PAL["wood"][2])
        else:
            # Round oak barrel head with vertical plank seams
            if x in (12, 15, 19):
                c = PAL["wood"][2] if (dx + dy) < 0.2 else PAL["wood"][1]
            else:
                light = -0.55 * dx - 0.55 * dy
                if light > 0.22:
                    c = PAL["wood"][6] if (x + y) % 4 != 0 else PAL["floorwood"][4]
                elif light > -0.15:
                    c = PAL["wood"][5]
                else:
                    c = PAL["wood"][4] if light > -0.4 else PAL["wood"][3]
            put_px(img, x, y, c)

    # Bright iron rivets spaced around the round iron-bound hoop
    for rx_p, ry_p in ((11, 14), (19, 14), (8, 19), (23, 19), (11, 25), (20, 25)):
        if (rx_p, ry_p) in head_mask and not is_border_4(head_mask, rx_p, ry_p):
            put_px(img, rx_p, ry_p, PAL["steel"][6] if rx_p < 18 and ry_p < 22 else PAL["steel"][4])

    # Central cellar bung & wooden tap spigot on the round barrel head
    draw.rectangle([14, 19, 17, 22], fill=PAL["wood"][2], outline=PAL["darkwood"][0])
    put_px(img, 15, 20, PAL["yellow"][4])
    put_px(img, 16, 20, PAL["yellow"][3])
    put_px(img, 15, 21, PAL["yellow"][3])
    put_px(img, 16, 21, PAL["yellow"][1])
    put_px(img, 15, 23, PAL["wood"][1])
    put_px(img, 16, 23, PAL["wood"][1])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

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
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-minstrels-bass-horn", (32, 48), draw_bass_horn()),
        ("fa-brewers-malt-loaf", (32, 16), draw_malt_loaf()),
        ("fa-cellar-cask-saddle", (32, 32), draw_cellar_cask_saddle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()