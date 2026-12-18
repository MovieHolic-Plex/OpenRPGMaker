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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in palette")


def draw_twin_kettle_clock():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    brass = PAL["yellow"]
    white = PAL["white"]
    conc = PAL["concrete"]
    ink = PAL["ink"]
    asph = PAL["asphalt"]

    # 1. Ground contact shadow (opaque dark ramp shades)
    for y in range(28, 31):
        for x in range(4, 27):
            nx = (x - 15.0) / 11.2
            ny = (y - 29.0) / 1.55
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                put_px(img, x, y, asph[0] if d2 <= 0.55 else asph[1])

    # 2. Two forged-iron wedge feet
    left_foot = {
        26: [6, 7, 8, 9, 10],
        27: [5, 6, 7, 8, 9, 10],
        28: [5, 6, 7, 8, 9],
        29: [6, 7, 8],
    }
    lf_set = {(x, y) for y, xs in left_foot.items() for x in xs}
    for (x, y) in lf_set:
        is_edge = any((x + dx, y + dy) not in lf_set for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge and y >= 27:
            put_px(img, x, y, steel[0])
        elif x <= 5 or x >= 10:
            put_px(img, x, y, steel[0])
        elif (x, y) == (6, 27):
            put_px(img, x, y, steel[4])
        elif x <= 7 and y <= 27:
            put_px(img, x, y, steel[3])
        elif x <= 8:
            put_px(img, x, y, steel[2])
        else:
            put_px(img, x, y, steel[1])

    rf_set = {(30 - x, y) for (x, y) in lf_set}
    for (x, y) in rf_set:
        is_edge = any((x + dx, y + dy) not in rf_set for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge and y >= 27:
            put_px(img, x, y, steel[0])
        elif x <= 20 or x >= 25:
            put_px(img, x, y, steel[0])
        elif (x, y) == (21, 27):
            put_px(img, x, y, steel[3])
        elif x <= 22 and y <= 27:
            put_px(img, x, y, steel[2])
        else:
            put_px(img, x, y, steel[1])

    # 3. 3D cylindrical iron drum barrel (visible 3/4 top plane behind front bezel)
    def in_ellipse(x, y, cx, cy, rx, ry):
        return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0

    drum_set = set()
    for y in range(6, 28):
        for x in range(5, 26):
            # Extrude cylinder from cy=14.1 (back-top) to cy=19.0 (front bezel)
            for step in range(11):
                cy = 14.1 + (19.0 - 14.1) * (step / 10.0)
                if in_ellipse(x, y, 15.0, cy, 10.35, 8.25):
                    drum_set.add((x, y))
                    break

    front_set = {
        (x, y)
        for y in range(10, 28)
        for x in range(5, 26)
        if in_ellipse(x, y, 15.0, 19.0, 10.35, 8.35)
    }

    for (x, y) in drum_set:
        if (x, y) in front_set:
            continue
        is_outer = any((x + dx, y + dy) not in drum_set for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_outer:
            put_px(img, x, y, steel[0])
            continue
        # Seam shadow right behind front bezel top edge and mid barrel groove
        if (x, y + 1) in front_set:
            put_px(img, x, y, steel[1])
            continue
        nx = (x - 15.0) / 10.35
        if -0.52 <= nx < -0.18:
            col = steel[5]
        elif -0.72 <= nx < 0.18:
            col = steel[4]
        elif nx < -0.72 or (0.18 <= nx < 0.52):
            col = steel[3]
        elif 0.52 <= nx < 0.78:
            col = steel[2]
        else:
            col = steel[1]
        # Subtle machined concentric groove on the top barrel
        if in_ellipse(x, y, 15.0, 16.5, 10.35, 8.25) and not in_ellipse(x, y, 15.0, 17.3, 10.35, 8.25):
            if col == steel[5]:
                col = steel[4]
            elif col == steel[4]:
                col = steel[3]
            elif col == steel[3]:
                col = steel[2]
        put_px(img, x, y, col)

    # Short iron bell-mounting posts on top plane
    for (px_x, px_y, c) in [
        (9, 8, steel[0]), (10, 8, steel[3]), (9, 9, steel[4]), (10, 9, steel[2]), (11, 9, steel[0]),
        (19, 9, steel[0]), (20, 8, steel[2]), (21, 8, steel[0]), (20, 9, steel[2]), (21, 9, steel[1]),
    ]:
        put_px(img, px_x, px_y, c)

    # 4. Arching brass carry handle & central striker hammer at the top
    # Top arch (y=1..6, x=11..19) with transparent window underneath
    hline(img, 13, 17, 1, brass[0])
    put_px(img, 12, 2, brass[0])
    put_px(img, 13, 2, brass[5])
    put_px(img, 14, 2, brass[5])
    put_px(img, 15, 2, brass[4])
    put_px(img, 16, 2, brass[3])
    put_px(img, 17, 2, brass[3])
    put_px(img, 18, 2, brass[0])

    put_px(img, 11, 3, brass[0])
    put_px(img, 12, 3, brass[4])
    hline(img, 13, 17, 3, brass[0])
    put_px(img, 18, 3, brass[2])
    put_px(img, 19, 3, brass[0])

    for hy in (4, 5):
        put_px(img, 11, hy, brass[0])
        put_px(img, 12, hy, brass[3] if hy == 4 else brass[2])
        put_px(img, 13, hy, brass[0])
        put_px(img, 17, hy, brass[0])
        put_px(img, 18, hy, brass[2] if hy == 4 else brass[1])
        put_px(img, 19, hy, brass[0])

    # Handle base brackets sitting on top of the iron drum
    put_px(img, 11, 6, brass[0])
    put_px(img, 12, 6, brass[2])
    put_px(img, 18, 6, brass[1])
    put_px(img, 19, 6, brass[0])

    # Central brass striker hammer between the bells
    put_px(img, 15, 5, brass[0])
    put_px(img, 14, 6, brass[0])
    put_px(img, 15, 6, brass[4])
    put_px(img, 16, 6, brass[0])
    put_px(img, 15, 7, steel[3])

    # 5. Twin oversized tilted brass bells on top-left and top-right
    left_bell_rows = {
        3: range(5, 9),
        4: range(4, 11),
        5: range(3, 11),
        6: range(3, 10),
        7: range(3, 10),
        8: range(3, 9),
        9: range(3, 8),
        10: range(4, 6),
    }
    lb_set = {(x, y) for y, xs in left_bell_rows.items() for x in xs}
    # Finial peg on left bell apex
    lb_finial = {(3, 3), (4, 3), (3, 4)}
    lb_all = lb_set | lb_finial

    for (x, y) in lb_all:
        is_edge = any((x + dx, y + dy) not in lb_all for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge:
            put_px(img, x, y, brass[0])
        elif (x, y) == (4, 4) or (x, y) == (5, 4) or (x, y) == (4, 5):
            put_px(img, x, y, brass[5])
        elif x + y >= 15:
            # Curved hollow underside lip of bell
            put_px(img, x, y, brass[1])
        elif x + y <= 11:
            put_px(img, x, y, brass[4])
        elif x + y <= 13:
            put_px(img, x, y, brass[3])
        else:
            put_px(img, x, y, brass[2])

    rb_all = {(30 - x, y) for (x, y) in lb_all}
    for (x, y) in rb_all:
        is_edge = any((x + dx, y + dy) not in rb_all for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        mx = 30 - x  # mirror coord for mouth distance
        if is_edge:
            put_px(img, x, y, brass[0])
        elif mx + y >= 15:
            put_px(img, x, y, brass[1])
        elif (x, y) in {(22, 4), (23, 4)}:
            put_px(img, x, y, brass[5])
        elif x <= 23 and y <= 6:
            put_px(img, x, y, brass[4])
        elif x <= 25 and y <= 7:
            put_px(img, x, y, brass[3])
        elif x <= 26 and y <= 8:
            put_px(img, x, y, brass[2])
        else:
            put_px(img, x, y, brass[1])

    # 6. Front circular iron bezel + crisp bright white dial
    dial_set = {
        (x, y)
        for (x, y) in front_set
        if in_ellipse(x, y, 15.0, 19.0, 8.35, 6.45)
    }

    for (x, y) in front_set:
        if (x, y) in dial_set:
            continue
        is_front_edge = any((x + dx, y + dy) not in front_set for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        is_sprite_edge = any(
            (x + dx, y + dy) not in (front_set | drum_set)
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        touches_dial = any((x + dx, y + dy) in dial_set for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])

        dx = x - 15.0
        dy = y - 19.0
        if is_sprite_edge:
            put_px(img, x, y, steel[0])
        elif is_front_edge and dy < 0:
            # Raised front bezel rim stepping forward from top cylinder barrel
            if dx < -1:
                put_px(img, x, y, steel[5])
            elif dx < 4:
                put_px(img, x, y, steel[4])
            else:
                put_px(img, x, y, steel[3])
        elif touches_dial:
            if dx + dy < -1:
                put_px(img, x, y, steel[1])
            elif dx + dy > 3:
                put_px(img, x, y, steel[3])
            else:
                put_px(img, x, y, steel[2])
        else:
            if dx + dy < -4:
                put_px(img, x, y, steel[4])
            elif dx + dy < 2:
                put_px(img, x, y, steel[3])
            elif dx + dy < 7:
                put_px(img, x, y, steel[2])
            else:
                put_px(img, x, y, steel[1])

    # White clock dial interior shading (light, clean, recessed under upper bezel)
    for (x, y) in dial_set:
        if (x, y - 1) not in dial_set or ((x - 1, y) not in dial_set and y <= 17):
            put_px(img, x, y, white[4])
        elif (x - 15) + (y - 19) >= 7:
            put_px(img, x, y, white[4])
        elif (x - 15) + (y - 19) >= 3:
            put_px(img, x, y, white[5])
        else:
            put_px(img, x, y, white[6])

    # 12 hour numbers / markers around the light dial
    cardinal_numbers = [
        (15, 13, conc[0]), (14, 13, white[2]),  # 12
        (22, 19, conc[0]), (22, 18, white[2]),  # 3
        (15, 25, conc[0]), (14, 25, white[2]),  # 6
        (8, 19, conc[0]), (8, 18, white[2]),    # 9
    ]
    for mx, my, mc in cardinal_numbers:
        put_px(img, mx, my, mc)

    other_hours = [
        (18, 14), (21, 16), (21, 22), (18, 24),
        (12, 24), (9, 22), (9, 16), (12, 14),
    ]
    for mx, my in other_hours:
        put_px(img, mx, my, conc[2])

    # Subtle hand shadow on white dial
    for sy in range(16, 19):
        put_px(img, 16, sy, white[3])
    for sx in range(16, 19):
        put_px(img, sx, 20, white[3])

    # Crisp clock hands at 3 o'clock (minute straight up to 12, hour straight right to 3)
    for hy in range(15, 19):
        put_px(img, 15, hy, ink[0])
    for hx in range(16, 19):
        put_px(img, hx, 19, ink[0])
    # Center brass pivot pin
    put_px(img, 15, 19, brass[1])

    return img


def draw_copper_coal_scuttle_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    copper = PAL["orange"]
    leather = PAL["cream"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    asph = PAL["asphalt"]

    # 1. Ground contact shadow under all four legs and low bucket belly
    for y in range(25, 31):
        for x in range(3, 29):
            nx = (x - 15.5) / 12.2
            ny = (y - 27.6) / 2.6
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                put_px(img, x, y, asph[0] if d2 <= 0.52 else asph[1])

    # 2. Rear pair of short forged-iron legs (visible in 3/4 view behind side flanks)
    def draw_short_leg(x0, x1, y0, y1, shades):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y in (y0, y1):
                    put_px(img, x, y, steel[0])
                else:
                    idx = min(len(shades) - 1, x - (x0 + 1))
                    put_px(img, x, y, shades[idx])

    draw_short_leg(3, 5, 21, 25, [steel[2]])
    draw_short_leg(26, 28, 21, 25, [steel[1]])
    # Extra shadow directly under rear feet
    hline(img, 3, 5, 26, asph[0])
    hline(img, 26, 28, 26, asph[0])

    # 3. Front pair of short block legs (foreground left & right)
    for y in range(24, 30):
        for x in range(6, 10):
            if x in (6, 9) or y == 29:
                put_px(img, x, y, steel[0])
            elif x == 7:
                put_px(img, x, y, steel[4] if y <= 26 else steel[3])
            else:
                put_px(img, x, y, steel[2] if y <= 26 else steel[1])

        for x in range(22, 26):
            if x in (22, 25) or y == 29:
                put_px(img, x, y, steel[0])
            elif x == 23:
                put_px(img, x, y, steel[3] if y <= 26 else steel[2])
            else:
                put_px(img, x, y, steel[1])

    # 4. Big tipped flared copper coal bucket body (3/4 top-down frustum + wide rolled mouth)
    def in_ellipse(x, y, cx, cy, rx, ry):
        return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0

    bucket_slices = []
    steps = 16
    for i in range(steps + 1):
        t = i / float(steps)
        cy = 11.8 + (18.0 - 11.8) * t
        rx = 8.6 + (11.5 - 8.6) * t
        ry = 5.8 + (7.35 - 5.8) * t
        bucket_slices.append((t, 15.5, cy, rx, ry))

    bucket_map = {}
    for y in range(6, 26):
        for x in range(4, 28):
            max_t = -1.0
            for (t, cx, cy, rx, ry) in bucket_slices:
                if in_ellipse(x, y, cx, cy, rx, ry):
                    if t > max_t:
                        max_t = t
            if max_t >= 0.0:
                bucket_map[(x, y)] = max_t

    bucket_set = set(bucket_map.keys())
    rim_outer_set = {
        (x, y)
        for (x, y) in bucket_set
        if in_ellipse(x, y, 15.5, 18.0, 11.5, 7.35)
    }
    cavity_set = {
        (x, y)
        for (x, y) in rim_outer_set
        if in_ellipse(x, y, 15.5, 18.2, 9.25, 5.35)
    }
    rim_set = rim_outer_set - cavity_set

    # Exterior top barrel & flared side walls of the tipped copper bucket
    for (x, y) in bucket_set:
        if (x, y) in rim_outer_set:
            continue
        is_outer = any((x + dx, y + dy) not in bucket_set for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_outer:
            put_px(img, x, y, copper[0])
            continue
        if (x, y + 1) in rim_outer_set:
            # Crease behind rolled front copper lip
            put_px(img, x, y, copper[1])
            continue

        t = bucket_map[(x, y)]
        nx = (x - 15.5) / 10.5
        if -0.52 <= nx < -0.15:
            col_idx = 5
        elif -0.78 <= nx < 0.18:
            col_idx = 4
        elif nx < -0.78 or (0.18 <= nx < 0.50):
            col_idx = 3
        elif 0.50 <= nx < 0.78:
            col_idx = 2
        else:
            col_idx = 1

        # Hammered copper mid-barrel hoop seam for round bucket volume (no eye-like rivets)
        if 0.36 <= t <= 0.48:
            col_idx = max(1, col_idx - 1)
        elif 0.49 <= t <= 0.58:
            col_idx = min(5, col_idx + 1)

        put_px(img, x, y, copper[col_idx])

    # Thick rolled copper rim framing the open bucket seat & curved side armrests
    for (x, y) in rim_set:
        is_outer_bucket = any((x + dx, y + dy) not in bucket_set for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        is_front_lip_top = (y <= 15) and any((x + dx, y + dy) not in rim_outer_set for dx, dy in [(0, -1), (-1, 0), (1, 0)])
        touches_cavity = any((x + dx, y + dy) in cavity_set for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])

        dx = x - 15.5
        dy = y - 18.0
        if is_outer_bucket:
            put_px(img, x, y, copper[0])
        elif touches_cavity and dy > 1.5:
            put_px(img, x, y, copper[1] if dx < 0 else copper[0])
        elif is_front_lip_top:
            if dx < -1.5:
                put_px(img, x, y, copper[5])
            elif dx < 4.5:
                put_px(img, x, y, copper[4])
            else:
                put_px(img, x, y, copper[3])
        else:
            # Side armrest rolls & bottom copper cradle lip
            if dx < -5.0 and dy < 2.0:
                put_px(img, x, y, copper[5] if dy < -1.0 else copper[4])
            elif dy > 3.0:
                # Bottom copper lip under cushion
                if dx < -2.0:
                    put_px(img, x, y, copper[4])
                elif dx < 3.5:
                    put_px(img, x, y, copper[3])
                else:
                    put_px(img, x, y, copper[2])
            elif dx > 5.0:
                put_px(img, x, y, copper[2] if dy < 0.0 else copper[1])
            else:
                put_px(img, x, y, copper[3])

    # Warm shaded copper interior visible at the upper back/sides of the open bucket
    for (x, y) in cavity_set:
        if (x, y - 1) in rim_set:
            put_px(img, x, y, copper[1])
        else:
            # Reflected warm copper glow inside tilted bucket wall
            nx = (x - 15.5) / 9.25
            if x in (11, 16, 20):
                # Subtle curved bucket stave seams inside
                put_px(img, x, y, copper[1])
            elif nx > 0.15:
                put_px(img, x, y, copper[3])
            else:
                put_px(img, x, y, copper[2])

    # 5. Plump square-ish buff leather armchair cushion tucked inside the open bucket
    # Top sitting plane (y=15..19) + front bolster face (y=20..22), leaving copper rim visible at y=23..25
    cushion_rows = {
        14: range(10, 22),  # Back seam outline against inner copper wall
        15: range(9, 23),
        16: range(8, 24),
        17: range(8, 24),
        18: range(8, 24),
        19: range(8, 24),
        20: range(8, 24),
        21: range(8, 24),
        22: range(9, 23),
    }
    cush_set = {
        (x, y)
        for y, xs in cushion_rows.items()
        for x in xs
        if (x, y) in cavity_set
    }

    for (x, y) in cush_set:
        is_cush_edge = any((x + dx, y + dy) not in cush_set for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_cush_edge:
            put_px(img, x, y, leather[0])
            continue

        if y <= 19:
            # Broad 3/4 top sitting plane of the cushion
            if y == 19 and x <= 16:
                put_px(img, x, y, leather[5])
            elif x <= 14 and y <= 17:
                put_px(img, x, y, leather[5] if (x + y) <= 29 else leather[4])
            elif x <= 18:
                put_px(img, x, y, leather[4])
            else:
                put_px(img, x, y, leather[3])
        elif y == 20:
            # Front bolster crease / upper thickness
            if x <= 14:
                put_px(img, x, y, leather[3])
            elif x <= 19:
                put_px(img, x, y, leather[2])
            else:
                put_px(img, x, y, leather[1])
        else:
            # Lower front face thickness of cushion (y == 21)
            if x <= 13:
                put_px(img, x, y, leather[2])
            else:
                put_px(img, x, y, leather[1])

    # Single central button-tuft dimple & soft leather creases on seat top plane
    put_px(img, 15, 17, leather[1])
    put_px(img, 16, 17, leather[2])
    put_px(img, 14, 16, leather[3])
    put_px(img, 17, 16, leather[2])
    put_px(img, 14, 18, leather[3])
    put_px(img, 17, 18, leather[3])

    # 6. Bucket bail handle arching high overhead as the backrest (with clear air gap underneath)
    # Left & right forged-iron side pivot brackets bolted onto the copper bucket flanks
    for y in range(11, 15):
        for x in (3, 4, 5, 6):
            if y == 14 and x == 6:
                continue
            if x == 3 or (x == 6 and y < 14) or y == 14 or (y == 11 and x == 6):
                put_px(img, x, y, steel[0])
            elif (x, y) == (4, 12):
                put_px(img, x, y, steel[5])
            elif x == 4:
                put_px(img, x, y, steel[3])
            else:
                put_px(img, x, y, steel[2])

        for x in (25, 26, 27, 28):
            if y == 14 and x == 25:
                continue
            if x == 28 or (x == 25 and y < 14) or y == 14 or (y == 11 and x == 25):
                put_px(img, x, y, steel[0])
            elif (x, y) == (27, 12):
                put_px(img, x, y, steel[4])
            elif x == 26:
                put_px(img, x, y, steel[2])
            else:
                put_px(img, x, y, steel[1])

    # Left iron bail handle arm rising from side bracket (x=3..5, y=7..10) up into arch (y=2..6)
    for y in range(7, 11):
        put_px(img, 3, y, steel[0])
        put_px(img, 4, y, steel[4] if y <= 8 else steel[3])
        put_px(img, 5, y, steel[0])

    put_px(img, 4, 6, steel[0])
    put_px(img, 5, 6, steel[4])
    put_px(img, 6, 6, steel[0])

    put_px(img, 4, 5, steel[0])
    put_px(img, 5, 5, steel[4])
    put_px(img, 6, 5, steel[3])
    put_px(img, 7, 5, steel[0])

    put_px(img, 5, 4, steel[0])
    put_px(img, 6, 4, steel[5])
    put_px(img, 7, 4, steel[3])
    put_px(img, 8, 4, steel[0])
    put_px(img, 9, 4, steel[0])

    put_px(img, 6, 3, steel[0])
    put_px(img, 7, 3, steel[5])
    put_px(img, 8, 3, steel[4])
    put_px(img, 9, 3, steel[3])

    put_px(img, 8, 2, steel[0])
    put_px(img, 9, 2, steel[0])

    # Right iron bail handle arm (mirrored x -> 31 - x, shaded from top-left light)
    for y in range(7, 11):
        put_px(img, 26, y, steel[0])
        put_px(img, 27, y, steel[2] if y <= 8 else steel[1])
        put_px(img, 28, y, steel[0])

    put_px(img, 25, 6, steel[0])
    put_px(img, 26, 6, steel[2])
    put_px(img, 27, 6, steel[0])

    put_px(img, 24, 5, steel[0])
    put_px(img, 25, 5, steel[3])
    put_px(img, 26, 5, steel[2])
    put_px(img, 27, 5, steel[0])

    put_px(img, 22, 4, steel[0])
    put_px(img, 23, 4, steel[0])
    put_px(img, 24, 4, steel[3])
    put_px(img, 25, 4, steel[2])
    put_px(img, 26, 4, steel[0])

    put_px(img, 22, 3, steel[3])
    put_px(img, 23, 3, steel[3])
    put_px(img, 24, 3, steel[2])
    put_px(img, 25, 3, steel[0])

    put_px(img, 22, 2, steel[0])
    put_px(img, 23, 2, steel[0])

    # Turned wooden backrest handle sleeve across top crest of the bail arch (x=10..21, y=1..4)
    hline(img, 11, 20, 1, wood[0])
    hline(img, 11, 20, 4, wood[0])
    for x in range(10, 22):
        if x in (10, 21):
            put_px(img, x, 2, wood[0])
            put_px(img, x, 3, wood[0])
        else:
            if x <= 14:
                put_px(img, x, 2, wood[6])
                put_px(img, x, 3, wood[4])
            elif x <= 17:
                put_px(img, x, 2, wood[5])
                put_px(img, x, 3, wood[3])
            else:
                put_px(img, x, 2, wood[4])
                put_px(img, x, 3, wood[2])
    # Subtle turned wood grip ring detail in center
    put_px(img, 15, 2, wood[4])
    put_px(img, 15, 3, wood[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarf-twin-kettle-clock": draw_twin_kettle_clock(),
        "fa-dwarf-copper-coal-scuttle-seat": draw_copper_coal_scuttle_seat(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()