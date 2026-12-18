import math
import os
import pathlib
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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        set_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        set_px(img, x, y, color)


def composite_opaque(dst, src):
    w, h = dst.size
    sp = src.load()
    dp = dst.load()
    for y in range(h):
        for x in range(w):
            c = sp[x, y]
            if c[3] == 255:
                dp[x, y] = c


def fill_ellipse_shadow(img, cx, cy, rx_out, ry_out, rx_in, ry_in):
    w, h = img.size
    outer_c = PAL["pavement"][0]
    inner_c = PAL["ink"][0]
    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = y - cy
            if rx_out > 0 and ry_out > 0:
                d_out = (dx / rx_out) ** 2 + (dy / ry_out) ** 2
                if d_out <= 1.0:
                    set_px(img, x, y, outer_c)
            if rx_in > 0 and ry_in > 0:
                d_in = (dx / rx_in) ** 2 + (dy / ry_in) ** 2
                if d_in <= 1.0:
                    set_px(img, x, y, inner_c)


def is_mask_boundary(mask, x, y):
    if (x, y) not in mask:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def add_outer_outline(img, mask, outline_color):
    for x, y in list(mask):
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mask:
                w, h = img.size
                if 0 <= nx < w and 0 <= ny < h and img.getpixel((nx, ny))[3] == 0:
                    set_px(img, nx, ny, outline_color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Invalid alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"RGB {(r, g, b)} not in locked palette at pixel index {idx}")


# ---------------------------------------------------------------------------
# Sprite 1: fa-elven-chestnut-water-cooler (32x32)
# ---------------------------------------------------------------------------
def build_chestnut_water_cooler():
    random.seed(101)
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cha = PAL["cha"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    steel = PAL["steel"]
    glass = PAL["glass"]

    # 1. Soft opaque contact shadow under cradle feet and chestnut base
    fill_ellipse_shadow(img, 15.5, 28.2, 11.8, 2.2, 8.8, 1.4)

    # 2. Back loop and rear stub feet of the pale wooden cradle (3/4 depth)
    back_cradle = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bc_mask = set()
    for y in range(12, 17):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.5
            dy = (y - 15.0) / 3.2
            if 0.62 <= dx * dx + dy * dy <= 1.05:
                bc_mask.add((x, y))
    for fx0, fx1 in ((6, 8), (23, 25)):
        for y in range(24, 27):
            for x in range(fx0, fx1 + 1):
                bc_mask.add((x, y))
    for x, y in bc_mask:
        if is_mask_boundary(bc_mask, x, y):
            set_px(back_cradle, x, y, cream[0])
        else:
            shade = cream[3] if x < 15 else cream[2]
            if y <= 13:
                shade = cream[4] if x < 16 else cream[3]
            set_px(back_cradle, x, y, shade)
    composite_opaque(img, back_cradle)

    # 3. Glossy point-up chestnut water barrel + wide matte tan base patch
    barrel = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    row_spans = {
        1: (15, 16),
        2: (14, 17),
        3: (14, 17),
        4: (13, 18),
        5: (11, 20),
        6: (9, 22),
        7: (8, 23),
        8: (7, 24),
        9: (6, 25),
        10: (6, 25),
        11: (5, 26),
        12: (5, 26),
        13: (5, 26),
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (6, 25),
        18: (6, 25),
        19: (7, 24),
        20: (7, 24),
        21: (8, 23),
        22: (9, 22),
        23: (10, 21),
        24: (12, 19),
        25: (13, 18),
    }
    chestnut_mask = set()
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            chestnut_mask.add((x, y))

    def patch_top_y(x):
        u = max(-1.0, min(1.0, (x - 15.5) / 10.5))
        return int(round(15.3 + 2.2 * math.sqrt(max(0.0, 1.0 - u * u))))

    def lid_seam_y(x):
        u = max(-1.0, min(1.0, (x - 15.5) / 8.0))
        return int(round(6.6 + 2.4 * math.sqrt(max(0.0, 1.0 - u * u))))

    for x, y in sorted(chestnut_mask):
        in_patch = y >= patch_top_y(x)
        if is_mask_boundary(chestnut_mask, x, y):
            set_px(barrel, x, y, cedar[0] if in_patch else cha[0])
            continue

        # Normalized 3D chestnut normal for top-left directional light
        x0, x1 = row_spans[y]
        half_w = max(1.0, (x1 - x0) / 2.0)
        nx = (x - 15.5) / (half_w + 1.2)
        ny = (y - 13.5) / 11.5
        nz = math.sqrt(max(0.08, 1.0 - min(0.92, nx * nx * 0.78 + ny * ny * 0.65)))
        light = -0.58 * nx - 0.56 * ny + 0.59 * nz

        if in_patch:
            # Wide matte tan base patch (cedar ramp)
            if y == patch_top_y(x):
                set_px(barrel, x, y, cedar[1] if x > 18 else cedar[2])
            else:
                if light > 0.52:
                    idx = 6
                elif light > 0.34:
                    idx = 5
                elif light > 0.14:
                    idx = 4
                elif light > -0.06:
                    idx = 3
                else:
                    idx = 2
                # Subtle matte hilum pore stippling
                if (x * 5 + y * 3) % 7 == 0 and idx >= 3:
                    idx -= 1
                elif (x * 3 + y * 7) % 11 == 0 and idx <= 5 and x < 18:
                    idx += 1
                set_px(barrel, x, y, cedar[idx])
        else:
            # Glossy chestnut shell (cha ramp) + meridian rib striations
            meridian = nx * (1.0 + 0.3 * abs(ny))
            rib = math.sin(meridian * 9.5) * 0.06
            val = light + rib
            if val > 0.68:
                idx = 7
            elif val > 0.50:
                idx = 6
            elif val > 0.32:
                idx = 5
            elif val > 0.14:
                idx = 4
            elif val > -0.04:
                idx = 3
            elif val > -0.22:
                idx = 2
            else:
                idx = 1

            # 3/4 top-down removable chestnut cap seam
            sy = lid_seam_y(x)
            if 8 <= x <= 23 and y == sy:
                idx = 1 if x > 15 else 2
            elif 9 <= x <= 22 and y == sy + 1:
                idx = min(7, idx + 1)

            set_px(barrel, x, y, cha[idx])

    # Crisp pointed tuft tip & high-gloss specular highlights on upper-left dome
    set_px(barrel, 15, 2, cha[7])
    set_px(barrel, 16, 2, cha[5])
    set_px(barrel, 15, 3, cha[6])
    for gx, gy in ((11, 6), (10, 7), (9, 10), (9, 11), (10, 10), (10, 11), (8, 12), (9, 12)):
        set_px(barrel, gx, gy, cha[7])
    for px, py in ((10, 10), (9, 11), (8, 14)):
        set_px(barrel, px, py, cream[6])

    composite_opaque(img, barrel)

    # 4. Front & side arms of the pale wooden cradle (cream ramp)
    cradle = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    c_mask = set()
    # Sculpted left and right vertical brackets with 3/4 top bevels and flared feet
    left_arm_rows = {
        14: (3, 6),
        15: (3, 7),
        16: (3, 7),
        17: (4, 7),
        18: (4, 7),
        19: (4, 7),
        20: (4, 8),
        21: (5, 8),
        22: (5, 9),
        23: (5, 10),
        24: (5, 11),
        25: (4, 12),
        26: (4, 9),
        27: (4, 8),
        28: (4, 8),
        29: (5, 7),
    }
    for y, (lx0, lx1) in left_arm_rows.items():
        for x in range(lx0, lx1 + 1):
            c_mask.add((x, y))
            c_mask.add((31 - x, y))

    # Low curved front cradle saddle crossbar sitting below the wide tan base patch
    for x in range(8, 24):
        dip = 1 if 12 <= x <= 19 else 0
        for y in range(24 + dip, 27 + dip):
            c_mask.add((x, y))

    for x, y in sorted(c_mask):
        if is_mask_boundary(c_mask, x, y):
            set_px(cradle, x, y, cream[0])
            continue
        # 3/4 top plane of side cradle posts and upper ledge of crossbar
        if y == 15 and (x <= 6 or x >= 25):
            set_px(cradle, x, y, cream[6] if x < 16 else cream[5])
        elif (x, y - 2) not in c_mask and y >= 24:
            set_px(cradle, x, y, cream[5] if x < 17 else cream[4])
        else:
            if x <= 8:
                idx = 5 if x <= 5 else 4
                if y >= 26:
                    idx -= 1
            elif x >= 23:
                idx = 3 if x <= 25 else 2
                if y >= 26:
                    idx = max(1, idx - 1)
            else:
                idx = 4 if x < 15 else (3 if x < 20 else 2)
            set_px(cradle, x, y, cream[idx])

    composite_opaque(img, cradle)

    # 5. Short silver tap facing forward (steel ramp) mounted on front center
    # Subtle drop shadow cast onto tan base patch
    set_px(img, 18, 21, cedar[1])
    set_px(img, 18, 22, cedar[1])
    set_px(img, 17, 23, cedar[1])

    tap = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # T-bar valve lever seen in 3/4 top-down (y=17..18, x=13..18)
    hline(tap, 13, 18, 16, steel[0])
    set_px(tap, 13, 17, steel[0])
    set_px(tap, 14, 17, steel[6])
    set_px(tap, 15, 17, steel[6])
    set_px(tap, 16, 17, steel[5])
    set_px(tap, 17, 17, steel[4])
    set_px(tap, 18, 17, steel[0])

    set_px(tap, 13, 18, steel[0])
    set_px(tap, 14, 18, steel[2])
    set_px(tap, 15, 18, steel[5])
    set_px(tap, 16, 18, steel[3])
    set_px(tap, 17, 18, steel[1])
    set_px(tap, 18, 18, steel[0])

    # Escutcheon collar & forward-projecting short spout (y=19..24)
    for x, c in ((13, steel[0]), (14, steel[5]), (15, steel[6]), (16, steel[4]), (17, steel[2]), (18, steel[0])):
        set_px(tap, x, 19, c)
    for x, c in ((13, steel[0]), (14, steel[4]), (15, steel[6]), (16, steel[5]), (17, steel[2]), (18, steel[0])):
        set_px(tap, x, 20, c)
    for x, c in ((13, steel[0]), (14, steel[2]), (15, steel[6]), (16, steel[4]), (17, steel[1]), (18, steel[0])):
        set_px(tap, x, 21, c)
    for x, c in ((14, steel[0]), (15, steel[5]), (16, steel[3]), (17, steel[0])):
        set_px(tap, x, 22, c)
    for x, c in ((14, steel[0]), (15, steel[4]), (16, steel[2]), (17, steel[0])):
        set_px(tap, x, 23, c)
    set_px(tap, 14, 24, steel[0])
    set_px(tap, 15, 24, glass[5])
    set_px(tap, 16, 24, steel[1])
    set_px(tap, 17, 24, steel[0])

    composite_opaque(img, tap)
    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-elven-silverleaf-pedal-cart (48x32)
# ---------------------------------------------------------------------------
def draw_leaf_wheel(w, h, cx, cy, r_outer, r_rim_in, top_thickness=2, detailed_veins=True):
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ibushi = PAL["ibushi"]
    midori = PAL["midori"]

    # 3/4 top tire arc shifted slightly up to show cylindrical wheel thickness
    mask = set()
    face_mask = set()
    for y in range(h):
        for x in range(w):
            d_face = math.hypot(x - cx, y - cy)
            d_top = math.hypot(x - cx, y - (cy - top_thickness))
            if d_face <= r_outer:
                mask.add((x, y))
                face_mask.add((x, y))
            elif y <= cy and d_top <= r_outer - 0.15:
                mask.add((x, y))

    for x, y in sorted(mask):
        if is_mask_boundary(mask, x, y):
            set_px(layer, x, y, ibushi[0])
            continue

        if (x, y) not in face_mask:
            # Visible 3/4 top tire tread plane
            set_px(layer, x, y, ibushi[7] if x <= cx + 1 else ibushi[5])
            continue

        dx = x - cx
        dy = y - cy
        dist = math.hypot(dx, dy)
        if dist >= r_outer - 0.95 and (x, y - 1) not in face_mask:
            # Front-top rim bevel highlight separating top plane from wheel face
            set_px(layer, x, y, ibushi[6] if dx <= 1.5 else ibushi[4])
        elif dist >= r_rim_in:
            # Silverwood circular rim
            ang_light = (-0.65 * dx - 0.65 * dy) / max(1.0, dist)
            if ang_light > 0.45:
                c = ibushi[7]
            elif ang_light > 0.10:
                c = ibushi[6]
            elif ang_light > -0.25:
                c = ibushi[5]
            else:
                c = ibushi[3]
            set_px(layer, x, y, c)
        elif dist >= r_rim_in - 0.75:
            # Inner rim recess outline
            set_px(layer, x, y, midori[0] if (dx + dy > 0) else ibushi[2])
        else:
            # Leaf-veined wheel interior disc
            if detailed_veins:
                # Diagonal primary leaf midrib + symmetric pinnate lateral veins
                u = (dx + dy) * 0.7071
                v = (dy - dx) * 0.7071
                on_midrib = abs(v) <= 0.58
                # Branching leaf veins angling outward toward rim along u
                branch1 = abs(abs(v) - (0.75 * (u + 2.3))) <= 0.52 and u > -2.3 and abs(v) >= 0.5
                branch2 = abs(abs(v) - (0.78 * (u - 0.4))) <= 0.52 and u > 0.3 and abs(v) >= 0.5
                branch3 = abs(abs(v) - (0.75 * (-u + 2.1))) <= 0.48 and u < -0.5 and abs(v) >= 0.6
                if dist <= 1.25:
                    set_px(layer, x, y, ibushi[7] if (dx + dy <= 0) else ibushi[4])
                elif dist <= 1.95:
                    set_px(layer, x, y, ibushi[0])
                elif on_midrib:
                    set_px(layer, x, y, midori[7] if u < 1.5 else midori[6])
                elif branch1 or branch2 or branch3:
                    set_px(layer, x, y, midori[6] if (dx + dy < 1.5) else midori[5])
                else:
                    lam_light = -dx * 0.5 - dy * 0.5
                    if lam_light > 1.2:
                        set_px(layer, x, y, midori[4])
                    elif lam_light > -0.8:
                        set_px(layer, x, y, midori[3])
                    elif lam_light > -2.4:
                        set_px(layer, x, y, midori[2])
                    else:
                        set_px(layer, x, y, midori[1])
            else:
                # Small rear wheel leaf-vein hub
                if dist <= 1.0:
                    set_px(layer, x, y, ibushi[6])
                elif abs(dx + dy) <= 0.7 or abs(dx - dy) <= 0.7:
                    set_px(layer, x, y, midori[6] if (dx + dy <= 0) else midori[5])
                else:
                    set_px(layer, x, y, midori[3] if (dx + dy <= 0) else midori[1])

    return layer


def build_silverleaf_pedal_cart():
    random.seed(202)
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ibushi = PAL["ibushi"]
    foliage = PAL["foliage"]
    wood = PAL["wood"]

    # 1. Ground contact shadows under all 3 wheels and low chassis
    fill_ellipse_shadow(img, 10.2, 27.4, 7.6, 1.9, 5.4, 1.2)
    fill_ellipse_shadow(img, 24.5, 25.5, 8.5, 1.6, 5.8, 1.0)
    fill_ellipse_shadow(img, 35.5, 13.0, 4.6, 1.4, 3.1, 0.9)
    fill_ellipse_shadow(img, 40.0, 27.6, 5.4, 1.8, 3.8, 1.1)

    # 2. Far small rear wheel (upper-right in 3/4 depth)
    far_wheel = draw_leaf_wheel(w, h, 35.5, 8.6, 4.3, 2.9, top_thickness=1, detailed_veins=False)
    composite_opaque(img, far_wheel)

    # 3. Far handlebar horn, far fork tip & far pedal (behind main frame)
    far_parts = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fp_core = set()
    # Far handlebar curving up-left
    for px, py in ((16, 6), (15, 5), (14, 4), (15, 4)):
        set_px(far_parts, px, py, ibushi[5])
        fp_core.add((px, py))
    # Far leaf-bud grip
    for px, py, c in ((13, 3, foliage[3]), (14, 3, foliage[4]), (12, 4, foliage[2]), (13, 4, foliage[3])):
        set_px(far_parts, px, py, c)
        set_px(far_parts, px, py - 1, foliage[0])
    set_px(far_parts, 11, 4, foliage[0])
    set_px(far_parts, 12, 5, foliage[0])
    set_px(far_parts, 13, 5, foliage[0])
    add_outer_outline(far_parts, fp_core, ibushi[0])

    # Far pedal peeking behind low frame
    for px, py in ((22, 18), (22, 19)):
        set_px(far_parts, px, py, ibushi[4])
        set_px(far_parts, px - 1, py, ibushi[0])
        set_px(far_parts, px + 1, py, ibushi[0])
    hline(far_parts, 21, 24, 16, wood[0])
    set_px(far_parts, 20, 17, wood[0])
    set_px(far_parts, 21, 17, wood[5])
    set_px(far_parts, 22, 17, wood[4])
    set_px(far_parts, 23, 17, wood[3])
    set_px(far_parts, 24, 17, wood[0])
    hline(far_parts, 21, 23, 18, wood[0])
    composite_opaque(img, far_parts)

    # 4. Low silverwood rear cart deck / twin-axle platform (3/4 top plane visible)
    deck = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    deck_mask = set()
    deck_rows = {
        10: (32, 40),
        11: (31, 41),
        12: (30, 42),
        13: (30, 42),
        14: (30, 43),
        15: (30, 43),
        16: (30, 43),
        17: (30, 43),
        18: (31, 42),
        19: (31, 42),
        20: (32, 41),
    }
    for y, (x0, x1) in deck_rows.items():
        for x in range(x0, x1 + 1):
            deck_mask.add((x, y))

    for x, y in sorted(deck_mask):
        if is_mask_boundary(deck_mask, x, y):
            set_px(deck, x, y, ibushi[0])
        elif y <= 16:
            # 3/4 top slatted silverwood platform
            if y == 11 or x <= 32:
                set_px(deck, x, y, ibushi[7] if x < 38 else ibushi[6])
            elif y in (13, 15) and 33 <= x <= 40:
                set_px(deck, x, y, ibushi[3])
            else:
                set_px(deck, x, y, ibushi[6] if x < 37 else ibushi[5])
        elif y == 17:
            # Bright front bevel edge of platform
            set_px(deck, x, y, ibushi[7] if x < 36 else ibushi[5])
        else:
            # Shaded 3D front side skirt of platform
            set_px(deck, x, y, ibushi[4] if x < 35 else (ibushi[3] if x < 39 else ibushi[2]))

    composite_opaque(img, deck)

    # 5. Large leaf-veined front wheel (16px diameter + 2px 3/4 top tire tread)
    front_wheel = draw_leaf_wheel(w, h, 10.2, 19.3, 7.5, 5.4, top_thickness=2, detailed_veins=True)
    composite_opaque(img, front_wheel)

    # 6. Low silverwood tricycle spine, front fork, steering mast & near handlebar
    frame = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_f = ImageDraw.Draw(frame)
    # Draw thick structural spine & fork core, then wrap 1px ibushi[0] outline
    spine_pts = [
        (10, 19), (12, 16), (14, 13), (16, 10), (16, 7),
    ]
    low_beam_pts = [
        (16, 11), (17, 15), (19, 19), (21, 21), (25, 21), (29, 19), (32, 17),
    ]
    seat_stay_pts = [(26, 20), (27, 17), (27, 15)]

    core_pixels = set()
    for seq in (spine_pts, low_beam_pts, seat_stay_pts):
        draw_f.line(seq, fill=ibushi[6], width=2)

    for y in range(h):
        for x in range(w):
            if frame.getpixel((x, y))[3] == 255:
                core_pixels.add((x, y))

    # Add 2-shade cylindrical volume along the silverwood tubes
    for x, y in sorted(core_pixels):
        if (x, y - 1) not in core_pixels or (x - 1, y) not in core_pixels:
            set_px(frame, x, y, ibushi[7] if x < 24 else ibushi[6])
        else:
            set_px(frame, x, y, ibushi[4])

    add_outer_outline(frame, core_pixels, ibushi[0])

    # Front axle cap & bottom bracket crank hub
    for hx, hy in ((10, 19), (21, 21)):
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                c = ibushi[0] if (abs(dx) + abs(dy) == 2) else ibushi[5]
                set_px(frame, hx + dx, hy + dy, c)
        set_px(frame, hx, hy, ibushi[7])

    # Near handlebar sweeping forward-right with dark green leaf grip
    hb_core = {(16, 6), (17, 7), (18, 8), (17, 8)}
    for px, py in hb_core:
        set_px(frame, px, py, ibushi[7] if py <= 7 else ibushi[5])
    add_outer_outline(frame, hb_core, ibushi[0])

    grip_mask = {(18, 8), (19, 8), (20, 8), (18, 9), (19, 9), (20, 9), (21, 9), (19, 10), (20, 10)}
    for px, py in grip_mask:
        if (px, py - 1) not in grip_mask:
            set_px(frame, px, py, foliage[0])
        elif (px, py + 1) not in grip_mask or (px + 1, py) not in grip_mask or (px - 1, py) not in grip_mask:
            set_px(frame, px, py, foliage[0])
        else:
            set_px(frame, px, py, foliage[4] if py == 8 else foliage[2])
    set_px(frame, 19, 9, foliage[4])
    set_px(frame, 20, 9, foliage[3])

    # Near foreground pedal crank & wooden pedal tread
    for px, py in ((20, 22), (19, 23), (19, 24)):
        set_px(frame, px, py, ibushi[6])
        set_px(frame, px - 1, py, ibushi[0])
        set_px(frame, px + 1, py, ibushi[0])
    hline(frame, 17, 21, 24, wood[0])
    set_px(frame, 16, 25, wood[0])
    set_px(frame, 17, 25, wood[6])
    set_px(frame, 18, 25, wood[5])
    set_px(frame, 19, 25, wood[4])
    set_px(frame, 20, 25, wood[3])
    set_px(frame, 21, 25, wood[0])
    hline(frame, 17, 20, 26, wood[0])

    composite_opaque(img, frame)

    # 7. Dark green saddle shaped like a folded leaf (foliage ramp)
    saddle = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    saddle_rows = {
        8: (27, 31),
        9: (25, 33),
        10: (23, 34),
        11: (22, 34),
        12: (20, 33),
        13: (20, 34),
        14: (21, 34),
        15: (22, 33),
        16: (24, 32),
        17: (26, 30),
    }
    s_mask = set()
    for y, (x0, x1) in saddle_rows.items():
        for x in range(x0, x1 + 1):
            s_mask.add((x, y))
    # Notched folded leaf base on right + short curled leaf stem
    s_mask.discard((34, 12))
    s_mask.discard((33, 12))

    for x, y in sorted(s_mask):
        if is_mask_boundary(s_mask, x, y):
            set_px(saddle, x, y, foliage[0])
            continue

        # Folded center midrib valley along y=12..13
        fold_y = 12 if x < 28 else 12
        if y == fold_y:
            # Deep inward crease of folded leaf
            set_px(saddle, x, y, foliage[1])
        elif y == fold_y + 1 and 22 <= x <= 32:
            # Crisp central leaf midrib vein highlight
            set_px(saddle, x, y, foliage[4] if x < 29 else foliage[3])
        elif y < fold_y:
            # Far (upper) folded leaf half catching top-left light
            if y <= 9 or (x - y) in (15, 18):
                set_px(saddle, x, y, foliage[4] if x < 30 else foliage[3])
            else:
                set_px(saddle, x, y, foliage[3] if x < 31 else foliage[2])
        else:
            # Near (lower) folded leaf half arching out and down into dark green shadow
            if y == 14:
                c = foliage[4] if (x in (24, 27, 30)) else foliage[3]
            elif y == 15:
                c = foliage[3] if (x in (25, 28) or x < 25) else foliage[2]
            else:
                c = foliage[1]
            set_px(saddle, x, y, c)

    # Curled dark-green leaf petiole stem at rear of saddle
    set_px(saddle, 34, 10, foliage[0])
    set_px(saddle, 35, 10, foliage[0])
    set_px(saddle, 34, 11, foliage[3])
    set_px(saddle, 35, 11, foliage[4])
    set_px(saddle, 36, 11, foliage[0])
    set_px(saddle, 34, 12, foliage[0])
    set_px(saddle, 35, 12, foliage[0])

    composite_opaque(img, saddle)

    # 8. Near small rear wheel in foreground (lower-right in 3/4 view)
    near_wheel = draw_leaf_wheel(w, h, 40.0, 22.6, 4.7, 3.2, top_thickness=1, detailed_veins=False)
    composite_opaque(img, near_wheel)

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-elven-tulip-umbrella-dryer (32x48)
# ---------------------------------------------------------------------------
def draw_tulip_parasol(w, h, tx, ty, nx, ny):
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pink = PAL["pink"]
    midori = PAL["midori"]

    dx_axis = nx - tx
    dy_axis = ny - ty
    length = math.hypot(dx_axis, dy_axis)
    ux = dx_axis / length
    uy = dy_axis / length
    # Perpendicular vector pointing toward top-right / right side of bud
    px_vec = -uy
    py_vec = ux
    if px_vec < 0:
        px_vec = -px_vec
        py_vec = -py_vec

    mask = set()
    coords = {}
    for y in range(h):
        for x in range(w):
            vx = x - tx
            vy = y - ty
            t = (vx * ux + vy * uy) / length
            s = vx * px_vec + vy * py_vec
            if -0.02 <= t <= 1.02:
                # Plump closed tulip bud with broad pink petal tips pointing up
                if t < 0.10:
                    hw = 1.65 + (t / 0.10) * 1.65
                elif t < 0.36:
                    u = (t - 0.10) / 0.26
                    hw = 3.30 + 0.95 * math.sin(u * math.pi * 0.65)
                elif t < 0.86:
                    u = (t - 0.36) / 0.50
                    hw = 4.15 * (1.0 - 0.54 * (u ** 1.2))
                else:
                    # Gathered green sepal/calyx collar
                    hw = 2.05

                # Subtle overlapping outer tulip-petal crown tips near top
                if 0.08 <= t <= 0.24 and abs(s) > 1.7:
                    hw += 0.35

                if abs(s) <= hw:
                    mask.add((x, y))
                    coords[(x, y)] = (t, s, hw)

    for (x, y), (t, s, hw) in coords.items():
        is_calyx = t >= 0.87
        if is_mask_boundary(mask, x, y):
            set_px(layer, x, y, midori[0] if is_calyx else pink[0])
            continue

        sn = s / max(1.0, hw)
        if is_calyx:
            if sn < -0.25:
                c = midori[6]
            elif sn < 0.30:
                c = midori[4]
            else:
                c = midori[2]
            set_px(layer, x, y, c)
        else:
            # Three overlapping folded pink tulip petals lit from top-left
            crease_left = -0.28 + 0.12 * t
            crease_right = 0.38 + 0.08 * t
            if 0.13 < t < 0.82 and abs(sn - crease_left) < 0.14:
                c = pink[2] if t < 0.45 else pink[1]
            elif 0.16 < t < 0.82 and abs(sn - crease_right) < 0.14:
                c = pink[1]
            elif sn < crease_left:
                # Top-left facing petal: bright highlight
                c = pink[5] if t < 0.52 else pink[4]
            elif sn <= crease_right:
                # Broad center overlapping tulip petal
                if t < 0.20:
                    c = pink[5] if sn < 0.15 else pink[4]
                elif sn < 0.0:
                    c = pink[4]
                else:
                    c = pink[3] if t < 0.68 else pink[2]
            else:
                # Right/lower shaded petal
                c = pink[2] if (t < 0.38 and sn < 0.72) else pink[1]
            set_px(layer, x, y, c)

    return layer


def draw_hooked_shaft(layer, pts_shaft, pts_hook, light_bias=0):
    cedar = PAL["cedar"]
    core = set()
    for x, y in pts_shaft:
        set_px(layer, x, y, cedar[5 + light_bias])
        set_px(layer, x + 1, y, cedar[3 + light_bias])
        core.add((x, y))
        core.add((x + 1, y))
    for x, y, shade in pts_hook:
        set_px(layer, x, y, cedar[shade])
        core.add((x, y))
    add_outer_outline(layer, core, cedar[0])


def build_tulip_umbrella_dryer():
    random.seed(303)
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ibushi = PAL["ibushi"]
    glass = PAL["glass"]

    # 1. Soft opaque contact shadow underneath drip tray
    fill_ellipse_shadow(img, 15.5, 44.5, 11.8, 2.3, 8.8, 1.5)

    # 2. Drip tray back rim & water-filled 3/4 interior basin (y=33..41)
    tray_back = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    tb_mask = set()
    for y in range(33, 43):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.6
            dy = (y - 37.6) / 4.4
            if dx * dx + dy * dy <= 1.0:
                tb_mask.add((x, y))

    for x, y in sorted(tb_mask):
        if is_mask_boundary(tb_mask, x, y):
            set_px(tray_back, x, y, ibushi[0])
            continue
        dx = (x - 15.5) / 9.6
        dy = (y - 38.2) / 3.0
        d_pool = dx * dx + dy * dy
        if d_pool <= 1.0:
            # Rainwater collected in drip tray
            if dy < -0.55:
                c = glass[2]
            elif (x + y) % 7 == 0 and x < 21:
                c = glass[5]
            elif dx < -0.15:
                c = glass[4]
            else:
                c = glass[3]
            set_px(tray_back, x, y, c)
        else:
            # Back silverwood rim & inner basin wall
            if y <= 35:
                c = ibushi[7] if x < 15 else (ibushi[6] if x < 21 else ibushi[5])
            else:
                c = ibushi[3] if x < 16 else ibushi[2]
            set_px(tray_back, x, y, c)

    composite_opaque(img, tray_back)

    # 3. Low silverwood stand stem & back prongs of the 3 forks
    forks_back = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fb_draw = ImageDraw.Draw(forks_back)
    # Central spine rising from tray & splitting into 3 low fork arms
    fb_draw.line([(15, 34), (15, 28)], fill=ibushi[5], width=2)
    fb_draw.line([(15, 28), (13, 24)], fill=ibushi[6], width=1)
    fb_draw.line([(16, 28), (18, 24)], fill=ibushi[4], width=1)
    # Left low fork branch & back prong
    fb_draw.line([(11, 34), (8, 29), (6, 25)], fill=ibushi[6], width=2)
    # Right low fork branch & back prong
    fb_draw.line([(20, 34), (23, 29), (25, 25)], fill=ibushi[4], width=2)

    fb_core = {
        (x, y)
        for y in range(h)
        for x in range(w)
        if forks_back.getpixel((x, y))[3] == 255
    }
    add_outer_outline(forks_back, fb_core, ibushi[0])
    composite_opaque(img, forks_back)

    # 4. Center-back parasol: shaft + J-hook handle in tray + closed petal canopy
    center_shaft = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    c_shaft_pts = [(15, y) for y in range(21, 36)]
    c_hook_pts = [
        (15, 36, 5), (16, 36, 3),
        (15, 37, 5), (16, 37, 6), (17, 37, 5),
        (17, 36, 6), (17, 35, 5),
    ]
    draw_hooked_shaft(center_shaft, c_shaft_pts, c_hook_pts, light_bias=0)
    composite_opaque(img, center_shaft)
    # Water ripple highlight around center hooked handle
    set_px(img, 14, 37, glass[6])
    set_px(img, 18, 37, glass[5])

    center_bud = draw_tulip_parasol(w, h, 15.5, 2.0, 15.5, 21.5)
    composite_opaque(img, center_bud)

    # 5. Left & right outward-leaning parasols: shafts + J-hooks in tray + canopies
    side_shafts = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    l_shaft_pts = [
        (8, 24), (8, 25), (8, 26), (9, 27), (9, 28), (9, 29),
        (9, 30), (9, 31), (10, 32), (10, 33), (10, 34), (10, 35), (10, 36),
    ]
    l_hook_pts = [
        (10, 37, 5), (9, 38, 6), (8, 38, 6),
        (7, 37, 6), (7, 36, 5),
    ]
    draw_hooked_shaft(side_shafts, l_shaft_pts, l_hook_pts, light_bias=1)

    r_shaft_pts = [
        (22, 24), (22, 25), (22, 26), (21, 27), (21, 28), (21, 29),
        (21, 30), (21, 31), (20, 32), (20, 33), (20, 34), (20, 35), (20, 36),
    ]
    r_hook_pts = [
        (21, 37, 4), (22, 38, 5), (23, 38, 5),
        (24, 37, 5), (24, 36, 4),
    ]
    draw_hooked_shaft(side_shafts, r_shaft_pts, r_hook_pts, light_bias=0)
    composite_opaque(img, side_shafts)

    # Glistening water ripples where side J-hooks rest in drip tray
    for rx, ry in ((7, 39), (11, 38), (20, 38), (24, 39)):
        set_px(img, rx, ry, glass[6])

    left_bud = draw_tulip_parasol(w, h, 4.5, 5.2, 9.0, 23.8)
    right_bud = draw_tulip_parasol(w, h, 26.5, 5.2, 22.0, 23.8)
    composite_opaque(img, left_bud)
    composite_opaque(img, right_bud)

    # 6. Front prongs of the low silverwood forks visibly cradling the 3 shafts
    forks_front = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ff_core = set()
    # Left front prong crossing over left parasol shaft
    for px, py, shade in (
        (8, 30, 6), (9, 30, 5),
        (9, 29, 7), (10, 29, 5),
        (10, 28, 7), (11, 28, 6),
        (11, 27, 7), (11, 26, 6),
    ):
        set_px(forks_front, px, py, ibushi[shade])
        ff_core.add((px, py))

    # Center front fork collar notch
    for px, py, shade in ((14, 26, 7), (15, 27, 6), (16, 27, 5), (17, 26, 5)):
        set_px(forks_front, px, py, ibushi[shade])
        ff_core.add((px, py))

    # Right front prong crossing over right parasol shaft
    for px, py, shade in (
        (23, 30, 4), (22, 30, 5),
        (22, 29, 5), (21, 29, 6),
        (21, 28, 5), (20, 28, 6),
        (20, 27, 6), (20, 26, 5),
    ):
        set_px(forks_front, px, py, ibushi[shade])
        ff_core.add((px, py))

    add_outer_outline(forks_front, ff_core, ibushi[0])
    composite_opaque(img, forks_front)

    # 7. Drip tray sculpted front rim & front basin wall (y=39..45, preserving visible J-hooks)
    tray_front = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    tf_mask = set()
    for x in range(4, 28):
        u = max(-1.0, min(1.0, (x - 15.5) / 11.6))
        y_lip = int(round(37.6 + 3.1 * math.sqrt(max(0.0, 1.0 - u * u))))
        y_bot = y_lip + 3
        if 6 <= x <= 9 or 22 <= x <= 25:
            y_bot += 1
        for y in range(max(38, y_lip), min(46, y_bot + 1)):
            tf_mask.add((x, y))

    for x, y in sorted(tf_mask):
        if is_mask_boundary(tf_mask, x, y):
            set_px(tray_front, x, y, ibushi[0])
            continue
        if (x, y - 2) not in tf_mask:
            # Bright 3/4 front rim top bevel
            c = ibushi[7] if x < 15 else (ibushi[6] if x < 22 else ibushi[5])
        else:
            # Sculpted front basin wall with subtle vertical fluting & top-left shading
            if x < 10:
                idx = 5
            elif x < 17:
                idx = 4
            elif x < 23:
                idx = 3
            else:
                idx = 2
            if x in (11, 15, 20):
                idx = max(1, idx - 1)
            c = ibushi[idx]
        set_px(tray_front, x, y, c)

    composite_opaque(img, tray_front)
    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-chestnut-water-cooler", (32, 32), build_chestnut_water_cooler()),
        ("fa-elven-silverleaf-pedal-cart", (48, 32), build_silverleaf_pedal_cart()),
        ("fa-elven-tulip-umbrella-dryer", (32, 48), build_tulip_umbrella_dryer()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()