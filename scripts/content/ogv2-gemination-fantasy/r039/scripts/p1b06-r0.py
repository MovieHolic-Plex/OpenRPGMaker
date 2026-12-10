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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), color)


def draw_line_px(img, x0, y0, x1, y1, color):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put_px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_outlined_region(img, pred_fn, shade_fn, outline_color, bbox=None):
    w, h = img.size
    if bbox is None:
        x_min, y_min, x_max, y_max = 0, 0, w - 1, h - 1
    else:
        x_min = max(0, int(bbox[0]))
        y_min = max(0, int(bbox[1]))
        x_max = min(w - 1, int(bbox[2]))
        y_max = min(h - 1, int(bbox[3]))

    inside = set()
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if pred_fn(x, y):
                inside.add((x, y))

    for (x, y) in inside:
        is_border = (
            (x - 1, y) not in inside
            or (x + 1, y) not in inside
            or (x, y - 1) not in inside
            or (x, y + 1) not in inside
        )
        if is_border and outline_color is not None:
            img.putpixel((x, y), outline_color)
        else:
            img.putpixel((x, y), shade_fn(x, y))
    return inside


def cubic_bezier(p0, p1, p2, p3, t):
    u = 1.0 - t
    x = (u ** 3) * p0[0] + 3 * (u ** 2) * t * p1[0] + 3 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0]
    y = (u ** 3) * p0[1] + 3 * (u ** 2) * t * p1[1] + 3 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1]
    return (x, y)


def draw_tube_bezier(img, p0, p1, p2, p3, r0, r1, ramp_shades, outline_color, steps=90):
    samples = []
    for i in range(steps + 1):
        t = i / float(steps)
        cx, cy = cubic_bezier(p0, p1, p2, p3, t)
        r = r0 + (r1 - r0) * t
        samples.append((cx, cy, r))

    inside = {}
    w, h = img.size
    for y in range(h):
        for x in range(w):
            best_d = 999.0
            best_off = (0.0, 0.0, 1.0)
            for (cx, cy, r) in samples:
                dx = x - cx
                dy = y - cy
                d = math.hypot(dx, dy)
                if d <= r and (d / max(r, 0.01)) < best_d:
                    best_d = d / max(r, 0.01)
                    best_off = (dx, dy, max(r, 0.01))
            if best_d <= 1.0:
                inside[(x, y)] = best_off

    for (x, y), (dx, dy, r) in inside.items():
        is_border = (
            (x - 1, y) not in inside
            or (x + 1, y) not in inside
            or (x, y - 1) not in inside
            or (x, y + 1) not in inside
        )
        if is_border:
            img.putpixel((x, y), outline_color)
        else:
            light = (-0.65 * dx - 0.75 * dy) / r
            if light > 0.32:
                img.putpixel((x, y), ramp_shades[-1])
            elif light > -0.05:
                img.putpixel((x, y), ramp_shades[-2])
            elif light > -0.42:
                img.putpixel((x, y), ramp_shades[-3])
            else:
                img.putpixel((x, y), ramp_shades[0])


def draw_contact_shadow(img, cx, cy, rx, ry):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if 0 <= x < img.width and 0 <= y < img.height:
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 0.52:
                    img.putpixel((x, y), PAL["asphalt"][0])
                elif d <= 1.0:
                    if img.getpixel((x, y))[3] == 0:
                        img.putpixel((x, y), PAL["asphalt"][1])


def build_foxglove_gramophone():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under birch stand
    draw_contact_shadow(img, 15.8, 44.3, 10.6, 2.3)

    # 2. Square birch speaking stand: front body (x=6..24, y=32..44)
    def stand_body_pred(x, y):
        if not (6 <= x <= 24 and 32 <= y <= 44):
            return False
        if y == 44 and x in (6, 24):
            return False
        return True

    def stand_body_shade(x, y):
        if y == 33:
            if x <= 14:
                return PAL["white"][2]
            if x <= 20:
                return PAL["white"][1]
            return PAL["concrete"][2]
        if x == 7:
            return PAL["white"][6] if y <= 41 else PAL["white"][5]
        if x <= 13:
            return PAL["white"][5] if y <= 39 else PAL["white"][4]
        if x <= 18:
            return PAL["white"][4] if y <= 38 else PAL["white"][3]
        if x <= 20:
            return PAL["white"][3] if y <= 37 else PAL["white"][2]
        if x <= 22:
            return PAL["white"][1]
        return PAL["concrete"][2]

    fill_outlined_region(img, stand_body_pred, stand_body_shade, PAL["concrete"][0], (5, 31, 25, 45))

    # Birch bark lenticel markings on front face
    lenticels = [
        (8, 35, PAL["concrete"][0]), (9, 35, PAL["concrete"][1]), (10, 35, PAL["concrete"][2]),
        (8, 36, PAL["white"][6]), (9, 36, PAL["white"][6]),
        (7, 39, PAL["concrete"][1]), (8, 39, PAL["concrete"][0]), (9, 39, PAL["concrete"][2]),
        (8, 42, PAL["concrete"][2]), (9, 42, PAL["concrete"][1]),
        (21, 35, PAL["concrete"][1]), (22, 35, PAL["concrete"][0]),
        (21, 36, PAL["white"][4]),
        (20, 38, PAL["concrete"][1]), (21, 38, PAL["concrete"][0]), (22, 38, PAL["concrete"][0]),
        (20, 42, PAL["concrete"][1]), (21, 42, PAL["concrete"][0]),
    ]
    for lx, ly, col in lenticels:
        put_px(img, lx, ly, col)

    # Open mouthpiece below on front face (x=11..19, y=35..43)
    def mouthpiece_pred(x, y):
        if not (11 <= x <= 19 and 35 <= y <= 43):
            return False
        if (x in (11, 19)) and (y in (35, 43)):
            return False
        return True

    def mouthpiece_shade(x, y):
        if x + y <= 50:
            return PAL["cedar"][5]
        if x + y <= 53:
            return PAL["cedar"][4]
        if x + y <= 56:
            return PAL["wood"][4]
        return PAL["wood"][2]

    fill_outlined_region(img, mouthpiece_pred, mouthpiece_shade, PAL["wood"][0], (10, 34, 20, 44))

    # Hollow dark acoustic aperture inside mouthpiece
    for y in range(37, 42):
        for x in range(13, 18):
            if (x in (13, 17)) and (y in (37, 41)):
                continue
            if y <= 38:
                put_px(img, x, y, PAL["ink"][0])
            elif y == 39:
                put_px(img, x, y, PAL["ink"][0] if 14 <= x <= 16 else PAL["darkwood"][1])
            elif y == 40:
                put_px(img, x, y, PAL["wood"][1] if x in (13, 17) else PAL["wood"][2])
            else:
                put_px(img, x, y, PAL["cedar"][3] if x in (14, 15) else PAL["wood"][3])

    # 3. Square birch speaking stand: 3/4 top plane (x=5..25, y=26..32, ~37% height of stand)
    def stand_top_pred(x, y):
        if not (5 <= x <= 25 and 26 <= y <= 32):
            return False
        if (x in (5, 25)) and (y in (26, 32)):
            return False
        return True

    def stand_top_shade(x, y):
        if y == 31:
            if x <= 13:
                return PAL["white"][6]
            if x <= 19:
                return PAL["white"][5]
            return PAL["white"][3]
        if x <= 10 and y <= 28:
            return PAL["cream"][6]
        if x <= 16:
            return PAL["cream"][5]
        if x <= 20:
            return PAL["cream"][4]
        return PAL["cream"][3]

    fill_outlined_region(img, stand_top_pred, stand_top_shade, PAL["concrete"][0], (4, 25, 26, 33))
    # Subtle wood grain & birch rim detail on top plane
    draw.line([(8, 28), (10, 28)], fill=PAL["cream"][4])
    draw.line([(17, 29), (21, 29)], fill=PAL["cream"][3])
    put_px(img, 7, 31, PAL["concrete"][1])
    put_px(img, 8, 31, PAL["concrete"][0])
    put_px(img, 21, 31, PAL["concrete"][0])
    put_px(img, 22, 31, PAL["concrete"][1])

    # 4. Basal green leaves rooted on top of the stand
    def basal_leaves_pred(x, y):
        d1 = ((x - 9.3) / 3.1) ** 2 + ((y - 29.0) / 1.7) ** 2 <= 1.0
        d2 = ((x - 15.2) / 3.3) ** 2 + ((y - 29.2) / 1.7) ** 2 <= 1.0
        return d1 or d2

    def basal_leaves_shade(x, y):
        if y <= 28 and x <= 14:
            return PAL["foliage"][6]
        if x <= 13:
            return PAL["foliage"][5]
        if x <= 16:
            return PAL["foliage"][4]
        return PAL["foliage"][3]

    fill_outlined_region(img, basal_leaves_pred, basal_leaves_shade, PAL["foliage"][0], (5, 26, 20, 32))

    # 5. Curved green stem rising in a gooseneck arch from top of stand
    draw_tube_bezier(
        img,
        (12.0, 28.5),
        (2.8, 24.5),
        (2.5, 2.5),
        (11.8, 10.2),
        2.15,
        1.75,
        [PAL["foliage"][2], PAL["foliage"][4], PAL["foliage"][5], PAL["foliage"][6]],
        PAL["foliage"][0],
    )
    # Small botanical bract sprout on outer stem curve
    put_px(img, 2, 15, PAL["foliage"][0])
    put_px(img, 3, 15, PAL["foliage"][0])
    put_px(img, 2, 16, PAL["foliage"][0])
    put_px(img, 3, 16, PAL["foliage"][5])
    put_px(img, 3, 17, PAL["foliage"][0])

    # 6. Single large foxglove bell flaring sideways (x=10..30, y=3..25)
    bell_slices = []
    for i in range(45):
        s = i / 44.0
        cx = 11.2 + 13.3 * s
        cy = 10.2 + 3.9 * (s ** 1.2)
        rx = 1.6 + 3.0 * (s ** 1.3)
        ry = 2.6 + 4.6 * s + 2.4 * (s ** 3)
        bell_slices.append((cx, cy, rx, ry))

    # Ruffled foxglove petal lobes around flared right mouth
    petal_lobes = [
        (24.3, 5.2, 3.5, 2.1),
        (27.6, 13.2, 2.4, 5.0),
        (25.8, 21.8, 4.3, 2.8),
        (21.6, 19.6, 3.2, 3.4),
    ]

    def bell_pred(x, y):
        for (cx, cy, rx, ry) in bell_slices:
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                return True
        for (cx, cy, rx, ry) in petal_lobes:
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                return True
        return False

    def bell_shade(x, y):
        u = max(0.0, min(1.0, (x - 11.0) / 17.0))
        cy_mid = 10.2 + 3.9 * (u ** 1.2)
        half_h = max(2.5, 2.6 + 4.6 * u + 2.4 * (u ** 3))
        ny = (y - cy_mid) / half_h

        # Flared petal rim highlights on right
        if x >= 22 and (ny < -0.62 or ny > 0.72 or x >= 27):
            return PAL["pink"][5] if ny < 0.2 else PAL["pink"][4]

        # Subtle longitudinal bell ribs
        rib = 0.08 * math.sin(y * 1.15 - x * 0.25)
        val = -ny + 0.25 * (1.0 - u) + rib
        if val > 0.62:
            return PAL["pink"][5]
        if val > 0.22:
            return PAL["pink"][4]
        if val > -0.18:
            return PAL["pink"][3]
        if val > -0.58:
            return PAL["pink"][2]
        return PAL["pink"][1]

    fill_outlined_region(img, bell_pred, bell_shade, PAL["pink"][0], (9, 2, 31, 26))

    # Open flared bell mouth interior & spotted foxglove throat
    def throat_pred(x, y):
        d_main = ((x - 25.0) / 3.5) ** 2 + ((y - 14.2) / 7.6) ** 2 <= 1.0
        d_lip = ((x - 26.2) / 3.2) ** 2 + ((y - 20.6) / 2.3) ** 2 <= 1.0
        return d_main or d_lip

    for y in range(5, 24):
        for x in range(20, 30):
            if throat_pred(x, y):
                # Near-side inner petal rim crease on left of opening
                if not throat_pred(x - 1, y):
                    put_px(img, x, y, PAL["pink"][2] if y <= 14 else PAL["pink"][1])
                    continue
                # Deep shaded acoustic upper-left throat
                deep = ((x - 22.8) / 2.6) ** 2 + ((y - 11.2) / 4.8) ** 2
                if deep <= 0.65:
                    put_px(img, x, y, PAL["pink"][0])
                elif deep <= 1.15:
                    put_px(img, x, y, PAL["maple"][1] if y < 12 else PAL["pink"][1])
                else:
                    # Pale cream-pink lower/right foxglove throat
                    if x + y >= 45:
                        put_px(img, x, y, PAL["cream"][6])
                    elif y >= 15:
                        put_px(img, x, y, PAL["white"][5])
                    else:
                        put_px(img, x, y, PAL["pink"][5])

    # Golden anthers tucked inside upper foxglove throat
    put_px(img, 22, 9, PAL["yellow"][5])
    put_px(img, 23, 9, PAL["yellow"][4])
    put_px(img, 22, 10, PAL["yellow"][4])
    put_px(img, 23, 11, PAL["yellow"][5])

    # Signature maroon foxglove freckles ringed in bright white on lower inner lip
    spots = [(24, 14), (26, 12), (26, 16), (24, 18), (27, 19), (25, 21), (28, 21)]
    for sx, sy in spots:
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if throat_pred(sx + ox, sy + oy):
                cur = img.getpixel((sx + ox, sy + oy))
                if cur not in (PAL["pink"][0], PAL["pink"][1], PAL["maple"][1]):
                    put_px(img, sx + ox, sy + oy, PAL["white"][6])
        put_px(img, sx, sy, PAL["pink"][0])

    # 7. Pointed green 5-sepal calyx cupping narrow left base of bell
    def calyx_pred(x, y):
        if ((x - 11.2) / 2.4) ** 2 + ((y - 10.2) / 3.3) ** 2 <= 1.0:
            return True
        # Pointed sepal fingers gripping bell
        if 11 <= x <= 15 and 7 <= y <= 8 and (y - 6) <= (16 - x):
            return True
        if 11 <= x <= 15 and 10 <= y <= 11:
            return True
        if 11 <= x <= 14 and 12 <= y <= 13 and (x - 11) <= (14 - y):
            return True
        return False

    def calyx_shade(x, y):
        if y <= 8:
            return PAL["foliage"][6] if x <= 13 else PAL["foliage"][5]
        if y <= 10:
            return PAL["foliage"][5] if x <= 12 else PAL["foliage"][4]
        if y <= 11:
            return PAL["foliage"][3]
        return PAL["foliage"][2]

    fill_outlined_region(img, calyx_pred, calyx_shade, PAL["foliage"][0], (8, 6, 17, 15))

    return img


def draw_wooden_wheel(img, cx, cy, rx, ry, rx_in, ry_in, thick_dx, thick_dy, num_spokes, is_far=False):
    # Spokes first so rim cleanly overlaps their outer ends
    spoke_light = PAL["cedar"][3] if is_far else PAL["cedar"][4]
    spoke_dark = PAL["wood"][2] if is_far else PAL["wood"][3]
    for k in range(num_spokes):
        ang = (2.0 * math.pi * k) / num_spokes + 0.35
        x_end = cx + (rx_in + 0.6) * math.cos(ang)
        y_end = cy + (ry_in + 0.6) * math.sin(ang)
        col = spoke_light if math.sin(ang) + math.cos(ang) < 0.2 else spoke_dark
        draw_line_px(img, cx, cy, x_end, y_end, col)

    # 3/4 rim with top-left thickness offset and open spoke window
    def rim_pred(x, y):
        outer1 = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0
        outer2 = ((x - (cx + thick_dx)) / rx) ** 2 + ((y - (cy + thick_dy)) / ry) ** 2 <= 1.0
        inner = ((x - (cx + 0.15)) / rx_in) ** 2 + ((y - (cy + 0.1)) / ry_in) ** 2 < 1.0
        return (outer1 or outer2) and (not inner)

    def rim_shade(x, y):
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        light = -0.65 * nx - 0.75 * ny
        if is_far:
            if light > 0.35:
                return PAL["cedar"][4]
            if light > -0.15:
                return PAL["wood"][4]
            return PAL["wood"][2]
        else:
            if light > 0.42:
                return PAL["cedar"][5]
            if light > 0.05:
                return PAL["cedar"][4]
            if light > -0.35:
                return PAL["wood"][4]
            return PAL["wood"][2]

    fill_outlined_region(
        img,
        rim_pred,
        rim_shade,
        PAL["wood"][0],
        (cx - rx - 3, cy - ry - 3, cx + rx + 3, cy + ry + 3),
    )

    # Hub cap
    hub_r = 1.6 if rx < 6.0 else 2.1
    def hub_pred(x, y):
        return ((x - cx) / hub_r) ** 2 + ((y - cy) / hub_r) ** 2 <= 1.0

    def hub_shade(x, y):
        if x <= cx and y <= cy:
            return PAL["cedar"][5] if not is_far else PAL["cedar"][4]
        return PAL["wood"][3]

    fill_outlined_region(img, hub_pred, hub_shade, PAL["wood"][0], (cx - 3, cy - 3, cx + 3, cy + 3))


def build_clover_tricycle():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadows under all three wheels
    draw_contact_shadow(img, 11.5, 19.3, 4.8, 1.5)
    draw_contact_shadow(img, 9.5, 28.0, 5.4, 1.8)
    draw_contact_shadow(img, 36.5, 28.2, 7.6, 1.9)

    # 2. Far low rear wheel (staggered higher in Y for strict 3/4 top-down depth)
    draw_wooden_wheel(img, 11.5, 14.5, 4.5, 4.5, 2.4, 2.4, -0.7, -0.4, 4, is_far=True)

    # 3. Rear 3/4 twig axle & rear frame triangle struts
    twig_shades = [PAL["wood"][2], PAL["wood"][4], PAL["cedar"][4], PAL["cedar"][5]]
    draw_tube_bezier(
        img, (11.5, 14.5), (10.8, 17.5), (10.0, 20.0), (9.5, 23.0), 1.45, 1.45, twig_shades, PAL["wood"][0], steps=30
    )
    draw_tube_bezier(
        img, (11.5, 14.2), (13.5, 13.5), (15.5, 13.5), (17.5, 13.8), 1.35, 1.45, twig_shades, PAL["wood"][0], steps=30
    )
    draw_tube_bezier(
        img, (9.5, 22.5), (12.0, 19.5), (14.8, 16.5), (17.5, 14.5), 1.45, 1.5, twig_shades, PAL["wood"][0], steps=35
    )

    # 4. Far front fork blade & far pedal (behind tall front wheel)
    draw_tube_bezier(
        img, (31.5, 10.2), (33.5, 13.0), (35.2, 15.8), (36.8, 18.5), 1.25, 1.2,
        [PAL["wood"][1], PAL["wood"][2], PAL["wood"][3], PAL["cedar"][3]], PAL["wood"][0], steps=30
    )
    draw_line_px(img, 36, 18, 35, 15, PAL["wood"][0])
    for px in range(33, 37):
        put_px(img, px, 14, PAL["wood"][0])
        put_px(img, px, 15, PAL["cedar"][3] if px in (34, 35) else PAL["wood"][0])

    # 5. Curved main twig frame backbone from saddle post to head tube
    draw_tube_bezier(
        img, (17.2, 14.2), (22.5, 16.2), (27.5, 14.0), (31.5, 9.8), 1.65, 1.55, twig_shades, PAL["wood"][0], steps=50
    )
    # Little natural twig knot stub on lower frame
    put_px(img, 24, 16, PAL["cedar"][4])
    put_px(img, 24, 17, PAL["wood"][0])
    put_px(img, 25, 17, PAL["wood"][0])

    # 6. Tall front spoked twig wheel (19px tall vs 10px rear wheels)
    draw_wooden_wheel(img, 36.5, 19.0, 7.4, 8.8, 5.1, 6.4, -0.9, -0.4, 6, is_far=False)

    # Foreground near front fork leg passing down to front hub
    draw_tube_bezier(
        img, (31.3, 10.2), (32.6, 14.2), (34.4, 16.8), (36.3, 19.0), 1.4, 1.3, twig_shades, PAL["wood"][0], steps=35
    )

    # Foreground front hub cap & near pedal platform in 3/4 view
    for hy in range(18, 21):
        for hx in range(35, 38):
            put_px(img, hx, hy, PAL["wood"][0])
    put_px(img, 36, 19, PAL["cedar"][5])
    draw_line_px(img, 36, 20, 33, 24, PAL["wood"][0])
    draw_line_px(img, 35, 20, 32, 24, PAL["cedar"][4])
    for py in range(23, 26):
        for px in range(30, 35):
            if py in (23, 25) or px in (30, 34):
                put_px(img, px, py, PAL["wood"][0])
            else:
                put_px(img, px, py, PAL["cedar"][5] if px <= 32 else PAL["cedar"][4])

    # 7. Near low rear wheel in foreground
    draw_wooden_wheel(img, 9.5, 23.0, 4.9, 4.9, 2.6, 2.6, -0.8, -0.4, 4, is_far=False)

    # 8. Broad 3-leaflet clover-leaf saddle showing full 3/4 top plane (x=8..24, y=6..18)
    def heart_leaflet(x, y, tip_x, tip_y, dir_x, dir_y, length, width):
        dx = x - tip_x
        dy = y - tip_y
        # Project onto leaflet axis
        along = dx * dir_x + dy * dir_y
        perp = -dx * dir_y + dy * dir_x
        # Compress Y slightly for 3/4 top-down plane
        if along < -0.4 or along > length + 1.2:
            return False
        t = max(0.0, min(1.2, along / length))
        # Heart lobe width expands from tip and notches at outer edge
        half_w = width * (0.25 + 0.95 * math.sin(min(1.0, t) * math.pi * 0.72))
        notch = 0.75 * math.exp(-((perp / max(0.8, width * 0.32)) ** 2)) if t > 0.82 else 0.0
        max_t = 1.05 - 0.16 * notch + 0.08 * (abs(perp) / max(1.0, width))
        return abs(perp) <= half_w and t <= max_t

    def clover_pred(x, y):
        # 3 broad clover leaflets radiating from saddle center (16.8, 12.8)
        y_unsq = 12.8 + (y - 12.8) * 1.22
        l_back = heart_leaflet(x, y_unsq, 16.8, 12.6, 0.08, -0.99, 5.8, 3.8)
        l_left = heart_leaflet(x, y_unsq, 16.5, 12.8, -0.96, -0.26, 6.6, 3.9)
        l_front = heart_leaflet(x, y_unsq, 17.0, 13.0, 0.74, 0.67, 6.2, 4.0)
        return l_back or l_left or l_front

    def clover_shade(x, y):
        # Cushion skirt thickness on lower rows
        if not clover_pred(x, y + 1):
            return PAL["foliage"][2] if x <= 16 else PAL["foliage"][1]
        dist_c = math.hypot(x - 16.8, (y - 12.8) * 1.25)
        if dist_c < 1.8:
            return PAL["foliage"][3]
        light = -0.55 * (x - 16.5) - 0.85 * (y - 12.5)
        if light > 2.2:
            return PAL["foliage"][6]
        if light > -0.6:
            return PAL["foliage"][5]
        if light > -3.2:
            return PAL["foliage"][4]
        return PAL["foliage"][3]

    fill_outlined_region(img, clover_pred, clover_shade, PAL["foliage"][0], (7, 5, 25, 19))

    # Leaflet division creases & signature pale clover V-chevrons on top plane
    put_px(img, 17, 13, PAL["foliage"][2])
    put_px(img, 15, 11, PAL["foliage"][2])
    put_px(img, 19, 11, PAL["foliage"][2])
    put_px(img, 14, 15, PAL["foliage"][2])
    chevrons = [
        # Upper leaflet chevron
        (16, 9, PAL["green"][5]), (17, 8, PAL["green"][5]), (18, 9, PAL["green"][5]),
        # Left leaflet chevron
        (13, 11, PAL["green"][5]), (12, 12, PAL["green"][5]), (13, 13, PAL["foliage"][6]),
        # Front-near leaflet chevron
        (19, 14, PAL["foliage"][6]), (20, 15, PAL["green"][5]), (18, 16, PAL["green"][5]),
    ]
    for cx_p, cy_p, col in chevrons:
        put_px(img, cx_p, cy_p, col)

    # 9. Curled green vine handlebars spreading wide in 3/4 top-down perspective
    vine_shades = [PAL["foliage"][2], PAL["foliage"][4], PAL["foliage"][5], PAL["foliage"][6]]
    # Far handlebar arching up-right into a spiral tendril curl
    draw_tube_bezier(
        img, (31.5, 8.8), (32.0, 4.0), (35.2, 2.0), (37.2, 3.8), 1.35, 1.15, vine_shades, PAL["foliage"][0], steps=35
    )
    draw_tube_bezier(
        img, (37.2, 3.8), (37.8, 5.5), (35.5, 6.2), (34.8, 4.6), 1.15, 0.95, vine_shades, PAL["foliage"][0], steps=25
    )
    # Near handlebar sweeping forward-left into a foreground spiral tendril grip
    draw_tube_bezier(
        img, (31.2, 9.4), (27.8, 7.2), (25.0, 8.4), (25.4, 10.6), 1.45, 1.2, vine_shades, PAL["foliage"][0], steps=35
    )
    draw_tube_bezier(
        img, (25.4, 10.6), (26.0, 12.0), (28.4, 11.8), (28.0, 9.8), 1.2, 1.0, vine_shades, PAL["foliage"][0], steps=25
    )
    # Stem collar wrap where handlebars meet twig head tube
    for wx in range(30, 33):
        put_px(img, wx, 9, PAL["foliage"][5] if wx == 30 else PAL["foliage"][4])
        put_px(img, wx, 10, PAL["foliage"][0])

    return img


def build_buttercup_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under flared stem foot
    draw_contact_shadow(img, 16.0, 28.1, 8.8, 2.2)

    # 2. Flared green stem foot & calyx sepals (y=19..29, x=7..24)
    def foot_pred(x, y):
        if 21 <= y <= 29:
            t = max(0.0, (y - 21.0) / 6.0)
            half_w = 3.5 + 4.4 * (t ** 1.35)
            flute = 0.35 * math.cos((x - 15.5) * 0.95)
            if y <= 26:
                return abs(x - 15.5) <= half_w
            return ((x - 15.5) / 7.9) ** 2 + ((y - (26.6 + flute)) / 2.3) ** 2 <= 1.0
        return False

    def foot_shade(x, y):
        dx = x - 15.5
        flute = 0.35 * math.sin(dx * 1.1)
        val = -dx / 7.5 + flute - 0.1 * (y - 24)
        if val > 0.55:
            return PAL["foliage"][6]
        if val > 0.20:
            return PAL["foliage"][5]
        if val > -0.15:
            return PAL["foliage"][4]
        if val > -0.50:
            return PAL["foliage"][3]
        return PAL["foliage"][2] if dx < 6.2 else PAL["foliage"][1]

    fill_outlined_region(img, foot_pred, foot_shade, PAL["foliage"][0], (6, 20, 26, 30))

    # Green calyx sepals peeking out beneath petals on left & right
    def sepal_pred(x, y):
        left_s = ((x - 9.2) / 2.6) ** 2 + ((y - 20.6) / 1.7) ** 2 <= 1.0
        right_s = ((x - 21.8) / 2.6) ** 2 + ((y - 20.6) / 1.7) ** 2 <= 1.0
        return left_s or right_s

    def sepal_shade(x, y):
        if x < 15:
            return PAL["foliage"][5] if y <= 20 else PAL["foliage"][4]
        return PAL["foliage"][3] if y <= 20 else PAL["foliage"][2]

    fill_outlined_region(img, sepal_pred, sepal_shade, PAL["foliage"][0], (5, 18, 26, 23))

    # 3. Two tall rear buttercup petals wrapping around back & sides of the deep seat
    def rotated_ellipse(x, y, cx, cy, rx, ry, deg):
        rad = math.radians(deg)
        ca, sa = math.cos(rad), math.sin(rad)
        dx, dy = x - cx, y - cy
        rx_p = dx * ca + dy * sa
        ry_p = -dx * sa + dy * ca
        return (rx_p / rx) ** 2 + (ry_p / ry) ** 2

    # Tall Rear-Right Petal (x=15..28, y=2..19)
    def right_petal_pred(x, y):
        return rotated_ellipse(x, y, 21.2, 10.4, 6.7, 8.3, 16.0) <= 1.0

    def right_petal_shade(x, y):
        # Rolled top rim vs outer right shadow wall vs concave lit inner bowl
        if y <= 4 and x <= 24:
            return PAL["yellow"][5]
        if x >= 26:
            return PAL["yellow"][1]
        if x == 25:
            return PAL["yellow"][2]
        if x == 24:
            return PAL["yellow"][3]
        # Concave inner right bowl catches top-left light directly
        d_spec = math.hypot(x - 20.0, y - 6.8)
        if d_spec < 2.6:
            return PAL["yellow"][5]
        if y <= 11:
            return PAL["yellow"][4]
        return PAL["yellow"][3] if y <= 14 else PAL["orange"][3]

    fill_outlined_region(img, right_petal_pred, right_petal_shade, PAL["yellow"][0], (13, 1, 29, 20))

    # Tall Rear-Left Petal (x=3..16, y=2..19)
    def left_petal_pred(x, y):
        return rotated_ellipse(x, y, 9.8, 10.4, 6.7, 8.3, -16.0) <= 1.0

    def left_petal_shade(x, y):
        # Glossy waxy top-left rolled rim & forward left armrest shoulder
        if y <= 4 or x <= 5:
            return PAL["yellow"][5]
        if x == 6 or y == 5:
            return PAL["yellow"][4]
        # Concave inner left hollow turns slightly into warm golden shade
        if 7 <= x <= 10 and 7 <= y <= 12:
            return PAL["yellow"][2] if x <= 8 else PAL["yellow"][3]
        if y >= 13:
            return PAL["orange"][3] if x >= 9 else PAL["yellow"][3]
        return PAL["yellow"][4]

    fill_outlined_region(img, left_petal_pred, left_petal_shade, PAL["yellow"][0], (2, 1, 18, 20))

    # Soften lower inner meeting seam between the two rear petals while keeping top V-cleft crisp
    for sy in range(6, 11):
        put_px(img, 15, sy, PAL["yellow"][2])
        put_px(img, 16, sy, PAL["yellow"][3])

    # 4. Deep child's seat cushion in 3/4 top-down view (plush buttercup moss-velvet dome)
    def cushion_pred(x, y):
        return ((x - 15.5) / 8.3) ** 2 + ((y - 14.3) / 4.3) ** 2 <= 1.0

    def cushion_shade(x, y):
        nx = (x - 15.5) / 8.3
        ny = (y - 14.3) / 4.3
        light = -0.6 * nx - 0.7 * ny
        if light > 0.35:
            return PAL["moss"][5]
        if light > 0.02:
            return PAL["moss"][4]
        if light > -0.32:
            return PAL["moss"][3]
        return PAL["moss"][2] if nx < 0.65 else PAL["moss"][1]

    fill_outlined_region(img, cushion_pred, cushion_shade, PAL["moss"][0], (6, 9, 25, 19))

    # Tufted button dimple in center of child's seat cushion
    put_px(img, 15, 14, PAL["moss"][1])
    put_px(img, 16, 14, PAL["moss"][2])
    put_px(img, 14, 13, PAL["moss"][2])
    put_px(img, 17, 13, PAL["moss"][2])
    put_px(img, 15, 15, PAL["moss"][5])
    put_px(img, 16, 15, PAL["moss"][5])

    # Golden buttercup stamen pollen pips tucked along rear cushion crease
    for sx, col in [(10, PAL["yellow"][5]), (12, PAL["orange"][4]), (14, PAL["yellow"][5]),
                    (17, PAL["orange"][4]), (19, PAL["yellow"][5]), (21, PAL["orange"][4])]:
        put_px(img, sx, 10, col)

    # 5. One low front petal dipping gently across front below the cushion lip (x=6..25, y=15..22)
    def front_petal_pred(x, y):
        if not (6 <= x <= 25):
            return False
        u = (x - 15.5) / 9.2
        if abs(u) > 1.0:
            return False
        y_top = 15.0 + 1.8 * (1.0 - (u ** 2))
        y_bot = 22.3 - 3.2 * (u ** 2)
        return y_top <= y <= y_bot

    def front_petal_shade(x, y):
        u = (x - 15.5) / 9.2
        y_top = 15.0 + 1.8 * (1.0 - (u ** 2))
        dy = y - y_top
        # Waxy rolled upper lip highlight
        if dy <= 1.7:
            if x <= 17:
                return PAL["yellow"][5]
            if x <= 21:
                return PAL["yellow"][4]
            return PAL["yellow"][3]
        # Plump curved exterior front belly shaded from top-left to bottom-right
        val = -0.65 * u - 0.22 * (dy - 2.0)
        if val > 0.25:
            return PAL["yellow"][4]
        if val > -0.15:
            return PAL["yellow"][3]
        if val > -0.48:
            return PAL["yellow"][2]
        return PAL["orange"][2] if dy < 3.8 else PAL["yellow"][1]

    fill_outlined_region(img, front_petal_pred, front_petal_shade, PAL["yellow"][0], (5, 14, 26, 24))

    # Subtle glossy petal sheen & curved vein accents on front petal
    put_px(img, 11, 18, PAL["yellow"][5])
    put_px(img, 12, 18, PAL["yellow"][5])
    put_px(img, 15, 19, PAL["yellow"][4])
    put_px(img, 18, 20, PAL["yellow"][2])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-foxglove-fairy-gramophone", (32, 48), build_foxglove_gramophone()),
        ("fa-clover-pedal-tricycle", (48, 32), build_clover_tricycle()),
        ("fa-buttercup-eggcup-chair", (32, 32), build_buttercup_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()