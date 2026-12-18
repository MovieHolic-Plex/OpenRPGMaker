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

TRANSPARENT = (0, 0, 0, 0)


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def get_px(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))
    return TRANSPARENT


def outline_mask(mask_set, w, h):
    """Return boundary pixels inside mask_set that touch a non-mask neighbor (4-connected)."""
    edge = set()
    for x, y in mask_set:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < w and 0 <= ny < h) or (nx, ny) not in mask_set:
                edge.add((x, y))
                break
    return edge


def draw_desert_olive_bonsai():
    """32x48: Squat olive tree growing directly from sand, thick split trunk around clear hollow, two low silver-green crowns."""
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    rng = random.Random(101)

    cream = PAL["cream"]
    soil = PAL["soil"]
    wood = PAL["wood"]
    midori = PAL["midori"]
    moss = PAL["moss"]

    # 1. Desert sand mound in 3/4 view (y=33..46, x=2..29) + soft opaque contact shadow
    sand_mask = set()
    for y in range(32, 47):
        for x in range(1, 31):
            # Asymmetric dune hummock wider across middle-front
            cx = 15.5 + 0.7 * math.sin((y - 34) * 0.45)
            cy = 39.7
            rx = 13.6
            ry = 5.9 if y >= cy else 5.2
            wave = 0.08 * math.sin(x * 0.42)
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + wave
            if d <= 1.0:
                sand_mask.add((x, y))

    sand_edge = outline_mask(sand_mask, w, h)
    for x, y in sand_mask:
        if (x, y) in sand_edge:
            # Contact shadow along lowest boundary, cream[0] material outline elsewhere
            if y >= 44:
                put_px(img, x, y, soil[0] if y >= 45 else cream[0])
            else:
                put_px(img, x, y, cream[0])
        else:
            # Top plane of sand mound (y <= 41) vs front sand thickness (y >= 42)
            in_tree_shadow = (((x - 18.0) / 8.5) ** 2 + ((y - 39.2) / 3.2) ** 2) <= 1.0
            if y >= 44:
                col = cream[1]
            elif y >= 42:
                col = cream[2] if x < 21 else cream[1]
            elif in_tree_shadow:
                col = cream[2] if (x + y) % 3 == 0 else cream[3]
            else:
                # Top-left wind-lit sand plane
                light = (18 - x) * 0.35 + (39 - y) * 0.85
                if light > 3.8:
                    col = cream[5]
                elif light > 0.5:
                    col = cream[4]
                else:
                    col = cream[3]
            put_px(img, x, y, col)

    # Wind-blown sand ripple highlights on top-left dune face
    for rx, ry in [(5, 37), (6, 37), (7, 36), (8, 36), (6, 39), (7, 39), (8, 38), (23, 37), (24, 38)]:
        if (rx, ry) in sand_mask and (rx, ry) not in sand_edge:
            put_px(img, rx, ry, cream[6] if rx < 12 else cream[4])

    # 2. Thick gnarled trunk split around a clear central hollow, emerging directly from sand
    trunk_mask = set()

    def add_blob(cx, cy, rx, ry, target):
        for yy in range(int(cy - ry - 2), int(cy + ry + 3)):
            for xx in range(int(cx - rx - 2), int(cx + rx + 3)):
                if 0 <= xx < w and 0 <= yy < h:
                    if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0:
                        target.add((xx, yy))

    # Gnarled wide root base planted straight into sand (y=35..41)
    for cx, cy, rx, ry in [
        (10.0, 38.5, 4.8, 2.5),
        (15.5, 37.5, 4.2, 2.3),
        (21.2, 38.8, 4.8, 2.5),
        (7.2, 39.6, 2.3, 1.4),
        (24.2, 40.0, 2.4, 1.4),
        # Left thick arching trunk pillar (x=6..13, y=21..37)
        (9.5, 35.0, 3.6, 2.8),
        (8.8, 31.2, 3.5, 3.2),
        (9.3, 27.2, 3.5, 3.0),
        (10.8, 23.8, 3.6, 2.8),
        (9.5, 20.5, 3.3, 2.6),
        # Right thick arching trunk pillar (x=18..25, y=22..37)
        (21.6, 35.2, 3.6, 2.8),
        (22.2, 31.4, 3.5, 3.2),
        (21.6, 27.8, 3.4, 3.0),
        (20.0, 24.8, 3.5, 2.6),
        (21.8, 22.4, 3.3, 2.5),
        # Upper saddle bridge beneath the two crowns (y=21..25)
        (15.4, 23.4, 4.8, 2.2),
    ]:
        add_blob(cx, cy, rx, ry, trunk_mask)

    # Clear central hollow carved cleanly right through the split trunk
    hollow_clear = set()
    hollow_inner_wall = set()
    for y in range(26, 35):
        for x in range(13, 19):
            d = ((x - 15.5) / 2.8) ** 2 + ((y - 30.2) / 4.4) ** 2
            if d <= 0.66:
                hollow_clear.add((x, y))
            elif d <= 1.05:
                hollow_inner_wall.add((x, y))

    trunk_mask -= hollow_clear

    trunk_edge = outline_mask(trunk_mask, w, h)
    for x, y in trunk_mask:
        if (x, y) in trunk_edge:
            # Blend bottom root tips naturally into sand without a harsh box line
            if y >= 39 and (x, y + 1) in sand_mask:
                put_px(img, x, y, wood[1] if x > 15 else wood[2])
            else:
                put_px(img, x, y, wood[0])
        elif (x, y) in hollow_inner_wall:
            # 3D inner bark thickness inside the hollow: top/left inner wall shaded, lower-right rim lit
            if x <= 15 or y <= 28:
                put_px(img, x, y, wood[1])
            else:
                put_px(img, x, y, wood[4])
        else:
            # Bark cylindrical volume + twisted olive grain lines
            pillar_cx = 9.5 if x < 15.5 else 21.3
            nx = (x - pillar_cx) / 3.6
            grain = math.sin(x * 1.15 + y * 0.55) * 0.38
            under_crown = y <= 23
            val = -nx * 1.35 + (34 - y) * 0.05 + grain - (0.9 if under_crown else 0.0)
            if val > 1.05:
                col = wood[6]
            elif val > 0.45:
                col = wood[5]
            elif val > -0.15:
                col = wood[4]
            elif val > -0.75:
                col = wood[3]
            elif val > -1.25:
                col = wood[2]
            else:
                col = wood[1]
            put_px(img, x, y, col)

    # Ensure central hollow is completely clear (transparent through sky, back sand visible at base of opening)
    for x, y in hollow_clear:
        if y >= 34:
            put_px(img, x, y, cream[1] if x >= 16 else cream[2])
        elif y == 33:
            put_px(img, x, y, cream[0])
        else:
            put_px(img, x, y, TRANSPARENT)

    # Drifted sand grains lapping over root bases to anchor tree directly in sand
    for sx, sy, sc in [
        (7, 40, cream[4]), (8, 40, cream[5]), (11, 39, cream[4]), (12, 39, cream[3]),
        (19, 39, cream[3]), (20, 40, cream[3]), (23, 40, cream[3]), (24, 41, cream[2]),
    ]:
        put_px(img, sx, sy, sc)

    # 3. Two low silver-green olive crowns (Right lower crown first, Left upper crown second for crisp 3/4 overlap)
    def build_crown(puffs, top_cy, top_rx, top_ry, center_x):
        mask = set()
        for cx, cy, rx, ry in puffs:
            add_blob(cx, cy, rx, ry, mask)
        # Never encroach into central hollow window
        mask -= {(x, y) for x in range(13, 19) for y in range(24, 36)}
        edge = outline_mask(mask, w, h)
        for x, y in mask:
            if (x, y) in edge:
                put_px(img, x, y, midori[0])
            else:
                # 3/4 top plane (~42% of crown height) vs clustered front foliage skirt
                top_d = ((x - center_x) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2
                clump = math.sin(x * 1.4 + y * 0.9) * 0.35 + (rng.random() - 0.5) * 0.25
                if top_d <= 0.95 and y <= top_cy + top_ry * 0.75:
                    # Sunlit silver-green top dome
                    tl_bias = (center_x - x) * 0.14 + (top_cy - y) * 0.28 + clump
                    if tl_bias > 0.65:
                        col = midori[7]
                    elif tl_bias > -0.05:
                        col = midori[6]
                    else:
                        col = midori[5]
                else:
                    # Front & lower leaf clusters showing depth
                    shade = (center_x - x) * 0.12 + (top_cy + 3.5 - y) * 0.32 + clump
                    if shade > 0.55:
                        col = midori[5]
                    elif shade > 0.0:
                        col = midori[4]
                    elif shade > -0.55:
                        col = midori[3]
                    elif shade > -1.1:
                        col = midori[2]
                    else:
                        col = midori[1]
                put_px(img, x, y, col)
        return mask, edge

    # Right low silver-green crown (x=15..30, y=9..24)
    right_puffs = [
        (22.8, 16.5, 7.4, 6.2),
        (19.0, 16.0, 4.2, 4.8),
        (26.5, 17.5, 4.0, 4.8),
        (22.5, 13.5, 5.8, 3.8),
        (24.2, 20.2, 5.2, 3.5),
        (19.8, 19.5, 3.4, 3.0),
    ]
    r_mask, r_edge = build_crown(right_puffs, top_cy=14.2, top_rx=6.3, top_ry=3.8, center_x=22.6)

    # Left slightly higher low silver-green crown (x=1..18, y=4..20)
    left_puffs = [
        (9.5, 12.2, 8.2, 6.6),
        (5.2, 13.2, 4.2, 4.8),
        (14.0, 12.8, 4.4, 4.6),
        (9.5, 8.6, 6.2, 4.0),
        (8.2, 16.2, 5.6, 3.5),
        (13.2, 15.6, 3.8, 3.2),
    ]
    l_mask, l_edge = build_crown(left_puffs, top_cy=9.5, top_rx=6.8, top_ry=4.0, center_x=9.4)

    # Crisp silvery leaf highlights & subtle green olive drupes for 1x readability
    for hx, hy in [(6, 7), (7, 7), (5, 9), (8, 8), (11, 7), (20, 12), (21, 12), (23, 11), (19, 14)]:
        if get_px(img, hx, hy) != midori[0]:
            put_px(img, hx, hy, midori[7])

    for ox, oy in [(6, 16), (12, 17), (25, 20)]:
        put_px(img, ox, oy, moss[4])
        put_px(img, ox + 1, oy + 1, moss[2])

    return img


def draw_fig_cake_stack():
    """32x16: Three pressed fig cakes on a palm leaf, wedge cut from top cake exposing pale seed-speckled face."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), TRANSPARENT)

    foliage = PAL["foliage"]
    moss = PAL["moss"]
    brick = PAL["brick"]
    cha = PAL["cha"]
    cream = PAL["cream"]
    kinari = PAL["kinari"]
    rooftile = PAL["rooftile"]
    yellow = PAL["yellow"]

    # 1. Soft opaque contact shadow under the palm leaf platter (y=13..15)
    for x in range(4, 29):
        if 6 <= x <= 26:
            put_px(img, x, 15, foliage[0])
        put_px(img, x, 14, moss[0] if x % 2 == 0 else foliage[0])

    # 2. Serrated palm leaf base (x=1..30, y=6..14) with central midrib and fanned leaflets
    leaf_mask = set()
    for y in range(6, 15):
        for x in range(1, 31):
            d = ((x - 15.5) / 14.8) ** 2 + ((y - 10.6) / 4.2) ** 2
            if d <= 1.0:
                # Carve crisp V-notches between palm frond leaflets at left, right, and front
                if (x, y) in {
                    (1, 8), (1, 12), (2, 7), (3, 7), (2, 13), (5, 6), (8, 6),
                    (30, 8), (30, 12), (29, 7), (28, 7), (29, 13), (26, 6), (23, 6),
                    (7, 14), (12, 14), (19, 14), (24, 14),
                }:
                    continue
                leaf_mask.add((x, y))
    # Extend palm petiole stem slightly on far left and pointed frond tip on far right
    for px_pt in [(1, 10), (1, 11), (2, 10), (2, 11), (30, 10), (30, 11)]:
        leaf_mask.add(px_pt)

    leaf_edge = outline_mask(leaf_mask, w, h)
    for x, y in leaf_mask:
        if (x, y) in leaf_edge:
            put_px(img, x, y, foliage[0])
        else:
            # Central palm midrib + diagonal leaflet veins + shadow beneath cakes
            under_cakes = 5 <= x <= 26 and 8 <= y <= 13
            if y == 10 and (x <= 6 or x >= 25):
                col = foliage[5]
            elif under_cakes:
                col = foliage[1] if y >= 11 else foliage[2]
            else:
                vein = (x + (y - 10) * (1 if x < 16 else -1)) % 3
                if y <= 9 and x < 16:
                    col = foliage[5] if vein == 0 else foliage[4]
                elif vein == 0:
                    col = foliage[4]
                elif x > 22 or y >= 12:
                    col = foliage[2]
                else:
                    col = foliage[3]
            put_px(img, x, y, col)

    # Helper to draw an intact pressed fig cake wheel in 3/4 view
    def draw_fig_wheel(cx, top_cy, rx, ry, wall_h):
        wheel_mask = set()
        top_mask = set()
        for y in range(0, h):
            for x in range(0, w):
                dt = ((x - cx) / rx) ** 2 + ((y - top_cy) / ry) ** 2
                if dt <= 1.0:
                    wheel_mask.add((x, y))
                    top_mask.add((x, y))
                elif top_cy <= y <= top_cy + wall_h:
                    # Vertical pressed cylindrical wall below the top ellipse equator
                    dx_norm = abs(x - cx) / rx
                    if dx_norm <= 1.0:
                        rim_y = top_cy + ry * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
                        if y <= rim_y + wall_h:
                            wheel_mask.add((x, y))

        w_edge = outline_mask(wheel_mask, w, h)
        for x, y in wheel_mask:
            if (x, y) in w_edge:
                put_px(img, x, y, brick[0])
            elif (x, y) in top_mask:
                # Top pressed fig surface
                lx = (cx - x) / rx
                ly = (top_cy - y) / ry
                s = lx * 0.55 + ly * 0.65
                if (x * 3 + y * 5) % 11 == 0:
                    col = kinari[2]  # subtle dried-fig sugar dusting fleck
                elif s > 0.25:
                    col = cha[5]
                elif s > -0.25:
                    col = cha[4]
                else:
                    col = cha[3]
                put_px(img, x, y, col)
            else:
                # Thick vertical pressed fig rim
                nx = (x - cx) / rx
                if nx < -0.35:
                    col = cha[3]
                elif nx < 0.2:
                    col = brick[2] if (x + y) % 2 == 0 else cha[2]
                else:
                    col = brick[1]
                put_px(img, x, y, col)

    # 3. Cake 1 (Bottom cake, shifted left: x=5..20, y=6..13)
    draw_fig_wheel(cx=12.5, top_cy=8.5, rx=7.6, ry=2.2, wall_h=2.7)

    # 4. Cake 2 (Middle cake, shifted right: x=11..26, y=4..11)
    draw_fig_wheel(cx=18.5, top_cy=6.2, rx=7.6, ry=2.2, wall_h=2.7)

    # 5. Cake 3 (Top cake, centered x=8..22, y=0..8) with front-right V-wedge removed!
    top_cx, top_cy, rx, ry, wall_h = 15.0, 2.6, 7.2, 2.5, 3.0

    def in_missing_wedge(x, y):
        # Wedge apex at (15, 2), opening toward front between x=12 (left cut) and x=20 (right cut)
        if y < 2:
            return False
        left_cut_x = 15 - (y - 2) * 1.05
        right_cut_x = 15 + (y - 1.6) * 1.85
        return left_cut_x <= x <= right_cut_x and x <= 20

    cake3_mask = set()
    cake3_top = set()
    for y in range(0, 9):
        for x in range(7, 24):
            if in_missing_wedge(x, y):
                continue
            dt = ((x - top_cx) / rx) ** 2 + ((y - top_cy) / ry) ** 2
            if dt <= 1.0:
                cake3_mask.add((x, y))
                cake3_top.add((x, y))
            elif top_cy <= y <= top_cy + wall_h:
                dx_norm = abs(x - top_cx) / rx
                if dx_norm <= 1.0:
                    rim_y = top_cy + ry * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
                    if y <= rim_y + wall_h:
                        cake3_mask.add((x, y))

    c3_edge = outline_mask(cake3_mask, w, h)
    for x, y in cake3_mask:
        if (x, y) in c3_edge:
            put_px(img, x, y, brick[0])
        elif (x, y) in cake3_top:
            s = ((top_cx - x) / rx) * 0.55 + ((top_cy - y) / ry) * 0.65
            if (x + y * 3) % 9 == 0:
                col = kinari[2]
            elif s > 0.3:
                col = cha[6]
            elif s > -0.15:
                col = cha[5]
            else:
                col = cha[4]
            put_px(img, x, y, col)
        else:
            nx = (x - top_cx) / rx
            col = cha[3] if nx < -0.2 else (cha[2] if nx < 0.3 else brick[1])
            put_px(img, x, y, col)

    # 6. Hand-sculpt the two exposed 3D pale interior cut walls & seed speckles inside the wedge!
    # Floor inside missing wedge shows dark top of Cake 2 below
    for fx, fy, fc in [
        (14, 7, brick[1]), (15, 6, brick[0]), (15, 7, cha[2]),
        (16, 6, brick[1]), (16, 7, cha[2]), (17, 7, cha[3]), (18, 7, cha[3]),
    ]:
        put_px(img, fx, fy, fc)

    # Left inner vertical cut face (facing front-right: slightly shaded pale paste cream[3..4])
    left_face_cols = {
        12: (5, 7),
        13: (4, 7),
        14: (3, 6),
    }
    for x, (y0, y1) in left_face_cols.items():
        for y in range(y0, y1 + 1):
            put_px(img, x, y, cream[4] if y == y0 else cream[3])
        # Rind border at top & bottom of cut wall
        put_px(img, x, y1 + 1, brick[0])

    # Center vertical apex crease at x=15 (y=2..5)
    for y in range(2, 6):
        put_px(img, 15, y, cream[3] if y > 2 else cream[4])

    # Right inner vertical cut face (facing front-left into top-left light: bright pale cream[5..6])
    right_face_cols = {
        16: (2, 5),
        17: (3, 6),
        18: (3, 6),
        19: (4, 7),
        20: (4, 7),
    }
    for x, (y0, y1) in right_face_cols.items():
        for y in range(y0, y1 + 1):
            put_px(img, x, y, cream[6] if (y == y0 or x <= 17) else cream[5])
        if y1 + 1 <= 8 and x >= 19:
            put_px(img, x, y1 + 1, brick[0])

    # Crisp fig seed speckles across both pale cut faces
    seed_pixels = [
        (13, 5, rooftile[4]),
        (14, 5, brick[3]),
        (16, 4, rooftile[3]),
        (17, 5, yellow[2]),
        (18, 4, brick[4]),
        (19, 6, rooftile[4]),
        (20, 5, yellow[3]),
    ]
    for sx, sy, scol in seed_pixels:
        put_px(img, sx, sy, scol)

    return img


def draw_caravan_pillow_pannier():
    """32x32: Flared reed basket holding three fat striped bolsters upright, round tasseled ends at 3 heights."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    straw = PAL["straw"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    red = PAL["red"]
    teal = PAL["teal"]
    navy = PAL["navy"]

    # 1. Soft opaque contact shadow under the flared basket base (y=30..31, x=7..24)
    for x in range(7, 25):
        put_px(img, x, 30, straw[0])
        if 9 <= x <= 22:
            put_px(img, x, 31, wood[0])

    # 2. Back rim & dark inner cavity of the flared reed basket (y=14..20, x=2..29)
    for y in range(14, 21):
        for x in range(2, 30):
            d = ((x - 15.5) / 13.5) ** 2 + ((y - 17.5) / 3.4) ** 2
            if d <= 1.0:
                if d >= 0.76:
                    put_px(img, x, y, straw[0] if y <= 15 else straw[2])
                else:
                    put_px(img, x, y, wood[0] if y >= 17 else straw[0])

    # Helper to draw one upright fat striped bolster with a round pleated top end & central tassel
    def draw_bolster(x0, x1, top_y0, top_y1, body_y1, main_ramp, stripe_ramp, tassel_ramp):
        bw = x1 - x0 + 1
        cx = (x0 + x1) / 2.0
        cy = (top_y0 + top_y1) / 2.0
        rx = bw / 2.0
        ry = (top_y1 - top_y0 + 1) / 2.0

        # A. Cylindrical striped body (from cy down to body_y1)
        for y in range(int(cy), body_y1 + 1):
            for x in range(x0, x1 + 1):
                dx = x - x0
                if dx == 0 or dx == bw - 1:
                    put_px(img, x, y, main_ramp[0])
                    continue
                # Curved horizontal caravan bands following cylinder contour
                curve = 1 if 2 <= dx <= bw - 3 else 0
                band = (y - top_y1 - curve) % 4
                is_accent = band in (1, 2) if band == 1 else False
                is_thin_border = band == 2

                # Left-to-right cylindrical volume shading
                u = dx / float(bw - 1)
                if is_accent:
                    idx = 5 if u < 0.32 else (4 if u < 0.62 else (3 if u < 0.82 else 2))
                    col = stripe_ramp[min(idx, len(stripe_ramp) - 1)]
                elif is_thin_border:
                    idx = 4 if u < 0.38 else (3 if u < 0.72 else 1)
                    col = stripe_ramp[min(idx, len(stripe_ramp) - 1)] if dx % 2 == 0 else main_ramp[min(idx, len(main_ramp) - 1)]
                else:
                    idx = 4 if u < 0.30 else (3 if u < 0.62 else (2 if u < 0.82 else 1))
                    col = main_ramp[min(idx, len(main_ramp) - 1)]
                put_px(img, x, y, col)

        # B. Round top bolster end (3/4 ellipse with piped seam and radial gathers toward center)
        top_mask = set()
        for y in range(top_y0, top_y1 + 1):
            for x in range(x0, x1 + 1):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.05:
                    top_mask.add((x, y))

        top_edge = outline_mask(top_mask, w, h)
        for x, y in top_mask:
            if (x, y) in top_edge:
                # Dark ramp outline on outer back/sides; crisp contrast piping seam along front edge
                if y >= cy + 0.6 and x0 < x < x1:
                    u = (x - x0) / float(bw - 1)
                    p_idx = 5 if u < 0.45 else (4 if u < 0.75 else 2)
                    put_px(img, x, y, stripe_ramp[min(p_idx, len(stripe_ramp) - 1)])
                else:
                    put_px(img, x, y, main_ramp[0])
            else:
                # Radial pleated shading converging to central button/tassel
                lx = (cx - x) / rx
                ly = (cy - y) / ry
                pleat = ((x - int(cx)) + (y - int(cy)) * 2) % 3 == 0
                s = lx * 0.55 + ly * 0.65 - (0.28 if pleat else 0.0)
                if s > 0.32:
                    idx = 5
                elif s > -0.10:
                    idx = 4
                elif s > -0.50:
                    idx = 3
                else:
                    idx = 2
                put_px(img, x, y, main_ramp[min(idx, len(main_ramp) - 1)])

        # C. Plump central tassel crowning the round bolster end
        tcx = int(math.floor(cx))
        tcy = int(math.floor(cy))
        # Gathered button knot at center of round face
        put_px(img, tcx, tcy, tassel_ramp[min(3, len(tassel_ramp) - 1)])
        put_px(img, tcx + 1, tcy, tassel_ramp[min(2, len(tassel_ramp) - 1)])
        # Fluffy splayed tassel tuft rising 3px above the center knot
        tuft_pixels = [
            (tcx, tcy - 1, 4),
            (tcx + 1, tcy - 1, 3),
            (tcx - 1, tcy - 2, 5),
            (tcx, tcy - 2, 5),
            (tcx + 1, tcy - 2, 4),
            (tcx + 2, tcy - 2, 2),
            (tcx - 1, tcy - 3, 0),
            (tcx, tcy - 3, 5),
            (tcx + 1, tcy - 3, 0),
            (tcx, tcy - 4, 0),
        ]
        for tx, ty, tidx in tuft_pixels:
            put_px(img, tx, ty, tassel_ramp[min(tidx, len(tassel_ramp) - 1)])

    # 3. Draw the THREE fat striped bolsters at THREE clearly distinct heights!
    # Tallest (Center-Back: x=11..20, round top y=2..7, golden tassel reaching y=0..4)
    draw_bolster(
        x0=11, x1=20, top_y0=2, top_y1=7, body_y1=21,
        main_ramp=red, stripe_ramp=cream, tassel_ramp=yellow
    )

    # Medium (Left: x=3..12, round top y=6..11, crimson-coral tassel reaching y=4..8)
    draw_bolster(
        x0=3, x1=12, top_y0=6, top_y1=11, body_y1=20,
        main_ramp=teal, stripe_ramp=cream, tassel_ramp=red
    )

    # Shortest (Right: x=19..28, round top y=10..15, ivory-cream tassel reaching y=8..12)
    draw_bolster(
        x0=19, x1=28, top_y0=10, top_y1=15, body_y1=20,
        main_ramp=navy, stripe_ramp=orange, tassel_ramp=cream
    )

    # 4. Front wall & rolled braided rim of the flared reed basket overlapping bolster bases
    def front_rim_y(x):
        # Elliptical front arc dipping from y=17 at corners (x=2,29) to y=20 at center (x=15..16)
        norm = min(1.0, abs(x - 15.5) / 13.5)
        return int(round(20.2 - 2.8 * (norm ** 1.75)))

    basket_front = set()
    for y in range(17, 30):
        t = max(0.0, (y - 17.5) / 11.5)
        # Strong outward flare: wide 28px mouth tapering to 16px woven foot base
        xl = int(round(2.0 + 6.0 * (t ** 0.88)))
        xr = int(round(29.0 - 6.0 * (t ** 0.88)))
        for x in range(xl, xr + 1):
            if y >= front_rim_y(x):
                basket_front.add((x, y))

    # Add small woven caravan pannier loop ears on upper left & right rim corners
    for ear_px in [(1, 17), (1, 18), (1, 19), (2, 17), (29, 17), (30, 17), (30, 18), (30, 19)]:
        basket_front.add(ear_px)

    bf_edge = outline_mask(basket_front, w, h)
    for x, y in basket_front:
        ry_top = front_rim_y(x)
        # Left/right/bottom silhouette & top rim edge outlined in straw[0]
        if (x, y) in bf_edge:
            put_px(img, x, y, straw[0])
            continue

        # Normalised horizontal position across the tapered basket row for 3D lighting
        t = max(0.0, (y - 17.5) / 11.5)
        xl = 2.0 + 6.0 * (t ** 0.88)
        xr = 29.0 - 6.0 * (t ** 0.88)
        u = (x - xl) / max(1.0, xr - xl)

        if y <= ry_top + 2:
            # Thick rolled & braided reed front rim
            if y == ry_top + 2:
                # Overhang crease shadow directly beneath rolled rim
                col = straw[1] if u < 0.65 else straw[0]
            else:
                twist = (x + y) % 3 == 0
                if u < 0.32:
                    col = straw[5] if not twist else straw[4]
                elif u < 0.68:
                    col = straw[4] if not twist else cedar[4]
                else:
                    col = straw[2] if not twist else straw[1]
            put_px(img, x, y, col)
        elif y == 28:
            # Braided bottom foot ring
            col = straw[4] if u < 0.35 else (straw[3] if u < 0.7 else straw[1])
            put_px(img, x, y, col)
        else:
            # Woven flared reed lattice (alternating horizontal reed coils & vertical bindings)
            row_band = (y - ry_top) % 2
            stitch = (x + (y // 2) * 2) % 3
            if row_band == 0:
                if u < 0.32:
                    col = straw[5] if stitch != 0 else straw[3]
                elif u < 0.66:
                    col = straw[4] if stitch != 0 else cedar[3]
                else:
                    col = straw[2] if stitch != 0 else straw[1]
            else:
                if u < 0.32:
                    col = straw[4] if stitch == 1 else cedar[4]
                elif u < 0.66:
                    col = straw[3] if stitch == 1 else straw[2]
                else:
                    col = straw[1] if stitch == 1 else cedar[1]
            put_px(img, x, y, col)

    # Interior loop hole pixels on the side pannier handles
    draw.point([(2, 18), (29, 18)], fill=cedar[1])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-desert-olive-bonsai", (32, 48), draw_desert_olive_bonsai()),
        ("fa-fig-cake-stack", (32, 16), draw_fig_cake_stack()),
        ("fa-caravan-pillow-pannier", (32, 32), draw_caravan_pillow_pannier()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()