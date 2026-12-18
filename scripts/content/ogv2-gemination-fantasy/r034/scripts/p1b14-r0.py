import math
import os
from pathlib import Path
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMP_RGBA = {
    name: [(*hex_to_rgb(h), 255) for h in shades]
    for name, shades in PALETTE.items()
}
ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def col(ramp, idx):
    return RAMP_RGBA[ramp][idx]


def put(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hspan(img, x0, x1, y, rgba):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, rgba)


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    px, py = x + 0.5, y + 0.5
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def draw_rod(img, x0, y0, x1, y1, radius, outline_col, lit_col, mid_col, dark_col):
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    if length == 0:
        return
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux
    if ny > 0 or (ny == 0 and nx > 0):
        nx, ny = -nx, -ny

    w, h = img.size
    pad = int(math.ceil(radius + 2))
    min_x = max(0, int(min(x0, x1)) - pad)
    max_x = min(w - 1, int(max(x0, x1)) + pad)
    min_y = max(0, int(min(y0, y1)) - pad)
    max_y = min(h - 1, int(max(y0, y1)) + pad)

    body = set()
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            vx, vy = x - x0, y - y0
            t = max(0.0, min(length, vx * ux + vy * uy))
            cx, cy = x0 + t * ux, y0 + t * uy
            dist = math.hypot(x - cx, y - cy)
            if dist <= radius:
                body.add((x, y))
                side = (x - cx) * nx + (y - cy) * ny
                if side >= radius * 0.25:
                    put(img, x, y, lit_col)
                elif side >= -radius * 0.25:
                    put(img, x, y, mid_col)
                else:
                    put(img, x, y, dark_col)

    for (bx, by) in body:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx_p, ny_p = bx + ox, by + oy
            if (nx_p, ny_p) not in body:
                put(img, nx_p, ny_p, outline_col)


def draw_snowbound_wheelbarrow():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Ground snowdrift & soft opaque contact shadow
    hspan(img, 9, 43, 30, col("pavement", 1))
    hspan(img, 14, 41, 30, col("pavement", 0))
    hspan(img, 6, 45, 29, col("coolwhite", 0))

    # Left shallow snow patch under raised rear & handles
    for y in range(23, 29):
        x_left = 5 + abs(y - 26)
        x_right = 27
        for x in range(x_left, x_right + 1):
            if y == 23 or y == 28 or x == x_left:
                put(img, x, y, col("coolwhite", 1))
            else:
                put(img, x, y, col("coolwhite", 3))

    # Cast shadow beneath raised handles, rear legs, and lifted tray back
    for y in range(24, 29):
        for x in range(7, 25):
            dist = ((x - 16.0) / 8.5) ** 2 + ((y - 26.2) / 2.4) ** 2
            if dist <= 1.0:
                if dist < 0.42:
                    put(img, x, y, col("pavement", 1))
                elif dist < 0.75:
                    put(img, x, y, col("coolwhite", 0))
                else:
                    put(img, x, y, col("coolwhite", 1))

    # Background portion of right/front snowdrift (behind wheel)
    for y in range(17, 29):
        xl = 23 - (y - 17) // 2
        xr = 45 if y >= 21 else 36 + (y - 17) * 2
        xr = min(45, xr)
        for x in range(xl, xr + 1):
            if y <= 19:
                put(img, x, y, col("white", 6))
            elif y <= 22:
                put(img, x, y, col("white", 5))
            elif y <= 25:
                put(img, x, y, col("coolwhite", 4))
            elif y <= 27:
                put(img, x, y, col("coolwhite", 3))
            else:
                put(img, x, y, col("coolwhite", 1))
        put(img, xl, y, col("coolwhite", 1))
        put(img, xr, y, col("coolwhite", 0))

    # 2. Far raised wooden handle & far axle support bar
    draw_rod(
        img, 12.0, 2.0, 21.0, 9.0, 1.15,
        col("wood", 0), col("wood", 6), col("wood", 4), col("wood", 2)
    )
    # Grip accent on far handle tip
    put(img, 12, 2, col("wood", 6))
    put(img, 13, 2, col("wood", 5))
    draw_rod(
        img, 32.0, 15.0, 38.5, 18.5, 0.9,
        col("wood", 0), col("wood", 5), col("wood", 3), col("wood", 2)
    )

    # 3. Rear steel support legs (lifted slightly on the snow)
    # Far steel leg
    draw.line([(20, 17), (22, 22)], fill=col("steel", 0))
    draw.line([(21, 17), (23, 22)], fill=col("steel", 2))
    draw.line([(22, 17), (24, 22)], fill=col("steel", 0))

    # Near V-shaped steel leg brace
    leg_pts = [(14, 16), (17, 24), (22, 19)]
    for i in range(len(leg_pts) - 1):
        ax, ay = leg_pts[i]
        bx, by = leg_pts[i + 1]
        draw_rod(
            img, ax, ay, bx, by, 0.85,
            col("steel", 0), col("steel", 5), col("steel", 3), col("steel", 1)
        )

    # 4. Red Wheel (3/4 angle in front, later half-buried by foreground snow)
    wcx, wcy = 39.0, 20.0
    wrx, wry = 5.2, 6.0

    # Back-left 3D tire tread thickness
    for y in range(13, 27):
        for x in range(32, 46):
            dx = (x - (wcx - 1.0)) / wrx
            dy = (y - (wcy - 0.3)) / wry
            d = math.hypot(dx, dy)
            if 0.65 <= d <= 1.04:
                if d >= 0.88:
                    put(img, x, y, col("red", 0))
                elif x + y < 58:
                    put(img, x, y, col("red", 4))
                else:
                    put(img, x, y, col("red", 2))

    # Front wheel face, spokes, and tire rim
    spoke_pixels = set()
    for sx, sy in ((39, 16), (39, 17), (39, 18), (39, 22), (39, 23),
                   (36, 20), (37, 20), (41, 20), (42, 20),
                   (37, 18), (41, 18), (37, 22), (41, 22)):
        spoke_pixels.add((sx, sy))

    for y in range(13, 27):
        for x in range(33, 46):
            dx = (x - wcx) / wrx
            dy = (y - wcy) / wry
            d = math.hypot(dx, dy)
            if d <= 1.04:
                if d >= 0.87:
                    put(img, x, y, col("red", 0))
                elif d >= 0.58:
                    angle_lit = (dx + dy)
                    if angle_lit < -0.65:
                        put(img, x, y, col("red", 5))
                    elif angle_lit < 0.05:
                        put(img, x, y, col("red", 4))
                    elif angle_lit < 0.65:
                        put(img, x, y, col("red", 3))
                    else:
                        put(img, x, y, col("red", 2))
                else:
                    # Recessed wheel interior with spokes
                    if (x, y) in spoke_pixels:
                        put(img, x, y, col("red", 4) if x <= 39 and y <= 20 else col("red", 2))
                    else:
                        put(img, x, y, col("coolwhite", 4) if y < 19 else col("coolwhite", 2))

    # Near axle bar connecting tray nose to wheel hub
    draw_rod(
        img, 30.0, 19.0, 38.0, 20.0, 0.95,
        col("wood", 0), col("wood", 6), col("wood", 4), col("wood", 2)
    )
    # Central steel wheel hubcap
    for hx in range(38, 41):
        for hy in range(19, 22):
            put(img, hx, hy, col("steel", 1))
    put(img, 39, 19, col("steel", 5))
    put(img, 38, 20, col("steel", 5))
    put(img, 39, 20, col("steel", 6))
    put(img, 40, 20, col("steel", 3))

    # 5. Blue Wheelbarrow Tray (pitched nose-first into snow)
    # Exterior side and front-nose panels
    side_poly = [
        (11, 12), (28, 19), (34, 17), (36, 14),
        (34, 20), (27, 24), (14, 19)
    ]
    tray_pixels = set()
    for y in range(11, 26):
        for x in range(10, 38):
            if point_in_poly(x, y, side_poly):
                tray_pixels.add((x, y))
                # Shade left-to-right and top-to-bottom
                shade_val = (x - 11) * 0.65 + (y - 12) * 1.1
                if x >= 29:
                    # Rounded front nose wall facing down-right
                    put(img, x, y, col("blue", 2) if y < 18 else col("blue", 1))
                elif shade_val < 6.5:
                    put(img, x, y, col("blue", 4))
                elif shade_val < 12.5:
                    put(img, x, y, col("blue", 3))
                elif shade_val < 17.5:
                    put(img, x, y, col("blue", 2))
                else:
                    put(img, x, y, col("blue", 1))

    # Stamped metal rib details on blue side wall
    for rx, ry in ((16, 16), (17, 17), (18, 18), (22, 18), (23, 19), (24, 20)):
        if (rx, ry) in tray_pixels:
            put(img, rx, ry, col("blue", 4))
        if (rx + 1, ry) in tray_pixels:
            put(img, rx + 1, ry, col("blue", 1))

    # Outline exterior blue tray walls
    for (bx, by) in tray_pixels:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (bx + ox, by + oy) not in tray_pixels:
                put(img, bx + ox, by + oy, col("blue", 0))

    # Rolled top rim of the blue tray (3/4 top opening plane)
    rim_outer = [
        (20, 6), (34, 11), (36, 14), (34, 17), (28, 19), (11, 12)
    ]
    rim_inner = [
        (20, 8), (32, 12), (34, 14), (32, 16), (28, 17), (14, 12)
    ]

    rim_set = set()
    inner_set = set()
    for y in range(5, 21):
        for x in range(10, 38):
            if point_in_poly(x, y, rim_outer):
                rim_set.add((x, y))
                if point_in_poly(x, y, rim_inner):
                    inner_set.add((x, y))

    for (rx, ry) in rim_set:
        if (rx, ry) not in inner_set:
            # Rolled blue lip lighting (top-left bright)
            if ry <= 12 and rx <= 24:
                put(img, rx, ry, col("blue", 5))
            elif rx <= 28 and ry >= 12:
                put(img, rx, ry, col("blue", 5) if rx < 21 else col("blue", 4))
            else:
                put(img, rx, ry, col("blue", 3))

    # Outer dark blue outline and under-lip crease on the rolled rim
    for (rx, ry) in rim_set:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx_p, ny_p = rx + ox, ry + oy
            if (nx_p, ny_p) not in rim_set:
                if (nx_p, ny_p) in tray_pixels and oy == 1:
                    put(img, nx_p, ny_p, col("blue", 1))
                else:
                    put(img, nx_p, ny_p, col("blue", 0))

    # White snow mound filling the tray & spilling slightly at the pitched nose
    snow_dome = [
        (14, 12), (18, 8), (24, 7), (31, 10),
        (34, 14), (32, 16), (28, 17), (20, 15)
    ]
    tray_snow = set()
    for y in range(6, 19):
        for x in range(13, 36):
            if (x, y) in inner_set or point_in_poly(x, y, snow_dome):
                tray_snow.add((x, y))

    for (sx, sy) in tray_snow:
        # Volumetric top-left lit snow mound inside tray
        light = (sx - 22) * 0.45 + (sy - 10) * 0.9
        if light < -1.2:
            put(img, sx, sy, col("white", 6))
        elif light < 1.8:
            put(img, sx, sy, col("white", 5))
        elif light < 4.0:
            put(img, sx, sy, col("coolwhite", 4))
        else:
            put(img, sx, sy, col("coolwhite", 3))

    # Crisp snow outline only along the upper dome rising above the far rim
    for (sx, sy) in tray_snow:
        if (sx, sy - 1) not in tray_snow and (sx, sy - 1) not in rim_set and sy <= 10:
            put(img, sx, sy - 1, col("coolwhite", 1))
        # Subtle snow clump facets
    for fx, fy in ((20, 10), (21, 10), (25, 9), (26, 10)):
        put(img, fx, fy, col("white", 6))
    for fx, fy in ((23, 12), (27, 13), (28, 14)):
        put(img, fx, fy, col("coolwhite", 3))

    # Small spillover of snow tumbling over the front nose lip
    for sx, sy, sc in (
        (33, 14, col("white", 6)), (34, 14, col("white", 5)),
        (34, 15, col("white", 5)), (35, 15, col("coolwhite", 4)),
        (34, 16, col("coolwhite", 4)), (35, 16, col("coolwhite", 3)),
    ):
        put(img, sx, sy, sc)

    # 6. Near raised wooden handle (rising high at top-left above the tray)
    draw_rod(
        img, 3.0, 5.0, 14.0, 15.5, 1.35,
        col("wood", 0), col("wood", 6), col("wood", 5), col("wood", 3)
    )
    # Turned wooden grip highlight & steel mounting bolts
    put(img, 3, 5, col("wood", 6))
    put(img, 4, 5, col("wood", 6))
    put(img, 12, 14, col("steel", 5))
    put(img, 14, 16, col("steel", 4))

    # 7. Foreground snowdrift burying the plunged nose bottom & lower half of red wheel
    crest_by_x = {}
    for x in range(23, 46):
        if x <= 26:
            crest_by_x[x] = 24 - (x - 23) // 2
        elif x <= 33:
            crest_by_x[x] = 22 if x < 31 else 21
        elif x in (34, 35):
            crest_by_x[x] = 20
        elif x in (36, 37):
            crest_by_x[x] = 21
        elif x in (38, 39, 40):
            crest_by_x[x] = 22  # Cleared cleft showing hub at (39,20) & upper half
        elif x in (41, 42):
            crest_by_x[x] = 21
        else:
            crest_by_x[x] = 21 + (x - 43)

    for x, top_y in crest_by_x.items():
        bot_y = 29 if 25 <= x <= 44 else 28
        for y in range(top_y, bot_y + 1):
            dy = y - top_y
            if y == bot_y:
                put(img, x, y, col("coolwhite", 0))
            elif dy == 0:
                # Contact shadow crease right where wheel/nose meets snow, else bright crest
                if 34 <= x <= 43:
                    put(img, x, y, col("coolwhite", 3) if x > 39 else col("white", 6))
                elif 26 <= x <= 33:
                    put(img, x, y, col("white", 6))
                else:
                    put(img, x, y, col("white", 5))
            elif dy == 1:
                put(img, x, y, col("white", 6) if x < 38 else col("white", 5))
            elif dy <= 3:
                put(img, x, y, col("white", 5) if x < 36 else col("coolwhite", 4))
            elif dy <= 5:
                put(img, x, y, col("coolwhite", 3))
            else:
                put(img, x, y, col("coolwhite", 2))

    # Clean outer snowdrift right outline
    for y in range(22, 29):
        put(img, 45, y, col("coolwhite", 0))

    return img


def draw_nordic_straw_star():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the birch foot
    hspan(img, 8, 23, 30, col("pavement", 1))
    hspan(img, 11, 20, 30, col("pavement", 0))
    hspan(img, 7, 24, 29, col("pavement", 1))

    # 2. Short Birch Foot (3/4 top-down cut birch puck with white bark & lenticels)
    # Front cylindrical white bark face (x=8..23, y=25..29)
    bark_pixels = set()
    for y in range(25, 30):
        for x in range(8, 24):
            if y == 29 and (x <= 9 or x >= 22):
                continue
            bark_pixels.add((x, y))
            if x == 8:
                put(img, x, y, col("white", 0))
            elif x == 23 or y == 29 or (y == 28 and (x == 9 or x == 22)):
                put(img, x, y, col("stone", 1))
            elif x <= 10:
                put(img, x, y, col("white", 5))
            elif x <= 13:
                put(img, x, y, col("white", 6))
            elif x <= 17:
                put(img, x, y, col("white", 4))
            elif x <= 20:
                put(img, x, y, col("white", 3))
            else:
                put(img, x, y, col("white", 2))

    # Dark horizontal birch bark lenticel marks
    for lx, ly, lc in (
        (10, 27, col("stone", 1)), (11, 27, col("wood", 2)),
        (15, 28, col("wood", 1)), (16, 28, col("stone", 1)), (17, 28, col("stone", 2)),
        (19, 26, col("stone", 1)), (20, 26, col("wood", 1)),
        (13, 26, col("stone", 2)),
    ):
        put(img, lx, ly, lc)

    # Top cut birch wood plane (ellipse centered at (15.5, 24.3))
    top_wood = set()
    for y in range(22, 27):
        for x in range(8, 24):
            dx = (x - 15.5) / 7.6
            dy = (y - 24.2) / 2.2
            d = math.hypot(dx, dy)
            if d <= 1.0:
                top_wood.add((x, y))
                if d >= 0.82:
                    if y <= 24:
                        put(img, x, y, col("cream", 0))
                    else:
                        put(img, x, y, col("cream", 6))  # Crisp sunlit front rim
                elif 0.45 <= d <= 0.62:
                    put(img, x, y, col("cream", 3))  # Subtle growth ring
                elif x < 15:
                    put(img, x, y, col("cream", 5))
                elif x < 19:
                    put(img, x, y, col("cream", 4))
                else:
                    put(img, x, y, col("cream", 3))

    # Short central birch mounting peg rising into the star hub
    hspan(img, 13, 18, 24, col("cream", 2))
    for y in range(18, 24):
        put(img, 13, y, col("white", 0))
        put(img, 14, y, col("white", 6))
        put(img, 15, y, col("white", 5))
        put(img, 16, y, col("white", 3))
        put(img, 17, y, col("white", 2))
        put(img, 18, y, col("stone", 1))

    # 3. Six Broad Sheaves of Golden Straw (3 crossing 3D extruded bundles)
    cx, cy = 15.5, 11.8

    def render_straw_bundle(angle_deg, arm_len):
        rad = math.radians(angle_deg)
        ux, uy = math.cos(rad), math.sin(rad)
        px, py = -uy, ux
        if py > 0 or (py == 0 and px > 0):
            px, py = -px, -py

        def in_top_plane(x, y):
            vx, vy = x - cx, y - cy
            t = vx * ux + vy * uy
            s = vx * px + vy * py
            at = abs(t)
            # Broad sheaf profile: wide center, slight cinch at tie band, flared cut ends
            if at < 8.3:
                half_w = 2.45
            elif at < 9.7:
                half_w = 2.05
            else:
                half_w = 2.25 + (at - 9.7) * 0.24

            strand_id = int(round(s * 1.8))
            stagger = ((strand_id * 37) % 3) * 0.45
            max_t = arm_len - stagger
            if at <= max_t and abs(s) <= half_w:
                return True, t, s, strand_id
            return False, t, s, strand_id

        top_map = {}
        for y in range(0, 31):
            for x in range(0, 32):
                ok, t, s, sid = in_top_plane(x, y)
                if ok:
                    top_map[(x, y)] = (t, s, sid)

        # Extrude +2px downward for clear 3/4 top-down front thickness
        extruded = set(top_map.keys())
        for (tx, ty) in list(top_map.keys()):
            extruded.add((tx, ty + 1))
            extruded.add((tx, ty + 2))

        # Draw outline in darkest golden straw ramp shade (yellow[0])
        outline_pts = set()
        for (ex, ey) in extruded:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if (ex + ox, ey + oy) not in extruded:
                    outline_pts.add((ex + ox, ey + oy))
        for (ox_p, oy_p) in outline_pts:
            put(img, ox_p, oy_p, col("yellow", 0))

        # Draw 3D front/lower thickness face
        for (ex, ey) in extruded:
            if (ex, ey) not in top_map:
                if (ex, ey - 1) in top_map:
                    _, s_up, sid_up = top_map[(ex, ey - 1)]
                    at_up = abs(_ )
                    if 8.4 <= at_up <= 9.5:
                        put(img, ex, ey, col("straw", 1))
                    elif sid_up % 2 == 0 and ex < 18:
                        put(img, ex, ey, col("yellow", 2))
                    else:
                        put(img, ex, ey, col("yellow", 1))
                else:
                    put(img, ex, ey, col("yellow", 1))

        # Draw lit top straw surface with individual strand striations & cinch bands
        for (tx, ty), (t, s, sid) in top_map.items():
            at = abs(t)
            if 8.4 <= at <= 9.4:
                # Snug golden straw sheaf tie band before flared cut end
                put(img, tx, ty, col("yellow", 4) if s > 0 else col("straw", 1))
            elif at >= arm_len - 1.1:
                # Cut hollow straw tips
                put(img, tx, ty, col("yellow", 5) if (sid % 2 == 0) else col("yellow", 2))
            else:
                # Lengthwise straw stalks lit from top-left
                top_left_bias = -(tx - cx) * 0.04 - (ty - cy) * 0.06 + (s * 0.32)
                stripe = (sid % 3)
                if top_left_bias > 0.35:
                    c_use = col("yellow", 5) if stripe != 1 else col("yellow", 4)
                elif top_left_bias > -0.25:
                    c_use = col("yellow", 4) if stripe == 0 else (col("straw", 4) if stripe == 1 else col("yellow", 3))
                else:
                    c_use = col("yellow", 3) if stripe != 2 else col("yellow", 2)
                put(img, tx, ty, c_use)

    # Layer the 3 crossing double-ended sheaves (forming 6 broad radiating arms)
    render_straw_bundle(-50.0, 13.0)   # Lower-left to Upper-right
    render_straw_bundle(0.0, 13.5)     # Left to Right horizontal sheaf
    render_straw_bundle(50.0, 13.0)    # Upper-left to Lower-right

    # 4. Thick Red Binding Crossing Its Center
    def draw_red_strap(x0, y0, x1, y1, half_w):
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        ux, uy = dx / ln, dy / ln
        nx, ny = -uy, ux
        if ny > 0:
            nx, ny = -nx, -ny

        top_pts = {}
        for y in range(5, 21):
            for x in range(8, 24):
                vx, vy = x - x0, y - y0
                t = vx * ux + vy * uy
                s = vx * nx + vy * ny
                if 0.0 <= t <= ln and abs(s) <= half_w:
                    top_pts[(x, y)] = (t, s)

        all_pts = set(top_pts.keys())
        for (px_i, py_i) in list(top_pts.keys()):
            all_pts.add((px_i, py_i + 1))

        for (ax, ay) in all_pts:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if (ax + ox, ay + oy) not in all_pts:
                    put(img, ax + ox, ay + oy, col("red", 0))

        for (ax, ay) in all_pts:
            if (ax, ay) not in top_pts:
                put(img, ax, ay, col("red", 1))

        for (tx, ty), (t, s) in top_pts.items():
            if s > half_w * 0.35 and tx < 18:
                put(img, tx, ty, col("red", 5))
            elif s > -half_w * 0.25:
                put(img, tx, ty, col("red", 4) if tx + ty < 29 else col("red", 3))
            else:
                put(img, tx, ty, col("red", 2))

    # Vertical central red cinch wrap + bold crossing X-straps
    for y in range(7, 18):
        put(img, 13, y, col("red", 0))
        put(img, 14, y, col("red", 4) if y < 12 else col("red", 3))
        put(img, 15, y, col("red", 5) if y < 11 else col("red", 3))
        put(img, 16, y, col("red", 3) if y < 12 else col("red", 2))
        put(img, 17, y, col("red", 2) if y < 12 else col("red", 1))
        put(img, 18, y, col("red", 0))
    hspan(img, 14, 17, 6, col("red", 0))
    hspan(img, 14, 17, 18, col("red", 0))

    draw_red_strap(20.5, 7.8, 10.5, 15.8, 1.45)
    draw_red_strap(10.5, 7.8, 20.5, 15.8, 1.45)

    return img


def draw_rime_cabbage():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Ground contact shadow beneath the low kale rosette
    hspan(img, 5, 26, 15, col("pavement", 0))
    hspan(img, 9, 22, 15, col("ink", 0))
    hspan(img, 3, 28, 14, col("pavement", 0))

    def draw_violet_lobe(cx, cy, rx, ry, lit_bias=0):
        lobe_pts = {}
        for y in range(max(0, int(cy - ry - 2)), min(16, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 2)), min(32, int(cx + rx + 2))):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                # Ruffled wave perturbation along perimeter
                ang = math.atan2(dy, dx)
                ruffle = 0.09 * math.sin(ang * 5.0 + cx)
                d = math.hypot(dx, dy) - ruffle
                if d <= 1.0:
                    lobe_pts[(x, y)] = (dx, dy, d)

        for (lx, ly) in lobe_pts:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if (lx + ox, ly + oy) not in lobe_pts:
                    put(img, lx + ox, ly + oy, col("ink", 0))

        for (lx, ly), (dx, dy, d) in lobe_pts.items():
            shade = -dx * 0.55 - dy * 0.75 + lit_bias * 0.25
            if d > 0.76 and dy < -0.2:
                # Frost-kissed upper/outer ruffle edge
                put(img, lx, ly, col("coolwhite", 4) if lx < 18 else col("coolwhite", 3))
            elif shade > 0.45:
                put(img, lx, ly, col("pink", 3))
            elif shade > 0.05:
                put(img, lx, ly, col("pink", 2))
            elif shade > -0.35:
                put(img, lx, ly, col("pink", 1) if (lx + ly) % 2 == 0 else col("rooftile", 1))
            else:
                put(img, lx, ly, col("ink", 2) if d < 0.7 else col("ink", 1))

    # 2. Back and wide spreading side ruffled violet kale leaves
    draw_violet_lobe(9.0, 4.2, 3.6, 2.5, lit_bias=1)
    draw_violet_lobe(13.5, 3.6, 3.6, 2.4, lit_bias=1)
    draw_violet_lobe(18.0, 3.6, 3.6, 2.4, lit_bias=0)
    draw_violet_lobe(22.5, 4.2, 3.6, 2.5, lit_bias=-1)

    # Outer left & right ruffled wings
    draw_violet_lobe(5.5, 6.2, 3.6, 2.6, lit_bias=1)
    draw_violet_lobe(26.0, 6.2, 3.6, 2.6, lit_bias=-1)
    draw_violet_lobe(5.2, 8.8, 3.5, 2.7, lit_bias=1)
    draw_violet_lobe(26.3, 8.8, 3.5, 2.7, lit_bias=-1)

    # Crisp rime frost touches on outer side leaf tips
    for fx, fy, fc in (
        (2, 7, col("white", 6)), (2, 8, col("coolwhite", 5)), (3, 6, col("coolwhite", 5)),
        (3, 9, col("coolwhite", 4)), (29, 7, col("coolwhite", 4)), (29, 8, col("coolwhite", 3)),
        (28, 6, col("coolwhite", 4)), (28, 9, col("coolwhite", 2)),
    ):
        put(img, fx, fy, fc)

    # 3. Mid-ring ruffled violet cup surrounding the pale center
    for y in range(3, 10):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.5
            dy = (y - 6.2) / 3.2
            d = math.hypot(dx, dy)
            if 0.58 <= d <= 1.0:
                ripple = (x * 3 + y * 5) % 4
                if dy < -0.25 and ripple == 0:
                    put(img, x, y, col("pink", 3))
                elif dx < 0 and ripple < 2:
                    put(img, x, y, col("pink", 2))
                elif ripple == 3:
                    put(img, x, y, col("ink", 1))
                else:
                    put(img, x, y, col("pink", 1) if x < 17 else col("rooftile", 1))

    # 4. Pale Ruffled Rosette Center (creamy-pink & pale ivory crinkled heart)
    for y in range(3, 9):
        for x in range(10, 22):
            dx = (x - 15.5) / 5.4
            dy = (y - 5.8) / 2.4
            d = math.hypot(dx, dy)
            if d <= 1.0:
                if d > 0.72:
                    put(img, x, y, col("pink", 3) if (x + y) % 2 == 0 else col("pink", 4))
                elif d > 0.42:
                    put(img, x, y, col("pink", 5) if x < 17 else col("pink", 4))
                else:
                    put(img, x, y, col("white", 6) if (x + y) % 2 == 0 else col("kinari", 5))

    # Intricate inner rosette ruffle folds & bright petal crests
    for px_i, py_i, pc in (
        (14, 5, col("pink", 2)), (17, 5, col("pink", 2)), (15, 6, col("white", 6)),
        (16, 6, col("kinari", 5)), (15, 5, col("white", 6)), (13, 6, col("pink", 5)),
        (18, 6, col("pink", 3)), (16, 7, col("pink", 2)), (12, 5, col("pink", 4)),
        (19, 5, col("pink", 3)), (14, 7, col("pink", 4)),
    ):
        put(img, px_i, py_i, pc)

    # Deep violet separation crease below pale center so foreground frost pops
    for x in range(9, 23):
        y_sep = 8 if (x < 12 or x > 19) else 8
        put(img, x, y_sep, col("ink", 1) if x % 2 == 0 else col("pink", 1))

    # 5. Lobed Front Leaves with Thick White Frost Rim & Shaded 3/4 Front Face
    def draw_frosted_front_lobe(x0, x1, rim_y_center, lit_left=True):
        mid_x = 0.5 * (x0 + x1)
        half_span = max(1.0, 0.5 * (x1 - x0))
        for x in range(x0, x1 + 1):
            norm = abs(x - mid_x) / half_span
            # Scalloped lobe arc curving forward toward viewer
            arch = int(round((1.0 - norm * norm) * 1.35))
            y_rim_top = rim_y_center + (0 if arch >= 1 else -1)
            if norm > 0.82:
                y_rim_top = rim_y_center - 1

            # Side cleft border between overlapping front lobes
            if x == x0 or x == x1:
                put(img, x, y_rim_top, col("coolwhite", 2))
                put(img, x, y_rim_top + 1, col("ink", 1))
                put(img, x, y_rim_top + 2, col("ink", 0))
                continue

            # Concave violet leaf blade just behind the thick frost rim
            put(img, x, y_rim_top - 1, col("pink", 2) if (x % 2 == 0 and lit_left) else col("rooftile", 1))

            # Thick 2px white frost rim tracing the scalloped front leaf margin
            c_frost_hi = col("white", 6) if lit_left else col("coolwhite", 5)
            c_frost_lo = col("coolwhite", 4) if lit_left else col("coolwhite", 3)
            put(img, x, y_rim_top, c_frost_hi)
            put(img, x, y_rim_top + 1, c_frost_hi if (arch >= 1 and x <= mid_x) else c_frost_lo)

            # Occasional crystalline rime tooth extending 1px back onto leaf vein
            if int(abs(x - mid_x)) == 0:
                put(img, x, y_rim_top - 1, col("coolwhite", 4) if lit_left else col("coolwhite", 3))

            # Shaded 3/4 front curled underside face below the frost rim
            put(img, x, y_rim_top + 2, col("pink", 1) if lit_left else col("ink", 2))
            put(img, x, y_rim_top + 3, col("ink", 2) if lit_left else col("ink", 1))
            # Darkest violet ramp bottom outline
            put(img, x, y_rim_top + 4, col("ink", 0))

    # Render outer-to-center overlapping front frosted lobes
    draw_frosted_front_lobe(3, 9, 9, lit_left=True)
    draw_frosted_front_lobe(22, 28, 9, lit_left=False)
    draw_frosted_front_lobe(7, 14, 10, lit_left=True)
    draw_frosted_front_lobe(17, 24, 10, lit_left=False)
    draw_frosted_front_lobe(12, 19, 10, lit_left=True)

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
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snowbound-wheelbarrow", (48, 32), draw_snowbound_wheelbarrow),
        ("fa-nordic-straw-star", (32, 32), draw_nordic_straw_star),
        ("fa-rime-cabbage", (32, 16), draw_rime_cabbage),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()