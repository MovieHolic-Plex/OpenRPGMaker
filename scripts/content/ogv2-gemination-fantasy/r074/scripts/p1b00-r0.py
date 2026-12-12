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


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def prune_singletons(coords):
    cleaned = set(coords)
    changed = True
    while changed:
        changed = False
        to_remove = []
        for x, y in cleaned:
            nbs = ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            if sum(1 for nb in nbs if nb in cleaned) <= 1:
                to_remove.append((x, y))
        if to_remove:
            for pt in to_remove:
                cleaned.remove(pt)
            changed = True
    return cleaned


def border_of(coords):
    out = set()
    for x, y in coords:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in coords:
                out.add((x, y))
                break
    return out


def draw_fan_coral_loom_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    straw = PAL["straw"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    wood = PAL["wood"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under runners and seat base
    hline(img, 10, 21, 28, pavement[0])
    hline(img, 4, 11, 29, pavement[0])
    hline(img, 20, 27, 29, pavement[0])
    hline(img, 5, 10, 29, ink[0])
    hline(img, 21, 26, 29, ink[0])
    hline(img, 5, 10, 30, pavement[0])
    hline(img, 22, 27, 30, pavement[0])
    hline(img, 6, 9, 30, ink[0])
    hline(img, 23, 26, 30, ink[0])

    # 2. Broad pleated woven palm fan back (3/4 top-down scalloped arch with braided top plane)
    cx, cy = 15.5, 16.5
    fan_pts = set()
    fan_meta = {}
    for y in range(1, 19):
        for x in range(1, 31):
            dx = x - cx
            dy = cy - y
            ang = math.degrees(math.atan2(dy, -dx))
            if -5.0 <= ang <= 185.0:
                pleat_f = (ang + 5.0) / (190.0 / 9.0)
                p_idx = max(0, min(8, int(pleat_f)))
                u = pleat_f - p_idx
                scallop = 0.055 * math.sin(u * math.pi)
                rn = math.hypot(dx / 13.8, dy / 14.8)
                if rn <= 0.96 + scallop:
                    fan_pts.add((x, y))
                    fan_meta[(x, y)] = (rn, scallop, p_idx, u)

    fan_pts = prune_singletons(fan_pts)
    fan_outline = border_of(fan_pts)

    for x, y in fan_pts:
        if (x, y) in fan_outline:
            px(img, x, y, straw[0])
            continue
        rn, scallop, p_idx, u = fan_meta[(x, y)]
        edge_dist = (0.96 + scallop) - rn

        # Top-facing 3/4 braided palm arch rim
        if edge_dist <= 0.13 and y <= 14:
            if u < 0.12 or u > 0.88:
                col = straw[2] if p_idx <= 4 else straw[1]
            elif p_idx <= 3:
                col = straw[5]
            elif p_idx <= 6:
                col = straw[4]
            else:
                col = straw[3]
            px(img, x, y, col)
        # Coral-loom decorative woven band inside the fan arch
        elif 0.13 < edge_dist <= 0.24:
            if u < 0.15 or u > 0.86:
                col = red[1] if p_idx <= 5 else red[0]
            elif u < 0.52:
                col = red[5] if (p_idx <= 2 and (x + y) % 2 == 0) else (red[4] if p_idx <= 5 else red[3])
            else:
                col = red[3] if p_idx <= 3 else (red[2] if p_idx <= 6 else red[1])
            px(img, x, y, col)
        # Central woven coral-and-palm hub behind cushion
        elif rn <= 0.25:
            if rn <= 0.15:
                col = red[4] if x < 16 else red[2]
            else:
                col = straw[4] if x < 16 else straw[2]
            px(img, x, y, col)
        # Main radiating pleated palm weave
        else:
            if u < 0.14 or u > 0.87:
                col = straw[1] if p_idx <= 6 else straw[0]
            elif u < 0.52:
                # Left-facing facet of each pleat catches top-left light
                weave = (x + y) % 2 == 0
                if p_idx <= 2:
                    col = straw[5] if (x + y) % 3 == 0 else (straw[4] if weave else cedar[5])
                elif p_idx <= 5:
                    col = straw[4] if weave else straw[3]
                else:
                    col = straw[3] if weave else straw[2]
            else:
                # Right-facing facet of each pleat falls into soft shade
                weave = (x + y) % 3 == 0
                if p_idx <= 3:
                    col = straw[3] if weave else straw[2]
                elif p_idx <= 6:
                    col = straw[2] if weave else straw[1]
                else:
                    col = straw[1]
            px(img, x, y, col)

    # 3. Woven palm seat cheeks & front apron skirt beneath the ochre cushion
    draw.rectangle([5, 16, 26, 25], fill=straw[0])
    for y in range(17, 25):
        for x in range(6, 26):
            if y == 21:
                col = straw[1] if x < 18 else straw[0]
            elif y == 23:
                # Coral-loom warp stripe along seat skirt
                if x < 14:
                    col = red[4] if x % 2 == 0 else straw[3]
                elif x < 20:
                    col = red[3] if x % 2 == 0 else straw[2]
                else:
                    col = red[2] if x % 2 == 0 else straw[1]
            else:
                weave = (x + y) % 2 == 0
                if x < 13:
                    col = straw[4] if weave else cedar[4]
                elif x < 19:
                    col = straw[3] if weave else straw[2]
                else:
                    col = straw[2] if weave else straw[1]
            px(img, x, y, col)
    hline(img, 6, 25, 25, straw[0])

    # 4. Two wooden crescent runners whose high tips show beneath the ochre cushion
    left_core = {
        # Outer/side high tip rising beside & beneath left side of cushion
        (2, 18), (2, 19), (2, 20), (3, 20), (3, 21), (3, 22),
        # Descending curve
        (3, 23), (4, 23), (4, 24), (4, 25), (5, 25), (5, 26), (5, 27),
        # Bottom rocker belly
        (6, 27), (6, 28), (7, 28), (8, 28), (9, 27), (9, 28),
        # Ascending front horn & high tip right beneath front-left of ochre cushion
        (10, 26), (10, 27), (10, 25), (11, 24), (11, 25),
        (11, 23), (11, 22), (10, 21), (11, 21),
        # Support strut from seat frame
        (7, 25), (7, 26), (7, 27),
    }
    right_core = {(31 - x, y) for (x, y) in left_core}

    for side, core in (("left", left_core), ("right", right_core)):
        # 1px wood[0] outline around runner core
        for x, y in core:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in core:
                    px(img, nx, ny, wood[0])
        # Shaded runner interior
        for x, y in core:
            if side == "left":
                if y <= 20:
                    col = wood[6]
                elif y <= 23:
                    col = wood[5]
                elif y <= 26:
                    col = wood[4]
                else:
                    col = wood[3] if (x, y) != (7, 28) else wood[2]
            else:
                if y <= 20:
                    col = wood[5]
                elif y <= 23:
                    col = wood[4]
                elif y <= 26:
                    col = wood[3]
                else:
                    col = wood[2] if y == 27 else wood[1]
            px(img, x, y, col)

    # 5. Plump ochre cushion (clear 3/4 top plane y=14..18 + rounded front face y=19..21)
    cushion_rows = {
        14: (8, 23),
        15: (6, 25),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (7, 24),
    }
    c_pts = set()
    for y, (x0, x1) in cushion_rows.items():
        for x in range(x0, x1 + 1):
            c_pts.add((x, y))
    c_outline = border_of(c_pts)

    for x, y in c_pts:
        if (x, y) in c_outline:
            px(img, x, y, orange[0])
            continue
        if y <= 18:
            # 3/4 top plane of ochre cushion
            if x <= 12 and y <= 16:
                col = orange[5] if (x + y) % 3 != 0 else yellow[4]
            elif x <= 16 and y <= 17:
                col = orange[4] if (x + y) % 2 == 0 else yellow[3]
            elif x <= 21:
                col = orange[4] if y <= 16 else orange[3]
            else:
                col = orange[3] if y <= 16 else orange[2]
            px(img, x, y, col)
        elif y == 19:
            # Front cushion bolster piping ridge
            if x <= 13:
                col = orange[5] if x <= 10 else orange[4]
            elif x <= 20:
                col = orange[3]
            else:
                col = orange[2]
            px(img, x, y, col)
        else:
            # Shaded front face of ochre cushion (y == 20)
            if x <= 13:
                col = orange[3] if x <= 9 else orange[2]
            elif x <= 20:
                col = orange[2]
            else:
                col = orange[1]
            px(img, x, y, col)

    # Quilted tuft dimples on cushion top plane
    px(img, 10, 16, orange[5])
    px(img, 11, 17, orange[2])
    px(img, 12, 17, orange[3])
    px(img, 19, 16, orange[4])
    px(img, 20, 17, orange[1])
    px(img, 21, 17, orange[2])

    return img


def draw_dune_caravan_sun_chest():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    navy = PAL["navy"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under chest base and feet
    hline(img, 4, 29, 29, pavement[0])
    hline(img, 5, 9, 29, ink[0])
    hline(img, 22, 27, 29, ink[0])
    hline(img, 5, 9, 30, pavement[0])
    hline(img, 23, 28, 30, pavement[0])
    hline(img, 6, 8, 30, ink[0])
    hline(img, 24, 26, 30, ink[0])

    # 2. Five broad brass rays projecting above the semicircular lid rim
    cx, cy = 15.5, 18.0
    rx_lid, ry_lid = 12.0, 9.2
    ray_angles = [22.0, 56.0, 90.0, 124.0, 158.0]
    ray_lengths = [4.5, 5.8, 6.5, 5.8, 4.5]

    ray_pts = set()
    ray_owner = {}
    for y in range(1, 18):
        for x in range(1, 31):
            dx = cx - x
            dy = cy - y
            if dy < 0:
                continue
            rn_lid = math.hypot(dx / rx_lid, dy / ry_lid)
            if rn_lid <= 0.94:
                continue
            ang = math.degrees(math.atan2(dy, dx))
            rad = math.radians(ang)
            r_euclid = math.hypot(dx, dy)
            r_rim = 1.0 / math.hypot(math.cos(rad) / rx_lid, math.sin(rad) / ry_lid)

            for idx, c_ang in enumerate(ray_angles):
                r_tip = r_rim + ray_lengths[idx]
                if r_euclid <= r_tip:
                    t = max(0.0, min(1.0, (r_euclid - r_rim) / ray_lengths[idx]))
                    half_w_px = 2.35 * (1.0 - t) + 1.65 * t
                    perp_px = r_euclid * math.radians(abs(ang - c_ang))
                    if perp_px <= half_w_px:
                        ray_pts.add((x, y))
                        ray_owner[(x, y)] = (idx, c_ang, ang)
                        break

    ray_pts = prune_singletons(ray_pts)
    ray_outline = border_of(ray_pts)

    for x, y in ray_pts:
        if (x, y) in ray_outline:
            px(img, x, y, yellow[0])
            continue
        idx, c_ang, ang = ray_owner[(x, y)]
        # 1px lower-right 3D plate thickness inside outline
        if (x + 1, y) in ray_outline or (x, y + 1) in ray_outline:
            col = yellow[2] if idx <= 1 else yellow[1]
        else:
            if idx == 0:
                col = yellow[5] if y <= 11 else yellow[4]
            elif idx == 1:
                col = yellow[5] if ang <= c_ang else yellow[4]
            elif idx == 2:
                col = yellow[5] if (x <= 15 and y <= 4) else (yellow[4] if x <= 15 else yellow[3])
            elif idx == 3:
                col = yellow[4] if ang <= c_ang else yellow[3]
            else:
                col = yellow[3] if y <= 11 else yellow[2]
        px(img, x, y, col)

    # 3. Semicircular 3/4 domed brass lid (y = 9..19, x = 3..28)
    lid_pts = set()
    lid_rn = {}
    for y in range(8, 18):
        for x in range(3, 29):
            rn = math.hypot((x - cx) / rx_lid, (cy - y) / ry_lid)
            if rn <= 1.0:
                lid_pts.add((x, y))
                lid_rn[(x, y)] = rn
    for x in range(3, 29):
        lid_pts.add((x, 18))
        lid_pts.add((x, 19))
        lid_rn[(x, 18)] = abs(x - cx) / 13.0
        lid_rn[(x, 19)] = abs(x - cx) / 13.0

    lid_outline = border_of(lid_pts)
    for x, y in lid_pts:
        if (x, y) in lid_outline or y == 19:
            px(img, x, y, yellow[0])
            continue
        if y == 18:
            # Front overhanging brass lip
            if x <= 9:
                col = yellow[5]
            elif x <= 17:
                col = yellow[4]
            elif x <= 23:
                col = yellow[3]
            else:
                col = yellow[2]
            px(img, x, y, col)
            continue

        rn = lid_rn[(x, y)]
        # Raised semicircular outer rim molding
        if rn >= 0.80:
            if x <= 12 and y <= 14:
                col = yellow[5]
            elif x <= 18:
                col = yellow[4]
            elif x <= 23:
                col = yellow[3]
            else:
                col = yellow[2]
        elif rn >= 0.71:
            # Subtle inner rim groove
            col = yellow[2] if x <= 16 else yellow[1]
        elif 0.34 <= rn <= 0.43:
            # Embossed inner sun-disc ring on the 3/4 top dome
            col = yellow[5] if x <= 14 else (yellow[4] if x <= 18 else yellow[2])
        else:
            # Smooth 3D top-left lit brass dome shading
            light_d = math.hypot((x - 10.5) / 8.0, (y - 12.5) / 5.5)
            if light_d < 0.45:
                col = yellow[5]
            elif light_d < 0.95:
                col = yellow[4]
            elif light_d < 1.55:
                col = yellow[3]
            elif light_d < 2.05:
                col = yellow[2]
            else:
                col = yellow[1]
        px(img, x, y, col)

    # 4. Low indigo chest body (front face + corner posts + caravan feet, y = 20..28)
    draw.rectangle([4, 20, 27, 27], fill=navy[2], outline=navy[0])
    # Stubby corner feet at y = 28
    hline(img, 4, 8, 28, navy[0])
    hline(img, 23, 27, 28, navy[0])
    hline(img, 5, 7, 27, navy[2])
    hline(img, 24, 26, 27, navy[1])
    hline(img, 9, 22, 27, navy[0])

    # Shadow directly beneath overhanging brass lid
    hline(img, 5, 12, 20, navy[1])
    hline(img, 19, 26, 20, navy[0])

    # Left and right corner posts
    for y in range(21, 27):
        px(img, 5, y, navy[5] if y == 21 else navy[4])
        px(img, 6, y, navy[3])
        px(img, 25, y, navy[2])
        px(img, 26, y, navy[1])
    # Tiny brass corner rivets
    px(img, 5, 22, yellow[4])
    px(img, 5, 25, yellow[3])
    px(img, 26, 22, yellow[2])
    px(img, 26, 25, yellow[1])

    # Left recessed indigo panel (x = 7..12, y = 21..26) with dune relief
    for y in range(21, 27):
        for x in range(7, 13):
            if y == 21 or x == 7:
                col = navy[1]
            elif y == 26:
                col = navy[4]
            else:
                col = navy[3] if (x + y) % 3 != 0 else navy[2]
            px(img, x, y, col)
    px(img, 9, 24, navy[4])
    px(img, 10, 23, navy[5])
    px(img, 11, 24, navy[4])

    # Right recessed indigo panel (x = 19..24, y = 21..26) shaded darker
    for y in range(21, 27):
        for x in range(19, 25):
            if y == 21 or x == 19:
                col = navy[0] if y == 21 else navy[1]
            elif y == 26:
                col = navy[2]
            else:
                col = navy[2] if (x + y) % 3 == 0 else navy[1]
            px(img, x, y, col)
    px(img, 21, 24, navy[3])
    px(img, 22, 23, navy[3])
    px(img, 23, 24, navy[2])

    # 5. One large ornate brass clasp down the front (x = 12..19, y = 17..27)
    # Cast shadow on indigo chest to the right of the large clasp
    for y in range(20, 26):
        px(img, 19, y, navy[0])
    px(img, 18, 26, navy[0])

    # Upper hinge plate bridging lid rim
    draw.rectangle([12, 17, 19, 19], fill=yellow[3], outline=yellow[0])
    px(img, 13, 18, yellow[5])
    px(img, 14, 18, yellow[5])
    px(img, 15, 18, yellow[4])
    px(img, 16, 18, yellow[4])
    px(img, 17, 18, yellow[3])
    px(img, 18, 18, yellow[2])
    # Hinge barrel knuckles at y = 19
    for x, c in ((13, yellow[4]), (14, yellow[1]), (15, yellow[4]), (16, yellow[3]), (17, yellow[1]), (18, yellow[2])):
        px(img, x, 19, c)

    # Heavy vertical clasp body (x = 13..18, y = 20..25; tapered tip x = 14..17, y = 26..27)
    for y in range(20, 26):
        px(img, 13, y, yellow[0])
        px(img, 18, y, yellow[0])
        px(img, 14, y, yellow[5] if y <= 21 else yellow[4])
        px(img, 15, y, yellow[4] if y <= 21 else yellow[3])
        px(img, 16, y, yellow[3])
        px(img, 17, y, yellow[2] if y <= 23 else yellow[1])
    px(img, 13, 25, yellow[0])
    px(img, 18, 25, yellow[0])
    px(img, 14, 26, yellow[0])
    px(img, 15, 26, yellow[4])
    px(img, 16, 26, yellow[2])
    px(img, 17, 26, yellow[0])
    hline(img, 14, 17, 27, yellow[0])

    # Central raised sun-boss & dark keyhole on the large clasp
    px(img, 15, 21, yellow[5])
    px(img, 16, 21, yellow[4])
    px(img, 15, 22, yellow[0])
    px(img, 16, 22, yellow[0])
    px(img, 15, 23, yellow[0])
    px(img, 16, 23, yellow[1])
    px(img, 15, 24, yellow[4])
    px(img, 16, 24, yellow[2])

    return img


def draw_oasis_split_date_basket():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    straw = PAL["straw"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    soil = PAL["soil"]

    # 1. Soft opaque ground contact shadow under tipped basket and date bunch
    hline(img, 4, 29, 13, soil[0])
    hline(img, 5, 29, 14, soil[0])
    hline(img, 6, 17, 14, ink[0])
    hline(img, 20, 28, 14, ink[0])
    px(img, 30, 13, soil[0])

    # 2. Small braided base ear/handle loop at left end of tipped basket
    for rx, ry in ((1, 6), (1, 7), (1, 8), (2, 5), (2, 9)):
        px(img, rx, ry, straw[0])
    px(img, 2, 6, straw[4])
    px(img, 2, 7, straw[3])
    px(img, 2, 8, straw[1])

    # 3. Flattened palm basket body lying tipped on one edge (x = 3..17, y = 1..13)
    basket_rows = {
        1: (7, 15),
        2: (5, 16),
        3: (4, 17),
        4: (3, 17),
        5: (3, 17),
        6: (3, 17),
        7: (3, 17),
        8: (3, 17),
        9: (3, 17),
        10: (3, 16),
        11: (4, 16),
        12: (5, 15),
        13: (7, 15),
    }
    b_pts = set()
    for y, (x0, x1) in basket_rows.items():
        for x in range(x0, x1 + 1):
            b_pts.add((x, y))
    b_outline = border_of(b_pts)

    for x, y in b_pts:
        if (x, y) in b_outline:
            px(img, x, y, straw[0])
            continue
        weave = (x + y) % 3
        if y <= 3:
            # Sunlit 3/4 top plane crest
            col = straw[5] if (x <= 12 and weave != 2) else straw[4]
        elif y <= 6:
            # 3/4 top plane woven palm plait
            col = straw[4] if weave == 0 else (cedar[5] if weave == 1 and x <= 10 else straw[3])
        elif y == 7:
            # Tipped side-turn ridge
            col = straw[3] if weave != 2 else cedar[3]
        elif y <= 10:
            # Shaded front/lower curved wall
            col = straw[2] if weave == 0 else (cedar[2] if weave == 1 else straw[1])
        else:
            # Deep bottom shade near resting edge
            col = straw[1]
        px(img, x, y, col)

    # Split-weave palm seam detail along the upper side fold
    for sx, sy in ((8, 6), (9, 6), (10, 5), (11, 5)):
        px(img, sx, sy, straw[0])
    for sx, sy in ((9, 5), (10, 4), (11, 4)):
        px(img, sx, sy, straw[5])

    # 4. Tilted dark oval mouth and braided palm collar (x = 12..20, y = 2..13)
    for y in range(2, 14):
        for x in range(12, 21):
            dx = (x - 16.0) + 0.16 * (y - 7.5)
            dy = y - 7.5
            dm = math.hypot(dx / 3.7, dy / 5.4)
            if dm <= 1.04:
                if dm >= 0.87:
                    # Outer edge of braided oval rim
                    if x >= 16 or y <= 2 or y >= 13:
                        px(img, x, y, straw[0])
                    else:
                        px(img, x, y, straw[2] if y <= 7 else straw[1])
                elif dm >= 0.65:
                    # Thick braided palm mouth rim
                    twist = (x + y) % 2 == 0
                    if x <= 16:
                        if y <= 6:
                            col = straw[5] if twist else straw[4]
                        elif y <= 10:
                            col = straw[4] if twist else straw[3]
                        else:
                            col = straw[2]
                    else:
                        col = straw[3] if y <= 6 else straw[2]
                    px(img, x, y, col)
                else:
                    # Deep dark oval mouth interior
                    if x >= 17 and y <= 5:
                        col = wood[1]
                    elif dm >= 0.48:
                        col = wood[0]
                    else:
                        col = darkwood[0]
                    px(img, x, y, col)

    # 5. Woody golden date stalk emerging from the dark oval mouth
    px(img, 15, 7, cedar[3])
    px(img, 16, 7, cedar[4])
    px(img, 17, 7, cedar[5])
    px(img, 16, 8, wood[2])
    px(img, 17, 8, cedar[3])
    px(img, 18, 6, straw[4])
    px(img, 19, 6, straw[3])
    px(img, 18, 8, cedar[4])
    px(img, 19, 9, cedar[3])

    # 6. Single heavy bunch of plump amber dates spilling out onto the ground
    def draw_date(cx_b, cy_b, bright=1):
        # 4x3 plump oval berry with dark amber outline/crease & glossy top-left sheen
        outline_c = orange[0] if bright >= 1 else floorwood[0]
        for dy in range(-1, 3):
            for dx in range(-1, 4):
                if (dx in (-1, 3)) and (dy in (-1, 2)):
                    continue
                bx, by = cx_b + dx, cy_b + dy
                is_edge = (dx == -1 or dx == 3 or dy == -1 or dy == 2)
                if is_edge:
                    px(img, bx, by, outline_c)
                else:
                    if dx == 0 and dy == 0:
                        col = orange[5] if bright == 2 else (yellow[4] if bright == 3 else orange[4])
                    elif dx + dy <= 1:
                        col = orange[4] if bright >= 2 else orange[3]
                    elif dx == 2 and dy == 1:
                        col = orange[1] if bright >= 1 else floorwood[2]
                    else:
                        col = orange[3] if bright >= 2 else orange[2]
                    px(img, bx, by, col)

    # Painter's order from lower/back dates to upper/front sun-kissed dates in ONE heavy cluster
    berries = [
        (18, 10, 0),
        (27, 10, 1),
        (21, 10, 1),
        (24, 10, 1),
        (26, 8, 1),
        (17, 8, 2),
        (20, 8, 2),
        (23, 8, 2),
        (24, 6, 2),
        (19, 6, 3),
        (22, 6, 2),
    ]
    for bx, by, br in berries:
        draw_date(bx, by, br)

    # Re-touch golden stem twigs tucking over the nearest dates so the bunch hangs together
    px(img, 17, 7, cedar[5])
    px(img, 18, 7, cedar[4])
    px(img, 18, 6, straw[4])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main():
    random.seed(16)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-desert-fan-coral-loom-seat", (32, 32), draw_fan_coral_loom_seat()),
        ("fa-dune-caravan-sun-chest", (32, 32), draw_dune_caravan_sun_chest()),
        ("fa-oasis-split-date-basket", (32, 16), draw_oasis_split_date_basket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()