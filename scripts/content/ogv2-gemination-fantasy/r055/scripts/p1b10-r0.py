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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        hline(img, x1, x2, y, color)


def is_border_pixel(x, y, mask_set):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask_set:
            return True
    return False


def draw_juggling_club(img, x0, y0, x1, y1, tip_cx, tip_cy, tip_r):
    cw = PAL["coolwhite"]
    gold = PAL["yellow"]
    navy = PAL["navy"]
    wood = PAL["wood"]

    dx = x1 - x0
    dy = y1 - y0
    seg_len_sq = dx * dx + dy * dy
    seg_len = math.sqrt(seg_len_sq)
    ux = dx / seg_len
    uy = dy / seg_len
    nx = -uy
    ny = ux
    if nx < 0:
        nx, ny = -nx, -ny

    body_mask = set()
    body_meta = {}
    w, h = img.size

    for py in range(h):
        cy = py + 0.5
        for px_i in range(w):
            cx = px_i + 0.5
            t = ((cx - x0) * dx + (cy - y0) * dy) / seg_len_sq
            if t < 0.0 or t > 0.94:
                continue
            proj_x = x0 + t * dx
            proj_y = y0 + t * dy
            dist = math.hypot(cx - proj_x, cy - proj_y)

            if t < 0.24:
                u = t / 0.24
                rad = 1.25 + 0.35 * u
            elif t < 0.62:
                u = (t - 0.24) / 0.38
                rad = 1.60 + 2.05 * math.sin(u * math.pi * 0.5)
            elif t < 0.86:
                u = (t - 0.62) / 0.24
                rad = 1.70 + 1.95 * math.cos(u * math.pi * 0.5)
            else:
                rad = 1.75

            if dist <= rad:
                signed_d = ((cx - proj_x) * nx + (cy - proj_y) * ny) / max(rad, 0.01)
                body_mask.add((px_i, py))
                body_meta[(px_i, py)] = (t, signed_d)

    for (px_i, py), (t, sd) in body_meta.items():
        border = is_border_pixel(px_i, py, body_mask)
        if t < 0.22:
            if border:
                col = wood[0]
            elif sd < -0.35:
                col = wood[5]
            elif sd < 0.2:
                col = wood[4]
            else:
                col = wood[2]
        elif 0.50 <= t <= 0.61:
            if border:
                col = navy[0]
            elif 0.50 <= t <= 0.52 or 0.59 <= t <= 0.61:
                col = gold[4] if sd < 0.0 else gold[2]
            else:
                if sd < -0.4:
                    col = navy[4]
                elif sd < 0.15:
                    col = navy[3]
                else:
                    col = navy[1]
        elif t >= 0.82:
            if border:
                col = gold[0]
            elif sd < -0.3:
                col = gold[4]
            elif sd < 0.25:
                col = gold[3]
            else:
                col = gold[1]
        else:
            if border:
                col = cw[0]
            else:
                light = -sd * 0.75 + (t - 0.5) * 0.35
                if light > 0.45:
                    col = cw[5]
                elif light > 0.15:
                    col = cw[4]
                elif light > -0.18:
                    col = cw[3]
                elif light > -0.48:
                    col = cw[2]
                else:
                    col = cw[1]
        px(img, px_i, py, col)

    tip_mask = set()
    for py in range(h):
        cy = py + 0.5
        for px_i in range(w):
            cx = px_i + 0.5
            d = math.hypot(cx - tip_cx, cy - tip_cy)
            if d <= tip_r:
                tip_mask.add((px_i, py))

    for (px_i, py) in tip_mask:
        if is_border_pixel(px_i, py, tip_mask):
            px(img, px_i, py, gold[0])
        else:
            cx = px_i + 0.5
            cy = py + 0.5
            lx = (cx - (tip_cx - tip_r * 0.35)) / tip_r
            ly = (cy - (tip_cy - tip_r * 0.35)) / tip_r
            ld = math.hypot(lx, ly)
            if ld < 0.36:
                px(img, px_i, py, gold[5])
            elif ld < 0.68:
                px(img, px_i, py, gold[4])
            elif ld < 1.02:
                px(img, px_i, py, gold[3])
            elif ld < 1.32:
                px(img, px_i, py, gold[2])
            else:
                px(img, px_i, py, gold[1])


def make_wizards_juggling_club_stand():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    purp = [
        PAL["ink"][0],
        PAL["ink"][1],
        PAL["ink"][2],
        PAL["concrete"][1],
        PAL["pavement"][3],
        PAL["white"][1],
    ]
    gold = PAL["yellow"]
    shadow_dark = PAL["asphalt"][0]
    shadow_mid = PAL["asphalt"][1]

    # Contact shadow on floor
    for py in range(42, 47):
        cy = py + 0.5
        for px_i in range(3, 29):
            cx = px_i + 0.5
            d = ((cx - 16.0) / 12.8) ** 2 + ((cy - 44.6) / 2.4) ** 2
            if d <= 1.0:
                px(img, px_i, py, shadow_dark if d < 0.65 else shadow_mid)

    # Back half of stand top plane and dark recessed club well
    top_cx, top_cy = 16.0, 29.8
    top_rx, top_ry = 11.0, 3.8
    well_rx, well_ry = 7.8, 2.2

    top_mask = set()
    well_mask = set()
    for py in range(25, 35):
        cy = py + 0.5
        for px_i in range(4, 28):
            cx = px_i + 0.5
            if ((cx - top_cx) / top_rx) ** 2 + ((cy - top_cy) / top_ry) ** 2 <= 1.0:
                top_mask.add((px_i, py))
            if ((cx - top_cx) / well_rx) ** 2 + ((cy - top_cy) / well_ry) ** 2 <= 1.0:
                well_mask.add((px_i, py))

    for (px_i, py) in top_mask:
        if is_border_pixel(px_i, py, top_mask):
            px(img, px_i, py, purp[0])
        elif (px_i, py) in well_mask:
            if py <= 28:
                px(img, px_i, py, purp[0])
            else:
                px(img, px_i, py, purp[1])
        else:
            if px_i < 13 and py < 30:
                px(img, px_i, py, purp[5])
            elif px_i < 20:
                px(img, px_i, py, purp[4])
            else:
                px(img, px_i, py, purp[3])

    # Three fanning pear-shaped juggling clubs with bulbous gold tips
    draw_juggling_club(img, 12.3, 33.5, 5.9, 8.2, 5.6, 7.7, 2.85)
    draw_juggling_club(img, 19.7, 33.5, 26.1, 8.2, 26.4, 7.7, 2.85)
    draw_juggling_club(img, 16.0, 34.5, 16.0, 5.5, 16.0, 4.9, 3.05)

    # Star-shaped notch cutout coordinates in the front wall of the purple stand
    star_notch = set()
    star_rows = {
        30: list(range(15, 17)),
        31: list(range(15, 17)),
        32: list(range(14, 18)),
        33: list(range(11, 21)),
        34: list(range(12, 20)),
        35: list(range(13, 19)),
        36: [13, 14, 17, 18],
        37: [12, 13, 14, 17, 18, 19],
        38: [12, 19],
    }
    for sy, xs in star_rows.items():
        for sx in xs:
            star_notch.add((sx, sy))

    # Build front stand wall & wider molded bottom plinth
    stand_front = set()
    plinth_mask = set()
    for py in range(30, 46):
        cy = py + 0.5
        for px_i in range(4, 28):
            cx = px_i + 0.5
            # Front wall below top ellipse center line
            top_edge_y = top_cy + top_ry * math.sqrt(max(0.0, 1.0 - ((cx - top_cx) / top_rx) ** 2))
            bot_body_y = 40.8 + 3.2 * math.sqrt(max(0.0, 1.0 - ((cx - 16.0) / 11.0) ** 2))
            if 5 <= px_i <= 26 and py >= 30 and cy >= top_edge_y - 0.8 and cy <= bot_body_y:
                if (px_i, py) not in star_notch:
                    stand_front.add((px_i, py))

            # Molded low floor plinth
            plinth_top_y = 39.6 + 2.4 * math.sqrt(max(0.0, 1.0 - ((cx - 16.0) / 12.0) ** 2))
            plinth_bot_y = 42.0 + 3.1 * math.sqrt(max(0.0, 1.0 - ((cx - 16.0) / 12.0) ** 2))
            if ((cx - 16.0) / 12.0) ** 2 <= 1.0 and plinth_top_y - 0.6 <= cy <= plinth_bot_y:
                plinth_mask.add((px_i, py))

    # Render recessed interior visible through the star-shaped notch
    for (sx, sy) in star_notch:
        if sx in (15, 16) and sy <= 35:
            px(img, sx, sy, PAL["wood"][2] if sx == 15 else PAL["wood"][1])
        else:
            px(img, sx, sy, purp[0])

    full_front = stand_front | plinth_mask
    for (px_i, py) in sorted(full_front, key=lambda p: p[1]):
        # Check adjacency to star notch for golden star trim bevel
        near_star = any((px_i + dx, py + dy) in star_notch for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        border = is_border_pixel(px_i, py, full_front | top_mask)

        if near_star:
            if px_i < 16:
                px(img, px_i, py, gold[3] if py < 36 else gold[4])
            else:
                px(img, px_i, py, gold[2] if py < 36 else gold[3])
        elif (px_i, py) in plinth_mask:
            is_plinth_top = (px_i, py - 1) not in plinth_mask
            is_plinth_bot = (px_i, py + 1) not in plinth_mask
            if is_plinth_bot or px_i in (4, 27):
                px(img, px_i, py, gold[0] if is_plinth_top else purp[0])
            elif is_plinth_top:
                if px_i < 12:
                    px(img, px_i, py, gold[4])
                elif px_i < 20:
                    px(img, px_i, py, gold[3])
                else:
                    px(img, px_i, py, gold[2])
            else:
                if px_i < 11:
                    px(img, px_i, py, purp[3])
                elif px_i < 20:
                    px(img, px_i, py, purp[2])
                else:
                    px(img, px_i, py, purp[1])
        elif border:
            px(img, px_i, py, purp[0])
        else:
            # Front Rim highlight along top of front face
            cx = px_i + 0.5
            cy = py + 0.5
            top_edge_y = top_cy + top_ry * math.sqrt(max(0.0, 1.0 - ((cx - top_cx) / top_rx) ** 2))
            if abs(cy - top_edge_y) < 1.1:
                px(img, px_i, py, purp[5] if px_i < 15 else purp[4])
            else:
                if px_i < 9:
                    px(img, px_i, py, purp[4])
                elif px_i < 16:
                    px(img, px_i, py, purp[3])
                elif px_i < 22:
                    px(img, px_i, py, purp[2])
                else:
                    px(img, px_i, py, purp[1])

    # Crisp outer rim outline on front lip outside star notch
    for px_i in range(5, 27):
        if (px_i, 30) in top_mask and (px_i, 30) in well_mask and px_i not in (15, 16):
            pass
    px(img, 14, 30, gold[2])
    px(img, 17, 30, gold[1])

    return img


def make_cloud_handkerchief_box():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    white = PAL["white"]
    gold = PAL["yellow"]
    sh_dark = PAL["asphalt"][0]
    sh_mid = PAL["asphalt"][1]

    # Contact shadow beneath box
    rect(img, 5, 28, 26, 29, sh_dark)
    hline(img, 6, 25, 30, sh_mid)
    px(img, 4, 28, sh_mid)
    px(img, 4, 29, sh_mid)
    px(img, 27, 28, sh_mid)
    px(img, 27, 29, sh_mid)

    # Blue lacquer box silhouette (3/4 top-down: top plane y=11..19, front face y=20..28)
    box_mask = set()
    for py in range(11, 29):
        for px_i in range(3, 29):
            if py == 11 and (px_i < 5 or px_i > 26):
                continue
            if py == 12 and (px_i < 4 or px_i > 27):
                continue
            if py == 28 and (px_i < 5 or px_i > 26):
                continue
            if py == 27 and (px_i < 4 or px_i > 27):
                continue
            box_mask.add((px_i, py))

    for (px_i, py) in box_mask:
        if is_border_pixel(px_i, py, box_mask):
            px(img, px_i, py, blue[0])
        elif py <= 18:
            # 3/4 Top plane of blue lacquer lid
            if py == 12 and 5 <= px_i <= 16:
                px(img, px_i, py, blue[5])
            elif px_i + py <= 22:
                px(img, px_i, py, blue[5] if (px_i + py) in (18, 19) else blue[4])
            elif px_i <= 19:
                px(img, px_i, py, blue[4])
            else:
                px(img, px_i, py, blue[3])
        elif py == 19:
            # Glossy front bevel between top plane and front face
            if px_i <= 13:
                px(img, px_i, py, blue[5])
            elif px_i <= 22:
                px(img, px_i, py, blue[4])
            else:
                px(img, px_i, py, blue[3])
        elif py in (20, 21):
            # Upper lid overhang on front face
            if px_i <= 10:
                px(img, px_i, py, blue[3])
            elif px_i <= 21:
                px(img, px_i, py, blue[2])
            else:
                px(img, px_i, py, blue[1])
        elif py == 22:
            # Lid split seam
            px(img, px_i, py, blue[0] if px_i >= 12 else blue[1])
        else:
            # Lower lacquer box front face
            if (px_i - py) in (-18, -17) and px_i <= 9:
                px(img, px_i, py, blue[4])
            elif px_i <= 10:
                px(img, px_i, py, blue[3])
            elif px_i <= 21:
                px(img, px_i, py, blue[2])
            else:
                px(img, px_i, py, blue[1])

    # Subtle gold lacquer corner inlays on front bottom corners
    for gx, gy in ((4, 26), (5, 27), (27, 26), (26, 27)):
        px(img, gx, gy, gold[3] if gx < 16 else gold[2])
    px(img, 5, 26, gold[4])
    px(img, 26, 26, gold[1])

    # Narrow slot across top plane (x=7..24, y=14..16)
    hline(img, 7, 24, 14, blue[1])
    hline(img, 7, 24, 15, blue[0])
    hline(img, 8, 23, 16, blue[5])
    px(img, 7, 15, blue[0])
    px(img, 24, 15, blue[0])

    # Ornate gold front clasp centered on front face (x=12..19, y=20..25)
    rect(img, 12, 20, 19, 25, gold[0])
    rect(img, 13, 21, 18, 24, gold[3])
    vline(img, 13, 21, 24, gold[4])
    px(img, 13, 21, gold[5])
    px(img, 14, 21, gold[4])
    vline(img, 18, 21, 24, gold[1])
    hline(img, 14, 18, 24, gold[2])
    px(img, 15, 22, gold[0])
    px(img, 15, 23, gold[1])

    # Upper scalloped white silk handkerchief billowing halfway out of the narrow slot
    lobes = [
        (8.5, 9.2, 2.7, 3.1),
        (11.6, 6.4, 3.1, 3.5),
        (15.6, 5.2, 3.5, 3.6),
        (19.6, 6.6, 3.1, 3.4),
        (22.6, 9.5, 2.7, 3.0),
    ]
    puff_mask = set()
    for py in range(1, 16):
        cy = py + 0.5
        for px_i in range(5, 27):
            cx = px_i + 0.5
            in_lobe = False
            for lcx, lcy, lrx, lry in lobes:
                if ((cx - lcx) / lrx) ** 2 + ((cy - lcy) / lry) ** 2 <= 1.0:
                    in_lobe = True
                    break
            if not in_lobe and 9 <= py <= 14:
                t = (py - 9) / 5.0
                left_x = 6.8 + 1.8 * t
                right_x = 24.4 - 1.8 * t
                if left_x <= cx <= right_x:
                    in_lobe = True
            if in_lobe and py <= 14:
                puff_mask.add((px_i, py))

    for (px_i, py) in puff_mask:
        # Bottom edge tucks cleanly into the narrow slot at y=15
        is_bottom_in_slot = (py == 14 and 8 <= px_i <= 23)
        border = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx_i, ny_i = px_i + dx, py + dy
            if (nx_i, ny_i) not in puff_mask:
                if is_bottom_in_slot and dy == 1:
                    continue
                border = True
                break
        if border:
            px(img, px_i, py, white[0])
        else:
            # Pleat valleys radiating from between scallops into the slot
            pleat = False
            for vx0, vx1 in ((10.0, 10.8), (13.6, 13.8), (17.6, 17.3), (21.0, 20.2)):
                u = max(0.0, min(1.0, (py - 6.0) / 8.0))
                vx = vx0 + (vx1 - vx0) * u
                if py >= 6 and abs((px_i + 0.5) - vx) < 0.58:
                    pleat = True
                    break

            if pleat:
                px(img, px_i, py, white[2] if px_i > 15 else white[3])
            elif py <= 5 and px_i <= 17:
                px(img, px_i, py, white[6])
            elif px_i <= 12 and py <= 10:
                px(img, px_i, py, white[6] if (px_i + py) < 19 else white[5])
            elif px_i <= 18 and py <= 11:
                px(img, px_i, py, white[5])
            elif px_i <= 21 and py <= 12:
                px(img, px_i, py, white[4])
            else:
                px(img, px_i, py, white[3] if py < 12 else white[2])

    # Long corner of scalloped white silk folding forward out of slot and down over the front clasp
    drape_rows = {
        15: (14, 20),
        16: (14, 21),
        17: (15, 21),
        18: (15, 22),
        19: (15, 22),
        20: (15, 22),
        21: (15, 21),
        22: (16, 21),
        23: (16, 20),
        24: (17, 20),
        25: (17, 19),
        26: (18, 19),
    }
    drape_mask = set()
    for dy_i, (x_start, x_end) in drape_rows.items():
        for dx_i in range(x_start, x_end + 1):
            drape_mask.add((dx_i, dy_i))

    # Contact cast shadow of silk corner onto clasp & blue front face
    for sy in range(20, 26):
        xs, xe = drape_rows[sy]
        if sy <= 24 and xs - 1 >= 13:
            px(img, xs - 1, sy, gold[1] if sy < 23 else gold[0])
        if xe + 1 <= 26:
            px(img, xe + 1, sy, blue[0] if sy == 22 else blue[1])
    px(img, 18, 27, blue[1])
    px(img, 19, 27, blue[1])

    for (px_i, py) in drape_mask:
        top_joined = (py == 15 and 15 <= px_i <= 19)
        border = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (px_i + dx, py + dy) not in drape_mask:
                if top_joined and dy == -1:
                    continue
                border = True
                break

        if border:
            px(img, px_i, py, white[0])
        elif py == 19:
            # Bright silk crease where corner folds over front edge of box
            px(img, px_i, py, white[6])
        elif py < 19:
            # Top-plane portion of draped corner
            if px_i <= 17:
                px(img, px_i, py, white[6] if py >= 17 else white[5])
            elif px_i == 19:
                px(img, px_i, py, white[3])
            else:
                px(img, px_i, py, white[4])
        else:
            # Vertical hanging corner over front clasp
            if px_i <= 17:
                px(img, px_i, py, white[5])
            elif px_i == 18:
                px(img, px_i, py, white[4] if py <= 23 else white[5])
            else:
                px(img, px_i, py, white[3] if py <= 22 else white[2])

    return img


def make_inkwave_rocker():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    seat = PAL["glass"]
    sh_dark = PAL["asphalt"][0]
    sh_mid = PAL["asphalt"][1]

    # Contact shadow under chair and thick crescent runners
    for py in range(43, 47):
        cy = py + 0.5
        for px_i in range(3, 29):
            cx = px_i + 0.5
            d = ((cx - 16.0) / 12.6) ** 2 + ((cy - 44.8) / 2.1) ** 2
            if d <= 1.0:
                px(img, px_i, py, sh_mid)
    rect(img, 5, 44, 11, 45, sh_dark)
    rect(img, 20, 44, 26, 45, sh_dark)
    hline(img, 12, 19, 44, sh_dark)

    # 1. Inner concave backrest below the overhanging wave crest (y=12..23, x=6..25)
    back_hollow = set()
    for py in range(11, 25):
        for px_i in range(6, 26):
            back_hollow.add((px_i, py))
    for (px_i, py) in back_hollow:
        if px_i in (6, 25):
            px(img, px_i, py, kuro[0])
        elif py <= 16:
            # Deep shadow directly beneath overhanging wave crest
            px(img, px_i, py, kuro[0] if py <= 15 else kuro[1])
        else:
            # Subtle vertical wave-fluting inside lower backrest
            if px_i in (10, 14, 18, 21) and py <= 21:
                px(img, px_i, py, kuro[3] if px_i < 17 else kuro[2])
            elif px_i < 16:
                px(img, px_i, py, kuro[2])
            else:
                px(img, px_i, py, kuro[1])

    # 2. Forward-curling glossy black wave-crest hood (y=2..15, x=4..27)
    hood_mask = set()
    for py in range(2, 12):
        for px_i in range(4, 28):
            if py == 2 and (px_i < 10 or px_i > 21):
                continue
            if py == 3 and (px_i < 7 or px_i > 24):
                continue
            if py == 4 and (px_i < 6 or px_i > 25):
                continue
            if py in (5, 6) and (px_i < 5 or px_i > 26):
                continue
            hood_mask.add((px_i, py))

    # Forward-curling wave claws & outer C-scroll barrels along front lip (y=11..15)
    crest_rows = {
        12: [4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16, 17, 19, 20, 21, 22, 24, 25, 26, 27],
        13: [4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16, 17, 19, 20, 21, 22, 24, 25, 26, 27],
        14: [4, 5, 7, 10, 11, 15, 16, 20, 21, 24, 26, 27],
        15: [5, 6, 10, 11, 15, 16, 20, 21, 25, 26],
    }
    for cy_i, xs in crest_rows.items():
        for cx_i in xs:
            hood_mask.add((cx_i, cy_i))

    for (px_i, py) in hood_mask:
        if is_border_pixel(px_i, py, hood_mask):
            px(img, px_i, py, kuro[0])
        else:
            # Broad 3/4 top plane of rolling wave hood with high-gloss lacquer reflections
            if py <= 10:
                wave_rib = px_i in (10, 11, 15, 16, 20, 21)
                if 4 <= py <= 6 and 7 <= px_i <= 18:
                    px(img, px_i, py, kuro[7] if (py == 4 and wave_rib) else kuro[6])
                elif 7 <= py <= 9 and wave_rib:
                    px(img, px_i, py, kuro[6] if px_i < 18 else kuro[5])
                elif px_i <= 14 and py <= 8:
                    px(img, px_i, py, kuro[5])
                elif px_i <= 21 and py <= 9:
                    px(img, px_i, py, kuro[4])
                else:
                    px(img, px_i, py, kuro[3] if px_i < 24 else kuro[2])
            else:
                # Forward-curling wave tips catching top-left light
                if px_i in (10, 15, 20) and py <= 14:
                    px(img, px_i, py, kuro[7] if px_i < 17 else kuro[6])
                elif px_i in (5, 11, 16, 21, 25):
                    px(img, px_i, py, kuro[5] if px_i < 18 else kuro[4])
                else:
                    px(img, px_i, py, kuro[3] if px_i < 16 else kuro[2])

    # Crisp C-scroll wave-barrel accents on left & right hood curls
    px(img, 5, 11, kuro[6])
    px(img, 5, 12, kuro[6])
    px(img, 5, 13, kuro[5])
    px(img, 6, 13, kuro[0])
    px(img, 26, 11, kuro[5])
    px(img, 26, 12, kuro[4])
    px(img, 26, 13, kuro[3])
    px(img, 25, 13, kuro[0])

    # 3. Pale blue seat in 3/4 top-down view (top plane y=22..29, front face y=30..33)
    seat_mask = set()
    for py in range(22, 34):
        for px_i in range(7, 25):
            if py == 33 and px_i in (7, 24):
                continue
            seat_mask.add((px_i, py))

    for (px_i, py) in seat_mask:
        if is_border_pixel(px_i, py, seat_mask):
            px(img, px_i, py, seat[0])
        elif py <= 23:
            # Rear edge of seat tucked under wave backrest shadow
            px(img, px_i, py, seat[4] if px_i < 16 else seat[3])
        elif py <= 28:
            # Clearly visible 3/4 top plane of pale blue cushion
            if (px_i in (12, 19) and py in (25, 26)):
                # Subtle cushion tuft contour
                px(img, px_i, py, seat[4])
            elif px_i + py <= 41:
                px(img, px_i, py, seat[6])
            elif px_i <= 21:
                px(img, px_i, py, seat[5])
            else:
                px(img, px_i, py, seat[4])
        elif py == 29:
            # Lit front cushion bolster crown
            px(img, px_i, py, seat[6] if px_i <= 18 else seat[5])
        elif py in (30, 31):
            # Vertical front face of pale blue seat
            if px_i <= 13:
                px(img, px_i, py, seat[4])
            elif px_i <= 20:
                px(img, px_i, py, seat[3])
            else:
                px(img, px_i, py, seat[2])
        else:
            px(img, px_i, py, seat[2] if px_i <= 16 else seat[1])

    # 4. Glossy black scrolled armrests (left x=4..7, right x=24..27, y=18..33) & front seat apron (y=34..36)
    for side in ("left", "right"):
        arm_mask = set()
        x_base = 4 if side == "left" else 24
        for py in range(18, 33):
            for px_i in range(x_base, x_base + 4):
                if py == 18 and px_i in (4, 27):
                    continue
                if py == 32 and px_i in (4, 27):
                    continue
                arm_mask.add((px_i, py))

        for (px_i, py) in arm_mask:
            if is_border_pixel(px_i, py, arm_mask):
                px(img, px_i, py, kuro[0])
            elif py <= 27:
                # 3/4 top rail of armrest
                if side == "left":
                    px(img, px_i, py, kuro[6] if px_i == 5 else kuro[4])
                else:
                    px(img, px_i, py, kuro[5] if px_i == 25 else kuro[3])
            else:
                # Front scrolled knob of armrest
                if py == 29 and px_i in (5, 25):
                    px(img, px_i, py, kuro[6] if side == "left" else kuro[4])
                else:
                    px(img, px_i, py, kuro[3] if side == "left" else kuro[2])

    # Front black seat apron beneath cushion (x=6..25, y=34..36)
    rect(img, 6, 34, 25, 36, kuro[0])
    hline(img, 7, 15, 35, kuro[4])
    hline(img, 16, 21, 35, kuro[3])
    hline(img, 22, 24, 35, kuro[2])
    px(img, 8, 35, kuro[5])
    px(img, 9, 35, kuro[5])

    # 5. Front legs & Two Thick Crescent Runners visible beneath the front edge
    # Left front leg (x=8..10, y=36..40) and Right front leg (x=21..23, y=36..40)
    for lx_start, is_left in ((8, True), (21, False)):
        rect(img, lx_start, 36, lx_start + 2, 40, kuro[0])
        vline(img, lx_start + 1, 37, 39, kuro[4] if is_left else kuro[3])

    # Exact pixel-crafted thick crescent runner template (left side x=3..12, y=38..45)
    left_runner_rows = {
        38: [4, 11],
        39: [3, 4, 5, 10, 11, 12],
        40: [3, 4, 5, 6, 9, 10, 11, 12],
        41: [3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
        42: [4, 5, 6, 7, 8, 9, 10, 11, 12],
        43: [4, 5, 6, 7, 8, 9, 10, 11],
        44: [5, 6, 7, 8, 9, 10],
        45: [6, 7, 8, 9],
    }

    for side in ("left", "right"):
        runner_mask = set()
        for ry, rxs in left_runner_rows.items():
            for rx_i in rxs:
                actual_x = rx_i if side == "left" else (31 - rx_i)
                runner_mask.add((actual_x, ry))

        for (px_i, py) in runner_mask:
            # Merge seamlessly where chair leg meets runner
            leg_join = (py == 40 and ((side == "left" and px_i in (9, 10)) or (side == "right" and px_i in (21, 22))))
            border = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if (px_i + dx, py + dy) not in runner_mask:
                    if leg_join and dy == -1:
                        continue
                    border = True
                    break

            if border:
                px(img, px_i, py, kuro[0])
            else:
                # Highlight the thick upper 3/4 crescent curve and upturned horn
                upper_edge = (px_i, py - 2) not in runner_mask
                if side == "left":
                    if px_i <= 5 and py <= 40:
                        px(img, px_i, py, kuro[7] if py == 39 else kuro[6])
                    elif upper_edge:
                        px(img, px_i, py, kuro[5])
                    elif py <= 42:
                        px(img, px_i, py, kuro[4])
                    else:
                        px(img, px_i, py, kuro[2])
                else:
                    if px_i >= 26 and py <= 40:
                        px(img, px_i, py, kuro[5])
                    elif upper_edge:
                        px(img, px_i, py, kuro[4])
                    elif py <= 42:
                        px(img, px_i, py, kuro[3])
                    else:
                        px(img, px_i, py, kuro[1])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: pure black #000000 forbidden at ({x}, {y})")
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wizards-juggling-club-stand", (32, 48), make_wizards_juggling_club_stand()),
        ("fa-cloud-handkerchief-box", (32, 32), make_cloud_handkerchief_box()),
        ("fa-inkwave-rocker", (32, 48), make_inkwave_rocker()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()