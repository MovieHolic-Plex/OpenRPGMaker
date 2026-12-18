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


RGBA_PALETTE = {
    ramp: [hex_to_rgb(c) + (255,) for c in colors]
    for ramp, colors in PALETTE.items()
}
ALLOWED_RGB = {hex_to_rgb(c) for colors in PALETTE.values() for c in colors}


def C(ramp, idx):
    return RGBA_PALETTE[ramp][idx]


def set_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), color)


def get_px(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((int(x), int(y)))
    return (0, 0, 0, 0)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            set_px(img, x, y, color)


def draw_line(img, x0, y0, x1, y1, color):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        set_px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_ellipse(img, cx, cy, rx, ry, color):
    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                set_px(img, x, y, color)


def validate_image(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_berry_drupelet(img, cx, cy, rad, light_tier):
    """Draws a shaded 3D raspberry drupelet with self-colored dark berry outline."""
    outline = C("red", 0) if light_tier >= 1 else C("maple", 0)
    r_int = int(math.ceil(rad + 1))
    for dy in range(-r_int, r_int + 1):
        for dx in range(-r_int, r_int + 1):
            dist = math.hypot(dx, dy)
            if dist <= rad:
                if dist >= rad - 0.85:
                    col = outline
                else:
                    # Top-left lighting inside each drupelet
                    bias = (-dx * 0.65 - dy * 0.65) / max(1.0, rad)
                    if light_tier == 3:  # Bright front/top-left bulge
                        if bias > 0.35:
                            col = C("red", 5)
                        elif bias > -0.1:
                            col = C("red", 4)
                        elif bias > -0.45:
                            col = C("red", 3)
                        else:
                            col = C("red", 2)
                    elif light_tier == 2:  # Mid-lit berry
                        if bias > 0.42:
                            col = C("red", 5)
                        elif bias > 0.05:
                            col = C("red", 4)
                        elif bias > -0.35:
                            col = C("red", 3)
                        else:
                            col = C("red", 2)
                    elif light_tier == 1:  # Shaded side
                        if bias > 0.3:
                            col = C("red", 3)
                        elif bias > -0.2:
                            col = C("red", 2)
                        else:
                            col = C("red", 1)
                    else:  # Deep shadow side
                        if bias > 0.25:
                            col = C("red", 2)
                        else:
                            col = C("red", 1)
                set_px(img, round(cx + dx), round(cy + dy), col)


def make_berry_bunk_drawer():
    """fa-fairy-berry-bunk-drawer: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow on ground
    fill_ellipse(img, 15.5, 28.6, 11.8, 2.2, C("pavement", 0))
    fill_ellipse(img, 15.5, 28.6, 9.6, 1.5, C("ink", 0))

    # 2. Two gnarled wooden root feet (left & right, framing the pulled drawer)
    # Left root foot
    left_root_pts = [(10, 24), (6, 24), (4, 27), (3, 29), (6, 30), (9, 30), (10, 27)]
    draw.polygon(left_root_pts, fill=C("wood", 0))
    for x, y, col in [
        (7, 25, C("wood", 4)), (8, 25, C("wood", 3)), (9, 25, C("wood", 2)),
        (5, 26, C("wood", 5)), (6, 26, C("wood", 5)), (7, 26, C("wood", 4)), (8, 26, C("wood", 3)),
        (5, 27, C("wood", 6)), (6, 27, C("wood", 4)), (7, 27, C("wood", 3)), (8, 27, C("wood", 2)),
        (4, 28, C("wood", 5)), (5, 28, C("wood", 4)), (6, 28, C("wood", 2)), (8, 28, C("wood", 4)), (9, 28, C("wood", 2)),
        (5, 29, C("wood", 3)), (6, 29, C("wood", 2)), (8, 29, C("wood", 3)),
    ]:
        set_px(img, x, y, col)

    # Right root foot
    right_root_pts = [(21, 24), (25, 24), (27, 27), (28, 29), (25, 30), (22, 30), (21, 27)]
    draw.polygon(right_root_pts, fill=C("wood", 0))
    for x, y, col in [
        (22, 25, C("wood", 2)), (23, 25, C("wood", 3)), (24, 25, C("wood", 2)),
        (23, 26, C("wood", 3)), (24, 26, C("wood", 4)), (25, 26, C("wood", 3)), (26, 26, C("wood", 2)),
        (23, 27, C("wood", 2)), (24, 27, C("wood", 3)), (25, 27, C("wood", 3)), (26, 27, C("wood", 2)),
        (22, 28, C("wood", 2)), (23, 28, C("wood", 3)), (25, 28, C("wood", 2)), (26, 28, C("wood", 3)), (27, 28, C("wood", 2)),
        (23, 29, C("wood", 2)), (25, 29, C("wood", 1)), (26, 29, C("wood", 2)),
    ]:
        set_px(img, x, y, col)

    # 3. Plump raspberry cabinet body
    fill_ellipse(img, 15.5, 18.0, 11.4, 8.2, C("red", 0))
    fill_ellipse(img, 15.5, 18.0, 10.4, 7.2, C("red", 2))

    body_drupelets = [
        # Upper row under leaf overhang
        (6.5, 12.5, 2.3, 2), (10.0, 12.5, 2.3, 2), (13.8, 12.5, 2.3, 2),
        (17.6, 12.5, 2.3, 1), (21.2, 12.5, 2.3, 1), (24.5, 12.5, 2.3, 0),
        # Upper-mid row
        (5.5, 15.5, 2.4, 2), (8.8, 15.2, 2.3, 2), (22.5, 15.2, 2.3, 1), (25.6, 15.5, 2.4, 0),
        # Mid-side flanks framing drawer
        (5.2, 18.6, 2.4, 2), (26.0, 18.6, 2.4, 0),
        # Lower-side flanks
        (6.0, 21.8, 2.3, 2), (25.2, 21.8, 2.3, 0),
        (7.5, 24.3, 2.1, 1), (23.8, 24.3, 2.1, 0),
    ]
    for cx, cy, rad, tier in body_drupelets:
        draw_berry_drupelet(img, cx, cy, rad, tier)

    # 4. Cabinet drawer recess & pulled-forward open drawer box (3/4 view)
    fill_rect(img, 8, 14, 23, 18, C("maple", 0))
    fill_rect(img, 9, 14, 22, 15, C("wood", 0))

    # Wooden drawer side rails extending forward
    fill_rect(img, 7, 15, 9, 20, C("wood", 0))
    fill_rect(img, 8, 15, 9, 19, C("cedar", 4))
    set_px(img, 8, 15, C("cedar", 5))
    set_px(img, 8, 16, C("cedar", 5))

    fill_rect(img, 22, 15, 24, 20, C("wood", 0))
    fill_rect(img, 22, 15, 23, 19, C("cedar", 2))
    set_px(img, 22, 15, C("cedar", 3))
    set_px(img, 22, 16, C("cedar", 3))

    # Open drawer interior (warm cedar bottom + folded cream fairy linen)
    fill_rect(img, 10, 15, 21, 19, C("wood", 1))
    fill_rect(img, 10, 16, 21, 19, C("cedar", 1))
    # Folded cream cloth inside left of drawer
    fill_rect(img, 10, 16, 15, 18, C("cream", 3))
    fill_rect(img, 10, 16, 14, 17, C("cream", 5))
    set_px(img, 11, 16, C("cream", 6))
    # Small rolled item on right of drawer interior
    fill_rect(img, 17, 17, 20, 18, C("cedar", 3))
    set_px(img, 18, 17, C("cedar", 4))

    # 5. Bulging red drawer front pulled forward between the two root feet
    for x in range(7, 25):
        nx = (x - 15.5) / 9.0
        curve = int(round(1.9 * max(0.0, 1.0 - nx * nx)))
        y_top = 18 + (1 if abs(x - 15.5) < 5.5 else 0)
        y_bot = 25 + curve
        for y in range(y_top, y_bot + 1):
            if x in (7, 24) or y == y_bot or y == y_top:
                set_px(img, x, y, C("red", 0))
            else:
                set_px(img, x, y, C("red", 2))

    drawer_drupelets = [
        # Lower row of drawer bulge
        (9.2, 24.2, 2.2, 2), (12.5, 25.4, 2.3, 2), (15.8, 25.7, 2.3, 2),
        (19.0, 25.4, 2.2, 1), (22.0, 24.2, 2.2, 1),
        # Upper/front prominent bulging row
        (8.8, 21.2, 2.2, 2), (12.0, 21.8, 2.4, 3), (15.6, 22.0, 2.5, 3),
        (19.2, 21.8, 2.3, 2), (22.2, 21.2, 2.2, 1),
    ]
    for cx, cy, rad, tier in drawer_drupelets:
        draw_berry_drupelet(img, cx, cy, rad, tier)

    # Crisp upper lip of the bulging berry drawer front
    for x in range(8, 24):
        y_lip = 19 if 10 <= x <= 21 else 18
        set_px(img, x, y_lip - 1, C("red", 0))
        lip_col = C("red", 4) if x <= 14 else (C("red", 3) if x <= 19 else C("red", 2))
        set_px(img, x, y_lip, lip_col)
    set_px(img, 11, 19, C("pink", 5))
    set_px(img, 14, 20, C("pink", 5))

    # Golden seed/acorn drawer knob centered on the bulge
    fill_rect(img, 14, 22, 17, 25, C("yellow", 0))
    set_px(img, 15, 23, C("yellow", 5))
    set_px(img, 16, 23, C("yellow", 4))
    set_px(img, 15, 24, C("yellow", 3))
    set_px(img, 16, 24, C("yellow", 2))

    # 6. Flat green leaf tabletop (3/4 top plane: y=2..12, ~38% of sprite height)
    leaf_rows = {
        2: (12, 19),
        3: (8, 23),
        4: (5, 26),
        5: (4, 27),
        6: (3, 28),
        7: (2, 29),
        8: (4, 27),
        9: (5, 26),
        10: (9, 22),
        11: (13, 18),
    }

    # Cast 1px under-leaf shadow onto top of raspberry body
    for y, (x0, x1) in leaf_rows.items():
        if y >= 7:
            for x in range(x0 + 1, x1):
                cur = get_px(img, x, y + 3)
                if cur[3] == 255:
                    set_px(img, x, y + 3, C("maple", 0))

    # 2px thick vertical front edge of the flat leaf top
    for shift, left_c, right_c in [
        (2, C("foliage", 0), C("foliage", 0)),
        (1, C("foliage", 2), C("foliage", 1)),
    ]:
        for y, (x0, x1) in leaf_rows.items():
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1:
                    set_px(img, x, y + shift, C("foliage", 0))
                else:
                    set_px(img, x, y + shift, left_c if x <= 16 else right_c)

    # Flat green leaf tabletop surface
    top_mask = set()
    for y, (x0, x1) in leaf_rows.items():
        for x in range(x0, x1 + 1):
            top_mask.add((x, y))

    # Notch at top-center for stem attachment
    top_mask.discard((15, 2))
    top_mask.discard((16, 2))

    for (x, y) in top_mask:
        is_border = any(
            (x + dx, y + dy) not in top_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            set_px(img, x, y, C("foliage", 0))
        else:
            # Flat tabletop shading (top-left brighter, bottom-right slightly deeper)
            score = (15 - x) * 0.6 + (6 - y) * 0.9
            if score > 4.5:
                set_px(img, x, y, C("foliage", 5))
            elif score > -3.5:
                set_px(img, x, y, C("foliage", 4))
            else:
                set_px(img, x, y, C("foliage", 3))

    # Flat inlaid leaf midrib & branching lateral veins
    for y in range(3, 11):
        set_px(img, 15, y, C("foliage", 6) if y <= 7 else C("foliage", 5))
        set_px(img, 16, y, C("foliage", 3))

    vein_lines = [
        (14, 5, 8, 4, C("foliage", 6)),
        (14, 7, 5, 6, C("foliage", 6)),
        (14, 9, 8, 8, C("foliage", 5)),
        (17, 5, 23, 4, C("foliage", 5)),
        (17, 7, 26, 6, C("foliage", 5)),
        (17, 9, 23, 8, C("foliage", 4)),
    ]
    for vx0, vy0, vx1, vy1, vcol in vein_lines:
        draw_line(img, vx0, vy0, vx1, vy1, vcol)

    # Small curved woody stem nub at back-top of leaf
    for x, y, col in [
        (15, 1, C("wood", 0)), (16, 1, C("wood", 0)), (17, 1, C("wood", 0)),
        (14, 2, C("wood", 0)), (15, 2, C("wood", 5)), (16, 2, C("wood", 4)), (17, 2, C("wood", 0)),
        (15, 3, C("wood", 3)), (16, 3, C("wood", 2)),
    ]:
        set_px(img, x, y, col)

    return img


def render_daisy_petal(img, cx, cy, angle_deg, r_in, r_out, z_in, z_out, thickness, max_hw):
    """Renders one chunky 3D white wooden petal in 3/4 top-down projection."""
    rad = math.radians(angle_deg)
    ux, uy = math.cos(rad), math.sin(rad)
    vx, vy = -uy, ux
    y_scale = 0.62
    length = r_out - r_in

    top_pixels = {}
    side_pixels = {}

    # Sample densely in petal-local coordinates (u along length, v across width)
    steps_u = int(length * 6)
    steps_v = int(max_hw * 12)

    for iu in range(steps_u + 1):
        t = iu / steps_u
        u = r_in + t * length
        if t <= 0.55:
            hw = max_hw * (0.72 + 0.28 * (t / 0.55))
        else:
            nt = (t - 0.55) / 0.45
            hw = max_hw * math.sqrt(max(0.0, 1.0 - nt * nt))

        z_top = z_in + t * (z_out - z_in)
        for iv in range(-steps_v, steps_v + 1):
            v = (iv / steps_v) * max_hw
            if abs(v) > hw:
                continue
            wx = u * ux + v * vx
            wy = u * uy + v * vy
            px = int(round(cx + wx))
            py_top = int(round(cy + wy * y_scale - z_top))
            top_pixels[(px, py_top)] = (t, v / max(0.1, max_hw), wx, wy)

            # Extrude chunky wooden thickness downward
            z_steps = int(math.ceil(thickness * 3))
            for iz in range(1, z_steps + 1):
                z_cur = z_top - (iz / z_steps) * thickness
                py_side = int(round(cy + wy * y_scale - z_cur))
                if (px, py_side) not in side_pixels:
                    side_pixels[(px, py_side)] = (t, v / max(0.1, max_hw), wx, wy)

    # Remove side pixels covered by top plane
    for k in list(side_pixels.keys()):
        if k in top_pixels:
            del side_pixels[k]

    all_pixels = set(top_pixels.keys()) | set(side_pixels.keys())

    # Draw side/front thickness first
    for (px, py), (t, nv, wx, wy) in side_pixels.items():
        is_outer = any(
            (px + dx, py + dy) not in all_pixels
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer:
            set_px(img, px, py, C("white", 0))
        else:
            # Top-left lighting on chunky vertical wooden edge
            if wx < -3:
                col = C("white", 3)
            elif wx < 4:
                col = C("white", 2)
            else:
                col = C("white", 1)
            set_px(img, px, py, col)

    # Draw top wooden petal face
    for (px, py), (t, nv, wx, wy) in top_pixels.items():
        is_top_outer = any(
            (px + dx, py + dy) not in top_pixels
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_top_outer:
            # If bordering side thickness below, use crisp wood bevel instead of heavy dark gash
            if (px, py + 1) in side_pixels and (px, py - 1) in top_pixels:
                bevel = C("white", 4) if wx < 2 else C("white", 3)
                set_px(img, px, py, bevel)
            else:
                set_px(img, px, py, C("white", 0))
        else:
            # Subtle wood-plank grain seam along center/thirds + top-left lighting
            light = (-wx * 0.55 - wy * 0.55)
            is_grain = abs(nv) < 0.11 and 0.2 < t < 0.85
            if is_grain:
                col = C("white", 3) if light <= 2.0 else C("white", 4)
            else:
                if light > 4.0:
                    col = C("white", 6)
                elif light > -2.5:
                    col = C("white", 5)
                else:
                    col = C("white", 4)
            set_px(img, px, py, col)


def make_daisy_sandpit():
    """fa-fairy-daisy-sandpit: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cx, cy = 15.5, 14.8

    # 1. Opaque ground contact shadow under daisy basin and front tipped seat
    fill_ellipse(img, 15.5, 17.5, 14.2, 8.2, C("pavement", 0))
    fill_ellipse(img, 15.5, 17.5, 12.6, 7.0, C("ink", 0))
    fill_ellipse(img, 15.5, 27.6, 6.8, 2.5, C("pavement", 0))
    fill_ellipse(img, 15.5, 27.6, 5.4, 1.8, C("ink", 0))

    # 2. Back three chunky white wooden petals (12, 10, and 2 o'clock)
    render_daisy_petal(img, cx, cy, -90, 7.6, 15.0, 2.0, 3.0, 2.4, 4.6)
    render_daisy_petal(img, cx, cy, -150, 7.6, 15.4, 2.0, 3.0, 2.6, 4.5)
    render_daisy_petal(img, cx, cy, -30, 7.6, 15.4, 2.0, 3.0, 2.6, 4.5)

    # 3. Shallow wooden basin rim & yellow sand center
    fill_ellipse(img, 15.5, 15.0, 9.6, 6.1, C("wood", 0))
    fill_ellipse(img, 15.5, 14.6, 8.9, 5.5, C("cedar", 2))
    fill_ellipse(img, 15.5, 14.0, 8.7, 5.2, C("cedar", 4))

    # Inner recessed basin wall (visible at back y=9..11 showing shallow depth)
    for y in range(8, 21):
        for x in range(6, 26):
            nx = (x - 15.5) / 8.0
            ny = (y - 14.0) / 4.7
            if nx * nx + ny * ny <= 1.0:
                # Back inner wooden wall above sand surface
                ny_sand = (y - 15.3) / 4.7
                if nx * nx + ny_sand * ny_sand > 1.0:
                    wall_col = C("cedar", 1) if x < 14 else (C("cedar", 2) if x < 19 else C("cedar", 3))
                    set_px(img, x, y, wall_col)
                else:
                    # Yellow sand surface with soft sculpted ripples and mounds
                    d1 = math.hypot((x - 12.5) / 3.5, (y - 14.0) / 2.2)
                    d2 = math.hypot((x - 18.5) / 3.2, (y - 15.8) / 2.0)
                    if nx * nx + ((y - 15.0) / 4.5) ** 2 > 0.86 and y <= 13:
                        col = C("yellow", 2)
                    elif d1 < 0.55 or d2 < 0.45:
                        col = C("yellow", 5)
                    elif d1 < 1.05 or d2 < 0.95:
                        col = C("yellow", 4)
                    elif x > 20 or y < 12:
                        col = C("yellow", 2)
                    else:
                        col = C("yellow", 3)
                    set_px(img, x, y, col)

    # Extra crisp sand highlights & shadow crease along back wall
    for x in range(10, 22):
        for y in range(10, 13):
            if get_px(img, x, y) in (C("yellow", 3), C("yellow", 4)) and get_px(img, x, y - 1) in (
                C("cedar", 1), C("cedar", 2), C("cedar", 3)
            ):
                set_px(img, x, y, C("yellow", 2))
    set_px(img, 12, 14, C("cream", 6))
    set_px(img, 18, 15, C("yellow", 5))
    set_px(img, 15, 16, C("yellow", 2))
    set_px(img, 16, 16, C("yellow", 2))

    # 4. Exposed front wooden sand-basin sill (revealed because front petal is tipped out)
    for x in range(10, 22):
        set_px(img, x, 18, C("cedar", 4) if x <= 16 else C("cedar", 3))
        set_px(img, x, 19, C("cedar", 2) if x <= 16 else C("cedar", 1))
        set_px(img, x, 20, C("wood", 0))

    # 5. Front-left (8 o'clock) & Front-right (4 o'clock) chunky white wooden petals
    render_daisy_petal(img, cx, cy, 150, 7.6, 15.4, 1.9, 2.8, 3.2, 4.6)
    render_daisy_petal(img, cx, cy, 30, 7.6, 15.4, 1.9, 2.8, 3.2, 4.6)

    # 6. Front petal (6 o'clock) tipped outward and downward as a low seat
    render_daisy_petal(img, cx, cy, 90, 9.0, 19.3, 1.2, 0.5, 2.8, 5.1)

    # Two small wooden hinge brackets linking tipped seat petal to the sandpit sill
    for hx in (12, 19):
        set_px(img, hx, 19, C("wood", 0))
        set_px(img, hx, 20, C("wood", 4) if hx == 12 else C("wood", 3))
        set_px(img, hx + 1, 20, C("wood", 2))

    return img


def draw_leaf_envelope_pocket(img, x0, y0, x1, y1):
    """Draws an upright green leaf envelope pocket inside a birch cabinet slot."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                set_px(img, x, y, C("foliage", 0))
            else:
                base = C("foliage", 3) if x <= 15 else C("foliage", 2)
                set_px(img, x, y, base)

    # Envelope diagonal bottom/side fold creases
    h = y1 - y0
    for i in range(1, h - 1):
        lx = x0 + i
        rx = x1 - i
        fy = y1 - i
        if lx < 15:
            set_px(img, lx, fy, C("foliage", 1))
            set_px(img, lx + 1, fy, C("foliage", 4))
        if rx > 16:
            set_px(img, rx, fy, C("foliage", 1))
            set_px(img, rx - 1, fy, C("foliage", 3))
    # Horizontal bottom trapezoid fold bridge
    top_bridge = y1 - (h - 3)
    for x in range(x0 + (h - 2), x1 - (h - 2) + 1):
        set_px(img, x, top_bridge, C("foliage", 4) if x <= 15 else C("foliage", 3))


def draw_downward_leaf_flap(img, y_hinge, y_tip, x_left, x_right):
    """Draws an oversized triangular green leaf flap overlapping the front face."""
    height = y_tip - y_hinge
    flap_mask = set()
    for dy in range(0, height + 1):
        t = dy / max(1, height)
        # Organic slightly convex leaf-tip taper
        shrink = int(round((t ** 0.88) * ((x_right - x_left) / 2.0 - 0.5)))
        xl = x_left + shrink
        xr = x_right - shrink
        for x in range(xl, xr + 1):
            flap_mask.add((x, y_hinge + dy))

    # 1px cast shadow onto the envelope body & shelf below
    for (x, y) in flap_mask:
        if (x, y + 1) not in flap_mask:
            cur = get_px(img, x, y + 1)
            if cur[3] == 255:
                set_px(img, x, y + 1, C("foliage", 0) if y < y_tip else C("concrete", 0))

    # Fill & self-outline triangular leaf flap
    for (x, y) in sorted(flap_mask, key=lambda p: p[1]):
        if y == y_hinge:
            if x in (x_left, x_right):
                set_px(img, x, y, C("foliage", 0))
            else:
                # Top fold highlight ridge catching top-left light
                set_px(img, x, y, C("foliage", 5) if x <= 16 else C("foliage", 4))
            continue

        is_edge = any(
            (x + dx, y + dy) not in flap_mask
            for dx, dy in ((-1, 0), (1, 0), (0, 1))
        )
        if is_edge:
            set_px(img, x, y, C("foliage", 0))
        else:
            if x < 15:
                col = C("foliage", 5) if (y - y_hinge) <= 3 else C("foliage", 4)
            elif x == 15:
                col = C("foliage", 6)  # Central leaf midrib vein
            elif x == 16:
                col = C("foliage", 3)  # Midrib shadow groove
            else:
                col = C("foliage", 4) if (y - y_hinge) <= 2 else C("foliage", 3)
            set_px(img, x, y, col)

    # Diagonal herringbone leaf veins inside flap
    for offset in (2, 4):
        vy = y_hinge + offset
        for step in range(1, 5):
            if (15 - step, vy - step // 2) in flap_mask and (15 - step - 1, vy - step // 2) in flap_mask:
                set_px(img, 15 - step, vy - step // 2, C("foliage", 6))
            if (16 + step, vy - step // 2) in flap_mask and (16 + step + 1, vy - step // 2) in flap_mask:
                set_px(img, 16 + step, vy - step // 2, C("foliage", 5))


def draw_lifted_leaf_flap(img, y_hinge, y_tip, x_left, x_right):
    """Draws the top envelope's lifted triangular leaf flap pointing upward."""
    height = y_hinge - y_tip
    flap_mask = set()
    for dy in range(0, height + 1):
        t = dy / max(1, height)
        shrink = int(round((t ** 0.88) * ((x_right - x_left) / 2.0 - 0.5)))
        xl = x_left + shrink
        xr = x_right - shrink
        for x in range(xl, xr + 1):
            flap_mask.add((x, y_hinge - dy))

    # Subtle shadow cast to the right onto the birch cabinet top/rim
    for (x, y) in flap_mask:
        if (x + 1, y) not in flap_mask:
            cur = get_px(img, x + 1, y)
            if cur[3] == 255:
                set_px(img, x + 1, y, C("concrete", 2))

    for (x, y) in flap_mask:
        if y == y_hinge:
            set_px(img, x, y, C("foliage", 0) if x in (x_left, x_right) else C("green", 2))
            continue
        is_edge = any(
            (x + dx, y + dy) not in flap_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1))
        )
        if is_edge:
            set_px(img, x, y, C("foliage", 0))
        else:
            # Lifted underside of leaf uses slightly brighter mint/leaf green ramp
            if x < 15:
                col = C("green", 4)
            elif x == 15:
                col = C("green", 5)  # Underside midrib highlight
            elif x == 16:
                col = C("green", 2)  # Midrib groove
            else:
                col = C("green", 3)
            set_px(img, x, y, col)

    # Underside herringbone leaf veins
    for offset in (3, 6):
        vy = y_hinge - offset
        for step in range(1, 5):
            lx, ly = 15 - step, vy - step // 2
            rx, ry = 16 + step, vy - step // 2
            if (lx, ly) in flap_mask and (lx - 1, ly) in flap_mask:
                set_px(img, lx, ly, C("green", 5))
            if (rx, ry) in flap_mask and (rx + 1, ry) in flap_mask:
                set_px(img, rx, ry, C("green", 4))


def make_leaf_envelope_cabinet():
    """fa-fairy-leaf-envelope-cabinet: 32x48 px."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under narrow birch cabinet
    fill_rect(img, 5, 45, 26, 47, C("pavement", 0))
    fill_rect(img, 6, 45, 25, 46, C("ink", 0))
    set_px(img, 4, 46, C("pavement", 0))
    set_px(img, 27, 46, C("pavement", 0))

    # 2. Stubby birch feet at bottom left & right
    fill_rect(img, 5, 44, 9, 46, C("concrete", 0))
    fill_rect(img, 6, 44, 8, 45, C("concrete", 5))
    set_px(img, 8, 45, C("concrete", 4))

    fill_rect(img, 22, 44, 26, 46, C("concrete", 0))
    fill_rect(img, 23, 44, 25, 45, C("concrete", 3))
    set_px(img, 25, 45, C("concrete", 2))

    # 3. Birch cabinet 3/4 top plane (y=3..14 -> 12px deep top plane on 44px cabinet = 27%)
    top_rows = {
        3: (6, 25),
        4: (5, 26),
        5: (4, 27),
        6: (4, 27),
        7: (4, 27),
        8: (4, 27),
        9: (4, 27),
        10: (4, 27),
        11: (4, 27),
        12: (4, 27),
    }
    for y, (x0, x1) in top_rows.items():
        for x in range(x0, x1 + 1):
            if y == 3 or x in (x0, x1):
                set_px(img, x, y, C("concrete", 0))
            else:
                if x + y < 20:
                    col = C("concrete", 6)
                elif x < 22:
                    col = C("concrete", 5)
                else:
                    col = C("concrete", 4)
                set_px(img, x, y, col)

    # Specular birch top-left highlight & natural dark horizontal birch bark lenticels
    for x in range(6, 16):
        set_px(img, x, 4, C("white", 5))
    for y in range(5, 11):
        set_px(img, 5, y, C("white", 5))

    top_lenticels = [
        (7, 6, 3), (20, 5, 3), (11, 8, 2), (22, 9, 3), (6, 10, 3), (18, 11, 2)
    ]
    for lx, ly, lw in top_lenticels:
        for dx in range(lw):
            set_px(img, lx + dx, ly, C("concrete", 1) if dx > 0 else C("concrete", 0))
        set_px(img, lx, ly + 1, C("concrete", 4))

    # Front thickness bevel of birch top board (y=13..14)
    for x in range(4, 28):
        if x in (4, 27):
            set_px(img, x, 13, C("concrete", 0))
            set_px(img, x, 14, C("concrete", 0))
        else:
            set_px(img, x, 13, C("white", 5) if x < 14 else C("concrete", 5))
            set_px(img, x, 14, C("concrete", 4) if x < 16 else C("concrete", 3))

    # 4. Narrow birch cabinet front body, side bark pillars, & warm inner wood cubbies (y=15..44)
    fill_rect(img, 4, 15, 27, 44, C("concrete", 0))
    # Inner dark cedar cubby backings
    fill_rect(img, 7, 16, 24, 42, C("cedar", 0))

    # Left birch bark pillar (x=5..6, lit from top-left) & Right birch bark pillar (x=25..26, shaded)
    for y in range(15, 44):
        set_px(img, 5, y, C("concrete", 6))
        set_px(img, 6, y, C("concrete", 5))
        set_px(img, 25, y, C("concrete", 4))
        set_px(img, 26, y, C("concrete", 3))

    # Characteristic horizontal birch bark lenticel ticks on side pillars
    for ly in (17, 22, 27, 33, 38, 42):
        set_px(img, 5, ly, C("concrete", 0))
        set_px(img, 6, ly, C("concrete", 1))
    for ly in (16, 20, 26, 31, 37, 41):
        set_px(img, 25, ly, C("concrete", 1))
        set_px(img, 26, ly, C("concrete", 0))

    # Horizontal wooden shelves between stacked envelopes & bottom birch rail
    for sy in (24, 34):
        for x in range(7, 25):
            set_px(img, x, sy, C("cedar", 4) if x <= 16 else C("cedar", 3))
            set_px(img, x, sy + 1, C("cedar", 0))
    for x in range(5, 27):
        set_px(img, x, 43, C("concrete", 5) if x <= 16 else C("concrete", 3))
        set_px(img, x, 44, C("concrete", 0))

    # 5. Three oversized green leaf envelopes stacked upright (bottom to top so flaps layer cleanly)
    # Bottom envelope (Slot 3: y=35..42) + front overlapping triangular flap (y=35..43)
    draw_leaf_envelope_pocket(img, 7, 35, 24, 42)
    draw_downward_leaf_flap(img, 35, 43, 6, 25)

    # Middle envelope (Slot 2: y=25..33) + front overlapping triangular flap (y=25..33)
    draw_leaf_envelope_pocket(img, 7, 25, 24, 33)
    draw_downward_leaf_flap(img, 25, 34, 6, 25)

    # Top envelope (Slot 1: y=15..23) + open pocket letter peek + lifted upward triangular flap
    draw_leaf_envelope_pocket(img, 7, 15, 24, 23)
    # Dark open mouth & cream fairy parchment letter peeking out inside top envelope
    fill_rect(img, 8, 15, 23, 17, C("foliage", 1))
    fill_rect(img, 9, 15, 21, 17, C("cream", 5))
    fill_rect(img, 9, 15, 16, 16, C("cream", 6))
    set_px(img, 11, 16, C("cream", 2))
    set_px(img, 12, 16, C("cream", 2))
    set_px(img, 13, 16, C("cream", 2))
    set_px(img, 17, 16, C("cream", 2))
    set_px(img, 18, 16, C("cream", 2))

    # Diagonal inner pocket rim overlapping bottom of letter inside top envelope
    for i in range(0, 8):
        y_rim = 16 + (i // 3)
        set_px(img, 8 + i, y_rim, C("foliage", 0))
        set_px(img, 23 - i, y_rim, C("foliage", 0))
        for y_fill in range(y_rim + 1, 19):
            set_px(img, 8 + i, y_fill, C("foliage", 3))
            set_px(img, 23 - i, y_fill, C("foliage", 2))

    # Lifted top triangular flap rising above slot 1 across front edge of birch top plane
    draw_lifted_leaf_flap(img, 15, 5, 6, 25)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-berry-bunk-drawer", 32, 32, make_berry_bunk_drawer()),
        ("fa-fairy-daisy-sandpit", 32, 32, make_daisy_sandpit()),
        ("fa-fairy-leaf-envelope-cabinet", 32, 48, make_leaf_envelope_cabinet()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_image(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()