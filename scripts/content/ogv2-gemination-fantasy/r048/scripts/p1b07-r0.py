import math
import os
import pathlib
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
    name: [hex_to_rgb(h) + (255,) for h in shades]
    for name, shades in PALETTE.items()
}
ALLOWED_RGBS = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def col(ramp, idx):
    return RAMP_RGBA[ramp][idx]


def put(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def draw_ellipse_filled(img, cx, cy, rx, ry, color_fn):
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                c = color_fn(x, y, nx, ny, d2)
                if c is not None:
                    put(img, x, y, c)


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid image mode: {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Invalid image size: {img.size}, expected {expected_size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def build_birch_quilt_basket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow beneath the birch basket
    draw_ellipse_filled(
        img, 15.5, 28.4, 10.6, 2.0,
        lambda x, y, nx, ny, d2: col("asphalt", 0) if d2 < 0.45 else col("asphalt", 1)
    )

    # Basket geometry profiles across x = 1..30
    def y_back_rim(x):
        dx = abs(x - 15.5)
        if dx >= 14.0:
            return 8
        t = dx / 13.5
        return int(round(7.6 + 0.8 * (t ** 2)))

    def y_front_rim(x):
        dx = abs(x - 15.5)
        if dx >= 14.0:
            return 8
        t = dx / 13.5
        return int(round(21.4 - 12.4 * (t ** 1.85)))

    def y_bottom(x):
        dx = abs(x - 15.5)
        if dx >= 14.0:
            return 8
        return int(round(28.0 - 19.6 * ((dx / 14.5) ** 2.25)))

    # 2. Basket back rim & warm inner birch-bark cavity visible at the two pointed ends
    for x in range(1, 31):
        yb = y_back_rim(x)
        ybot = y_bottom(x)
        for y in range(yb, ybot + 1):
            if y == yb:
                c = col("cedar", 1) if x > 15 else col("cedar", 2)
            elif y == yb + 1:
                c = col("cedar", 5) if x > 18 else col("cedar", 4)
            else:
                # Inner bark wall: right inner prow faces top-left light, left inner prow is shaded
                if x < 11:
                    c = col("cedar", 2) if y > yb + 4 else col("cedar", 3)
                elif x > 20:
                    c = col("cedar", 4) if y < yb + 5 else col("cedar", 3)
                else:
                    c = col("cedar", 2)
            put(img, x, y, c)

    # 3. Rolled green quilt nestled between the two pointed ends
    # Side bolsters of the rolled quilt tucked into the pointed basket ends
    draw.polygon([(6, 11), (10, 6), (21, 6), (25, 11), (24, 19), (7, 19)], fill=col("green", 2))

    for x in range(6, 26):
        dx = abs(x - 15.5)
        y_top = int(round(4.0 + 5.2 * ((dx / 10.0) ** 2.1)))
        y_end = min(20, y_bottom(x) - 2)
        for y in range(y_top, y_end + 1):
            if y == y_top:
                put(img, x, y, col("green", 0))
                continue
            if x == 6 or x == 25:
                put(img, x, y, col("green", 0))
                continue
            # 3/4 top plane & side bolsters of the green quilt with top-left lighting
            light = (15.5 - x) * 0.08 + (10.0 - y) * 0.14
            # Quilted diamond seam lines across the curved top plane
            is_seam = ((x + y * 2) % 5 == 0) or ((x - y * 2) % 6 == 0 and y < 11)
            if light > 0.65:
                shade = 4 if is_seam else 5
            elif light > 0.15:
                shade = 3 if is_seam else 4
            elif light > -0.35:
                shade = 2 if is_seam else 3
            else:
                shade = 1 if is_seam else 2
            put(img, x, y, col("green", shade))

    # Extra bright top-left puffy quilt highlights on the top plane
    for px, py in [(11, 5), (12, 5), (13, 5), (10, 6), (14, 6), (15, 5), (9, 7), (12, 7)]:
        put(img, px, py, col("green", 5))

    # 4. Front face of the rolled quilt showing a large continuous spiral of pale lining (14x12)
    spiral_map = [
        "....GGGGGG....",
        "..GGLLLLLLGG..",
        ".GLLGGGGGGLLG.",
        ".GLGGLLLLGGLG.",
        "GLLGLLGGLLGLLG",
        "GLLGLGLLGLGLLG",
        "GLLGLGGLLLGLLG",
        ".GLGLLGGGGLLG.",
        ".GLLGLLLLLLGG.",
        ".GGLGGGGGGGGG.",
        "..GGLLLLLLGG..",
        "....GGGGGG....",
    ]
    sx0, sy0 = 9, 10
    for dy, row in enumerate(spiral_map):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            px, py = sx0 + dx, sy0 + dy
            # Check if boundary pixel of the front roll cross-section
            is_edge = False
            for ndx, ndy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = dx + ndx, dy + ndy
                if ny < 0 or ny >= len(spiral_map) or nx < 0 or nx >= len(row) or spiral_map[ny][nx] == ".":
                    is_edge = True
                    break

            light = (6.5 - dx) * 0.09 + (5.5 - dy) * 0.10
            if ch == "G":
                if is_edge and (dy >= 9 or dx >= 11 or dy == 0):
                    c = col("green", 0)
                elif is_edge:
                    c = col("green", 1)
                else:
                    if light > 0.45:
                        c = col("green", 4)
                    elif light > -0.05:
                        c = col("green", 3)
                    elif light > -0.55:
                        c = col("green", 2)
                    else:
                        c = col("green", 1)
            else:  # 'L' - large pale cream lining spiral
                if light > 0.35:
                    c = col("cream", 6)
                elif light > -0.10:
                    c = col("cream", 5)
                elif light > -0.55:
                    c = col("cream", 4)
                else:
                    c = col("cream", 3)
            put(img, px, py, c)

    # Subtle inner spiral center accent
    put(img, sx0 + 6, sy0 + 5, col("cream", 6))
    put(img, sx0 + 7, sy0 + 6, col("cream", 4))

    # 5. Front birch-bark cradle wall, pointed prows, laced cedar rim, and dark bark lenticels
    for x in range(1, 31):
        yf = y_front_rim(x)
        ybot = y_bottom(x)
        if yf > ybot:
            continue
        for y in range(yf, ybot + 1):
            # Sharp pointed tips at left (x=1..2) and right (x=29..30)
            if x in (1, 30):
                put(img, x, y, col("stone", 1) if x == 1 else col("stone", 0))
                continue
            if y == ybot:
                put(img, x, y, col("stone", 0) if x >= 10 else col("stone", 1))
                continue
            if (x == 2 or x == 29) and y == ybot - 1:
                put(img, x, y, col("stone", 1) if x == 2 else col("stone", 0))
                continue

            # Laced wooden rim along the front scoop and rising prows
            if y == yf:
                if x % 3 == 0:
                    put(img, x, y, col("cedar", 2))
                else:
                    put(img, x, y, col("cedar", 6) if x < 17 else col("cedar", 4))
                continue
            if y == yf + 1 and y < ybot:
                put(img, x, y, col("cedar", 1) if x > 18 else col("cedar", 2))
                continue

            # White birch-bark exterior shaded from top-left to bottom-right
            light = (15.5 - x) * 0.06 + (24.0 - y) * 0.09
            if light > 0.65:
                c = col("white", 6)
            elif light > 0.25:
                c = col("white", 5)
            elif light > -0.15:
                c = col("white", 4)
            elif light > -0.50:
                c = col("stone", 5)
            else:
                c = col("white", 2)
            put(img, x, y, c)

    # Authentic horizontal birch-bark lenticel dashes & subtle edge highlights
    lenticels = [
        (4, 14, 2), (6, 18, 3), (9, 22, 2), (11, 25, 3),
        (15, 24, 3), (14, 27, 2), (19, 26, 3), (21, 23, 2),
        (24, 19, 2), (26, 15, 2),
    ]
    for lx, ly, lw in lenticels:
        for i in range(lw):
            px = lx + i
            if y_front_rim(px) + 1 < ly < y_bottom(px):
                put(img, px, ly, col("stone", 1) if i == 0 else col("stone", 2))
                if ly - 1 > y_front_rim(px) + 1 and px < 20:
                    put(img, px, ly - 1, col("white", 6))

    return img


def build_lily_cup_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Opaque contact shadow pads beneath the three flared sepal feet
    for sx, sy, rx, ry in [(6.5, 26.2, 3.2, 1.2), (24.5, 26.2, 3.2, 1.2), (15.5, 28.8, 3.8, 1.4)]:
        draw_ellipse_filled(
            img, sx, sy, rx, ry,
            lambda x, y, nx, ny, d2: col("asphalt", 0) if d2 < 0.45 else col("asphalt", 1)
        )

    # 2. Three flaring green lily-sepal legs
    # Left and Right sweeping sepal legs via thick quadratic Bezier blades
    def draw_side_sepal(is_left):
        p0 = (12.2, 16.8) if is_left else (18.8, 16.8)
        p1 = (9.0, 26.2) if is_left else (22.0, 26.2)
        p2 = (3.6, 23.8) if is_left else (27.4, 23.8)

        samples = []
        steps = 60
        for i in range(steps + 1):
            t = i / steps
            mt = 1.0 - t
            bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            if t < 0.55:
                rad = 1.85 + 0.45 * math.sin(t / 0.55 * math.pi)
            else:
                rad = 1.85 * (1.0 - ((t - 0.55) / 0.45) ** 1.15) + 0.35
            samples.append((bx, by, rad, t))

        leg_pixels = {}
        for y in range(16, 28):
            for x in range(2, 30):
                best_d = 999.0
                best_s = None
                for bx, by, rad, t in samples:
                    d = math.hypot(x - bx, y - by)
                    if d <= rad and (d / rad) < best_d:
                        best_d = d / rad
                        best_s = (bx, by, rad, t, y - by, x - bx)
                if best_s is not None:
                    leg_pixels[(x, y)] = best_s

        # Add crisp outward-curled sepal point at the tip
        tip_pt = (3, 23) if is_left else (28, 23)
        leg_pixels[tip_pt] = (tip_pt[0], tip_pt[1], 0.8, 1.0, 0.0, 0.0)

        for (x, y), (bx, by, rad, t, dy_off, dx_off) in leg_pixels.items():
            is_outline = False
            for nx, ny in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]:
                if (nx, ny) not in leg_pixels:
                    is_outline = True
                    break
            if (x, y) == tip_pt:
                put(img, x, y, col("foliage", 0))
                continue
            if is_outline:
                if dy_off < -0.3 and is_left:
                    put(img, x, y, col("foliage", 1))
                else:
                    put(img, x, y, col("foliage", 0))
            else:
                # Top-left lighting across curved green sepal blade
                if is_left:
                    if dy_off < -0.25:
                        c = col("foliage", 6) if t > 0.35 else col("foliage", 5)
                    elif dy_off < 0.35:
                        c = col("foliage", 4)
                    else:
                        c = col("foliage", 2)
                else:
                    if dy_off < -0.25:
                        c = col("foliage", 5) if t > 0.45 else col("foliage", 4)
                    elif dy_off < 0.35:
                        c = col("foliage", 3)
                    else:
                        c = col("foliage", 1)
                put(img, x, y, c)

    draw_side_sepal(True)
    draw_side_sepal(False)

    # Front-center flaring sepal leg (x centered at 15.5, y = 17..28)
    front_widths = {
        17: 2.6, 18: 2.3, 19: 2.1, 20: 2.2, 21: 2.5,
        22: 2.7, 23: 2.8, 24: 2.7, 25: 2.4, 26: 1.9,
        27: 1.3, 28: 0.6,
    }
    front_pixels = set()
    for y, hw in front_widths.items():
        for x in range(12, 20):
            if abs(x - 15.5) <= hw:
                front_pixels.add((x, y))

    for x, y in front_pixels:
        is_edge = any((x + dx, y + dy) not in front_pixels for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge and y >= 18:
            put(img, x, y, col("foliage", 0))
        else:
            if y <= 19:
                c = col("foliage", 2) if x >= 16 else col("foliage", 3)
            elif abs(x - 15.5) < 0.6:
                # Central lily sepal midrib vein
                c = col("foliage", 3) if y < 25 else col("foliage", 5)
            elif x < 15.5:
                c = col("foliage", 6) if y >= 24 else col("foliage", 5)
            else:
                c = col("foliage", 4) if y >= 25 else col("foliage", 2)
            put(img, x, y, c)

    # 3. Tapered ivory lily-cup receptacle under the seat (y = 14..18)
    cup_widths = {14: 6.2, 15: 5.2, 16: 4.3, 17: 3.4}
    for y, hw in cup_widths.items():
        for x in range(9, 23):
            dx = x - 15.5
            if abs(dx) <= hw:
                if abs(dx) >= hw - 0.85:
                    put(img, x, y, col("cream", 0))
                elif dx < -1.8:
                    put(img, x, y, col("cream", 5))
                elif dx < 0.5:
                    put(img, x, y, col("cream", 4))
                elif dx < 2.5:
                    put(img, x, y, col("cream", 3))
                else:
                    put(img, x, y, col("cream", 2))

    # Upward-pointing green calyx teeth clasping the ivory cup at y = 16..18
    for cx_tooth in (12, 15, 16, 19):
        put(img, cx_tooth, 17, col("foliage", 3) if cx_tooth <= 15 else col("foliage", 2))
        put(img, cx_tooth, 18, col("foliage", 4) if cx_tooth <= 15 else col("foliage", 3))
    put(img, 15, 16, col("foliage", 0))
    put(img, 16, 16, col("foliage", 0))

    # 4. Broad flat 6-petal ivory seat in 3/4 top-down view
    cx, cy = 15.5, 8.5
    rx, ry = 12.4, 5.1

    def in_petal_disc(px, py):
        nx = (px - cx) / rx
        ny = (py - cy) / ry
        r = math.hypot(nx, ny)
        if r == 0:
            return True, 0.0, 0.0
        ang = math.atan2(ny, nx)
        lobe = abs(math.cos(3.0 * ang)) ** 0.75
        r_lim = 0.69 + 0.31 * lobe
        return (r <= r_lim), r / r_lim, ang

    top_set = set()
    for y in range(2, 16):
        for x in range(2, 30):
            inside, _, _ = in_petal_disc(x, y)
            if inside:
                top_set.add((x, y))

    # Extrude 2px thick sculpted ivory petal front rim below the flat seat
    rim_set = set()
    for x, y in top_set:
        for drop in (1, 2):
            if (x, y + drop) not in top_set:
                rim_set.add((x, y + drop))

    for x, y in sorted(rim_set):
        is_bot = (x, y + 1) not in rim_set and (x, y + 1) not in top_set
        is_side = (x - 1, y) not in rim_set and (x - 1, y) not in top_set or (
            (x + 1, y) not in rim_set and (x + 1, y) not in top_set
        )
        if is_bot or is_side:
            put(img, x, y, col("cream", 0))
        else:
            if x < 10:
                put(img, x, y, col("cream", 4))
            elif x < 16:
                put(img, x, y, col("cream", 3))
            elif x < 22:
                put(img, x, y, col("cream", 2))
            else:
                put(img, x, y, col("cream", 1))

    # Flat broad ivory top plane with petal creases and carved center ring
    for x, y in top_set:
        is_edge = any((x + dx, y + dy) not in top_set for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        _, nr, ang = in_petal_disc(x, y)
        if is_edge:
            if y <= 9 and x <= 18:
                put(img, x, y, col("cream", 1))
            elif y >= 11:
                # Crisp front highlight bevel above the 2px rim
                put(img, x, y, col("cream", 4) if x < 17 else col("cream", 3))
            else:
                put(img, x, y, col("cream", 0))
            continue

        # Radial petal division creases aligned with the 6 notches (30, 90, 150, 210, 270, 330 deg)
        deg = (math.degrees(ang) + 360.0) % 360.0
        notch_dist = min(abs(((deg - 30.0 + 30.0) % 60.0) - 30.0), 30.0)
        is_crease = (0.36 < nr < 0.88) and (notch_dist < 4.5)

        # Central carved ivory ring on the flat stool seat
        cdist = math.hypot((x - cx) / 3.0, (y - cy) / 1.4)
        if 0.72 <= cdist <= 1.12:
            put(img, x, y, col("cream", 4) if x > 15 else col("white", 6))
            continue

        if is_crease:
            put(img, x, y, col("cream", 4) if x < 16 else col("cream", 3))
        else:
            light = (15.5 - x) * 0.05 + (8.5 - y) * 0.10
            if light > 0.35:
                put(img, x, y, col("white", 6))
            elif light > -0.15:
                put(img, x, y, col("cream", 6))
            elif light > -0.60:
                put(img, x, y, col("cream", 5))
            else:
                put(img, x, y, col("cream", 4))

    return img


def build_crescent_brush_stand():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow beneath the low oval maple base
    draw_ellipse_filled(
        img, 15.5, 28.7, 10.8, 2.0,
        lambda x, y, nx, ny, d2: col("asphalt", 0) if d2 < 0.5 else col("asphalt", 1)
    )

    # 2. Low oval maple base in 3/4 top-down perspective (y = 22..29, x = 5..26)
    base_cx, base_cy = 15.5, 24.6
    base_rx, base_ry = 10.5, 2.5

    top_oval = set()
    for y in range(21, 29):
        for x in range(4, 28):
            nx = (x - base_cx) / base_rx
            ny = (y - base_cy) / base_ry
            if nx * nx + ny * ny <= 1.0:
                top_oval.add((x, y))

    # Low front wood thickness (2px vertical extrusion)
    rim_oval = set()
    for x, y in top_oval:
        for drop in (1, 2):
            if (x, y + drop) not in top_oval:
                rim_oval.add((x, y + drop))

    for x, y in sorted(rim_oval):
        is_bot = (x, y + 1) not in rim_oval and (x, y + 1) not in top_oval
        is_side = ((x - 1, y) not in rim_oval and (x - 1, y) not in top_oval) or (
            (x + 1, y) not in rim_oval and (x + 1, y) not in top_oval
        )
        if is_bot or is_side:
            put(img, x, y, col("floorwood", 0))
        else:
            if x < 11:
                put(img, x, y, col("floorwood", 3))
            elif x < 19:
                put(img, x, y, col("floorwood", 2))
            else:
                put(img, x, y, col("floorwood", 1))

    for x, y in top_oval:
        is_edge = any((x + dx, y + dy) not in top_oval for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge:
            if y <= 24 and x <= 16:
                put(img, x, y, col("floorwood", 1))
            elif y >= 26:
                put(img, x, y, col("floorwood", 4) if x < 17 else col("floorwood", 3))
            else:
                put(img, x, y, col("floorwood", 0))
            continue

        # Cast shadow on the oval maple top under the silver crescent mount
        if 12 <= x <= 20 and 24 <= y <= 26:
            put(img, x, y, col("floorwood", 2) if x < 16 else col("floorwood", 1))
        elif (y == 24 and x in (8, 9, 21, 22)) or (y == 25 and x in (10, 11)):
            # Warm reddish-maple grain accent
            put(img, x, y, col("maple", 5))
        else:
            if x < 13 and y <= 24:
                put(img, x, y, col("floorwood", 5))
            elif x < 19:
                put(img, x, y, col("floorwood", 4))
            else:
                put(img, x, y, col("floorwood", 3))

    # 3. Silver pedestal collar fixing the crescent to the center of the maple base
    mount_rows = [
        (22, 14, 17),
        (23, 13, 18),
        (24, 12, 19),
        (25, 13, 18),
    ]
    for my, mx0, mx1 in mount_rows:
        for mx in range(mx0, mx1 + 1):
            if mx == mx0 or mx == mx1 or (my == 25):
                put(img, mx, my, col("steel", 0))
            elif mx == mx0 + 1:
                put(img, mx, my, col("coolwhite", 5))
            elif mx <= 15:
                put(img, mx, my, col("steel", 5))
            elif mx == 16:
                put(img, mx, my, col("steel", 4))
            else:
                put(img, mx, my, col("steel", 2))

    # 4. Gleaming silver crescent with raised left and right horn tips (y = 13..22)
    crescent_set = set()
    for y in range(13, 24):
        for x in range(4, 28):
            nx_out = (x - 15.5) / 11.2
            ny_out = (y - 14.2) / 8.2
            in_outer = (nx_out * nx_out + ny_out * ny_out) <= 1.0

            nx_in = (x - 15.5) / 7.9
            ny_in = (y - 12.1) / 7.0
            in_inner = (nx_in * nx_in + ny_in * ny_in) <= 1.0

            if in_outer and not in_inner:
                crescent_set.add((x, y))

    for x, y in crescent_set:
        up_open = (x, y - 1) not in crescent_set
        down_open = (x, y + 1) not in crescent_set
        left_open = (x - 1, y) not in crescent_set
        right_open = (x + 1, y) not in crescent_set

        if down_open or (right_open and x > 18) or (left_open and x < 6 and y > 16):
            put(img, x, y, col("steel", 0))
        elif up_open:
            # 3/4 top bevel along the inner bowl of the silver crescent
            put(img, x, y, col("steel", 1) if y < 16 else col("coolwhite", 5))
        elif (x, y - 2) not in crescent_set and y >= 18:
            put(img, x, y, col("coolwhite", 5) if x < 18 else col("steel", 6))
        else:
            if x < 11:
                put(img, x, y, col("steel", 6) if y < 17 else col("steel", 5))
            elif x < 17:
                put(img, x, y, col("steel", 5) if y < 21 else col("steel", 4))
            elif x < 22:
                put(img, x, y, col("steel", 4) if y < 20 else col("steel", 3))
            else:
                put(img, x, y, col("steel", 3) if y < 17 else col("steel", 2))

    # 5. Two broad rose-colored dance slippers sitting toe-up on the raised crescent tips
    # 9x13 template in 3/4 view: plump broad toe cap on top, dark hollow foot opening
    # with pale kidskin insole and bright X dance ribbons across the instep, rounded heel cup below.
    slipper_template = [
        "..11000..",
        ".1555440.",
        "155444330",
        "154443320",
        "044353220",
        "041000120",
        "045101420",
        "041554120",
        "0341K1420",
        "031KKK120",
        ".0422120.",
        ".0343210.",
        "..00000..",
    ]

    def stamp_slipper(x0, y0, is_right):
        for dy, row in enumerate(slipper_template):
            for dx, code in enumerate(row):
                if code == ".":
                    continue
                px, py = x0 + dx, y0 + dy
                if code == "K":
                    c = col("kinari", 3) if dx <= 4 else col("kinari", 2)
                else:
                    idx = int(code)
                    # Slightly shade the right slipper subtly cooler/deeper on its far right edge
                    if is_right and idx >= 4 and dx >= 5:
                        idx -= 1
                    c = col("pink", idx)
                put(img, px, py, c)

    stamp_slipper(3, 2, False)
    stamp_slipper(20, 2, True)

    # Gleaming silver horn-tip cradle curls clasping the outer base of each slipper heel
    put(img, 4, 14, col("steel", 1))
    put(img, 5, 14, col("coolwhite", 5))
    put(img, 6, 15, col("coolwhite", 5))

    put(img, 27, 14, col("steel", 0))
    put(img, 26, 14, col("steel", 6))
    put(img, 25, 15, col("steel", 5))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = {
        "fa-elven-birch-quilt-basket": build_birch_quilt_basket(),
        "fa-elven-lily-cup-stool": build_lily_cup_stool(),
        "fa-elven-crescent-clothes-brush-stand": build_crescent_brush_stand(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()