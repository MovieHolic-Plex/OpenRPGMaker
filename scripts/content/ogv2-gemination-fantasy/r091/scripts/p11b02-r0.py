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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {
    (c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp
}


def s_dist(x, y, cx, cy, au, bv, shear=-0.24):
    u = x - cx
    v = (y - cy) - shear * u
    return math.hypot(u / au, v / bv)


def has_outside_neighbor(px, mask, w, h):
    x, y = px
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def has_neighbor_in(px, target_mask):
    x, y = px
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) in target_mask:
            return True
    return False


def draw_tipped_copper_bath():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    copper = PAL["orange"]
    brass = PAL["yellow"]
    water = PAL["glass"]
    shadow = PAL["asphalt"]

    # 1. Ground contact shadow under the tipped tub, rear foot, and left ring
    shadow_core = set()
    shadow_soft = set()
    for y in range(13, 26):
        for x in range(2, 28):
            d_main = s_dist(x, y, 14.2, 18.2, 8.8, 3.6, shear=-0.22)
            if d_main <= 0.85:
                shadow_core.add((x, y))
            elif d_main <= 1.05:
                shadow_soft.add((x, y))
    for pt in ((3, 15), (4, 15), (5, 15), (5, 23), (6, 23), (7, 23)):
        shadow_soft.add(pt)

    for x, y in shadow_soft:
        draw.point((x, y), fill=shadow[1])
    for x, y in shadow_core:
        draw.point((x, y), fill=shadow[0])

    # 2. Spilled water puddle on the ground in front of the lower rim
    puddle_mask = set()
    for y in range(21, 30):
        for x in range(10, 29):
            d1 = math.hypot((x - 18.8) / 6.6, (y - 25.8) / 2.7)
            d2 = math.hypot((x - 13.8) / 3.3, (y - 26.6) / 1.7)
            d3 = math.hypot((x - 24.0) / 3.4, (y - 26.4) / 1.8)
            if min(d1, d2, d3) <= 1.0:
                puddle_mask.add((x, y))

    for x, y in puddle_mask:
        if has_outside_neighbor((x, y), puddle_mask, w, h):
            col = water[0] if (y >= 27 and x >= 19) else water[1]
        else:
            if y <= 23:
                col = water[2]
            elif y == 24:
                col = water[3] if x < 22 else water[2]
            elif y == 25:
                col = water[4]
            else:
                col = water[5] if x <= 21 else water[4]
        draw.point((x, y), fill=col)

    # Specular water highlights and small separate splash droplets
    for x, y in ((15, 25), (16, 25), (17, 25), (18, 25), (13, 26), (22, 26), (23, 26)):
        if (x, y) in puddle_mask:
            draw.point((x, y), fill=water[6])

    drop1 = {
        (8, 26): water[1], (9, 26): water[1],
        (7, 27): water[1], (8, 27): water[6], (9, 27): water[4], (10, 27): water[1],
        (8, 28): water[1], (9, 28): water[0],
    }
    drop2 = {
        (28, 24): water[1], (29, 24): water[1],
        (28, 25): water[5], (29, 25): water[6], (30, 25): water[1],
        (28, 26): water[1], (29, 26): water[0],
    }
    for pt, col in drop1.items():
        draw.point(pt, fill=col)
    for pt, col in drop2.items():
        draw.point(pt, fill=col)

    # 3. Two stubby brass feet sticking out behind the flat rear base (back-left)
    foot1_pixels = {
        (3, 11): brass[0], (4, 11): brass[0], (5, 11): brass[0],
        (2, 12): brass[0], (3, 12): brass[4], (4, 12): brass[3], (5, 12): brass[2],
        (2, 13): brass[0], (3, 13): brass[3], (4, 13): brass[2], (5, 13): brass[1],
        (3, 14): brass[0], (4, 14): brass[0], (5, 14): brass[0],
    }
    foot2_pixels = {
        (8, 4): brass[0], (9, 4): brass[0], (10, 4): brass[0],
        (7, 5): brass[0], (8, 5): brass[4], (9, 5): brass[3], (10, 5): brass[2], (11, 5): brass[0],
        (7, 6): brass[0], (8, 6): brass[3], (9, 6): brass[2], (10, 6): brass[1], (11, 6): brass[0],
        (8, 7): brass[2], (9, 7): brass[1], (10, 7): brass[1],
    }
    for pt, col in foot1_pixels.items():
        draw.point(pt, fill=col)
    for pt, col in foot2_pixels.items():
        draw.point(pt, fill=col)

    # 4. Angled 3/4 oval copper baby bath lying tipped on its long side
    cx_b, cy_b, au_b, bv_b = 13.2, 10.6, 7.4, 4.6
    cx_n, cy_n, au_n, bv_n = 17.2, 15.6, 9.3, 5.7
    cx_r, cy_r, au_r, bv_r = 17.5, 16.0, 10.2, 6.4
    cx_c, cy_c, au_c, bv_c = 17.6, 16.1, 7.5, 4.0
    shear = -0.24

    barrel_mask = set()
    barrel_info = {}
    steps = 48
    for y in range(h):
        for x in range(w):
            best_t = -1.0
            best_un, best_vn = 0.0, 0.0
            for k in range(steps + 1):
                t = k / float(steps)
                cx = cx_b + t * (cx_n - cx_b)
                cy = cy_b + t * (cy_n - cy_b)
                au = au_b + t * (au_n - au_b)
                bv = bv_b + t * (bv_n - bv_b)
                u = x - cx
                v = (y - cy) - shear * u
                d = math.hypot(u / au, v / bv)
                if d <= 1.0:
                    best_t = t
                    best_un = u / au
                    best_vn = v / bv
            if best_t >= 0.0:
                barrel_mask.add((x, y))
                barrel_info[(x, y)] = (best_t, best_un, best_vn)

    rim_outer_mask = set()
    cavity_mask = set()
    for y in range(h):
        for x in range(w):
            if s_dist(x, y, cx_r, cy_r, au_r, bv_r, shear) <= 1.0:
                rim_outer_mask.add((x, y))
            if s_dist(x, y, cx_c, cy_c, au_c, bv_c, shear) <= 1.0:
                cavity_mask.add((x, y))

    tub_mask = barrel_mask | rim_outer_mask
    rim_ring_mask = rim_outer_mask - cavity_mask

    # 4A. Render outer copper barrel (top and side walls)
    for x, y in barrel_mask - rim_outer_mask:
        if has_outside_neighbor((x, y), tub_mask, w, h):
            draw.point((x, y), fill=copper[0])
            continue

        t, un, vn = barrel_info[(x, y)]
        light = -0.46 * un - 0.89 * vn

        if light > 0.80:
            idx = 5
        elif light > 0.56:
            idx = 4
        elif light > 0.24:
            idx = 3
        elif light > -0.10:
            idx = 2
        else:
            idx = 1

        # Crimped rear bottom seam highlight and stamped mid-body copper bead
        if t < 0.14:
            idx = min(5, idx + 1)
        elif 0.36 <= t < 0.46:
            idx = max(1, idx - 1)
        elif 0.46 <= t <= 0.57:
            idx = min(5, idx + 1)

        # Neck crease directly behind the rolled front rim
        if has_neighbor_in((x, y), rim_outer_mask):
            idx = 2 if light > 0.25 else 1

        draw.point((x, y), fill=copper[idx])

    # 4B. Render plump bright rolled copper rim around the open mouth
    for x, y in rim_ring_mask:
        if has_outside_neighbor((x, y), tub_mask, w, h):
            draw.point((x, y), fill=copper[0])
            continue

        u = x - cx_r
        v = (y - cy_r) - shear * u
        un = u / au_r
        vn = v / bv_r
        light = -0.45 * un - 0.89 * vn

        if light > 0.50:
            idx = 5
        elif light > -0.15:
            idx = 4
        elif light > -0.65:
            idx = 3
        else:
            idx = 2
        draw.point((x, y), fill=copper[idx])

    # 4C. Render concave hollow copper interior facing the viewer at an angle
    for x, y in cavity_mask:
        u = x - cx_c
        v = (y - cy_c) - shear * u
        un = u / au_c
        vn = v / bv_c

        # Overhang shadow cast by the upper-left rolled rim, lit lower-right bowl
        near_top_left_rim = ((x, y - 1) in rim_ring_mask) or ((x - 1, y) in rim_ring_mask)
        near_bot_right_rim = ((x, y + 1) in rim_ring_mask) or ((x + 1, y) in rim_ring_mask)
        d_inner_base = s_dist(x, y, 16.0, 15.0, 5.1, 2.7, shear)

        if near_top_left_rim and (vn < 0.25 or un < -0.15):
            idx = 0
        elif vn < -0.38 or (un < -0.48 and vn < 0.15):
            idx = 1
        elif 0.88 <= d_inner_base <= 1.06:
            # Subtle inner flat-bottom seam inside the hollow basin
            idx = 1 if (vn < 0.1) else 2
        elif d_inner_base < 0.88:
            # Flat oval bottom plate inside the basin
            inner_l = 0.35 * un + 0.75 * vn
            if inner_l < -0.15:
                idx = 1
            elif inner_l < 0.28:
                idx = 2
            else:
                idx = 3
        else:
            # Curved lower-right inner wall catching top-left light
            if near_bot_right_rim:
                idx = 2
            elif un > 0.15 and vn > 0.05:
                idx = 4 if (0.25 <= un <= 0.72 and 0.15 <= vn <= 0.65) else 3
            else:
                idx = 3 if (vn > 0.1) else 2

        draw.point((x, y), fill=copper[idx])

    # 4D. Small pool of leftover water inside the lowest lip spilling over
    residual_water = {
        (15, 19): water[5], (16, 19): water[6], (17, 19): water[6], (18, 19): water[5], (19, 19): water[4],
        (16, 20): water[3], (17, 20): water[4], (18, 20): water[4], (19, 20): water[3],
        (17, 21): water[4], (18, 21): water[5],
        (17, 22): water[3], (18, 22): water[6], (19, 22): water[2],
    }
    for pt, col in residual_water.items():
        draw.point(pt, fill=col)

    # 5. Two plain brass ring handles hanging at the left and right ends
    left_ring = {
        (6, 17): brass[0], (7, 17): brass[0],
        (5, 18): brass[0], (6, 18): brass[4], (7, 18): brass[3], (8, 18): brass[0],
        (4, 19): brass[0], (5, 19): brass[4], (6, 19): brass[0], (7, 19): brass[3], (8, 19): brass[0],
        (4, 20): brass[0], (5, 20): brass[3],                    (7, 20): brass[2], (8, 20): brass[0],
        (4, 21): brass[0], (5, 21): brass[2], (6, 21): brass[3], (7, 21): brass[1], (8, 21): brass[0],
        (5, 22): brass[0], (6, 22): brass[0], (7, 22): brass[0],
    }
    for pt, col in left_ring.items():
        draw.point(pt, fill=col)
    if (6, 20) not in tub_mask:
        img.putpixel((6, 20), (0, 0, 0, 0))

    right_ring = {
        (27, 13): brass[0], (28, 13): brass[0],
        (26, 14): brass[0], (27, 14): brass[4], (28, 14): brass[3], (29, 14): brass[0],
        (26, 15): brass[0], (27, 15): brass[4], (28, 15): brass[0], (29, 15): brass[3], (30, 15): brass[0],
        (26, 16): brass[0], (27, 16): brass[3],                     (29, 16): brass[2], (30, 16): brass[0],
        (26, 17): brass[0], (27, 17): brass[2], (28, 17): brass[3], (29, 17): brass[1], (30, 17): brass[0],
        (27, 18): brass[0], (28, 18): brass[0], (29, 18): brass[0],
    }
    for pt, col in right_ring.items():
        draw.point(pt, fill=col)
    if (28, 16) not in tub_mask:
        img.putpixel((28, 16), (0, 0, 0, 0))

    return img


def draw_iron_waffle_stack():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    shadow = PAL["asphalt"]

    cmap = {
        ".": None,
        "s": shadow[0],
        "S": shadow[1],
        "0": kuro[0],
        "1": kuro[1],
        "2": kuro[2],
        "3": kuro[3],
        "4": kuro[4],
        "5": kuro[5],
        "6": kuro[6],
        "7": kuro[7],
    }

    # Exact 32x16 layout: 3 offset round scalloped cast-iron waffle plates,
    # 3 short handles with hanging eyelets, and a 6-petal flower + square grid
    # pattern in lighter grey on the top plate.
    rows = [
        "..........00000.00000...........",
        "........006766505655400.........",
        ".......06506665056650440.00000..",
        "......0600060606060500045665150.",
        "....007066565676765656504221110.",
        "...050606050607170605050400000..",
        ".00050605656567676565540300.....",
        "0616540500050605060500030430....",
        "0211243055055640465404304300000.",
        ".0000541555156505541443144554140",
        ".Sss0554010501050104010443221110",
        "....015551555055414430443100000.",
        ".....s01050105010401044310ssssS.",
        "......Ss05541554044414430s......",
        "........s010s010s010s010s.......",
        ".........SssSsssSsssSssS........",
    ]

    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"Row {y} length mismatch: {len(row)}")
        for x, ch in enumerate(row):
            col = cmap[ch]
            if col is not None:
                draw.point((x, y), fill=col)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tipped-copper-bath", (32, 32), draw_tipped_copper_bath()),
        ("fa-iron-waffle-stack", (32, 16), draw_iron_waffle_stack()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()