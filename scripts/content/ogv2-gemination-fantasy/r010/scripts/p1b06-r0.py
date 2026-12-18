import os
import sys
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

def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGBS = set()
for colors in PAL.values():
    for c in colors:
        VALID_RGBS.add(c[:3])

def put(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)

def verify_and_save(img, path):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Invalid RGB {(r, g, b)} at ({x}, {y})")
    img.save(path, "PNG")


def draw_rat_chewed_hamper():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    w_col = PAL["straw"]
    c_col = PAL["cha"]
    d_col = PAL["darkwood"]
    l_col = PAL["white"]
    s_col = PAL["navy"]
    k_col = PAL["kuro"]
    p_col = PAL["pavement"]

    # 1. Soft opaque contact shadow at the floor base (y=26..30)
    d.ellipse([2, 26, 29, 30], fill=p_col[0])
    d.ellipse([4, 27, 27, 29], fill=k_col[0])
    # Scattered reed crumbs on floor near bite hole
    put(img, 10, 30, w_col[1])
    put(img, 13, 31, w_col[2])
    put(img, 17, 30, c_col[2])
    put(img, 20, 31, w_col[1])
    put(img, 7, 29, c_col[1])

    # 2. Wicker hamper body (y=10..28, slumping wider on right/bottom)
    for y in range(11, 29):
        if y < 14:
            x0, x1 = 4, 27
        elif y < 20:
            x0, x1 = 3, 28
        elif y < 26:
            x0, x1 = 3, 29
        else:
            x0, x1 = 5, 27

        for x in range(x0, x1 + 1):
            # Outline
            if x == x0 or x == x1 or y == 28:
                put(img, x, y, c_col[0])
                continue

            # Horizontal braided rim bands at y=12..14 and y=20..21
            if y in (12, 13):
                nx = (x - x0) / float(x1 - x0)
                if nx < 0.25:
                    col = w_col[4] if (x % 2 == 0) else w_col[3]
                elif nx < 0.7:
                    col = w_col[3] if (x % 2 == 0) else w_col[2]
                else:
                    col = c_col[3] if (x % 2 == 0) else c_col[2]
                put(img, x, y, col)
                continue

            # Wicker basket checkerboard weave with top-left light shading
            nx = (x - x0) / float(x1 - x0)
            ny = (y - 11) / 17.0
            light = (1.0 - nx) * 0.65 + (1.0 - ny) * 0.35

            is_v_rib = (x % 3 == 0)
            is_h_weave = ((y + (x // 3)) % 2 == 0)

            if is_v_rib:
                if light > 0.62:
                    col = w_col[4]
                elif light > 0.38:
                    col = w_col[3]
                else:
                    col = c_col[3]
            elif is_h_weave:
                if light > 0.65:
                    col = w_col[5]
                elif light > 0.42:
                    col = w_col[3]
                elif light > 0.25:
                    col = w_col[2]
                else:
                    col = c_col[2]
            else:
                if light > 0.55:
                    col = c_col[4]
                elif light > 0.32:
                    col = c_col[2]
                else:
                    col = c_col[1]

            put(img, x, y, col)

    # Slumping wicker crease on right side
    put(img, 28, 17, c_col[0])
    put(img, 29, 18, c_col[0])
    put(img, 26, 18, c_col[1])
    put(img, 25, 19, c_col[1])

    # 3. Large dark rat-chewed bite hole near front base (x=9..21, y=21..28)
    hole_pixels = [
        (13, 21), (14, 21), (15, 21), (16, 21),
        (11, 22), (12, 22), (13, 22), (14, 22), (15, 22), (16, 22), (17, 22), (18, 22),
        (10, 23), (11, 23), (12, 23), (13, 23), (14, 23), (15, 23), (16, 23), (17, 23), (18, 23), (19, 23),
        (9, 24), (10, 24), (11, 24), (12, 24), (13, 24), (14, 24), (15, 24), (16, 24), (17, 24), (18, 24), (19, 24), (20, 24),
        (9, 25), (10, 25), (11, 25), (12, 25), (13, 25), (14, 25), (15, 25), (16, 25), (17, 25), (18, 25), (19, 25), (20, 25),
        (9, 26), (10, 26), (11, 26), (12, 26), (13, 26), (14, 26), (15, 26), (16, 26), (17, 26), (18, 26), (19, 26), (20, 26),
        (10, 27), (11, 27), (12, 27), (13, 27), (14, 27), (15, 27), (16, 27), (17, 27), (18, 27), (19, 27),
        (11, 28), (12, 28), (13, 28), (14, 28), (15, 28), (16, 28), (17, 28), (18, 28)
    ]
    hole_set = set(hole_pixels)
    for (hx, hy) in hole_pixels:
        # Deep shadow inside cavity, slightly lighter inner floor edge
        if hy >= 27:
            put(img, hx, hy, d_col[1])
        elif hy == 26 and 12 <= hx <= 17:
            put(img, hx, hy, d_col[1])
        else:
            put(img, hx, hy, d_col[0])

    # Dark rim around the chewed hole
    for (hx, hy) in hole_pixels:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = hx + dx, hy + dy
            if (nx, ny) not in hole_set and 12 <= ny <= 28:
                put(img, nx, ny, c_col[0])

    # Broken jagged reeds jutting into the dark bite hole
    broken_reeds = [
        # Top teeth of broken wicker
        (12, 21, w_col[3]), (12, 22, w_col[4]),
        (15, 21, w_col[4]), (15, 22, w_col[5]), (15, 23, w_col[3]),
        (18, 22, w_col[2]), (18, 23, w_col[3]),
        # Left broken horizontal splinters
        (9, 23, w_col[4]), (10, 23, w_col[5]), (11, 23, w_col[3]),
        (9, 25, w_col[3]), (10, 25, w_col[4]),
        # Right broken horizontal splinters
        (20, 24, w_col[3]), (19, 24, w_col[4]),
        (20, 26, c_col[4]), (19, 26, w_col[3]), (18, 26, w_col[4]),
        # Bottom snapped stubs
        (11, 27, w_col[2]), (14, 28, w_col[3]), (14, 27, w_col[4]), (17, 28, c_col[4])
    ]
    for rx, ry, rcol in broken_reeds:
        put(img, rx, ry, rcol)

    # 4. Mound of striped prison linen piling on top & draping over front-left (y=2..16)
    # Main mound shape
    linen_mask = set()
    for y in range(2, 17):
        for x in range(3, 29):
            # Dome calculation + drooping sleeve on left (x=5..11, y=12..16)
            dx = (x - 15.5) / 12.0
            dy = (y - 9.5) / 6.8
            in_mound = (dx * dx + dy * dy <= 1.0) and (y <= 13)
            # Extra lumpy folds on top
            if y in (3, 4) and 9 <= x <= 21:
                in_mound = True
            if y == 2 and 12 <= x <= 18:
                in_mound = True
            # Draping fabric spill on front-left over the rim
            if 5 <= x <= 12 and 11 <= y <= 15:
                if (x - 8.5) ** 2 / 14.0 + (y - 12.0) ** 2 / 12.0 <= 1.0:
                    in_mound = True
            # Second fabric fold on right-center
            if 16 <= x <= 24 and 11 <= y <= 14:
                if (x - 20.0) ** 2 / 18.0 + (y - 11.5) ** 2 / 8.0 <= 1.0:
                    in_mound = True

            if in_mound:
                linen_mask.add((x, y))

    for (lx, ly) in sorted(linen_mask):
        # Check if perimeter of linen mound
        neighbors = [(lx - 1, ly), (lx + 1, ly), (lx, ly - 1), (lx, ly + 1)]
        is_edge = any(n not in linen_mask for n in neighbors)

        # Prison stripe pattern: curved bands across the folded linen mound
        fold_offset = 1 if ly > 8 else 0
        if lx < 12 and ly > 11:
            # Hanging sleeve has horizontal/diagonal stripes
            is_stripe = ((ly + (lx // 3)) % 3 == 0)
        else:
            is_stripe = (((lx + fold_offset + (ly // 3)) % 4) in (0, 1))

        if is_edge:
            # Outline each material with darkest shade of its own ramp
            if ly >= 12:
                # Casts dark outline onto hamper rim below
                put(img, lx, ly, s_col[0] if is_stripe else l_col[0])
            else:
                put(img, lx, ly, s_col[0] if is_stripe else l_col[0])
            continue

        # Shading from top-left light source + cloth fold valleys
        light = (1.0 - (lx - 4) / 24.0) * 0.55 + (1.0 - (ly - 2) / 14.0) * 0.45
        # Add a cloth crease valley diagonally
        if abs((lx - 13) - (ly - 5)) <= 1:
            light -= 0.22
        if abs((lx - 20) + (ly - 7)) <= 1:
            light -= 0.18

        if is_stripe:
            if light > 0.68:
                col = s_col[4]
            elif light > 0.48:
                col = s_col[3]
            elif light > 0.28:
                col = s_col[2]
            else:
                col = s_col[1]
        else:
            if light > 0.72:
                col = l_col[6]
            elif light > 0.52:
                col = l_col[5]
            elif light > 0.34:
                col = l_col[3]
            elif light > 0.20:
                col = l_col[2]
            else:
                col = l_col[1]

        put(img, lx, ly, col)

    # Shadow directly beneath overhanging linen folds onto the wicker hamper
    for (lx, ly) in linen_mask:
        if (lx, ly + 1) not in linen_mask and ly >= 11:
            put(img, lx, ly + 1, c_col[0])

    return img


def draw_single_caltrop(img, cx, cy, variant=0):
    st = PAL["steel"]
    ku = PAL["kuro"]
    ru = PAL["floorwood"]
    br = PAL["brick"]
    pv = PAL["pavement"]

    # 1. Soft floor contact shadow beneath the 3 grounded spikes & hub
    shadow_pts = [
        (cx - 5, cy + 2), (cx - 4, cy + 2), (cx - 3, cy + 2), (cx - 2, cy + 2),
        (cx - 1, cy + 2), (cx, cy + 2), (cx + 1, cy + 2), (cx + 2, cy + 2),
        (cx + 3, cy + 2), (cx + 4, cy + 2), (cx + 5, cy + 2),
        (cx - 4, cy + 3), (cx - 3, cy + 3), (cx - 2, cy + 3), (cx - 1, cy + 3),
        (cx, cy + 3), (cx + 1, cy + 3), (cx + 2, cy + 3), (cx + 3, cy + 3),
        (cx - 2, cy + 1), (cx - 1, cy + 1), (cx, cy + 1), (cx + 1, cy + 1), (cx + 2, cy + 1)
    ]
    for sx, sy in shadow_pts:
        put(img, sx, sy, pv[0])

    # 2. Back-left or back-right braced black point (receding into 3/4 depth)
    if variant == 0:
        back_pts = [
            (cx - 3, cy - 3, ku[0]), (cx - 2, cy - 3, ku[1]),
            (cx - 2, cy - 2, ku[2]), (cx - 1, cy - 2, ku[1]),
            (cx - 3, cy - 2, ku[0])
        ]
    elif variant == 1:
        back_pts = [
            (cx + 3, cy - 3, ku[0]), (cx + 2, cy - 3, ku[1]),
            (cx + 2, cy - 2, ku[2]), (cx + 1, cy - 2, ku[1]),
            (cx + 3, cy - 2, ku[0])
        ]
    else:
        back_pts = [
            (cx - 2, cy - 3, ku[0]), (cx - 1, cy - 3, ku[2]),
            (cx - 1, cy - 2, ku[1]), (cx, cy - 2, ku[0])
        ]
    for px, py, col in back_pts:
        put(img, px, py, col)

    # 3. Left braced black point (spreading down-left onto the ground)
    left_spike = [
        (cx - 5, cy + 2, ku[0]),
        (cx - 5, cy + 1, ku[0]), (cx - 4, cy + 2, ku[0]),
        (cx - 4, cy + 1, ku[2]), (cx - 4, cy, ku[0]),
        (cx - 3, cy + 1, ku[1]), (cx - 3, cy, ku[3]), (cx - 3, cy - 1, ku[0]),
        (cx - 2, cy + 1, ku[0]), (cx - 2, cy, ku[2]), (cx - 2, cy - 1, ku[3]),
    ]
    for px, py, col in left_spike:
        put(img, px, py, col)

    # 4. Right braced black point (spreading down-right onto the ground)
    right_spike = [
        (cx + 5, cy + 2, ku[0]),
        (cx + 5, cy + 1, ku[0]), (cx + 4, cy + 2, ku[0]),
        (cx + 4, cy + 1, ku[1]), (cx + 4, cy, ku[0]),
        (cx + 3, cy + 1, ku[0]), (cx + 3, cy, ku[2]), (cx + 3, cy - 1, ku[0]),
        (cx + 2, cy + 1, ku[0]), (cx + 2, cy, ku[1]), (cx + 2, cy - 1, ku[2]),
    ]
    for px, py, col in right_spike:
        put(img, px, py, col)

    # 5. Central forged iron hub
    hub = [
        (cx - 1, cy + 1, ku[0]), (cx, cy + 1, ku[0]), (cx + 1, cy + 1, ku[0]),
        (cx - 1, cy, ku[2]), (cx, cy, ku[1]), (cx + 1, cy, ku[1]),
        (cx - 1, cy - 1, st[3]), (cx, cy - 1, ru[2]), (cx + 1, cy - 1, ku[1]),
    ]
    for px, py, col in hub:
        put(img, px, py, col)

    # 6. Thick rusty point jutting steeply upward (y from cy-1 up to cy-6)
    up_spike = [
        # Base of upward thick spike merging into hub
        (cx - 2, cy - 2, ru[0]),
        (cx - 1, cy - 2, ru[3]),
        (cx, cy - 2, ru[2]),
        (cx + 1, cy - 2, ru[1]),
        (cx + 2, cy - 2, ku[0]),

        # Mid-lower shaft
        (cx - 2, cy - 3, ru[0]),
        (cx - 1, cy - 3, ru[4]),
        (cx, cy - 3, ru[2]),
        (cx + 1, cy - 3, br[1]),

        # Mid-upper shaft
        (cx - 1, cy - 4, ru[0]),
        (cx, cy - 4, ru[4]),
        (cx + 1, cy - 4, ru[2]),
        (cx + 2, cy - 4, ru[0]),

        # Sharp rusty tip
        (cx - 1, cy - 5, ru[0]),
        (cx, cy - 5, ru[5]),
        (cx + 1, cy - 5, ru[0]),
        (cx, cy - 6, ru[0]),
    ]
    for px, py, col in up_spike:
        put(img, px, py, col)


def draw_caltrop_cluster():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Draw back-to-front so overlapping depth reads clearly in 3/4 view
    # 1. Upper-middle caltrop (further back on the floor)
    draw_single_caltrop(img, cx=16, cy=8, variant=1)
    # 2. Lower-left caltrop (foreground left)
    draw_single_caltrop(img, cx=7, cy=11, variant=0)
    # 3. Lower-right caltrop (foreground right)
    draw_single_caltrop(img, cx=25, cy=12, variant=2)

    return img


def draw_slime_cast():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    fo = PAL["foliage"]
    gr = PAL["green"]
    mo = PAL["moss"]
    ink = PAL["ink"]
    pv = PAL["pavement"]

    # 1. Soft contact shadow under the two puddled lobes (y=12..15)
    for y in range(4, 16):
        for x in range(1, 31):
            d_left = ((x - 9.5) / 8.5) ** 2 + ((y - 9.8) / 5.2) ** 2
            d_right = ((x - 22.0) / 8.5) ** 2 + ((y - 9.8) / 5.2) ** 2
            if d_left <= 1.08 or d_right <= 1.08:
                if y >= 11:
                    put(img, x, y, pv[0])

    # 2. Two puddled lime-green lobes (left lobe center ~ (9,9), right lobe ~ (22,9))
    lobe_mask = set()
    for y in range(2, 15):
        for x in range(1, 31):
            # Wavy organic puddle boundary
            wave = 0.08 * math.sin(x * 0.9 + y * 0.5)
            d_left = ((x - 9.2) / 8.2) ** 2 + ((y - 8.8) / 5.3) ** 2 + wave
            d_right = ((x - 22.2) / 8.2) ** 2 + ((y - 8.8) / 5.3) ** 2 - wave
            # Bridge between lobes
            d_bridge = ((x - 15.5) / 5.5) ** 2 + ((y - 8.2) / 4.2) ** 2
            if d_left <= 1.0 or d_right <= 1.0 or d_bridge <= 1.0:
                lobe_mask.add((x, y))

    # Front split notch cutting slightly up into the bottom center between lobes
    for (x, y) in list(lobe_mask):
        if y == 14 and 14 <= x <= 17:
            lobe_mask.remove((x, y))

    # Render base slime skin across the two puddled lobes
    for (x, y) in sorted(lobe_mask):
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        is_outline = any(n not in lobe_mask for n in neighbors)
        if is_outline:
            # Darkest foliage ramp shade for outline
            put(img, x, y, fo[0])
            continue

        # 3/4 top-down shading: top plane (y=3..7) catches top-left light,
        # front puddled edge (y=11..13) has thickness and darker bottom shading
        nx = x / 31.0
        ny = (y - 2) / 12.0

        # Lobe dome highlights on top-left of each lobe
        dist_l_hi = math.hypot((x - 7.0) / 4.5, (y - 5.5) / 2.5)
        dist_r_hi = math.hypot((x - 20.0) / 4.5, (y - 5.5) / 2.5)

        if dist_l_hi < 0.85 or dist_r_hi < 0.75:
            col = fo[6]
        elif dist_l_hi < 1.35 or dist_r_hi < 1.25:
            col = fo[5]
        elif y <= 6:
            col = fo[4] if x < 24 else fo[3]
        elif y <= 10:
            # Wrinkled skin ripples on the collapsed lobes
            if (x + y) % 5 == 0 and x not in (14, 15, 16, 17):
                col = fo[5]
            elif (x - y) % 4 == 0:
                col = fo[3]
            else:
                col = fo[4]
        elif y == 11:
            # Specular ridge just above the puddled front rim
            col = fo[5] if (x % 3 != 0 and x < 25) else fo[3]
        elif y == 12:
            col = fo[2]
        else:
            col = fo[1]

        put(img, x, y, col)

    # 3. Dark hollow visible through the front split + raised torn rim framing it
    # Hollow cavity centered around x=11..20, y=6..12
    hollow_pixels = set()
    for y in range(6, 13):
        for x in range(10, 22):
            # Wider tear in middle, tapering left/right and pitching open at front split
            dx = (x - 15.5) / 5.5
            dy = (y - 9.0) / 3.0
            if dx * dx + dy * dy <= 0.88:
                hollow_pixels.add((x, y))
            # Front split extension down toward bottom center (x=14..17, y=11..12)
            if 14 <= x <= 17 and 10 <= y <= 12:
                hollow_pixels.add((x, y))

    # Draw dark interior hollow
    for (hx, hy) in hollow_pixels:
        if hy <= 8:
            # Deepest dark shadow under the overhanging top torn flap
            put(img, hx, hy, ink[0])
        elif hy == 9:
            put(img, hx, hy, fo[0] if (hx % 2 == 0) else ink[0])
        elif hy == 10:
            put(img, hx, hy, fo[0])
        else:
            # Inner wet floor of the empty slime cast glimpsed inside
            put(img, hx, hy, fo[1] if 13 <= hx <= 18 else fo[0])

    # 4. Raised torn rim surrounding the split opening
    # Upper arched lip catches strong top-left light; lower split lips show thickness
    for (hx, hy) in hollow_pixels:
        # Upper torn rim (1-2 pixels above hollow)
        if (hx, hy - 1) not in hollow_pixels:
            put(img, hx, hy - 1, fo[6] if hx < 18 else fo[5])
            if (hx, hy - 2) in lobe_mask:
                # Jagged torn teeth along top rim
                if hx % 2 == 0:
                    put(img, hx, hy - 2, fo[6])
                else:
                    put(img, hx, hy - 2, fo[3])

        # Lower/front split rim
        if (hx, hy + 1) not in hollow_pixels:
            if 14 <= hx <= 17:
                # Narrow front split opening edges
                put(img, hx, hy + 1, fo[2])
            else:
                # Raised curled lower lip
                put(img, hx, hy + 1, fo[5] if hx < 16 else fo[4])
                if (hx, hy + 2) in lobe_mask:
                    put(img, hx, hy + 2, fo[1])

        # Left and right corners of the tear
        if (hx - 1, hy) not in hollow_pixels:
            put(img, hx - 1, hy, fo[6])
            if (hx - 2, hy) in lobe_mask:
                put(img, hx - 2, hy, fo[4])
        if (hx + 1, hy) not in hollow_pixels:
            put(img, hx + 1, hy, fo[4])
            if (hx + 2, hy) in lobe_mask:
                put(img, hx + 2, hy, fo[2])

    # Translucent slime sheen dots on the two lobes
    put(img, 6, 5, gr[5])
    put(img, 7, 5, gr[5])
    put(img, 5, 6, gr[5])
    put(img, 19, 5, gr[5])
    put(img, 20, 5, gr[5])
    put(img, 8, 11, fo[6])
    put(img, 23, 11, fo[5])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    random.seed(42)

    sprites = {
        "fa-rat-chewed-hamper": draw_rat_chewed_hamper(),
        "fa-caltrop-cluster": draw_caltrop_cluster(),
        "fa-slime-cast": draw_slime_cast(),
    }

    expected_sizes = {
        "fa-rat-chewed-hamper": (32, 32),
        "fa-caltrop-cluster": (32, 16),
        "fa-slime-cast": (32, 16),
    }

    for sprite_id, img in sprites.items():
        if img.size != expected_sizes[sprite_id]:
            raise ValueError(f"Sprite {sprite_id} has size {img.size}, expected {expected_sizes[sprite_id]}")
        verify_and_save(img, out_dir / f"{sprite_id}.png")


if __name__ == "__main__":
    main()