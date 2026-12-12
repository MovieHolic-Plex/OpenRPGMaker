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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def rgba(ramp: str, idx: int, alpha: int = 255) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, alpha)


ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def draw_star_4pt(img: Image.Image, cx: int, cy: int, bright: bool = True) -> None:
    center_col = rgba("coolwhite", 5) if bright else rgba("coolwhite", 4)
    h_arm_col = rgba("coolwhite", 3) if bright else rgba("steel", 5)
    v_arm_col = rgba("steel", 5) if bright else rgba("steel", 4)
    put_px(img, cx, cy, center_col)
    put_px(img, cx - 1, cy, h_arm_col)
    put_px(img, cx + 1, cy, h_arm_col)
    put_px(img, cx, cy - 1, v_arm_col)
    put_px(img, cx, cy + 1, v_arm_col)


def draw_brass_knob(img: Image.Image, kx: int, ky: int) -> None:
    # Small round 2x2 brass knob lit from top-left + subtle cast shadow pixel below
    put_px(img, kx, ky, rgba("yellow", 5))
    put_px(img, kx + 1, ky, rgba("yellow", 4))
    put_px(img, kx, ky + 1, rgba("yellow", 3))
    put_px(img, kx + 1, ky + 1, rgba("yellow", 1))
    put_px(img, kx + 1, ky + 2, rgba("navy", 2))


def draw_moon_slice_cabinet() -> Image.Image:
    random.seed(42)
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Outer right silhouette of the 3/4 top-down half-moon body (y = 2..40)
    x_outer = {
        2: 9,
        3: 12,
        4: 15,
        5: 17,
        6: 19,
        7: 20,
        8: 21,
        9: 22,
        10: 23,
        11: 23,
        12: 24,
        13: 24,
        14: 25,
        15: 25,
        16: 25,
        17: 26,
        18: 26,
        19: 26,
        20: 27,
        21: 27,
        22: 27,
        23: 27,
        24: 28,
        25: 28,
        26: 28,
        27: 28,
        28: 27,
        29: 27,
        30: 26,
        31: 26,
        32: 25,
        33: 24,
        34: 23,
        35: 22,
        36: 21,
        37: 19,
        38: 17,
        39: 15,
        40: 13,
    }

    # Front face outer boundary (sweeping silver curve front edge, y = 14..40)
    x_front = {
        14: 9,
        15: 13,
        16: 16,
        17: 18,
        18: 20,
        19: 21,
        20: 22,
        21: 23,
        22: 24,
        23: 25,
        24: 26,
        25: 27,
        26: 28,
        27: 28,
        28: 27,
        29: 27,
        30: 26,
        31: 26,
        32: 25,
        33: 24,
        34: 23,
        35: 22,
        36: 21,
        37: 19,
        38: 17,
        39: 15,
        40: 13,
    }

    # Inner boundary of deep-blue front wood inside the sweeping silver curve
    x_wood_right = {
        14: 4,
        15: 4,
        16: 9,
        17: 13,
        18: 16,
        19: 18,
        20: 19,
        21: 20,
        22: 21,
        23: 22,
        24: 23,
        25: 24,
        26: 25,
        27: 25,
        28: 24,
        29: 24,
        30: 23,
        31: 23,
        32: 22,
        33: 21,
        34: 20,
        35: 19,
        36: 18,
        37: 15,
        38: 13,
        39: 11,
        40: 9,
    }

    # Precompute topmost y for each column x in the top/hood plane
    y_top_col = {}
    for x in range(4, 29):
        for y in range(2, 41):
            if x <= x_outer[y]:
                y_top_col[x] = y
                break

    # 1. Contact shadow beneath the level base and curved right overhang (opaque dark pixels)
    draw.line([(5, 45), (18, 45)], fill=rgba("ink", 0))
    put_px(img, 4, 45, rgba("ink", 1))
    put_px(img, 19, 45, rgba("ink", 1))
    put_px(img, 20, 45, rgba("ink", 1))
    put_px(img, 20, 44, rgba("ink", 0))
    put_px(img, 21, 44, rgba("ink", 1))
    put_px(img, 20, 43, rgba("ink", 1))

    # 2. Level base plinth (x = 3..19, y = 39..44) with visible 3/4 top shelf on right
    draw.line([(16, 39), (18, 39)], fill=rgba("navy", 0))
    put_px(img, 3, 40, rgba("navy", 0))
    for x in range(14, 19):
        col = rgba("navy", 1) if x <= 15 else rgba("navy", 2)
        put_px(img, x, 40, col)
    put_px(img, 19, 40, rgba("navy", 0))

    for y in range(41, 45):
        put_px(img, 3, y, rgba("navy", 0))
        put_px(img, 19, y, rgba("navy", 0))

    for x in range(4, 19):
        # Top front bevel of level base
        if x <= 10:
            put_px(img, x, 41, rgba("navy", 4))
        elif x <= 15:
            put_px(img, x, 41, rgba("navy", 3))
        else:
            put_px(img, x, 41, rgba("navy", 2))

        # Mid plinth wood body
        if x <= 6:
            put_px(img, x, 42, rgba("navy", 3))
        elif x <= 14:
            put_px(img, x, 42, rgba("navy", 2))
        else:
            put_px(img, x, 42, rgba("navy", 1))

        # Lower plinth shadow & bottom outline
        put_px(img, x, 43, rgba("navy", 2) if x <= 5 else rgba("navy", 1))
        put_px(img, x, 44, rgba("navy", 0))

    # 3. 3/4 Top plane / curved upper hood (y = 2..25, above the front sweeping silver curve)
    for y in range(2, 26):
        xo = x_outer[y]
        x_start = 4 if y < 14 else x_front[y] + 1
        for x in range(x_start, xo + 1):
            if x == 4:
                put_px(img, x, y, rgba("navy", 0))
                continue

            is_outer_back = (y == y_top_col[x]) or (x == xo)
            is_inner_back_rim = (y == y_top_col[x] + 1) or (x == xo - 1)

            if is_outer_back:
                put_px(img, x, y, rgba("steel", 0))
            elif is_inner_back_rim:
                if x <= 13:
                    put_px(img, x, y, rgba("steel", 5))
                elif x <= 19:
                    put_px(img, x, y, rgba("steel", 4))
                elif x <= 24:
                    put_px(img, x, y, rgba("steel", 3))
                else:
                    put_px(img, x, y, rgba("steel", 2))
            else:
                # Deep blue wood curved top plane shaded from top-left to right
                slope = (x - 5) * 0.78 + (y - 3) * 0.32
                if x == 5 or slope < 3.6:
                    col = rgba("navy", 4)
                elif slope < 9.2:
                    col = rgba("navy", 3)
                elif slope < 14.2:
                    col = rgba("navy", 2)
                else:
                    col = rgba("navy", 1)
                put_px(img, x, y, col)

    # Subtle wood grain streaks on the visible top plane
    for gx in range(7, 12):
        put_px(img, gx, 5, rgba("navy", 4))
    for gx in range(11, 16):
        put_px(img, gx, 9, rgba("navy", 2))
    for gx in range(15, 20):
        put_px(img, gx, 14, rgba("navy", 1))

    # Silver stars painted on the deep-blue wood top plane
    draw_star_4pt(img, 9, 8, bright=True)
    draw_star_4pt(img, 18, 12, bright=False)
    put_px(img, 14, 7, rgba("coolwhite", 3))
    put_px(img, 22, 16, rgba("steel", 5))

    # 4. Front face: flat left wall, deep-blue wood frame, and sweeping silver curve (y = 14..40)
    for y in range(14, 41):
        xf = x_front[y]
        xwr = x_wood_right[y]

        # Straight vertical left outline
        put_px(img, 4, y, rgba("navy", 0))

        # Interior deep-blue wood front face
        for x in range(5, xwr + 1):
            if x == 5:
                col = rgba("navy", 3) if y <= 28 else rgba("navy", 2)
            elif x == 6:
                col = rgba("navy", 2) if y <= 28 else rgba("navy", 1)
            else:
                # Slight shadow tucked directly beneath upper silver arch, rich deep blue below
                if y == 16 or (x >= xwr - 1 and y >= 30):
                    col = rgba("navy", 1)
                elif x <= 12 and y <= 24:
                    col = rgba("navy", 2)
                else:
                    col = rgba("navy", 1) if (x + y) % 7 == 0 else rgba("navy", 2)
            put_px(img, x, y, col)

        # Sweeping silver curve trim along the right/top of the front face
        for x in range(xwr + 1, xf + 1):
            if y >= 25 and x == xf:
                # Material-specific darkest steel outline on outer right silhouette
                put_px(img, x, y, rgba("steel", 0))
            elif y <= 18:
                # Upper gleaming silver arch catching top-left light
                is_top_edge = (y == 14) or (x > x_front.get(y - 1, 0))
                if is_top_edge:
                    col = rgba("coolwhite", 5) if x <= 15 else rgba("steel", 6)
                else:
                    col = rgba("steel", 5) if x <= 14 else rgba("steel", 4)
                put_px(img, x, y, col)
            elif y <= 24:
                # Mid-upper curve transitioning around the shoulder
                if x == xf:
                    col = rgba("steel", 6) if y <= 21 else rgba("steel", 5)
                elif x == xf - 1:
                    col = rgba("steel", 5) if y <= 22 else rgba("steel", 4)
                else:
                    col = rgba("steel", 3)
                put_px(img, x, y, col)
            else:
                # Lower-right sweeping silver curve shaded smoothly toward the base
                if x == xf - 1:
                    if y <= 31:
                        col = rgba("steel", 5)
                    elif y <= 36:
                        col = rgba("steel", 4)
                    else:
                        col = rgba("steel", 3)
                else:
                    col = rgba("steel", 3) if y <= 33 else rgba("steel", 2)
                put_px(img, x, y, col)

    # 5. Three plain drawers following the rounded right edge (no faces, one small brass knob each)
    seam_rows = [21, 26, 31, 36]
    for sy in seam_rows:
        right_seam = x_wood_right[sy] - 1
        for x in range(7, right_seam + 1):
            put_px(img, x, sy, rgba("navy", 0))

    drawer_bands = [
        (22, 25, 13, 23),  # Top drawer + single centered knob (kx, ky)
        (27, 30, 14, 28),  # Middle widest drawer + single centered knob
        (32, 35, 13, 33),  # Bottom drawer + single centered knob
    ]

    for y0, y1, knob_x, knob_y in drawer_bands:
        for y in range(y0, y1 + 1):
            right_seam = x_wood_right[y] - 1
            put_px(img, 7, y, rgba("navy", 0))
            put_px(img, right_seam, y, rgba("navy", 0))

            local_row = y - y0
            drawer_right = right_seam - 1
            for x in range(8, drawer_right + 1):
                near_right = x >= drawer_right - 1
                if local_row == 0:
                    # Clean top bevel highlight
                    col = rgba("navy", 4) if near_right else rgba("navy", 5)
                elif local_row in (1, 2):
                    # Completely plain flat drawer face
                    col = rgba("navy", 3) if near_right else rgba("navy", 4)
                else:
                    # Clean bottom bevel shadow
                    col = rgba("navy", 2) if near_right else rgba("navy", 3)
                put_px(img, x, y, col)

        draw_brass_knob(img, knob_x, knob_y)

    # 6. Silver stars painted on the front deep-blue wood panels (asymmetrical, away from knobs)
    draw_star_4pt(img, 9, 18, bright=True)
    put_px(img, 6, 16, rgba("coolwhite", 4))
    draw_star_4pt(img, 9, 38, bright=False)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_moon_slice_cabinet()
    validate_sprite(sprite, (32, 48))

    out_path = os.path.join(str(out_dir), "fa-moon-slice-cabinet.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()