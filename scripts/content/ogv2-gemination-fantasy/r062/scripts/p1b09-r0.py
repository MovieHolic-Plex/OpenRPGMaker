import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {name: [hex_to_rgba(h) for h in shades] for name, shades in PALETTE.items()}
ALLOWED_RGB = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for h in shades
}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def is_edge(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_red_cabbage_halves():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = C["ink"]
    pave = C["pavement"]
    straw = C["straw"]
    pink = C["pink"]
    roof = C["rooftile"]
    cream = C["cream"]

    # Soft opaque contact shadow under the shallow straw tray
    draw.line([(4, 14), (27, 14)], fill=pave[0])
    draw.line([(6, 14), (25, 14)], fill=ink[0])
    put(img, 2, 13, pave[0])
    put(img, 29, 13, pave[0])

    # Shallow straw tray mask (3/4 top-down open tray + woven front face)
    tray_mask = [[False] * w for _ in range(h)]
    for y in range(3, 14):
        for x in range(2, 30):
            if y == 3 and (x < 4 or x > 27):
                continue
            if y == 4 and (x < 3 or x > 28):
                continue
            if y == 13 and (x < 3 or x > 28):
                continue
            tray_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not tray_mask[y][x]:
                continue
            if is_edge(tray_mask, x, y, w, h):
                put(img, x, y, straw[0])
                continue
            if y == 4:
                # Back inner rim
                col = straw[4] if x < 12 else (straw[3] if x < 21 else straw[2])
                put(img, x, y, col)
            elif 5 <= y <= 9:
                # Side rims and shallow woven floor
                if x == 3:
                    put(img, x, y, straw[5] if y < 8 else straw[4])
                elif x == 28:
                    put(img, x, y, straw[2])
                else:
                    weave = ((x + y) % 3 == 0)
                    put(img, x, y, straw[2] if weave else straw[1])
            elif y == 10:
                # Front upper rim highlight
                if x < 11:
                    col = straw[5]
                elif x < 21:
                    col = straw[4]
                else:
                    col = straw[3]
                put(img, x, y, col)
            else:
                # Woven front face (y = 11..12)
                plait = ((x // 2) + y) % 2 == 0
                if x < 11:
                    col = straw[4] if plait else straw[3]
                elif x < 21:
                    col = straw[3] if plait else straw[2]
                else:
                    col = straw[2] if plait else straw[1]
                if y == 12 and not plait:
                    col = straw[1] if x >= 15 else straw[2]
                put(img, x, y, col)

    def render_cabbage_half(cx, cy, lobes, cut_ox, cut_oy, cut_grid):
        cab_mask = [[False] * w for _ in range(h)]
        lobe_owner = [[-1] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                # Central rounded bowl
                if ((x - cx) / 5.7) ** 2 + ((y - (cy + 0.2)) / 4.2) ** 2 <= 1.0:
                    cab_mask[y][x] = True
                best_d = 9.0
                for idx, (lx, ly, lrx, lry) in enumerate(lobes):
                    d = ((x - lx) / lrx) ** 2 + ((y - ly) / lry) ** 2
                    if d <= 1.0:
                        cab_mask[y][x] = True
                        if d < best_d:
                            best_d = d
                            lobe_owner[y][x] = idx

        # Cast subtle shadow onto straw tray just below/right of spilling leaves
        for y in range(h):
            for x in range(w):
                if cab_mask[y][x]:
                    for sx, sy in ((x + 1, y + 1), (x, y + 1)):
                        if 0 <= sx < w and 0 <= sy < h and tray_mask[sy][sx] and not cab_mask[sy][sx]:
                            if not is_edge(tray_mask, sx, sy, w, h):
                                put(img, sx, sy, straw[1])

        # Draw scalloped outer leaves and purple cabbage bowl
        for y in range(h):
            for x in range(w):
                if not cab_mask[y][x]:
                    continue
                if is_edge(cab_mask, x, y, w, h):
                    put(img, x, y, pink[0])
                    continue
                dx = x - cx
                dy = y - cy
                idx = lobe_owner[y][x]
                if idx >= 0:
                    lx, ly, lrx, lry = lobes[idx]
                    ldx = (x - lx) / lrx
                    ldy = (y - ly) / lry
                    # Individual scalloped leaf shading + top-left global light
                    light = -(dx / 7.0) - (dy / 5.0) - 0.35 * (ldx + ldy)
                    if light > 0.75:
                        col = pink[3]
                    elif light > 0.2:
                        col = pink[2]
                    elif light > -0.35:
                        col = pink[1]
                    else:
                        col = roof[1]
                    # Subtle leaf rib highlight on outer scalloped lobes
                    if abs(ldx) < 0.28 and ldy < 0.25 and dy > 1.5:
                        col = pink[3] if dx < 2.0 else pink[2]
                else:
                    col = pink[2] if (dx + dy) < 0 else (pink[1] if dy < 2.5 else roof[1])
                put(img, x, y, col)

        # Overlay cut-side-up top face with broad cream curls
        cmap = {
            "d": roof[1],
            "p": pink[1],
            "m": pink[2],
            "l": pink[3],
            "s": pink[4],
            "c": cream[4],
            "C": cream[5],
            "W": cream[6],
        }
        for gy, row in enumerate(cut_grid):
            for gx, ch in enumerate(row):
                if ch == ".":
                    continue
                px = cut_ox + gx
                py = cut_oy + gy
                if 0 <= px < w and 0 <= py < h and cab_mask[py][px] and not is_edge(cab_mask, px, py, w, h):
                    put(img, px, py, cmap[ch])

    # Left cabbage half: scalloped leaves spill over left (x=1), top (y=1), and front rim (y=11..12)
    left_lobes = [
        (3.4, 6.2, 2.5, 2.2),
        (5.4, 3.2, 2.5, 2.2),
        (9.0, 2.7, 2.7, 2.0),
        (12.4, 3.5, 2.4, 2.1),
        (13.5, 6.4, 2.0, 2.2),
        (11.1, 9.6, 2.3, 2.5),
        (6.0, 9.6, 2.3, 2.5),
    ]
    left_cut = [
        "..llmmmpp..",
        ".lCCmdpCCm.",
        "lCWpdmdpWCp",
        "lCpdCWCdpCp",
        "msCpdWdpCsd",
        ".mpCCWCCpd.",
        "..ppmCmdd..",
    ]
    render_cabbage_half(9.0, 6.2, left_lobes, 4, 3, left_cut)

    # Right cabbage half: scalloped leaves spill over right (x=30), top (y=1), and front rim (y=11..12)
    right_lobes = [
        (17.5, 6.4, 2.0, 2.2),
        (18.7, 3.4, 2.4, 2.1),
        (22.2, 2.7, 2.7, 2.0),
        (25.6, 3.3, 2.5, 2.2),
        (27.6, 6.2, 2.5, 2.2),
        (25.0, 9.6, 2.3, 2.5),
        (19.9, 9.6, 2.3, 2.5),
    ]
    right_cut = [
        "..lmmpppd..",
        ".lmCCCpCCp.",
        "lCCpddCpWCd",
        "lWpdCWWdpCd",
        "mCCpCWpdCsd",
        ".mpCWCpCCd.",
        "..pdmmpdd..",
    ]
    render_cabbage_half(22.0, 6.2, right_lobes, 17, 3, right_cut)

    return img


def draw_wafer_cone_rack():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = C["ink"]
    pave = C["pavement"]
    red = C["red"]
    orange = C["orange"]
    yellow = C["yellow"]
    fwood = C["floorwood"]

    # Soft opaque contact shadow under the red wooden block
    draw.line([(3, 29), (28, 29)], fill=pave[0])
    draw.line([(5, 29), (26, 29)], fill=ink[0])
    draw.line([(6, 30), (25, 30)], fill=pave[0])
    put(img, 2, 28, pave[0])
    put(img, 29, 28, pave[0])

    # Red wooden block mask (top plane y=14..20, front face y=21..28)
    block_mask = [[False] * w for _ in range(h)]
    for y in range(14, 29):
        for x in range(2, 30):
            if y in (14, 28) and x in (2, 29):
                continue
            block_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not block_mask[y][x]:
                continue
            if is_edge(block_mask, x, y, w, h):
                put(img, x, y, red[0])
                continue
            if y < 20:
                # Top plane of red wooden block
                if x < 14:
                    col = red[4]
                elif x < 23:
                    col = red[3]
                else:
                    col = red[2]
                # Subtle wood grain streaks on top plane
                if (y == 16 and 6 <= x <= 20) or (y == 18 and 10 <= x <= 26):
                    col = red[3] if x < 16 else red[2]
                put(img, x, y, col)
            elif y == 20:
                # Front bevel highlight separating top plane from front face
                if x < 13:
                    col = red[5]
                elif x < 23:
                    col = red[4]
                else:
                    col = red[3]
                put(img, x, y, col)
            else:
                # Front face of red wooden block (y = 21..27)
                if x == 3 and y < 27:
                    col = red[4]
                elif x < 12:
                    col = red[3]
                elif x < 22:
                    col = red[2]
                else:
                    col = red[1]
                # Subtle horizontal wood grain & recessed trim line
                if y == 23 and 5 <= x <= 26:
                    col = red[2] if x < 14 else red[1]
                elif y == 24 and 5 <= x <= 25:
                    col = red[4] if x < 11 else (red[3] if x < 20 else red[2])
                if y == 27:
                    col = red[1] if x >= 9 else red[2]
                put(img, x, y, col)

    # Bored socket holes and cast shadows on the red block's top plane
    sockets = [(8.0, 17.0, 2.5, 1.4), (23.0, 17.0, 2.5, 1.4), (15.5, 19.0, 2.6, 1.3)]
    for sx, sy, srx, sry in sockets:
        for y in range(15, 21):
            for x in range(3, 29):
                if is_edge(block_mask, x, y, w, h):
                    continue
                d_shadow = ((x - (sx + 1.4)) / (srx + 1.1)) ** 2 + ((y - (sy + 0.6)) / (sry + 0.7)) ** 2
                if d_shadow <= 1.0 and y < 20:
                    put(img, x, y, red[2] if x < 18 else red[1])
                d_hole = ((x - sx) / (srx + 0.4)) ** 2 + ((y - sy) / (sry + 0.4)) ** 2
                if d_hole <= 1.0:
                    put(img, x, y, red[0] if d_hole < 0.65 else red[1])

    def render_wafer_cone(cx, cy_mouth, rx_mouth, ry_mouth, y_sock, rx_sock):
        cone_mask = [[False] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                # Open elliptical mouth at top
                d_mouth = ((x - cx) / rx_mouth) ** 2 + ((y - cy_mouth) / ry_mouth) ** 2
                if d_mouth <= 1.0:
                    cone_mask[y][x] = True
                    continue
                # Tapered cone body down into the block's socket hole
                if cy_mouth <= y <= y_sock + 1:
                    t = max(0.0, min(1.0, (y - cy_mouth) / (y_sock - cy_mouth)))
                    hw = rx_mouth * (1.0 - t) + rx_sock * t
                    if abs(x - cx) <= hw:
                        u = (x - cx) / max(0.1, hw)
                        y_bot = y_sock + 0.85 * math.sqrt(max(0.0, 1.0 - u * u))
                        if y <= y_bot:
                            cone_mask[y][x] = True

        for y in range(h):
            for x in range(w):
                if not cone_mask[y][x]:
                    continue
                d_mouth = ((x - cx) / rx_mouth) ** 2 + ((y - cy_mouth) / ry_mouth) ** 2
                if is_edge(cone_mask, x, y, w, h):
                    # Dark toasted wafer outline; blend bottom lip into dark socket hole
                    if y >= y_sock and abs(x - cx) <= rx_sock:
                        put(img, x, y, red[0])
                    else:
                        put(img, x, y, orange[0])
                    continue

                if d_mouth <= 1.0:
                    # Inside the open mouth plane: rolled golden rim + hollow shaded cone interior
                    d_inner = ((x - cx) / (rx_mouth - 1.25)) ** 2 + ((y - cy_mouth) / (ry_mouth - 1.05)) ** 2
                    u_m = (x - cx) / rx_mouth
                    v_m = (y - cy_mouth) / ry_mouth
                    if d_inner > 1.0:
                        # Golden wafer rim around the open mouth
                        if v_m >= 0.0:
                            col = yellow[5] if u_m < -0.15 else (orange[5] if u_m < 0.45 else orange[4])
                        else:
                            col = orange[5] if u_m > 0.1 else orange[4]
                        put(img, x, y, col)
                    else:
                        # Hollow interior: top-left inner wall in shadow, bottom-right inner wall catches light
                        dx_i = int(round(x - cx))
                        dy_i = int(round(y - cy_mouth))
                        dimple = (dy_i % 2 == 0) and ((dx_i + dy_i) % 2 == 0)
                        if u_m < -0.25 or (v_m > 0.35 and abs(u_m) < 0.35):
                            col = fwood[1] if u_m < -0.45 else orange[1]
                        elif u_m < 0.2:
                            col = orange[1] if dimple else orange[2]
                        elif u_m < 0.58:
                            col = orange[2] if dimple else orange[3]
                        else:
                            col = orange[3] if dimple else orange[4]
                        put(img, x, y, col)
                else:
                    # Outer golden cone wall with staggered diamond waffle pockets
                    t = max(0.0, min(1.0, (y - cy_mouth) / (y_sock - cy_mouth)))
                    hw = rx_mouth * (1.0 - t) + rx_sock * t
                    u = (x - cx) / max(0.1, hw)

                    # Front mouth rim overhang border
                    d_rim_under = ((x - cx) / (rx_mouth + 0.35)) ** 2 + ((y - cy_mouth) / (ry_mouth + 0.85)) ** 2
                    if d_rim_under <= 1.0 and y > cy_mouth:
                        col = orange[3] if u < 0.0 else orange[2]
                        put(img, x, y, col)
                        continue

                    if u < -0.42:
                        idx = 5  # yellow[4] / orange[5]
                    elif u < 0.05:
                        idx = 4  # orange[4]
                    elif u < 0.48:
                        idx = 3  # orange[3]
                    else:
                        idx = 2  # orange[2]

                    dx_w = int(round(x - cx))
                    dy_w = int(round(y - cy_mouth))
                    # Waffle diamond pockets
                    is_pocket = (dy_w % 2 == 1) and ((dx_w + (dy_w // 2)) % 2 == 0)
                    # Rolled wafer diagonal seam ridge across front
                    is_seam = (dx_w - (dy_w // 2) == -1) and (y < y_sock - 1)

                    if is_seam:
                        idx = min(5, idx + 1)
                    elif is_pocket:
                        idx = max(1, idx - 1)

                    ramp_map = {
                        1: orange[1],
                        2: orange[2],
                        3: orange[3],
                        4: orange[4],
                        5: yellow[4] if u < -0.52 else orange[5],
                    }
                    col = ramp_map[idx]
                    if idx == 5 and not is_pocket and -0.68 <= u <= -0.45 and dy_w % 2 == 0:
                        col = yellow[5]
                    put(img, x, y, col)

    # Back-left and back-right cones first, then front-center staggered cone overlapping in front
    render_wafer_cone(8.0, 5.2, 5.3, 2.9, 17.0, 2.0)
    render_wafer_cone(23.0, 5.2, 5.3, 2.9, 17.0, 2.0)
    render_wafer_cone(15.5, 9.2, 5.6, 3.0, 19.0, 2.1)

    return img


def draw_pineapple_bread():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = C["ink"]
    pave = C["pavement"]
    wood = C["wood"]
    orange = C["orange"]
    yellow = C["yellow"]
    cream = C["cream"]
    foliage = C["foliage"]

    # Soft opaque contact shadow under the flat wooden board
    draw.line([(3, 29), (28, 29)], fill=pave[0])
    draw.line([(6, 29), (25, 29)], fill=ink[0])
    draw.line([(8, 30), (23, 30)], fill=pave[0])
    put(img, 2, 28, pave[0])
    put(img, 29, 28, pave[0])

    # Flat wooden serving board in 3/4 top-down perspective (top plane + 2px front thickness)
    board_mask = [[False] * w for _ in range(h)]
    top_plane = [[False] * w for _ in range(h)]
    for y in range(19, 29):
        for x in range(2, 30):
            dt = ((x - 15.5) / 13.6) ** 2 + ((y - 23.1) / 4.1) ** 2
            db = ((x - 15.5) / 13.6) ** 2 + ((y - 24.9) / 4.1) ** 2
            if dt <= 1.0:
                board_mask[y][x] = True
                top_plane[y][x] = True
            elif db <= 1.0 and y >= 23:
                board_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not board_mask[y][x]:
                continue
            if is_edge(board_mask, x, y, w, h):
                put(img, x, y, wood[0])
                continue
            if top_plane[y][x]:
                # Check if pixel sits on front lip bevel between top plane and front thickness
                is_front_lip = (y + 1 < h) and (not top_plane[y + 1][x]) and board_mask[y + 1][x]
                if is_front_lip:
                    col = wood[6] if x < 12 else (wood[5] if x < 21 else wood[4])
                else:
                    if x < 10:
                        col = wood[5]
                    elif x < 20:
                        col = wood[4]
                    else:
                        col = wood[3]
                    # Subtle wood plank grain lines
                    if y in (21, 24) and (x + y) % 5 != 0:
                        col = wood[4] if x < 13 else (wood[3] if x < 22 else wood[2])
                # Cast shadow of the upright loaf on the board's top surface
                d_cast = ((x - 16.6) / 8.8) ** 2 + ((y - 24.1) / 2.5) ** 2
                if d_cast <= 1.0 and not is_front_lip:
                    col = wood[1] if x >= 15 else wood[2]
                put(img, x, y, col)
            else:
                # Flat board thickness edge
                col = wood[3] if x < 11 else (wood[2] if x < 21 else wood[1])
                put(img, x, y, col)

    # Upright pineapple-shaped festival loaf mask (cx = 15.5, y = 6..25)
    loaf_cx = 15.5
    loaf_mask = [[False] * w for _ in range(h)]
    row_hw = {}
    for y in range(6, 26):
        if y < 15:
            # Upper pineapple dome & crown shoulder
            vy = (15.0 - y) / 9.2
            base_hw = 9.5 * math.sqrt(max(0.0, 1.0 - (vy ** 2.1)))
        else:
            # Plump lower belly settling onto the flat board
            vy = (y - 15.0) / 10.6
            base_hw = 9.5 * math.sqrt(max(0.0, 1.0 - (vy ** 2.3)))
        # Subtle outward diamond-crust scallop along the loaf's sides
        bump = 0.45 * abs(math.sin((y - 7.0) * math.pi / 3.0)) if 9 <= y <= 22 else 0.0
        hw = base_hw + bump
        row_hw[y] = hw
        for x in range(w):
            if abs(x - loaf_cx) <= hw:
                loaf_mask[y][x] = True

    for y in range(6, 26):
        hw = max(1.0, row_hw[y])
        for x in range(w):
            if not loaf_mask[y][x]:
                continue
            if is_edge(loaf_mask, x, y, w, h):
                put(img, x, y, orange[0])
                continue

            u = (x - loaf_cx) / 9.6
            v = (y - 14.5) / 9.5

            # 3D foreshortened surface coordinates for broad diamond crust cuts
            u_clamped = max(-0.98, min(0.98, (x - loaf_cx) / max(3.5, hw + 0.6)))
            sx = 7.6 * math.asin(u_clamped)
            # Downward front curve in 3/4 top-down view
            lat = (y - 6.8) + 1.75 * (u_clamped * u_clamped)

            ix = int(round(sx))
            iy = int(round(lat))
            r1 = (ix + iy) % 6
            r2 = (ix - iy) % 6
            is_cut = (r1 == 0) or (r2 == 0)

            # Global 3D volume lighting from top-left
            light = -0.62 * (u + 0.32) - 0.52 * (v + 0.35) - 0.25 * (u * u + v * v)

            # Crown shadow cast by the three green dough leaves onto the top crust
            in_leaf_shadow = (7 <= y <= 10) and (13 <= x <= 21) and ((x - 16.5) ** 2 + ((y - 8.5) * 1.6) ** 2 <= 18.0)

            if is_cut and y >= 8:
                # Broad diagonal diamond cuts scored into the crust:
                # warm pale baked dough glint on lit upper cuts, deep toasted amber in shaded cuts
                if in_leaf_shadow or u > 0.42 or y >= 23:
                    col = orange[1]
                elif light > 0.08:
                    col = cream[4] if (r1 == 0 and r2 != 0 and u < 0.05) else orange[2]
                else:
                    col = orange[1] if u > 0.1 else orange[2]
                put(img, x, y, col)
            else:
                # Puffed diamond crust pillows between the cuts
                if light > 0.22:
                    shade = 5
                elif light > -0.08:
                    shade = 4
                elif light > -0.42:
                    shade = 3
                else:
                    shade = 2

                # Local 3D pillow relief inside each broad 6x6 diamond
                if y >= 8:
                    if r1 in (1, 2) and 1 <= r2 <= 4:
                        shade = min(6, shade + 1)
                    elif r1 == 5 or r2 == 5:
                        shade = max(1, shade - 1)

                if in_leaf_shadow:
                    shade = max(1, shade - 2)

                crust_map = {
                    1: orange[1],
                    2: orange[2],
                    3: orange[3],
                    4: orange[4],
                    5: orange[5],
                    6: yellow[5],
                }
                put(img, x, y, crust_map[shade])

    # Three pointed green dough leaves crowning the top of the pineapple loaf
    def render_dough_leaf(spans, tip_xy, vein_pts):
        lmask = [[False] * w for _ in range(h)]
        for ly, (x1, x2) in spans.items():
            for lx in range(x1, x2 + 1):
                if 0 <= lx < w and 0 <= ly < h:
                    lmask[ly][lx] = True

        vein_set = set(vein_pts)
        tx, ty = tip_xy
        for y in range(h):
            for x in range(w):
                if not lmask[y][x]:
                    continue
                if is_edge(lmask, x, y, w, h):
                    put(img, x, y, foliage[0])
                    continue
                if (x, y) in vein_set:
                    put(img, x, y, foliage[6] if y <= ty + 3 else foliage[5])
                else:
                    # Lit on top-left face of each plump dough leaf, darker toward bottom-right
                    score = (16 - x) * 0.18 + (6 - y) * 0.35
                    if score > 1.2:
                        col = foliage[5]
                    elif score > 0.1:
                        col = foliage[4]
                    elif score > -0.9:
                        col = foliage[3]
                    else:
                        col = foliage[2]
                    put(img, x, y, col)

    # 1) Center-back pointed green dough leaf rising upright to (15, 1)
    center_leaf = {
        1: (15, 15),
        2: (14, 16),
        3: (13, 17),
        4: (13, 18),
        5: (13, 18),
        6: (13, 17),
        7: (14, 17),
    }
    render_dough_leaf(center_leaf, (15, 1), [(15, 2), (15, 3), (15, 4), (15, 5)])

    # 2) Left pointed green dough leaf arching up-left to (6, 3)
    left_leaf = {
        3: (6, 8),
        4: (7, 11),
        5: (8, 13),
        6: (9, 14),
        7: (10, 15),
        8: (11, 15),
        9: (13, 14),
    }
    render_dough_leaf(left_leaf, (6, 3), [(8, 4), (9, 5), (11, 6), (12, 7)])

    # 3) Right pointed green dough leaf arching up-right to (25, 3)
    right_leaf = {
        3: (23, 25),
        4: (20, 24),
        5: (18, 23),
        6: (17, 22),
        7: (16, 21),
        8: (16, 20),
        9: (17, 18),
    }
    render_dough_leaf(right_leaf, (25, 3), [(23, 4), (21, 5), (20, 6), (18, 7)])

    # Shared dough knot highlight where the three leaves join on the crown
    put(img, 15, 7, foliage[4])
    put(img, 16, 7, foliage[3])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-red-cabbage-halves", 32, 16, draw_red_cabbage_halves),
        ("fa-market-wafer-cone-rack", 32, 32, draw_wafer_cone_rack),
        ("fa-market-pineapple-bread", 32, 32, draw_pineapple_bread),
    ]

    for sprite_id, expected_w, expected_h, builder in sprites:
        img = builder()
        validate_sprite(img, expected_w, expected_h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()