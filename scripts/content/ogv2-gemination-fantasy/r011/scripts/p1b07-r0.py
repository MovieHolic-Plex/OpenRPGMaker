import sys
import os
import math
import random
import pathlib
from PIL import Image, ImageDraw

PALETTE_DICT = {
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
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_DICT.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}

def validate_and_save(img, out_path):
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x},{y}) in {out_path}")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r,g,b)} at ({x},{y}) not in palette in {out_path}")
    img.save(out_path, "PNG")

def draw_tooth_stool():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()

    def put(x, y, col):
        if 0 <= x < 16 and 0 <= y < 16:
            px[x, y] = col

    cr = PAL["cream"]
    yw = PAL["yellow"]
    wd = PAL["wood"]
    sl = PAL["soil"]
    ink = PAL["ink"]

    # Contact shadow under roots (y=13..15)
    for x in range(2, 14):
        put(x, 14, ink[0])
    for x in range(3, 13):
        put(x, 15, ink[0])
        put(x, 13, ink[1])

    # Back roots hints (slightly visible on outer flanks y=9..12)
    for y in range(9, 13):
        put(2, y, cr[0])
        put(13, y, cr[0])

    # Left front root (x=3..6, y=9..14)
    for y in range(9, 14):
        for x in range(3, 7):
            if y == 13 and (x == 3 or x == 6):
                continue
            if x == 3 or y == 13:
                put(x, y, cr[0])
            elif x == 4:
                put(x, y, cr[3] if y < 12 else cr[2])
            elif x == 5:
                put(x, y, cr[2] if y < 12 else cr[1])
            elif x == 6:
                put(x, y, wd[1])
    put(4, 13, cr[0])
    put(5, 13, cr[0])

    # Right front root (x=9..12, y=9..14)
    for y in range(9, 14):
        for x in range(9, 13):
            if y == 13 and (x == 9 or x == 12):
                continue
            if x == 12 or y == 13:
                put(x, y, cr[0])
            elif x == 9:
                put(x, y, wd[1])
            elif x == 10:
                put(x, y, cr[2] if y < 12 else cr[1])
            elif x == 11:
                put(x, y, cr[1])
    put(10, 13, cr[0])
    put(11, 13, cr[0])

    # Deep brown split between the two front roots (x=7..8, y=8..13)
    for y in range(8, 13):
        put(7, y, wd[0] if y >= 10 else wd[1])
        put(8, y, wd[0])
    put(6, 9, wd[2])
    put(9, 9, wd[1])
    put(7, 8, wd[2])
    put(8, 8, wd[1])

    # Molar crown body & front face (y=4..9, x=2..13)
    for y in range(4, 10):
        for x in range(2, 14):
            if y == 9 and (x == 2 or x == 13):
                continue
            if x == 2 or x == 13:
                put(x, y, cr[0])
            else:
                # 3/4 shading: top-left lit, right-bottom darker + yellowed enamel near roots
                if y == 9:
                    if x in (7, 8):
                        continue
                    put(x, y, yw[1] if x > 8 else yw[2])
                elif y == 8:
                    if x in (7, 8):
                        put(x, y, wd[2])
                    elif x < 6:
                        put(x, y, cr[3])
                    elif x < 10:
                        put(x, y, yw[3])
                    else:
                        put(x, y, cr[1])
                elif y in (6, 7):
                    if x <= 5:
                        put(x, y, cr[5] if y == 6 else cr[4])
                    elif x <= 9:
                        put(x, y, cr[4] if y == 6 else cr[3])
                    elif x <= 11:
                        put(x, y, cr[2])
                    else:
                        put(x, y, cr[1])

    # Top plane (y=1..5): 4 blunt cusps around an upper hollow
    # Back-left cusp (x=3..6, y=1..3)
    for x in range(3, 7):
        put(x, 1, cr[0])
    put(2, 2, cr[0])
    put(3, 2, cr[6])
    put(4, 2, cr[6])
    put(5, 2, cr[5])
    put(6, 2, cr[4])
    put(2, 3, cr[0])
    put(3, 3, cr[6])
    put(4, 3, cr[5])
    put(5, 3, cr[4])

    # Back-right cusp (x=9..12, y=1..3)
    for x in range(9, 13):
        put(x, 1, cr[0])
    put(9, 2, cr[4])
    put(10, 2, cr[5])
    put(11, 2, cr[4])
    put(12, 2, cr[3])
    put(13, 2, cr[0])
    put(10, 3, cr[4])
    put(11, 3, cr[4])
    put(12, 3, cr[2])
    put(13, 3, cr[0])

    # Saddle between back cusps (x=7..8, y=2)
    put(7, 2, cr[0])
    put(8, 2, cr[0])

    # Upper hollow / occlusal basin (x=5..10, y=3..4)
    put(6, 3, yw[2])
    put(7, 3, wd[2])
    put(8, 3, wd[2])
    put(9, 3, yw[1])
    put(5, 4, yw[3])
    put(6, 4, wd[3])
    put(7, 4, wd[1])
    put(8, 4, wd[1])
    put(9, 4, wd[2])
    put(10, 4, yw[2])

    # Front-left cusp (x=3..6, y=4..5)
    put(3, 4, cr[6])
    put(4, 4, cr[5])
    put(3, 5, cr[5])
    put(4, 5, cr[6])
    put(5, 5, cr[5])
    put(6, 5, cr[4])

    # Front-right cusp (x=9..12, y=4..5)
    put(11, 4, cr[4])
    put(12, 4, cr[2])
    put(9, 5, cr[3])
    put(10, 5, cr[4])
    put(11, 5, cr[3])
    put(12, 5, cr[2])

    # Front saddle between front cusps (x=7..8, y=5) and vertical groove hint
    put(7, 5, yw[3])
    put(8, 5, cr[2])
    put(7, 6, cr[3])
    put(8, 6, yw[2])
    put(7, 7, yw[2])
    put(8, 7, sl[2])

    return img

def draw_funeral_wreath():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    def put(x, y, col):
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = col

    wd = PAL["wood"]
    dw = PAL["darkwood"]
    kr = PAL["kuro"]
    ink = PAL["ink"]
    rt = PAL["rooftile"]
    pk = PAL["pink"]
    wh = PAL["white"]
    fol = PAL["foliage"]
    yw = PAL["yellow"]

    # Contact shadows under the three splayed easel legs
    for dx in range(-2, 3):
        put(6 + dx, 30, ink[0])
        put(25 + dx, 30, ink[0])
        put(16 + dx, 28, ink[0])
    for dx in range(-1, 2):
        put(6 + dx, 31, ink[0])
        put(25 + dx, 31, ink[0])
        put(15, 29, ink[1])
        put(16, 29, ink[1])

    # Back easel leg (x=15..17, y=18..28)
    for y in range(18, 29):
        put(14, y, dw[0])
        put(15, y, dw[2])
        put(16, y, dw[1])
        put(17, y, dw[0])

    # Top easel apex peeking above the wreath (x=14..17, y=0..3)
    for y in range(1, 4):
        put(14, y, wd[0])
        put(15, y, wd[5] if y == 1 else wd[4])
        put(16, y, wd[3])
        put(17, y, wd[0])
    put(15, 0, wd[0])
    put(16, 0, wd[0])

    # Splayed front easel legs (below wreath from y=19..30, plus visible behind open center y=10..15)
    for y in range(8, 31):
        # Left leg trajectory
        lx = int(round(14 - (y - 4) * 0.33))
        put(lx - 1, y, wd[0])
        put(lx, y, wd[5] if y < 24 else wd[4])
        put(lx + 1, y, wd[3])
        put(lx + 2, y, wd[0])
        # Right leg trajectory
        rx = int(round(17 + (y - 4) * 0.33))
        put(rx - 2, y, wd[0])
        put(rx - 1, y, wd[4])
        put(rx, y, wd[2])
        put(rx + 1, y, wd[0])

    # Horizontal wooden easel crossbar shelf at y=22..24
    for x in range(4, 28):
        put(x, 21, wd[0])
        put(x, 22, wd[5] if x < 18 else wd[4])
        put(x, 23, wd[3] if x < 18 else wd[2])
        put(x, 24, wd[0])

    # Thick oval wreath of black thorns (center ~ (15.5, 13.0))
    # Outer radius rx=11.5, ry=9.8; inner hole rx=4.3, ry=3.6
    cx, cy = 15.5, 13.2
    for y in range(2, 25):
        for x in range(2, 30):
            dx = (x - cx) / 11.2
            dy = (y - cy) / 9.5
            d_out = math.sqrt(dx * dx + dy * dy)

            idx = (x - cx) / 4.2
            idy = (y - (cy + 0.3)) / 3.5
            d_in = math.sqrt(idx * idx + idy * idy)

            if d_out <= 1.0 and d_in >= 1.0:
                # Border check
                if d_out > 0.88 or d_in < 1.22:
                    put(x, y, kr[0])
                else:
                    # 3/4 top-left lighting + gnarled intertwined thorn vine texture
                    angle = math.atan2(y - cy, x - cx)
                    vine_wave = math.sin(angle * 7 + (d_out * 6))
                    light = -(x - cx) * 0.08 - (y - cy) * 0.11
                    if light + vine_wave * 0.25 > 0.45:
                        put(x, y, kr[4])
                    elif light + vine_wave * 0.2 > 0.1:
                        put(x, y, kr[3])
                    elif light + vine_wave * 0.15 > -0.25:
                        put(x, y, kr[2])
                    else:
                        put(x, y, kr[1])

    # Sharp black thorns jutting out around the outer perimeter and inner hole
    outer_thorns = [
        (15, 2, 0, -1), (19, 3, 1, -1), (23, 5, 1, -1), (26, 8, 1, 0),
        (27, 12, 1, 0), (27, 16, 1, 1), (25, 19, 1, 1), (21, 22, 1, 1),
        (10, 22, -1, 1), (6, 19, -1, 1), (4, 15, -1, 0), (4, 11, -1, 0),
        (12, 3, -1, -1),
        # Inner ring thorns pointing inward
        (15, 10, 0, 1), (19, 12, -1, 0), (19, 15, -1, -1),
        (12, 13, 1, 0), (13, 16, 1, -1)
    ]
    for tx, ty, vx, vy in outer_thorns:
        put(tx, ty, kr[3] if vy <= 0 and vx <= 0 else kr[2])
        put(tx + vx, ty + vy, kr[0])
        if abs(vx) + abs(vy) == 2:
            put(tx + vx, ty, kr[1])

    # Extra gnarled vine highlights across the top and right arcs of the thorn wreath
    vine_highlights = [
        (14, 5), (15, 5), (16, 5), (18, 6), (19, 6), (21, 7), (22, 8),
        (23, 10), (24, 11), (23, 14), (22, 16), (20, 18), (18, 19),
        (7, 14), (7, 15), (8, 17), (10, 19)
    ]
    for vx, vy in vine_highlights:
        put(vx, vy, kr[4] if vy < 12 else kr[3])

    # Two broad purple ribbon tails below the open center (draped over lower wreath & crossbar)
    # Central knot/bow base below the inner hole at x=13..18, y=16..19
    for y in range(16, 20):
        for x in range(13, 19):
            if x in (13, 18) or y in (16, 19):
                put(x, y, ink[0])
            else:
                put(x, y, pk[2] if (x + y) % 2 == 0 else rt[1])
    put(14, 17, pk[3])
    put(15, 17, pk[3])

    # Left broad purple ribbon tail (swaying left-down from x=11..15 at y=18 to x=7..12 at y=28)
    for y in range(18, 29):
        shift = (y - 18) // 2
        x0 = 11 - shift
        x1 = x0 + 4  # 5 pixels broad
        if y == 28:
            # Notched swallowtail ribbon end
            put(x0, y, ink[0])
            put(x0 + 1, y, rt[1])
            put(x0 + 3, y, rt[1])
            put(x0 + 4, y, ink[0])
            continue
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or (y == 27 and x == x0 + 2):
                put(x, y, ink[0])
            elif x == x0 + 1:
                put(x, y, pk[3] if y < 24 else pk[2])
            elif x == x0 + 2:
                put(x, y, pk[2] if y < 25 else rt[1])
            else:
                put(x, y, rt[1] if y < 24 else ink[2])

    # Right broad purple ribbon tail (swaying right-down from x=16..20 at y=18 to x=20..25 at y=28)
    for y in range(18, 29):
        shift = (y - 18) // 2
        x0 = 16 + shift
        x1 = x0 + 4  # 5 pixels broad
        if y == 28:
            put(x0, y, ink[0])
            put(x0 + 1, y, rt[1])
            put(x0 + 3, y, ink[2])
            put(x0 + 4, y, ink[0])
            continue
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or (y == 27 and x == x0 + 2):
                put(x, y, ink[0])
            elif x == x0 + 1:
                put(x, y, pk[2])
            elif x == x0 + 2:
                put(x, y, rt[1])
            else:
                put(x, y, ink[2] if y < 24 else ink[1])

    # Pale lilies clustered on the upper left (x=4..13, y=3..13)
    # Small dark green leaves peeking behind the lily cluster
    leaf_coords = [
        (4, 6), (5, 5), (6, 4), (11, 3), (12, 4), (4, 11), (5, 12), (11, 11)
    ]
    for lx, ly in leaf_coords:
        put(lx, ly, fol[2])
        put(lx - 1, ly, fol[0])

    def draw_lily(cx_l, cy_l, r_size):
        for dy in range(-r_size, r_size + 1):
            for dx in range(-r_size, r_size + 1):
                dist = abs(dx) + abs(dy)
                # Star-like 5/6 petal lily silhouette
                is_petal = (dist <= r_size) or (abs(dx) == r_size and dy == 0) or (abs(dy) == r_size and dx == 0) or (abs(dx) == r_size - 1 and abs(dy) == r_size - 1)
                if not is_petal:
                    continue
                px_x, px_y = cx_l + dx, cy_l + dy
                if dist >= r_size and not (abs(dx) <= 1 and abs(dy) <= 1):
                    put(px_x, px_y, wh[0])
                elif dx == 0 and dy == 0:
                    put(px_x, px_y, yw[4])  # Golden stamen center
                elif dx + dy < 0:
                    put(px_x, px_y, wh[6])  # Bright top-left petal highlight
                elif dx + dy == 0:
                    put(px_x, px_y, wh[5])
                else:
                    put(px_x, px_y, wh[3])

    # Three clustered pale lilies on the upper-left arc
    draw_lily(10, 6, 3)
    draw_lily(6, 10, 3)
    draw_lily(7, 6, 3)
    # Re-accent lily centers and crisp petal dividers so each flower reads clearly
    for lx, ly in [(7, 6), (10, 6), (6, 10)]:
        put(lx, ly, yw[4])
        put(lx + 1, ly, yw[2])
        put(lx - 1, ly - 1, wh[6])
        put(lx, ly - 1, wh[6])
        put(lx - 1, ly, wh[5])

    return img

def draw_rat_king_effigy():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    def put(x, y, col):
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = col

    kr = PAL["kuro"]
    ink = PAL["ink"]
    st = PAL["straw"]
    yw = PAL["yellow"]
    wd = PAL["wood"]
    rd = PAL["red"]
    br = PAL["brick"]

    # Soft contact shadow under pitch-black base (y=28..30)
    for y in range(27, 31):
        for x in range(3, 29):
            dx = (x - 15.5) / 13.0
            dy = (y - 27.5) / 3.2
            if dx * dx + dy * dy <= 1.0:
                put(x, y, ink[0])

    # Pitch-black base in 3/4 view:
    # Front cylinder wall (y=23..29) + visible top elliptical platform (y=20..25)
    for y in range(20, 30):
        for x in range(3, 29):
            # Top ellipse centered at (15.5, 23.0), rx=12.0, ry=3.2
            tdx = (x - 15.5) / 12.0
            tdy = (y - 23.0) / 3.2
            in_top = (tdx * tdx + tdy * tdy) <= 1.0

            # Bottom ellipse centered at (15.5, 26.5), rx=12.0, ry=3.2
            bdx = (x - 15.5) / 12.0
            bdy = (y - 26.5) / 3.2
            in_bot = (bdx * bdx + bdy * bdy) <= 1.0
            in_wall = (abs(x - 15.5) <= 12.0) and (23.0 <= y <= 26.5)

            if in_top or (in_bot and y >= 23) or in_wall:
                # Outer border check
                if abs(x - 15.5) >= 11.1 or (y >= 26 and bdx * bdx + bdy * bdy > 0.84) or (y <= 22 and tdx * tdx + tdy * tdy > 0.84):
                    put(x, y, kr[0])
                elif in_top:
                    # Top plane of pitch-black base (clearly visible 3/4 oval platform)
                    if tdx * tdx + tdy * tdy > 0.72 and y >= 24:
                        put(x, y, kr[3])  # Front rim highlight separating top plane from front face
                    elif x < 14 and y < 23:
                        put(x, y, kr[2])
                    else:
                        put(x, y, kr[1])
                else:
                    # Front vertical face of the pitch-black pedestal
                    if x < 10:
                        put(x, y, kr[1])
                    elif x < 16:
                        put(x, y, kr[2] if y == 25 else kr[1])
                    else:
                        put(x, y, kr[0])

    # Helper to draw a textured straw body ellipse
    def draw_straw_ellipse(cx_e, cy_e, rx_e, ry_e, bias_light=0):
        for y in range(int(cy_e - ry_e - 1), int(cy_e + ry_e + 2)):
            for x in range(int(cx_e - rx_e - 1), int(cx_e + rx_e + 2)):
                dx = (x - cx_e) / rx_e
                dy = (y - cy_e) / ry_e
                d = dx * dx + dy * dy
                if d <= 1.0:
                    if d > 0.78:
                        put(x, y, st[0])
                    else:
                        # Woven straw texture + 3/4 top-left shading
                        l_val = -dx * 0.55 - dy * 0.55 + bias_light * 0.18
                        weave = ((x * 3 + y * 5) % 4 == 0)
                        if l_val > 0.35:
                            put(x, y, st[5] if weave else st[4])
                        elif l_val > -0.05:
                            put(x, y, st[4] if weave else st[3])
                        elif l_val > -0.45:
                            put(x, y, st[3] if weave else st[2])
                        else:
                            put(x, y, st[1])

    # Three round-eared straw rats sitting back-to-back on the pitch-black base:
    # 1) Left rat (facing left-outward, sitting on left side of base x=5..13, y=12..24)
    draw_straw_ellipse(9.5, 19.0, 4.5, 5.2, bias_light=1)
    draw_straw_ellipse(8.5, 14.0, 3.4, 3.0, bias_light=1)
    # Left rat's outward straw snout pointing left (x=4..6, y=13..15)
    put(4, 14, st[0])
    put(5, 13, st[0])
    put(5, 14, st[4])
    put(5, 15, st[0])
    put(6, 14, st[4])

    # 2) Right rat (facing right-outward, sitting on right side of base x=18..26, y=12..24)
    draw_straw_ellipse(21.5, 19.0, 4.5, 5.2, bias_light=-1)
    draw_straw_ellipse(22.5, 14.0, 3.4, 3.0, bias_light=-1)
    # Right rat's outward straw snout pointing right (x=25..27, y=13..15)
    put(27, 14, st[0])
    put(26, 13, st[0])
    put(26, 14, st[2])
    put(26, 15, st[0])
    put(25, 14, st[3])

    # 3) Center front rat (sitting slightly forward, facing straight toward the viewer)
    draw_straw_ellipse(15.5, 20.0, 5.2, 5.4, bias_light=0)
    draw_straw_ellipse(15.5, 14.5, 4.2, 3.5, bias_light=1)

    # Distinct round straw ears for all three rats
    def draw_round_ear(ex, ey, is_lit=True):
        for dy in range(-2, 2):
            for dx in range(-2, 2):
                if dx * dx + dy * dy <= 3:
                    if dx * dx + dy * dy >= 2:
                        put(ex + dx, ey + dy, st[0])
                    elif dx == 0 and dy == 0:
                        put(ex + dx, ey + dy, wd[3])  # Hollow inner ear shadow
                    else:
                        put(ex + dx, ey + dy, st[5] if is_lit else st[3])

    # Left rat round ears
    draw_round_ear(7, 11, True)
    draw_round_ear(10, 10, True)
    # Right rat round ears
    draw_round_ear(21, 10, False)
    draw_round_ear(24, 11, False)
    # Front-center rat prominent round ears
    draw_round_ear(12, 11, True)
    draw_round_ear(19, 11, False)

    # Dark eyes/stitching on the rats' heads
    put(7, 13, kr[0])
    put(24, 13, kr[0])
    put(13, 14, kr[0])
    put(18, 14, kr[0])

    # Straw paws / Binding twine around the base of the three rats
    for x in range(8, 24):
        if x in (9, 10, 14, 15, 17, 18, 21, 22):
            put(x, 24, st[4] if x < 16 else st[2])
            put(x, 25, st[0])

    # Thick tails rising from behind the three rats and knotted tightly above them (y=1..11)
    # Three thick tail stems rising from (9, 10), (15.5, 10), (22, 10) up into the big central knot at (15.5, 5.5)
    tail_paths = [
        [(9, 9), (10, 8), (11, 7), (12, 6), (13, 5)],
        [(15, 10), (15, 9), (15, 8), (15, 7), (15, 6)],
        [(22, 9), (21, 8), (20, 7), (19, 6), (18, 5)]
    ]
    for idx, path in enumerate(tail_paths):
        for px_t, py_t in path:
            put(px_t - 1, py_t, st[0])
            put(px_t, py_t, st[4] if idx == 0 else st[3])
            put(px_t + 1, py_t, st[3] if idx < 2 else st[2])
            put(px_t + 2, py_t, st[0])

    # Large chunky figure-eight knot of thick straw tails above the heads (x=10..21, y=2..8)
    for y in range(2, 9):
        for x in range(10, 22):
            dx = (x - 15.5) / 5.5
            dy = (y - 5.2) / 3.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.72:
                    put(x, y, st[0])
                else:
                    # Interlocking over-under coils inside the knot
                    coil = ((x + y) % 3)
                    if coil == 0 and x > 12 and x < 19:
                        put(x, y, st[1])  # crease between thick knotted tails
                    elif x - 15.5 + (y - 5.2) < -1.0:
                        put(x, y, st[5])
                    elif x - 15.5 + (y - 5.2) < 1.5:
                        put(x, y, st[4] if coil == 1 else st[3])
                    else:
                        put(x, y, st[2])

    # Three tail tips flaring out of the top of the knot
    tail_tips = [
        [(12, 2), (11, 1), (10, 1)],
        [(15, 2), (16, 1)],
        [(19, 2), (20, 1), (21, 1)]
    ]
    for tip in tail_tips:
        for tx, ty in tip:
            put(tx, ty, st[4] if tx <= 16 else st[2])
            for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                if px[tx + ox, ty + oy][3] == 0:
                    put(tx + ox, ty + oy, st[0])

    # Blunt red snout projecting toward the viewer from the front-center rat (x=12..19, y=14..19)
    # Drawn with a top plane (y=14..15) and blunt boxy/cylindrical front face (y=16..18) for 3/4 depth
    for y in range(14, 20):
        for x in range(12, 20):
            if (y in (14, 19)) and (x in (12, 19)):
                continue
            if x in (12, 19) or y in (14, 19):
                put(x, y, rd[0])
            elif y == 15:
                # Top bridge of projecting blunt red snout
                put(x, y, rd[5] if x <= 16 else rd[4])
            elif y == 16:
                # Upper rim of blunt front snout face
                put(x, y, rd[4] if x <= 16 else rd[3])
            elif y == 17:
                # Blunt front face with two dark nostrils at x=14 and x=17
                if x in (14, 17):
                    put(x, y, rd[0])
                else:
                    put(x, y, rd[3] if x <= 16 else rd[2])
            elif y == 18:
                # Underside of projecting snout
                put(x, y, rd[2] if x <= 15 else rd[1])

    # Contact shadow directly beneath the projecting red snout onto the straw chest (y=20, x=13..18)
    for x in range(13, 19):
        put(x, 20, st[1] if x < 15 else st[0])

    return img

def main():
    if len(sys.argv) < 2:
        out_dir = pathlib.Path(".")
    else:
        out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    random.seed(42)

    sprites = {
        "fa-funeral-wreath": draw_funeral_wreath(),
        "fa-tooth-stool": draw_tooth_stool(),
        "fa-rat-king-effigy": draw_rat_king_effigy(),
    }

    for sprite_id, img in sprites.items():
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        validate_and_save(img, out_path)

if __name__ == "__main__":
    main()