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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def set_px(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def set_col_span(px, w, h, x, y_map):
    for y, col in y_map.items():
        set_px(px, w, h, x, y, col)


def set_row_span(px, w, h, y, x_map):
    for x, col in x_map.items():
        set_px(px, w, h, x, y, col)


def draw_moonflower_mirror():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    asp = RAMPS["asphalt"]
    fol = RAMPS["foliage"]
    wh = RAMPS["white"]
    cw = RAMPS["coolwhite"]
    st = RAMPS["steel"]
    gl = RAMPS["glass"]

    # 1. Grounded 3/4 top-down contact shadow under the three-root stand
    for y in range(40, 47):
        for x in range(4, 28):
            if y == 40 and (x < 10 or x > 21):
                continue
            d_main = ((x - 15.5) / 11.4) ** 2 + ((y - 42.4) / 2.5) ** 2
            d_front = ((x - 14.8) / 4.2) ** 2 + ((y - 44.8) / 2.1) ** 2
            d = min(d_main, d_front)
            if d <= 0.65:
                set_px(px, w, h, x, y, asp[0])
            elif d <= 1.0:
                set_px(px, w, h, x, y, asp[1])

    # 2. Three-root floor stand (3/4 top-down splay: left root, right root, front root)
    # Left root (top plane lit foliage[5..6], front face shaded foliage[1..3], outline foliage[0])
    left_root_cols = {
        4: {41: fol[0], 42: fol[0]},
        5: {40: fol[0], 41: fol[5], 42: fol[2], 43: fol[0]},
        6: {40: fol[0], 41: fol[6], 42: fol[3], 43: fol[0]},
        7: {39: fol[0], 40: fol[6], 41: fol[4], 42: fol[1], 43: fol[0]},
        8: {39: fol[0], 40: fol[6], 41: fol[5], 42: fol[2], 43: fol[0]},
        9: {38: fol[0], 39: fol[6], 40: fol[5], 41: fol[3], 42: fol[1], 43: fol[0]},
        10: {38: fol[0], 39: fol[6], 40: fol[5], 41: fol[3], 42: fol[1], 43: fol[0]},
        11: {38: fol[0], 39: fol[5], 40: fol[4], 41: fol[2], 42: fol[0]},
        12: {38: fol[0], 39: fol[5], 40: fol[4], 41: fol[2], 42: fol[0]},
        13: {38: fol[0], 39: fol[5], 40: fol[3], 41: fol[1], 42: fol[0]},
    }
    for x, col_map in left_root_cols.items():
        set_col_span(px, w, h, x, col_map)

    # Right root (shaded slightly deeper on right side per top-left lighting)
    right_root_cols = {
        18: {38: fol[0], 39: fol[4], 40: fol[3], 41: fol[1], 42: fol[0]},
        19: {38: fol[0], 39: fol[4], 40: fol[3], 41: fol[1], 42: fol[0]},
        20: {38: fol[0], 39: fol[4], 40: fol[3], 41: fol[1], 42: fol[0]},
        21: {38: fol[0], 39: fol[5], 40: fol[3], 41: fol[2], 42: fol[1], 43: fol[0]},
        22: {38: fol[0], 39: fol[4], 40: fol[3], 41: fol[2], 42: fol[1], 43: fol[0]},
        23: {39: fol[0], 40: fol[4], 41: fol[3], 42: fol[1], 43: fol[0]},
        24: {39: fol[0], 40: fol[4], 41: fol[2], 42: fol[1], 43: fol[0]},
        25: {40: fol[0], 41: fol[3], 42: fol[1], 43: fol[0]},
        26: {40: fol[0], 41: fol[3], 42: fol[1], 43: fol[0]},
        27: {41: fol[0], 42: fol[0]},
    }
    for x, col_map in right_root_cols.items():
        set_col_span(px, w, h, x, col_map)

    # Central root hub & forward-arching front root
    front_root_rows = {
        38: {13: fol[0], 14: fol[5], 15: fol[4], 16: fol[3], 17: fol[2], 18: fol[0]},
        39: {13: fol[5], 14: fol[6], 15: fol[5], 16: fol[4], 17: fol[2], 18: fol[2]},
        40: {13: fol[4], 14: fol[6], 15: fol[5], 16: fol[4], 17: fol[2], 18: fol[1]},
        41: {12: fol[0], 13: fol[5], 14: fol[6], 15: fol[5], 16: fol[3], 17: fol[1], 18: fol[0]},
        42: {12: fol[0], 13: fol[5], 14: fol[6], 15: fol[4], 16: fol[3], 17: fol[1], 18: fol[0]},
        43: {12: fol[0], 13: fol[4], 14: fol[5], 15: fol[4], 16: fol[2], 17: fol[0]},
        44: {12: fol[0], 13: fol[5], 14: fol[4], 15: fol[2], 16: fol[1], 17: fol[0]},
        45: {13: fol[0], 14: fol[2], 15: fol[1], 16: fol[0]},
        46: {14: fol[0], 15: fol[0]},
    }
    for y, row_map in front_root_rows.items():
        set_row_span(px, w, h, y, row_map)

    # 3. Curving green stem handle & sprouting 3/4 leaves
    # Left leaf (broad lit top plane above shaded underside)
    left_leaf_rows = {
        29: {6: fol[0], 7: fol[0], 8: fol[0]},
        30: {5: fol[0], 6: fol[6], 7: fol[6], 8: fol[5], 9: fol[0]},
        31: {6: fol[0], 7: fol[5], 8: fol[4], 9: fol[3]},
        32: {7: fol[0], 8: fol[2], 9: fol[1], 10: fol[0]},
    }
    for y, row_map in left_leaf_rows.items():
        set_row_span(px, w, h, y, row_map)

    # Right leaf
    right_leaf_rows = {
        33: {20: fol[0], 21: fol[0], 22: fol[0]},
        34: {19: fol[0], 20: fol[5], 21: fol[5], 22: fol[4], 23: fol[0]},
        35: {19: fol[4], 20: fol[3], 21: fol[2], 22: fol[0]},
        36: {19: fol[0], 20: fol[1], 21: fol[0]},
    }
    for y, row_map in right_leaf_rows.items():
        set_row_span(px, w, h, y, row_map)

    # Graceful S-curving green stem handle
    stem_rows = {
        26: {13: fol[0], 14: fol[4], 15: fol[3], 16: fol[2], 17: fol[1], 18: fol[0]},
        27: {12: fol[0], 13: fol[5], 14: fol[4], 15: fol[2], 16: fol[1], 17: fol[0]},
        28: {11: fol[0], 12: fol[6], 13: fol[5], 14: fol[3], 15: fol[1], 16: fol[0]},
        29: {11: fol[0], 12: fol[6], 13: fol[4], 14: fol[2], 15: fol[0]},
        30: {10: fol[0], 11: fol[5], 12: fol[4], 13: fol[2], 14: fol[0]},
        31: {10: fol[4], 11: fol[5], 12: fol[4], 13: fol[2], 14: fol[0]},
        32: {11: fol[0], 12: fol[5], 13: fol[4], 14: fol[2], 15: fol[0]},
        33: {11: fol[0], 12: fol[6], 13: fol[5], 14: fol[3], 15: fol[1], 16: fol[0]},
        34: {12: fol[0], 13: fol[6], 14: fol[5], 15: fol[3], 16: fol[1], 17: fol[0]},
        35: {13: fol[0], 14: fol[6], 15: fol[5], 16: fol[3], 17: fol[2], 18: fol[3]},
        36: {14: fol[0], 15: fol[5], 16: fol[4], 17: fol[2], 18: fol[0]},
        37: {14: fol[0], 15: fol[5], 16: fol[4], 17: fol[2], 18: fol[0]},
    }
    for y, row_map in stem_rows.items():
        set_row_span(px, w, h, y, row_map)

    # Green calyx cup sitting behind lower moonflower petal notches
    calyx_rows = {
        24: {11: fol[0], 12: fol[5], 13: fol[4], 18: fol[3], 19: fol[2], 20: fol[0]},
        25: {11: fol[0], 12: fol[5], 13: fol[4], 14: fol[3], 17: fol[2], 18: fol[2], 19: fol[1], 20: fol[0]},
        26: {12: fol[0], 13: fol[5], 14: fol[4], 17: fol[2], 18: fol[1], 19: fol[0]},
    }
    for y, row_map in calyx_rows.items():
        set_row_span(px, w, h, y, row_map)

    # 4. Twelve layered white moonflower petals framing a vertical oval
    cx, cy = 15.5, 13.5
    rx, ry = 12.0, 12.85

    petal_masks = []
    petal_coords = []
    for k in range(12):
        ang = -math.pi / 2.0 + k * (2.0 * math.pi / 12.0)
        ux, uy = math.cos(ang), math.sin(ang)
        vx, vy = -uy, ux
        t_max = 1.00 if (k % 2 == 0) else 0.98
        mask = set()
        coords = {}
        for y in range(1, 27):
            for x in range(3, 29):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                t = nx * ux + ny * uy
                s = nx * vx + ny * vy
                if 0.25 <= t <= t_max:
                    u_norm = (t - 0.25) / (t_max - 0.25)
                    half_w = 0.265 * (math.sin(math.pi * u_norm) ** 0.72)
                    if abs(s) <= half_w:
                        mask.add((x, y))
                        coords[(x, y)] = (nx, ny, t, s, max(half_w, 1e-5), vx, vy)
        petal_masks.append(mask)
        petal_coords.append(coords)

    # Combine all 12 petals + 1px lower-right 3D petal thickness underside
    base_union = set()
    for m in petal_masks:
        base_union |= m

    thickness_pixels = set()
    for (x, y) in base_union:
        if y >= 15 and (x, y + 1) not in base_union and y + 1 <= 26:
            # Keep lower calyx notch visibility clean
            if not (y + 1 >= 25 and (11 <= x <= 13 or 18 <= x <= 20)):
                thickness_pixels.add((x, y + 1))

    full_flower = base_union | thickness_pixels

    # Remove any accidental 1-neighbor orphan spikes
    cleaned_flower = set()
    for (x, y) in full_flower:
        nbrs = sum(
            1 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            if (x + dx, y + dy) in full_flower
        )
        if nbrs >= 2:
            cleaned_flower.add((x, y))
    full_flower = cleaned_flower

    outer_border = set()
    for (x, y) in full_flower:
        if any(
            (x + dx, y + dy) not in full_flower
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        ):
            outer_border.add((x, y))

    def shade_petal_pixel(k, x, y, is_front):
        nx, ny, t, s, half_w, vx, vy = petal_coords[k][(x, y)]
        # Global top-left light + upper-crown 3/4 top-plane boost + local petal ridge
        g_light = -0.58 * nx - 0.72 * ny
        top_crown_boost = 0.28 if ny < -0.35 else 0.0
        local_slope = (-0.60 * vx - 0.80 * vy) * (s / half_w) * 0.24
        ridge = (1.0 - (s / half_w) ** 2) * 0.18
        val = g_light + top_crown_boost + local_slope + ridge + (0.08 if is_front else -0.10)

        # Subtle crisp center-vein sheen on lit petals
        if abs(s / half_w) < 0.16 and 0.52 <= t <= 0.88 and val > -0.10:
            val += 0.22

        if val > 0.56:
            return wh[6]
        if val > 0.22:
            return wh[5]
        if val > -0.14:
            return wh[4]
        if val > -0.46:
            return wh[3]
        return wh[2]

    # Fill 3D lower petal thickness first
    for (x, y) in full_flower:
        if (x, y) in thickness_pixels:
            set_px(px, w, h, x, y, wh[1])

    # Render back petals (odd k: 1, 3, 5, 7, 9, 11)
    for k in (1, 3, 5, 7, 9, 11):
        for (x, y) in petal_masks[k]:
            if (x, y) in full_flower:
                set_px(px, w, h, x, y, shade_petal_pixel(k, x, y, is_front=False))

    # Render front petals (even k: 0, 2, 4, 6, 8, 10) with crisp overlap creases
    for k in (0, 2, 4, 6, 8, 10):
        m = petal_masks[k]
        for (x, y) in m:
            if (x, y) not in full_flower:
                continue
            nx, ny, t, _, _, _, _ = petal_coords[k][(x, y)]
            is_edge = any(
                (x + dx, y + dy) not in m
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge and (x, y) not in outer_border and t >= 0.46:
                crease = wh[2] if (-0.58 * nx - 0.72 * ny) > 0.05 else wh[1]
                set_px(px, w, h, x, y, crease)
            else:
                set_px(px, w, h, x, y, shade_petal_pixel(k, x, y, is_front=True))

    # Apply crisp white[0] material outline around the 12-petal blossom silhouette
    for (x, y) in outer_border:
        set_px(px, w, h, x, y, wh[0])

    # 5. Vertical oval silver bezel (3/4 top arch, recessed top overhang, lit bottom inner ledge)
    bezel_rows = {
        6: {13: st[0], 14: st[0], 15: st[0], 16: st[0], 17: st[0], 18: st[0]},
        7: {
            11: st[0], 12: st[0], 13: st[6], 14: st[6], 15: st[6],
            16: st[5], 17: st[5], 18: st[4], 19: st[0], 20: st[0],
        },
        8: {
            11: st[0], 12: st[6], 13: st[5], 14: st[2], 15: st[1],
            16: st[1], 17: st[2], 18: st[4], 19: st[3], 20: st[0],
        },
        9: {
            10: st[0], 11: st[6], 12: st[5], 13: st[2],
            18: st[4], 19: st[4], 20: st[3], 21: st[0],
        },
        10: {10: st[0], 11: st[6], 12: st[2], 19: st[4], 20: st[3], 21: st[0]},
        11: {10: st[0], 11: st[6], 20: st[4], 21: st[0]},
        12: {10: st[0], 11: st[5], 20: st[4], 21: st[0]},
        13: {10: st[0], 11: st[5], 20: st[3], 21: st[0]},
        14: {10: st[0], 11: st[5], 20: st[3], 21: st[0]},
        15: {10: st[0], 11: st[4], 20: st[3], 21: st[0]},
        16: {10: st[0], 11: st[4], 20: st[2], 21: st[0]},
        17: {10: st[0], 11: st[4], 20: st[2], 21: st[0]},
        18: {10: st[0], 11: st[3], 12: st[5], 19: st[4], 20: st[2], 21: st[0]},
        19: {
            10: st[0], 11: st[3], 12: st[4], 13: st[5],
            18: st[5], 19: st[3], 20: st[2], 21: st[0],
        },
        20: {
            11: st[0], 12: st[3], 13: st[5], 14: st[6], 15: st[6],
            16: st[5], 17: st[5], 18: st[4], 19: st[2], 20: st[0],
        },
        21: {
            11: st[0], 12: st[0], 13: st[3], 14: st[3], 15: st[2],
            16: st[2], 17: st[2], 18: st[1], 19: st[0], 20: st[0],
        },
        22: {13: st[0], 14: st[0], 15: st[0], 16: st[0], 17: st[0], 18: st[0]},
    }
    for y, row_map in bezel_rows.items():
        set_row_span(px, w, h, y, row_map)

    # 6. Vertical oval mirror glass (soft diagonal reflection highlight, zero dark pupil)
    glass_spans = {
        9: range(14, 18),
        10: range(13, 19),
        11: range(12, 20),
        12: range(12, 20),
        13: range(12, 20),
        14: range(12, 20),
        15: range(12, 20),
        16: range(12, 20),
        17: range(12, 20),
        18: range(13, 19),
        19: range(14, 18),
    }
    recessed_rim = {(14, 9), (15, 9), (13, 10), (12, 11), (12, 12)}
    bright_sparkle = {(15, 12), (14, 13), (13, 14), (16, 11)}

    for y, xs in glass_spans.items():
        for x in xs:
            if (x, y) in recessed_rim:
                col = gl[3]
            else:
                s = x + y
                if s <= 24:
                    col = gl[4]
                elif s == 25:
                    col = gl[5]
                elif s == 26:
                    col = gl[6]
                elif s == 27:
                    col = wh[6] if (x, y) in bright_sparkle else cw[5]
                elif s == 28:
                    col = cw[5] if x <= 16 else gl[6]
                elif s == 29:
                    col = gl[6]
                elif s == 30:
                    col = gl[5]
                elif s == 31:
                    col = gl[6]
                elif s in (32, 33):
                    col = gl[5]
                else:
                    col = gl[4]
            set_px(px, w, h, x, y, col)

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
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_moonflower_mirror()
    validate_sprite(sprite, (32, 48))

    out_path = os.path.join(out_dir, "fa-elven-moonflower-mirror.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()