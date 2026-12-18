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

TRANSPARENT = (0, 0, 0, 0)


def hex_to_rgba(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


def build_palette():
    pal = {}
    valid_rgbs = set()
    for name, shades in PALETTE_HEX.items():
        rgba_list = [hex_to_rgba(s) for s in shades]
        pal[name] = rgba_list
        for r, g, b, _ in rgba_list:
            valid_rgbs.add((r, g, b))
    return pal, valid_rgbs


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def fill_ellipse_math(img, cx, cy, rx, ry, color):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            val = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if val <= 1.0:
                img.putpixel((x, y), color)


def validate_sprite(img, expected_size, valid_rgbs, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_triplet_bath(p):
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)

    brass = p["yellow"]
    water = p["blue"]
    glass = p["glass"]
    spec = p["coolwhite"][5]
    iron = p["kuro"]
    sh_dark = p["ink"][0]
    sh_soft = p["pavement"][0]

    # 1. Soft opaque contact shadow under oval bath and side lug overhangs
    fill_ellipse_math(img, 24.2, 23.6, 18.2, 7.2, sh_soft)
    fill_ellipse_math(img, 24.0, 23.2, 17.2, 6.6, sh_dark)
    rect(img, 2, 21, 5, 22, sh_soft)
    rect(img, 42, 21, 45, 22, sh_soft)

    # Geometry helpers for low oval brass bath
    def in_top_rim(x, y):
        return ((x - 23.5) / 18.2) ** 2 + ((y - 16.2) / 7.2) ** 2 <= 1.0

    def in_bath_wall(x, y):
        if y < 16:
            return False
        if y <= 22:
            t = (y - 16.0) / 6.0
            rx = 18.2 * (1.0 - t) + 17.4 * t
            return abs(x - 23.5) <= rx
        return ((x - 23.5) / 17.4) ** 2 + ((y - 22.0) / 6.8) ** 2 <= 1.0

    def in_full_bath(x, y):
        return in_top_rim(x, y) or in_bath_wall(x, y)

    def in_inner_opening(x, y):
        return ((x - 23.5) / 15.8) ** 2 + ((y - 16.4) / 5.4) ** 2 <= 1.0

    def in_water(x, y):
        return in_inner_opening(x, y) and (((x - 23.5) / 15.8) ** 2 + ((y - 17.7) / 5.5) ** 2 <= 1.0)

    # 2. Front curved brass bath wall
    for y in range(9, 30):
        for x in range(5, 43):
            if in_bath_wall(x, y) and not in_top_rim(x, y):
                is_edge = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if not in_full_bath(x + dx, y + dy):
                        is_edge = True
                        break
                if is_edge:
                    put(img, x, y, brass[0])
                else:
                    u = (x - 23.5) / 17.4
                    if u < -0.78:
                        c = brass[2]
                    elif u < -0.55:
                        c = brass[3]
                    elif u < -0.22:
                        c = brass[5] if (-0.43 <= u <= -0.32 and y <= 24) else brass[4]
                    elif u < 0.18:
                        c = brass[3]
                    elif u < 0.56:
                        c = brass[2]
                    elif u < 0.86:
                        c = brass[1]
                    else:
                        c = brass[2]
                    # Under-rim shadow crease and decorative rivet seam
                    if in_top_rim(x, y - 1):
                        c = brass[1] if u >= -0.1 else brass[2]
                    elif in_top_rim(x, y - 3) and 11 <= x <= 36:
                        if x in (13, 20, 27, 34):
                            c = brass[4] if u < 0.35 else brass[3]
                        else:
                            c = brass[2] if u < 0.1 else brass[1]
                    put(img, x, y, c)

    # 3. Top rolled brass rim, inner brass wall, and blue water bath
    water_coords = set()
    for y in range(8, 25):
        for x in range(5, 43):
            if not in_top_rim(x, y):
                continue

            if not in_inner_opening(x, y):
                # Rolled brass rim
                outer_boundary = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if not in_full_bath(x + dx, y + dy):
                        outer_boundary = True
                        break
                front_rim_bottom = not in_top_rim(x, y + 1) and in_bath_wall(x, y + 1)
                inner_lip = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if in_inner_opening(x + dx, y + dy):
                        inner_lip = True
                        break

                if outer_boundary:
                    c = brass[0]
                elif front_rim_bottom:
                    c = brass[1] if x > 22 else brass[2]
                elif inner_lip and y < 16:
                    c = brass[1] if x < 24 else brass[2]
                else:
                    if x < 20 and y < 16:
                        c = brass[5] if x < 15 else brass[4]
                    elif x < 28 and y >= 16:
                        c = brass[4]
                    elif x >= 28 and y < 16:
                        c = brass[3]
                    else:
                        c = brass[3] if inner_lip else brass[2]
                put(img, x, y, c)
            elif not in_water(x, y):
                # Recessed inner back brass wall above water line
                if not in_inner_opening(x, y - 1):
                    c = brass[0] if x < 22 else brass[1]
                else:
                    c = brass[1] if x < 21 else (brass[2] if x < 31 else brass[3])
                put(img, x, y, c)
            else:
                # Blue water surface
                water_coords.add((x, y))
                if not in_water(x, y - 1):
                    c = water[1] if x < 23 else water[2]
                else:
                    if x < 18:
                        c = water[4] if y >= 17 else water[3]
                    elif x < 31:
                        c = water[4] if y >= 18 else water[3]
                    else:
                        c = water[3] if y >= 18 else water[2]
                put(img, x, y, c)

    # Surface ripples on open water
    for rx, ry in ((9, 16), (10, 16), (19, 15), (19, 20), (20, 20), (28, 15), (28, 20), (37, 17), (38, 17)):
        if (rx, ry) in water_coords:
            put(img, rx, ry, water[5])
    for rx, ry in ((9, 18), (19, 17), (28, 18), (37, 15)):
        if (rx, ry) in water_coords:
            put(img, rx, ry, water[2])

    # 4. Two black cast-iron lug handles on the left and right ends
    # Left lug (x=1..6, y=14..20)
    hline(img, 2, 5, 14, iron[0])
    hline(img, 2, 5, 20, iron[0])
    vline(img, 1, 15, 19, iron[0])
    vline(img, 6, 15, 19, iron[0])
    put(img, 2, 15, iron[4])
    put(img, 3, 15, iron[5])
    put(img, 4, 15, iron[4])
    put(img, 5, 15, iron[3])
    put(img, 2, 16, iron[3])
    put(img, 3, 16, iron[2])
    put(img, 4, 16, iron[2])
    put(img, 5, 16, iron[2])
    for ly in (17, 18):
        put(img, 2, ly, iron[2])
        put(img, 3, ly, TRANSPARENT)
        put(img, 4, ly, iron[0])
        put(img, 5, ly, iron[1])
    put(img, 2, 19, iron[1])
    put(img, 3, 19, iron[2])
    put(img, 4, 19, iron[1])
    put(img, 5, 19, iron[1])

    # Right lug (x=41..46, y=14..20)
    hline(img, 42, 45, 14, iron[0])
    hline(img, 42, 45, 20, iron[0])
    vline(img, 41, 15, 19, iron[0])
    vline(img, 46, 15, 19, iron[0])
    put(img, 42, 15, iron[3])
    put(img, 43, 15, iron[4])
    put(img, 44, 15, iron[4])
    put(img, 45, 15, iron[3])
    put(img, 42, 16, iron[2])
    put(img, 43, 16, iron[2])
    put(img, 44, 16, iron[2])
    put(img, 45, 16, iron[1])
    for ly in (17, 18):
        put(img, 42, ly, iron[1])
        put(img, 43, ly, iron[0])
        put(img, 44, ly, TRANSPARENT)
        put(img, 45, ly, iron[2])
    put(img, 42, 19, iron[1])
    put(img, 43, 19, iron[1])
    put(img, 44, 19, iron[1])
    put(img, 45, 19, iron[1])

    # 5. Three pear-shaped flasks rising shoulder-deep from the blue water
    def draw_pear_flask(x0, y0):
        # Submerged pear bulb silhouette visible beneath water line (dy = 15..17)
        submerged_rows = [
            (15, 0, [water[2], water[2], water[3], water[2], water[1], water[1], water[2], water[1]]),
            (16, 1, [water[2], water[3], water[2], water[1], water[1], water[2]]),
            (17, 2, [water[2], water[2], water[1], water[2]]),
        ]
        for dy, dx_off, cols in submerged_rows:
            yy = y0 + dy
            for i, col in enumerate(cols):
                xx = x0 + dx_off + i
                if (xx, yy) in water_coords:
                    put(img, xx, yy, col)

        # Above-water pear-shaped flask rows (dy = 0..13) + water meniscus ring (dy = 14)
        above_rows = [
            # Flared mouth lip in 3/4 view
            (0, 2, [glass[0], glass[0], glass[0], glass[0]]),
            (1, 1, [glass[0], spec, glass[6], glass[5], glass[3], glass[0]]),
            (2, 1, [glass[0], glass[5], glass[3], glass[2], glass[1], glass[0]]),
            # Slender cylindrical neck
            (3, 2, [glass[0], glass[6], glass[3], glass[0]]),
            (4, 2, [glass[0], spec, glass[4], glass[0]]),
            (5, 2, [glass[0], glass[5], glass[3], glass[0]]),
            # Conical pear taper
            (6, 1, [glass[0], glass[6], glass[4], glass[3], glass[2], glass[0]]),
            (7, 1, [glass[0], spec, glass[5], glass[3], glass[2], glass[0]]),
            (8, 1, [glass[0], glass[6], glass[4], glass[3], glass[4], glass[0]]),
            # Wide rounded pear shoulder plunging into water
            (9, 0, [glass[0], glass[5], spec, glass[4], glass[3], glass[2], glass[4], glass[0]]),
            (10, 0, [glass[0], glass[6], spec, glass[5], glass[3], glass[2], glass[5], glass[0]]),
            (11, 0, [glass[0], glass[6], glass[5], glass[4], glass[3], glass[2], glass[4], glass[0]]),
            (12, 0, [glass[0], glass[5], glass[4], glass[3], glass[2], glass[3], glass[4], glass[0]]),
            (13, 0, [glass[0], glass[4], glass[3], glass[3], glass[2], glass[2], glass[3], glass[0]]),
        ]
        for dy, dx_off, cols in above_rows:
            yy = y0 + dy
            for i, col in enumerate(cols):
                put(img, x0 + dx_off + i, yy, col)

        # Bright meniscus ring where water meets shoulder
        meniscus = [water[4], water[5], spec, water[5], water[5], water[4], water[4], water[2]]
        ym = y0 + 14
        for i, col in enumerate(meniscus):
            xx = x0 + i
            if (xx, ym) in water_coords:
                put(img, xx, ym, col)
        for sx in (x0 - 1, x0 + 8):
            if (sx, ym) in water_coords:
                put(img, sx, ym, water[5])

    draw_pear_flask(11, 2)
    draw_pear_flask(29, 2)
    draw_pear_flask(20, 3)

    return img


def draw_sulfur_nodule(p):
    w, h = 16, 16
    img = Image.new("RGBA", (w, h), TRANSPARENT)

    Y = p["yellow"]
    F = p["floorwood"]
    O = p["orange"]
    I0 = p["ink"][0]
    P0 = p["pavement"][0]

    tok = {
        ".": TRANSPARENT,
        "0": Y[0], "1": Y[1], "2": Y[2], "3": Y[3], "4": Y[4], "5": Y[5],
        "a": F[0], "b": F[1], "c": F[2], "d": F[3], "e": F[4], "f": F[5],
        "p": O[1], "q": O[2], "r": O[3], "s": O[4],
        "k": I0, "m": P0,
    }

    # Squat sulfur nodule: botryoidal crown of 5 blunt lemon-yellow knobs
    # above a fractured, stepped ochre mineral face along its base.
    grid = [
        "................",
        "....000..00.....",
        "...0554005430...",
        "..054432444320..",
        "..044422332220..",
        ".05532554324320.",
        ".04432544313320.",
        ".04332444322210.",
        ".0332fs332dq220.",
        ".afsrbfsrbcqcpa.",
        ".areebsqqcdccpa.",
        ".adqqcrddqccbba.",
        "..accbqppxccbba.",
        "..maaaaaaaaaakm.",
        "...mkkkkkkkkmm..",
        "................",
    ]
    tok["x"] = O[1]

    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            c = tok[ch]
            if c != TRANSPARENT:
                put(img, x, y, c)

    return img


def draw_powder_sifter(p):
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    dw = p["darkwood"]
    ced = p["cedar"]
    wd = p["wood"]
    st = p["steel"]
    org = p["orange"]
    red = p["red"]
    yel = p["yellow"]
    sh_dark = p["ink"][0]
    sh_soft = p["pavement"][0]

    # 1. Opaque contact shadow beneath low frame and saffron powder wedge
    rect(img, 3, 28, 41, 30, sh_soft)
    hline(img, 5, 39, 30, sh_soft)
    rect(img, 4, 28, 39, 29, sh_dark)
    hline(img, 11, 33, 30, sh_dark)

    # 2. Rear & base structure of the low dark frame
    # Rear cross-rail
    hline(img, 6, 37, 21, dw[4])
    hline(img, 6, 37, 22, dw[2])
    hline(img, 6, 37, 23, dw[0])

    # Dark catch-bed board between skids
    rect(img, 6, 24, 37, 26, dw[1])
    hline(img, 7, 36, 24, dw[2])

    # Rear bearing uprights
    rect(img, 6, 11, 8, 23, dw[1])
    vline(img, 6, 11, 23, dw[0])
    vline(img, 8, 11, 21, dw[0])
    rect(img, 35, 13, 37, 23, dw[1])
    vline(img, 35, 13, 21, dw[0])
    vline(img, 37, 13, 23, dw[0])

    # Left low splayed skid (3/4 perspective)
    draw.polygon([(5, 24), (8, 24), (6, 29), (3, 29), (3, 27)], fill=dw[2])
    draw.line([(5, 24), (3, 27)], fill=dw[0])
    draw.line([(3, 27), (3, 29), (6, 29)], fill=dw[0])
    draw.line([(8, 24), (6, 29)], fill=dw[0])
    put(img, 5, 25, dw[4])
    put(img, 6, 25, dw[4])
    put(img, 4, 26, dw[4])
    put(img, 5, 26, dw[3])

    # Right low splayed skid (3/4 perspective)
    draw.polygon([(35, 24), (38, 24), (40, 27), (40, 29), (37, 29)], fill=dw[1])
    draw.line([(38, 24), (40, 27), (40, 29), (37, 29)], fill=dw[0])
    draw.line([(35, 24), (37, 29)], fill=dw[0])
    put(img, 36, 25, dw[3])
    put(img, 37, 25, dw[3])
    put(img, 38, 26, dw[3])

    # Low front tie-rail
    hline(img, 6, 37, 27, dw[4])
    hline(img, 6, 37, 28, dw[2])
    hline(img, 6, 37, 29, dw[0])

    # 3. Wedge of saffron powder heaped beneath the drum's mesh belly
    left_face = [(16, 20), (11, 26), (14, 28)]
    front_face = [(16, 20), (28, 21), (30, 28), (14, 28)]
    right_face = [(28, 21), (33, 26), (30, 28)]

    draw.polygon(left_face, fill=org[4])
    draw.polygon(front_face, fill=org[3])
    draw.polygon(right_face, fill=org[1])

    # Sculpt 3D wedge shading, bright top-left crest, and rich saffron flecks
    wedge_mask = set()
    for y in range(19, 30):
        for x in range(10, 35):
            if img.getpixel((x, y)) in (org[4], org[3], org[1]):
                wedge_mask.add((x, y))

    rng = random.Random(2026)
    for x, y in sorted(wedge_mask):
        is_border = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in wedge_mask:
                is_border = True
                break
        if is_border:
            # Darkest saffron ramp outline around the powder wedge
            put(img, x, y, org[0])
        else:
            # Ridge line runs from (16, 20) to (28, 21)
            ridge_y = 20.0 + (x - 16.0) / 12.0
            if x <= 15:
                c = org[5] if y <= 24 else org[4]
            elif x >= 29:
                c = red[2] if (x + y) % 3 == 0 else org[1]
            else:
                depth = y - ridge_y
                if depth <= 1.3:
                    c = org[5] if x < 23 else yel[4]
                elif depth <= 3.2:
                    c = org[4] if x < 24 else org[3]
                elif depth <= 5.2:
                    c = org[3] if x < 22 else org[2]
                else:
                    c = org[2]
                # Saffron thread speckles
                roll = rng.randint(0, 9)
                if roll == 0 and depth > 1.8:
                    c = red[4] if x < 22 else red[3]
                elif roll == 1 and depth > 2.5:
                    c = org[5] if x < 20 else red[2]
            put(img, x, y, c)

    # Falling saffron powder grains sifting out of the mesh belly
    put(img, 18, 18, org[4])
    put(img, 22, 19, org[5])
    put(img, 26, 19, org[3])

    # 4. Tilted hexagonal sieve drum (left end raised, right end lowered by 3 px)
    def tilt_s(x):
        if x < 9:
            return 0
        if x > 33:
            return 3
        return ((x - 9) * 3) // 24

    # Extruded hexagonal sieve panels across x = 9..35
    for x in range(9, 36):
        s = tilt_s(x)
        y_r0 = 2 + s
        y_r1 = 6 + s
        y_r2 = 12 + s
        y_r3 = 16 + s

        # Skip pixels occupied by left end-cap (x <= 11 handled after) or beyond right hexagon
        if x == 34:
            y_top_lim, y_bot_lim = 7, 17
        elif x == 35:
            y_top_lim, y_bot_lim = 9, 15
        else:
            y_top_lim, y_bot_lim = y_r0, y_r3

        for y in range(y_top_lim, y_bot_lim + 1):
            if y == y_r0 or y == y_r3:
                put(img, x, y, ced[0])
            elif y == y_r1:
                put(img, x, y, ced[6] if x < 21 else ced[5])
            elif y == y_r2:
                put(img, x, y, ced[4] if x < 22 else ced[3])
            elif y < y_r1:
                # Top hexagonal mesh plane ( ~30% of drum height, top-lit )
                if y == y_r0 + 1 and x < 33:
                    c = st[5] if (x + y) % 2 == 0 else st[3]
                elif (x + y) % 2 == 0:
                    c = st[6] if x < 21 else st[5]
                else:
                    c = st[3] if y < y_r1 - 1 else org[2]
                put(img, x, y, c)
            elif y < y_r2:
                # Mid-front hexagonal mesh plane
                if (x + y) % 2 == 0:
                    c = st[4] if x < 25 else st[3]
                else:
                    if y >= y_r2 - 2:
                        c = org[3] if x < 23 else org[2]
                    else:
                        c = st[1]
                put(img, x, y, c)
            else:
                # Lower angled mesh belly with saffron visible inside mesh holes
                if (x + y) % 2 == 0:
                    c = st[3] if x < 23 else st[2]
                else:
                    c = org[2] if y == y_r2 + 1 else org[1]
                put(img, x, y, c)

    # Middle hexagonal wooden rib collar (x = 21..23, s = 1)
    put(img, 21, 3, ced[0])
    put(img, 21, 4, ced[5])
    put(img, 22, 5, ced[5])
    put(img, 22, 6, ced[5])
    vline(img, 23, 7, 13, ced[4])
    put(img, 23, 7, ced[6])
    put(img, 23, 13, ced[3])
    put(img, 22, 14, ced[2])
    put(img, 22, 15, ced[2])
    put(img, 21, 16, ced[1])
    put(img, 21, 17, ced[0])

    # Right hexagonal wooden end-collar (x = 33..35, s = 3)
    put(img, 33, 5, ced[0])
    put(img, 33, 6, ced[4])
    put(img, 34, 7, ced[0])
    put(img, 34, 8, ced[4])
    put(img, 35, 9, ced[0])
    vline(img, 35, 10, 14, ced[0])
    vline(img, 34, 9, 15, ced[3])
    put(img, 34, 9, ced[5])
    put(img, 34, 15, ced[2])
    put(img, 34, 16, ced[1])
    put(img, 34, 17, ced[0])
    put(img, 33, 18, ced[1])
    put(img, 33, 19, ced[0])

    # Left foreshortened 6-sided hexagonal end-cap (x = 7..11, y = 2..16)
    hex_cols = {
        7: (6, 12),
        8: (4, 14),
        9: (2, 16),
        10: (4, 14),
        11: (6, 12),
    }
    for hx, (hy1, hy2) in hex_cols.items():
        for hy in range(hy1, hy2 + 1):
            is_left_outer = (
                hx == 7
                or hy == hy1
                or hy == hy2
                or (hx == 8 and (hy <= 5 or hy >= 13))
            )
            is_right_rim = (
                hx == 11
                or (hx == 10 and (hy <= 5 or hy >= 13))
            )
            if is_left_outer and hx <= 9:
                c = ced[0]
            elif hy == 2 or hy == 16:
                c = ced[0]
            elif is_right_rim:
                c = ced[5] if hy <= 10 else ced[3]
            else:
                c = ced[4] if hy < 9 else (ced[3] if hy < 12 else ced[2])
            put(img, hx, hy, c)

    # Center iron axle flange on left hexagonal end-cap
    rect(img, 8, 8, 10, 10, st[0])
    put(img, 9, 8, st[5])
    put(img, 9, 9, st[3])
    put(img, 8, 9, st[4])

    # 5. Front bearing posts of the low dark frame & square side crank
    # Left bearing post (x = 4..6, y = 8..27) + short horizontal steel axle pin
    rect(img, 4, 8, 6, 27, dw[0])
    put(img, 5, 8, dw[5])
    vline(img, 5, 9, 26, dw[3])
    vline(img, 4, 9, 14, dw[0])
    put(img, 7, 8, st[0])
    put(img, 7, 9, st[5])
    put(img, 7, 10, st[0])

    # Right bearing post (x = 36..38, y = 11..27)
    rect(img, 36, 11, 38, 27, dw[0])
    put(img, 37, 11, dw[4])
    vline(img, 37, 12, 26, dw[2])

    # Square side crank on right end (x = 37..46, y = 5..14)
    # Square hub collar on bearing side
    rect(img, 37, 11, 39, 14, st[0])
    put(img, 38, 12, st[5])
    put(img, 38, 13, st[2])

    # Horizontal square crank throw going right (x = 39..43, y = 11..14)
    rect(img, 39, 11, 43, 14, st[0])
    hline(img, 39, 41, 12, st[5])
    hline(img, 39, 42, 13, st[2])

    # 90-degree vertical square crank arm going straight up (x = 40..43, y = 5..14)
    rect(img, 40, 5, 43, 11, st[0])
    vline(img, 41, 6, 12, st[5])
    put(img, 41, 6, st[6])
    vline(img, 42, 7, 13, st[3])
    put(img, 42, 13, st[2])

    # 90-degree horizontal square crank handle grip going right (x = 41..46, y = 5..8)
    hline(img, 41, 42, 5, st[0])
    put(img, 42, 6, st[5])
    put(img, 42, 7, st[2])
    put(img, 42, 8, st[0])
    rect(img, 43, 5, 46, 8, wd[0])
    hline(img, 43, 45, 6, wd[6])
    hline(img, 43, 45, 7, wd[4])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    pal, valid_rgbs = build_palette()

    sprites = [
        ("fa-triplet-bath", (48, 32), draw_triplet_bath(pal)),
        ("fa-sulfur-nodule", (16, 16), draw_sulfur_nodule(pal)),
        ("fa-powder-sifter", (48, 32), draw_powder_sifter(pal)),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, valid_rgbs, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()