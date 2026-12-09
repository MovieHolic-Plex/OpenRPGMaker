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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def clamp(val, lo, hi):
    return max(lo, min(hi, val))


def put(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def draw_market_basket_sled():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cha = RAMPS["cha"]        # Warm woven wicker basket (8 shades)
    straw = RAMPS["straw"]    # Pale blonde ash handles & bindings (6 shades)
    wood = RAMPS["wood"]      # Solid dark hardwood wheels & axle (7 shades)
    steel = RAMPS["steel"]    # Iron axle pins & hub caps (7 shades)
    shadow = RAMPS["asphalt"] # Ground contact shadow (opaque dark shades)

    # 1. Ground contact shadow (opaque pixels only, offset slightly bottom-right)
    for x in range(4, 28):
        put(px, w, h, x, 43, shadow[1])
    for x in range(8, 24):
        put(px, w, h, x, 43, shadow[0])

    for x in range(3, 29):
        put(px, w, h, x, 44, shadow[1])
    for x in range(5, 27):
        put(px, w, h, x, 44, shadow[0])

    for x in range(4, 28):
        put(px, w, h, x, 45, shadow[1])
    for x in range(5, 12):
        put(px, w, h, x, 45, shadow[0])
    for x in range(20, 27):
        put(px, w, h, x, 45, shadow[0])

    for x in range(5, 11):
        put(px, w, h, x, 46, shadow[1])
    for x in range(21, 27):
        put(px, w, h, x, 46, shadow[1])

    # 2. Two long ash handles (top poles rising behind basket + bottom sled skid feet)
    # Left ash handle top (x=7..10, y=2..12)
    put(px, w, h, 8, 2, straw[0])
    put(px, w, h, 9, 2, straw[0])
    for y in range(3, 12):
        put(px, w, h, 7, y, straw[0])
        put(px, w, h, 10, y, straw[0])
        if y == 3:
            put(px, w, h, 8, y, straw[5])
            put(px, w, h, 9, y, straw[4])
        elif y == 4:
            put(px, w, h, 8, y, straw[5])
            put(px, w, h, 9, y, straw[3])
        elif y == 5:
            # Turned grip groove
            put(px, w, h, 8, y, straw[2])
            put(px, w, h, 9, y, straw[1])
        elif y <= 8:
            put(px, w, h, 8, y, straw[5])
            put(px, w, h, 9, y, straw[3] if y != 7 else straw[4])
        else:
            put(px, w, h, 8, y, straw[4])
            put(px, w, h, 9, y, straw[2])

    # Right ash handle top (x=21..24, y=2..12)
    put(px, w, h, 22, 2, straw[0])
    put(px, w, h, 23, 2, straw[0])
    for y in range(3, 12):
        put(px, w, h, 21, y, straw[0])
        put(px, w, h, 24, y, straw[0])
        if y == 3:
            put(px, w, h, 22, y, straw[5])
            put(px, w, h, 23, y, straw[3])
        elif y == 4:
            put(px, w, h, 22, y, straw[4])
            put(px, w, h, 23, y, straw[2])
        elif y == 5:
            # Turned grip groove
            put(px, w, h, 22, y, straw[2])
            put(px, w, h, 23, y, straw[1])
        elif y <= 8:
            put(px, w, h, 22, y, straw[4])
            put(px, w, h, 23, y, straw[2] if y != 7 else straw[3])
        else:
            put(px, w, h, 22, y, straw[3])
            put(px, w, h, 23, y, straw[1])

    # Lower ash handle sled-feet resting at rear of narrow base (y=42..44)
    # Left ash foot (x=8..11)
    put(px, w, h, 8, 42, straw[0])
    put(px, w, h, 9, 42, straw[3])
    put(px, w, h, 10, 42, straw[2])
    put(px, w, h, 11, 42, straw[0])
    put(px, w, h, 8, 43, straw[0])
    put(px, w, h, 9, 43, straw[4])
    put(px, w, h, 10, 43, straw[2])
    put(px, w, h, 11, 43, straw[0])
    put(px, w, h, 9, 44, straw[0])
    put(px, w, h, 10, 44, straw[0])

    # Right ash foot (x=20..23)
    put(px, w, h, 20, 42, straw[0])
    put(px, w, h, 21, 42, straw[2])
    put(px, w, h, 22, 42, straw[1])
    put(px, w, h, 23, 42, straw[0])
    put(px, w, h, 20, 43, straw[0])
    put(px, w, h, 21, 43, straw[3])
    put(px, w, h, 22, 43, straw[1])
    put(px, w, h, 23, 43, straw[0])
    put(px, w, h, 21, 44, straw[0])
    put(px, w, h, 22, 44, straw[0])

    # Under-basket hardwood axle crossbeam (y=39..41)
    for x in range(8, 24):
        put(px, w, h, x, 39, wood[2])
        put(px, w, h, x, 40, wood[1])
        put(px, w, h, x, 41, wood[0])

    # 3. Pair of solid wooden wheels flanking the narrow base (y=33..44)
    # Left wheel (x=3..8, y=33..44) + protruding steel axle hub (x=2..5, y=37..40)
    for x in range(5, 8):
        put(px, w, h, x, 33, wood[0])
        put(px, w, h, x, 44, wood[0])

    put(px, w, h, 4, 34, wood[0])
    put(px, w, h, 5, 34, wood[6])
    put(px, w, h, 6, 34, wood[6])
    put(px, w, h, 7, 34, wood[5])
    put(px, w, h, 8, 34, wood[0])

    left_wheel_rows = {
        35: [wood[0], wood[5], wood[5], wood[4], wood[5], wood[0]],
        36: [wood[0], wood[5], wood[4], wood[3], wood[4], wood[0]],
        37: [wood[0], wood[4], wood[3], wood[3], wood[4], wood[0]],
        38: [wood[0], wood[4], wood[3], wood[2], wood[3], wood[0]],
        39: [wood[0], wood[3], wood[3], wood[2], wood[3], wood[0]],
        40: [wood[0], wood[3], wood[2], wood[2], wood[2], wood[0]],
        41: [wood[0], wood[3], wood[3], wood[2], wood[2], wood[0]],
        42: [wood[0], wood[2], wood[2], wood[1], wood[1], wood[0]],
    }
    for y, cols in left_wheel_rows.items():
        for dx, col in enumerate(cols):
            put(px, w, h, 3 + dx, y, col)

    put(px, w, h, 4, 43, wood[0])
    put(px, w, h, 5, 43, wood[2])
    put(px, w, h, 6, 43, wood[1])
    put(px, w, h, 7, 43, wood[1])
    put(px, w, h, 8, 43, wood[0])

    # Left wheel steel hub & linchpin
    put(px, w, h, 3, 37, steel[0])
    put(px, w, h, 4, 37, steel[0])
    put(px, w, h, 2, 38, steel[0])
    put(px, w, h, 3, 38, steel[6])
    put(px, w, h, 4, 38, steel[4])
    put(px, w, h, 5, 38, steel[0])
    put(px, w, h, 2, 39, steel[0])
    put(px, w, h, 3, 39, steel[4])
    put(px, w, h, 4, 39, steel[2])
    put(px, w, h, 5, 39, steel[0])
    put(px, w, h, 3, 40, steel[0])
    put(px, w, h, 4, 40, steel[0])

    # Right wheel (x=23..28, y=33..44) + protruding steel axle hub (x=26..29, y=37..40)
    for x in range(24, 27):
        put(px, w, h, x, 33, wood[0])
        put(px, w, h, x, 44, wood[0])

    put(px, w, h, 23, 34, wood[0])
    put(px, w, h, 24, 34, wood[5])
    put(px, w, h, 25, 34, wood[5])
    put(px, w, h, 26, 34, wood[4])
    put(px, w, h, 27, 34, wood[0])

    right_wheel_rows = {
        35: [wood[0], wood[4], wood[4], wood[4], wood[3], wood[0]],
        36: [wood[0], wood[3], wood[4], wood[3], wood[3], wood[0]],
        37: [wood[0], wood[3], wood[3], wood[2], wood[2], wood[0]],
        38: [wood[0], wood[2], wood[3], wood[2], wood[2], wood[0]],
        39: [wood[0], wood[2], wood[2], wood[2], wood[1], wood[0]],
        40: [wood[0], wood[2], wood[2], wood[2], wood[1], wood[0]],
        41: [wood[0], wood[2], wood[2], wood[2], wood[1], wood[0]],
        42: [wood[0], wood[1], wood[2], wood[1], wood[1], wood[0]],
    }
    for y, cols in right_wheel_rows.items():
        for dx, col in enumerate(cols):
            put(px, w, h, 23 + dx, y, col)

    put(px, w, h, 23, 43, wood[0])
    put(px, w, h, 24, 43, wood[1])
    put(px, w, h, 25, 43, wood[1])
    put(px, w, h, 26, 43, wood[1])
    put(px, w, h, 27, 43, wood[0])

    # Right wheel steel hub & linchpin
    put(px, w, h, 27, 37, steel[0])
    put(px, w, h, 28, 37, steel[0])
    put(px, w, h, 26, 38, steel[0])
    put(px, w, h, 27, 38, steel[5])
    put(px, w, h, 28, 38, steel[3])
    put(px, w, h, 29, 38, steel[0])
    put(px, w, h, 26, 39, steel[0])
    put(px, w, h, 27, 39, steel[3])
    put(px, w, h, 28, 39, steel[1])
    put(px, w, h, 29, 39, steel[0])
    put(px, w, h, 27, 40, steel[0])
    put(px, w, h, 28, 40, steel[0])

    # 4. Deep tapering wicker basket body (front face: y=18..42)
    body_bounds = {}
    for y in range(18, 21):
        body_bounds[y] = (4, 27)
    for y in range(21, 24):
        body_bounds[y] = (5, 26)
    for y in range(24, 27):
        body_bounds[y] = (6, 25)
    for y in range(27, 31):
        body_bounds[y] = (7, 24)
    for y in range(31, 35):
        body_bounds[y] = (8, 23)
    for y in range(35, 42):
        body_bounds[y] = (9, 22)
    body_bounds[42] = (10, 21)

    rim_outer = {
        11: (6, 25),
        12: (4, 27),
        13: (3, 28),
        14: (3, 28),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (4, 27),
        21: (5, 26),
        22: (7, 24),
        23: (9, 22),
    }

    rim_bottom_at_x = {}
    for y, (rx0, rx1) in rim_outer.items():
        for x in range(rx0, rx1 + 1):
            rim_bottom_at_x[x] = max(rim_bottom_at_x.get(x, 0), y)

    for y in range(18, 43):
        bx0, bx1 = body_bounds[y]
        if y == 42:
            for x in range(bx0, bx1 + 1):
                put(px, w, h, x, y, cha[0])
            continue

        put(px, w, h, bx0, y, cha[0])
        put(px, w, h, bx1, y, cha[0])

        span = max(1, bx1 - bx0)
        for x in range(bx0 + 1, bx1):
            u = (x - bx0) / span
            # Cylindrical top-left lighting across curved wicker front
            if u < 0.12:
                base = 4.6
            elif u < 0.38:
                base = 5.7
            elif u < 0.64:
                base = 4.5
            elif u < 0.84:
                base = 3.2
            else:
                base = 2.1

            # Vertical shading gradient down toward narrow base
            base -= 0.75 * ((y - 22) / 19.0)

            # Interlocking over/under brick wicker weave
            phase = (x + (y % 2) * 2) % 4
            if phase == 0:
                weave = 0.85
            elif phase == 1:
                weave = 0.35
            elif phase == 2:
                weave = -1.05
            else:
                weave = -0.15

            val = base + weave

            # Structural horizontal triple-twine mid-belly wale (y=31..32)
            if y == 31:
                twist = 0.9 if ((x + 1) % 3 != 0) else -0.3
                val = base + twist + 0.4
            elif y == 32:
                val = base - 1.15

            # Reinforced braided foot band at narrow base (y=40..41)
            elif y == 40:
                twist = 0.75 if (x % 2 == 0) else -0.2
                val = base + twist + 0.25
            elif y == 41:
                val = base - 1.0

            # Crisp cast shadow directly underneath overhanging front rolled rim
            if y == rim_bottom_at_x.get(x, -10) + 1:
                val = 2.0 if u < 0.55 else 1.0

            idx = clamp(int(round(val)), 1, 7)
            put(px, w, h, x, y, cha[idx])

    # 5. Open 3/4 top plane: thick braided wicker rim + deep hollow woven interior (y=11..23)
    cavity_bounds = {
        13: (8, 23),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (7, 24),
        19: (8, 23),
        20: (10, 21),
    }

    for y in range(11, 24):
        rx0, rx1 = rim_outer[y]
        for x in range(rx0, rx1 + 1):
            # Inside open basket mouth
            if y in cavity_bounds and cavity_bounds[y][0] <= x <= cavity_bounds[y][1]:
                cx0, cx1 = cavity_bounds[y]
                # Diagonal cast shadow from top-left rim across left/lower cavity
                shadow_edge = 8.2 + (y - 13) * 0.85
                in_rim_shadow = x < shadow_edge

                # Vertical interior stakes & horizontal weave inside back wall
                is_stake = (x in (9, 13, 17, 21))
                in_crevice = ((x + y) % 3 == 0)

                if y == 13:
                    # Tucked directly under back rim overhang
                    c_idx = 0 if in_rim_shadow else 1
                elif y >= 19 or x == cx0:
                    # Deep dark bottom trough behind front lip
                    c_idx = 0 if (in_rim_shadow or y == 20) else 1
                elif in_rim_shadow:
                    c_idx = 0 if (in_crevice and y >= 17) else (2 if (is_stake and y <= 15 and x >= 8) else 1)
                else:
                    # Top-left light hitting upper-right interior woven back wall
                    depth_fade = (y - 14) * 0.48
                    v = 3.8 - depth_fade
                    if is_stake:
                        v += 0.55
                    elif in_crevice:
                        v -= 0.85
                    if x >= cx1 - 1:
                        v -= 0.5
                    c_idx = clamp(int(round(v)), 1, 4)

                put(px, w, h, x, y, cha[c_idx])
                continue

            # Outer boundary check for rolled rim outline vs soft front lip crease
            is_top_edge = (y == 11) or (x < rim_outer[y - 1][0] or x > rim_outer[y - 1][1])
            is_side_edge = (x == rx0 or x == rx1)
            is_bottom_edge = (y == rim_bottom_at_x[x])

            on_body_below = (
                (y + 1 in body_bounds)
                and (body_bounds[y + 1][0] < x < body_bounds[y + 1][1])
            )

            if is_top_edge or (is_side_edge and not on_body_below):
                put(px, w, h, x, y, cha[0])
                continue

            if is_bottom_edge and not on_body_below:
                put(px, w, h, x, y, cha[0])
                continue

            # Braided rope-twist shading around the 3D rolled rim
            u = (x - 3) / 25.0
            if is_bottom_edge and on_body_below:
                # Underside bevel of front rolled rim lip
                lip_idx = 4 if u < 0.35 else (3 if u < 0.68 else 2)
                put(px, w, h, x, y, cha[lip_idx])
                continue

            # Diagonal rope braid pattern around rim
            braid = ((x + y) % 3)
            if y <= 13:
                # Back rim top surface
                r_base = 6.2 - 1.6 * u
            elif x <= 8 and y <= 19:
                # Sunlit top-left rim wall
                r_base = 6.7 - 0.12 * (y - 13)
            elif x >= 23 and y <= 19:
                # Shaded right rim wall
                r_base = 4.6 - 0.15 * (y - 13)
            else:
                # Front braided rim bar (y=20..22)
                r_base = 6.3 - 2.1 * u

            if braid == 0:
                r_val = r_base + 0.65
            elif braid == 1:
                r_val = r_base + 0.1
            else:
                r_val = r_base - 0.95

            r_idx = clamp(int(round(r_val)), 2, 7)
            put(px, w, h, x, y, cha[r_idx])

    # 6. Ash lashing straps wrapping over back rim to anchor basket to the two ash handles
    # Left binding strap (x=8..9, y=11..13)
    put(px, w, h, 7, 11, straw[0])
    put(px, w, h, 8, 11, straw[5])
    put(px, w, h, 9, 11, straw[3])
    put(px, w, h, 10, 11, straw[0])
    put(px, w, h, 8, 12, straw[5])
    put(px, w, h, 9, 12, straw[4])
    put(px, w, h, 8, 13, straw[3])
    put(px, w, h, 9, 13, straw[1])

    # Right binding strap (x=22..23, y=11..13)
    put(px, w, h, 21, 11, straw[0])
    put(px, w, h, 22, 11, straw[4])
    put(px, w, h, 23, 11, straw[2])
    put(px, w, h, 24, 11, straw[0])
    put(px, w, h, 22, 12, straw[4])
    put(px, w, h, 23, 12, straw[3])
    put(px, w, h, 22, 13, straw[2])
    put(px, w, h, 23, 13, straw[1])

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
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_market_basket_sled()
    validate_sprite(sprite, (32, 48))

    out_path = os.path.join(out_dir, "fa-market-basket-sled.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()