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
VALID_RGBS = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def composite_over(dst, src):
    w, h = dst.size
    spx = src.load()
    dpx = dst.load()
    for y in range(h):
        for x in range(w):
            c = spx[x, y]
            if c[3] == 255:
                dpx[x, y] = c


def is_mask_boundary(mask, x, y, w, h):
    if not mask[y][x]:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def draw_royal_powder_stool():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cx = 15.5

    # 1. Soft grounded contact shadow
    for y in range(25, 30):
        for x in range(3, 29):
            dx = (x - 16.0) / 12.5
            dy = (y - 27.0) / 2.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                put_px(img, x, y, PAL["asphalt"][0] if d < 0.55 else PAL["asphalt"][1])

    # Extra contact shadow directly under the two front feet
    for fx in (10.8, 20.2):
        for x in range(int(fx) - 2, int(fx) + 3):
            put_px(img, x, 29, PAL["asphalt"][1])
        for x in range(int(fx) - 1, int(fx) + 2):
            put_px(img, x, 29, PAL["asphalt"][0])

    # 2. Dark underside shadow cavity revealed by the lifted front hem
    for y in range(21, 28):
        for x in range(7, 25):
            dx = abs(x - cx)
            if dx <= 8.5 and y <= 27:
                put_px(img, x, y, PAL["ink"][0] if y >= 23 else PAL["rooftile"][0])

    # 3. Bell-shaped pleated skirt (warm champagne-rose kinari silk)
    skirt_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    skirt_mask = [[False] * w for _ in range(h)]

    def skirt_hw(y):
        t = max(0.0, min(1.0, (y - 13.0) / 13.0))
        return 8.3 + 4.4 * (3.0 * t * t - 2.0 * t * t * t)

    def skirt_y_hem(x):
        dx = abs(x - cx)
        if dx < 7.6:
            # Graceful lifted front arch exposing the two gilded feet
            lift = 4.2 * (1.0 - (dx / 7.6) ** 2)
            base_y = 26.2 - lift
        elif dx <= 9.6:
            base_y = 26.2
        elif dx <= 11.4:
            base_y = 25.3
        else:
            base_y = 24.3
        # Subtle ripple for pleats
        hw_bot = 12.6
        u = (x - cx) / hw_bot
        ripple = 0.45 * math.cos(u * math.pi * 7.0)
        return int(round(base_y + ripple))

    for y in range(13, 28):
        hw = skirt_hw(y)
        y_limit_map = [skirt_y_hem(x) for x in range(w)]
        for x in range(w):
            if abs(x - cx) <= hw and y <= y_limit_map[x]:
                skirt_mask[y][x] = True

    for y in range(13, 28):
        hw = skirt_hw(y)
        for x in range(w):
            if not skirt_mask[y][x]:
                continue
            y_hem = skirt_y_hem(x)
            u = (x - cx) / max(1.0, hw)

            if is_mask_boundary(skirt_mask, x, y, w, h):
                col = PAL["stone"][1] if x > 18 or y == y_hem else PAL["kinari"][0]
                put_px(skirt_layer, x, y, col)
                continue

            # Decorative plum & gold trim ribbon 1px above lifted hem
            if y == y_hem - 1:
                col = PAL["pink"][2] if u < 0.15 else PAL["pink"][1]
                put_px(skirt_layer, x, y, col)
                continue

            # Radial accordion/box pleats following the bell flare
            pleat_pos = (u + 1.0) * 4.5  # ~9 pleats across width
            frac = pleat_pos - math.floor(pleat_pos)
            # Left slope of each pleat catches top-left light; valley is dark
            if frac < 0.14 or frac > 0.90:
                pleat_val = -0.35
            elif frac < 0.52:
                pleat_val = 0.35
            else:
                pleat_val = -0.10

            # Cylindrical top-left lighting + top cushion cast shadow
            cyl_light = -0.45 * u - 0.12 * ((y - 14.0) / 13.0)
            waist_shadow = -0.30 if y <= 15 else 0.0
            score = 0.52 + cyl_light + pleat_val + waist_shadow

            if score < 0.22:
                col = PAL["kinari"][0]
            elif score < 0.42:
                col = PAL["kinari"][1]
            elif score < 0.62:
                col = PAL["kinari"][2]
            elif score < 0.80:
                col = PAL["kinari"][3]
            elif score < 0.94:
                col = PAL["kinari"][4]
            else:
                col = PAL["kinari"][5]
            put_px(skirt_layer, x, y, col)

    composite_over(img, skirt_layer)

    # 4. Two sculpted gilded feet peeking below the lifted front hem
    # Left gilded cabriole/paw foot (x=9..13, y=23..28)
    left_foot_pixels = {
        (10, 23): PAL["yellow"][0], (11, 23): PAL["yellow"][3], (12, 23): PAL["yellow"][2], (13, 23): PAL["yellow"][0],
        (10, 24): PAL["yellow"][0], (11, 24): PAL["yellow"][4], (12, 24): PAL["yellow"][2], (13, 24): PAL["yellow"][0],
        (9, 25): PAL["yellow"][0], (10, 25): PAL["yellow"][5], (11, 25): PAL["yellow"][4], (12, 25): PAL["yellow"][1], (13, 25): PAL["yellow"][0],
        (9, 26): PAL["yellow"][0], (10, 26): PAL["yellow"][4], (11, 26): PAL["yellow"][3], (12, 26): PAL["yellow"][1], (13, 26): PAL["yellow"][0],
        (8, 27): PAL["yellow"][0], (9, 27): PAL["yellow"][5], (10, 27): PAL["yellow"][4], (11, 27): PAL["yellow"][2], (12, 27): PAL["yellow"][0],
        (8, 28): PAL["yellow"][0], (9, 28): PAL["yellow"][0], (10, 28): PAL["yellow"][0], (11, 28): PAL["yellow"][0],
    }
    for (fx, fy), col in left_foot_pixels.items():
        if fy > skirt_y_hem(fx):
            put_px(img, fx, fy, col)

    # Right gilded cabriole/paw foot (x=18..23, y=23..28)
    right_foot_pixels = {
        (18, 23): PAL["yellow"][0], (19, 23): PAL["yellow"][3], (20, 23): PAL["yellow"][2], (21, 23): PAL["yellow"][0],
        (18, 24): PAL["yellow"][0], (19, 24): PAL["yellow"][4], (20, 24): PAL["yellow"][2], (21, 24): PAL["yellow"][0],
        (18, 25): PAL["yellow"][0], (19, 25): PAL["yellow"][4], (20, 25): PAL["yellow"][3], (21, 25): PAL["yellow"][1], (22, 25): PAL["yellow"][0],
        (18, 26): PAL["yellow"][0], (19, 26): PAL["yellow"][3], (20, 26): PAL["yellow"][2], (21, 26): PAL["yellow"][1], (22, 26): PAL["yellow"][0],
        (19, 27): PAL["yellow"][0], (20, 27): PAL["yellow"][4], (21, 27): PAL["yellow"][3], (22, 27): PAL["yellow"][1], (23, 27): PAL["yellow"][0],
        (20, 28): PAL["yellow"][0], (21, 28): PAL["yellow"][0], (22, 28): PAL["yellow"][0], (23, 28): PAL["yellow"][0],
    }
    for (fx, fy), col in right_foot_pixels.items():
        if fy > skirt_y_hem(fx):
            put_px(img, fx, fy, col)

    # 5. Round plum velvet seat (3/4 top plane ellipse y=3..13 + plump front rim y=10..15 + gold waist cord)
    seat_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    seat_mask = [[False] * w for _ in range(h)]
    rx_top, ry_top = 9.4, 4.8
    cy_top = 8.0
    rx_rim, ry_rim = 9.6, 5.2
    cy_rim = 10.2

    for y in range(2, 17):
        for x in range(5, 27):
            in_top = ((x - cx) / rx_top) ** 2 + ((y - cy_top) / ry_top) ** 2 <= 1.0
            in_rim = y >= cy_top and (((x - cx) / rx_rim) ** 2 + ((y - cy_rim) / ry_rim) ** 2 <= 1.0)
            in_mid = cy_top <= y <= cy_rim and abs(x - cx) <= rx_top
            if in_top or in_rim or in_mid:
                seat_mask[y][x] = True

    for y in range(2, 17):
        for x in range(5, 27):
            if not seat_mask[y][x]:
                continue
            u = (x - cx) / rx_rim

            # Gold braided cord trim along the bottom seam of the cushion
            if not seat_mask[y + 1][x] and y >= 11:
                if abs(x - cx) >= 8.5:
                    col = PAL["yellow"][0]
                elif u < -0.25:
                    col = PAL["yellow"][4]
                elif u < 0.20:
                    col = PAL["yellow"][3]
                elif u < 0.58:
                    col = PAL["yellow"][2]
                else:
                    col = PAL["yellow"][1]
                put_px(seat_layer, x, y, col)
                continue

            if is_mask_boundary(seat_mask, x, y, w, h):
                col = PAL["rooftile"][0] if (x > 18 or y > 11) else PAL["pink"][0]
                put_px(seat_layer, x, y, col)
                continue

            # Distinguish top plane of velvet dome vs plump front cylinder wall
            top_ellipse_d = ((x - cx) / (rx_top - 0.6)) ** 2 + ((y - cy_top) / (ry_top - 0.5)) ** 2
            if top_ellipse_d <= 1.0:
                nx = (x - cx) / rx_top
                ny = (y - cy_top) / ry_top
                # Velvet shading: bright upper-left lobe + soft grazing sheen
                light = -0.55 * nx - 0.50 * ny + 0.18 * (top_ellipse_d ** 1.5)
                score = 0.58 + light
                if score > 0.92:
                    col = PAL["pink"][4]
                elif score > 0.72:
                    col = PAL["pink"][3]
                elif score > 0.48:
                    col = PAL["pink"][2]
                elif score > 0.28:
                    col = PAL["pink"][1]
                else:
                    col = PAL["rooftile"][1]
            else:
                # Plump front/side rim of cushion
                if -0.65 < u < -0.20 and not seat_mask[y + 2][x]:
                    col = PAL["pink"][2]  # Velvet rim sheen on front-left bulge
                elif u < 0.05:
                    col = PAL["pink"][1]
                elif u < 0.55:
                    col = PAL["rooftile"][1]
                else:
                    col = PAL["pink"][0]
            put_px(seat_layer, x, y, col)

    # Central deep-tufted button & radiating cushion creases on top plane
    creases = [
        (13, 7), (14, 7), (17, 7), (18, 7),
        (13, 9), (14, 9), (17, 9), (18, 9),
    ]
    for tx, ty in creases:
        put_px(seat_layer, tx, ty, PAL["rooftile"][1])
    # Pillow puff highlights beside tuft dimple
    for tx, ty in ((14, 6), (15, 6), (12, 8), (13, 8)):
        put_px(seat_layer, tx, ty, PAL["pink"][3])
    put_px(seat_layer, 14, 8, PAL["pink"][0])
    put_px(seat_layer, 17, 8, PAL["pink"][0])
    put_px(seat_layer, 15, 9, PAL["pink"][0])
    put_px(seat_layer, 16, 9, PAL["pink"][0])
    # Gilded center tuft button
    put_px(seat_layer, 15, 8, PAL["yellow"][4])
    put_px(seat_layer, 16, 8, PAL["yellow"][2])

    composite_over(img, seat_layer)
    return img


def make_pleated_fan_layer(w, h, pivot_x, pivot_y, r_inner, r_outer, ang_min_deg, ang_max_deg, num_pleats):
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mask = [[False] * w for _ in range(h)]
    meta = {}

    a_min = math.radians(ang_min_deg)
    a_max = math.radians(ang_max_deg)
    a_span = a_max - a_min

    for y in range(h):
        for x in range(w):
            dx = x - pivot_x
            dy = pivot_y - y
            if dy < -1.0:
                continue
            r = math.hypot(dx, dy)
            if r < r_inner or r > r_outer + 0.5:
                continue
            ang = math.atan2(dx, max(0.001, dy))
            if ang < a_min or ang > a_max:
                continue

            t = (ang - a_min) / a_span
            p_pos = t * num_pleats
            p_idx = min(num_pleats - 1, int(math.floor(p_pos)))
            frac = p_pos - p_idx

            # Sawtooth accordion outer arc: peaks at frac=0.5, valleys at 0 and 1
            r_edge = r_outer - 2.1 * abs(2.0 * frac - 1.0)
            if r <= r_edge:
                mask[y][x] = True
                meta[(x, y)] = (r, r_edge, t, frac)

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            r, r_edge, t, frac = meta[(x, y)]
            if is_mask_boundary(mask, x, y, w, h):
                col = PAL["white"][0] if (t < 0.45 and r > r_outer - 4.0) else PAL["coolwhite"][0]
                put_px(layer, x, y, col)
                continue

            # Stiff accordion linen pleats: left facet catches light, right facet shaded
            height_boost = (r - r_inner) / max(1.0, r_outer - r_inner)
            if frac < 0.08 or frac > 0.93:
                # Sharp valley fold line
                col = PAL["coolwhite"][1]
            elif frac < 0.50:
                # Lit left-facing pleat blade
                if t < 0.60 and height_boost > 0.45:
                    col = PAL["white"][6]
                elif t < 0.80:
                    col = PAL["white"][5]
                else:
                    col = PAL["white"][4]
            else:
                # Shaded right-facing pleat blade
                if frac > 0.78 or t > 0.72:
                    col = PAL["coolwhite"][2]
                elif height_boost > 0.55 and t < 0.40:
                    col = PAL["white"][3]
                else:
                    col = PAL["coolwhite"][3]

            # Slight shadow near base inside box
            if r < r_inner + 3.0:
                if col in (PAL["white"][6], PAL["white"][5]):
                    col = PAL["white"][3]
                elif col in (PAL["white"][4], PAL["white"][3], PAL["coolwhite"][3]):
                    col = PAL["coolwhite"][2]

            put_px(layer, x, y, col)

    return layer, mask


def apply_overlap_shadow(target_img, occluder_mask):
    w, h = target_img.size
    px = target_img.load()
    darken_map = {
        PAL["white"][6]: PAL["coolwhite"][3],
        PAL["white"][5]: PAL["coolwhite"][2],
        PAL["white"][4]: PAL["coolwhite"][2],
        PAL["white"][3]: PAL["coolwhite"][1],
        PAL["coolwhite"][3]: PAL["coolwhite"][1],
        PAL["coolwhite"][2]: PAL["coolwhite"][1],
    }
    for y in range(h):
        for x in range(w):
            if occluder_mask[y][x] or px[x, y][3] == 0:
                continue
            near = False
            for ox, oy in ((x - 1, y), (x + 1, y), (x, y + 1), (x - 1, y + 1), (x + 1, y + 1)):
                if 0 <= ox < w and 0 <= oy < h and occluder_mask[oy][ox]:
                    near = True
                    break
            if near and px[x, y] in darken_map:
                px[x, y] = darken_map[px[x, y]]


def draw_banquet_fan_napkins():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Grounded contact shadow beneath the lacquer box
    for x in range(4, 29):
        put_px(img, x, 29, PAL["asphalt"][0] if 6 <= x <= 26 else PAL["asphalt"][1])
    for x in range(5, 28):
        put_px(img, x, 30, PAL["asphalt"][1])

    # 2. Blue lacquer box back rim, slanted 3/4 side rims, and dark interior cavity
    for x in range(5, 27):
        put_px(img, x, 17, PAL["navy"][0])
        put_px(img, x, 18, PAL["blue"][2] if x < 18 else PAL["blue"][1])

    # Dark lacquer interior cavity (y=19..24)
    for y in range(19, 25):
        x_left = max(3, 5 - (y - 17) // 2)
        x_right = min(28, 26 + (y - 17) // 2)
        for x in range(x_left, x_right + 1):
            put_px(img, x, y, PAL["navy"][0] if y < 21 else PAL["blue"][0])

    # 3/4 slanted left & right box side rims
    left_rim = [
        (5, 17, PAL["navy"][0]), (6, 17, PAL["blue"][3]),
        (4, 18, PAL["navy"][0]), (5, 18, PAL["blue"][4]), (6, 18, PAL["navy"][0]),
        (4, 19, PAL["navy"][0]), (5, 19, PAL["blue"][4]), (6, 19, PAL["navy"][0]),
        (3, 20, PAL["navy"][0]), (4, 20, PAL["blue"][5]), (5, 20, PAL["navy"][0]),
        (3, 21, PAL["navy"][0]), (4, 21, PAL["blue"][4]),
    ]
    for rx, ry, col in left_rim:
        put_px(img, rx, ry, col)

    right_rim = [
        (25, 17, PAL["blue"][2]), (26, 17, PAL["navy"][0]),
        (25, 18, PAL["navy"][0]), (26, 18, PAL["blue"][2]), (27, 18, PAL["navy"][0]),
        (25, 19, PAL["navy"][0]), (26, 19, PAL["blue"][2]), (27, 19, PAL["navy"][0]),
        (26, 20, PAL["navy"][0]), (27, 20, PAL["blue"][3]), (28, 20, PAL["navy"][0]),
        (27, 21, PAL["blue"][2]), (28, 21, PAL["navy"][0]),
    ]
    for rx, ry, col in right_rim:
        put_px(img, rx, ry, col)

    # 3. Three stiff white banquet linens folded into broad fans
    # Center-back tall broad fan
    center_fan, _ = make_pleated_fan_layer(
        w, h, pivot_x=15.5, pivot_y=21.0, r_inner=1.5, r_outer=18.0,
        ang_min_deg=-33.0, ang_max_deg=33.0, num_pleats=6
    )
    composite_over(img, center_fan)

    # Left-front broad fan angled left
    left_fan, left_mask = make_pleated_fan_layer(
        w, h, pivot_x=11.0, pivot_y=23.2, r_inner=1.5, r_outer=14.2,
        ang_min_deg=-42.0, ang_max_deg=13.0, num_pleats=5
    )
    # Right-front broad fan angled right
    right_fan, right_mask = make_pleated_fan_layer(
        w, h, pivot_x=20.0, pivot_y=23.2, r_inner=1.5, r_outer=14.2,
        ang_min_deg=-13.0, ang_max_deg=42.0, num_pleats=5
    )

    apply_overlap_shadow(img, left_mask)
    apply_overlap_shadow(img, right_mask)
    composite_over(img, left_fan)
    composite_over(img, right_fan)

    # 4. Low blue lacquer box front face with symmetric 3-scallop front lip
    # Symmetric 24px 3-arch scallop pattern across x=4..27 (amplitudes y=20..23)
    scallop_profile = [
        22, 21, 20, 20, 20, 21, 22,
        23,
        22, 21, 20, 20, 20, 20, 21, 22,
        23,
        22, 21, 20, 20, 20, 21, 22,
    ]

    # Outer vertical corners of box at x=3 and x=28
    for y in range(21, 29):
        put_px(img, 3, y, PAL["navy"][0])
        put_px(img, 28, y, PAL["navy"][0])

    for idx, x in enumerate(range(4, 28)):
        y_top = scallop_profile[idx]
        u = (x - 15.5) / 12.0

        # Crisp dark lacquer lip outline at y_top
        put_px(img, x, y_top, PAL["navy"][0])

        # Glossy lacquer lip crest highlight following the scallops at y_top + 1
        prev_y = scallop_profile[max(0, idx - 1)]
        next_y = scallop_profile[min(23, idx + 1)]
        if y_top == 20 and x < 23:
            lip_col = PAL["blue"][5] if next_y >= y_top and u < 0.25 else PAL["blue"][4]
        elif prev_y >= y_top and u < 0.45:
            lip_col = PAL["blue"][4]
        else:
            lip_col = PAL["blue"][3]
        put_px(img, x, y_top + 1, lip_col)

        # Front lacquer panel body (y_top + 2 .. 26)
        for y in range(y_top + 2, 27):
            # Diagonal glossy lacquer reflection band on left-center
            gloss = abs((x - 9) + (y - 23)) <= 1 and x <= 14
            if gloss:
                col = PAL["blue"][4]
            elif x == 4:
                col = PAL["blue"][3]
            elif u < -0.20:
                col = PAL["blue"][3]
            elif u < 0.42:
                col = PAL["blue"][2]
            else:
                col = PAL["blue"][1]
            put_px(img, x, y, col)

        # Recessed base groove (y=27) and bottom lacquer plinth/feet (y=28)
        put_px(img, x, 27, PAL["blue"][0] if x > 14 else PAL["blue"][1])
        if 4 <= x <= 7 or 24 <= x <= 27:
            # Small bracket lacquer feet at left & right corners
            put_px(img, x, 28, PAL["navy"][0])
        else:
            put_px(img, x, 28, PAL["navy"][0])

    # Subtle gold lacquer inlay dot on each of the 3 scallop medallions
    for mx in (7, 15, 16, 24):
        put_px(img, mx, 23, PAL["yellow"][3] if mx < 20 else PAL["yellow"][2])

    return img


def draw_coronation_mantle_train():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cx = 15.5

    # Precompute crimson mantle & semicircular floor train mask
    mantle_mask = [[False] * w for _ in range(h)]

    def mantle_in_bounds(x, y):
        if y < 11 or y > 45:
            return False
        dx = x - cx
        if y <= 27:
            if y <= 18:
                hw = 8.7 + (y - 11) * 0.16
            elif y <= 23:
                hw = 9.8 + (y - 18) * 0.24
            elif y == 24:
                hw = 11.4
            elif y == 25:
                hw = 12.5
            elif y == 26:
                hw = 13.2
            else:
                hw = 13.6
            return abs(dx) <= hw
        else:
            # Semicircular train spreading across the floor
            ang = math.atan2(dx, max(1.0, y - 22.0))
            ripple = 0.45 * math.cos(ang * 10.5)
            rx = 13.6 + ripple
            ry = 17.5 + ripple
            val = (dx / rx) ** 2 + ((y - 27.5) / ry) ** 2
            return val <= 1.0

    for y in range(h):
        for x in range(w):
            if mantle_in_bounds(x, y):
                mantle_mask[y][x] = True

    # 1. Soft opaque contact shadow under the semicircular floor train
    for y in range(27, 47):
        for x in range(2, 31):
            if mantle_mask[y][x]:
                continue
            if (y - 1 >= 0 and mantle_mask[y - 1][x]) or (
                x - 1 >= 0 and y - 1 >= 0 and mantle_mask[y - 1][x - 1]
            ):
                put_px(img, x, y, PAL["asphalt"][0])
            elif y - 2 >= 26 and mantle_mask[y - 2][x]:
                put_px(img, x, y, PAL["asphalt"][1])

    # 2. Low T-shaped wooden stand (polished walnut + gilded finials)
    # Top gilded finial knob (y=2..4, x=14..17)
    put_px(img, 15, 2, PAL["yellow"][0])
    put_px(img, 16, 2, PAL["yellow"][0])
    put_px(img, 14, 3, PAL["yellow"][0])
    put_px(img, 15, 3, PAL["yellow"][4])
    put_px(img, 16, 3, PAL["yellow"][3])
    put_px(img, 17, 3, PAL["yellow"][0])
    put_px(img, 14, 4, PAL["yellow"][0])
    put_px(img, 15, 4, PAL["yellow"][3])
    put_px(img, 16, 4, PAL["yellow"][2])
    put_px(img, 17, 4, PAL["yellow"][0])

    # Vertical wood post (x=14..17, y=5..15)
    for y in range(5, 16):
        put_px(img, 14, y, PAL["wood"][0])
        put_px(img, 15, y, PAL["wood"][5])
        put_px(img, 16, y, PAL["wood"][3])
        put_px(img, 17, y, PAL["wood"][0])

    # Horizontal T-crossbar (x=2..29, y=6..9) with 3/4 top plane & front face
    for x in range(4, 28):
        if x not in (15, 16):
            put_px(img, x, 6, PAL["wood"][0])
        put_px(img, x, 7, PAL["wood"][6] if x < 16 else PAL["wood"][5])
        put_px(img, x, 8, PAL["wood"][4] if x < 16 else PAL["wood"][3])
        if x not in (15, 16):
            put_px(img, x, 9, PAL["wood"][0])

    # Gilded end-caps on left (x=2..3) and right (x=28..29) tips of T-crossbar
    for x in (2, 29):
        for y in range(6, 10):
            put_px(img, x, y, PAL["yellow"][0])
    for y, c_idx in ((6, 0), (7, 4), (8, 3), (9, 0)):
        put_px(img, 3, y, PAL["yellow"][c_idx])
    for y, c_idx in ((6, 0), (7, 3), (8, 2), (9, 0)):
        put_px(img, 28, y, PAL["yellow"][c_idx])

    # 3. Crimson velvet mantle & semicircular floor train
    mantle_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Distance to edge for clean royal gold trim inset along hem
    dist_map = [[99.0] * w for _ in range(h)]
    outside_pts = [
        (x, y)
        for y in range(h)
        for x in range(w)
        if not mantle_mask[y][x]
    ]
    for y in range(11, 46):
        for x in range(w):
            if not mantle_mask[y][x]:
                continue
            min_d2 = 999.0
            for ox, oy in outside_pts:
                if abs(ox - x) <= 4 and abs(oy - y) <= 4:
                    d2 = (ox - x) ** 2 + (oy - y) ** 2
                    if d2 < min_d2:
                        min_d2 = d2
            dist_map[y][x] = math.sqrt(min_d2)

    # Cut a U-neck hollow at the top of the crimson layer so the T-stand junction shows cleanly
    for y in range(11, 13):
        for x in range(12, 20):
            mantle_mask[y][x] = False

    for y in range(11, 46):
        for x in range(w):
            if not mantle_mask[y][x]:
                continue
            dx = x - cx

            if is_mask_boundary(mantle_mask, x, y, w, h):
                col = PAL["red"][0] if (x < 12 and y < 34) else PAL["maple"][0]
                put_px(mantle_layer, x, y, col)
                continue

            ang = math.atan2(dx, max(4.0, y - 9.0))
            fold_wave = math.sin(ang * 10.5 - 0.3)

            # Royal gold brocade border inset 2px from edge around train & side edges
            d_edge = dist_map[y][x]
            if y >= 17 and 1.85 <= d_edge < 2.95:
                if fold_wave > 0.15 and x < 20:
                    col = PAL["yellow"][4] if x < 13 else PAL["yellow"][3]
                elif x < 22 and fold_wave > -0.45:
                    col = PAL["yellow"][2]
                else:
                    col = PAL["yellow"][1]
                put_px(mantle_layer, x, y, col)
                continue

            # 3/4 lighting: hanging fabric bends at y=24..25 onto horizontal floor plane
            global_light = -0.42 * (dx / 13.5) - 0.16 * ((y - 27.0) / 18.0)
            # Horizontal floor-plane boost (top plane catches overhead light)
            floor_plane_boost = 0.16 if y >= 27 else 0.0
            # Crease shadow where vertical drape meets the floor
            bend_shadow = -0.28 * math.exp(-(((y - 24.5) / 1.4) ** 2))
            # Cast shadow immediately under thick white collar
            collar_y_est = 18.2 - 3.0 * ((abs(dx) / 10.5) ** 2)
            collar_shadow = -0.38 if y <= collar_y_est + 1.4 else 0.0

            score = 0.50 + global_light + 0.28 * fold_wave + floor_plane_boost + bend_shadow + collar_shadow

            if score < 0.22:
                col = PAL["maple"][1]
            elif score < 0.40:
                col = PAL["maple"][2]
            elif score < 0.56:
                col = PAL["red"][2]
            elif score < 0.72:
                col = PAL["maple"][3]
            elif score < 0.88:
                col = PAL["red"][3]
            else:
                col = PAL["red"][4]

            put_px(mantle_layer, x, y, col)

    composite_over(img, mantle_layer)

    # 4. Thick white ermine collar across the top (wraps shoulders, exposes T-junction)
    collar_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    collar_mask = [[False] * w for _ in range(h)]
    collar_bounds = {}

    for x in range(5, 27):
        dx = abs(x - cx)
        # Bottom outer edge of thick white collar (fluffy fur scallops)
        y_bot = 18.2 - 3.1 * ((dx / 10.5) ** 2) + 0.40 * math.cos(dx * 1.7)
        # Top/inner neck edge: wraps over T-bar at shoulders, dips to y=11 at center T-junction
        if dx < 3.8:
            y_top = 11.2 - 5.2 * ((dx / 3.8) ** 2)
        elif dx <= 7.8:
            y_top = 6.0
        else:
            y_top = 6.0 + 3.6 * (((dx - 7.8) / 2.7) ** 1.4)

        yi_top = int(round(y_top))
        yi_bot = int(round(y_bot))
        collar_bounds[x] = (yi_top, yi_bot)
        for y in range(yi_top, yi_bot + 1):
            if 0 <= y < h:
                collar_mask[y][x] = True

    for y in range(5, 20):
        for x in range(5, 27):
            if not collar_mask[y][x]:
                continue
            yi_top, yi_bot = collar_bounds[x]
            u = (x - cx) / 10.5
            v = (y - yi_top) / max(1.0, float(yi_bot - yi_top))

            if is_mask_boundary(collar_mask, x, y, w, h):
                col = PAL["coolwhite"][0] if (v > 0.7 or u > 0.45) else PAL["white"][0]
                put_px(collar_layer, x, y, col)
                continue

            # Plush 3/4 top-plane roll + shaded lower fur edge
            if v < 0.46:
                if u < 0.25:
                    col = PAL["white"][6]
                elif u < 0.65:
                    col = PAL["white"][5]
                else:
                    col = PAL["white"][4]
            elif v < 0.74:
                if u < -0.10:
                    col = PAL["white"][5]
                elif u < 0.45:
                    col = PAL["white"][4]
                else:
                    col = PAL["white"][3]
            else:
                if u < 0.10:
                    col = PAL["white"][2]
                else:
                    col = PAL["white"][1]
            put_px(collar_layer, x, y, col)

    # Classic royal ermine fur tail flecks spaced cleanly across the white collar
    ermine_spots = [(8, 11), (11, 14), (14, 15), (18, 15), (21, 14), (23, 11)]
    for sx, sy in ermine_spots:
        if collar_mask[sy][sx] and not is_mask_boundary(collar_mask, sx, sy, w, h):
            put_px(collar_layer, sx, sy, PAL["ink"][1])
            if collar_mask[sy - 1][sx]:
                put_px(collar_layer, sx, sy - 1, PAL["white"][2])

    composite_over(img, collar_layer)
    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-royal-powder-stool", (32, 32), draw_royal_powder_stool()),
        ("fa-banquet-fan-napkins", (32, 32), draw_banquet_fan_napkins()),
        ("fa-coronation-mantle-train", (32, 48), draw_coronation_mantle_train()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()