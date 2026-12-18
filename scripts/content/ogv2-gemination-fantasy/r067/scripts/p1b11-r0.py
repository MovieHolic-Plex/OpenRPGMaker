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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height and col is not None:
        img.putpixel((x, y), col)


def fill_ellipse_shadow(img, cx, cy, rx, ry, outer_col, inner_col):
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.48:
                img.putpixel((x, y), inner_col)
            elif d <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    img.putpixel((x, y), outer_col)


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def draw_rolling_pin_wheelbarrow():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    red = PAL["red"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    dwood = PAL["darkwood"]
    asph = PAL["asphalt"]

    # 1. Soft stepped opaque ground contact shadows under legs, belly, and front wheel
    fill_ellipse_shadow(img, 17.0, 28.5, 5.8, 1.8, asph[1], asph[0])
    fill_ellipse_shadow(img, 41.0, 28.2, 5.2, 1.9, asph[1], asph[0])
    for x in range(21, 37):
        put_px(img, x, 29, asph[1])
        if 23 <= x <= 35:
            put_px(img, x, 28, asph[2])

    # 2. Far handlebar (upper-left) & far leg & far wheel fork
    # Far wooden grip
    for y in range(9, 12):
        for x in range(3, 8):
            if y == 9 or y == 11 or x == 3:
                put_px(img, x, y, dwood[0])
            else:
                put_px(img, x, y, dwood[3] if y == 10 else dwood[2])
    # Far steel bar to tray
    for x in range(7, 11):
        put_px(img, x, 9, steel[0])
        put_px(img, x, 10, steel[3])
        put_px(img, x, 11, steel[0])

    # Far support leg peeking behind near leg
    for i, y in enumerate(range(22, 28)):
        lx = 13 + (i // 3)
        put_px(img, lx - 1, y, steel[0])
        put_px(img, lx, y, steel[2])
        put_px(img, lx + 1, y, steel[0])

    # Far wheel fork strut behind wheel
    for x in range(34, 40):
        put_px(img, x, 17, steel[0])
        put_px(img, x, 18, steel[2])
        put_px(img, x, 19, steel[0])

    # 3. Single wheel on right (3/4 top-down: visible left-top tire tread + circular side face)
    wcx, wcy = 41.2, 21.0
    for y in range(14, 29):
        for x in range(36, 47):
            # Tread ellipse shifted top-left + main face ellipse
            d_face = ((x - 41.5) / 4.6) ** 2 + ((y - 21.2) / 6.4) ** 2
            d_tread = ((x - 40.3) / 4.6) ** 2 + ((y - 20.6) / 6.4) ** 2
            if d_face <= 1.0 or d_tread <= 1.0:
                # Check outer boundary for tire outline
                is_edge = True
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    df2 = ((nx - 41.5) / 4.6) ** 2 + ((ny - 21.2) / 6.4) ** 2
                    dt2 = ((nx - 40.3) / 4.6) ** 2 + ((ny - 20.6) / 6.4) ** 2
                    if df2 <= 1.0 or dt2 <= 1.0:
                        continue
                    is_edge = False
                    break
                if not is_edge:
                    put_px(img, x, y, kuro[0])
                else:
                    # Hub check
                    d_hub = ((x - 41.8) / 2.2) ** 2 + ((y - 21.2) / 3.0) ** 2
                    if d_hub <= 1.0:
                        if d_hub > 0.62:
                            put_px(img, x, y, steel[1])
                        elif x <= 41 and y <= 21:
                            put_px(img, x, y, steel[5])
                        else:
                            put_px(img, x, y, steel[3])
                    elif d_face > 1.0:
                        # Top-left tire tread thickness
                        put_px(img, x, y, kuro[4] if y < 20 else kuro[3])
                    else:
                        # Tire sidewall
                        if x + y < 61:
                            put_px(img, x, y, kuro[3])
                        elif x + y < 64:
                            put_px(img, x, y, kuro[2])
                        else:
                            put_px(img, x, y, kuro[1])

    # 4. Red low wheelbarrow tray — top opening (3/4 top-down interior + back/side rims)
    # Tray top plane spans y=7..16, x=8..37 with curved barrow nose on right
    def tray_top_x_bounds(y):
        if y == 7:
            return (10, 33)
        if y == 8:
            return (9, 35)
        if y == 9:
            return (9, 36)
        if y == 10:
            return (9, 37)
        if y in (11, 12, 13):
            return (8, 37)
        if y == 14:
            return (8, 36)
        if y == 15:
            return (8, 35)
        if y == 16:
            return (8, 34)
        return None

    for y in range(7, 17):
        b = tray_top_x_bounds(y)
        if not b:
            continue
        xl, xr = b
        for x in range(xl, xr + 1):
            if y == 7:
                put_px(img, x, y, red[0])
            elif y == 8:
                if x in (xl, xr):
                    put_px(img, x, y, red[0])
                elif x < 24:
                    put_px(img, x, y, red[5] if x % 5 != 0 else red[4])
                else:
                    put_px(img, x, y, red[4])
            elif x == xl:
                put_px(img, x, y, red[0])
            elif x == xl + 1 and y < 16:
                put_px(img, x, y, red[5] if y < 13 else red[4])
            elif x == xr:
                put_px(img, x, y, red[0])
            elif x == xr - 1 and y < 16:
                put_px(img, x, y, red[3] if y < 12 else red[4])
            elif y == 9:
                # Overhang shadow directly inside back rolled lip
                put_px(img, x, y, red[1])
            elif y == 10:
                put_px(img, x, y, red[1] if x > 28 else red[2])
            else:
                # Deep tray interior floor
                put_px(img, x, y, red[1] if x > 31 else red[2])

    # 5. Red tray sloped front face (y=16..23) + rolled front rim (y=15..16)
    front_bounds = {
        16: (8, 35),
        17: (8, 35),
        18: (9, 35),
        19: (9, 34),
        20: (10, 34),
        21: (10, 33),
        22: (11, 32),
        23: (12, 30),
    }
    for y, (xl, xr) in front_bounds.items():
        for x in range(xl, xr + 1):
            if y == 23 or x == xl or x == xr:
                put_px(img, x, y, red[0])
            elif y == 16:
                # Bright rolled front lip of the low tray
                if x < 25:
                    put_px(img, x, y, red[5])
                elif x < 32:
                    put_px(img, x, y, red[4])
                else:
                    put_px(img, x, y, red[3])
            elif y == 17:
                # Subtle crease below rolled lip, lit on left
                put_px(img, x, y, red[3] if x < 26 else red[2])
            else:
                # Lit left-front pan sloping into shaded curved nose on right
                if x < 16 and y < 21:
                    put_px(img, x, y, red[4])
                elif x < 26 and y < 22:
                    put_px(img, x, y, red[3])
                elif x < 30 and y < 22:
                    put_px(img, x, y, red[2])
                else:
                    put_px(img, x, y, red[1])

    # Nose curve bridge on right side connecting top nose (37, 11..13) to front wall
    put_px(img, 36, 15, red[0])
    put_px(img, 35, 15, red[3])
    put_px(img, 36, 14, red[2])
    put_px(img, 37, 14, red[0])

    # 6. Near steel frame bar, near wooden/dark grip, front wheel fork & near V-leg
    # Near handlebar grip (x=1..6, y=16..18)
    for y in range(16, 19):
        for x in range(1, 7):
            if y in (16, 18) or x == 1:
                put_px(img, x, y, dwood[0])
            else:
                put_px(img, x, y, dwood[4] if x < 5 else dwood[3])
    put_px(img, 2, 17, dwood[5])

    # Near steel frame tube sloping from grip under tray to wheel hub (41, 21)
    frame_pts = [
        (6, 17), (7, 18), (8, 19), (9, 20), (10, 21), (11, 22),
        (12, 23), (13, 24), (14, 24), (15, 24), (16, 24), (17, 24),
        (18, 24), (19, 24), (20, 24), (21, 24), (22, 24), (23, 24),
        (24, 24), (25, 24), (26, 24), (27, 24), (28, 24), (29, 24),
        (30, 24), (31, 23), (32, 23), (33, 23), (34, 22), (35, 22),
        (36, 22), (37, 22), (38, 21), (39, 21), (40, 21), (41, 21),
    ]
    for fx, fy in frame_pts:
        put_px(img, fx, fy - 1, steel[0])
        put_px(img, fx, fy, steel[4] if fx < 26 else steel[5])
        put_px(img, fx, fy + 1, steel[0])
    # Bright axle bolt at wheel center
    put_px(img, 41, 21, steel[6])
    put_px(img, 42, 21, steel[2])
    put_px(img, 42, 20, steel[0])
    put_px(img, 42, 22, steel[0])

    # Near V-shaped steel support leg under rear of tray
    leg_left = [(13, 25), (14, 26), (15, 27), (16, 28)]
    leg_right = [(22, 25), (21, 26), (19, 27), (18, 28)]
    for lx, ly in leg_left:
        put_px(img, lx - 1, ly, steel[0])
        put_px(img, lx, ly, steel[4])
        put_px(img, lx + 1, ly, steel[0])
    for lx, ly in leg_right:
        put_px(img, lx - 1, ly, steel[0])
        put_px(img, lx, ly, steel[3])
        put_px(img, lx + 1, ly, steel[0])
    for lx in range(16, 19):
        put_px(img, lx, 28, steel[4])
        put_px(img, lx, 29, steel[0])
    put_px(img, 17, 27, steel[0])

    # 7. Three thick maple rolling pins lying crosswise across the low tray
    # Each barrel is 6px wide (c..c+5), centered narrow 4px handles (c+1..c+4) jutting beyond both sides
    pins = [
        (12, 0),   # left rolling pin
        (19, -1),  # middle rolling pin (slightly raised/nested in heap)
        (26, 0),   # right rolling pin
    ]

    for c, dy in pins:
        # Far narrow handle jutting beyond the back rim (y = 2+dy .. 5+dy)
        put_px(img, c + 2, 2 + dy, cedar[0])
        put_px(img, c + 3, 2 + dy, cedar[0])
        for hy in range(3 + dy, 6 + dy):
            put_px(img, c + 1, hy, cedar[0])
            put_px(img, c + 2, hy, cedar[6] if hy == 3 + dy else cedar[5])
            put_px(img, c + 3, hy, cedar[4] if hy == 3 + dy else cedar[3])
            put_px(img, c + 4, hy, cedar[0])

        # Shoulder crease & rounded back end of thick maple barrel
        put_px(img, c + 1, 6 + dy, cedar[0])
        put_px(img, c + 2, 6 + dy, cedar[0])
        put_px(img, c + 3, 6 + dy, cedar[0])
        put_px(img, c + 4, 6 + dy, cedar[0])

        # Thick cylindrical maple barrel spanning across the tray (y = 7+dy .. 15+dy)
        y_barrel_end = 15 + dy
        for by in range(7 + dy, y_barrel_end):
            put_px(img, c, by, cedar[0])
            put_px(img, c + 1, by, cedar[5])
            # Subtle maple wood grain along highlight & midtone
            if by == 10 + dy:
                put_px(img, c + 2, by, cedar[5])
                put_px(img, c + 3, by, cedar[3])
            elif by == 12 + dy:
                put_px(img, c + 1, by, cedar[4])
                put_px(img, c + 2, by, cedar[6])
                put_px(img, c + 3, by, cedar[4])
            else:
                put_px(img, c + 2, by, cedar[6])
                put_px(img, c + 3, by, cedar[4])
            put_px(img, c + 4, by, cedar[2])
            put_px(img, c + 5, by, cedar[0])

        # 3/4 circular front bevel & shaded end-face of thick cylinder before front rim
        put_px(img, c, y_barrel_end - 1, cedar[0])
        put_px(img, c + 1, y_barrel_end - 1, cedar[4])
        put_px(img, c + 2, y_barrel_end - 1, cedar[5])
        put_px(img, c + 3, y_barrel_end - 1, cedar[3])
        put_px(img, c + 4, y_barrel_end - 1, cedar[2])
        put_px(img, c + 5, y_barrel_end - 1, cedar[0])

        put_px(img, c, y_barrel_end, cedar[0])
        put_px(img, c + 1, y_barrel_end, cedar[2])
        put_px(img, c + 2, y_barrel_end, cedar[0])
        put_px(img, c + 3, y_barrel_end, cedar[0])
        put_px(img, c + 4, y_barrel_end, cedar[1])
        put_px(img, c + 5, y_barrel_end, cedar[0])

        # Cast shadow of jutting front handle onto the red tray front wall
        for sy in range(17, 22 + dy):
            if sy <= 22:
                put_px(img, c + 5, sy, red[1])
        if 22 + dy <= 22:
            put_px(img, c + 2, 22 + dy, red[1])
            put_px(img, c + 3, 22 + dy, red[1])
            put_px(img, c + 4, 22 + dy, red[1])

        # Narrow front handle jutting forward over the tray's front rim (y = 16+dy .. 21+dy)
        for hy in range(y_barrel_end + 1, 21 + dy):
            put_px(img, c + 1, hy, cedar[0])
            if hy == 20 + dy:
                put_px(img, c + 2, hy, cedar[4])
                put_px(img, c + 3, hy, cedar[2])
            elif hy <= y_barrel_end + 2:
                put_px(img, c + 2, hy, cedar[6])
                put_px(img, c + 3, hy, cedar[4])
            else:
                put_px(img, c + 2, hy, cedar[5])
                put_px(img, c + 3, hy, cedar[3])
            put_px(img, c + 4, hy, cedar[0])
        put_px(img, c + 2, 21 + dy, cedar[0])
        put_px(img, c + 3, 21 + dy, cedar[0])

    _ = draw
    return img


def draw_stacked_felt_slippers():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    blue = PAL["blue"]
    cream = PAL["cream"]
    asph = PAL["asphalt"]

    # 1. Soft stepped opaque ground shadow beneath the low 3-slipper stack
    for x in range(3, 13):
        put_px(img, x, 12, asph[0] if 5 <= x <= 10 else asph[1])
    for x in range(4, 21):
        put_px(img, x, 13, asph[0] if 9 <= x <= 18 else asph[1])
    for x in range(11, 29):
        put_px(img, x, 14, asph[0] if 17 <= x <= 26 else asph[1])
    for x in range(19, 28):
        put_px(img, x, 15, asph[1])

    # 14x12 pixel template for one broad blue felt slipper in 3/4 top-down view:
    # - Plush cream-lined opening clearly visible on top (dy=1..4)
    # - Broad felt forefoot/vamp (dy=4..9)
    # - Round upturned toe curling upward off the ground at front-right (dx=10..13, dy=4..9)
    cmap = {
        "O": blue[0],
        "1": blue[1],
        "2": blue[2],
        "3": blue[3],
        "4": blue[4],
        "5": blue[5],
        "c": cream[0],
        "d": cream[1],
        "m": cream[2],
        "k": cream[3],
        "l": cream[4],
        "C": cream[5],
        "W": cream[6],
    }

    slipper_rows = [
        "..OOOOOO......",  # dy=0: rounded heel back rim
        ".OOWWWWCCO....",  # dy=1: bright cream upper collar lining
        "OOWcdddmClO...",  # dy=2: deep hollow foot opening inside plush cream collar
        "O2CddmmmClO...",  # dy=3: shadowed cream insole + plush cream collar roll
        "O23lCCCll4OOO.",  # dy=4: front cream collar roll; upturned toe dome rises at dx=10..12
        "O233444444554O",  # dy=5: broad blue felt vamp + bright upturned round toe tip (55)
        "O223455444543O",  # dy=6: soft felt top sheen + broad rounded forefoot
        ".O22344443332O",  # dy=7: broad felt body & upturned round front toe curve
        ".O12233333221O",  # dy=8: shaded lower felt curve; toe tip lifts at dx=13
        "..O122222211O.",  # dy=9: upturned toe underside curving off floor
        "..OO111111OO..",  # dy=10: dark felt sole seam
        "...OOOOOOOO...",  # dy=11: flat bottom outline under heel/midfoot
    ]

    def stamp_slipper(ox, oy, cast_shadow_on_prev=False):
        if cast_shadow_on_prev:
            # Dark blue felt contact shadow cast onto the slipper nested underneath
            for sy in range(oy + 5, oy + 11):
                for sx in (ox + 13, ox + 14):
                    if 0 <= sx < 32 and 0 <= sy < 16:
                        cur = img.getpixel((sx, sy))
                        if cur[3] == 255 and cur != blue[0]:
                            put_px(img, sx, sy, blue[1])
            for sx in range(ox + 9, ox + 14):
                sy = oy + 10
                if 0 <= sx < 32 and 0 <= sy < 16:
                    cur = img.getpixel((sx, sy))
                    if cur[3] == 255 and cur != blue[0]:
                        put_px(img, sx, sy, blue[1])

        for dy, row in enumerate(slipper_rows):
            for dx, ch in enumerate(row):
                if ch != ".":
                    put_px(img, ox + dx, oy + dy, cmap[ch])

        # Subtle wool felt texture flecks
        put_px(img, ox + 7, oy + 6, blue[5])
        put_px(img, ox + 5, oy + 7, blue[3])
        put_px(img, ox + 8, oy + 8, blue[2])

    # Draw bottom-to-top in low nested stack: right (bottom), middle, left (top)
    stamp_slipper(17, 3, cast_shadow_on_prev=False)
    stamp_slipper(9, 2, cast_shadow_on_prev=True)
    stamp_slipper(1, 1, cast_shadow_on_prev=True)

    return img


def draw_star_blossom(img, cx, cy, tips, waists, throat_xy, stamen_pts):
    yel = PAL["yellow"]
    org = PAL["orange"]

    # Build 10-vertex fused star-bell polygon
    poly = []
    for i in range(5):
        poly.append(tips[i])
        poly.append(waists[i])

    w, h = img.size
    mask = [[False] * w for _ in range(h)]
    min_x = max(0, int(min(p[0] for p in poly)) - 1)
    max_x = min(w - 1, int(max(p[0] for p in poly)) + 1)
    min_y = max(0, int(min(p[1] for p in poly)) - 1)
    max_y = min(h - 1, int(max(p[1] for p in poly)) + 1)

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            if point_in_poly(x + 0.5, y + 0.5, poly):
                mask[y][x] = True

    tx, ty = throat_xy
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            if not mask[y][x]:
                continue
            # 4-neighbor boundary check for 1px dark material outline
            is_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
                    is_border = True
                    break
            if is_border:
                # Top-left outline yellow[0], lower-right shaded outline orange[0]
                col = yel[0] if (x - cx) + (y - cy) <= 1.5 else org[0]
                put_px(img, x, y, col)
            else:
                dist = math.hypot(x - tx, y - ty)
                light_bias = (cx - x) * 0.45 + (cy - y) * 0.55
                if dist <= 1.9:
                    col = org[2]
                elif dist <= 3.1:
                    col = org[3] if light_bias < 0.8 else org[4]
                elif dist <= 4.3:
                    col = yel[3] if light_bias >= -0.3 else org[4]
                else:
                    if light_bias >= 1.8:
                        col = yel[5]
                    elif light_bias >= -0.6:
                        col = yel[4]
                    else:
                        col = yel[3]
                put_px(img, x, y, col)

    # Radial squash-blossom petal midribs toward each tip
    for tip_x, tip_y in tips:
        vx = tip_x - tx
        vy = tip_y - ty
        length = math.hypot(vx, vy)
        if length > 0:
            for step in (2.6, 3.6, 4.6):
                rx = int(round(tx + vx * (step / length)))
                ry = int(round(ty + vy * (step / length)))
                if 0 <= rx < w and 0 <= ry < h and mask[ry][rx]:
                    cur = img.getpixel((rx, ry))
                    if cur not in (yel[0], org[0]):
                        rib_col = yel[5] if (rx - cx) + (ry - cy) < 0 else org[4]
                        put_px(img, rx, ry, rib_col)

    # Central golden stamen inside deep orange throat
    for idx, (sx, sy) in enumerate(stamen_pts):
        put_px(img, sx, sy, PAL["cream"][6] if idx == 0 else yel[5])


def draw_pumpkin_flower_bucket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(7)
    _ = rng

    blue = PAL["blue"]
    steel = PAL["steel"]
    fol = PAL["foliage"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    asph = PAL["asphalt"]

    # 1. Soft stepped opaque ground shadow beneath the squat tin pail
    fill_ellipse_shadow(img, 15.5, 28.6, 9.2, 2.2, asph[1], asph[0])

    # 2. Squat blue tin pail — back rim & dark interior (3/4 top-down ellipse at y=13..18)
    for y in range(13, 19):
        for x in range(6, 26):
            d_out = ((x - 15.5) / 9.6) ** 2 + ((y - 16.0) / 2.6) ** 2
            d_in = ((x - 15.5) / 8.3) ** 2 + ((y - 16.2) / 1.7) ** 2
            if d_out <= 1.0:
                if y <= 14:
                    put_px(img, x, y, blue[0])
                elif d_in <= 1.0:
                    put_px(img, x, y, blue[0] if y == 15 else blue[1])
                else:
                    put_px(img, x, y, blue[4] if x < 16 else blue[3])

    # 3. Thick green squash stems & small sepal leaves emerging from inside the pail
    stem_pixels = [
        (10, 13, fol[3]), (11, 13, fol[4]), (11, 14, fol[3]), (12, 14, fol[2]),
        (11, 15, fol[3]), (12, 15, fol[2]), (12, 16, fol[1]),
        (15, 13, fol[4]), (15, 14, fol[3]), (16, 14, fol[2]), (15, 15, fol[2]), (16, 15, fol[1]),
        (19, 13, fol[4]), (20, 13, fol[3]), (19, 14, fol[3]), (20, 14, fol[2]),
        (18, 15, fol[2]), (19, 15, fol[1]), (20, 15, fol[1]),
    ]
    for sx, sy, sc in stem_pixels:
        put_px(img, sx, sy, sc)

    # Small serrated green leaf / sepal spray on left rim & right rim
    left_leaf = [
        (4, 14, fol[0]), (5, 13, fol[0]), (6, 13, fol[0]), (7, 13, fol[0]),
        (5, 14, fol[5]), (6, 14, fol[4]), (7, 14, fol[3]), (8, 14, fol[2]),
        (4, 15, fol[0]), (5, 15, fol[4]), (6, 15, fol[3]), (7, 15, fol[2]), (8, 15, fol[0]),
        (5, 16, fol[0]), (6, 16, fol[0]), (7, 16, fol[0]),
    ]
    right_leaf = [
        (24, 12, fol[0]), (25, 12, fol[0]), (26, 13, fol[0]), (27, 13, fol[0]),
        (23, 13, fol[3]), (24, 13, fol[4]), (25, 13, fol[5]), (26, 14, fol[4]), (27, 14, fol[0]),
        (23, 14, fol[2]), (24, 14, fol[3]), (25, 14, fol[3]), (26, 15, fol[0]),
        (24, 15, fol[0]), (25, 15, fol[0]),
    ]
    for lx, ly, lc in left_leaf + right_leaf:
        put_px(img, lx, ly, lc)

    # 4. Squat blue enameled tin pail — body, rolled front rim, horizontal rib & wire bail
    for y in range(16, 29):
        # Taper gently from half-width 9.5 at y=16 to 7.6 at y=27
        t_y = (y - 16) / 11.0
        half_w = 9.5 - 1.8 * t_y
        # Curved bottom profile
        for x in range(5, 27):
            dx = x - 15.5
            if abs(dx) > half_w:
                continue
            # Elliptical bottom cutoff
            bot_y = 26.8 + 1.45 * math.sqrt(max(0.0, 1.0 - (dx / max(half_w, 0.1)) ** 2))
            if y > bot_y + 0.35:
                continue

            # Front top edge follows the front half of the rim ellipse
            front_rim_y = 16.0 + 2.2 * math.sqrt(max(0.0, 1.0 - (dx / 9.5) ** 2))
            if y < front_rim_y - 0.55:
                continue

            # Outline check (left, right, bottom)
            is_left = abs(dx + half_w) < 1.05
            is_right = abs(dx - half_w) < 1.05
            is_bottom = y >= bot_y - 0.65
            if is_left or is_right or is_bottom:
                put_px(img, x, y, blue[0])
                continue

            # Normalized horizontal position across cylinder [0..1]
            u = (dx + half_w) / (2.0 * half_w)

            # Front rolled rim band
            if abs(y - front_rim_y) <= 0.65:
                if u < 0.55:
                    put_px(img, x, y, blue[5])
                elif u < 0.80:
                    put_px(img, x, y, blue[4])
                else:
                    put_px(img, x, y, blue[3])
                continue

            # Subtle dark crease right beneath rolled rim
            if 0.65 < (y - front_rim_y) <= 1.55:
                put_px(img, x, y, blue[2] if u < 0.45 else blue[1])
                continue

            # Stamped horizontal tin rib midway down squat body
            rib_y = 22.0 + 1.3 * math.sqrt(max(0.0, 1.0 - (dx / half_w) ** 2))
            if abs(y - rib_y) <= 0.48:
                if u < 0.35:
                    put_px(img, x, y, blue[5])
                elif u < 0.70:
                    put_px(img, x, y, blue[4])
                else:
                    put_px(img, x, y, blue[2])
                continue

            # Cylindrical enameled tin shading with glossy front-left specular column
            if u < 0.13:
                col = blue[3]
            elif u < 0.24:
                col = blue[5]
            elif u < 0.38:
                col = blue[4]
            elif u < 0.64:
                col = blue[3]
            elif u < 0.83:
                col = blue[2]
            else:
                col = blue[1]
            put_px(img, x, y, col)

    # Steel side handle lugs on left & right of rim + curved steel wire bail handle
    for ly in (16, 17, 18):
        put_px(img, 5, ly, steel[0])
        put_px(img, 26, ly, steel[0])
    put_px(img, 6, 16, steel[0])
    put_px(img, 6, 17, steel[5])
    put_px(img, 6, 18, steel[3])
    put_px(img, 25, 16, steel[0])
    put_px(img, 25, 17, steel[3])
    put_px(img, 25, 18, steel[2])

    # Curved wire bail handle resting across lower front of pail
    for x in range(6, 26):
        u = (x - 15.5) / 9.8
        by = int(round(18.0 + 7.2 * math.sqrt(max(0.0, 1.0 - u * u))))
        if 18 <= by <= 26:
            # Drop shadow 1px below wire on pail body
            if by + 1 <= 26 and img.getpixel((x, by + 1)) not in ((0, 0, 0, 0), blue[0]):
                put_px(img, x, by + 1, blue[1])
            put_px(img, x, by, steel[5] if x < 14 else (steel[4] if x < 20 else steel[2]))

    # 5. Blossom 1 (Upper-Left Large Golden Squash Blossom flaring above pail)
    # Green calyx base connecting to left stem
    for cx_p, cy_p, cc in [
        (9, 12, fol[0]), (10, 12, fol[4]), (11, 12, fol[3]), (12, 12, fol[0]),
        (9, 13, fol[0]), (10, 13, fol[5]), (11, 13, fol[3]), (12, 13, fol[2]), (13, 13, fol[0]),
        (10, 14, fol[0]), (11, 14, fol[4]), (12, 14, fol[0]),
    ]:
        put_px(img, cx_p, cy_p, cc)

    draw_star_blossom(
        img,
        cx=8.5,
        cy=7.8,
        tips=[(2.2, 4.2), (8.5, 1.0), (14.8, 4.2), (13.2, 11.8), (2.8, 11.6)],
        waists=[(5.6, 4.5), (11.2, 4.5), (12.4, 8.2), (8.4, 11.0), (4.6, 8.2)],
        throat_xy=(8.6, 7.8),
        stamen_pts=[(8, 7), (8, 8), (9, 8)],
    )

    # 6. Blossom 2 (Upper-Right Large Golden Squash Blossom flaring above pail)
    for cx_p, cy_p, cc in [
        (18, 12, fol[0]), (19, 12, fol[4]), (20, 12, fol[3]), (21, 12, fol[0]),
        (18, 13, fol[0]), (19, 13, fol[4]), (20, 13, fol[2]), (21, 13, fol[0]),
    ]:
        put_px(img, cx_p, cy_p, cc)

    draw_star_blossom(
        img,
        cx=22.0,
        cy=7.2,
        tips=[(15.5, 2.5), (23.0, 0.8), (29.5, 5.2), (28.2, 12.2), (18.5, 12.4)],
        waists=[(19.5, 3.6), (25.4, 4.4), (26.5, 8.6), (23.2, 10.8), (17.8, 7.8)],
        throat_xy=(22.0, 7.4),
        stamen_pts=[(22, 7), (23, 7), (22, 8)],
    )

    # Central green leaf/bud tuck between the two upper blossoms & front trumpet
    for gx, gy, gc in [
        (14, 11, fol[0]), (15, 11, fol[5]), (16, 11, fol[4]), (17, 11, fol[0]),
        (13, 12, fol[0]), (14, 12, fol[5]), (15, 12, fol[4]), (16, 12, fol[3]), (17, 12, fol[0]),
        (14, 13, fol[4]), (15, 13, fol[3]), (16, 13, fol[2]),
    ]:
        put_px(img, gx, gy, gc)

    # 7. Blossom 3 — Trumpet-shaped golden bloom tilting forward-right over the front rim!
    # Cast shadow on the blue tin pail beneath the overhanging trumpet cone & lower petal
    for sy in range(19, 25):
        for sx in range(12, 23):
            if ((sx - 17.5) / 5.2) ** 2 + ((sy - 21.8) / 2.6) ** 2 <= 1.0:
                cur = img.getpixel((sx, sy))
                if cur[3] == 255 and cur != blue[0]:
                    put_px(img, sx, sy, blue[1] if sy < 23 else blue[0])

    # Arching green stem & pointed calyx cone tilting over the front rim (x=10..15, y=13..17)
    calyx_pixels = [
        (11, 13, fol[0]), (12, 13, fol[0]), (13, 13, fol[0]),
        (10, 14, fol[0]), (11, 14, fol[5]), (12, 14, fol[4]), (13, 14, fol[3]), (14, 14, fol[0]),
        (10, 15, fol[0]), (11, 15, fol[4]), (12, 15, fol[4]), (13, 15, fol[5]), (14, 15, fol[3]),
        (11, 16, fol[0]), (12, 16, fol[2]), (13, 16, fol[3]), (14, 16, fol[2]),
        (12, 17, fol[0]), (13, 17, fol[0]),
    ]
    for cx_p, cy_p, cc in calyx_pixels:
        put_px(img, cx_p, cy_p, cc)

    # Tapered ribbed golden trumpet cone crossing over the front rim (from (13,14) to (18,19))
    cone_poly = [(12.2, 14.5), (14.5, 13.0), (19.5, 14.2), (16.2, 20.8), (12.2, 17.2)]
    for y in range(12, 22):
        for x in range(11, 21):
            if point_in_poly(x + 0.5, y + 0.5, cone_poly):
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not point_in_poly(nx + 0.5, ny + 0.5, cone_poly):
                        is_edge = True
                        break
                if is_edge:
                    put_px(img, x, y, yel[0] if (x - y) >= -2 else org[0])
                else:
                    # Cross-cone cylindrical shading + longitudinal ribs
                    cross = (y - 14.0) - 0.55 * (x - 13.0)
                    if cross < -0.4:
                        put_px(img, x, y, yel[5])
                    elif cross < 0.8:
                        put_px(img, x, y, yel[4])
                    elif cross < 1.9:
                        put_px(img, x, y, org[4])
                    else:
                        put_px(img, x, y, org[3])

    # Pointed green sepal fingers gripping the golden trumpet base
    put_px(img, 13, 15, fol[5])
    put_px(img, 14, 15, fol[4])
    put_px(img, 13, 16, fol[3])

    # Flared tilted 5-pointed trumpet bell mouth overhanging the front of the pail
    draw_star_blossom(
        img,
        cx=19.0,
        cy=18.0,
        tips=[(18.2, 11.8), (24.5, 14.8), (23.6, 21.4), (17.0, 23.6), (13.4, 18.8)],
        waists=[(20.6, 14.6), (22.4, 18.0), (20.0, 21.0), (15.8, 20.4), (16.2, 15.6)],
        throat_xy=(19.0, 17.8),
        stamen_pts=[(20, 18), (19, 18)],
    )
    # Bright recurved near petal rim highlighting the trumpet opening in 3/4 view
    put_px(img, 16, 16, yel[5])
    put_px(img, 15, 17, yel[5])
    put_px(img, 15, 18, yel[4])
    put_px(img, 16, 19, yel[4])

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
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-rolling-pin-wheelbarrow", (48, 32), draw_rolling_pin_wheelbarrow()),
        ("fa-stacked-felt-slippers", (32, 16), draw_stacked_felt_slippers()),
        ("fa-pumpkin-flower-bucket", (32, 32), draw_pumpkin_flower_bucket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()