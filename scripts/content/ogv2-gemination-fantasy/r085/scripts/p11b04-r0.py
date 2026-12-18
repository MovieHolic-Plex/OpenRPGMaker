import math
import os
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {rgb for ramp in PAL.values() for rgb in ramp}


def put(img, x, y, rgb):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def hspan(img, x1, x2, y, rgb):
    for x in range(x1, x2 + 1):
        put(img, x, y, rgb)


def draw_stone_pebble(img, x0, y0, w, h, ramp):
    """Draws a crisp 3/4 top-down rounded-angular cave stone."""
    for dy in range(h):
        for dx in range(w):
            # Clip corners for organic stone shape
            if (dx == 0 or dx == w - 1) and (dy == 0 or dy == h - 1):
                continue
            if w >= 6 and dx == w - 1 and dy == 1:
                continue
            x, y = x0 + dx, y0 + dy
            is_border = (
                dy == 0
                or dy == h - 1
                or dx == 0
                or dx == w - 1
                or ((dx == 1 or dx == w - 2) and (dy == 0 or dy == h - 1))
            )
            # Check actual neighbors inside clipped mask
            in_up = not ((dx == 0 or dx == w - 1) and (dy - 1 == 0 or dy - 1 == h - 1)) and (
                not (w >= 6 and dx == w - 1 and dy - 1 == 1)
            ) and (dy - 1 >= 0)
            in_dn = not ((dx == 0 or dx == w - 1) and (dy + 1 == 0 or dy + 1 == h - 1)) and (
                not (w >= 6 and dx == w - 1 and dy + 1 == 1)
            ) and (dy + 1 < h)
            in_lt = not ((dx - 1 == 0 or dx - 1 == w - 1) and (dy == 0 or dy == h - 1)) and (
                not (w >= 6 and dx - 1 == w - 1 and dy == 1)
            ) and (dx - 1 >= 0)
            in_rt = not ((dx + 1 == 0 or dx + 1 == w - 1) and (dy == 0 or dy == h - 1)) and (
                not (w >= 6 and dx + 1 == w - 1 and dy == 1)
            ) and (dx + 1 < w)

            if not (in_up and in_dn and in_lt and in_rt):
                put(img, x, y, ramp[0])
            else:
                top_split = max(2, (h * 45) // 100)
                if dy <= top_split:
                    if dx <= w // 2 and dy <= 2:
                        put(img, x, y, ramp[5])
                    elif dx < w - 2:
                        put(img, x, y, ramp[4])
                    else:
                        put(img, x, y, ramp[3])
                else:
                    if dx <= w // 3:
                        put(img, x, y, ramp[2])
                    else:
                        put(img, x, y, ramp[1])


def draw_moss_cluster(img, clumps, ramp):
    """Renders overlapping puffy 3/4 cave moss cushions with outer ramp[0] outline and leafy texture."""
    w, h = img.size
    mask = {}
    for cx, cy, rx, ry, cid in clumps:
        for y in range(max(0, int(cy - ry - 2)), min(h, int(cy + ry + 3))):
            for x in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 3))):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                # Slight organic bumpy modulation
                ang = math.atan2(ny, nx)
                bump = 0.08 * math.sin(ang * 5.0 + cid * 1.7) + 0.05 * math.cos(ang * 3.0 - cid)
                d = nx * nx + ny * ny
                if d <= (1.0 + bump) ** 2:
                    # Later clumps in list sit slightly in front
                    mask[(x, y)] = (cid, cx, cy, rx, ry, nx, ny)

    for (x, y), (cid, cx, cy, rx, ry, nx, ny) in mask.items():
        # Exterior outline check across whole combined moss mass
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            put(img, x, y, ramp[0])
            continue

        # Check if touching a newer overlapping clump below/right -> dark crevice shadow
        crevice = False
        for ox, oy in ((x, y + 1), (x + 1, y)):
            if (ox, oy) in mask and mask[(ox, oy)][0] > cid:
                crevice = True
                break
        if crevice:
            put(img, x, y, ramp[1])
            continue

        # 3/4 top-left illumination within each clump
        # Top plane: ny < 0.25, front curve: ny >= 0.25
        light = -0.45 * nx - 0.72 * ny
        tex = ((x * 7 + y * 13 + cid * 5) % 7)
        if ny > 0.55:
            col = ramp[1] if nx > 0.1 else ramp[2]
        elif ny > 0.22:
            col = ramp[2] if (nx > 0.25 or tex == 0) else ramp[3]
        else:
            if light > 0.48 and tex != 1:
                col = ramp[6] if (light > 0.66 and tex in (2, 4)) else ramp[5]
            elif light > 0.10:
                col = ramp[5] if tex in (0, 3) else ramp[4]
            elif light > -0.22:
                col = ramp[4] if tex != 2 else ramp[3]
            else:
                col = ramp[3]
        put(img, x, y, col)


def make_cave_moss_flask_cache():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    pave = PAL["pavement"]
    fol = PAL["foliage"]
    moss_acc = PAL["moss"]
    fw = PAL["floorwood"]
    ced = PAL["cedar"]
    dw = PAL["darkwood"]
    yel = PAL["yellow"]
    stl = PAL["steel"]
    crm = PAL["cream"]

    # 1. Ground contact shadows (opaque dark ramp shades only)
    hspan(img, 3, 11, 24, ink[0])
    hspan(img, 4, 10, 25, ink[1])
    hspan(img, 5, 14, 28, ink[0])
    hspan(img, 6, 13, 29, ink[1])
    hspan(img, 12, 23, 26, ink[0])
    hspan(img, 15, 23, 27, ink[0])
    hspan(img, 17, 23, 28, ink[1])
    # Subtle drop shadow on floor beneath jutting neck & cork
    hspan(img, 24, 29, 23, ink[0])
    hspan(img, 25, 28, 24, ink[1])

    # 2. Back cave stones nestled behind moss and behind flask shoulder
    draw_stone_pebble(img, 3, 5, 6, 5, pave)
    draw_stone_pebble(img, 17, 4, 7, 6, pave)

    # 3. Main lush bright cave moss cushion on back/left
    back_clumps = [
        (12.0, 8.2, 6.2, 4.8, 1),
        (6.0, 13.0, 5.1, 4.8, 2),
        (11.2, 14.0, 4.8, 4.6, 3),
        (6.2, 19.2, 5.0, 4.5, 4),
    ]
    draw_moss_cluster(img, back_clumps, fol)
    # Small warm cave-moss spore accents on upper crown
    put(img, 10, 5, moss_acc[5])
    put(img, 11, 6, moss_acc[4])
    put(img, 4, 11, moss_acc[5])

    # 4. Leather water flask lying on its side in 3/4 view (jutting right)
    # Column profile: x -> (y_top, y_rim, y_bot)
    body_cols = {
        9: (12, 18, 22),
        10: (11, 19, 23),
        11: (10, 20, 24),
        12: (9, 20, 24),
        13: (9, 21, 25),
        14: (9, 21, 25),
        15: (9, 21, 25),
        16: (9, 21, 25),
        17: (9, 21, 25),
        18: (9, 21, 25),
        19: (10, 20, 24),
        20: (10, 20, 24),
        21: (11, 19, 23),
        22: (13, 18, 21),
    }

    for x, (yt, yr, yb) in body_cols.items():
        for y in range(yt, yb + 1):
            if y == yt or y == yb or x == 9:
                put(img, x, y, fw[0])
            elif y < yr:
                # 3/4 broad top face of leather flask
                if y == yt + 1:
                    put(img, x, y, fw[4] if 13 <= x <= 18 else fw[3])
                elif y == yr - 1:
                    # Stitched upper welt seam along front rim
                    if 13 <= x <= 20 and x % 2 == 1:
                        put(img, x, y, ced[6])
                    else:
                        put(img, x, y, fw[3])
                elif x >= 21:
                    put(img, x, y, fw[3] if y <= yt + 3 else fw[2])
                else:
                    # Pillowed saddle-leather highlight on upper-left swell
                    if 13 <= x <= 18 and y == yt + 2:
                        put(img, x, y, fw[5])
                    elif 13 <= x <= 16 and y == yt + 3:
                        put(img, x, y, fw[5])
                    elif x >= 19 and y >= yr - 3:
                        put(img, x, y, fw[3])
                    else:
                        put(img, x, y, fw[4])
            elif y == yr:
                # Front turn bevel
                put(img, x, y, fw[3] if x <= 19 else fw[2])
            else:
                # 3/4 vertical front thickness wall of flask
                dy_front = y - yr
                if dy_front == 1:
                    put(img, x, y, fw[2])
                elif dy_front == 2 and y < yb:
                    # Side leather seam line
                    put(img, x, y, fw[0] if x in (14, 19, 21) else fw[1])
                else:
                    put(img, x, y, fw[1])

    # Ensure watertight shoulder step outline at x=22
    put(img, 22, 12, fw[0])
    put(img, 22, 22, fw[0])

    # Dark leather harness strap wrapping vertically around flask body (x=16..18)
    for y in range(9, 26):
        if y == 9 or y == 25:
            hspan(img, 16, 18, y, dw[0])
        elif y < 18:
            put(img, 16, y, dw[2])
            put(img, 17, y, dw[5] if y <= 13 else dw[4])
            put(img, 18, y, dw[1])
        elif y <= 20:
            # Brass/gold buckle sitting on the 3/4 front-top turn
            if y == 18:
                put(img, 16, y, yel[5])
                put(img, 17, y, yel[4])
                put(img, 18, y, yel[3])
            elif y == 19:
                put(img, 16, y, yel[4])
                put(img, 17, y, dw[1])
                put(img, 18, y, yel[2])
            else:
                put(img, 16, y, yel[3])
                put(img, 17, y, yel[3])
                put(img, 18, y, yel[1])
        else:
            put(img, 16, y, dw[1])
            put(img, 17, y, dw[3] if y == 21 else dw[2])
            put(img, 18, y, dw[0])

    # Small carrying strap loop resting on cave floor in front of flask
    strap_loop = [
        (17, 26, dw[0]), (18, 26, dw[3]), (19, 26, dw[4]), (20, 26, dw[3]), (21, 26, dw[0]),
        (18, 27, dw[0]), (19, 27, dw[2]), (20, 27, dw[1]), (21, 27, dw[2]), (22, 27, dw[0]),
        (19, 28, dw[0]), (20, 28, dw[0]), (21, 28, dw[0]),
    ]
    for sx, sy, sc in strap_loop:
        put(img, sx, sy, sc)

    # Short narrow flask neck (x=23..24, y=14..20)
    for x in (23, 24):
        put(img, x, 14, fw[0])
        put(img, x, 15, fw[4])
        put(img, x, 16, fw[3])
        put(img, x, 17, fw[2])
        put(img, x, 18, fw[1])
        put(img, x, 19, fw[1])
        put(img, x, 20, fw[0])

    # Flared metallic bottle collar / mouth rim (x=25..26, y=13..21)
    for x in (25, 26):
        put(img, x, 13, stl[0])
        put(img, x, 21, stl[0])
    put(img, 25, 14, stl[6])
    put(img, 26, 14, stl[5])
    put(img, 25, 15, stl[5])
    put(img, 26, 15, stl[4])
    put(img, 25, 16, stl[4])
    put(img, 26, 16, stl[3])
    put(img, 25, 17, stl[3])
    put(img, 26, 17, stl[2])
    put(img, 25, 18, stl[2])
    put(img, 26, 18, stl[2])
    put(img, 25, 19, stl[1])
    put(img, 26, 19, stl[1])
    put(img, 25, 20, stl[1])
    put(img, 26, 20, stl[0])

    # Cylindrical tan cork stopper jutting out on the right (x=27..30, y=14..20)
    for x in (27, 28, 29):
        put(img, x, 14, crm[0])
        put(img, x, 20, crm[0])
    put(img, 27, 15, crm[5])
    put(img, 28, 15, crm[6])
    put(img, 29, 15, crm[5])

    put(img, 27, 16, crm[4])
    put(img, 28, 16, crm[2])  # natural cork pore speck
    put(img, 29, 16, crm[4])

    put(img, 27, 17, crm[3])
    put(img, 28, 17, crm[3])
    put(img, 29, 17, crm[4])  # end-cap rim highlight

    put(img, 27, 18, crm[2])
    put(img, 28, 18, crm[2])
    put(img, 29, 18, crm[3])

    put(img, 27, 19, crm[1])
    put(img, 28, 19, crm[1])
    put(img, 29, 19, crm[1])

    for y in range(15, 20):
        put(img, 30, y, crm[0])

    # 5. Foreground overlapping moss tufts & small stones half-burying left side of flask
    # Contact shadow cast by overlapping moss onto the leather flask
    for y in range(10, 16):
        put(img, 14, y, fw[2] if y <= 14 else fw[3])
    for y in range(16, 24):
        put(img, 13, y, fw[2] if y < 20 else fw[0])

    front_clumps = [
        (10.5, 12.2, 3.6, 3.0, 5),
        (9.6, 18.8, 3.7, 3.8, 6),
    ]
    draw_moss_cluster(img, front_clumps, fol)
    put(img, 9, 11, fol[6])
    put(img, 8, 17, fol[6])

    # Clustered small cave stones at bottom-left foreground
    draw_stone_pebble(img, 4, 22, 7, 6, pave)
    draw_stone_pebble(img, 10, 24, 5, 5, pave)

    return img


def make_basalt_map_weights():
    # Exact target size 32x16 px from sprite specification
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    crm = PAL["cream"]
    kuro = PAL["kuro"]
    teal = PAL["teal"]
    cha = PAL["cha"]
    moss = PAL["moss"]
    red = PAL["red"]

    # 1. Ground contact shadows underneath parchment front & front basalt weights
    hspan(img, 6, 25, 14, ink[0])
    put(img, 5, 14, ink[1])
    put(img, 26, 14, ink[1])
    for x in (2, 5, 26, 29):
        put(img, x, 15, ink[1])
    for x in (3, 4, 27, 28):
        put(img, x, 15, ink[0])

    # 2. Foreshortened 3/4 rolled-out parchment map (trapezoidal sheet y=2..13)
    for y in range(2, 12):
        if y <= 4:
            xl, xr = 4, 27
        elif y <= 8:
            xl, xr = 3, 28
        else:
            xl, xr = 2, 29

        if y == 2:
            for x in range(xl, xr + 1):
                if x == 15:
                    # Subtle organic wave nick on back edge
                    continue
                put(img, x, y, crm[0])
            continue

        put(img, xl, y, crm[0])
        put(img, xr, y, crm[0])

        # Slight rolled scroll curl along left and right vertical edges
        put(img, xl + 1, y, crm[6])
        put(img, xl + 2, y, crm[3])
        put(img, xr - 1, y, crm[4])
        put(img, xr - 2, y, crm[2])

        # Flat parchment top face shaded with top-left light falloff
        for x in range(xl + 3, xr - 2):
            if y == 3 and x == 15:
                put(img, x, y, crm[0])
                continue
            s = x + y
            if s < 16:
                col = crm[6] if (9 <= x <= 11 and y == 3) else crm[5]
            elif s < 26:
                col = crm[5] if y <= 5 else crm[4]
            elif s < 33:
                col = crm[4]
            else:
                col = crm[3]
            put(img, x, y, col)

    # Parchment front thickness wall (y=12) and front bottom outline (y=13)
    put(img, 2, 12, crm[0])
    put(img, 29, 12, crm[0])
    for x in range(3, 29):
        if x < 14:
            put(img, x, 12, crm[3])
        elif x <= 16:
            put(img, x, 12, crm[4])
        else:
            put(img, x, 12, crm[2])
    hspan(img, 2, 29, 13, crm[0])

    # 3. Legible RPG cartography details across the open parchment surface
    # Meandering river running top-to-bottom across map center
    river_segments = [
        (13, 3, teal[2]), (14, 3, teal[3]),
        (13, 4, teal[2]), (14, 4, teal[3]),
        (14, 5, teal[2]), (15, 5, teal[3]),
        (14, 6, teal[2]), (15, 6, teal[3]),
        (13, 7, cha[3]),  (14, 7, cha[5]),  # tiny wooden bridge crossing
        (13, 8, teal[2]), (14, 8, teal[3]), (15, 8, teal[4]),
        (14, 9, teal[2]), (15, 9, teal[3]),
        (15, 10, teal[2]), (16, 10, teal[3]),
        (15, 11, teal[2]), (16, 11, teal[3]),
    ]
    for rx, ry, rc in river_segments:
        put(img, rx, ry, rc)

    # Western mountain peaks & green forest dots
    mountains = [
        (9, 4, cha[2]),
        (8, 5, cha[2]), (9, 5, cha[5]), (10, 5, cha[3]), (11, 5, cha[2]),
        (10, 6, cha[2]), (11, 6, cha[4]), (12, 6, cha[3]),
        (9, 9, moss[2]), (10, 9, moss[3]),
        (8, 10, moss[2]), (10, 10, moss[1]),
    ]
    for mx, my, mc in mountains:
        put(img, mx, my, mc)

    # Dotted trail leading east across bridge to a crisp red 'X' destination
    for tx, ty in ((9, 7), (11, 7), (16, 7), (18, 6)):
        put(img, tx, ty, cha[2])

    red_x = [
        (20, 5, red[3]), (22, 5, red[2]),
        (21, 6, red[2]),
        (20, 7, red[3]), (22, 7, red[2]),
    ]
    for xx, xy, xc in red_x:
        put(img, xx, xy, xc)

    # Subtle eastern terrain ticks
    put(img, 19, 9, crm[2])
    put(img, 20, 9, cha[4])
    put(img, 21, 9, cha[4])
    put(img, 20, 10, crm[2])

    # 4. Four faceted dark grey basalt stone weights pinning the four corners
    # Cast shadows onto parchment next to weights
    for sx, sy, sc in (
        (7, 4, crm[1]), (7, 5, crm[1]), (5, 6, crm[2]), (6, 6, crm[1]),
        (25, 6, crm[2]), (26, 6, crm[1]), (27, 6, crm[1]),
        (7, 11, crm[2]), (7, 12, crm[1]),
    ):
        put(img, sx, sy, sc)

    # Top-left basalt weight (5x5, x=3..7, y=1..5)
    hspan(img, 4, 6, 1, kuro[0])
    top_left_rows = [
        (2, [kuro[0], kuro[6], kuro[5], kuro[4], kuro[0]]),
        (3, [kuro[0], kuro[5], kuro[4], kuro[4], kuro[0]]),
        (4, [kuro[0], kuro[3], kuro[2], kuro[1], kuro[0]]),
    ]
    for y, cols in top_left_rows:
        for i, c in enumerate(cols):
            put(img, 3 + i, y, c)
    hspan(img, 4, 6, 5, kuro[0])

    # Top-right basalt weight (5x5, x=24..28, y=1..5)
    hspan(img, 25, 27, 1, kuro[0])
    top_right_rows = [
        (2, [kuro[0], kuro[6], kuro[5], kuro[4], kuro[0]]),
        (3, [kuro[0], kuro[5], kuro[5], kuro[3], kuro[0]]),
        (4, [kuro[0], kuro[3], kuro[2], kuro[1], kuro[0]]),
    ]
    for y, cols in top_right_rows:
        for i, c in enumerate(cols):
            put(img, 24 + i, y, c)
    hspan(img, 25, 27, 5, kuro[0])

    # Bottom-left basalt weight (6x6, x=1..6, y=9..14)
    hspan(img, 2, 5, 9, kuro[0])
    bot_left_rows = [
        (10, [kuro[0], kuro[6], kuro[5], kuro[5], kuro[4], kuro[0]]),
        (11, [kuro[0], kuro[5], kuro[4], kuro[4], kuro[3], kuro[0]]),
        (12, [kuro[0], kuro[3], kuro[3], kuro[2], kuro[1], kuro[0]]),
        (13, [kuro[0], kuro[2], kuro[2], kuro[1], kuro[1], kuro[0]]),
    ]
    for y, cols in bot_left_rows:
        for i, c in enumerate(cols):
            put(img, 1 + i, y, c)
    hspan(img, 2, 5, 14, kuro[0])

    # Bottom-right basalt weight (6x6, x=25..30, y=9..14)
    hspan(img, 26, 29, 9, kuro[0])
    bot_right_rows = [
        (10, [kuro[0], kuro[6], kuro[5], kuro[4], kuro[4], kuro[0]]),
        (11, [kuro[0], kuro[5], kuro[4], kuro[4], kuro[3], kuro[0]]),
        (12, [kuro[0], kuro[3], kuro[2], kuro[2], kuro[1], kuro[0]]),
        (13, [kuro[0], kuro[2], kuro[2], kuro[1], kuro[1], kuro[0]]),
    ]
    for y, cols in bot_right_rows:
        for i, c in enumerate(cols):
            put(img, 25 + i, y, c)
    hspan(img, 26, 29, 14, kuro[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cave-moss-flask-cache", (32, 32), make_cave_moss_flask_cache()),
        ("fa-basalt-map-weights", (32, 16), make_basalt_map_weights()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()