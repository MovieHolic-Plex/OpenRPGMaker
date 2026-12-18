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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}
TRANSPARENT = (0, 0, 0, 0)


def set_px(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def dist_point_seg(px_x, px_y, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px_x - ax, px_y - ay
    c1 = vx * wx + vy * wy
    if c1 <= 0.0:
        return math.hypot(px_x - ax, px_y - ay)
    c2 = vx * vx + vy * vy
    if c2 <= c1:
        return math.hypot(px_x - bx, px_y - by)
    t = c1 / c2
    return math.hypot(px_x - (ax + t * vx), px_y - (ay + t * vy))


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
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_sponge_bale():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    draw = ImageDraw.Draw(img)
    px = img.load()
    rng = random.Random(20261207)

    # Soft opaque contact shadow underneath the lumpy bottom sponges
    draw.rectangle([5, 28, 26, 29], fill=PAL["pavement"][0])
    for sx in (4, 5, 12, 13, 14, 15, 16, 17, 18, 19, 25, 26, 27):
        set_px(px, w, h, sx, 29, PAL["pavement"][0])
    for sx in (4, 6, 7, 13, 15, 16, 17, 18, 24, 25, 27):
        set_px(px, w, h, sx, 30 if sx in (6, 15, 16, 17, 25) else 29, PAL["pavement"][1])

    # Three honey-yellow-brown natural sea sponge color ramps (6 shades each: outline -> highlight)
    ramps = {
        "honey": [
            PAL["yellow"][0],
            PAL["yellow"][1],
            PAL["yellow"][2],
            PAL["yellow"][3],
            PAL["yellow"][4],
            PAL["yellow"][5],
        ],
        "ochre": [
            PAL["straw"][0],
            PAL["straw"][1],
            PAL["straw"][2],
            PAL["yellow"][3],
            PAL["straw"][4],
            PAL["straw"][5],
        ],
        "amber": [
            PAL["floorwood"][0],
            PAL["floorwood"][1],
            PAL["yellow"][1],
            PAL["floorwood"][4],
            PAL["floorwood"][5],
            PAL["yellow"][4],
        ],
    }

    # 22 individual rounded sea sponges packed into a squat 3/4 bale:
    # (cx, cy, rx, ry, plane, ramp_key)
    sponges = [
        # Top plane (y ~ 3..13, ~38% of bale height)
        (6.0, 5.4, 3.7, 3.1, "top", "honey"),
        (12.0, 4.9, 3.8, 3.0, "top", "ochre"),
        (18.6, 4.9, 3.9, 3.0, "top", "honey"),
        (25.0, 5.4, 3.7, 3.1, "top", "amber"),
        (5.0, 9.6, 3.7, 3.2, "top", "ochre"),
        (11.2, 9.0, 3.6, 3.0, "top", "honey"),
        (15.8, 10.4, 4.1, 3.2, "top", "honey"),
        (20.4, 9.0, 3.6, 3.0, "top", "ochre"),
        (26.2, 9.6, 3.7, 3.2, "top", "honey"),
        # Front face (y ~ 13..28, bumpy pressed round sponges)
        (5.2, 15.2, 3.9, 3.6, "front", "honey"),
        (12.3, 15.5, 3.8, 3.6, "front", "amber"),
        (18.4, 15.2, 3.9, 3.6, "front", "honey"),
        (25.8, 15.4, 3.9, 3.6, "front", "ochre"),
        (4.8, 20.6, 3.9, 3.7, "front", "ochre"),
        (10.5, 20.5, 3.5, 3.5, "front", "honey"),
        (15.8, 20.2, 4.3, 4.0, "front", "honey"),
        (21.3, 20.5, 3.5, 3.5, "front", "amber"),
        (26.5, 20.8, 3.8, 3.7, "front", "honey"),
        (5.8, 25.3, 3.9, 3.5, "front", "honey"),
        (12.6, 25.6, 3.9, 3.5, "front", "ochre"),
        (18.7, 25.6, 3.9, 3.5, "front", "honey"),
        (25.4, 25.2, 3.9, 3.5, "front", "amber"),
    ]

    # Rope segment definitions: X across the top face + 2 vertical drops biting down the front
    rope_segs_top = [
        (7.5, 3.2, 21.5, 13.0),
        (23.5, 3.2, 9.5, 13.0),
    ]
    rope_segs_front = [
        (9.5, 13.0, 9.5, 27.5),
        (21.5, 13.0, 21.5, 27.5),
    ]

    def min_rope_dist(fx, fy):
        d = 99.0
        for ax, ay, bx, by in rope_segs_top + rope_segs_front:
            d = min(d, dist_point_seg(fx, fy, ax, ay, bx, by))
        return d

    cell_owner = {}
    cell_shade = {}

    for y in range(2, 29):
        for x in range(2, 30):
            fx, fy = x + 0.5, y + 0.5

            # Slight pinch at rope wrap notches along the bale perimeter
            pinch_top_back = (y <= 3 and (abs(fx - 7.5) < 1.3 or abs(fx - 23.5) < 1.3))
            pinch_bottom = (y >= 27 and (abs(fx - 9.5) < 1.3 or abs(fx - 21.5) < 1.3))
            if pinch_top_back or pinch_bottom:
                continue

            # Rank candidate sponges; top-plane sponges take priority above the 3/4 ridge
            dists = []
            for idx, (cx, cy, rx, ry, plane, rkey) in enumerate(sponges):
                nd = math.hypot((fx - cx) / rx, (fy - cy) / ry)
                bias = -0.06 if (plane == "top" and fy < 13.2) else 0.0
                dists.append((nd + bias, nd, idx))
            dists.sort(key=lambda item: item[0])

            best_score, best_nd, best_idx = dists[0]
            second_score, _, second_idx = dists[1]

            # Outer boundary of the bale must follow the round contours of the outer sponges
            in_core = (4.2 <= fx <= 27.8) and (4.5 <= fy <= 26.5)
            if best_nd > 1.0 and not in_core:
                continue

            cx, cy, rx, ry, plane, rkey = sponges[best_idx]
            dx = (fx - cx) / max(rx, 1.0)
            dy = (fy - cy) / max(ry, 1.0)
            r2 = min(0.96, dx * dx + dy * dy)
            nz = math.sqrt(max(0.04, 1.0 - r2))

            # Top-left directional lighting on each round sponge dome
            light = (-0.55 * dx) + (-0.58 * dy) + (0.60 * nz)
            crevice_gap = second_score - best_score

            if plane == "top":
                # Bright sun-lit top plane
                if crevice_gap < 0.09:
                    shade = 1 if (fx > 18 or fy > 10) else 2
                elif light > 0.66:
                    shade = 5
                elif light > 0.42:
                    shade = 4
                elif light > 0.16:
                    shade = 3
                else:
                    shade = 2
            else:
                # Deeper-toned front face with global right/bottom falloff
                global_falloff = 0.14 * ((fx - 4.0) / 24.0) + 0.12 * ((fy - 13.0) / 15.0)
                lit_front = light - global_falloff
                _, _, _, _, other_plane, _ = sponges[second_idx]

                if other_plane == "top" and crevice_gap < 0.16:
                    # Crisp tuck shadow directly beneath the overhanging top-plane sponges
                    shade = 0 if fx > 16 else 1
                elif crevice_gap < 0.10:
                    shade = 0 if (lit_front < 0.25 or fx > 20) else 1
                elif lit_front > 0.58 and fx < 22:
                    shade = 4
                elif lit_front > 0.30:
                    shade = 3
                elif lit_front > 0.04:
                    shade = 2
                else:
                    shade = 1

            # Cinch indentation where tight ropes bite into the soft sponges
            rdist = min_rope_dist(fx, fy)
            if rdist < 2.0:
                shade = max(0 if plane == "front" else 1, shade - 1)

            # Stippled porous sponge surface micro-texture
            if rng.random() < 0.16 and shade >= 2 and crevice_gap >= 0.14:
                shade -= 1

            cell_owner[(x, y)] = best_idx
            cell_shade[(x, y)] = shade

    # Paint sponge pixels and outline outer silhouette with each sponge's own darkest ramp shade
    for (x, y), idx in cell_owner.items():
        rkey = sponges[idx][5]
        ramp = ramps[rkey]
        is_border = any((x + dx, y + dy) not in cell_owner for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            px[x, y] = ramp[0]
        else:
            px[x, y] = ramp[cell_shade[(x, y)]]

    # Stamp unmistakable dark sea-sponge holes (oscula craters + clustered smaller pores)
    big_holes_front = [
        (5, 15, 2, 2),
        (13, 15, 2, 2),
        (17, 15, 2, 1),
        (25, 15, 2, 2),
        (4, 20, 2, 2),
        (15, 19, 2, 2),
        (18, 21, 1, 2),
        (26, 20, 2, 2),
        (6, 25, 2, 1),
        (13, 25, 2, 2),
        (18, 25, 2, 2),
        (25, 25, 2, 1),
    ]
    for hx, hy, hw, hh in big_holes_front:
        for dy in range(hh):
            for dx in range(hw):
                if (hx + dx, hy + dy) in cell_owner:
                    core_col = PAL["wood"][1] if (dx == 0 and dy == 0 and hw == 2 and hh == 2) else PAL["yellow"][0]
                    px[hx + dx, hy + dy] = core_col
        # Catch light on lower-right lip of crater
        lip_pt = (hx + hw, hy + hh - 1)
        if lip_pt in cell_owner and cell_shade.get(lip_pt, 0) >= 1:
            rkey = sponges[cell_owner[lip_pt]][5]
            px[lip_pt[0], lip_pt[1]] = ramps[rkey][min(4, cell_shade[lip_pt] + 1)]

    top_holes = [
        (5, 5, 2, 1),
        (12, 5, 2, 1),
        (18, 5, 2, 1),
        (25, 5, 1, 1),
        (5, 9, 2, 1),
        (15, 11, 2, 1),
        (26, 9, 2, 1),
    ]
    for hx, hy, hw, hh in top_holes:
        for dy in range(hh):
            for dx in range(hw):
                if (hx + dx, hy + dy) in cell_owner:
                    px[hx + dx, hy + dy] = PAL["yellow"][0] if dx == 0 else PAL["yellow"][1]
        lip_pt = (hx + hw, hy)
        if lip_pt in cell_owner:
            px[lip_pt[0], lip_pt[1]] = PAL["yellow"][4]

    # Secondary small 1px sponge pores across front and top lobes
    pin_pores = [
        (7, 14), (3, 16), (6, 18), (12, 18), (15, 16), (19, 17), (24, 17), (27, 14),
        (7, 21), (12, 21), (14, 22), (17, 23), (24, 22), (28, 21),
        (4, 24), (8, 26), (11, 24), (16, 26), (20, 24), (24, 26), (27, 24),
        (8, 6), (15, 4), (21, 5), (4, 11), (12, 11), (18, 11), (24, 11),
    ]
    for px_x, px_y in pin_pores:
        if (px_x, px_y) in cell_owner:
            is_top = sponges[cell_owner[(px_x, px_y)]][4] == "top"
            px[px_x, px_y] = PAL["yellow"][1] if is_top else PAL["yellow"][0]

    # Draw two crossed twisted brown hemp ropes over the top face
    wood = PAL["wood"]
    for y in range(3, 14):
        for x in range(6, 26):
            if (x, y) not in cell_owner and y > 3:
                continue
            fx, fy = x + 0.5, y + 0.5
            d1 = dist_point_seg(fx, fy, *rope_segs_top[0])
            d2 = dist_point_seg(fx, fy, *rope_segs_top[1])
            d = min(d1, d2)
            if d <= 1.05:
                is_border = (x, y) not in cell_owner or y == 3
                if is_border:
                    px[x, y] = wood[0]
                else:
                    twist = (x + y) % 2
                    if d < 0.55:
                        px[x, y] = wood[6] if twist == 0 else wood[4]
                    else:
                        px[x, y] = wood[3] if twist == 0 else wood[1]

    # Back wrap tips where ropes bite over the rear edge
    for rx in (7, 8, 23, 24):
        set_px(px, w, h, rx, 3, wood[0] if rx in (8, 24) else wood[2])

    # Two vertical twisted ropes biting down the lumpy front face
    for rx_left in (9, 21):
        for y in range(13, 28):
            twist = y % 2
            falloff = 1 if (y > 23 or rx_left == 21) else 0
            if y in (13, 27):
                set_px(px, w, h, rx_left, y, wood[3 - falloff])
                set_px(px, w, h, rx_left + 1, y, wood[0])
            else:
                lit_idx = (5 if twist == 0 else 4) - falloff
                shd_idx = (2 if twist == 0 else 1)
                set_px(px, w, h, rx_left, y, wood[max(2, lit_idx)])
                set_px(px, w, h, rx_left + 1, y, wood[shd_idx])
            # Deep dark pinch line beside rope on front sponges
            if (rx_left - 1, y) in cell_owner and 14 <= y <= 26:
                rkey = sponges[cell_owner[(rx_left - 1, y)]][5]
                if y % 3 == 0:
                    px[rx_left - 1, y] = ramps[rkey][0]
            if (rx_left + 2, y) in cell_owner and 14 <= y <= 26:
                rkey = sponges[cell_owner[(rx_left + 2, y)]][5]
                px[rx_left + 2, y] = ramps[rkey][0]

    # Chunky central knot where the two ropes cross on the top face + short frayed rope tails
    knot_pixels = {
        (14, 7): wood[5], (15, 7): wood[6], (16, 7): wood[4], (17, 7): wood[1],
        (14, 8): wood[6], (15, 8): wood[4], (16, 8): wood[5], (17, 8): wood[1],
        (14, 9): wood[2], (15, 9): wood[3], (16, 9): wood[1], (17, 9): wood[0],
        # Loose frayed hemp ends
        (13, 9): wood[5], (12, 10): wood[6],
        (18, 9): wood[4], (19, 10): wood[5],
    }
    for (kx, ky), col in knot_pixels.items():
        set_px(px, w, h, kx, ky, col)

    return img


def draw_grounded_buoy():
    w, h = 16, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()

    cream = PAL["cream"]
    soil = PAL["soil"]
    red = PAL["red"]
    white = PAL["white"]
    steel = PAL["steel"]

    # 1. Grounded beach/harbor sand mound cradling the heavy buoy + bottom contact shadow
    sand_spans = {
        15: (1, 4),
        16: (1, 5),
        17: (1, 6),
        18: (1, 14),
        19: (1, 14),
        20: (1, 14),
        21: (1, 14),
        22: (1, 14),
        23: (1, 14),
        24: (1, 14),
        25: (1, 14),
        26: (1, 14),
        27: (1, 14),
        28: (2, 14),
        29: (3, 13),
        30: (4, 12),
    }
    sand_mask = set()
    for y, (x0, x1) in sand_spans.items():
        for x in range(x0, x1 + 1):
            sand_mask.add((x, y))

    for (x, y) in sand_mask:
        is_border = any((x + dx, y + dy) not in sand_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if y == 30:
            px[x, y] = soil[0]
        elif is_border:
            if y >= 28 or x >= 13:
                px[x, y] = soil[1]
            elif x <= 2 and y <= 21:
                px[x, y] = cream[1]
            else:
                px[x, y] = soil[2]
        else:
            # Top-left lit sand ridge fading down-right
            val = (14 - x) * 0.45 + (28 - y) * 0.65
            if val > 10.5:
                px[x, y] = cream[6]
            elif val > 8.2:
                px[x, y] = cream[5]
            elif val > 5.6:
                px[x, y] = cream[4]
            elif val > 3.2:
                px[x, y] = cream[3]
            else:
                px[x, y] = cream[2]

    # Subtle sand grain texture
    for gx, gy, gcol in [
        (2, 18, cream[6]), (3, 21, cream[5]), (2, 24, cream[2]),
        (11, 24, cream[4]), (12, 26, cream[1]), (4, 27, cream[2]),
    ]:
        if (gx, gy) in sand_mask:
            px[gx, gy] = gcol

    # 2. 3D ray-cast big barrel-shaped buoy lying horizontally on its side in 3/4 view
    alpha = math.radians(36.0)
    sin_a, cos_a = math.sin(alpha), math.cos(alpha)
    y_ref = 22.3

    p_front = (9.2, 0.0, 4.8)
    p_back = (5.2, 16.5, 4.8)
    ax_dx = p_back[0] - p_front[0]
    ax_dy = p_back[1] - p_front[1]
    length = math.hypot(ax_dx, ax_dy)
    ux, uy, uz = ax_dx / length, ax_dy / length, 0.0
    # Orthonormal radial basis perpendicular to horizontal barrel axis
    wx_side, wy_side, wz_side = uy, -ux, 0.0  # points right-and-slightly-back
    wx_up, wy_up, wz_up = 0.0, 0.0, 1.0

    vx, vy, vz = 0.0, cos_a, -sin_a
    v_dot_u = vx * ux + vy * uy + vz * uz

    lx, ly, lz = -0.60, -0.30, 0.74
    l_norm = math.hypot(lx, math.hypot(ly, lz))
    lx, ly, lz = lx / l_norm, ly / l_norm, lz / l_norm

    buoy_pixels = {}  # (x, y) -> (ramp_list, shade_idx)

    def barrel_radius(t_val):
        return 4.25 + 1.05 * math.sin(math.pi * max(0.0, min(1.0, t_val)))

    for y in range(3, 24):
        for x in range(1, 15):
            sx, sy = x + 0.5, y + 0.5
            ox = sx
            oy = (y_ref - sy) * sin_a
            oz = (y_ref - sy) * cos_a

            hit_kind = None
            hit_t = 0.0
            hit_rs = 0.0
            hit_ru = 0.0

            # Check front circular drum bulkhead (t = 0 plane) first
            rel0_x = ox - p_front[0]
            rel0_y = oy - p_front[1]
            rel0_z = oz - p_front[2]
            s_cap = -(rel0_x * ux + rel0_y * uy + rel0_z * uz) / v_dot_u
            cx_p = ox + s_cap * vx - p_front[0]
            cy_p = oy + s_cap * vy - p_front[1]
            cz_p = oz + s_cap * vz - p_front[2]
            rs_cap = cx_p * wx_side + cy_p * wy_side + cz_p * wz_side
            ru_cap = cx_p * wx_up + cy_p * wy_up + cz_p * wz_up
            r_cap = math.hypot(rs_cap, ru_cap)

            if r_cap <= barrel_radius(0.0):
                hit_kind = "cap"
                hit_rs, hit_ru = rs_cap, ru_cap
            else:
                # March orthographic ray onto curved barrel wall
                s_cur = -14.0
                while s_cur <= 22.0:
                    px_3d = ox + s_cur * vx - p_front[0]
                    py_3d = oy + s_cur * vy - p_front[1]
                    pz_3d = oz + s_cur * vz - p_front[2]
                    proj = px_3d * ux + py_3d * uy + pz_3d * uz
                    if 0.0 <= proj <= length:
                        t_cur = proj / length
                        rs = px_3d * wx_side + py_3d * wy_side + pz_3d * wz_side
                        ru = px_3d * wx_up + py_3d * wy_up + pz_3d * wz_up
                        if math.hypot(rs, ru) <= barrel_radius(t_cur):
                            # Binary refine surface hit
                            lo, hi = s_cur - 0.06, s_cur
                            for _ in range(5):
                                mid = 0.5 * (lo + hi)
                                mx = ox + mid * vx - p_front[0]
                                my = oy + mid * vy - p_front[1]
                                mz = oz + mid * vz - p_front[2]
                                mp = mx * ux + my * uy + mz * uz
                                mt = max(0.0, min(1.0, mp / length))
                                mrs = mx * wx_side + my * wy_side
                                mru = mz
                                if (0.0 <= mp <= length) and (math.hypot(mrs, mru) <= barrel_radius(mt)):
                                    hi = mid
                                else:
                                    lo = mid
                            fx_3d = ox + hi * vx - p_front[0]
                            fy_3d = oy + hi * vy - p_front[1]
                            fz_3d = oz + hi * vz - p_front[2]
                            hit_t = max(0.0, min(1.0, (fx_3d * ux + fy_3d * uy) / length))
                            hit_rs = fx_3d * wx_side + fy_3d * wy_side
                            hit_ru = fz_3d
                            hit_kind = "wall"
                            break
                    s_cur += 0.06

            if hit_kind == "cap":
                r_norm = math.hypot(hit_rs, hit_ru) / barrel_radius(0.0)
                if r_norm >= 0.72:
                    # Raised steel chime rim around front circular end-face
                    rim_lit = (-0.65 * hit_rs + 0.75 * hit_ru) / max(0.1, barrel_radius(0.0))
                    if rim_lit > 0.45:
                        buoy_pixels[(x, y)] = (steel, 5)
                    elif rim_lit > 0.05:
                        buoy_pixels[(x, y)] = (steel, 3)
                    else:
                        buoy_pixels[(x, y)] = (steel, 1)
                else:
                    # Recessed painted iron drum bulkhead (cast shadow under top-left rim)
                    inner_diag = (-hit_rs + hit_ru) / barrel_radius(0.0)
                    if inner_diag > 0.28:
                        buoy_pixels[(x, y)] = (red, 0)
                    elif inner_diag > -0.22:
                        buoy_pixels[(x, y)] = (red, 2)
                    else:
                        buoy_pixels[(x, y)] = (red, 3)

            elif hit_kind == "wall":
                r_len = max(0.001, math.hypot(hit_rs, hit_ru))
                nx = (hit_rs / r_len) * wx_side + (hit_ru / r_len) * wx_up
                ny = (hit_rs / r_len) * wy_side + (hit_ru / r_len) * wy_up
                nz = (hit_rs / r_len) * wz_side + (hit_ru / r_len) * wz_up
                ndotl = nx * lx + ny * ly + nz * lz

                # Alternating red & white girth bands + steel end hoops
                if hit_t <= 0.06 or hit_t >= 0.94:
                    mat = steel
                    if ndotl > 0.68:
                        sh = 5
                    elif ndotl > 0.35:
                        sh = 4
                    elif ndotl > 0.05:
                        sh = 3
                    else:
                        sh = 1
                elif (0.06 < hit_t <= 0.30) or (0.54 < hit_t <= 0.76):
                    mat = red
                    if ndotl > 0.76:
                        sh = 5
                    elif ndotl > 0.48:
                        sh = 4
                    elif ndotl > 0.16:
                        sh = 3
                    elif ndotl > -0.14:
                        sh = 2
                    else:
                        sh = 1
                else:
                    mat = white
                    if ndotl > 0.74:
                        sh = 6
                    elif ndotl > 0.45:
                        sh = 5
                    elif ndotl > 0.16:
                        sh = 4
                    elif ndotl > -0.12:
                        sh = 3
                    else:
                        sh = 1

                buoy_pixels[(x, y)] = (mat, sh)

    # Wet depression trough shadow in the sand hugging the grounded buoy belly
    for (sx, sy) in list(sand_mask):
        if (sx, sy) in buoy_pixels or sy == 30:
            continue
        near_hull = False
        very_near = False
        for oy_off in (-2, -1, 0):
            for ox_off in (-1, 0, 1):
                if (sx + ox_off, sy + oy_off) in buoy_pixels:
                    near_hull = True
                    if oy_off >= -1 and abs(ox_off) <= 1:
                        very_near = True
        if very_near and sy >= 18:
            px[sx, sy] = soil[1]
        elif near_hull and sy >= 19:
            px[sx, sy] = soil[2] if sx >= 6 else cream[1]

    # Render buoy pixels with per-material dark outlines (red[0], white[0], steel[0])
    for (bx, by), (mat, sh) in buoy_pixels.items():
        is_silhouette = any((bx + dx, by + dy) not in buoy_pixels for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_silhouette:
            px[bx, by] = mat[0]
        else:
            px[bx, by] = mat[sh]

    # Central steel mooring shackle boss on the front drum bulkhead
    boss_pixels = {
        (8, 18): steel[0], (9, 18): steel[6], (10, 18): steel[3],
        (8, 19): steel[1], (9, 19): steel[4], (10, 19): steel[0],
    }
    for (mx, my), col in boss_pixels.items():
        set_px(px, w, h, mx, my, col)

    # 3. Prominent forged iron ring mounted on top of the buoy spine (with open 2x2 through-hole)
    ring_pixels = {
        # Upper arch of ring
        (7, 2): steel[0], (8, 2): steel[6], (9, 2): steel[4], (10, 2): steel[0],
        (6, 3): steel[0], (7, 3): steel[6], (8, 3): steel[1], (9, 3): steel[1], (10, 3): steel[4], (11, 3): steel[0],
        # Sides flanking open 2x2 hole at (8..9, 4..5)
        (6, 4): steel[0], (7, 4): steel[4], (10, 4): steel[3], (11, 4): steel[0],
        (6, 5): steel[0], (7, 5): steel[3], (10, 5): steel[2], (11, 5): steel[0],
        # Welded saddle bracket bolted directly onto the upper barrel spine
        (6, 6): steel[0], (7, 6): steel[5], (8, 6): steel[4], (9, 6): steel[2], (10, 6): steel[1], (11, 6): steel[0],
        (7, 7): steel[0], (8, 7): steel[5], (9, 7): steel[3], (10, 7): steel[2], (11, 7): steel[0],
        (8, 8): steel[0], (9, 8): steel[3], (10, 8): steel[1], (11, 8): steel[0],
        (9, 9): steel[0], (10, 9): steel[0],
    }
    for (rx, ry), col in ring_pixels.items():
        set_px(px, w, h, rx, ry, col)
    # Guarantee the 2x2 ring center hole stays completely open/transparent
    for hx in (8, 9):
        for hy in (4, 5):
            set_px(px, w, h, hx, hy, TRANSPARENT)

    # 4. Heavy iron anchor chain trailing off from the front shackle across the sand
    chain_shadow = [
        (9, 21), (8, 23), (6, 25), (9, 28), (10, 29), (12, 29),
    ]
    for cx_s, cy_s in chain_shadow:
        if (cx_s, cy_s) in sand_mask:
            px[cx_s, cy_s] = soil[1]

    chain_pixels = {
        # Link 1 dropping from shackle
        (8, 20): steel[5], (9, 20): steel[1], (10, 20): steel[0],
        (7, 21): steel[0], (8, 21): steel[3],
        # Link 2 open loop on sand (center (6, 22) shows dark sand inside link)
        (6, 21): steel[5],
        (5, 22): steel[6], (6, 22): soil[1], (7, 22): steel[2], (8, 22): steel[0],
        (5, 23): steel[0], (6, 23): steel[3], (7, 23): steel[0],
        # Link 3 connecting turn
        (4, 24): steel[5], (5, 24): steel[3], (6, 24): steel[0],
        (4, 25): steel[0], (5, 25): steel[4],
        # Link 4 open horizontal loop on foreground sand
        (6, 26): steel[6], (7, 26): steel[4], (8, 26): steel[0],
        (5, 27): steel[5], (6, 27): cream[1], (7, 27): soil[1], (8, 27): steel[2],
        (6, 28): steel[0], (7, 28): steel[3], (8, 28): steel[0],
        # Link 5 trailing off right
        (9, 27): steel[5], (10, 27): steel[4], (11, 27): steel[0],
        (9, 28): steel[0], (10, 28): steel[2], (11, 28): soil[1], (12, 28): steel[4], (13, 28): steel[0],
        (11, 29): steel[0], (12, 29): steel[2], (13, 29): steel[0],
    }
    for (cx_p, cy_p), col in chain_pixels.items():
        set_px(px, w, h, cx_p, cy_p, col)

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-sponge-bale", (32, 32), draw_sponge_bale()),
        ("fa-harbor-grounded-buoy", (16, 32), draw_grounded_buoy()),
    ]

    for sprite_id, expected_size, image in sprites:
        validate_sprite(image, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        image.save(out_path, format="PNG")


if __name__ == "__main__":
    main()