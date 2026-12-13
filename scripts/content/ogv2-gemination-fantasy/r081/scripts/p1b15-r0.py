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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


def put(img, x, y, color):
    ix, iy = int(x), int(y)
    if 0 <= ix < img.width and 0 <= iy < img.height:
        img.putpixel((ix, iy), color)


def render_layer(img, body_pixels, outline_color):
    w, h = img.size
    for (x, y) in body_pixels:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in body_pixels and 0 <= nx < w and 0 <= ny < h:
                img.putpixel((nx, ny), outline_color)
    for (x, y), col in body_pixels.items():
        if 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), col)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_waterlily_bud():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow & damp bank base beneath pads and mud clump
    for y in range(17, 31):
        for x in range(1, 31):
            in_left_sh = ((x - 9.2) / 8.0) ** 2 + ((y - 21.5) / 5.4) ** 2 <= 1.0
            in_right_sh = ((x - 22.8) / 8.0) ** 2 + ((y - 22.0) / 5.4) ** 2 <= 1.0
            in_mud_sh = ((x - 15.8) / 7.8) ** 2 + ((y - 25.5) / 4.8) ** 2 <= 1.0
            if in_left_sh or in_right_sh or in_mud_sh:
                if y >= 28 or (((x - 15.8) / 6.2) ** 2 + ((y - 26.5) / 3.5) ** 2 <= 1.0):
                    put(img, x, y, P["darkwood"][0])
                else:
                    put(img, x, y, P["soil"][0])

    # Clear shadow inside outer notch mouths so notches read razor-sharp
    draw.polygon([(0, 15), (4, 18), (0, 21)], fill=(0, 0, 0, 0))
    draw.polygon([(31, 17), (27, 20), (31, 24)], fill=(0, 0, 0, 0))

    # Small damp bank pebbles/mud edges flanking the central clump
    for px, py, c in [
        (6, 27, P["soil"][1]), (7, 27, P["soil"][2]), (7, 28, P["soil"][1]),
        (24, 28, P["soil"][2]), (25, 28, P["soil"][1]), (23, 28, P["soil"][1]),
    ]:
        put(img, px, py, c)

    # 2. Left broad notched lily pad lying flat on the bank (3/4 foreshortened + front lip depth)
    left_pad = {}
    for y in range(14, 25):
        for x in range(2, 17):
            nx = (x - 9.0) / 7.2
            ny = (y - 19.0) / 4.9
            if nx * nx + ny * ny <= 1.0:
                if x <= 8:
                    dx = 8.5 - x
                    dy = y - 18.5
                    if dx > 0 and abs(dy) <= 0.43 * dx + 0.55:
                        continue
                light = -0.65 * nx - 0.75 * ny
                if light > 0.42:
                    col = P["foliage"][5]
                elif light > -0.10:
                    col = P["foliage"][4]
                elif light > -0.55:
                    col = P["foliage"][3]
                else:
                    col = P["foliage"][2]
                if x >= 13 and y <= 21:
                    col = P["foliage"][2]
                left_pad[(x, y)] = col

    # Add 3/4 front face thickness along lower edge of left pad
    for x in range(3, 15):
        col_ys = [y for (px, y) in left_pad if px == x and y >= 19]
        if col_ys:
            ym = max(col_ys)
            left_pad[(x, ym)] = P["foliage"][2]
            if ym + 1 <= 25:
                left_pad[(x, ym + 1)] = P["foliage"][1]

    # Left pad radial veins & dew highlight
    for vx, vy, vc in [
        (7, 15, P["foliage"][6]), (8, 15, P["foliage"][6]), (9, 15, P["foliage"][5]),
        (10, 18, P["foliage"][3]), (8, 17, P["foliage"][3]), (7, 16, P["foliage"][4]),
        (9, 20, P["foliage"][3]), (7, 21, P["foliage"][3]), (11, 20, P["foliage"][2]),
    ]:
        if (vx, vy) in left_pad:
            left_pad[(vx, vy)] = vc

    render_layer(img, left_pad, P["foliage"][0])

    # 3. Right broad notched lily pad lying flat on the bank
    right_pad = {}
    for y in range(14, 26):
        for x in range(15, 30):
            nx = (x - 22.5) / 7.2
            ny = (y - 19.6) / 4.9
            if nx * nx + ny * ny <= 1.0:
                if x >= 23:
                    dx = x - 22.5
                    dy = (y - 20.0) - 0.14 * dx
                    if dx > 0 and abs(dy) <= 0.43 * dx + 0.55:
                        continue
                light = -0.65 * nx - 0.75 * ny
                if light > 0.38:
                    col = P["foliage"][5]
                elif light > -0.08:
                    col = P["foliage"][4]
                elif light > -0.52:
                    col = P["foliage"][3]
                else:
                    col = P["foliage"][2]
                if x <= 18 and y <= 22:
                    col = P["foliage"][2]
                right_pad[(x, y)] = col

    for x in range(17, 29):
        col_ys = [y for (px, y) in right_pad if px == x and y >= 20]
        if col_ys:
            ym = max(col_ys)
            right_pad[(x, ym)] = P["foliage"][2]
            if ym + 1 <= 26:
                right_pad[(x, ym + 1)] = P["foliage"][1]

    for vx, vy, vc in [
        (19, 16, P["foliage"][6]), (20, 16, P["foliage"][5]), (21, 19, P["foliage"][3]),
        (23, 18, P["foliage"][3]), (25, 17, P["foliage"][3]), (22, 21, P["foliage"][2]),
        (24, 22, P["foliage"][2]),
    ]:
        if (vx, vy) in right_pad:
            right_pad[(vx, vy)] = vc

    render_layer(img, right_pad, P["foliage"][0])

    # 4. Exposed wet mud clump between the two broad leaves (top plane + chunky front face)
    mud = {}
    clods = [
        (15.5, 23.2, 5.2, 4.1),
        (12.2, 24.6, 3.0, 2.7),
        (19.0, 24.8, 3.1, 2.6),
        (15.5, 20.8, 3.8, 2.3),
    ]
    for y in range(18, 29):
        for x in range(9, 23):
            inside = any(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0 for cx, cy, rx, ry in clods)
            if not inside:
                continue
            # Top plane of mud clump (y <= 23) vs front vertical mud bank face (y >= 24)
            if y <= 22:
                if x <= 14:
                    col = P["soil"][4]
                elif x <= 18:
                    col = P["soil"][3]
                else:
                    col = P["soil"][2]
            elif y <= 24:
                if x <= 13:
                    col = P["soil"][3]
                elif x <= 18:
                    col = P["soil"][2]
                else:
                    col = P["soil"][1]
            else:
                col = P["soil"][2] if (x in (11, 12, 15, 16) and y <= 26) else P["soil"][1]
            mud[(x, y)] = col

    # Wet mud highlights, clod creases, and dark stem socket
    for mx, my, mc in [
        (12, 20, P["soil"][5]), (13, 20, P["soil"][5]), (11, 23, P["soil"][4]),
        (12, 23, P["soil"][5]), (17, 22, P["soil"][4]), (14, 24, P["soil"][1]),
        (17, 25, P["soil"][0]), (18, 24, P["soil"][1]), (13, 26, P["soil"][0]),
        (14, 19, P["soil"][1]), (15, 20, P["soil"][0]), (16, 20, P["soil"][0]),
        (17, 19, P["soil"][1]),
    ]:
        if (mx, my) in mud:
            mud[(mx, my)] = mc

    render_layer(img, mud, P["soil"][0])

    # 5. Short fleshy stem rising out of the mud clump
    stem = {}
    for y in range(15, 20):
        stem[(14, y)] = P["foliage"][4] if y <= 17 else P["foliage"][3]
        stem[(15, y)] = P["foliage"][3]
        stem[(16, y)] = P["foliage"][2]
        stem[(17, y)] = P["foliage"][1]
    render_layer(img, stem, P["foliage"][0])

    # 6. Plump pink waterlily bud (3/4 top-down crown + layered curved petals)
    bud = {}
    bud_spans = {
        3: (15, 16),
        4: (13, 18),
        5: (12, 19),
        6: (11, 20),
        7: (10, 21),
        8: (10, 21),
        9: (10, 21),
        10: (10, 21),
        11: (10, 21),
        12: (10, 21),
        13: (11, 20),
        14: (11, 20),
        15: (12, 19),
        16: (14, 17),
    }
    for y, (x0, x1) in bud_spans.items():
        for x in range(x0, x1 + 1):
            nx = (x - 15.5) / 6.0
            ny = (y - 9.5) / 7.0
            light = -0.62 * nx - 0.68 * ny
            if light > 0.46:
                col = P["pink"][5]
            elif light > 0.14:
                col = P["pink"][4]
            elif light > -0.22:
                col = P["pink"][3]
            elif light > -0.56:
                col = P["pink"][2]
            else:
                col = P["pink"][1]
            bud[(x, y)] = col

    # Sculpt overlapping 3/4 petals (crown petal tips + central plump dome + side petals)
    petal_details = [
        # Crown petal overlap seams (top plane visible in 3/4 view)
        (14, 4, P["pink"][4]), (15, 3, P["pink"][5]), (16, 3, P["pink"][4]),
        (13, 5, P["pink"][5]), (14, 5, P["pink"][2]), (17, 5, P["pink"][2]),
        (15, 5, P["pink"][4]), (16, 5, P["pink"][3]),
        (12, 6, P["pink"][5]), (13, 6, P["pink"][3]), (18, 6, P["pink"][1]),
        # Left petal highlight & overlap seam
        (11, 7, P["pink"][5]), (11, 8, P["pink"][5]), (11, 9, P["pink"][4]),
        (12, 8, P["pink"][4]), (13, 7, P["pink"][2]), (13, 8, P["pink"][2]),
        (13, 9, P["pink"][2]), (13, 10, P["pink"][2]), (13, 11, P["pink"][2]),
        (12, 12, P["pink"][2]), (12, 13, P["pink"][2]),
        # Plump central front petal dome & specular highlight
        (14, 7, P["pink"][5]), (15, 7, P["pink"][5]), (14, 8, P["pink"][5]),
        (15, 8, P["pink"][4]), (14, 9, P["pink"][4]), (15, 9, P["pink"][4]),
        (16, 8, P["pink"][3]), (16, 9, P["pink"][3]), (15, 10, P["pink"][3]),
        (16, 11, P["pink"][3]), (17, 10, P["pink"][2]), (17, 11, P["pink"][2]),
        # Right petal overlap crease & shaded roundness
        (18, 7, P["pink"][1]), (18, 8, P["pink"][1]), (18, 9, P["pink"][1]),
        (18, 10, P["pink"][1]), (18, 11, P["pink"][1]), (18, 12, P["pink"][1]),
        (19, 7, P["pink"][3]), (19, 8, P["pink"][3]), (19, 9, P["pink"][2]),
        (20, 8, P["pink"][2]), (20, 9, P["pink"][2]), (20, 10, P["pink"][1]),
        (20, 11, P["pink"][1]), (20, 12, P["pink"][1]),
    ]
    for bx, by, bc in petal_details:
        if (bx, by) in bud:
            bud[(bx, by)] = bc

    render_layer(img, bud, P["pink"][0])

    # 7. Cupping green sepals wrapping the base of the pink bud
    sepals = {
        # Left outer sepal
        (10, 11): P["foliage"][5],
        (10, 12): P["foliage"][5], (11, 12): P["foliage"][4],
        (10, 13): P["foliage"][4], (11, 13): P["foliage"][4], (12, 13): P["foliage"][3],
        (11, 14): P["foliage"][4], (12, 14): P["foliage"][3], (13, 14): P["foliage"][2],
        (12, 15): P["foliage"][3], (13, 15): P["foliage"][3], (14, 15): P["foliage"][2],
        (13, 16): P["foliage"][2], (14, 16): P["foliage"][2],
        # Front center short sepal tip
        (15, 15): P["foliage"][3], (16, 15): P["foliage"][2],
        (15, 16): P["foliage"][2], (16, 16): P["foliage"][1],
        # Right outer sepal
        (21, 12): P["foliage"][3],
        (20, 13): P["foliage"][3], (21, 13): P["foliage"][2],
        (19, 14): P["foliage"][2], (20, 14): P["foliage"][2],
        (18, 15): P["foliage"][2], (19, 15): P["foliage"][1],
        (17, 16): P["foliage"][1], (18, 16): P["foliage"][1],
    }
    render_layer(img, sepals, P["foliage"][0])

    return img


def draw_leaf_cluster(img, cx, cy, rx, ry, angle_deg, shade_shift=0):
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    leaf = {}
    span = int(max(rx, ry)) + 2
    for y in range(int(cy) - span, int(cy) + span + 1):
        for x in range(int(cx) - span, int(cx) + span + 1):
            dx, dy = x - cx, y - cy
            ux = (dx * ca + dy * sa) / rx
            uy = (-dx * sa + dy * ca) / ry
            # Pointed oval blueberry leaf shape
            taper = 1.0 - 0.25 * abs(ux)
            if ux * ux + (uy / max(0.35, taper)) ** 2 <= 1.0:
                light = -0.6 * (dx / max(1.0, rx)) - 0.8 * (dy / max(1.0, ry))
                if light > 0.45:
                    idx = 6
                elif light > 0.05:
                    idx = 5
                elif light > -0.35:
                    idx = 4
                else:
                    idx = 3
                if abs(uy) < 0.22 and abs(ux) < 0.75:
                    idx = max(2, idx - 1)
                idx = max(1, min(6, idx + shade_shift))
                leaf[(x, y)] = P["foliage"][idx]

    # Add 1px 3/4 front rim shade at bottom of leaf
    cols_x = {px for (px, _) in leaf}
    for px in cols_x:
        ys = [py for (qx, py) in leaf if qx == px]
        ym = max(ys)
        if len(ys) >= 2:
            leaf[(px, ym)] = P["foliage"][max(1, 2 + min(0, shade_shift))]

    render_layer(img, leaf, P["foliage"][0])


def draw_blueberry(img, cx, cy, r):
    berry = {}
    ir = int(math.ceil(r)) + 1
    for y in range(int(cy) - ir, int(cy) + ir + 1):
        for x in range(int(cx) - ir, int(cx) + ir + 1):
            dx = x - cx
            dy = y - cy
            d2 = (dx * dx + dy * dy) / (r * r)
            if d2 <= 1.0:
                nx, ny = dx / r, dy / r
                light = -0.68 * nx - 0.72 * ny
                if light > 0.56:
                    col = P["tile"][6]
                elif light > 0.24:
                    col = P["tile"][5]
                elif light > -0.06:
                    col = P["blue"][4]
                elif light > -0.36:
                    col = P["tile"][3]
                elif light > -0.66:
                    col = P["blue"][2]
                else:
                    col = P["blue"][1]
                berry[(x, y)] = col

    # Dusty blueberry blossom-end calyx dimple on lower-right front
    kx, ky = int(round(cx + 0.35 * r)), int(round(cy + 0.45 * r))
    if (kx, ky) in berry:
        berry[(kx, ky)] = P["blue"][0]
        if (kx - 1, ky) in berry:
            berry[(kx - 1, ky)] = P["tile"][4]
        if (kx, ky - 1) in berry:
            berry[(kx, ky - 1)] = P["tile"][4]

    render_layer(img, berry, P["blue"][0])


def draw_blueberry_sapling():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Ground contact shadows: left root mound shadow + right shadow under low hanging fruit
    # Note: x=9..20 at the ground is kept strictly empty so the clear gap under the bowed red stem is unmistakable
    for y in range(28, 31):
        for x in range(1, 10):
            if ((x - 5.2) / 4.2) ** 2 + ((y - 29.2) / 1.7) ** 2 <= 1.0:
                put(img, x, y, P["darkwood"][0] if y == 30 else P["soil"][0])

    for y in range(29, 31):
        for x in range(21, 30):
            if ((x - 25.5) / 4.0) ** 2 + ((y - 29.6) / 1.3) ** 2 <= 1.0:
                put(img, x, y, P["darkwood"][0] if (23 <= x <= 27 and y == 29) else P["soil"][0])

    # 2. Root base soil & moss tuft on far bottom-left
    root_clump = {}
    for y in range(26, 30):
        for x in range(2, 9):
            if ((x - 5.2) / 3.2) ** 2 + ((y - 27.8) / 2.0) ** 2 <= 1.0:
                if y == 26:
                    root_clump[(x, y)] = P["moss"][3] if x <= 5 else P["soil"][3]
                elif y == 27:
                    root_clump[(x, y)] = P["soil"][3] if x <= 4 else P["soil"][2]
                else:
                    root_clump[(x, y)] = P["soil"][1]
    render_layer(img, root_clump, P["soil"][0])

    # 3. Back foliage leaves (placed high above the arch and behind the drooping right crown)
    back_leaves = [
        (10.5, 5.5, 3.6, 2.1, -18, -1),
        (16.0, 4.8, 3.8, 2.2, 8, -1),
        (21.5, 6.2, 4.0, 2.3, 22, -1),
        (26.5, 9.5, 3.8, 2.2, 38, -1),
        (27.0, 14.2, 3.5, 2.0, 50, -2),
        (19.5, 10.5, 3.4, 2.0, 15, -2),
    ]
    for cx, cy, rx, ry, ang, sh in back_leaves:
        draw_leaf_cluster(img, cx, cy, rx, ry, ang, shade_shift=sh)

    # Small side leaf sprouting outward-left from lower stem without blocking the under-arch gap
    draw_leaf_cluster(img, 3.5, 15.0, 2.6, 1.6, -32, shade_shift=0)

    # 4. Bowed red stem arching from left root (5,26) over clear gap (x=7..14, y=12..31) down to heavy berries
    p0 = (5.0, 26.5)
    p1 = (3.0, 7.5)
    p2 = (15.5, 5.2)
    p3 = (24.8, 16.5)

    stem_centers = []
    steps = 80
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * p1[0] + 3 * mt * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        by = (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * p1[1] + 3 * mt * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        rad = 1.45 - 0.45 * t
        stem_centers.append((bx, by, rad))

    # Secondary red branch dipping down to Bunch 1 (inner-right bunch)
    for i in range(21):
        t = i / 20.0
        bx = 16.5 + 1.2 * t
        by = 9.4 + 4.8 * t
        stem_centers.append((bx, by, 0.95))

    # Root flare spurs at base of red stem
    stem_centers.append((4.0, 27.0, 1.1))
    stem_centers.append((6.2, 27.0, 1.0))

    stem_pixels = {}
    for y in range(4, 29):
        for x in range(2, 28):
            best_d = 999.0
            nearest_cy = y
            nearest_cx = x
            for cx, cy, rad in stem_centers:
                d = math.hypot(x - cx, y - cy) / rad
                if d < best_d:
                    best_d = d
                    nearest_cx = cx
                    nearest_cy = cy
            if best_d <= 1.0:
                # Cylindrical 3/4 top-left shading on the woody red stem
                off = (x - nearest_cx) * 0.55 + (y - nearest_cy) * 0.85
                if off < -0.42:
                    col = P["red"][4]
                elif off < 0.05:
                    col = P["red"][3]
                elif off < 0.48:
                    col = P["red"][2]
                else:
                    col = P["red"][1]
                stem_pixels[(x, y)] = col

    render_layer(img, stem_pixels, P["red"][0])

    # 5. Upper-crown sunlit 3/4 leaves (positioned above the stem arch and crowning the two berry bunches)
    front_leaves = [
        (13.2, 5.6, 3.5, 2.0, -8, 0),
        (19.2, 6.6, 3.8, 2.2, 14, 0),
        (24.8, 10.5, 3.8, 2.2, 30, 0),
        (21.8, 13.8, 3.0, 1.7, 55, -1),
    ]
    for cx, cy, rx, ry, ang, sh in front_leaves:
        draw_leaf_cluster(img, cx, cy, rx, ry, ang, shade_shift=sh)

    # 6. Heavy Bunch 1 (inner-right bunch hanging from mid-arch twig, leaving x=7..13 arch completely open)
    bunch_1 = [
        (15.6, 14.8, 2.2),
        (19.4, 15.0, 2.2),
        (15.4, 18.2, 2.2),
        (19.2, 18.5, 2.2),
        (17.4, 20.0, 2.2),
        (17.4, 16.4, 2.5),
    ]
    for bx, by, br in bunch_1:
        draw_blueberry(img, bx, by, br)

    # Small separating leaf tip between Bunch 1 and Bunch 2 so the two bunches read distinctly
    draw_leaf_cluster(img, 22.0, 14.5, 2.4, 1.5, 48, shade_shift=0)

    # 7. Heavy Bunch 2 (outer-right bunch weighing the stem tip low toward the ground)
    bunch_2 = [
        (24.0, 18.6, 2.3),
        (28.0, 19.6, 2.2),
        (23.6, 22.6, 2.3),
        (28.0, 23.6, 2.2),
        (25.8, 25.6, 2.3),
        (25.2, 17.6, 2.3),
        (25.8, 21.4, 2.6),
    ]
    for bx, by, br in bunch_2:
        draw_blueberry(img, bx, by, br)

    return img


def make_samara_blade(x0, y0, x1, y1, shade_tier=0):
    blade = {}
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    # Perpendicular vector pointing generally upward-left vs downward-right
    px, py = -uy, ux
    if py > 0:
        px, py = -px, -py

    min_x = max(1, int(min(x0, x1)) - 4)
    max_x = min(30, int(max(x0, x1)) + 4)
    min_y = max(1, int(min(y0, y1)) - 4)
    max_y = min(14, int(max(y0, y1)) + 4)

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            rx = x - x0
            ry = y - y0
            along = (rx * ux + ry * uy) / length
            if along < -0.05 or along > 1.05:
                continue
            perp = rx * px + ry * py
            # Broad paddle-shaped wing: narrow neck at hub, broad rounded belly at 0.55..0.85
            if along < 0.0:
                half_w = 0.8 * (1.0 + along / 0.05)
            elif along <= 0.72:
                half_w = 0.95 + 1.25 * math.sin((along / 0.72) * (math.pi / 2.0))
            else:
                rem = max(0.0, (1.05 - along) / 0.33)
                half_w = 2.20 * math.sqrt(rem)

            # Slight asymmetry of samara wing (curved papery trailing belly)
            center_shift = -0.25 * math.sin(max(0.0, min(1.0, along)) * math.pi)
            dist_perp = perp - center_shift
            if abs(dist_perp) <= half_w:
                # Top-left spine ridge is thicker/brighter; bottom/right edge shows 3/4 depth
                norm_p = dist_perp / max(0.4, half_w)
                if norm_p > 0.42:
                    idx = min(5, 4 + shade_tier)
                elif norm_p > -0.25:
                    idx = min(5, 3 + shade_tier)
                elif norm_p > -0.72:
                    idx = max(1, 2 + shade_tier)
                else:
                    idx = 1

                # Subtle papery venation stripes along the broad blade
                if int(round(along * 8)) % 2 == 0 and -0.35 <= norm_p <= 0.35:
                    idx = max(2, idx - 1)

                col = P["floorwood"][idx]
                if shade_tier >= 1 and norm_p > 0.58 and 0.25 <= along <= 0.80:
                    col = P["cedar"][6]
                blade[(x, y)] = col

    # Reinforce 1px 3/4 front face thickness on lower rim of the horizontal/front blades
    if y1 >= 7.0:
        cols_x = {bx for (bx, _) in blade}
        for bx in cols_x:
            ys = [by for (qx, by) in blade if qx == bx]
            if len(ys) >= 2:
                ym = max(ys)
                blade[(bx, ym)] = P["floorwood"][1]

    return blade


def draw_sycamore_seed_cluster():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Damp soil patch & opaque contact shadows underneath the fallen seed cluster
    soil_body = {}
    soil_blobs = [
        (15.5, 8.8, 10.5, 5.2),
        (8.0, 10.5, 4.5, 3.2),
        (23.0, 10.5, 4.5, 3.2),
        (15.5, 11.8, 6.8, 3.0),
    ]
    for y in range(2, 15):
        for x in range(3, 29):
            if any(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0 for cx, cy, rx, ry in soil_blobs):
                if y <= 5:
                    col = P["soil"][3] if x <= 16 else P["soil"][2]
                elif y <= 11:
                    col = P["soil"][2] if (x + y) % 3 != 0 else P["soil"][1]
                else:
                    col = P["soil"][1]
                soil_body[(x, y)] = col

    # Textured soil granules visible in the notches between blades
    for sx, sy, sc in [
        (14, 3, P["soil"][4]), (15, 3, P["soil"][3]), (17, 4, P["soil"][3]),
        (6, 10, P["soil"][3]), (25, 10, P["soil"][2]),
        (14, 13, P["soil"][2]), (15, 13, P["soil"][3]), (17, 13, P["soil"][1]),
    ]:
        if (sx, sy) in soil_body:
            soil_body[(sx, sy)] = sc

    render_layer(img, soil_body, P["soil"][0])

    # Deep contact shadow under the blades & central hubs
    for y in range(6, 15):
        for x in range(5, 27):
            if ((x - 15.5) / 8.5) ** 2 + ((y - 9.5) / 3.8) ** 2 <= 1.0:
                put(img, x, y, P["darkwood"][0])

    # Outer ground contact shadow pixels under the 4 lower/mid wing tips
    for sx, sy in [
        (2, 10), (3, 10), (4, 10), (27, 10), (28, 10), (29, 10),
        (4, 15), (5, 15), (6, 15), (7, 15), (24, 15), (25, 15), (26, 15), (27, 15),
    ]:
        put(img, sx, sy, P["soil"][0])

    # 2. Pair 1 (Bottom/Back Pair): Upper-Left and Upper-Right broad honey-brown blades
    b_ul = make_samara_blade(14.0, 6.2, 4.2, 2.3, shade_tier=0)
    b_ur = make_samara_blade(17.0, 6.2, 26.8, 2.3, shade_tier=0)
    render_layer(img, b_ul, P["floorwood"][0])
    render_layer(img, b_ur, P["floorwood"][0])

    # 3. Pair 2 (Middle Pair): Mid-Left and Mid-Right broad honey-brown blades
    b_ml = make_samara_blade(13.2, 7.6, 2.2, 7.5, shade_tier=1)
    b_mr = make_samara_blade(17.8, 7.6, 28.8, 7.5, shade_tier=1)
    render_layer(img, b_ml, P["floorwood"][0])
    render_layer(img, b_mr, P["floorwood"][0])

    # 4. Pair 3 (Top/Front Pair): Lower-Left and Lower-Right broad honey-brown blades
    b_ll = make_samara_blade(14.2, 8.8, 4.8, 12.8, shade_tier=1)
    b_lr = make_samara_blade(16.8, 8.8, 26.2, 12.8, shade_tier=1)
    render_layer(img, b_ll, P["floorwood"][0])
    render_layer(img, b_lr, P["floorwood"][0])

    # 5. Three overlapping pairs of rounded seed hubs clustered tightly in the center
    def draw_seed_hub(cx, cy, bright=False):
        hub = {}
        for y in range(cy - 1, cy + 2):
            for x in range(cx - 1, cx + 2):
                dx, dy = x - cx, y - cy
                if abs(dx) == 1 and abs(dy) == 1 and dx + dy > 0:
                    continue
                if dx <= 0 and dy <= 0:
                    col = P["cedar"][6] if (dx == -1 and dy == -1 and bright) else P["floorwood"][5]
                elif dx + dy <= 0:
                    col = P["floorwood"][4]
                elif dy == 1:
                    col = P["floorwood"][1]
                else:
                    col = P["floorwood"][3]
                hub[(x, y)] = col
        render_layer(img, hub, P["floorwood"][0])

    # Back pair rounded hubs
    draw_seed_hub(14, 6, bright=False)
    draw_seed_hub(17, 6, bright=False)
    # Middle pair rounded hubs
    draw_seed_hub(13, 8, bright=True)
    draw_seed_hub(18, 8, bright=False)
    # Front top pair rounded hubs
    draw_seed_hub(15, 9, bright=True)
    draw_seed_hub(16, 9, bright=True)

    # Re-establish crisp central seam between the front paired nutlets & tiny stem pedicel
    put(img, 15, 8, P["cedar"][6])
    put(img, 16, 8, P["floorwood"][4])
    put(img, 16, 9, P["floorwood"][3])
    put(img, 15, 10, P["floorwood"][1])
    put(img, 16, 10, P["floorwood"][1])
    # Tiny woody stem stub uniting the cluster at top-center of hubs
    put(img, 15, 5, P["wood"][4])
    put(img, 16, 5, P["wood"][2])
    put(img, 15, 6, P["wood"][3])
    put(img, 16, 6, P["wood"][1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wild-pink-waterlily-bud", (32, 32), draw_waterlily_bud()),
        ("fa-blueberry-bent-sapling", (32, 32), draw_blueberry_sapling()),
        ("fa-fallen-sycamore-seed-cluster", (32, 16), draw_sycamore_seed_cluster()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()