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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def c(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(col) for ramp in PALETTE.values() for col in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def apply_mask_with_outline(img, mask_colors, outline_color):
    coords = set(mask_colors.keys())
    for (x, y), fill_col in mask_colors.items():
        is_border = (
            (x - 1, y) not in coords
            or (x + 1, y) not in coords
            or (x, y - 1) not in coords
            or (x, y + 1) not in coords
        )
        put_px(img, x, y, outline_color if is_border else fill_col)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_cone_pitchers():
    """32x32: Three trumpet-shaped terracotta vases in holes in a low wooden block."""
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque contact shadow under wooden block
    draw.rectangle([3, 29, 28, 30], fill=c("asphalt", 0))
    put_px(img, 2, 29, c("asphalt", 1))
    put_px(img, 29, 29, c("asphalt", 1))
    put_px(img, 3, 30, c("asphalt", 1))
    put_px(img, 28, 30, c("asphalt", 1))

    # Low wooden block: 3/4 top plane (y=18..23) + plain front board (y=24..29)
    wood_mask = {}
    for y in range(18, 30):
        x_min = 3 if y == 18 else 2
        x_max = 28 if y == 18 else 29
        for x in range(x_min, x_max + 1):
            if y <= 22:
                # Top surface plane shaded top-left to bottom-right
                if x < 10:
                    col = c("wood", 5)
                elif x < 21:
                    col = c("wood", 4)
                else:
                    col = c("wood", 3)
                if y == 19 and x > 8:
                    col = c("wood", 3)
            elif y == 23:
                # Crisp front arris highlight separating top plane from plain front board
                col = c("wood", 6) if x < 23 else c("wood", 5)
            else:
                # Plain front board (y=24..28 interior)
                if y == 24:
                    col = c("wood", 4) if x < 20 else c("wood", 3)
                elif y == 28:
                    col = c("wood", 2) if x < 18 else c("wood", 1)
                else:
                    if x < 9:
                        col = c("wood", 4)
                    elif x < 22:
                        col = c("wood", 3)
                    else:
                        col = c("wood", 2)
                # Subtle plain horizontal wood grain streaks
                if y == 26 and 6 <= x <= 12:
                    col = c("wood", 4)
                elif y == 27 and 17 <= x <= 24:
                    col = c("wood", 2)
            wood_mask[(x, y)] = col

    apply_mask_with_outline(img, wood_mask, c("wood", 0))

    # Three socket holes bored into the wooden top plane
    holes = [
        (7.0, 21.0, 3.2, 1.35),
        (15.5, 20.5, 3.3, 1.35),
        (24.0, 21.0, 3.2, 1.35),
    ]
    for hcx, hcy, hrx, hry in holes:
        for y in range(19, 23):
            for x in range(3, 29):
                dx = (x - hcx) / hrx
                dy = (y - hcy) / hry
                d2 = dx * dx + dy * dy
                if d2 <= 1.05:
                    if dy > 0.35 and dx > -0.2:
                        # Catch-light on lower-right cut lip of wooden hole
                        put_px(img, x, y, c("wood", 5) if dx < 0.5 else c("wood", 4))
                    elif d2 > 0.65:
                        put_px(img, x, y, c("wood", 1))
                    else:
                        put_px(img, x, y, c("wood", 0))

    def render_trumpet_vase(cx, y_mouth, rx_mouth, ry_mouth, y_base, r_base):
        vase_mask = {}
        y_top = int(math.floor(y_mouth - ry_mouth - 1))
        y_bot = int(math.ceil(y_base + 1))

        # Exterior trumpet flare + outer mouth ellipse
        for y in range(y_top, y_bot + 1):
            for x in range(0, 32):
                in_shape = False
                dx_m = (x - cx) / rx_mouth
                dy_m = (y - y_mouth) / ry_mouth
                d2_mouth = dx_m * dx_m + dy_m * dy_m
                if d2_mouth <= 1.0:
                    in_shape = True

                hw = r_base
                t = 0.0
                if y_mouth <= y <= y_base:
                    t = (y_base - y) / max(0.01, (y_base - y_mouth))
                    hw = r_base + (rx_mouth - r_base) * (t ** 2.25)
                    if abs(x - cx) <= hw:
                        in_shape = True
                elif y_base < y <= y_base + 0.65:
                    # Rounded base sitting inside the socket hole
                    if abs(x - cx) <= r_base * 0.8:
                        in_shape = True

                if not in_shape:
                    continue

                eff_hw = rx_mouth if y < y_mouth else max(1.0, hw)
                nx = (x - cx) / eff_hw

                # Terracotta directional shading (top-left light)
                if nx < -0.35:
                    col = c("aka", 6) if t > 0.52 else c("aka", 5)
                elif nx < 0.08:
                    col = c("aka", 5) if t > 0.4 else c("aka", 4)
                elif nx < 0.45:
                    col = c("aka", 4) if t > 0.6 else c("aka", 3)
                elif nx < 0.75:
                    col = c("aka", 2)
                else:
                    col = c("aka", 1)

                # Subtle pottery turning ring around mid-neck
                if abs(y - (y_mouth + (y_base - y_mouth) * 0.48)) < 0.55 and nx < 0.4:
                    col = c("aka", 6) if nx < -0.1 else c("aka", 5)

                vase_mask[(x, y)] = col

        apply_mask_with_outline(img, vase_mask, c("aka", 0))

        # Wide flaring 3/4 trumpet mouth rim and hollow terracotta interior
        in_rx = rx_mouth - 1.35
        in_ry = ry_mouth - 0.85
        for y in range(y_top, int(math.ceil(y_mouth + ry_mouth + 1)) + 1):
            for x in range(0, 32):
                if (x, y) not in vase_mask:
                    continue
                dx_o = (x - cx) / rx_mouth
                dy_o = (y - y_mouth) / ry_mouth
                d2_o = dx_o * dx_o + dy_o * dy_o
                if d2_o > 0.96:
                    continue

                dx_i = (x - cx) / max(0.8, in_rx)
                dy_i = (y - (y_mouth + 0.15)) / max(0.6, in_ry)
                d2_i = dx_i * dx_i + dy_i * dy_i

                if d2_i <= 1.0:
                    # Hollow interior: cast shadow on top-left inner wall, warm bounce on bottom-right wall, dark deep throat center
                    throat_d2 = ((x - cx) / max(0.6, in_rx * 0.42)) ** 2 + (
                        (y - (y_mouth + 0.35)) / max(0.45, in_ry * 0.45)
                    ) ** 2
                    if throat_d2 <= 1.0:
                        put_px(img, x, y, c("aka", 0))
                    elif dx_i + dy_i < -0.25:
                        put_px(img, x, y, c("aka", 1))
                    elif dx_i + dy_i < 0.25:
                        put_px(img, x, y, c("aka", 2))
                    elif dx_i + dy_i < 0.8:
                        put_px(img, x, y, c("aka", 4))
                    else:
                        put_px(img, x, y, c("aka", 5))
                else:
                    # Flaring terracotta lip highlight
                    coords = set(vase_mask.keys())
                    is_outer = (
                        (x - 1, y) not in coords
                        or (x + 1, y) not in coords
                        or (x, y - 1) not in coords
                        or (x, y + 1) not in coords
                    )
                    if not is_outer:
                        if dx_o < -0.15 and dy_o < 0.35:
                            put_px(img, x, y, c("aka", 7))
                        elif dx_o < 0.35:
                            put_px(img, x, y, c("aka", 6))
                        else:
                            put_px(img, x, y, c("aka", 4))

    # Draw back-to-front at three clearly different heights
    # 1. Center tall trumpet vase (mouth top at y=1)
    render_trumpet_vase(cx=15.5, y_mouth=3.5, rx_mouth=5.6, ry_mouth=2.35, y_base=20.6, r_base=1.7)
    # 2. Left medium trumpet vase (mouth top at y=6)
    render_trumpet_vase(cx=7.0, y_mouth=8.2, rx_mouth=5.2, ry_mouth=2.25, y_base=21.1, r_base=1.65)
    # 3. Right short trumpet vase (mouth top at y=10)
    render_trumpet_vase(cx=24.0, y_mouth=12.0, rx_mouth=5.0, ry_mouth=2.15, y_base=21.1, r_base=1.65)

    return img


def draw_pretzel_chair():
    """32x48: Solid red display wheel upright in a forked oak foot, 3 large golden pretzels hooked on rim."""
    random.seed(202)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Contact shadow beneath forked oak foot
    draw.rectangle([5, 45, 26, 46], fill=c("asphalt", 0))
    for sx in (4, 27):
        put_px(img, sx, 45, c("asphalt", 1))
    for sx in range(12, 20):
        put_px(img, sx, 44, c("asphalt", 0))
        put_px(img, sx, 46, c("asphalt", 1))

    # 1. Oak foot base block (3/4 top plane y=36..40 + carved trestle front face y=41..45)
    base_mask = {}
    for y in range(36, 46):
        x0 = 6 if y == 36 else 5
        x1 = 25 if y == 36 else 26
        for x in range(x0, x1 + 1):
            # Carved arch relief under center of front foot
            if y >= 44 and 13 <= x <= 18:
                continue
            if y == 43 and 14 <= x <= 17:
                continue

            if y <= 39:
                # 3/4 top plane of oak foot
                if 10 <= x <= 21 and y >= 37:
                    col = c("wood", 2)  # Cast shadow under fork saddle & wheel
                elif x < 11:
                    col = c("wood", 6)
                elif x < 20:
                    col = c("wood", 5)
                else:
                    col = c("wood", 4)
            elif y == 40:
                # Front bevel arris of oak base
                col = c("cedar", 5) if x < 18 else c("wood", 5)
            else:
                # Front oak face
                if y == 41:
                    col = c("wood", 5) if x < 15 else c("wood", 4)
                elif y == 44:
                    col = c("wood", 2)
                else:
                    col = c("wood", 4) if x < 13 else (c("wood", 3) if x < 21 else c("wood", 2))
                if y == 42 and x in (8, 9, 19, 20):
                    col = c("wood", 3)
            base_mask[(x, y)] = col

    # Central oak fork stem rising from base (behind wheel)
    for y in range(32, 39):
        for x in range(9, 23):
            if (x, y) not in base_mask:
                base_mask[(x, y)] = c("wood", 4) if x < 15 else c("wood", 2)

    apply_mask_with_outline(img, base_mask, c("wood", 0))
    # Restore crisp front arris highlight inside base silhouette
    for x in range(6, 25):
        if x < 10 or x > 21:
            put_px(img, x, 40, c("cedar", 5) if x < 16 else c("wood", 5))

    # 2. Solid red display wheel (3/4 top cylindrical rim thickness + solid front face)
    wheel_cx = 15.5
    back_cy = 19.0
    front_cy = 22.8
    rx = 8.8
    ry_back = 8.6
    ry_front = 9.1

    wheel_mask = {}
    for y in range(9, 34):
        for x in range(5, 27):
            dx = (x - wheel_cx) / rx
            dy_f = (y - front_cy) / ry_front
            d2_f = dx * dx + dy_f * dy_f

            dy_b = (y - back_cy) / ry_back
            d2_b = dx * dx + dy_b * dy_b

            in_front = d2_f <= 1.0
            in_cyl = (back_cy <= y <= front_cy) and (abs(dx) <= 1.0)
            in_back = d2_b <= 1.0

            if not (in_front or in_cyl or in_back):
                continue

            if not in_front:
                # Visible 3/4 top cylindrical rim plane of the solid red wheel
                if dx < -0.25:
                    col = c("red", 5)
                elif dx < 0.35:
                    col = c("red", 4)
                elif dx < 0.75:
                    col = c("red", 3)
                else:
                    col = c("red", 2)
            else:
                # Solid red front disc face with turned ring groove and central hub boss
                r_f = math.sqrt(d2_f)
                light = -0.65 * dx - 0.55 * dy_f
                if r_f > 0.87 and dy_f < -0.15:
                    # Front-top rim bevel highlight separating top plane from front face
                    col = c("red", 5) if dx < 0.1 else c("red", 4)
                elif 0.62 <= r_f <= 0.71:
                    # Decorative turned concentric groove on solid wooden wheel
                    col = c("red", 1) if (dx + dy_f < 0.0) else c("red", 4)
                elif r_f <= 0.25:
                    # Solid central wooden boss
                    col = c("red", 4) if (dx + dy_f < -0.05) else (c("red", 2) if (dx + dy_f < 0.18) else c("red", 1))
                else:
                    if light > 0.28:
                        col = c("red", 4)
                    elif light > -0.12:
                        col = c("red", 3)
                    elif light > -0.48:
                        col = c("red", 2)
                    else:
                        col = c("red", 1)
            wheel_mask[(x, y)] = col

    apply_mask_with_outline(img, wheel_mask, c("red", 0))

    # 3. Upright forked oak prongs & U-cradle gripping the lower wheel
    fork_mask = {}
    # Left fork prong (x=4..8, y=25..36) with 3/4 top plane at y=25..27
    for y in range(25, 37):
        for x in range(4, 9):
            if y == 25 and x in (4, 8):
                continue
            if y <= 27:
                col = c("cedar", 5) if x <= 6 else c("wood", 5)
            elif y == 28:
                col = c("wood", 6)
            else:
                col = c("wood", 5) if x <= 5 else (c("wood", 4) if x == 6 else c("wood", 3))
            fork_mask[(x, y)] = col

    # Right fork prong (x=23..27, y=25..36) with 3/4 top plane at y=25..27
    for y in range(25, 37):
        for x in range(23, 28):
            if y == 25 and x in (23, 27):
                continue
            if y <= 27:
                col = c("wood", 5) if x <= 25 else c("wood", 4)
            elif y == 28:
                col = c("wood", 5)
            else:
                col = c("wood", 4) if x == 24 else (c("wood", 3) if x == 25 else c("wood", 2))
            fork_mask[(x, y)] = col

    # Curved U-fork crotch lip cradling the bottom edge of the upright red wheel
    for x in range(7, 25):
        dx_c = abs(x - 15.5)
        y_top_crotch = int(round(33.2 - 0.06 * (dx_c ** 2)))
        y_bot_crotch = 38 if dx_c < 6.5 else 37
        for y in range(y_top_crotch, y_bot_crotch + 1):
            if y == y_top_crotch + 1:
                col = c("wood", 5) if x < 16 else c("wood", 4)
            elif x < 12:
                col = c("wood", 4)
            elif x < 19:
                col = c("wood", 3)
            else:
                col = c("wood", 2)
            fork_mask[(x, y)] = col

    apply_mask_with_outline(img, fork_mask, c("wood", 0))
    # Preserve prong top-plane front arris highlights & wooden clamp pins
    for px in (5, 6, 7):
        put_px(img, px, 27, c("cedar", 5))
    for px in (24, 25, 26):
        put_px(img, px, 27, c("wood", 5))
    put_px(img, 6, 30, c("wood", 6))
    put_px(img, 6, 31, c("wood", 1))
    put_px(img, 25, 30, c("wood", 5))
    put_px(img, 25, 31, c("wood", 1))

    # Small steel display hook pins on the wheel rim inside each pretzel hook loop
    hook_pins = [(15, 9), (8, 18), (22, 18)]
    for hx, hy in hook_pins:
        put_px(img, hx, hy, c("steel", 5))
        put_px(img, hx + 1, hy, c("steel", 2))
        put_px(img, hx, hy + 1, c("steel", 1))

    # 4. Three large golden salted pretzels hooked around the rim and projecting beyond the edge
    pretzel_palette = {
        "o": c("yellow", 0),  # Dark crust outline
        "d": c("orange", 2),  # Toasted rich amber crust shade
        "m": c("yellow", 2),  # Warm golden-brown midtone
        "g": c("yellow", 3),  # Bright golden baked dough
        "h": c("yellow", 4),  # Sunlit golden top-left highlight
        "s": c("cream", 6),   # Coarse white pretzel salt crystal
    }

    top_pretzel = [
        "..ooo...ooo..",
        ".ohsgo.ohgso.",
        "ohgoogohoogdo",
        "oso..oho..omo",
        "ogo..ogo..odo",
        "omgoohsgoomdo",
        ".odghooomgdo.",
        "..ogmo.ohso..",
        "..oho...omo..",
        "..oogooogdo..",
        "...odmgmdo...",
        "....ooooo....",
    ]

    left_pretzel = [
        "..oooo......",
        ".ohsgoo.....",
        "ohgoohgoo...",
        "ogo..ogsgo..",
        "oso..omdgdo.",
        ".ogoohgoomo.",
        "..ohgmo..odo",
        ".ohoogdoogo.",
        "oho..ogsmdo.",
        "ogo..omdgo..",
        "omdoogmdo...",
        ".odmsdoo....",
        "..oooo......",
    ]

    right_pretzel = [
        "......oooo..",
        ".....oohsgo.",
        "...oohgoogmo",
        "..ohsgo..omo",
        ".ohgmdo..odo",
        ".ogoohgoomo.",
        "oho..ogmdo..",
        ".ogoohgoogo.",
        ".ohgmo..omdo",
        "..ogmdo..odo",
        "...ogmdooddo",
        "....oodmsdo.",
        "......oooo..",
    ]

    def stamp_pretzel(grid, x0, y0):
        # Subtle 1px contact shadow cast onto the red wheel face underneath
        for ry_i, row in enumerate(grid):
            for rx_i, ch in enumerate(row):
                if ch != ".":
                    sx, sy = x0 + rx_i + 1, y0 + ry_i + 1
                    if (sx, sy) in wheel_mask and (sx, sy) not in fork_mask:
                        cur = img.getpixel((sx, sy))
                        if cur != c("red", 0):
                            put_px(img, sx, sy, c("red", 1))
        # Stamp crisp golden pretzel pixels
        for ry_i, row in enumerate(grid):
            for rx_i, ch in enumerate(row):
                if ch != ".":
                    put_px(img, x0 + rx_i, y0 + ry_i, pretzel_palette[ch])

    stamp_pretzel(top_pretzel, 9, 1)
    stamp_pretzel(left_pretzel, 1, 12)
    stamp_pretzel(right_pretzel, 19, 12)

    return img


def draw_bowler_nest():
    """32x16: Three round felt hats nest at a tilt on ground; 1 plum crown above ocher, rust, dark blue brims."""
    random.seed(303)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Ground contact shadow beneath the tilted stack of hats
    for x in range(4, 28):
        put_px(img, x, 14, c("asphalt", 0))
    for x in range(5, 26):
        put_px(img, x, 15, c("asphalt", 0) if 7 <= x <= 23 else c("asphalt", 1))
    put_px(img, 3, 14, c("asphalt", 1))
    put_px(img, 28, 14, c("asphalt", 1))

    # Material color ramps (index 0 = outline, 1..4 = dark to rolled-lip highlight)
    navy_ramp = [c("navy", 0), c("navy", 1), c("navy", 2), c("navy", 3), c("navy", 4)]
    rust_ramp = [c("orange", 0), c("orange", 1), c("orange", 2), c("orange", 3), c("aka", 6)]
    ocher_ramp = [c("yellow", 0), c("yellow", 1), c("yellow", 2), c("yellow", 3), c("yellow", 4)]

    def render_tilted_brim(cx, cy, rx, ry, tilt_slope, ramp, roll_depth=1.35):
        brim_mask = {}
        for y in range(0, 16):
            for x in range(0, 32):
                y_tilt = cy + tilt_slope * (x - cx)
                dx = (x - cx) / rx
                dy_top = (y - y_tilt) / ry
                d2_top = dx * dx + dy_top * dy_top

                dy_bot = (y - (y_tilt + roll_depth)) / ry
                d2_bot = dx * dx + dy_bot * dy_bot

                in_mid = (abs(dx) <= 1.0) and (y_tilt <= y <= y_tilt + roll_depth)
                if not (d2_top <= 1.0 or d2_bot <= 1.0 or in_mid):
                    continue

                # Rolled bowler brim shading: bright upturned outer lip, concave shaded inner saucer trough
                r_top = math.sqrt(d2_top)
                if dy_top >= 0.32:
                    # Front upturned curled brim face
                    if dy_bot < 0.25:
                        col = ramp[4] if dx < 0.2 else ramp[3]
                    elif dy_bot < 0.68:
                        col = ramp[3] if dx < -0.1 else (ramp[2] if dx < 0.45 else ramp[1])
                    else:
                        col = ramp[2] if dx < 0.0 else ramp[1]
                else:
                    # 3/4 upper concave saucer wing wrapping left/right
                    if r_top > 0.72:
                        col = ramp[4] if dx < 0.0 else ramp[3]
                    elif r_top > 0.48:
                        col = ramp[3] if dx < -0.15 else ramp[2]
                    else:
                        col = ramp[1]

                brim_mask[(x, y)] = col

        # Cast 1px nesting shadow onto lower brim directly underneath
        for (bx, by) in brim_mask:
            if 0 <= by + 1 < 15:
                under = img.getpixel((bx, by + 1))
                if under[3] == 255 and under not in (c("asphalt", 0), c("asphalt", 1)):
                    if under in navy_ramp[2:]:
                        put_px(img, bx, by + 1, navy_ramp[1])
                    elif under in rust_ramp[2:]:
                        put_px(img, bx, by + 1, rust_ramp[1])

        apply_mask_with_outline(img, brim_mask, ramp[0])

    # 1. Bottom brim: Dark Blue (offset left/wide, tilted down-left on the ground)
    render_tilted_brim(cx=13.8, cy=10.3, rx=11.8, ry=2.45, tilt_slope=-0.11, ramp=navy_ramp, roll_depth=1.4)

    # 2. Middle brim: Rust (offset right, tilted down-right)
    render_tilted_brim(cx=18.2, cy=8.5, rx=11.0, ry=2.35, tilt_slope=0.13, ramp=rust_ramp, roll_depth=1.3)

    # 3. Top brim: Ocher (offset left-center, tilted down-left under the plum crown)
    render_tilted_brim(cx=14.4, cy=6.0, rx=10.4, ry=2.25, tilt_slope=-0.12, ramp=ocher_ramp, roll_depth=1.25)

    # 4. Single round plum bowler crown nestled inside the top ocher brim
    crown_cx = 14.4
    crown_rx = 5.9
    crown_mask = {}
    for y in range(1, 9):
        for x in range(7, 22):
            dx = (x - crown_cx) / crown_rx
            if abs(dx) > 1.0:
                continue
            # Base curves along tilted ocher hat opening; top forms smooth round bowler dome
            y_base = 5.8 - 0.11 * (x - crown_cx) + 1.15 * math.sqrt(max(0.0, 1.0 - dx * dx))
            y_top = 4.5 - 0.08 * (x - crown_cx) - 3.45 * math.sqrt(max(0.0, 1.0 - dx * dx))
            if y < y_top or y > y_base:
                continue

            h_frac = (y - y_top) / max(1.0, (y_base - y_top))
            # Subtle dark plum ribbon band right above crown base
            if y_base - y <= 1.75:
                col = c("pink", 1) if dx < -0.3 else c("pink", 0)
            else:
                # 3/4 top-left lit velvety plum felt dome
                light = -0.58 * dx - 0.65 * (h_frac - 0.42)
                if light > 0.32:
                    col = c("pink", 3)
                elif light > 0.04:
                    col = c("pink", 2)
                elif light > -0.24:
                    col = c("pink", 1)
                else:
                    col = c("rooftile", 1)

            crown_mask[(x, y)] = col

    apply_mask_with_outline(img, crown_mask, c("rooftile", 0))

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-cone-pitchers", 32, 32, draw_cone_pitchers),
        ("fa-market-pretzel-chair", 32, 48, draw_pretzel_chair),
        ("fa-market-bowler-nest", 32, 16, draw_bowler_nest),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()