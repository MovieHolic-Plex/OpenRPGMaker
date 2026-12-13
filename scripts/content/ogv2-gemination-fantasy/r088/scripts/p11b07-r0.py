import math
import os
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h, alpha=255):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, alpha)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def draw_harbor_cork_bath_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    cork = [hex_to_rgba(c) for c in PALETTE["cedar"]]
    wood = [hex_to_rgba(c) for c in PALETTE["wood"]]
    shad = [hex_to_rgba(c) for c in PALETTE["asphalt"]]

    # Precompute smooth pixel-art oval bounds for the cork seat top plane (y = 3..13, x = 3..28)
    # Half-width curve steps: 4, 8, 10, 12, 13, 13, 13
    y_top_min = {}
    y_top_max = {}
    y_bot = {}
    slab_thickness = 6

    row_spans = {
        3: (12, 19),
        4: (8, 23),
        5: (6, 25),
        6: (4, 27),
        7: (3, 28),
        8: (3, 28),
        9: (3, 28),
        10: (4, 27),
        11: (6, 25),
        12: (8, 23),
        13: (12, 19),
    }

    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            if x not in y_top_min or y < y_top_min[x]:
                y_top_min[x] = y
            if x not in y_top_max or y > y_top_max[x]:
                y_top_max[x] = y

    for x in y_top_max:
        y_bot[x] = y_top_max[x] + slab_thickness

    # 1. Soft opaque contact shadows under each of the 3 splayed feet
    contact_pixels = [
        # Left-back foot shadow (foot tip at x=4..6, y=24)
        (7, 24, shad[0]), (8, 24, shad[1]),
        (4, 25, shad[1]), (5, 25, shad[0]), (6, 25, shad[0]), (7, 25, shad[1]), (8, 25, shad[2]),
        # Front-left-center foot shadow (foot tip at x=13..15, y=28)
        (12, 28, shad[2]), (16, 28, shad[0]), (17, 28, shad[1]),
        (13, 29, shad[1]), (14, 29, shad[0]), (15, 29, shad[0]), (16, 29, shad[1]), (17, 29, shad[2]),
        # Right foot shadow (foot tip at x=25..27, y=25)
        (28, 25, shad[0]), (29, 25, shad[1]),
        (25, 26, shad[1]), (26, 26, shad[0]), (27, 26, shad[0]), (28, 26, shad[1]), (29, 26, shad[2]),
    ]
    for x, y, col in contact_pixels:
        px[x, y] = col

    # Helper to paint a 5px-wide turned cylindrical wooden leg with rounded tip & under-seat cast shadow
    def paint_leg(row_ranges, highlight_idx, mid_idx, dark_idx):
        y_end = max(row_ranges.keys())
        for y, (x0, x1) in row_ranges.items():
            if y == y_end:
                for x in range(x0, x1 + 1):
                    px[x, y] = wood[0]
                continue
            px[x0, y] = wood[0]
            px[x1, y] = wood[0]
            inner_w = x1 - x0 - 1
            for i in range(inner_w):
                x = x0 + 1 + i
                overhang_y = y_bot.get(x, 15)
                dy_under = y - overhang_y
                if i == 0:
                    base = highlight_idx
                elif i == 1:
                    base = mid_idx
                else:
                    base = dark_idx

                # Darken directly under cork slab overhang and softly near rounded foot toe
                if dy_under <= 1:
                    shade = max(1, base - 2)
                elif dy_under == 2:
                    shade = max(1, base - 1)
                elif y == y_end - 1:
                    shade = max(1, base - 1)
                else:
                    shade = base
                px[x, y] = wood[shade]

    # 2. Three short wooden legs rotated at an angle (all 3 clearly visible in 3/4 view)
    # Leg 1: Left-back leg splayed down-left
    leg1_rows = {
        15: (5, 9),
        16: (5, 9),
        17: (5, 9),
        18: (5, 9),
        19: (4, 8),
        20: (4, 8),
        21: (4, 8),
        22: (3, 7),
        23: (3, 7),
        24: (4, 6),
    }
    paint_leg(leg1_rows, highlight_idx=4, mid_idx=3, dark_idx=2)

    # Leg 3: Right leg splayed down-right
    leg3_rows = {
        15: (22, 26),
        16: (22, 26),
        17: (22, 26),
        18: (22, 26),
        19: (22, 26),
        20: (23, 27),
        21: (23, 27),
        22: (23, 27),
        23: (24, 28),
        24: (24, 28),
        25: (25, 27),
    }
    paint_leg(leg3_rows, highlight_idx=4, mid_idx=2, dark_idx=1)

    # Leg 2: Front-center-left foreground leg angled slightly forward-left
    leg2_rows = {
        17: (13, 17),
        18: (13, 17),
        19: (13, 17),
        20: (13, 17),
        21: (13, 17),
        22: (13, 17),
        23: (13, 17),
        24: (12, 16),
        25: (12, 16),
        26: (12, 16),
        27: (12, 16),
        28: (13, 15),
    }
    paint_leg(leg2_rows, highlight_idx=5, mid_idx=3, dark_idx=2)

    # 3. Thick round cork slab seat (overhanging the three wooden legs)
    cork_mask = set()
    for x, ymin in y_top_min.items():
        for y in range(ymin, y_bot[x] + 1):
            cork_mask.add((x, y))

    cork_idx_map = {}

    for x, y in cork_mask:
        # 4-neighbor perimeter check gives a crisp 1px 8-connected outline with zero L-corners
        if (
            (x - 1, y) not in cork_mask
            or (x + 1, y) not in cork_mask
            or (x, y - 1) not in cork_mask
            or (x, y + 1) not in cork_mask
        ):
            cork_idx_map[(x, y)] = 0
            continue

        ymin = y_top_min[x]
        ymax_top = y_top_max[x]
        ybot = y_bot[x]

        if y < ymax_top:
            # Top plane of cork seat
            if y == ymin + 1:
                # Top-back bevel rim catching top-left light
                if 6 <= x <= 14:
                    idx = 6
                elif x <= 21:
                    idx = 5
                else:
                    idx = 4
            else:
                # Base top surface gradient + shallow dished seat center
                idx = 5 if x <= 20 else 4
                dx_d = (x - 15.5) / 8.0
                dy_d = (y - 8.1) / 2.7
                nd = dx_d * dx_d + dy_d * dy_d
                if nd <= 1.0:
                    # Concave dish shading under top-left directional light
                    u = dx_d * 0.55 + dy_d * 0.83
                    if u < -0.45 and nd > 0.38:
                        idx = 3
                    elif u < -0.10:
                        idx = 4
                    elif u > 0.38 and nd > 0.32 and x <= 20:
                        idx = 6
                    else:
                        idx = 5
        elif y == ymax_top:
            # Front chamfered rim separating top plane from thick vertical cork wall
            if 5 <= x <= 16:
                idx = 6
            elif x == 4 or 17 <= x <= 22:
                idx = 5
            elif 23 <= x <= 26:
                idx = 4
            else:
                idx = 3
        else:
            # Front/side vertical cylindrical cork slab face (6px thick)
            if x <= 5:
                idx = 4
            elif 6 <= x <= 11:
                idx = 6 if (7 <= x <= 10 and y <= ymax_top + 2) else 5
            elif 12 <= x <= 17:
                idx = 4
            elif 18 <= x <= 22:
                idx = 3
            elif 23 <= x <= 26:
                idx = 2
            else:
                idx = 1

            # Subtle bottom chamfer shadow on the lowest interior row of the cork slab
            if y == ybot - 1:
                idx = max(1, idx - 1)

        cork_idx_map[(x, y)] = idx

    # 4. Natural cork cellular flecks / lenticel pores (1 shade darker or subtle mineral gleam)
    dark_flecks = [
        # Top plane cork pores
        (9, 6), (10, 6), (15, 5), (20, 6), (7, 9),
        (12, 8), (13, 8), (17, 7), (14, 10), (21, 9),
        (24, 8), (11, 11), (18, 11),
        # Thick cork side wall pores
        (6, 13), (8, 15), (9, 15), (11, 14),
        (13, 16), (14, 16), (16, 15), (18, 17),
        (20, 15), (21, 15), (23, 14), (25, 13),
    ]
    for fx, fy in dark_flecks:
        if (fx, fy) in cork_idx_map and cork_idx_map[(fx, fy)] > 1:
            cork_idx_map[(fx, fy)] -= 1

    light_flecks = [(8, 7), (9, 14)]
    for fx, fy in light_flecks:
        if (fx, fy) in cork_idx_map and 0 < cork_idx_map[(fx, fy)] < 6:
            cork_idx_map[(fx, fy)] += 1

    for (x, y), idx in cork_idx_map.items():
        px[x, y] = cork[idx]

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-harbor-cork-bath-stool"
    img = draw_harbor_cork_bath_stool()
    validate_sprite(img, (32, 32))
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, "PNG")


if __name__ == "__main__":
    main()