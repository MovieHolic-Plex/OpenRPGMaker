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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def ell_dist(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2


def draw_coconut_9x8(img, x0, y0):
    rows = [
        [None, None, PAL["wood"][0], PAL["wood"][0], PAL["wood"][0], PAL["wood"][0], PAL["wood"][0], None, None],
        [None, PAL["wood"][0], PAL["white"][6], PAL["white"][6], PAL["white"][5], PAL["white"][5], PAL["cream"][5], PAL["wood"][1], None],
        [PAL["wood"][0], PAL["white"][6], PAL["white"][5], PAL["white"][1], PAL["glass"][6], PAL["white"][2], PAL["white"][5], PAL["white"][4], PAL["wood"][0]],
        [PAL["wood"][0], PAL["cream"][5], PAL["white"][6], PAL["white"][5], PAL["white"][3], PAL["white"][5], PAL["white"][4], PAL["cream"][4], PAL["wood"][0]],
        [PAL["wood"][0], PAL["wood"][4], PAL["white"][5], PAL["white"][5], PAL["white"][4], PAL["cream"][5], PAL["wood"][3], PAL["wood"][2], PAL["wood"][0]],
        [PAL["darkwood"][0], PAL["wood"][5], PAL["wood"][4], PAL["wood"][3], PAL["cha"][3], PAL["wood"][2], PAL["wood"][1], PAL["darkwood"][2], PAL["darkwood"][0]],
        [None, PAL["darkwood"][0], PAL["wood"][4], PAL["wood"][2], PAL["brick"][3], PAL["wood"][1], PAL["darkwood"][1], PAL["darkwood"][0], None],
        [None, None, PAL["darkwood"][0], PAL["wood"][0], PAL["wood"][0], PAL["wood"][0], PAL["darkwood"][0], None, None],
    ]
    for dy, row in enumerate(rows):
        for dx, col in enumerate(row):
            if col is not None:
                put(img, x0 + dx, y0 + dy, col)


def draw_coconut_10x8(img, x0, y0):
    rows = [
        [None, None, PAL["wood"][0], PAL["wood"][0], PAL["wood"][0], PAL["wood"][0], PAL["wood"][0], PAL["wood"][0], None, None],
        [None, PAL["wood"][0], PAL["white"][6], PAL["white"][6], PAL["white"][6], PAL["white"][5], PAL["white"][5], PAL["cream"][5], PAL["wood"][1], None],
        [PAL["wood"][0], PAL["white"][6], PAL["white"][5], PAL["white"][1], PAL["white"][2], PAL["glass"][6], PAL["white"][2], PAL["white"][5], PAL["white"][4], PAL["wood"][0]],
        [PAL["wood"][0], PAL["white"][5], PAL["white"][6], PAL["white"][5], PAL["white"][3], PAL["coolwhite"][4], PAL["white"][5], PAL["white"][4], PAL["cream"][4], PAL["wood"][0]],
        [PAL["wood"][0], PAL["wood"][4], PAL["white"][5], PAL["white"][6], PAL["white"][5], PAL["white"][4], PAL["cream"][5], PAL["wood"][3], PAL["wood"][2], PAL["wood"][0]],
        [PAL["darkwood"][0], PAL["wood"][5], PAL["wood"][4], PAL["wood"][3], PAL["cha"][4], PAL["wood"][2], PAL["wood"][2], PAL["wood"][1], PAL["darkwood"][2], PAL["darkwood"][0]],
        [None, PAL["darkwood"][0], PAL["wood"][4], PAL["wood"][3], PAL["brick"][3], PAL["wood"][2], PAL["wood"][1], PAL["darkwood"][1], PAL["darkwood"][0], None],
        [None, None, PAL["darkwood"][0], PAL["wood"][0], PAL["wood"][0], PAL["wood"][0], PAL["wood"][0], PAL["darkwood"][0], None, None],
    ]
    for dy, row in enumerate(rows):
        for dx, col in enumerate(row):
            if col is not None:
                put(img, x0 + dx, y0 + dy, col)


def build_galley_coconut_grill():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(101)

    cx, cy = 15.5, 15.5
    rx_out, ry_out = 13.6, 8.0
    rx_in, ry_in = 9.9, 5.4
    wall_h = 5

    # 1. Soft opaque contact shadow under the stone ring
    for y in range(18, 31):
        for x in range(2, 31):
            d = ell_dist(x, y, 16.2, 22.4, 13.8, 7.6)
            if d <= 1.0:
                put(img, x, y, PAL["ink"][0] if d > 0.72 else PAL["asphalt"][0])

    # Helper masks for stone ring top face and front masonry wall
    top_rim = set()
    front_wall = {}
    pit_inside = set()

    for y in range(6, 30):
        for x in range(1, 31):
            d_out = ell_dist(x, y, cx, cy, rx_out, ry_out)
            d_in = ell_dist(x, y, cx, cy, rx_in, ry_in)
            if d_in <= 1.0:
                pit_inside.add((x, y))
            elif d_out <= 1.0:
                top_rim.add((x, y))

    for y in range(14, 30):
        for x in range(1, 31):
            if (x, y) in top_rim or (x, y) in pit_inside:
                continue
            for dy in range(1, wall_h + 1):
                if (y - dy) >= cy - 0.5 and ell_dist(x, y - dy, cx, cy, rx_out, ry_out) <= 1.0:
                    front_wall[(x, y)] = dy
                    break

    all_stone = top_rim | set(front_wall.keys())

    # 2. Draw front stone ring wall (with glowing front draft notch)
    mortar_x = {6, 11, 20, 25}
    for (x, y), dy in front_wall.items():
        # Front draft notch at x=14..17, y>=24
        if 14 <= x <= 17 and y >= 24:
            if y == 28:
                put(img, x, y, PAL["stone"][0])
            elif y == 27:
                put(img, x, y, PAL["kuro"][1] if x in (14, 17) else PAL["red"][2])
            elif y == 26:
                put(img, x, y, PAL["orange"][3] if x in (15, 16) else PAL["red"][3])
            else:
                put(img, x, y, PAL["yellow"][4] if x == 15 else PAL["orange"][2])
            continue

        is_edge = (
            (x - 1, y) not in all_stone
            or (x + 1, y) not in all_stone
            or (x, y + 1) not in all_stone
        )
        if is_edge:
            put(img, x, y, PAL["stone"][0])
        elif x in (13, 18) and y >= 24:
            # Fire-warmed notch jambs
            put(img, x, y, PAL["brick"][3] if y in (25, 26) else PAL["stone"][1])
        elif x in mortar_x:
            put(img, x, y, PAL["stone"][0] if dy >= 3 else PAL["stone"][1])
        else:
            if x < 12:
                col = PAL["stone"][4] if dy == 1 else (PAL["stone"][3] if dy <= 3 else PAL["stone"][2])
            elif x <= 19:
                col = PAL["stone"][3] if dy == 1 else (PAL["stone"][2] if dy <= 3 else PAL["stone"][1])
            else:
                col = PAL["stone"][2] if dy == 1 else PAL["stone"][1]
            if dy == 3 and (x in (8, 9, 22, 23)):
                col = PAL["stone"][1]
            put(img, x, y, col)

    # 3. Draw segmented stone ring top plane
    joint_angles = [-2.75, -2.1, -1.45, -0.8, -0.15, 0.45, 1.1, 1.85, 2.45]
    for (x, y) in top_rim:
        outer_border = any(
            (x + dx, y + dy) not in (all_stone | pit_inside)
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        inner_border = any(
            (x + dx, y + dy) in pit_inside
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        ang = math.atan2((y - cy) / ry_out, (x - cx) / rx_out)
        is_joint = any(abs(ang - ja) < 0.085 for ja in joint_angles)

        if outer_border and y < cy + 2:
            put(img, x, y, PAL["stone"][0])
        elif inner_border:
            put(img, x, y, PAL["stone"][0] if y <= cy else PAL["stone"][1])
        elif is_joint:
            put(img, x, y, PAL["stone"][1] if y < cy else PAL["stone"][0])
        else:
            # Top-left lighting across stone blocks
            light = -0.65 * ((x - cx) / rx_out) - 0.75 * ((y - cy) / ry_out)
            if light > 0.55:
                col = PAL["stone"][6]
            elif light > 0.2:
                col = PAL["stone"][5]
            elif light > -0.15:
                col = PAL["stone"][4]
            elif light > -0.5:
                col = PAL["stone"][3]
            else:
                col = PAL["stone"][2]
            put(img, x, y, col)

    # 4. Inner firepit wall and glowing charcoal bed
    hotspots = [(10.0, 15.5, 3.6), (15.5, 13.5, 3.4), (21.0, 16.5, 3.6), (13.0, 19.0, 3.0), (18.5, 19.0, 3.0)]
    for (x, y) in sorted(pit_inside):
        if (x, y - 1) not in pit_inside or (x, y - 2) not in pit_inside:
            # Inner upper stone rim face catching warm firelight
            put(img, x, y, PAL["stone"][1] if (x + y) % 2 == 0 else PAL["brick"][2])
            continue

        heat = 0.0
        for hx, hy, hr in hotspots:
            dist = math.hypot(x - hx, (y - hy) * 1.25)
            if dist < hr:
                heat = max(heat, 1.0 - dist / hr)

        jitter = (rng.random() - 0.5) * 0.22
        h_val = heat + jitter
        if h_val > 0.74:
            col = PAL["yellow"][5] if h_val > 0.86 else PAL["yellow"][4]
        elif h_val > 0.52:
            col = PAL["orange"][4] if h_val > 0.63 else PAL["orange"][3]
        elif h_val > 0.32:
            col = PAL["red"][3] if (x + y) % 2 == 0 else PAL["orange"][2]
        elif h_val > 0.14:
            col = PAL["red"][1]
        else:
            col = PAL["kuro"][1] if (x * 3 + y) % 3 != 0 else PAL["kuro"][0]
        put(img, x, y, col)

    # 5. Iron grill grate (outer hoop, mounting tabs, and parallel horizontal bars)
    grate_cx, grate_cy = 15.5, 15.4
    grate_rx, grate_ry = 10.2, 5.6

    # Parallel iron grill bars across the coals
    bar_rows = [12, 14, 16, 18, 20]
    for yb in bar_rows:
        for x in range(5, 27):
            if ell_dist(x, yb, grate_cx, grate_cy, grate_rx - 0.4, grate_ry - 0.3) <= 1.0:
                if x < 11:
                    col = PAL["steel"][5] if x % 3 == 0 else PAL["steel"][4]
                elif x < 20:
                    col = PAL["steel"][4] if (x + yb) % 2 == 0 else PAL["steel"][3]
                else:
                    col = PAL["steel"][3] if x < 23 else PAL["steel"][2]
                put(img, x, yb, col)
                # Subtle dark bar underside edge near ends so coal glow stays open in middle
                if ell_dist(x, yb, grate_cx, grate_cy, grate_rx - 2.2, grate_ry - 1.3) > 1.0:
                    put(img, x, yb + 1, PAL["steel"][0])

    # Iron grate perimeter hoop
    for y in range(9, 23):
        for x in range(4, 28):
            d = ell_dist(x, y, grate_cx, grate_cy, grate_rx, grate_ry)
            if 0.80 <= d <= 1.06:
                if d > 0.95 or y > grate_cy + 3.5:
                    col = PAL["steel"][0]
                elif x + y < 29:
                    col = PAL["steel"][5] if x < 12 else PAL["steel"][4]
                else:
                    col = PAL["steel"][3] if x < 21 else PAL["steel"][2]
                put(img, x, y, col)

    # Four iron grate support lugs resting on the stone ring
    for lx, ly in ((5, 13), (25, 13), (6, 18), (24, 18)):
        put(img, lx, ly, PAL["steel"][4] if lx < 15 else PAL["steel"][3])
        put(img, lx, ly + 1, PAL["steel"][0])

    # 6. Three halved coconuts cooking on top (triangle arrangement, white flesh facing up)
    draw_coconut_9x8(img, 6, 6)     # Back-left coconut half
    draw_coconut_9x8(img, 17, 7)    # Back-right coconut half
    draw_coconut_10x8(img, 11, 13)  # Front-center coconut half

    return img


def draw_gold_coin(img, x0, y0):
    rows = [
        [None, PAL["yellow"][0], PAL["yellow"][0], PAL["yellow"][0], None],
        [PAL["yellow"][0], PAL["yellow"][5], PAL["yellow"][4], PAL["yellow"][3], PAL["yellow"][0]],
        [PAL["yellow"][0], PAL["yellow"][3], PAL["yellow"][2], PAL["yellow"][2], PAL["yellow"][0]],
        [None, PAL["yellow"][0], PAL["yellow"][0], PAL["yellow"][0], None],
    ]
    for dy, row in enumerate(rows):
        for dx, col in enumerate(row):
            if col is not None:
                put(img, x0 + dx, y0 + dy, col)


def build_pirate_coin_purse_bellows():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Contact shadows (opaque dark ink shades)
    hline(img, 3, 7, 13, PAL["ink"][0])
    hline(img, 9, 18, 14, PAL["ink"][0])
    hline(img, 19, 21, 10, PAL["ink"][0])
    hline(img, 27, 30, 14, PAL["ink"][0])
    hline(img, 20, 27, 15, PAL["ink"][0])

    # 2. Two split dark-wood handles at the rear (left, x=1..8)
    # Upper/back handle (y=1..5)
    hline(img, 3, 6, 1, PAL["wood"][0])
    put(img, 2, 2, PAL["wood"][0])
    put(img, 3, 2, PAL["wood"][6])
    put(img, 4, 2, PAL["wood"][5])
    put(img, 5, 2, PAL["wood"][5])
    put(img, 6, 2, PAL["wood"][4])
    put(img, 7, 2, PAL["wood"][3])
    put(img, 8, 2, PAL["wood"][0])

    put(img, 2, 3, PAL["wood"][0])
    put(img, 3, 3, PAL["wood"][5])
    put(img, 4, 3, PAL["wood"][4])
    put(img, 5, 3, PAL["wood"][4])
    put(img, 6, 3, PAL["wood"][3])
    put(img, 7, 3, PAL["wood"][2])
    put(img, 8, 3, PAL["yellow"][4])  # Brass hinge tack

    put(img, 2, 4, PAL["darkwood"][0])
    hline(img, 3, 6, 4, PAL["darkwood"][2])
    put(img, 7, 4, PAL["wood"][1])
    hline(img, 3, 6, 5, PAL["darkwood"][0])

    # (Rows y=6..7 at x=1..6 stay transparent so the two handles separate cleanly)

    # Lower/front handle (y=8..12)
    hline(img, 2, 6, 8, PAL["wood"][0])
    put(img, 7, 8, PAL["wood"][2])

    put(img, 1, 9, PAL["wood"][0])
    put(img, 2, 9, PAL["wood"][6])
    put(img, 3, 9, PAL["wood"][6])
    put(img, 4, 9, PAL["wood"][5])
    put(img, 5, 9, PAL["wood"][4])
    put(img, 6, 9, PAL["wood"][4])
    put(img, 7, 9, PAL["yellow"][4])  # Brass hinge tack

    put(img, 1, 10, PAL["wood"][0])
    put(img, 2, 10, PAL["wood"][5])
    put(img, 3, 10, PAL["wood"][4])
    put(img, 4, 10, PAL["wood"][4])
    put(img, 5, 10, PAL["wood"][3])
    put(img, 6, 10, PAL["wood"][3])
    put(img, 7, 10, PAL["wood"][2])

    put(img, 1, 11, PAL["darkwood"][0])
    put(img, 2, 11, PAL["wood"][2])
    hline(img, 3, 5, 11, PAL["darkwood"][3])
    hline(img, 6, 7, 11, PAL["wood"][1])
    hline(img, 2, 6, 12, PAL["darkwood"][0])

    # 3. Red leather coin-purse bellows chamber (x=7..19, y=1..13)
    # Top leather board & rounded purse dome (y=1..8)
    hline(img, 10, 16, 1, PAL["red"][0])

    hline(img, 8, 9, 2, PAL["red"][0])
    hline(img, 10, 13, 2, PAL["red"][4])
    hline(img, 14, 16, 2, PAL["red"][3])
    hline(img, 17, 18, 2, PAL["red"][0])

    put(img, 8, 3, PAL["red"][0])
    put(img, 9, 3, PAL["red"][4])
    put(img, 10, 3, PAL["red"][5])
    put(img, 11, 3, PAL["red"][5])
    put(img, 12, 3, PAL["red"][4])
    hline(img, 13, 15, 3, PAL["red"][3])
    hline(img, 16, 17, 3, PAL["red"][2])
    put(img, 18, 3, PAL["red"][0])

    put(img, 7, 4, PAL["red"][0])
    put(img, 8, 4, PAL["red"][3])
    put(img, 9, 4, PAL["cream"][4])   # Stitched purse seam accent
    put(img, 10, 4, PAL["red"][5])
    hline(img, 11, 13, 4, PAL["red"][4])
    hline(img, 14, 16, 4, PAL["red"][3])
    # Gathered purse fold crease into collar
    put(img, 17, 4, PAL["red"][1])
    put(img, 18, 4, PAL["red"][2])

    put(img, 7, 5, PAL["red"][0])
    put(img, 8, 5, PAL["red"][3])
    hline(img, 9, 12, 5, PAL["red"][4])
    hline(img, 13, 15, 5, PAL["red"][3])
    hline(img, 16, 18, 5, PAL["red"][4])  # Raised gathered purse fold

    put(img, 7, 6, PAL["red"][0])
    put(img, 8, 6, PAL["cream"][4])   # Stitched purse seam accent
    hline(img, 9, 13, 6, PAL["red"][3])
    hline(img, 14, 15, 6, PAL["red"][2])
    hline(img, 16, 18, 6, PAL["red"][1])  # Deep gathered purse crease

    put(img, 7, 7, PAL["red"][0])
    hline(img, 8, 12, 7, PAL["red"][3])
    hline(img, 13, 16, 7, PAL["red"][2])
    hline(img, 17, 18, 7, PAL["red"][3])  # Lower gathered fold

    # Front/bottom 3/4 wall with unmistakable horizontal accordion pleats (y=8..13)
    # Row 8: Top leather rim lip
    put(img, 7, 8, PAL["red"][0])
    hline(img, 8, 12, 8, PAL["red"][4])
    hline(img, 13, 16, 8, PAL["red"][3])
    put(img, 17, 8, PAL["red"][2])
    put(img, 18, 8, PAL["red"][0])

    # Row 9: Recessed dark accordion pleat groove 1 (indented silhouette)
    put(img, 8, 9, PAL["red"][0])
    hline(img, 9, 16, 9, PAL["maple"][1])
    put(img, 17, 9, PAL["red"][0])

    # Row 10: Projecting lit accordion pleat ridge 1
    put(img, 7, 10, PAL["red"][0])
    hline(img, 8, 12, 10, PAL["red"][4])
    hline(img, 13, 16, 10, PAL["red"][3])
    put(img, 17, 10, PAL["red"][2])
    put(img, 18, 10, PAL["red"][0])

    # Row 11: Recessed dark accordion pleat groove 2
    put(img, 8, 11, PAL["red"][0])
    hline(img, 9, 16, 11, PAL["red"][1])
    put(img, 17, 11, PAL["red"][0])

    # Row 12: Lower leather pleat ridge / bottom board edge
    put(img, 7, 12, PAL["red"][0])
    hline(img, 8, 12, 12, PAL["red"][3])
    hline(img, 13, 16, 12, PAL["red"][2])
    put(img, 17, 12, PAL["red"][0])

    # Row 13: Purse bellows bottom contour
    hline(img, 8, 17, 13, PAL["red"][0])

    # 4. Coin-purse kiss-lock clasp & brass neck collar (x=19..21, y=1..9)
    # Purse clasp knob on top
    hline(img, 19, 20, 1, PAL["yellow"][0])
    put(img, 18, 2, PAL["yellow"][0])
    put(img, 19, 2, PAL["yellow"][5])
    put(img, 20, 2, PAL["yellow"][3])
    put(img, 21, 2, PAL["yellow"][0])

    # Cinched brass collar ring
    hline(img, 19, 21, 3, PAL["yellow"][0])
    put(img, 19, 4, PAL["red"][1])
    put(img, 20, 4, PAL["yellow"][5])
    put(img, 21, 4, PAL["yellow"][4])

    put(img, 19, 5, PAL["red"][3])
    put(img, 20, 5, PAL["yellow"][4])
    put(img, 21, 5, PAL["yellow"][3])

    put(img, 19, 6, PAL["red"][0])
    put(img, 20, 6, PAL["yellow"][3])
    put(img, 21, 6, PAL["yellow"][3])

    put(img, 19, 7, PAL["red"][2])
    put(img, 20, 7, PAL["yellow"][2])
    put(img, 21, 7, PAL["yellow"][2])

    put(img, 19, 8, PAL["red"][0])
    put(img, 20, 8, PAL["yellow"][1])
    put(img, 21, 8, PAL["yellow"][1])

    hline(img, 19, 21, 9, PAL["yellow"][0])

    # 5. Tapered brass nozzle extending right (x=22..28, y=4..8)
    hline(img, 22, 24, 4, PAL["yellow"][0])
    put(img, 22, 5, PAL["yellow"][5])
    put(img, 23, 5, PAL["yellow"][5])
    put(img, 24, 5, PAL["yellow"][4])
    hline(img, 22, 24, 6, PAL["yellow"][3])
    put(img, 22, 7, PAL["yellow"][2])
    hline(img, 23, 24, 7, PAL["yellow"][1])
    hline(img, 22, 24, 8, PAL["yellow"][0])

    # Narrower nozzle tip (x=25..28, y=5..8)
    hline(img, 25, 28, 5, PAL["yellow"][0])
    put(img, 25, 6, PAL["yellow"][5])
    put(img, 26, 6, PAL["yellow"][4])
    put(img, 27, 6, PAL["yellow"][3])
    put(img, 28, 6, PAL["ink"][0])      # Dark air bore opening
    put(img, 25, 7, PAL["yellow"][2])
    hline(img, 26, 28, 7, PAL["yellow"][1])
    hline(img, 25, 28, 8, PAL["yellow"][0])

    # 6. Three gleaming gold coins lying beside the bellows (y=10..14, below nozzle air gap y=9)
    draw_gold_coin(img, 26, 10)  # Back-right coin
    draw_gold_coin(img, 19, 11)  # Front-left coin beside pleats
    draw_gold_coin(img, 23, 11)  # Overlapping front-middle coin

    return img


def validate_sprite(img, expected_size, sprite_id):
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
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-galley-coconut-grill", (32, 32), build_galley_coconut_grill()),
        ("fa-pirate-coin-purse-bellows", (32, 16), build_pirate_coin_purse_bellows()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()