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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {name: [hex_to_rgba(h) for h in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for shades in C.values()
    for c in shades
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def stamp_grid(img, x0, y0, rows, cmap):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch in cmap:
                put(img, x0 + dx, y0 + dy, cmap[ch])


def is_border4(mask, x, y):
    h = len(mask)
    w = len(mask[0])
    if not mask[y][x]:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def quad_tube_dist_and_nx(px, py, p0, p1, p2, r0, r1, r2, steps=24):
    best_margin = -999.0
    best_nx = 0.0
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        cx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        cy = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        rad = mt * mt * r0 + 2 * mt * t * r1 + t * t * r2
        dist = math.hypot(px - cx, py - cy)
        margin = rad - dist
        if margin > best_margin:
            best_margin = margin
            best_nx = (px - cx) / max(0.5, rad)
    return best_margin, best_nx


def draw_poplar_leaf_pulpit():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dw = C["darkwood"]
    wd = C["wood"]
    md = C["midori"]
    st = C["steel"]
    cw = C["coolwhite"]
    wh = C["white"]

    # 1. Contact shadow under roots (opaque dark ramp shades)
    shadow_mask = [[False] * w for _ in range(h)]
    for y in range(41, 47):
        for x in range(5, 27):
            d_main = ((x - 15.5) / 10.2) ** 2 + ((y - 43.8) / 2.3) ** 2
            d_l = ((x - 8.2) / 3.2) ** 2 + ((y - 44.0) / 1.5) ** 2
            d_r = ((x - 22.8) / 3.2) ** 2 + ((y - 44.0) / 1.5) ** 2
            d_c = ((x - 14.5) / 3.0) ** 2 + ((y - 45.0) / 1.4) ** 2
            if min(d_main, d_l, d_r, d_c) <= 1.0:
                shadow_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if shadow_mask[y][x]:
                if is_border4(shadow_mask, x, y):
                    put(img, x, y, C["pavement"][0])
                else:
                    put(img, x, y, C["ink"][0])

    # 2. Dark forked trunk & roots
    tubes = [
        # Main column
        ((15.5, 28.5), (15.3, 34.5), (15.5, 40.0), 3.2, 2.8, 3.6),
        # Left fork branch curving up under left leaf lobe
        ((14.2, 30.0), (10.0, 26.5), (7.6, 19.8), 2.4, 2.1, 1.8),
        # Right fork branch curving up under right leaf lobe
        ((16.8, 30.0), (21.0, 26.5), (23.4, 19.8), 2.4, 2.1, 1.8),
        # Center back support stem tucked in shadow
        ((15.5, 29.0), (15.5, 25.0), (15.5, 21.5), 1.5, 1.4, 1.4),
        # Flaring roots
        ((13.8, 39.0), (10.2, 42.2), (6.5, 43.8), 2.5, 1.9, 1.1),
        ((15.5, 39.8), (14.8, 42.8), (14.0, 44.8), 2.3, 1.8, 1.1),
        ((17.2, 39.0), (20.8, 42.2), (24.5, 43.8), 2.5, 1.9, 1.1),
    ]

    trunk_mask = [[False] * w for _ in range(h)]
    trunk_nx = [[0.0] * w for _ in range(h)]
    trunk_back = [[False] * w for _ in range(h)]
    for y in range(18, 46):
        for x in range(5, 27):
            best_m = -999.0
            best_n = 0.0
            best_idx = -1
            for idx, (p0, p1, p2, r0, r1, r2) in enumerate(tubes):
                m, nx_val = quad_tube_dist_and_nx(x, y, p0, p1, p2, r0, r1, r2)
                if m > best_m:
                    best_m = m
                    best_n = nx_val
                    best_idx = idx
            if best_m >= 0.0:
                trunk_mask[y][x] = True
                trunk_nx[y][x] = best_n
                if best_idx == 3 and y < 28:
                    trunk_back[y][x] = True

    for y in range(18, 46):
        for x in range(5, 27):
            if not trunk_mask[y][x]:
                continue
            if is_border4(trunk_mask, x, y):
                put(img, x, y, dw[0])
                continue

            nx_val = trunk_nx[y][x]
            # Base directional lighting from top-left
            lit = -nx_val * 0.85 - ((y - 30) / 28.0) * 0.2
            if trunk_back[y][x]:
                shade = 1
            elif y < 24 and 10 <= x <= 21:
                shade = 1
            else:
                if lit > 0.42:
                    shade = 5
                elif lit > 0.14:
                    shade = 4
                elif lit > -0.18:
                    shade = 3
                elif lit > -0.48:
                    shade = 2
                else:
                    shade = 1

            # Bark vertical grain striations
            if (x + (y // 3)) % 3 == 0 and 29 <= y <= 41 and shade >= 2:
                shade -= 1

            # Overhang shadow under leaf board and behind projecting silver tip
            if y <= 26 and 9 <= x <= 22:
                shade = min(shade, 2)
            if 26 <= y <= 36 and 15 <= x <= 18:
                shade = min(shade, 1)

            col = dw[max(1, min(5, shade))]
            if shade == 5 and ((39 <= y <= 42 and 8 <= x <= 12) or (21 <= y <= 25 and x <= 8)):
                col = wd[5]
            put(img, x, y, col)

    # Carved elven bark knot on lower trunk
    put(img, 14, 37, dw[1])
    put(img, 15, 37, dw[0])
    put(img, 15, 38, dw[1])
    put(img, 16, 38, dw[4])

    # 3. Pale heart-shaped aspen leaf sloping score board
    leaf_mask = [[False] * w for _ in range(h)]
    for y in range(3, 25):
        for x in range(3, 29):
            dx = abs(x - 15.5)
            if dx > 12.6:
                continue
            if dx < 5.0:
                y_top = 3.0 + 2.9 * (((5.0 - dx) / 5.0) ** 2.1)
            else:
                y_top = 3.0 + 8.3 * (((dx - 5.0) / 7.6) ** 1.85)

            if y < y_top:
                continue

            if y <= 11:
                leaf_mask[y][x] = True
            else:
                t = (y - 11.5) / 12.2
                scallop = 0.42 * math.cos((y - 11) * 1.65) * max(0.0, 1.0 - t)
                half_w = 12.5 * (1.0 - (max(0.0, t) ** 1.32)) + 2.5 * max(0.0, t) + scallop
                if dx <= half_w:
                    leaf_mask[y][x] = True

    # Slab thickness under the sloping leaf board (2px thick rim)
    slab_mask = [[False] * w for _ in range(h)]
    for y in range(6, 27):
        for x in range(3, 29):
            if leaf_mask[y][x]:
                slab_mask[y][x] = True
            elif (y - 1 >= 0 and leaf_mask[y - 1][x]) or (y - 2 >= 0 and leaf_mask[y - 2][x] and y >= 13):
                slab_mask[y][x] = True

    for y in range(6, 27):
        for x in range(3, 29):
            if slab_mask[y][x] and not leaf_mask[y][x]:
                if is_border4(slab_mask, x, y):
                    put(img, x, y, md[0])
                else:
                    put(img, x, y, md[2] if x < 16 else md[1])

    # Petiole stem curling at top heart cleft
    stem_rows = [
        "00.",
        "050",
        ".040",
        ".040",
        ".030",
    ]
    stamp_grid(img, 13, 1, stem_rows, {"0": md[0], "3": md[3], "4": md[4], "5": md[5]})

    # Top surface of pale heart-shaped aspen leaf
    for y in range(3, 25):
        for x in range(3, 29):
            if not leaf_mask[y][x]:
                continue
            if is_border4(leaf_mask, x, y):
                # Where bottom bevel slab continues underneath, use crisp mid-dark bevel seam; outer edge uses md[0]
                if y >= 13 and y + 1 < h and slab_mask[y + 1][x] and not leaf_mask[y + 1][x]:
                    if x <= 3 or x >= 28 or not slab_mask[y][x - 1] or not slab_mask[y][x + 1]:
                        put(img, x, y, md[0])
                    else:
                        put(img, x, y, md[3] if x < 16 else md[2])
                else:
                    put(img, x, y, md[0])
                continue

            lit = -0.62 * ((x - 15.5) / 12.5) - 0.52 * ((y - 11.5) / 12.0)
            if lit > 0.36:
                col = wh[5] if (y <= 6 and x <= 12) else md[7]
            elif lit > -0.02:
                col = md[7]
            elif lit > -0.32:
                col = md[6]
            elif lit > -0.58:
                col = md[5]
            else:
                col = md[4]
            put(img, x, y, col)

    # Etched elven score stave lines & note marks on the broad leaf desk planes
    for sy in (9, 11, 13, 15):
        for sx in range(7, 14):
            if leaf_mask[sy][sx] and not is_border4(leaf_mask, sx, sy):
                put(img, sx, sy, md[5] if sx < 11 else md[4])
        for sx in range(18, 25):
            if leaf_mask[sy][sx] and not is_border4(leaf_mask, sx, sy):
                put(img, sx, sy, md[4] if sx < 22 else md[3])
    for nx_p, ny_p in ((9, 10), (11, 12), (12, 9), (20, 11), (22, 13), (19, 14)):
        put(img, nx_p, ny_p, md[2])

    # Delicate arched aspen lateral veins + central silver-inlaid midrib
    vein_origins = (8, 12, 16)
    for vy0 in vein_origins:
        for step in range(1, 7):
            vy = vy0 - (step // 2)
            lx = 15 - step
            rx = 16 + step
            if leaf_mask[vy][lx] and not is_border4(leaf_mask, lx, vy):
                put(img, lx, vy, cw[4] if step <= 4 else md[7])
            if leaf_mask[vy][rx] and not is_border4(leaf_mask, rx, vy):
                put(img, rx, vy, md[6] if step <= 4 else md[5])

    for y in range(6, 23):
        put(img, 15, y, cw[5] if y < 16 else st[6])
        put(img, 16, y, st[4] if y > 14 else md[4])

    # Small curved silver score-stop ledges flanking the lower leaf margins
    for dx_s in range(4):
        lx = 9 + dx_s
        ly = 19 + (dx_s // 2)
        put(img, lx, ly, cw[5] if dx_s < 2 else st[6])
        put(img, lx, ly + 1, st[0])
        rx = 22 - dx_s
        ry = 19 + (dx_s // 2)
        put(img, rx, ry, st[5] if dx_s < 2 else st[6])
        put(img, rx, ry + 1, st[0])

    # 4. Long silver tip projecting past the front of the dark forked trunk
    silver_tip = [
        "07..50",
        "076530",
        "076530",
        "076420",
        "07630.",
        "07630.",
        ".0750.",
        ".0750.",
        ".0740.",
        ".070..",
        ".070..",
        ".060..",
        ".050..",
        "..0...",
    ]
    stamp_grid(
        img,
        13,
        22,
        silver_tip,
        {
            "0": st[0],
            "2": st[2],
            "3": st[3],
            "4": st[4],
            "5": st[5],
            "6": st[6],
            "7": cw[5],
        },
    )

    return img


def draw_birch_bark_tambourine():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wh = C["white"]
    cr = C["cream"]
    wd = C["wood"]
    yl = C["yellow"]

    # 1. Contact shadow beneath root stand
    sh_mask = [[False] * w for _ in range(h)]
    for y in range(26, 31):
        for x in range(4, 28):
            d_base = ((x - 15.5) / 11.0) ** 2 + ((y - 28.4) / 1.9) ** 2
            if d_base <= 1.0:
                sh_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if sh_mask[y][x]:
                put(img, x, y, C["pavement"][0] if is_border4(sh_mask, x, y) else C["ink"][0])

    # 2. Back base of two-pronged root stand
    back_stand_tubes = [
        ((6.0, 27.5), (15.5, 25.2), (25.0, 27.5), 1.4, 2.0, 1.4),
        ((9.5, 26.5), (7.0, 27.5), (5.2, 28.0), 1.8, 1.4, 1.0),
        ((21.5, 26.5), (24.0, 27.5), (25.8, 28.0), 1.8, 1.4, 1.0),
        ((15.5, 26.0), (15.5, 23.5), (15.5, 21.5), 2.1, 1.8, 1.5),
    ]
    bs_mask = [[False] * w for _ in range(h)]
    bs_nx = [[0.0] * w for _ in range(h)]
    for y in range(20, 30):
        for x in range(4, 28):
            best_m = -999.0
            best_n = 0.0
            for p0, p1, p2, r0, r1, r2 in back_stand_tubes:
                m, nx_v = quad_tube_dist_and_nx(x, y, p0, p1, p2, r0, r1, r2)
                if m > best_m:
                    best_m = m
                    best_n = nx_v
            if best_m >= 0.0:
                bs_mask[y][x] = True
                bs_nx[y][x] = best_n

    for y in range(20, 30):
        for x in range(4, 28):
            if not bs_mask[y][x]:
                continue
            if is_border4(bs_mask, x, y):
                put(img, x, y, wd[0])
            else:
                lit = -bs_nx[y][x] * 0.7 - ((x - 15.5) / 14.0) * 0.4
                if y <= 25 and 11 <= x <= 20:
                    put(img, x, y, wd[1])
                elif lit > 0.35:
                    put(img, x, y, wd[5])
                elif lit > 0.0:
                    put(img, x, y, wd[4])
                elif lit > -0.35:
                    put(img, x, y, wd[3])
                else:
                    put(img, x, y, wd[2])

    # 3. Broad tilted birch-bark tambourine shell + front hoop + cream drumhead
    # Swept 3/4 cylinder from back circle (16.0, 11.2) to front tilted face (15.0, 14.5)
    rx_outer, ry_outer = 10.2, 8.5
    rx_inner, ry_inner = 8.1, 6.6

    shell_mask = [[False] * w for _ in range(h)]
    front_face_mask = [[False] * w for _ in range(h)]
    drumhead_mask = [[False] * w for _ in range(h)]

    for y in range(2, 26):
        for x in range(3, 29):
            # Swept cylinder shell check
            in_cyl = False
            for step in range(13):
                s = step / 12.0
                cx = 16.0 * (1.0 - s) + 15.0 * s
                cy = 11.2 * (1.0 - s) + 14.5 * s
                if ((x - cx) / rx_outer) ** 2 + ((y - cy) / ry_outer) ** 2 <= 1.0:
                    in_cyl = True
                    break
            if in_cyl:
                shell_mask[y][x] = True

            d_front = ((x - 15.0) / rx_outer) ** 2 + ((y - 14.5) / ry_outer) ** 2
            if d_front <= 1.0:
                front_face_mask[y][x] = True

            d_head = ((x - 15.0) / rx_inner) ** 2 + ((y - 14.5) / ry_inner) ** 2
            if d_head <= 1.0:
                drumhead_mask[y][x] = True

    # Render white birch cylindrical shell & front rim
    for y in range(2, 26):
        for x in range(3, 29):
            if not shell_mask[y][x] or drumhead_mask[y][x]:
                continue
            if is_border4(shell_mask, x, y):
                put(img, x, y, wh[0])
                continue

            angle_lit = -0.68 * ((x - 15.2) / 10.5) - 0.62 * ((y - 12.8) / 9.5)
            if not front_face_mask[y][x]:
                # Top & right 3D birch-bark cylinder wall
                if angle_lit > 0.35:
                    col = wh[6]
                elif angle_lit > 0.05:
                    col = wh[5]
                elif angle_lit > -0.25:
                    col = wh[4]
                elif angle_lit > -0.52:
                    col = wh[3]
                else:
                    col = wh[2]
            else:
                # Front birch hoop bezel framing the drumhead
                if is_border4(front_face_mask, x, y) and y <= 14:
                    col = wh[6] if x <= 18 else wh[5]
                elif angle_lit > 0.3:
                    col = wh[6]
                elif angle_lit > -0.05:
                    col = wh[5]
                elif angle_lit > -0.38:
                    col = wh[4]
                else:
                    col = wh[2]
            put(img, x, y, col)

    # Signature dark horizontal birch-bark lenticels on the shell & hoop
    lenticels = [
        (11, 4, 3, wh[0]),
        (16, 3, 2, wh[1]),
        (19, 5, 3, wh[0]),
        (8, 6, 2, wh[1]),
        (14, 5, 2, wh[1]),
        (24, 10, 2, wh[0]),
        (25, 13, 1, wh[0]),
        (23, 19, 2, wh[1]),
        (6, 12, 2, wh[1]),
        (13, 22, 2, wh[1]),
    ]
    for lx, ly, ln, lcol in lenticels:
        for dx in range(ln):
            if shell_mask[ly][lx + dx] and not drumhead_mask[ly][lx + dx] and not is_border4(shell_mask, lx + dx, ly):
                put(img, lx + dx, ly, lcol)

    # Render cream drumhead
    for y in range(7, 23):
        for x in range(6, 25):
            if not drumhead_mask[y][x]:
                continue
            if is_border4(drumhead_mask, x, y):
                # Inner hoop tension seam
                put(img, x, y, cr[1] if (x + y < 29) else cr[2])
                continue

            dlit = -0.62 * ((x - 14.5) / 8.0) - 0.58 * ((y - 14.0) / 6.5)
            r_center = math.hypot((x - 15.0) / 8.0, (y - 14.5) / 6.5)
            if dlit > 0.30:
                col = cr[6]
            elif dlit > -0.04:
                col = cr[5]
            elif dlit > -0.36:
                col = cr[4]
            else:
                col = cr[3]

            # Subtle inner tension shading & faint elven sun-ring motif
            if 0.52 <= r_center <= 0.62 and (x + y) % 2 == 0:
                col = cr[4] if col == cr[5] else (cr[3] if col == cr[4] else col)
            put(img, x, y, col)

    # 4. Four chunky brass jingles breaking the white birch rim silhouette
    jingle_map = {
        "0": yl[0],
        "1": yl[1],
        "2": yl[2],
        "3": yl[3],
        "4": yl[4],
        "5": yl[5],
    }

    # Upper-left jingle (protrudes past upper-left birch rim)
    stamp_grid(
        img,
        3,
        5,
        [
            ".000..",
            "05430.",
            "041230",
            ".03210",
            "..000.",
        ],
        jingle_map,
    )

    # Upper-right jingle (protrudes past upper-right birch arch)
    stamp_grid(
        img,
        23,
        4,
        [
            "..000.",
            ".05430",
            "043120",
            "02130.",
            ".000..",
        ],
        jingle_map,
    )

    # Lower-left jingle (protrudes past lower-left birch rim)
    stamp_grid(
        img,
        2,
        13,
        [
            "..000.",
            ".05430",
            "054120",
            "041320",
            ".0320.",
            "..00..",
        ],
        jingle_map,
    )

    # Lower-right jingle (protrudes past right birch shell)
    stamp_grid(
        img,
        24,
        13,
        [
            ".000..",
            "04540.",
            "034130",
            "021320",
            ".0230.",
            "..00..",
        ],
        jingle_map,
    )

    # 5. Front two prongs of the wooden root stand cradling the lower rim
    prong_map = {
        "0": wd[0],
        "1": wd[1],
        "2": wd[2],
        "3": wd[3],
        "4": wd[4],
        "5": wd[5],
        "6": wd[6],
    }

    # Cast shadow from front prongs onto lower white rim
    for sy in range(21, 24):
        if shell_mask[sy][12]:
            put(img, 12, sy, wh[1])
        if shell_mask[sy][22]:
            put(img, 22, sy, wh[0])

    # Left prong hooking over lower-left rim
    stamp_grid(
        img,
        8,
        20,
        [
            ".00.",
            "0650",
            "0640",
            "0540",
            "0530",
            "0430",
            "0420",
            ".00.",
        ],
        prong_map,
    )

    # Right prong hooking over lower-right rim
    stamp_grid(
        img,
        18,
        20,
        [
            ".00.",
            "0540",
            "0530",
            "0430",
            "0420",
            "0320",
            "0310",
            ".00.",
        ],
        prong_map,
    )

    return img


def in_leaf_blade(px, py, bx, by, tx, ty, half_w, curve_perp=0.0, serrate=0.35):
    vx = tx - bx
    vy = ty - by
    length = math.hypot(vx, vy)
    ux, uy = vx / length, vy / length
    nx, ny = -uy, ux

    s = ((px - bx) * ux + (py - by) * uy) / length
    if s < -0.10 or s > 1.03:
        return False, s, 0.0

    d_raw = (px - bx) * nx + (py - by) * ny
    center_shift = curve_perp * 4.0 * max(0.0, s) * max(0.0, 1.0 - s)
    d_signed = d_raw - center_shift
    d = abs(d_signed)

    if s < 0.0:
        # Cordate rounded base lobes with central cleft
        lobe_w = half_w * 0.72 * math.sqrt(max(0.0, 1.0 - ((s + 0.01) / 0.10) ** 2))
        if d < 0.9 and s < -0.03:
            return False, s, d_signed
        return (d <= lobe_w), s, d_signed

    base_prof = math.sin(math.pi * (min(1.0, s) ** 0.70)) * (1.0 - 0.18 * s)
    tip_taper = max(0.0, (1.03 - s) / 0.20) * 0.24 if s >= 0.83 else 0.0
    tooth = serrate * math.sin(s * 16.0) * (1.0 - s) if 0.12 < s < 0.88 else 0.0
    allowed = half_w * max(base_prof, tip_taper) + tooth
    return (d <= allowed), s, d_signed


def render_quilted_leaf_layer(
    img,
    top_mask,
    thick_px,
    ramp,
    midrib_pts,
    piping_color=None,
    cast_shadow_on_existing=True,
):
    w, h = img.size
    max_idx = len(ramp) - 1

    # Extrude 3D plush front thickness beneath top_mask
    full_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if top_mask[y][x]:
                full_mask[y][x] = True
            else:
                for dy in range(1, thick_px + 1):
                    if y - dy >= 0 and top_mask[y - dy][x]:
                        full_mask[y][x] = True
                        break

    # Optional 1px overlap drop-shadow onto underlying quilt leaves
    if cast_shadow_on_existing:
        for y in range(h):
            for x in range(w):
                if full_mask[y][x]:
                    continue
                near = False
                for ox, oy in ((x + 1, y + 1), (x, y + 1), (x + 1, y)):
                    if 0 <= ox < w and 0 <= oy < h and full_mask[oy][ox]:
                        near = True
                        break
                if near:
                    r, g, b, a = img.getpixel((x, y))
                    if a == 255 and (r, g, b) not in (
                        (C["ink"][0][0], C["ink"][0][1], C["ink"][0][2]),
                        (C["pavement"][0][0], C["pavement"][0][1], C["pavement"][0][2]),
                    ):
                        # Darken underlying leaf pixel cleanly using dark foliage/green shade
                        put(img, x, y, C["foliage"][0])

    # Render front/side cushioned thickness first
    for y in range(h):
        for x in range(w):
            if full_mask[y][x] and not top_mask[y][x]:
                if is_border4(full_mask, x, y):
                    put(img, x, y, ramp[0])
                else:
                    pleat = ((x + y) % 4 == 0)
                    base_sh = 2 if x < 16 else 1
                    if pleat:
                        base_sh = max(0, base_sh - 1)
                    elif (x % 4 == 2) and base_sh < 3:
                        base_sh += 1
                    put(img, x, y, ramp[min(max_idx, base_sh)])

    # Render foreshortened 3/4 quilted top surface
    for y in range(h):
        for x in range(w):
            if not top_mask[y][x]:
                continue
            if is_border4(top_mask, x, y):
                # Front hem edge sitting above thickness gets piped seam; outer silhouette gets ramp[0]
                if y + 1 < h and full_mask[y + 1][x] and not top_mask[y + 1][x]:
                    if x == 0 or x == w - 1 or not full_mask[y][x - 1] or not full_mask[y][x + 1]:
                        put(img, x, y, ramp[0])
                    elif piping_color is not None and (x % 3 == 1):
                        put(img, x, y, piping_color)
                    else:
                        put(img, x, y, ramp[min(max_idx, 3 if x < 17 else 2)])
                else:
                    put(img, x, y, ramp[0])
                continue

            # 2:1 foreshortened diamond quilting grid for 3/4 floor perspective
            u = (x + 2 * y) % 6
            v = (x - 2 * y) % 6
            is_stitch = (u == 0 or v == 0)
            is_puff_peak = (u in (2, 3) and v in (2, 3))

            lit = -0.55 * ((x - 14.0) / 14.0) - 0.45 * ((y - 13.0) / 13.0)
            if lit > 0.22:
                base_i = max_idx - 1
            elif lit > -0.18:
                base_i = max_idx - 2
            else:
                base_i = max(2, max_idx - 3)

            if is_stitch:
                idx = max(1, base_i - 2)
            elif is_puff_peak:
                idx = min(max_idx, base_i + 1)
            else:
                idx = base_i

            put(img, x, y, ramp[idx])

    # Stitched central leaf midrib seam
    for mx, my in midrib_pts:
        if 0 <= mx < w and 0 <= my < h and top_mask[my][mx] and not is_border4(top_mask, mx, my):
            put(img, mx, my, ramp[2])
            if my + 1 < h and top_mask[my + 1][mx] and not is_border4(top_mask, mx, my + 1):
                put(img, mx, my + 1, ramp[min(max_idx, max_idx - 1)])


def draw_leaf_patch_quilt():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gr = C["green"]
    md = C["midori"]
    fl = C["foliage"]
    yl = C["yellow"]

    # Build top-plane masks for the 3 overlapping pointed leaves
    leaf1_top = [[False] * w for _ in range(h)]
    leaf2_top = [[False] * w for _ in range(h)]
    leaf3_top = [[False] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            ok1, _, _ = in_leaf_blade(x, y, 17.5, 9.0, 2.0, 19.5, 7.2, curve_perp=-0.9, serrate=0.45)
            if ok1:
                leaf1_top[y][x] = True

            ok2, _, _ = in_leaf_blade(x, y, 12.0, 11.5, 30.0, 10.5, 7.0, curve_perp=-1.1, serrate=0.45)
            # Secondary pointed hem lobe peeking out at lower-right under the golden fold
            ok2_sub, _, _ = in_leaf_blade(x, y, 19.5, 16.5, 28.0, 21.0, 3.3, curve_perp=0.3, serrate=0.2)
            if ok2 or ok2_sub:
                leaf2_top[y][x] = True

            ok3, _, _ = in_leaf_blade(x, y, 17.5, 10.0, 11.8, 25.2, 8.8, curve_perp=0.5, serrate=0.45)
            # Crisp lateral pointed leaf tooth on front-left of Leaf 3
            ok3_tooth, _, _ = in_leaf_blade(x, y, 14.0, 15.5, 6.8, 18.2, 3.0, curve_perp=-0.2, serrate=0.0)
            # Clip front-right corner along diagonal fold crease (x + y <= 43)
            if (ok3 or ok3_tooth) and (x + y <= 43):
                leaf3_top[y][x] = True

    # Enforce razor-sharp 1px pointed leaf hems breaking the outline
    leaf1_top[20][2] = True
    leaf1_top[19][3] = True
    leaf1_top[5][8] = True
    leaf2_top[11][30] = True
    leaf2_top[10][29] = True
    leaf2_top[3][21] = True
    leaf2_top[21][28] = True
    leaf3_top[25][12] = True
    leaf3_top[24][12] = True
    leaf3_top[18][7] = True

    # 1. Ground contact shadow under combined blanket footprint
    footprint = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            for dy in range(1, 5):
                if y - dy >= 0 and (leaf1_top[y - dy][x] or leaf2_top[y - dy][x] or leaf3_top[y - dy][x]):
                    footprint[y][x] = True
                    break

    for y in range(h):
        for x in range(w):
            if footprint[y][x]:
                put(img, x, y, C["pavement"][0] if is_border4(footprint, x, y) else C["ink"][0])

    # 2. Leaf 1 (Back-left emerald leaf, 3px plush thickness)
    midrib1 = [(16 - i, 10 + int(i * 0.68)) for i in range(13)]
    render_quilted_leaf_layer(img, leaf1_top, 3, gr, midrib1, piping_color=gr[4], cast_shadow_on_existing=False)

    # 3. Leaf 2 (Upper-right pale sage leaf, 2px plush thickness)
    midrib2 = [(13 + i, 11 - int(1.4 * math.sin(math.pi * i / 16.0))) for i in range(16)]
    render_quilted_leaf_layer(img, leaf2_top, 2, md, midrib2, piping_color=md[6], cast_shadow_on_existing=True)

    # 4. Leaf 3 (Front-center lush woodland leaf, 3px plush front bolster with golden whip-stitch piping)
    midrib3 = [(17 - int(i * 0.36), 11 + i) for i in range(14)]
    render_quilted_leaf_layer(img, leaf3_top, 3, fl, midrib3, piping_color=yl[3], cast_shadow_on_existing=True)

    # 5. Folded golden corner (overturned front-right leaf corner revealing quilted golden lining)
    gold_flap = [[False] * w for _ in range(h)]
    gold_roll = [[False] * w for _ in range(h)]

    # Triangle with curved leaf edges: tip (16, 15), top-right fold end (27, 16), bottom-front fold end (18, 25)
    for y in range(14, 28):
        for x in range(15, 29):
            # Inside overturned flap above/left of diagonal fold crease x + y <= 43
            if x + y <= 43:
                # Upper edge from (16, 15) to (27, 16) with slight arch
                y_upper = 15.0 + (x - 16.0) * (1.0 / 11.0) - 0.6 * math.sin(math.pi * max(0.0, min(1.0, (x - 16.0) / 11.0)))
                # Left edge from (16, 15) to (18, 25) with slight inward leaf curve
                x_left = 16.0 + (y - 15.0) * (2.0 / 10.0) + 0.4 * math.sin(math.pi * max(0.0, min(1.0, (y - 15.0) / 10.0)))
                if x >= x_left - 0.2 and y >= y_upper - 0.2 and x <= 27 and y <= 25:
                    gold_flap[y][x] = True
            elif 43 < x + y <= 45:
                # Plump 2px rolled fold thickness along the diagonal crease
                if 17 <= x <= 28 and 16 <= y <= 26 and (x - y) <= 12 and (y - x) <= 8:
                    gold_roll[y][x] = True

    gold_flap[15][16] = True

    gold_all = [[gold_flap[y][x] or gold_roll[y][x] for x in range(w)] for y in range(h)]

    # Crisp drop-shadow cast by the overturned golden flap onto the green quilt beneath
    for y in range(13, 27):
        for x in range(14, 28):
            if gold_all[y][x]:
                continue
            if (x + 1 < w and gold_flap[y][x + 1]) or (y + 1 < h and gold_flap[y + 1][x]):
                r, g, b, a = img.getpixel((x, y))
                if a == 255:
                    put(img, x, y, fl[0])

    # Render golden corner flap & rolled crease
    for y in range(14, 28):
        for x in range(15, 29):
            if not gold_all[y][x]:
                continue
            if is_border4(gold_all, x, y):
                put(img, x, y, yl[0])
                continue

            fold_dist = 43 - (x + y)
            if gold_roll[y][x]:
                put(img, x, y, yl[2] if (x + y == 44) else yl[1])
            elif fold_dist in (0, 1):
                # Bright specular highlight along the rounded diagonal fold crest
                put(img, x, y, yl[5] if fold_dist == 0 else yl[4])
            else:
                u = (x + 2 * y) % 5
                v = (x - 2 * y) % 5
                if u == 0 or v == 0:
                    put(img, x, y, yl[2])
                elif (x + y) < 36:
                    put(img, x, y, yl[5])
                else:
                    put(img, x, y, yl[4] if x < 22 else yl[3])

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
                    f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-poplar-leaf-pulpit", (32, 48), draw_poplar_leaf_pulpit()),
        ("fa-elven-birch-bark-tambourine", (32, 32), draw_birch_bark_tambourine()),
        ("fa-elven-leaf-patch-quilt", (32, 32), draw_leaf_patch_quilt()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()