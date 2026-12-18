import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


COLOR_CACHE = {}
ALLOWED_RGB = set()
for _ramp, _shades in PALETTE.items():
    for _h in _shades:
        _rgba = hex_to_rgba(_h)
        COLOR_CACHE[_h] = _rgba
        ALLOWED_RGB.add(_rgba[:3])


def c(ramp, idx):
    return COLOR_CACHE[PALETTE[ramp][idx]]


def pset(px, w, h, x, y, rgba):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = rgba


def rect_fill(draw, x0, y0, x1, y1, rgba):
    draw.rectangle([x0, y0, x1, y1], fill=rgba)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for i, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: pixel {i} has non-binary alpha {a}")
        if a == 255:
            if (r, g, b) == (0, 0, 0):
                raise ValueError(f"{sprite_id}: pure black #000000 is forbidden")
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: RGB {(r, g, b)} not in locked palette")


def draw_cribbage_bench():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)
    rng = random.Random(101)

    # 1. Ground contact shadows (opaque dark shades under legs)
    for sx0, sx1, sy in [(16, 21, 20), (26, 31, 20), (2, 6, 22), (41, 45, 22)]:
        for x in range(sx0, sx1 + 1):
            pset(px, w, h, x, sy, c("asphalt", 1))
            if sx0 + 1 <= x <= sx1 - 1:
                pset(px, w, h, x, sy, c("asphalt", 0))
                pset(px, w, h, x, sy + 1, c("asphalt", 1))

    for arm_x0, arm_x1 in [(3, 15), (32, 44)]:
        for y in (29, 30):
            for x in range(arm_x0, arm_x1 + 1):
                if (x in (arm_x0, arm_x1)) and y == 30:
                    continue
                col = c("asphalt", 0) if (arm_x0 + 1 <= x <= arm_x1 - 1 and y == 29) else c("asphalt", 1)
                pset(px, w, h, x, y, col)

    # Seat top-plane geometric predicate (foreshortened 3/4 horseshoe)
    def in_seat_top(x, y):
        if y < 3 or y > 21:
            return False
        if y <= 15:
            dx = x - 23.5
            dy = y - 15.5
            in_outer = (dx / 20.0) ** 2 + (dy / 13.2) ** 2 <= 1.0
            in_inner = (dx / 9.2) ** 2 + (dy / 3.3) ** 2 < 1.0
            return in_outer and not in_inner
        if 16 <= y <= 20:
            return (4 <= x <= 14) or (33 <= x <= 43)
        return (5 <= x <= 13) or (34 <= x <= 42)

    # 2. Back-inner legs under arch & outer side legs
    for lx0, shade_l, shade_r in [(17, 3, 2), (27, 2, 1)]:
        for y in range(15, 21):
            pset(px, w, h, lx0, y, c("wood", 0))
            pset(px, w, h, lx0 + 1, y, c("wood", shade_l))
            pset(px, w, h, lx0 + 2, y, c("wood", shade_r))
            pset(px, w, h, lx0 + 3, y, c("wood", 0))
        for x in range(lx0, lx0 + 4):
            pset(px, w, h, x, 20, c("wood", 0))

    # Outer side mid-bend legs
    for y in range(15, 23):
        pset(px, w, h, 3, y, c("wood", 0))
        pset(px, w, h, 4, y, c("wood", 4))
        pset(px, w, h, 5, y, c("wood", 0))
        pset(px, w, h, 42, y, c("wood", 0))
        pset(px, w, h, 43, y, c("wood", 2))
        pset(px, w, h, 44, y, c("wood", 0))
    for x in (3, 4, 5):
        pset(px, w, h, x, 22, c("wood", 0))
    for x in (42, 43, 44):
        pset(px, w, h, x, 22, c("wood", 0))

    # 3. 3/4 vertical slab thickness + recessed under-apron beneath entire seat
    for y in range(4, 26):
        for x in range(2, 46):
            if in_seat_top(x, y):
                continue
            depth = 0
            for k in (1, 2, 3):
                if in_seat_top(x, y - k):
                    depth = k
                    break
            if depth > 0:
                if depth == 3 or not (in_seat_top(x - 1, y - depth) and in_seat_top(x + 1, y - depth)):
                    pset(px, w, h, x, y, c("wood", 0))
                elif depth == 1:
                    shade = 4 if x < 24 else 3
                    pset(px, w, h, x, y, c("wood", shade))
                else:
                    shade = 3 if x < 24 else 2
                    pset(px, w, h, x, y, c("wood", shade))

    # 4. Front arm trestle faces & stout twin-notched oak legs
    for is_right, ax0, ax1 in [(False, 4, 14), (True, 33, 43)]:
        # Slab front face (y = 21..24)
        for y in range(21, 25):
            for x in range(ax0, ax1 + 1):
                if in_seat_top(x, y):
                    continue
                if x in (ax0, ax1) or y == 24:
                    pset(px, w, h, x, y, c("wood", 0))
                else:
                    base = 4 if not is_right else 3
                    if y == 22 and x in (ax0 + 2, ax1 - 2):
                        pset(px, w, h, x, y, c("cedar", 5 if not is_right else 4))
                    elif y == 23:
                        pset(px, w, h, x, y, c("wood", base - 1))
                    else:
                        pset(px, w, h, x, y, c("wood", base))

        # Cross-apron & twin notched legs (y = 25..29)
        lx = ax0 + 1
        rx = ax1 - 1
        mid = (lx + rx) // 2
        for y in range(25, 30):
            for x in range(lx, rx + 1):
                if y >= 27 and x == mid:
                    continue  # notched arch cutout between twin legs
                if x in (lx, rx) or y == 29 or (y >= 27 and x in (mid - 1, mid + 1)) or (y == 26 and x == mid):
                    pset(px, w, h, x, y, c("wood", 0))
                elif y == 25:
                    pset(px, w, h, x, y, c("wood", 2 if not is_right else 1))
                else:
                    s = (4 if x < mid else 3) if not is_right else (3 if x < mid else 2)
                    pset(px, w, h, x, y, c("wood", s))

    # 5. Oak seat top surface with wood grain, cribbage track groove, and bevels
    for y in range(3, 22):
        for x in range(3, 45):
            if not in_seat_top(x, y):
                continue
            is_outline = not (
                in_seat_top(x - 1, y)
                and in_seat_top(x + 1, y)
                and in_seat_top(x, y - 1)
                and in_seat_top(x, y + 1)
            )
            if is_outline:
                pset(px, w, h, x, y, c("wood", 0))
                continue

            # Directional top-left sunlight + subtle oak plank grain
            light = (24 - x) * 0.45 + (13 - y) * 0.85
            grain = ((x * 3 + y * 7) % 11 == 0) or (rng.random() < 0.06)

            # Top/left rim highlight bevel
            near_top_left_edge = (not in_seat_top(x, y - 2) and y <= 14) or (not in_seat_top(x - 2, y) and x < 20)
            if near_top_left_edge and light > -4:
                col = c("cedar", 5) if light > 3 else c("cedar", 4)
            elif light > 8:
                col = c("wood", 5) if grain else c("cedar", 4)
            elif light > -3:
                col = c("wood", 4) if grain else c("wood", 5)
            else:
                col = c("wood", 3) if grain else c("wood", 4)
            pset(px, w, h, x, y, col)

    # Curved cribbage track divider line between outer and inner rows + start bars
    for deg in range(180, -1, -2):
        rad = math.radians(deg)
        tx = int(round(23.5 - 14.5 * math.cos(rad)))
        ty = int(round(15.5 - 7.3 * math.sin(rad)))
        if in_seat_top(tx, ty):
            pset(px, w, h, tx, ty, c("wood", 3))
    for y in range(14, 20):
        pset(px, w, h, 9, y, c("wood", 3))
        pset(px, w, h, 38, y, c("wood", 3))
    # Cribbage street group ticks across the arms
    for x in range(5, 14):
        pset(px, w, h, x, 16, c("wood", 3))
        pset(px, w, h, x, 19, c("wood", 3))
    for x in range(34, 43):
        pset(px, w, h, x, 16, c("wood", 3))
        pset(px, w, h, x, 19, c("wood", 3))

    # 6. Two concentric rows of broad 2x2 peg holes around the horseshoe seat
    left_outer_holes = [(6, 17), (6, 14), (8, 10), (12, 7), (17, 6)]
    outer_holes = left_outer_holes + [(23, 5)] + [(46 - hx, hy) for hx, hy in reversed(left_outer_holes)]

    left_inner_holes = [(10, 17), (10, 14), (12, 11), (17, 9)]
    inner_holes = left_inner_holes + [(23, 9)] + [(46 - hx, hy) for hx, hy in reversed(left_inner_holes)]

    for hx, hy in outer_holes + inner_holes:
        pset(px, w, h, hx, hy, c("darkwood", 0))
        pset(px, w, h, hx + 1, hy, c("wood", 0))
        pset(px, w, h, hx, hy + 1, c("wood", 0))
        pset(px, w, h, hx + 1, hy + 1, c("wood", 2))
        # Sunlit lower-right drilled rim catchlight
        if in_seat_top(hx + 1, hy + 2) and in_seat_top(hx + 1, hy + 3):
            pset(px, w, h, hx + 1, hy + 2, c("cedar", 5))

    # 7. Red scoring peg projecting upward from outer-bend peg hole (17, 6)
    # Cast shadow on oak seat
    pset(px, w, h, 19, 7, c("wood", 2))
    pset(px, w, h, 20, 7, c("wood", 2))
    pset(px, w, h, 19, 8, c("wood", 3))

    # Base planted in hole (17..18, 6..7)
    pset(px, w, h, 17, 7, c("darkwood", 0))
    pset(px, w, h, 18, 7, c("darkwood", 0))
    pset(px, w, h, 16, 6, c("red", 0))
    pset(px, w, h, 17, 6, c("red", 3))
    pset(px, w, h, 18, 6, c("red", 1))
    pset(px, w, h, 19, 6, c("red", 0))

    # Tapered shaft & collar (y = 4..5)
    for x, idx in [(16, 0), (17, 4), (18, 2), (19, 0)]:
        pset(px, w, h, x, 5, c("red", idx))
    for x, idx in [(16, 0), (17, 2), (18, 1), (19, 0)]:
        pset(px, w, h, x, 4, c("red", idx))

    # Turned bulbous cribbage peg head projecting above the outer bend (y = 1..3)
    for x, idx in [(15, 0), (16, 3), (17, 3), (18, 2), (19, 1), (20, 0)]:
        pset(px, w, h, x, 3, c("red", idx))
    for x, idx in [(15, 0), (16, 5), (17, 4), (18, 3), (19, 2), (20, 0)]:
        pset(px, w, h, x, 2, c("red", idx))
    for x in range(16, 20):
        pset(px, w, h, x, 1, c("red", 0))

    return img


def draw_pie_safe():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadow
    for y in range(25, 31):
        for x in range(5, 27):
            d = ((x - 15.5) / 10.2) ** 2 + ((y - 27.8) / 2.8) ** 2
            if d <= 1.0:
                pset(px, w, h, x, y, c("asphalt", 0 if d < 0.55 else 1))

    # 2. Oversized squared tankard handles on left (x=1..7) and right (x=24..30)
    # Left handle '[' with clear 3x6 transparent hole (x=4..6, y=16..21)
    rect_fill(draw, 1, 12, 7, 25, c("blue", 0))
    for y in range(16, 22):
        for x in range(4, 7):
            pset(px, w, h, x, y, (0, 0, 0, 0))
    # Left handle thumb-rest spur
    pset(px, w, h, 2, 11, c("blue", 0))
    pset(px, w, h, 3, 11, c("blue", 0))
    pset(px, w, h, 2, 12, c("blue", 5))
    # Left handle 3/4 top bar & vertical grip & lower return bar
    for x in range(2, 7):
        pset(px, w, h, x, 13, c("blue", 5 if x <= 4 else 4))
        pset(px, w, h, x, 14, c("blue", 3 if x <= 4 else 2))
        pset(px, w, h, x, 23, c("blue", 4 if x <= 4 else 3))
        pset(px, w, h, x, 24, c("blue", 2 if x <= 4 else 1))
    for y in range(13, 25):
        pset(px, w, h, 2, y, c("blue", 5 if y <= 16 else (4 if y <= 21 else 3)))

    # Right handle ']' with clear 3x6 transparent hole (x=25..27, y=16..21)
    rect_fill(draw, 24, 12, 30, 25, c("blue", 0))
    for y in range(16, 22):
        for x in range(25, 28):
            pset(px, w, h, x, y, (0, 0, 0, 0))
    # Right handle thumb-rest spur
    pset(px, w, h, 28, 11, c("blue", 0))
    pset(px, w, h, 29, 11, c("blue", 0))
    pset(px, w, h, 29, 12, c("blue", 3))
    # Right handle 3/4 shading (darker right side)
    for x in range(25, 30):
        pset(px, w, h, x, 13, c("blue", 4 if x <= 27 else 3))
        pset(px, w, h, x, 14, c("blue", 2 if x <= 27 else 1))
        pset(px, w, h, x, 23, c("blue", 3 if x <= 27 else 2))
        pset(px, w, h, x, 24, c("blue", 1))
    for y in range(13, 25):
        pset(px, w, h, 29, y, c("blue", 3 if y <= 17 else 2))

    # 3. Round blue pie carrier drum body (x=7..24)
    col_shade = {
        8: 3, 9: 5, 10: 5, 11: 4, 12: 4, 13: 3, 14: 3, 15: 3,
        16: 3, 17: 2, 18: 2, 19: 2, 20: 1, 21: 1, 22: 1, 23: 2,
    }
    for x in range(7, 25):
        dx_norm = (x - 15.5) / 8.8
        arc = math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
        y_bot = int(round(25.0 + 3.8 * arc))
        y_seam = int(round(18.6 + 2.8 * arc))

        for y in range(9, y_bot + 1):
            if x in (7, 24) or y == y_bot:
                pset(px, w, h, x, y, c("blue", 0))
                continue

            s = col_shade[x]
            if y == y_bot - 1:
                s = min(5, s + 1) if x < 17 else max(1, s)
            elif y == y_bot - 2:
                s = max(1, s - 1)
            elif y == y_seam:
                s = min(5, s + 1)
            elif y == y_seam + 1:
                s = max(0, s - 1)

            pset(px, w, h, x, y, c("blue", s))

    # Copper mounting brackets & rivets joining oversized tankard handles to body
    for ry in (13, 23):
        pset(px, w, h, 7, ry, c("orange", 4))
        pset(px, w, h, 7, ry + 1, c("orange", 2))
        pset(px, w, h, 24, ry, c("orange", 3))
        pset(px, w, h, 24, ry + 1, c("orange", 1))

    # Punched breathable pie-safe ventilation holes on upper and lower tiers
    for vx in (11, 13, 18, 20):
        arc = math.sqrt(max(0.0, 1.0 - ((vx - 15.5) / 8.8) ** 2))
        vy_up = int(round(15.6 + 2.2 * arc))
        vy_lo = int(round(21.8 + 2.5 * arc))
        for vy in (vy_up, vy_lo):
            pset(px, w, h, vx, vy, c("blue", 0))
            pset(px, w, h, vx, vy + 1, c("blue", min(5, col_shade[vx] + 1)))

    # 4. Flat copper lid (wide 3/4 elliptical top plane x=6..25, y=3..12 + 2px overhanging rim)
    def in_lid_top(x, y):
        return ((x - 15.5) / 9.8) ** 2 + ((y - 8.0) / 4.8) ** 2 <= 1.0

    # Cast shadow under overhanging copper lid onto blue drum
    for x in range(8, 24):
        lid_ys = [y for y in range(3, 14) if in_lid_top(x, y)]
        if lid_ys:
            y_rim_bot = max(lid_ys) + 2
            pset(px, w, h, x, y_rim_bot + 1, c("navy", 0))

    # Vertical overhanging rim of flat copper lid (2px tall)
    for x in range(6, 26):
        lid_ys = [y for y in range(3, 14) if in_lid_top(x, y)]
        if not lid_ys:
            continue
        ymax = max(lid_ys)
        for dy in (1, 2):
            ry = ymax + dy
            if x in (6, 25) or dy == 2:
                pset(px, w, h, x, ry, c("orange", 0))
            else:
                if x <= 9:
                    rs = 3
                elif x <= 13:
                    rs = 5 if x in (10, 11) else 4
                elif x <= 18:
                    rs = 3
                elif x <= 22:
                    rs = 2
                else:
                    rs = 1
                pset(px, w, h, x, ry, c("orange", rs))

    # Flat copper lid top surface with diagonal brushed-copper specular sheen & stamped ring
    for y in range(3, 14):
        for x in range(6, 26):
            if not in_lid_top(x, y):
                continue
            is_edge = not (
                in_lid_top(x - 1, y)
                and in_lid_top(x + 1, y)
                and in_lid_top(x, y - 1)
                and in_lid_top(x, y + 1)
            )
            if is_edge:
                pset(px, w, h, x, y, c("orange", 0))
                continue

            # Diagonal flat-metal reflection coordinate
            u = (x - 15.5) * 0.72 + (y - 8.0) * 1.15
            r_ring = math.sqrt(((x - 15.5) / 7.2) ** 2 + ((y - 8.0) / 3.4) ** 2)

            if -3.4 <= u <= -2.1:
                col = c("orange", 5)
            elif -5.2 <= u <= -0.8:
                col = c("orange", 4)
            elif 1.8 <= u <= 3.1:
                col = c("orange", 4)
            elif u > 5.2:
                col = c("orange", 2)
            else:
                col = c("orange", 3) if (x + y) % 3 != 0 else c("brick", 5)

            # Subtle recessed concentric flat-spun ring
            if 0.88 <= r_ring <= 1.06:
                col = c("orange", 2) if (x - 15.5 + (y - 8.0) * 1.5) < 0 else c("orange", 4)

            pset(px, w, h, x, y, col)

    # Flush copper strap tab in center & front copper lid clasp
    pset(px, w, h, 14, 8, c("orange", 1))
    pset(px, w, h, 15, 8, c("orange", 5))
    pset(px, w, h, 16, 8, c("orange", 4))
    pset(px, w, h, 17, 8, c("orange", 1))

    # Small copper clasp hooking over front lip (x=15..16, y=13..16)
    for y in range(13, 17):
        pset(px, w, h, 14, y, c("orange", 0) if y >= 14 else px[14, y])
        pset(px, w, h, 17, y, c("orange", 0) if y >= 14 else px[17, y])
    pset(px, w, h, 15, 14, c("orange", 5))
    pset(px, w, h, 16, 14, c("orange", 4))
    pset(px, w, h, 15, 15, c("orange", 4))
    pset(px, w, h, 16, 15, c("orange", 2))
    pset(px, w, h, 15, 16, c("orange", 0))
    pset(px, w, h, 16, 16, c("orange", 0))

    return img


def draw_onion_soup_loaf_rack():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    rng = random.Random(303)

    # 1. Ground contact shadow under squat wooden cradle
    for y in range(26, 31):
        for x in range(2, 30):
            in_left_foot = 2 <= x <= 11 and 27 <= y <= 30
            in_right_foot = 20 <= x <= 29 and 27 <= y <= 30
            in_bridge = 8 <= x <= 23 and 27 <= y <= 29
            if in_left_foot or in_right_foot or in_bridge:
                if y == 30 and x in (2, 11, 20, 29):
                    continue
                core = (3 <= x <= 9 and y == 29) or (22 <= x <= 28 and y == 29) or (10 <= x <= 21 and y == 28)
                pset(px, w, h, x, y, c("asphalt", 0 if core else 1))

    # 2. Back-side wooden cradle rails & low rear post caps hugging lower sides of loaf
    for is_right in (False, True):
        for y in range(13, 19):
            for dx in range(4):
                x = (2 + dx) if not is_right else (29 - dx)
                if dx in (0, 3) or y == 13:
                    pset(px, w, h, x, y, c("darkwood", 0))
                elif y == 14:
                    pset(px, w, h, x, y, c("wood", 4 if not is_right else 3))
                else:
                    pset(px, w, h, x, y, c("wood", 3 if not is_right else 1))

    # 3. Round loaf split into four attached petals around central soup well
    def in_petal_nw(x, y):
        if x > 14 and y <= 6:
            return False
        u = (x - 9.8) * 0.90 + (y - 7.3) * 0.42
        v = -(x - 9.8) * 0.42 + (y - 7.3) * 0.90
        return (u / 5.7) ** 2 + (v / 4.1) ** 2 <= 1.0

    def in_petal_ne(x, y):
        return in_petal_nw(31 - x, y)

    def in_petal_sw(x, y):
        u = (x - 9.8) * 0.90 - (y - 15.4) * 0.42
        v = (x - 9.8) * 0.42 + (y - 15.4) * 0.90
        return (u / 5.8) ** 2 + (v / 4.4) ** 2 <= 1.0

    def in_petal_se(x, y):
        return in_petal_sw(31 - x, y)

    def in_attached_base(x, y):
        if y < 12:
            return False
        return ((x - 15.5) / 9.2) ** 2 + ((y - 16.8) / 6.2) ** 2 <= 1.0

    def in_loaf(x, y):
        # Carve distinct top V-cleft and left/right petal notches
        if y <= 5 and 15 <= x <= 16:
            return False
        if y == 11 and (x <= 5 or x >= 26):
            return False
        return (
            in_petal_nw(x, y)
            or in_petal_ne(x, y)
            or in_petal_sw(x, y)
            or in_petal_se(x, y)
            or in_attached_base(x, y)
        )

    def soup_well_dist(x, y):
        return ((x - 15.5) / 6.4) ** 2 + ((y - 11.3) / 4.0) ** 2

    # Render loaf outer crust & torn pale inner petal crumb
    for y in range(2, 25):
        for x in range(3, 29):
            if not in_loaf(x, y):
                continue
            is_outline = not (
                in_loaf(x - 1, y)
                and in_loaf(x + 1, y)
                and in_loaf(x, y - 1)
                and in_loaf(x, y + 1)
            )
            if is_outline:
                pset(px, w, h, x, y, c("floorwood", 0))
                continue

            wd = soup_well_dist(x, y)
            if wd <= 1.0:
                continue  # filled by deep soup well next

            # Determine whether pixel belongs to pale torn inner crumb of the 4 split petals
            near_well = wd <= 1.85 and y <= 16
            near_top_split = 13 <= x <= 18 and 5 <= y <= 8
            near_side_split = 9 <= y <= 12 and (6 <= x <= 10 or 21 <= x <= 25)
            near_front_split = 14 <= x <= 17 and 15 <= y <= 19

            light = (15.5 - x) * 0.45 + (12.5 - y) * 0.7

            if near_well or near_top_split or near_side_split or near_front_split:
                # Torn inner bread crumb texture
                tex = (x * 5 + y * 3) % 7 == 0
                if light > 4.5:
                    idx = 5 if tex else 6
                elif light > 0.0:
                    idx = 4 if tex else 5
                elif light > -4.5:
                    idx = 3 if tex else 4
                else:
                    idx = 2 if tex else 3
                pset(px, w, h, x, y, c("cream", idx))
            else:
                # Golden-brown baked outer crust of the 4 petals & attached lower belly
                grain = rng.random() < 0.12
                if light > 5.5:
                    idx = 4 if grain else 5
                elif light > 1.5:
                    idx = 3 if grain else 4
                elif light > -3.0:
                    idx = 2 if grain else 3
                elif light > -7.0:
                    idx = 1 if grain else 2
                else:
                    idx = 1
                pset(px, w, h, x, y, c("floorwood", idx))

    # Accentuate the 4 petal division creases so all four attached petals read crisply
    # Top cleft crease
    pset(px, w, h, 15, 6, c("cream", 2))
    pset(px, w, h, 16, 6, c("cream", 1))
    # Left & right horizontal petal split creases
    for x in (6, 7, 8):
        pset(px, w, h, x, 11, c("floorwood", 2) if x == 6 else c("cream", 2))
    for x in (23, 24, 25):
        pset(px, w, h, x, 11, c("floorwood", 1) if x == 25 else c("cream", 1))
    # Front vertical petal split crease uniting into attached lower boule base at y=20
    for y in range(16, 20):
        pset(px, w, h, 15, y, c("floorwood", 2 if y < 19 else 1))
        pset(px, w, h, 16, y, c("floorwood", 1))

    # 4. Deep pool of brown onion soup inside the central hollow
    for x in range(9, 23):
        well_ys = [y for y in range(7, 16) if soup_well_dist(x, y) <= 1.0]
        if not well_ys:
            continue
        y_top = min(well_ys)
        for y in well_ys:
            # 2px inner vertical crumb cliff on the back wall showing deep hollow
            if y == y_top and y <= 9:
                pset(px, w, h, x, y, c("cream", 3 if x < 16 else 2))
            elif y == y_top + 1 and y <= 10:
                # Broth-soaked crust waterline
                pset(px, w, h, x, y, c("soil", 2 if x < 16 else 1))
            else:
                # Deep rich mahogany-brown onion broth
                d_edge = (x - 15.5) * 0.35 + (y - 12.2) * 0.8
                if y == y_top + 2 or x <= 10:
                    col = c("darkwood", 1)
                elif d_edge < -1.0:
                    col = c("floorwood", 0)
                elif d_edge < 0.6:
                    col = c("cha", 2)
                elif d_edge < 2.0:
                    col = c("cha", 3)
                else:
                    col = c("floorwood", 2)
                pset(px, w, h, x, y, col)

    # Caramelized onion rings & strands floating in the deep brown broth + wet highlight
    onion_pixels = [
        (11, 11, ("cha", 5)),
        (12, 10, ("orange", 4)),
        (13, 10, ("cha", 6)),
        (14, 11, ("cha", 5)),
        (13, 12, ("cha", 4)),
        (17, 11, ("cha", 4)),
        (18, 12, ("cha", 6)),
        (19, 12, ("orange", 4)),
        (20, 11, ("cha", 5)),
        (15, 13, ("cha", 5)),
        (16, 13, ("cha", 4)),
    ]
    for ox, oy, (rmp, idx) in onion_pixels:
        if soup_well_dist(ox, oy) <= 1.0:
            pset(px, w, h, ox, oy, c(rmp, idx))

    # Glossy liquid broth specular pinpoint
    pset(px, w, h, 11, 10, c("cream", 5))
    pset(px, w, h, 12, 11, c("cha", 7))

    # 5. Front of the squat wooden cradle (scooped crossbar, stout corner posts, arched feet)
    # Scooped horizontal cradle rail (x=5..26) cradling the attached round loaf belly
    for x in range(5, 27):
        if 11 <= x <= 20:
            y_rail_top = 22
        elif 8 <= x <= 23:
            y_rail_top = 21
        else:
            y_rail_top = 20

        y_rail_bot = 26 if 10 <= x <= 21 else 28

        # Contact shadow line on bread loaf just above scooped wooden rail
        if in_loaf(x, y_rail_top - 1):
            pset(px, w, h, x, y_rail_top - 1, c("floorwood", 0))

        for y in range(y_rail_top, y_rail_bot + 1):
            if y == y_rail_top or y == y_rail_bot or (y > 26 and x in (9, 22)):
                pset(px, w, h, x, y, c("darkwood", 0))
            elif y == y_rail_top + 1:
                pset(px, w, h, x, y, c("wood", 4 if x < 16 else 3))
            else:
                grain = (x + y * 2) % 5 == 0
                if x < 15:
                    s = 2 if (y >= y_rail_bot - 1 or grain) else 3
                else:
                    s = 1 if (y >= y_rail_bot - 1 or grain) else 2
                pset(px, w, h, x, y, c("wood", s))

    # Wooden dowel pins on the scooped front cradle rail
    pset(px, w, h, 7, 23, c("wood", 5))
    pset(px, w, h, 24, 23, c("wood", 4))

    # Squat front-left (x=2..5, y=17..29) and front-right (x=26..29, y=17..29) corner posts
    for is_right, px0 in [(False, 2), (True, 26)]:
        for y in range(17, 30):
            for dx in range(4):
                x = px0 + dx
                if dx in (0, 3) or y in (17, 29) or y == 19:
                    pset(px, w, h, x, y, c("darkwood", 0))
                elif y == 18:
                    # 3/4 post top plane
                    pset(px, w, h, x, y, c("wood", 5 if not is_right else 4))
                else:
                    if not is_right:
                        s = 4 if dx == 1 else 3
                    else:
                        s = 2 if dx == 1 else 1
                    if y in (23, 27):
                        s = max(1, s - 1)
                    pset(px, w, h, x, y, c("wood", s))

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-gamblers-cribbage-bench", (48, 32), draw_cribbage_bench()),
        ("fa-tankard-handled-pie-safe", (32, 32), draw_pie_safe()),
        ("fa-onion-soup-loaf-rack", (32, 32), draw_onion_soup_loaf_rack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()