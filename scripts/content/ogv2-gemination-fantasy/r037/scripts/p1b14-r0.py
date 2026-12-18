import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if rx > 0 and ry > 0:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    put_px(img, x, y, color)


def draw_stone_acorn():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Contact shadow (opaque dark pixels from asphalt/ink)
    sh0 = PAL["asphalt"][0]
    sh1 = PAL["asphalt"][1]
    fill_ellipse(img, 16, 28, 13.5, 2.5, sh1)
    fill_ellipse(img, 16, 28, 11.5, 1.8, sh0)

    # Low stone saddle (pavement ramp) - cradles the granite acorn
    sd = PAL["pavement"]
    # Back top rim of saddle peeking out behind acorn
    draw.rectangle([5, 19, 26, 22], fill=sd[3])
    draw.line([(6, 19), (25, 19)], fill=sd[5])

    # Granite Acorn Sculpture resting horizontally (concrete & stone ramps)
    # Stem on left (x=1..5), Cap (x=5..14), Smooth Nut Body tapering to point on right (x=13..30)
    gr = PAL["concrete"]
    cp = PAL["stone"]

    # 1. Nut body (smooth tapered granite point on right: x=13..30, center y=15)
    for x in range(13, 31):
        t = (x - 13) / 17.0  # 0.0 at cap base -> 1.0 at tapered point
        # Smooth acorn taper profile
        half_h = 7.4 * math.cos(t * math.pi * 0.46)
        if x == 30:
            half_h = 0.8
        cy = 15.0 + 0.6 * t
        y_top = int(round(cy - half_h))
        y_bot = int(round(cy + half_h))
        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot or x == 30:
                put_px(img, x, y, gr[0])
            else:
                # 3/4 top-left lighting across cylindrical/conical volume
                ny = (y - cy) / max(1.0, half_h)
                nx = t * 0.35
                light = -0.65 * ny - 0.25 * nx
                if light > 0.38:
                    col = gr[5]
                elif light > 0.15:
                    col = gr[4]
                elif light > -0.15:
                    col = gr[3]
                elif light > -0.45:
                    col = gr[2]
                else:
                    col = gr[1]
                # Subtle granite speckles
                if (x * 7 + y * 13) % 19 == 0 and col in (gr[3], gr[4]):
                    col = gr[5] if col == gr[4] else gr[2]
                elif (x * 11 + y * 5) % 23 == 0 and col in (gr[2], gr[3]):
                    col = gr[1]
                put_px(img, x, y, col)

    # Specular granite ridge highlight along top-left plane of nut
    for x in range(15, 26):
        y_hi = 10 + (x - 15) // 4
        put_px(img, x, y_hi, gr[6])
        if x < 22:
            put_px(img, x, y_hi + 1, gr[5])
    # Point outline cleanup
    put_px(img, 30, 15, gr[0])
    put_px(img, 30, 16, gr[0])
    put_px(img, 29, 14, gr[0])
    put_px(img, 29, 17, gr[0])
    put_px(img, 29, 15, gr[4])
    put_px(img, 29, 16, gr[2])

    # 2. Knobbly Acorn Cap (cupule) on left (x=5..15, slightly wider than nut, overhanging lip at x=14..15)
    for x in range(5, 16):
        t = (x - 5) / 10.0  # 0 at left dome -> 1 at right lip
        if x <= 8:
            half_h = 4.5 + (x - 5) * 1.25
        elif x <= 13:
            half_h = 8.3 + (x - 8) * 0.15
        else:
            half_h = 8.6 - (x - 13) * 0.4
        # Slight curve of cap rim
        cy = 15.0
        y_top = int(round(cy - half_h))
        y_bot = int(round(cy + half_h))
        for y in range(y_top, y_bot + 1):
            is_edge = (
                y == y_top
                or y == y_bot
                or (x == 5 and (y <= y_top + 1 or y >= y_bot - 1))
                or (x == 15 and (y <= y_top + 2 or y >= y_bot - 2))
            )
            if x == 5 or is_edge:
                put_px(img, x, y, cp[0])
            elif x == 15:
                # Curved cap rim shadow/edge overlapping nut
                put_px(img, x, y, cp[0])
            else:
                ny = (y - cy) / max(1.0, half_h)
                # Knobbly diamond scale pattern
                knob = ((x + y) % 3 == 0) and ((x - y) % 3 != 0)
                pit = ((x + y) % 3 == 2) and (x % 2 == 1)
                if ny < -0.45:
                    base_idx = 5
                elif ny < -0.1:
                    base_idx = 4
                elif ny < 0.25:
                    base_idx = 3
                elif ny < 0.6:
                    base_idx = 2
                else:
                    base_idx = 1

                if knob:
                    base_idx = min(6, base_idx + 1)
                elif pit:
                    base_idx = max(1, base_idx - 1)
                put_px(img, x, y, cp[base_idx])

    # Cap lip highlight & cast shadow onto nut at x=15..16
    for y in range(8, 23):
        if 8 <= y <= 22:
            put_px(img, 14, y, cp[5] if y < 13 else (cp[3] if y < 18 else cp[1]))
            put_px(img, 15, y, cp[0])
        if 9 <= y <= 21:
            # Soft contact shadow cast by cap rim onto granite nut
            cur = img.getpixel((16, y))
            if cur in gr[2:]:
                idx = gr.index(cur)
                put_px(img, 16, y, gr[max(1, idx - 2)])

    # 3. Short bent stem on left end of cap (x=1..5, y=13..18, bending down-left)
    stem_pixels = {
        (5, 13): cp[0], (5, 14): cp[4], (5, 15): cp[3], (5, 16): cp[1], (5, 17): cp[0],
        (4, 13): cp[0], (4, 14): cp[5], (4, 15): cp[3], (4, 16): cp[2], (4, 17): cp[0],
        (3, 14): cp[0], (3, 15): cp[4], (3, 16): cp[3], (3, 17): cp[1], (3, 18): cp[0],
        (2, 15): cp[0], (2, 16): cp[4], (2, 17): cp[2], (2, 18): cp[1], (2, 19): cp[0],
        (1, 16): cp[0], (1, 17): cp[0], (1, 18): cp[0],
    }
    for (sx, sy), scol in stem_pixels.items():
        put_px(img, sx, sy, scol)

    # 4. Front & side blocks of low stone saddle cradling the acorn (y=20..28, x=4..27)
    # Saddle has raised left/right bolsters (y=20..27) and a curved U-dip in the middle (y=22..27)
    for x in range(4, 28):
        # U-shaped cradle top curve
        dist_center = abs(x - 16.0)
        if dist_center > 7.5:
            top_y = 20
        elif dist_center > 4.5:
            top_y = 21
        else:
            top_y = 22

        bot_y = 27 if 6 <= x <= 25 else 26
        for y in range(top_y, bot_y + 1):
            # Outline of saddle
            if (
                x == 4
                or x == 27
                or y == bot_y
                or (x == 5 and y == 27)
                or (x == 26 and y == 27)
                or y == top_y
            ):
                put_px(img, x, y, sd[0])
            elif y == top_y + 1:
                # Top plane bevel of low stone saddle (3/4 view top ledge)
                if x < 11:
                    put_px(img, x, y, sd[5])
                elif x > 21:
                    put_px(img, x, y, sd[4])
                else:
                    # Under-acorn recessed cradle lip in shadow
                    put_px(img, x, y, sd[1])
            elif y == top_y + 2 and (x < 9 or x > 22):
                # Front upper highlight edge of bolsters
                put_px(img, x, y, sd[4] if x < 16 else sd[3])
            else:
                # Front carved stone face with block joints
                shade = sd[3] if x < 15 else sd[2]
                if y == bot_y - 1:
                    shade = sd[1]
                # Vertical carved block seams at x=10 and x=21
                if x in (10, 21):
                    shade = sd[1]
                elif x in (11, 22) and y < bot_y - 1:
                    shade = sd[4] if x == 11 else sd[3]
                put_px(img, x, y, shade)

    # Moss/weathering accent & highlight pixels on saddle corners for crisp 1x read
    put_px(img, 5, 21, sd[6])
    put_px(img, 6, 21, sd[6])
    put_px(img, 25, 21, sd[4])

    return img


def draw_marigold_blossom(img, cx, cy, variant=0):
    org = PAL["orange"]
    yel = PAL["yellow"]
    # Ruffled 3x3 / 4x4 marigold pom-pom cluster
    # Dark outer petal base
    coords_outer = [(-1, -1), (0, -2), (1, -1), (-2, 0), (2, 0), (-1, 1), (1, 1), (0, 2)]
    for dx, dy in coords_outer:
        if variant == 2:  # shaded blossom
            col = org[1] if (dy > 0 or dx > 0) else org[2]
        else:
            col = org[1] if (dy >= 1 or dx >= 1) else org[3]
        put_px(img, cx + dx, cy + dy, col)

    # Mid petals
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            if variant == 0:  # bright top-left blossom
                col = yel[4] if (dx <= 0 and dy <= 0) else (org[4] if dy <= 0 else org[3])
            elif variant == 1:  # warm orange mid blossom
                col = org[5] if (dx <= 0 and dy <= 0) else (org[4] if dy <= 0 else org[2])
            else:  # lower/shaded blossom
                col = org[4] if (dx <= 0 and dy <= 0) else org[2]
            put_px(img, cx + dx, cy + dy, col)

    # Bright ruffled center
    if variant == 0:
        put_px(img, cx, cy, yel[5])
        put_px(img, cx - 1, cy - 1, yel[4])
    elif variant == 1:
        put_px(img, cx, cy, org[5])
    else:
        put_px(img, cx, cy, org[4])


def draw_garland_basket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Contact shadow under basket and foreground flower ring
    sh0 = PAL["asphalt"][0]
    sh1 = PAL["asphalt"][1]
    fill_ellipse(img, 15, 25, 13.5, 3.8, sh1)
    fill_ellipse(img, 15, 25, 11.5, 2.8, sh0)
    # Extra shadow under front tipped flower ring touching ground (y=28..30)
    fill_ellipse(img, 18, 29, 8.5, 2.0, sh1)
    fill_ellipse(img, 18, 29, 6.8, 1.3, sh0)

    rd = PAL["red"]
    mp = PAL["maple"]
    org = PAL["orange"]
    yel = PAL["yellow"]
    fol = PAL["foliage"]

    # 1. Back half of low red wicker basket (3/4 top-down ellipse opening: center=(15, 13), rx=12, ry=5.5)
    # Interior dark cavity first
    fill_ellipse(img, 15, 14, 11.5, 5.2, mp[0])
    fill_ellipse(img, 15, 14, 10.5, 4.4, mp[1])

    # Back braided rim (y=7..14)
    for x in range(3, 28):
        dx = (x - 15.0) / 12.0
        if abs(dx) <= 1.0:
            ry_outer = 5.5 * math.sqrt(1.0 - dx * dx)
            y_rim = int(round(13.5 - ry_outer))
            put_px(img, x, y_rim - 1, rd[0])
            weave_hi = rd[4] if (x % 3 != 0 and x < 20) else rd[3]
            put_px(img, x, y_rim, weave_hi)
            put_px(img, x, y_rim + 1, rd[2])

    # 2. Thick loops of orange marigolds mounded inside basket
    # Small green calyxes/stems tucked between loops
    leaf_pts = [(7, 13), (8, 12), (14, 10), (21, 11), (23, 13), (12, 15), (19, 15), (10, 11)]
    for lx, ly in leaf_pts:
        put_px(img, lx, ly, fol[1])
        put_px(img, lx + 1, ly, fol[3])
        put_px(img, lx, ly - 1, fol[4])

    # Coiled garland arches filling the basket top plane (y=6..17, x=5..25)
    back_loop_centers = [
        (8, 11, 1), (10, 9, 0), (13, 8, 0), (16, 8, 1), (19, 9, 0), (22, 11, 1),
        (7, 13, 2), (24, 13, 2),
        (10, 12, 0), (12, 11, 1), (15, 10, 0), (18, 11, 1), (21, 12, 2),
        (9, 14, 1), (12, 14, 0), (15, 13, 0), (18, 13, 1), (21, 14, 2),
        (11, 16, 1), (14, 15, 0), (17, 15, 1), (20, 16, 2),
    ]
    # Outline base behind mounded flowers
    for bx, by, _ in back_loop_centers:
        fill_ellipse(img, bx, by, 2.5, 2.3, org[0])
    for bx, by, var in back_loop_centers:
        draw_marigold_blossom(img, bx, by, var)

    # 3. Low red wicker basket front wall & near braided rim (y=13..25, x=2..28)
    for x in range(3, 28):
        dx = (x - 15.0) / 12.2
        if abs(dx) > 1.0:
            continue
        curve = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_rim_top = int(round(13.8 + 4.8 * curve))
        y_bot = int(round(19.5 + 5.8 * curve))

        for y in range(y_rim_top, y_bot + 1):
            # Side & bottom outlines in darkest red ramp shade
            is_side = (x == 3 or x == 27) or (abs(dx) > 0.92 and y > y_rim_top + 1)
            if y == y_bot or is_side:
                put_px(img, x, y, rd[0])
            elif y == y_rim_top:
                # Top edge of near rim outline
                put_px(img, x, y, rd[0])
            elif y == y_rim_top + 1:
                # Thick rolled braided wicker rim (lit on left/center, shaded right)
                seg = (x // 2) % 2
                if x < 18:
                    col = rd[5] if seg == 0 else rd[4]
                else:
                    col = rd[4] if seg == 0 else rd[3]
                put_px(img, x, y, col)
            elif y == y_rim_top + 2:
                # Under-lip of rim
                put_px(img, x, y, rd[1] if x > 18 else rd[2])
            else:
                # Woven wicker basket front face (checker/basketweave ribs)
                wy = y - (y_rim_top + 3)
                rib = ((x + (wy % 2) * 2) % 4)
                # Horizontal lighting across curved cylinder
                if x < 9:
                    base = 3
                elif x < 17:
                    base = 4
                elif x < 22:
                    base = 3
                else:
                    base = 2

                if y >= y_bot - 1:
                    base = max(1, base - 2)

                if rib == 0:
                    idx = max(1, base - 2)
                elif rib in (1, 2):
                    idx = min(5, base)
                else:
                    idx = max(1, base - 1)

                # Horizontal weave shadow row
                if wy % 2 == 1 and rib in (1, 2):
                    idx = max(1, idx - 1)

                put_px(img, x, y, rd[idx])

    # Clean outer basket side outlines at x=2 and x=28 for roundness
    for y in range(13, 21):
        put_px(img, 2, y, rd[0])
        put_px(img, 28, y, rd[0])
        if 14 <= y <= 19:
            put_px(img, 3, y, rd[3] if y < 17 else rd[2])
            put_px(img, 27, y, rd[1])

    # Small woven side handles on left & right rims
    for dy, c_l, c_r in [(-1, rd[0], rd[0]), (0, rd[4], rd[3]), (1, rd[2], rd[1]), (2, rd[0], rd[0])]:
        put_px(img, 1, 14 + dy, rd[0])
        put_px(img, 2, 14 + dy, c_l)
        put_px(img, 29, 14 + dy, c_r)
        put_px(img, 30, 14 + dy, rd[0])

    # 4. Complete marigold flower ring tipped over the near rim and touching the ground!
    # Ring center around (18, 22), tilted in 3/4 space: top arc hooks over near rim at y=16..18,
    # bottom arc rests right on the ground at y=27..29, leaving an unmistakable hollow center showing the red wicker behind it!
    ring_blossoms = []
    num_flowers = 14
    for i in range(num_flowers):
        ang = (2.0 * math.pi * i) / num_flowers
        # Tilted oval ring: rx=6.8, ry=5.6, tilted slightly right
        fx = int(round(17.5 + 6.6 * math.cos(ang)))
        fy = int(round(22.5 + 5.5 * math.sin(ang)))
        if math.sin(ang) < -0.2:
            var = 0  # top of ring catching top-left light over rim
        elif math.cos(ang) < 0.2 and math.sin(ang) < 0.6:
            var = 1  # mid-lit left/bottom
        else:
            var = 2  # shaded bottom-right touching floor
        ring_blossoms.append((fx, fy, var))

    # Cast dark contact shadow of the tipped ring onto the front basket wall
    for fx, fy, _ in ring_blossoms:
        for sy in range(fy - 1, fy + 3):
            for sx in range(fx - 1, fx + 3):
                if 0 <= sx < 32 and 0 <= sy < 32:
                    cur = img.getpixel((sx, sy))
                    if cur in rd[2:]:
                        put_px(img, sx, sy, rd[1])

    # Dark orange/foliage garland thread + outline connecting the ring
    for fx, fy, _ in ring_blossoms:
        fill_ellipse(img, fx, fy, 2.3, 2.1, org[0])

    # Green leaf accents along the garland ring
    for i in range(0, num_flowers, 3):
        fx, fy, _ = ring_blossoms[i]
        put_px(img, fx - 2, fy, fol[1])
        put_px(img, fx - 1, fy + 1, fol[3])

    # Render each blossom on the complete foreground ring
    for fx, fy, var in ring_blossoms:
        draw_marigold_blossom(img, fx, fy, var)

    # Extra crisp dark outline around outer & inner hole of the ring so the loop reads clearly at 1x
    for y in range(15, 31):
        for x in range(8, 28):
            c = img.getpixel((x, y))
            if c in org[1:] or c in yel[1:]:
                # Check 4-neighbors; if transparent or basket red, ensure clean dark border where needed
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < 32 and 0 <= ny < 32:
                        nc = img.getpixel((nx, ny))
                        if nc[3] == 0 and ny >= 26:
                            put_px(img, nx, ny, org[0])

    return img


def draw_folding_hymn_stand():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Contact shadow directly on floor under the X-crossed walnut boards
    sh0 = PAL["asphalt"][0]
    sh1 = PAL["asphalt"][1]
    fill_ellipse(img, 16, 27, 13.0, 3.0, sh1)
    fill_ellipse(img, 16, 27, 10.5, 2.0, sh0)

    wd = PAL["wood"]       # Rich walnut ramp (7 shades)
    dw = PAL["darkwood"]   # Deep walnut shadow accents
    bl = PAL["blue"]       # Open blue hymnal cover
    nv = PAL["navy"]       # Deep blue spine/cover shadow
    cr = PAL["cream"]      # Cream pages
    yl = PAL["yellow"]     # Gold ribbon

    # Structure of an X-crossed floor Koran/Hymn stand (Rehal / folding lectern) in 3/4 top-down view:
    # Two wide walnut boards (full depth in 3/4 perspective, receding back-up by dx=+3, dy=-5)
    # cross in a central interlocked X hinge at y=18..22, resting directly on the floor at y=27..29,
    # while their upper wings cradle an open blue hymnal (y=5..18) with cream pages and a gold ribbon hanging down the front!

    # Board B (slopes from bottom-right foot up-left to top-left cradle wing)
    # Drawn partially behind Board A on the lower half, and interlocking at center.
    # Let's draw back/receding board planes first, then front faces of the two wide crossing boards, then the open hymnal, then front board lip & gold ribbon.

    # Helper to draw a wide 3D walnut board with thickness and depth vector (extruded back-up for 3/4 view)
    # Board 1 (Left-foot to Top-Right wing): front face runs from bottom-left (4,27)..(9,29) up-right to (24,12)..(28,14), extruded back-left (-4, -5)
    # Actually, in strict 3/4 top-down view looking directly at the front of the open book:
    # Both boards extend from FRONT edge (near viewer, y_front) to BACK edge (away from viewer, y_back = y_front - 6)!
    # Looking from the front:
    # - Board L2R slopes from Bottom-Left foot (x=4..9, y=28) UP-RIGHT through center X (x=15..17, y=20) to Top-Right support wing (x=24..28, y=13).
    #   And because it is a WIDE board in 3/4 view, it extends BACKWARD (up on screen by 6..7 px, shifted slightly by 0..1 px) creating a clearly visible 3/4 top/depth plane!
    # - Board R2L slopes from Bottom-Right foot (x=22..27, y=28) UP-LEFT through center X (x=15..17, y=20) to Top-Left support wing (x=3..7, y=13),
    #   also extending BACKWARD by 6..7 px!

    # 1. Back underside / receding wide planes of the X-boards (visible under and to the sides of the book)
    # Board R2L (Bottom-Right foot -> Top-Left wing), wide plane receding 6px up:
    poly_r2l_wide = [(26, 28), (29, 22), (8, 6), (4, 12)]
    draw.polygon(poly_r2l_wide, fill=wd[2])

    # Board L2R (Bottom-Left foot -> Top-Right wing), wide plane receding 6px up:
    poly_l2r_wide = [(5, 28), (2, 22), (23, 6), (27, 12)]
    draw.polygon(poly_l2r_wide, fill=wd[4])

    # Wood grain & 3/4 shading on the wide receding board surfaces before front thickness & book
    for y in range(6, 29):
        for x in range(2, 30):
            c = img.getpixel((x, y))
            if c == wd[4]:  # L2R top-facing wide board surface (tilted toward top-left light!)
                grain = ((x + y * 2) % 5 == 0)
                if y > 19:  # Lower left leg visible below crossing
                    put_px(img, x, y, wd[4] if not grain else wd[3])
                else:
                    put_px(img, x, y, wd[5] if not grain else wd[4])
            elif c == wd[2]:  # R2L wide board surface (tilted away from top-left light -> darker)
                grain = ((x - y * 2) % 5 == 0)
                put_px(img, x, y, wd[2] if not grain else wd[1])

    # Back-most outer outlines of the wide walnut boards
    draw.line([(2, 22), (5, 28)], fill=wd[0])
    draw.line([(2, 22), (12, 14)], fill=wd[0])
    draw.line([(29, 22), (26, 28)], fill=wd[0])
    draw.line([(29, 22), (19, 14)], fill=wd[0])

    # 2. Front edge thickness (2-3px thick walnut planks) of the X-crossing boards on the floor!
    # First draw R2L front plank edge (Bottom-Right foot (25,29)->(27,27) up-left to Top-Left wing (3,13)->(5,11))
    for x in range(3, 28):
        # Centerline of R2L front plank edge: y_c = 12.5 + (x - 4) * (15.5 / 22.0)
        yc = 12.5 + (x - 4) * 0.68
        y0 = int(round(yc - 1.6))
        y1 = int(round(yc + 1.6))
        for y in range(y0, y1 + 1):
            if y == y0 or y == y1 or x == 3 or x == 27:
                put_px(img, x, y, wd[0])
            elif y == y0 + 1:
                put_px(img, x, y, wd[4] if x < 16 else wd[3])
            else:
                put_px(img, x, y, wd[2] if x < 16 else wd[1])

    # Next draw L2R front plank edge crossing over/interlocking at center X (Bottom-Left foot (4,27)->(6,29) up-right to Top-Right wing (26,11)->(28,13))
    for x in range(4, 29):
        yc = 27.5 - (x - 5) * 0.68
        y0 = int(round(yc - 1.6))
        y1 = int(round(yc + 1.6))
        for y in range(y0, y1 + 1):
            if y == y0 or y == y1 or x == 4 or x == 28:
                put_px(img, x, y, wd[0])
            elif y == y0 + 1:
                put_px(img, x, y, wd[5] if x < 18 else wd[4])
            else:
                put_px(img, x, y, wd[3] if x < 18 else wd[2])

    # Halved-joint interlocking notch detail right at the X center (x=15..17, y=19..22)
    put_px(img, 15, 20, wd[0])
    put_px(img, 16, 20, wd[5])
    put_px(img, 16, 21, wd[2])
    put_px(img, 17, 21, wd[0])

    # Clean flat floor contact feet at bottom-left (x=4..8, y=28..29) and bottom-right (x=23..27, y=28..29)
    for fx in range(4, 8):
        put_px(img, fx, 28, wd[3] if fx < 7 else wd[2])
        put_px(img, fx, 29, wd[0])
    put_px(img, 3, 28, wd[0])
    for fx in range(24, 28):
        put_px(img, fx, 28, wd[2] if fx < 26 else wd[1])
        put_px(img, fx, 29, wd[0])
    put_px(img, 28, 28, wd[0])

    # Decorative carved wooden finials/ears at top-left and top-right tips of the X-boards peeking beside the open hymnal
    # Left walnut board tip (x=1..5, y=8..13)
    draw.polygon([(1, 10), (4, 7), (6, 9), (3, 13)], fill=wd[4], outline=wd[0])
    put_px(img, 3, 9, wd[6])
    put_px(img, 4, 8, wd[5])
    # Right walnut board tip (x=26..30, y=8..13)
    draw.polygon([(30, 10), (27, 7), (25, 9), (28, 13)], fill=wd[3], outline=wd[0])
    put_px(img, 27, 8, wd[4])
    put_px(img, 28, 10, wd[2])

    # Shadow cast into the V-cradle under the book (y=15..19, x=11..20)
    for y in range(15, 20):
        for x in range(11, 21):
            cur = img.getpixel((x, y))
            if cur in wd[2:]:
                put_px(img, x, y, dw[2])

    # 3. Open Blue Hymnal cradled in the V-trough of the X-stand (3/4 top-down view: y=4..19, x=4..27)
    # Left & Right blue hardcover boards sticking out around the cream pages
    # Left blue cover wing: tilts into the V-trough from left edge x=4 down to center spine x=15..16
    left_cover = [(6, 4), (15, 6), (15, 18), (4, 15)]
    right_cover = [(16, 6), (25, 4), (27, 15), (16, 18)]
    draw.polygon(left_cover, fill=bl[3], outline=bl[0])
    draw.polygon(right_cover, fill=bl[2], outline=bl[0])

    # Blue spine dipping in the center V-gutter (x=15..16, y=6..19)
    for y in range(6, 20):
        put_px(img, 15, y, nv[2] if y < 17 else nv[0])
        put_px(img, 16, y, nv[1] if y < 17 else nv[0])
    put_px(img, 15, 19, bl[0])
    put_px(img, 16, 19, bl[0])

    # Highlight left outer edge of blue cover, shade right outer edge
    for y in range(5, 15):
        lx = 6 - (y - 5) // 4
        rx = 25 + (y - 5) // 4
        put_px(img, lx + 1, y, bl[4])
        put_px(img, rx - 1, y, bl[1])

    # Thick Cream Page Blocks resting open on the blue covers (3/4 top plane + front page-stack thickness!)
    # Left open page top surface (tilted down toward spine -> brightly lit from top-left!)
    for x in range(6, 16):
        # V-curve arch of open pages
        dx = x - 6
        # Slight arch: rises at dx=4, dips into spine at dx=9
        arch = -0.8 * math.sin((dx / 9.0) * math.pi) + (dx / 9.0) * 1.8
        y_top = int(round(5.0 + arch))
        y_front_edge = int(round(13.5 + arch))

        # Top page face
        for y in range(y_top, y_front_edge + 1):
            if y == y_top:
                put_px(img, x, y, cr[1])
            else:
                # Lit left page: bright cream with spine gutter shading at x=14..15
                if x == 15:
                    col = cr[2]
                elif x == 14:
                    col = cr[3]
                elif x <= 9 and y <= y_top + 3:
                    col = cr[6]
                else:
                    col = cr[5]
                put_px(img, x, y, col)

        # Front thickness of left page stack (2px thick cream block edge showing layered pages)
        put_px(img, x, y_front_edge + 1, cr[3] if x < 14 else cr[2])
        put_px(img, x, y_front_edge + 2, cr[2] if x < 14 else cr[1])
        # Blue bottom cover rim visible underneath front page stack
        put_px(img, x, y_front_edge + 3, bl[3] if x < 13 else bl[2])
        put_px(img, x, y_front_edge + 4, bl[0])

    # Right open page top surface (angled slightly toward top-left light near spine, curving away on right)
    for x in range(16, 26):
        dx = 25 - x
        arch = -0.8 * math.sin((dx / 9.0) * math.pi) + (dx / 9.0) * 1.8
        y_top = int(round(5.0 + arch))
        y_front_edge = int(round(13.5 + arch))

        for y in range(y_top, y_front_edge + 1):
            if y == y_top:
                put_px(img, x, y, cr[1])
            else:
                if x == 16:
                    col = cr[1]  # Gutter shadow right of center crease
                elif x == 17:
                    col = cr[5]  # Bright roll of right page catching top-left light
                elif x <= 21:
                    col = cr[4]
                else:
                    col = cr[3]
                put_px(img, x, y, col)

        # Front thickness of right page stack
        put_px(img, x, y_front_edge + 1, cr[2])
        put_px(img, x, y_front_edge + 2, cr[1])
        # Blue bottom cover rim underneath right page stack
        put_px(img, x, y_front_edge + 3, bl[2] if x < 22 else bl[1])
        put_px(img, x, y_front_edge + 4, bl[0])

    # Outer side edges of page blocks & blue covers
    for y in range(5, 16):
        put_px(img, 5, y, bl[0])
        if y < 14:
            put_px(img, 6, y, cr[2])
        put_px(img, 26, y, bl[0])
        if y < 14:
            put_px(img, 25, y, cr[1])

    # Tiny hymn text / musical staff lines suggested on the open cream pages
    for row_offset in (3, 5, 7):
        for lx in range(8, 14):
            if lx != 11:
                ly = 5 + row_offset + (1 if lx >= 12 else 0)
                put_px(img, lx, ly, cr[2])
        for rx in range(18, 24):
            if rx != 21:
                ry = 5 + row_offset + (1 if rx <= 19 else 0)
                put_px(img, rx, ry, cr[2])

    # 4. Single Gold Ribbon bookmark emerging from the hymnal gutter and hanging down the front!
    # Starts tucked in spine at (15..16, 8..16), drapes over the front bottom crease at y=16..18,
    # and hangs vertically down the front over the crossed X-hinge to y=26 with a swallowtail V-notch tip.
    # Ribbon trace in spine gutter:
    for y in range(9, 17):
        put_px(img, 15, y, yl[3] if y < 14 else yl[4])

    # Ribbon draping over front lip & hanging down front (x=14..17, y=16..26)
    ribbon_rows = [
        # (y, x_left_outline, x_gold1, x_gold2, x_right_outline)
        (16, 14, (15, yl[5]), (16, yl[4]), 17),
        (17, 14, (15, yl[5]), (16, yl[3]), 17),
        (18, 14, (15, yl[4]), (16, yl[3]), 17),
        (19, 14, (15, yl[4]), (16, yl[2]), 17),
        (20, 14, (15, yl[5]), (16, yl[3]), 17),
        (21, 15, (16, yl[4]), (17, yl[3]), 18),
        (22, 15, (16, yl[4]), (17, yl[2]), 18),
        (23, 15, (16, yl[3]), (17, yl[2]), 18),
        (24, 15, (16, yl[4]), (17, yl[2]), 18),
    ]
    for ry, xlo, (xg1, cg1), (xg2, cg2), xro in ribbon_rows:
        put_px(img, xlo, ry, yl[0])
        put_px(img, xg1, ry, cg1)
        put_px(img, xg2, ry, cg2)
        put_px(img, xro, ry, yl[0])

    # Swallowtail notched gold ribbon tip at y=25..26
    put_px(img, 15, 25, yl[0])
    put_px(img, 16, 25, yl[4])
    put_px(img, 17, 25, yl[3])
    put_px(img, 18, 25, yl[0])
    put_px(img, 15, 26, yl[0])
    put_px(img, 16, 26, yl[0])
    put_px(img, 17, 26, yl[0])
    put_px(img, 18, 26, yl[0])

    return img


def verify_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-temple-stone-acorn": draw_stone_acorn(),
        "fa-temple-garland-basket": draw_garland_basket(),
        "fa-temple-folding-hymn-stand": draw_folding_hymn_stand(),
    }

    for sprite_id, img in sprites.items():
        verify_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()