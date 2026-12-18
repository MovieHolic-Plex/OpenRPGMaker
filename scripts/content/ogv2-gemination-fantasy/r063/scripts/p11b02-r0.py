import math
import os
import random
import sys
from PIL import Image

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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_valid_rgb_set():
    valid = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            valid.add(rgba[:3])
    return valid


def validate_image(img, valid_rgbs):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_dwarf_drum_footstove():
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    def set_px(x, y, hex_color):
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = hex_to_rgba(hex_color)

    aka = PALETTE["aka"]
    cha = PALETTE["cha"]
    red = PALETTE["red"]
    orange = PALETTE["orange"]
    yellow = PALETTE["yellow"]
    ink = PALETTE["ink"]
    pavement = PALETTE["pavement"]

    cx = 15

    # 1. Geometry masks
    # Cylinder body (plain squat round copper drum: x = 3..27, y = 10..28)
    body_dx_by_y = {}
    for y in range(10, 25):
        body_dx_by_y[y] = 12
    body_dx_by_y[25] = 11
    body_dx_by_y[26] = 10
    body_dx_by_y[27] = 8
    body_dx_by_y[28] = 5

    body_mask = set()
    max_body_y = {}
    for y, dx in body_dx_by_y.items():
        for x in range(cx - dx, cx + dx + 1):
            body_mask.add((x, y))
            if x not in max_body_y or y > max_body_y[x]:
                max_body_y[x] = y

    # Contact shadow under bottom & bottom-right of drum (opaque palette colors only)
    for y in range(23, 29):
        dx = body_dx_by_y[y]
        for x in range(cx - dx, cx + dx + 1):
            set_px(x - 1, y + 1, pavement[0])
            set_px(x + 2, y + 1, pavement[0])
    for y in range(23, 29):
        dx = body_dx_by_y[y]
        for x in range(cx - dx, cx + dx + 1):
            set_px(x, y + 1, ink[0])
            set_px(x + 1, y + 1, ink[0])

    # Rolled top rim assembly (overhanging cylinder by 1px: x = 2..28, y = 2..15)
    base_top_dx = {
        2: 5,
        3: 8,
        4: 10,
        5: 11,
        6: 12,
        7: 13,
        8: 13,
        9: 12,
        10: 11,
        11: 10,
        12: 8,
        13: 5,
    }
    rim_mask = set()
    max_rim_y = {}
    for shift in (0, 1, 2):
        for y0, dx in base_top_dx.items():
            y = y0 + shift
            for x in range(cx - dx, cx + dx + 1):
                rim_mask.add((x, y))
                if x not in max_rim_y or y > max_rim_y[x]:
                    max_rim_y[x] = y

    # 2. Draw plain cylindrical copper drum body & rolled bottom chime
    # Base cylindrical shade index per column x in 4..26 (light from top-left)
    col_shade = {
        4: 3,
        5: 4,
        6: 5,
        7: 6,
        8: 6,
        9: 6,
        10: 6,
        11: 5,
        12: 5,
        13: 4,
        14: 4,
        15: 4,
        16: 4,
        17: 3,
        18: 3,
        19: 3,
        20: 2,
        21: 2,
        22: 2,
        23: 1,
        24: 1,
        25: 1,
        26: 2,  # subtle metallic reflected bounce light inside right outline
    }

    for x, y in sorted(body_mask):
        my = max_body_y[x]
        # Left, right, and bottom outlines in darkest copper shade aka[0]
        if x == 3 or x == 27 or y == my:
            set_px(x, y, aka[0])
            continue

        s = col_shade[x]

        # Specular highlight band on upper-left cylinder curve
        if x in (8, 9) and y <= my - 5:
            s = 7
        elif x == 10 and y <= 19:
            s = 6

        # Gentle top-left to bottom-right vertical falloff on plain copper wall
        if y >= my - 4 and x >= 11 and x != 26:
            s = max(1, s - 1)
        if (x == 12 and y >= 22) or (x == 16 and y >= 21) or (x == 19 and y >= 20):
            s = max(1, s - 1)

        # Rolled bottom base chime (1px bright rolled bead + 1px subtle crease above it)
        if y == my - 1:
            if 7 <= x <= 10:
                s = 6
            elif 5 <= x <= 6 or 11 <= x <= 14:
                s = 5
            elif x == 4 or 15 <= x <= 18:
                s = 4
            elif 19 <= x <= 21:
                s = 3
            elif 22 <= x <= 24:
                s = 2
            else:
                s = 1
        elif y == my - 2:
            s = max(1, s - 1)

        # Overhang cast shadow right underneath the rolled top lip
        lip_y = max_rim_y.get(x, 9)
        if y == lip_y + 1:
            if 7 <= x <= 10:
                s = 2
            elif x <= 18:
                s = 1
            else:
                s = 0
        elif y == lip_y + 2:
            s = max(1, s - 1)

        set_px(x, y, aka[s])

    # 3. Draw rolled top copper rim & overhanging front lip
    for x, y in sorted(rim_mask):
        is_top_or_side_outline = (
            (x - 1, y) not in rim_mask
            or (x + 1, y) not in rim_mask
            or (x, y - 1) not in rim_mask
        )
        is_bottom_lip_edge = (x, y + 1) not in rim_mask

        if is_top_or_side_outline:
            set_px(x, y, aka[0])
            continue

        if is_bottom_lip_edge:
            # Dark underside crease of the overhanging rolled lip
            if 6 <= x <= 11:
                set_px(x, y, aka[1])
            else:
                set_px(x, y, aka[0])
            continue

        # Torus lighting on rolled copper rim (top-left light source)
        lip_bot = max_rim_y[x]
        if y == lip_bot - 1 and y >= 10:
            # Rounded front vertical face of rolled lip
            if 6 <= x <= 11:
                s = 6
            elif 4 <= x <= 5 or 12 <= x <= 15:
                s = 5
            elif 16 <= x <= 19:
                s = 4
            elif 20 <= x <= 23:
                s = 3
            else:
                s = 2
        else:
            # Upper horizontal curve of rolled rim
            angle_val = (15 - x) * 0.7 + (8 - y) * 1.1
            if angle_val > 7.5:
                s = 7
            elif angle_val > 3.0:
                s = 6
            elif angle_val > -1.5:
                s = 5
            elif angle_val > -5.5:
                s = 4
            elif angle_val > -9.5:
                s = 3
            else:
                s = 2

        set_px(x, y, aka[s])

    # 4. Draw recessed heat-patinated pierced copper warming plate (y = 4..12)
    inner_dx_by_y = {
        4: 5,
        5: 8,
        6: 10,
        7: 11,
        8: 11,
        9: 11,
        10: 10,
        11: 8,
        12: 5,
    }
    plate_mask = set()
    for y, dx in inner_dx_by_y.items():
        for x in range(cx - dx, cx + dx + 1):
            plate_mask.add((x, y))

    for x, y in sorted(plate_mask):
        # Inner step shadow on top/left recessed rim wall; warm catchlight on bottom/right inner wall
        top_edge = (x, y - 1) not in plate_mask
        left_edge = (x - 1, y) not in plate_mask
        bot_edge = (x, y + 1) not in plate_mask
        right_edge = (x + 1, y) not in plate_mask

        if (top_edge and x <= 20) or (left_edge and y <= 9):
            set_px(x, y, cha[1])
        elif (bot_edge and x >= 11) or (right_edge and y >= 8):
            set_px(x, y, cha[4])
        else:
            dist = math.hypot((x - 15.0) / 9.5, (y - 8.0) / 3.5)
            if dist < 0.48:
                set_px(x, y, aka[3])
            elif dist < 0.78:
                set_px(x, y, cha[3])
            else:
                set_px(x, y, cha[2])

    # 5. Draw 28 small pierced holes across the lid with glowing coals visible inside
    # Staggered foreshortened grid: no two holes touch orthogonally or diagonally
    hole_rows = {
        5: [11, 15, 19],
        6: [9, 13, 17, 21],
        7: [7, 11, 15, 19, 23],
        8: [9, 13, 17, 21],
        9: [7, 11, 15, 19, 23],
        10: [9, 13, 17, 21],
        11: [11, 15, 19],
    }

    coal_overrides = {
        # White-hot & golden core coals
        (15, 7): yellow[5],
        (13, 8): orange[5],
        (17, 8): yellow[4],
        (15, 9): orange[5],
        # Bright glowing amber-orange coals
        (13, 6): orange[4],
        (17, 6): red[4],
        (11, 7): orange[4],
        (19, 7): orange[4],
        (9, 8): red[4],
        (11, 9): orange[4],
        (19, 9): red[4],
        (13, 10): orange[4],
        (17, 10): red[4],
        # Glowing fiery red coals
        (15, 5): red[3],
        (9, 6): red[3],
        (21, 6): red[2],
        (7, 7): red[2],
        (21, 8): red[3],
        (7, 9): red[2],
        (9, 10): red[3],
        (21, 10): red[2],
        (15, 11): red[3],
        # Perimeter dim embers & dark pierced holes
        (11, 5): red[1],
        (19, 5): aka[0],
        (23, 7): red[0],
        (23, 9): aka[0],
        (11, 11): red[1],
        (19, 11): red[0],
    }

    for hy, xs in hole_rows.items():
        for hx in xs:
            color = coal_overrides[(hx, hy)]
            set_px(hx, hy, color)

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    valid_rgbs = build_valid_rgb_set()
    sprite = draw_dwarf_drum_footstove()

    if sprite.size != (32, 32):
        raise ValueError(f"Expected 32x32 sprite, got {sprite.size}")

    validate_image(sprite, valid_rgbs)
    out_path = os.path.join(out_dir, "fa-dwarf-drum-footstove.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()