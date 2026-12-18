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
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def draw_line(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        put(img, x, y, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def fill_ellipse_shadow(img, cx, cy, rx, ry, inner_col, outer_col):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.58:
                put(img, x, y, inner_col)
            elif d <= 1.0:
                put(img, x, y, outer_col)


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside


def dist_to_segment(px, py, x1, y1, x2, y2):
    vx, vy = x2 - x1, y2 - y1
    wx, wy = px - x1, py - y1
    c1 = vx * wx + vy * wy
    if c1 <= 0:
        return math.hypot(px - x1, py - y1)
    c2 = vx * vx + vy * vy
    if c2 <= c1:
        return math.hypot(px - x2, py - y2)
    b = c1 / c2
    bx, by = x1 + b * vx, y1 + b * vy
    return math.hypot(px - bx, py - by)


def build_eclipse_wheelbarrow():
    """48x32 px: Black wooden wheelbarrow on two rear legs, gold sunburst wheel
    partly hidden behind the curved front of its silver tray."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    coolwhite = PAL["coolwhite"]
    sh_in = PAL["asphalt"][0]
    sh_out = PAL["pavement"][0]

    # 1. Opaque ground contact shadows beneath the two rear legs and wheel
    fill_ellipse_shadow(img, 10.5, 25.0, 3.6, 1.5, sh_in, sh_out)
    fill_ellipse_shadow(img, 15.5, 28.5, 4.6, 1.7, sh_in, sh_out)
    fill_ellipse_shadow(img, 38.5, 26.5, 5.6, 2.0, sh_in, sh_out)

    # 2. Far/back black-wood handle and back rear leg (behind tray and front frame)
    # Back handle grip + shaft (x=3..13, y=9..12)
    for x in range(3, 14):
        yc = 9 if x < 8 else 10
        put(img, x, yc, kuro[0])
        put(img, x, yc + 1, kuro[4] if x < 7 else kuro[3])
        put(img, x, yc + 2, kuro[2] if x < 7 else kuro[1])
        put(img, x, yc + 3, kuro[0])
    put(img, 2, 10, kuro[0])
    put(img, 2, 11, kuro[0])

    # Back rear leg (x=9..12, y=12..24)
    for y in range(12, 25):
        put(img, 9, y, kuro[0])
        put(img, 10, y, kuro[3] if y < 18 else kuro[2])
        put(img, 11, y, kuro[1])
        put(img, 12, y, kuro[0])
    for x in range(9, 13):
        put(img, x, 24, kuro[0])

    # Tie crossbar between back leg and front leg
    draw_line(img, 11, 21, 15, 24, kuro[0])
    draw_line(img, 11, 22, 15, 25, kuro[2])
    draw_line(img, 11, 23, 15, 26, kuro[0])

    # Back wooden axle arm behind wheel
    for x in range(31, 38):
        put(img, x, 15, kuro[0])
        put(img, x, 16, kuro[2])
        put(img, x, 17, kuro[0])

    # 3. Gold Sunburst Wheel (centered around (38.5, 18.0), partly eclipsed later by tray)
    cx, cy = 38.5, 18.0
    rx, ry = 6.2, 6.8

    # Sunburst spokes (8 directions inside wheel rim)
    spoke_targets = [
        (39, 12, yellow[5]),
        (43, 14, yellow[4]),
        (44, 18, yellow[4]),
        (43, 22, yellow[3]),
        (39, 24, yellow[2]),
        (35, 22, yellow[2]),
        (33, 18, yellow[3]),
        (35, 14, yellow[4]),
    ]
    for tx, ty, scol in spoke_targets:
        draw_line(img, 39, 18, tx, ty, yellow[0])
    for tx, ty, scol in spoke_targets:
        # Inner bright spoke pixels
        mx = int(round((39 + tx) * 0.5))
        my = int(round((18 + ty) * 0.5))
        draw_line(img, 39, 18, tx, ty, scol)
        put(img, mx, my, scol)

    # Outline spoke edges sparsely so cutouts stay open
    for y in range(11, 26):
        for x in range(32, 46):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r = math.hypot(nx, ny)
            if 0.68 <= r <= 1.02:
                if r >= 0.87 or r <= 0.74:
                    put(img, x, y, yellow[0])
                else:
                    light = -0.65 * nx - 0.75 * ny
                    if light > 0.45:
                        put(img, x, y, yellow[5])
                    elif light > 0.10:
                        put(img, x, y, yellow[4])
                    elif light > -0.25:
                        put(img, x, y, yellow[3])
                    elif light > -0.55:
                        put(img, x, y, yellow[2])
                    else:
                        put(img, x, y, yellow[1])

    # Outer solar sunburst crown points around wheel rim
    sun_flares = [
        # (tip_x, tip_y, base_pixels, fill_col)
        (39, 10, [(38, 11), (39, 11), (40, 11)], yellow[5]),
        (43, 12, [(42, 12), (42, 13), (43, 13)], yellow[4]),
        (45, 15, [(44, 15), (44, 16)], yellow[4]),
        (46, 18, [(45, 17), (45, 18), (45, 19)], yellow[4]),
        (45, 21, [(44, 20), (44, 21)], yellow[3]),
        (43, 24, [(42, 23), (43, 23), (42, 24)], yellow[2]),
        (39, 26, [(38, 25), (39, 25), (40, 25)], yellow[2]),
    ]
    for fx, fy, bases, fcol in sun_flares:
        put(img, fx, fy, yellow[0])
        for bx, by in bases:
            put(img, bx, by, fcol)
            for ox, oy in ((bx - 1, by), (bx + 1, by), (bx, by - 1), (bx, by + 1)):
                if 0 <= ox < 48 and 0 <= oy < 32 and img.getpixel((ox, oy))[3] == 0:
                    nm = math.hypot((ox - cx) / rx, (oy - cy) / ry)
                    if nm > 0.98 and math.hypot(ox - fx, oy - fy) <= 1.5:
                        put(img, ox, oy, yellow[0])

    # Central glowing golden sun hub
    for y in range(16, 21):
        for x in range(37, 42):
            d = math.hypot(x - 39.0, y - 18.0)
            if d <= 2.3:
                if d >= 1.65:
                    put(img, x, y, yellow[0])
                elif x <= 39 and y <= 18:
                    put(img, x, y, yellow[5])
                elif x == 40 and y == 19:
                    put(img, x, y, orange[2])
                else:
                    put(img, x, y, yellow[4])

    # 4. Front black-wood handle, main lower rail, axle strut, and front rear leg
    # Front rear leg post (x=14..17, y=19..28) + diagonal V-brace (x=16..23, y=20..27)
    for y in range(19, 29):
        lx = 14 if y < 24 else 15
        put(img, lx, y, kuro[0])
        put(img, lx + 1, y, kuro[4] if y < 23 else kuro[3])
        put(img, lx + 2, y, kuro[2] if y < 25 else kuro[1])
        put(img, lx + 3, y, kuro[0])
    for x in range(15, 19):
        put(img, x, 28, kuro[0])

    # Diagonal wooden brace under tray to front leg
    for step in range(9):
        bx = 23 - step
        by = 20 + int(round(step * 0.75))
        put(img, bx - 1, by, kuro[0])
        put(img, bx, by, kuro[3])
        put(img, bx + 1, by, kuro[1])
        put(img, bx + 2, by, kuro[0])

    # Continuous front handle -> main under-tray beam -> front wheel axle arm (x=2..38)
    for x in range(2, 38):
        if x < 15:
            yf = 15 + int(round((x - 2) * 4.0 / 13.0))
        elif x <= 30:
            yf = 19
        else:
            yf = 19 - int(round((x - 30) * 1.0 / 7.0))

        put(img, x, yf, kuro[0])
        if x < 7:
            # Sculpted wooden grip with top-left highlight
            put(img, x, yf + 1, kuro[5] if x in (3, 4) else kuro[4])
            put(img, x, yf + 2, kuro[2])
            put(img, x, yf + 3, kuro[0])
        else:
            put(img, x, yf + 1, kuro[4] if (x % 5 != 0) else kuro[5])
            put(img, x, yf + 2, kuro[2] if x < 31 else kuro[1])
            put(img, x, yf + 3, kuro[0])
    put(img, 1, 16, kuro[0])
    put(img, 1, 17, kuro[0])
    # Axle collar stop just left of hub center so golden sun hub gleams
    put(img, 37, 18, kuro[0])
    put(img, 37, 19, kuro[3])
    put(img, 37, 20, kuro[0])

    # 5. Silver Tray (x=10..37, y=4..19) - curved front nose partially eclipsing gold wheel
    tray_spans = {
        4: (14, 28),
        5: (13, 32),
        6: (12, 34),
        7: (11, 36),
        8: (11, 37),
        9: (10, 37),
        10: (10, 37),
        11: (10, 37),
        12: (11, 36),
        13: (11, 36),
        14: (12, 35),
        15: (12, 34),
        16: (13, 33),
        17: (13, 32),
        18: (14, 30),
        19: (15, 29),
    }

    def rim_front_y(x):
        if x <= 26:
            t = max(0.0, (x - 10.0) / 16.0)
            return 10.2 + 2.8 * (t ** 0.85)
        t = min(1.0, (x - 26.0) / 11.0)
        return 13.0 - 3.6 * (t ** 1.35)

    tray_mask = set()
    for y, (xl, xr) in tray_spans.items():
        for x in range(xl, xr + 1):
            tray_mask.add((x, y))

    for x, y in tray_mask:
        # Silhouette outline in darkest steel shade steel[0]
        is_border = any(
            (nx, ny) not in tray_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            put(img, x, y, steel[0])
            continue

        rfy = rim_front_y(x)
        rf_int = int(round(rfy))

        if y < rf_int:
            # 3/4 Top Plane of Silver Tray (open basin + rolled back/side rim)
            xl, xr = tray_spans[y]
            if y == 5 or x <= xl + 1 or x >= xr - 1:
                # Rolled upper silver rim
                if x < 26 and y <= 6:
                    put(img, x, y, steel[6])
                elif x >= 33:
                    put(img, x, y, steel[5])
                else:
                    put(img, x, y, steel[5])
            elif y == 6:
                # Inner back lip crease
                put(img, x, y, steel[2] if x < 28 else steel[3])
            else:
                # Recessed interior silver basin
                if x <= 15:
                    put(img, x, y, steel[1])  # Cast shadow from rear-left wall
                elif x <= 18:
                    put(img, x, y, steel[2])
                elif x <= 24:
                    put(img, x, y, steel[3])
                elif x <= 30:
                    put(img, x, y, steel[4])
                else:
                    put(img, x, y, steel[5])  # Curved inner nose catching top-left light
        elif y == rf_int:
            # Front rolled rim highlight separating top plane from front face
            if 13 <= x <= 23:
                put(img, x, y, coolwhite[5] if x in (16, 17, 18) else steel[6])
            elif x <= 32:
                put(img, x, y, steel[6])
            else:
                put(img, x, y, steel[5])
        elif y == rf_int + 1:
            # Crisp under-rim metallic crease
            put(img, x, y, steel[2] if x < 31 else steel[1])
        else:
            # Exterior Front & Curved Nose Face of Silver Tray
            xl, xr = tray_spans[y]
            dist_right = xr - x
            sheen = (x + y) % 11
            if dist_right <= 2:
                put(img, x, y, steel[1] if y >= 15 else steel[2])
            elif dist_right <= 4 or y >= 18:
                put(img, x, y, steel[2] if y >= 17 else steel[3])
            elif x <= 22:
                if sheen in (3, 4) and y <= 16:
                    put(img, x, y, steel[6])
                else:
                    put(img, x, y, steel[5])
            elif x <= 28:
                put(img, x, y, steel[4])
            else:
                put(img, x, y, steel[3])

    # Small metallic rivets on tray side panel
    for rx_p, ry_p in ((15, 14), (16, 17), (26, 16)):
        put(img, rx_p, ry_p, steel[6])
        put(img, rx_p + 1, ry_p, steel[2])

    return img


def build_quill_tail_kite():
    """32x32 px: A violet diamond kite lies across the floor, its bottom corner
    tapering into a broad white feather and a glossy black nib."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    violet_plum = PAL["rooftile"][1]
    violet_mid = PAL["concrete"][1]
    white = PAL["white"]
    cedar = PAL["cedar"]
    kuro = PAL["kuro"]
    sh_in = PAL["asphalt"][0]
    sh_out = PAL["pavement"][0]

    # Non-isometric foreshortened 3/4 kite vertices lying skewed across floor
    N = (5.0, 2.0)
    R = (20.0, 5.0)
    B = (14.5, 14.5)
    L = (2.0, 10.5)
    skirt_h = 3.0

    top_poly = [N, R, B, L]
    left_front_poly = [L, B, (B[0], B[1] + skirt_h), (L[0], L[1] + skirt_h)]
    right_front_poly = [B, R, (R[0], R[1] + skirt_h), (B[0], B[1] + skirt_h)]

    # Broad white feather parametric shape from (14.2, 14.2) to (23.8, 23.8)
    p0x, p0y = 14.0, 14.0
    feather_len = 13.6
    inv_s2 = 1.0 / math.sqrt(2.0)

    def in_feather(px, py):
        dx, dy = px - p0x, py - p0y
        s = dx * inv_s2 + dy * inv_s2
        t = dx * inv_s2 - dy * inv_s2  # >0 upper-right vane, <0 lower-left vane
        u = s / feather_len
        if u < -0.04 or u > 1.02:
            return False, s, t, u
        # Broad plume width envelope tapering at base and nib
        if u < 0.22:
            k = max(0.0, (u + 0.04) / 0.26)
            w = 1.2 + 3.4 * (k ** 0.75)
        elif u < 0.74:
            w = 4.6 - 0.3 * ((u - 0.22) / 0.52)
        else:
            k = max(0.0, (1.02 - u) / 0.28)
            w = 1.3 + 3.0 * (k ** 0.85)

        # Crisp V-notches in feather barbs for unmistakable feather silhouette
        if t > 0 and abs(u - 0.46) < 0.075:
            w -= 1.8 * (1.0 - abs(u - 0.46) / 0.075)
        if t < 0 and abs(u - 0.60) < 0.075:
            w -= 1.6 * (1.0 - abs(u - 0.60) / 0.075)

        return (abs(t) <= w), s, t, u

    # 1. Floor Contact Shadow under kite, broad feather, and nib
    for y in range(2, 32):
        for x in range(1, 32):
            # Offset test (-1, -2) for top-left light contact shadow
            sx, sy = x - 1.0, y - 1.5
            hit = (
                point_in_poly(sx, sy, top_poly)
                or point_in_poly(sx, sy, left_front_poly)
                or point_in_poly(sx, sy, right_front_poly)
                or in_feather(sx, sy - 1.0)[0]
                or (23 <= x <= 30 and 25 <= y <= 31 and abs(x - y) <= 3)
            )
            if hit:
                put(img, x, y, sh_in)

    # Soften 1px outer shadow fringe where exposed
    shadow_coords = [
        (x, y) for y in range(32) for x in range(32) if img.getpixel((x, y)) == sh_in
    ]
    for x, y in shadow_coords:
        if any(
            0 <= nx < 32 and 0 <= ny < 32 and img.getpixel((nx, ny))[3] == 0
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        ):
            put(img, x, y, sh_out)

    # 2. Kite 3/4 Front/Side Depth Faces (shows bowed frame skirt & material thickness)
    front_mask = set()
    for y in range(4, 21):
        for x in range(1, 22):
            in_lf = point_in_poly(x + 0.2, y + 0.2, left_front_poly)
            in_rf = point_in_poly(x + 0.2, y + 0.2, right_front_poly)
            if in_lf or in_rf:
                front_mask.add((x, y, in_lf, in_rf))

    front_xy = {(x, y) for x, y, _, _ in front_mask}
    for x, y, in_lf, in_rf in front_mask:
        is_edge = any(
            (nx, ny) not in front_xy for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1))
        )
        if is_edge or abs(x - B[0]) < 0.7:
            put(img, x, y, ink[0])
        elif in_lf:
            put(img, x, y, violet_plum if (x + y) % 3 == 0 else ink[2])
        else:
            put(img, x, y, ink[1])

    # 3. Kite Top Plane (violet diamond canopy + raised cedar cross-spars)
    top_mask = set()
    for y in range(1, 18):
        for x in range(1, 22):
            if point_in_poly(x + 0.2, y + 0.2, top_poly):
                top_mask.add((x, y))

    for x, y in top_mask:
        is_outer = any(
            (nx, ny) not in top_mask and (nx, ny) not in front_xy
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        is_front_ridge = (x, y + 1) in front_xy and (x, y + 1) not in top_mask

        if is_outer:
            put(img, x, y, ink[0])
            continue
        if is_front_ridge:
            # Crisp 3/4 rim highlight separating top plane from front face
            put(img, x, y, white[1] if x <= 14 else white[0])
            continue

        # Directional top-left lighting + decorative inner diamond motif
        d_edge = min(
            dist_to_segment(x, y, N[0], N[1], R[0], R[1]),
            dist_to_segment(x, y, R[0], R[1], B[0], B[1]),
            dist_to_segment(x, y, B[0], B[1], L[0], L[1]),
            dist_to_segment(x, y, L[0], L[1], N[0], N[1]),
        )
        light_score = (11.0 - x) * 0.55 + (8.5 - y) * 0.75
        if 2.1 <= d_edge <= 3.0:
            put(img, x, y, violet_plum if light_score < 2.0 else violet_mid)
        elif light_score > 3.8:
            put(img, x, y, white[1])
        elif light_score > 1.2:
            put(img, x, y, white[0])
        elif light_score > -1.8:
            put(img, x, y, violet_mid)
        elif light_score > -4.2:
            put(img, x, y, ink[2])
        else:
            put(img, x, y, ink[1])

    # Raised wooden cross-spars on kite top plane
    # Spine spar from N=(5,2) to B=(14,14)
    draw_line(img, 6, 3, 14, 13, cedar[0])
    draw_line(img, 5, 3, 14, 14, cedar[4])
    # Bowed horizontal spar from L=(3,10) arching through (10,7) to R=(19,5)
    bow_pts = [(3, 10), (5, 9), (7, 8), (9, 7), (11, 7), (13, 6), (15, 6), (17, 5), (19, 5)]
    for bx, by in bow_pts:
        if (bx, by + 1) in top_mask:
            put(img, bx, by + 1, cedar[1])
        if (bx, by) in top_mask:
            put(img, bx, by, cedar[5] if bx < 11 else cedar[3])
    # Center lashing knot
    put(img, 9, 7, cedar[6])
    put(img, 10, 7, cedar[5])
    put(img, 10, 8, cedar[2])

    # 4. Broad White Feather (with 2px 3/4 lower-front thickness + top vane barbs)
    feather_top = {}
    for y in range(12, 27):
        for x in range(11, 27):
            ok, s, t, u = in_feather(x, y)
            if ok:
                feather_top[(x, y)] = (s, t, u)

    feather_side = set()
    for (x, y) in feather_top:
        for dy in (1, 2):
            if (x, y + dy) not in feather_top:
                feather_side.add((x, y + dy))

    # Draw 3/4 front/lower edge thickness of the feather
    for x, y in feather_side:
        is_bot = (x, y + 1) not in feather_side and (x, y + 1) not in feather_top
        is_side = (x - 1, y) not in feather_side and (x - 1, y) not in feather_top
        if is_bot or is_side:
            put(img, x, y, white[0])
        else:
            put(img, x, y, white[2] if (x + y) % 2 == 0 else white[1])

    # Draw feather top plane
    for (x, y), (s, t, u) in feather_top.items():
        is_border = any(
            (nx, ny) not in feather_top
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            # Preserve smooth transition at violet kite taper base
            if u < 0.08:
                put(img, x, y, ink[2] if abs(t) > 0.8 else white[4])
            elif (x, y + 1) in feather_side:
                put(img, x, y, white[4])  # Top-to-front edge bevel
            else:
                put(img, x, y, white[0])
            continue

        # Central quill rachis (shaft) + diagonal barb texture
        if abs(t) <= 0.65:
            put(img, x, y, white[6])
        elif 0.65 < t <= 1.25:
            put(img, x, y, white[3])
        else:
            barb = int(round(s * 1.1 - abs(t) * 0.75)) % 3
            if t < 0:
                # Upper-left / lit lower-left top plane catching top-left light
                if barb == 0:
                    put(img, x, y, white[6])
                elif barb == 1:
                    put(img, x, y, white[5])
                else:
                    put(img, x, y, white[4])
            else:
                if barb == 0:
                    put(img, x, y, white[5])
                elif barb == 1:
                    put(img, x, y, white[4])
                else:
                    put(img, x, y, white[3])

    # Violet tapering binding wrap at bottom kite corner (14..15, 14..15)
    put(img, 14, 14, violet_plum)
    put(img, 15, 14, ink[2])
    put(img, 14, 15, ink[2])
    put(img, 13, 15, ink[0])
    put(img, 15, 13, ink[0])

    # 5. Glossy Black Nib at distal end of feather (x=22..30, y=22..30)
    nib_map = [
        ".000.....",
        "057300...",
        "0357320..",
        "02307310.",
        ".03205210",
        ".01220210",
        "..0112010",
        "...001100",
        ".....000.",
    ]
    kuro_lookup = {
        "0": kuro[0],
        "1": kuro[1],
        "2": kuro[2],
        "3": kuro[3],
        "5": kuro[5],
        "7": kuro[7],
    }
    for ry_idx, row in enumerate(nib_map):
        for rx_idx, ch in enumerate(row):
            if ch != ".":
                put(img, 22 + rx_idx, 22 + ry_idx, kuro_lookup[ch])

    return img


def build_hatbox_stairless_nest():
    """32x48 px: Three round blue hatboxes nest inside one another at crooked
    angles, with a gold crescent handle rising above the smallest lid."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    blue = PAL["blue"]
    glass = PAL["glass"]
    navy = PAL["navy"]
    yellow = PAL["yellow"]
    sh_in = PAL["asphalt"][0]
    sh_out = PAL["pavement"][0]

    # 1. Ground contact shadow under largest base hatbox
    fill_ellipse_shadow(img, 16.2, 43.8, 12.2, 3.0, sh_in, sh_out)

    def local_uv(px, py, tx, ty, theta):
        dx, dy = px - tx, py - ty
        ct, st = math.cos(theta), math.sin(theta)
        u = dx * ct + dy * st
        v = -dx * st + dy * ct
        return u, v

    def in_tilted_cyl(u, v, rx, ry, h):
        in_top = (u / rx) ** 2 + (v / ry) ** 2 <= 1.0
        in_body = abs(u) <= rx and 0.0 <= v <= h
        in_bot = (u / rx) ** 2 + ((v - h) / ry) ** 2 <= 1.0
        return in_top or in_body or in_bot

    def shade_blue_wall(u, rx, v, h, stripe_period, use_ribbon=False):
        un = u / rx  # -1.0 (left) to +1.0 (right)
        # Cylindrical shading under top-left light (peak highlight at un ~ -0.45)
        if un < -0.78:
            idx = 3
        elif un < -0.22:
            idx = 4
        elif un < 0.25:
            idx = 3
        elif un < 0.65:
            idx = 2
        else:
            idx = 1

        # Classic vertical hatbox stripe texture following crooked cylinder axis
        stripe = int(math.floor((un + 1.0) * stripe_period)) % 2 == 0
        if stripe and idx < 5 and un < 0.55:
            idx += 1

        # Decorative horizontal ribbon band on middle box
        if use_ribbon and 2.6 <= v <= 4.6:
            g_idx = min(6, idx + 1)
            return glass[g_idx]

        # Bottom piping trim
        if v > h - 1.3 and idx < 5:
            return blue[min(5, idx + 1)]

        return blue[idx]

    def render_open_hatbox(tx, ty, rx, ry, h, theta, rx_in, ry_in, stripe_p, ribbon=False):
        w, ht = img.size
        mask = {}
        for y in range(ht):
            for x in range(w):
                u, v = local_uv(x, y, tx, ty, theta)
                if in_tilted_cyl(u, v, rx, ry, h):
                    mask[(x, y)] = (u, v)

        pixels = {}
        for (x, y), (u, v) in mask.items():
            is_border = any(
                (nx, ny) not in mask
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            if is_border:
                pixels[(x, y)] = blue[0]
                continue

            top_d = (u / rx) ** 2 + (v / ry) ** 2
            in_d = (u / rx_in) ** 2 + (v / ry_in) ** 2

            if top_d <= 1.0:
                if in_d <= 0.86:
                    # Deep recessed interior cavity of open hatbox
                    if u < -1.5:
                        pixels[(x, y)] = navy[0]  # Inner left shadow wall
                    elif u < 2.8:
                        pixels[(x, y)] = blue[0]
                    else:
                        pixels[(x, y)] = blue[1] if v > 0 else blue[2]
                elif in_d <= 1.06:
                    # Crisp inner mouth crease
                    pixels[(x, y)] = blue[0]
                else:
                    # Rolled 3/4 top rim collar
                    pixels[(x, y)] = blue[5] if u < 1.5 else (blue[4] if u < 6.0 else blue[3])
            else:
                # Just below front rolled rim: 1px collar shadow crease
                front_rim_v = ry * math.sqrt(max(0.0, 1.0 - min(1.0, (u / rx) ** 2)))
                if v <= front_rim_v + 1.1:
                    pixels[(x, y)] = blue[1] if u > 0 else blue[2]
                else:
                    pixels[(x, y)] = shade_blue_wall(u, rx, v - front_rim_v, h, stripe_p, ribbon)

        return mask, pixels

    # Box 1: Largest Bottom Hatbox (tilted -5 deg)
    tx1, ty1, rx1, ry1, h1, th1 = 15.5, 29.0, 12.2, 4.3, 11.8, math.radians(-5.0)
    rx1_in, ry1_in = 10.2, 3.1
    _, px_box1 = render_open_hatbox(tx1, ty1, rx1, ry1, h1, th1, rx1_in, ry1_in, 5.0, False)
    for (x, y), col in px_box1.items():
        put(img, x, y, col)

    # Box 2: Middle Hatbox nested inside Box 1 at crooked +13 deg tilt
    tx2, ty2, rx2, ry2, h2, th2 = 17.0, 20.0, 9.4, 3.4, 10.4, math.radians(13.0)
    rx2_in, ry2_in = 7.6, 2.4
    mask_box2, px_box2 = render_open_hatbox(tx2, ty2, rx2, ry2, h2, th2, rx2_in, ry2_in, 4.0, True)
    for (x, y), col in px_box2.items():
        put(img, x, y, col)

    # Re-apply Box 1's foreground front rim & front cylinder wall over Box 2's lower base
    for (x, y), col in px_box1.items():
        u1, v1 = local_uv(x, y, tx1, ty1, th1)
        in_d1 = (u1 / rx1_in) ** 2 + (v1 / ry1_in) ** 2
        if v1 > 0.0 and in_d1 > 0.92:
            put(img, x, y, col)
        elif v1 > 0.0 and 0.72 < in_d1 <= 0.92 and (x, y) in mask_box2:
            # Contact occlusion shadow where Box 2 sinks behind Box 1's front rim
            put(img, x, y, navy[0])

    # Box 3: Smallest Top Hatbox nested inside Box 2 at crooked -13 deg tilt
    tx3, ty3, rx3, ry3, h3, th3 = 14.8, 12.4, 6.5, 2.3, 8.8, math.radians(-13.0)
    mask_box3 = {}
    for y in range(48):
        for x in range(32):
            u, v = local_uv(x, y, tx3, ty3, th3)
            if in_tilted_cyl(u, v, rx3, ry3, h3):
                mask_box3[(x, y)] = (u, v)

    for (x, y), (u, v) in mask_box3.items():
        is_border = any(
            (nx, ny) not in mask_box3
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            put(img, x, y, blue[0])
        else:
            put(img, x, y, shade_blue_wall(u, rx3, v, h3, 3.5, False))

    # Re-apply Box 2's foreground front rim & front wall over Box 3's lower base
    for (x, y), col in px_box2.items():
        u2, v2 = local_uv(x, y, tx2, ty2, th2)
        in_d2 = (u2 / rx2_in) ** 2 + (v2 / ry2_in) ** 2
        if v2 > 0.0 and in_d2 > 0.92:
            # Do not overwrite pixels already behind Box 1's front wall
            u1, v1 = local_uv(x, y, tx1, ty1, th1)
            if not (v1 > 0.0 and ((u1 / rx1_in) ** 2 + (v1 / ry1_in) ** 2) > 0.92):
                put(img, x, y, col)
        elif v2 > 0.0 and 0.70 < in_d2 <= 0.92 and (x, y) in mask_box3:
            put(img, x, y, navy[0])

    # Fitted Overhanging Round Blue Lid on Box 3 (tilted -13 deg)
    lx3, ly3, rx_l, ry_l, h_l = 14.4, 10.6, 7.5, 2.8, 2.4
    mask_lid = {}
    for y in range(48):
        for x in range(32):
            u, v = local_uv(x, y, lx3, ly3, th3)
            if in_tilted_cyl(u, v, rx_l, ry_l, h_l):
                mask_lid[(x, y)] = (u, v)

    # Under-lid overhang shadow cast onto Box 3 cylinder
    for (x, y) in mask_box3:
        if (x, y) not in mask_lid and (x, y - 1) in mask_lid:
            if img.getpixel((x, y)) != blue[0]:
                put(img, x, y, blue[1])

    for (x, y), (u, v) in mask_lid.items():
        is_border = any(
            (nx, ny) not in mask_lid
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            put(img, x, y, blue[0])
            continue

        top_d = (u / rx_l) ** 2 + (v / ry_l) ** 2
        if top_d <= 1.0:
            # Clearly visible 3/4 elliptical lid top plane
            if v > 0.4 and top_d >= 0.68:
                # Front-facing lid bevel highlight
                put(img, x, y, glass[6] if u < 0.5 else blue[5])
            else:
                light = -0.55 * (u / rx_l) - 0.65 * (v / ry_l)
                if light > 0.22:
                    put(img, x, y, blue[5])
                elif light > -0.22:
                    put(img, x, y, blue[4])
                else:
                    put(img, x, y, blue[3])
        else:
            # Vertical overhanging lid skirt band
            un = u / rx_l
            if un < -0.35:
                put(img, x, y, blue[4])
            elif un < 0.25:
                put(img, x, y, blue[3])
            elif un < 0.65:
                put(img, x, y, blue[2])
            else:
                put(img, x, y, blue[1])

    # Small cast shadow on smallest lid beneath crescent handle
    put(img, 16, 10, blue[2])
    put(img, 17, 10, blue[2])
    put(img, 16, 11, blue[1])

    # 5. Gold Crescent Handle rising above the smallest lid (x=9..19, y=1..10)
    crescent_map = [
        "...0000....",
        "..055430...",
        ".055300....",
        "05430......",
        "05420...00.",
        "04320..0420",
        ".0433004310",
        "..03343210.",
        "...003200..",
        "...043210..",
    ]
    gold_lookup = {
        "0": yellow[0],
        "1": yellow[1],
        "2": yellow[2],
        "3": yellow[3],
        "4": yellow[4],
        "5": yellow[5],
    }
    for ry_idx, row in enumerate(crescent_map):
        for rx_idx, ch in enumerate(row):
            if ch != ".":
                put(img, 9 + rx_idx, 1 + ry_idx, gold_lookup[ch])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    _ = pathlib.Path(out_dir)
    _ = ImageDraw.Draw

    sprites = [
        ("fa-eclipse-wheelbarrow", (48, 32), build_eclipse_wheelbarrow()),
        ("fa-quill-tail-kite", (32, 32), build_quill_tail_kite()),
        ("fa-hatbox-stairless-nest", (32, 48), build_hatbox_stairless_nest()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()