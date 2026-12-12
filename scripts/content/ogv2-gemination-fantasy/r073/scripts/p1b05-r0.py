import sys
import os
import math
import random
import pathlib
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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, col):
    w, h = img.size
    ix, iy = int(x), int(y)
    if 0 <= ix < w and 0 <= iy < h and col is not None:
        img.putpixel((ix, iy), col)


def draw_line(img, x0, y0, x1, y1, col):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def is_edge_4(mask, x, y):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    pixels = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x},{y})")


def build_birch_cake_carrier():
    W, H = 32, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    white = PAL["white"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    stone = PAL["stone"]
    cream = PAL["cream"]
    kinari = PAL["kinari"]
    yellow = PAL["yellow"]
    maple = PAL["maple"]
    red = PAL["red"]
    pink = PAL["pink"]
    navy = PAL["navy"]
    foliage = PAL["foliage"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under carrier base and overhanging lid
    for y in range(23, 31):
        for x in range(2, 31):
            d_base = ((x - 12.5) / 10.3) ** 2 + ((y - 25.3) / 4.3) ** 2
            d_lid = ((x - 22.8) / 7.2) ** 2 + ((y - 24.3) / 2.8) ** 2
            if y >= 24 and (d_base <= 1.0 or d_lid <= 1.0):
                if d_base <= 0.76 or d_lid <= 0.65:
                    put(img, x, y, asphalt[0])
                else:
                    put(img, x, y, asphalt[1])

    # Precompute high bentwood handle arch mask
    handle_pts = {}
    for step in range(260):
        t = step / 259.0
        if t <= 0.5:
            u = 1.0 - 2.0 * t
            hx = 13.0 - 10.0 * (u ** 1.35)
            hy = 3.0 + 18.5 * (u ** 2.15)
        else:
            v = 2.0 * t - 1.0
            hx = 13.0 + 9.2 * (v ** 1.35)
            hy = 3.0 + 15.0 * (v ** 2.15)
        for py in range(max(0, int(hy) - 2), min(H, int(hy) + 3)):
            for px in range(max(0, int(hx) - 2), min(W, int(hx) + 3)):
                dist2 = (px - hx) ** 2 + (py - hy) ** 2
                if dist2 <= 1.95:
                    prev = handle_pts.get((px, py))
                    rel = (px - hx) + (py - hy)
                    if prev is None or dist2 < prev[0]:
                        handle_pts[(px, py)] = (dist2, rel)

    # Extend left handle clamp strap down side of carrier
    for py in range(20, 25):
        for px in (2, 3, 4):
            if (px, py) not in handle_pts:
                handle_pts[(px, py)] = (0.5, (px - 3.0))

    handle_mask = set(handle_pts.keys())

    def draw_handle_subset(predicate):
        for (px, py), (_, rel) in handle_pts.items():
            if not predicate(px, py):
                continue
            if is_edge_4(handle_mask, px, py):
                put(img, px, py, cedar[0])
            else:
                # Elven vine wrap at apex grip
                if 11 <= px <= 15 and py <= 5 and (px + py) % 2 == 0:
                    put(img, px, py, foliage[3] if py == 3 else foliage[4])
                elif rel < -0.35:
                    put(img, px, py, cedar[6])
                elif rel < 0.35:
                    put(img, px, py, cedar[5] if px < 15 else cedar[4])
                else:
                    put(img, px, py, cedar[3])

    # 2. Back-right handle post (tucks behind carrier back rim & slid-aside lid)
    draw_handle_subset(lambda px, py: px >= 16 and py >= 11)

    # 3. Round carrier base: back rim and wooden interior platter
    cx_b, cy_b = 12.5, 19.0
    rx_b, ry_b = 9.5, 4.2

    back_rim_mask = set()
    for y in range(13, 25):
        for x in range(2, 24):
            d_out = ((x - cx_b) / rx_b) ** 2 + ((y - cy_b) / ry_b) ** 2
            if d_out <= 1.0:
                back_rim_mask.add((x, y))

    for (x, y) in back_rim_mask:
        d_in = ((x - cx_b) / 8.3) ** 2 + ((y - (cy_b + 0.3)) / 3.4) ** 2
        if is_edge_4(back_rim_mask, x, y) and y <= 19:
            put(img, x, y, cedar[0])
        elif d_in > 1.0:
            # Wooden bentwood top hoop of carrier tray
            put(img, x, y, cedar[5] if x < 13 else cedar[3])
        else:
            # Interior shaded birch wall & wooden cake board
            d_plate = ((x - cx_b) / 7.5) ** 2 + ((y - (cy_b + 0.8)) / 2.8) ** 2
            if d_plate <= 1.0:
                if x < 11:
                    put(img, x, y, cedar[4])
                elif x < 16:
                    put(img, x, y, cedar[3])
                else:
                    put(img, x, y, cedar[2])
            else:
                put(img, x, y, white[2] if x < 13 else white[1])

    # 4. Tall 3D wedge of berry cake rising above the low white front
    # Top triangle of cake slice: left pointed tip (6,16), back crust (11,12), right crust (15,15)
    top_tri = [(6.0, 16.0), (11.2, 11.8), (15.4, 14.8)]
    cake_mask = set()
    cake_top = set()
    cake_front = set()

    for y in range(11, 23):
        for x in range(6, 16):
            if point_in_poly(x + 0.1, y + 0.1, top_tri):
                cake_top.add((x, y))
                cake_mask.add((x, y))

    # Front cut layered face below segment (6,16) -> (15,15)
    for x in range(6, 16):
        y_edge = 16.0 - (x - 6.0) * (1.2 / 9.0)
        y_start = int(round(y_edge))
        for dy_layer in range(0, 7):
            y = y_start + dy_layer
            if y <= 22:
                cake_front.add((x, y, dy_layer))
                cake_mask.add((x, y))

    # Paint cake front cut layers first, then top frosting, then outline & berries
    for (x, y, dy_layer) in cake_front:
        lit = x <= 11
        if dy_layer == 0:
            put(img, x, y, white[6] if lit else white[4])
        elif dy_layer in (1, 2):
            put(img, x, y, yellow[4] if lit else cream[4])
        elif dy_layer == 3:
            # Berry jam & crushed berry filling stripe
            put(img, x, y, red[3] if (x % 2 == 0 and lit) else maple[3])
        elif dy_layer in (4, 5):
            put(img, x, y, cream[4] if lit else cream[3])
        else:
            put(img, x, y, cream[2])

    for (x, y) in cake_top:
        if x + y <= 22:
            put(img, x, y, white[6])
        elif x <= 13:
            put(img, x, y, kinari[5])
        else:
            put(img, x, y, white[4])

    # Crisp material outlines on cake wedge edges
    for (x, y) in cake_mask:
        if is_edge_4(cake_mask, x, y):
            if y <= 15 and (x, y) in cake_top:
                put(img, x, y, cream[0])
            elif x == 6 or x == 15:
                put(img, x, y, cream[0])

    # Plump berries & mint leaf atop the cake wedge
    # Mint leaf
    put(img, 9, 14, foliage[3])
    put(img, 10, 14, foliage[5])
    # Dark blueberry at (8..9, 13..14)
    put(img, 8, 13, navy[3])
    put(img, 9, 13, navy[1])
    put(img, 8, 14, navy[1])
    put(img, 7, 13, navy[0])
    # Large crimson berry at (10..12, 11..13)
    for bx, by, bc in [
        (10, 11, maple[0]), (11, 11, maple[0]),
        (9, 12, maple[0]), (10, 12, pink[5]), (11, 12, red[4]), (12, 12, maple[2]),
        (10, 13, red[3]), (11, 13, maple[3]), (12, 13, maple[1]),
    ]:
        put(img, bx, by, bc)
    # Second red berry at (12..14, 13..15)
    for bx, by, bc in [
        (13, 12, maple[0]), (14, 13, maple[0]),
        (12, 14, pink[4]), (13, 13, red[4]), (13, 14, red[3]), (14, 14, maple[2]),
        (13, 15, maple[1]),
    ]:
        put(img, bx, by, bc)

    # 5. Low white birch-bark front wall of carrier (rises up to y=22 at front center, framing cake)
    front_wall_mask = set()
    front_rim_y = {}
    for x in range(3, 23):
        nx = (x - cx_b) / rx_b
        if abs(nx) <= 1.0:
            sy = math.sqrt(max(0.0, 1.0 - nx * nx))
            y_rim = cy_b + (ry_b - 0.3) * sy
            y_bot = (cy_b + 5.1) + ry_b * sy
            # Side curvature wraps up to cy_b at far left/right
            y_top_col = int(round(y_rim)) if abs(nx) < 0.82 else int(round(min(y_rim, cy_b + 0.5)))
            y_bot_col = int(round(y_bot))
            front_rim_y[x] = int(round(y_rim))
            for y in range(y_top_col, y_bot_col + 1):
                front_wall_mask.add((x, y))

    for (x, y) in front_wall_mask:
        is_bottom_or_side = (x - 1, y) not in front_wall_mask or (x + 1, y) not in front_wall_mask or (x, y + 1) not in front_wall_mask
        is_top_lip = (y == front_rim_y.get(x, -99)) or ((x, y - 1) not in front_wall_mask and y <= 22)
        if is_top_lip:
            # Warm bentwood hoop rim crowning the low white front
            if x == 3 or x == 22:
                put(img, x, y, cedar[0])
            elif x <= 11:
                put(img, x, y, cedar[5])
            elif x <= 16:
                put(img, x, y, cedar[4])
            else:
                put(img, x, y, cedar[2])
        elif is_bottom_or_side:
            put(img, x, y, white[0])
        else:
            # White birch bark shading (top-left lit, right shaded under lid)
            if x <= 5:
                put(img, x, y, white[4])
            elif x <= 12:
                put(img, x, y, white[6] if y <= 25 else white[5])
            elif x <= 16:
                put(img, x, y, white[4] if y <= 25 else white[3])
            else:
                put(img, x, y, white[2])

    # Birch-bark horizontal dark lenticel dashes on the low white front
    for lx, ly, lcol in [
        (6, 24, white[1]), (7, 24, stone[1]),
        (10, 24, stone[1]), (11, 24, white[1]),
        (8, 26, white[1]), (9, 26, white[2]),
        (13, 26, stone[1]), (14, 26, white[1]),
    ]:
        if (lx, ly) in front_wall_mask:
            put(img, lx, ly, lcol)

    # 6. Round birch-bark lid slid halfway aside on the right (x=15..30, y=15..26)
    def lid_cy(x):
        return 18.2 + (x - 15.0) * 0.08

    lid_rx, lid_ry = 7.4, 3.4
    lid_cx = 22.6
    lid_top_mask = set()
    lid_body_mask = set()

    for y in range(14, 28):
        for x in range(15, 31):
            cy_here = lid_cy(x)
            d_top = ((x - lid_cx) / lid_rx) ** 2 + ((y - cy_here) / lid_ry) ** 2
            if d_top <= 1.0:
                lid_top_mask.add((x, y))
                lid_body_mask.add((x, y))
            else:
                # Cylindrical birch-bark skirt dropping 3.6 px below lid top
                for dy_s in (1.0, 2.0, 3.0, 3.6):
                    if ((x - lid_cx) / lid_rx) ** 2 + ((y - (cy_here + dy_s)) / lid_ry) ** 2 <= 1.0:
                        if y > cy_here:
                            lid_body_mask.add((x, y))
                        break

    for (x, y) in lid_body_mask:
        cy_here = lid_cy(x)
        if (x, y) in lid_top_mask:
            d_inner = ((x - lid_cx) / (lid_rx - 1.1)) ** 2 + ((y - cy_here) / (lid_ry - 0.85)) ** 2
            if is_edge_4(lid_top_mask, x, y):
                if y <= cy_here + 0.5:
                    put(img, x, y, cedar[0])
                else:
                    put(img, x, y, cedar[3] if x < 23 else cedar[2])
            elif d_inner > 1.0:
                put(img, x, y, cedar[5] if (x < 23 and y < cy_here + 1) else cedar[4])
            else:
                # White birch-bark lid top plane
                if x + y < 40:
                    put(img, x, y, white[6])
                elif x < 25:
                    put(img, x, y, white[5])
                else:
                    put(img, x, y, white[4])
        else:
            # Cylindrical side skirt of birch lid
            if is_edge_4(lid_body_mask, x, y):
                put(img, x, y, white[0])
            else:
                if x <= 18:
                    put(img, x, y, white[4])
                elif x <= 23:
                    put(img, x, y, white[5])
                elif x <= 26:
                    put(img, x, y, white[3])
                else:
                    put(img, x, y, white[2])

    # Lid birch lenticels, stitched bark seam, and carved wooden top loop knob
    put(img, 19, 18, white[2])
    put(img, 20, 18, white[1])
    put(img, 25, 19, white[2])
    put(img, 18, 23, stone[1])
    put(img, 19, 23, white[1])
    put(img, 26, 23, stone[1])
    # Vertical stitched bark seam on lid skirt
    put(img, 23, 23, cedar[3])
    put(img, 24, 24, cedar[2])
    put(img, 23, 25, cedar[3])
    # Small wooden knob handle on lid top
    for kx, ky, kc in [
        (21, 16, cedar[0]), (22, 16, cedar[0]), (23, 16, cedar[0]),
        (21, 17, cedar[5]), (22, 17, cedar[6]), (23, 17, cedar[3]), (24, 17, cedar[0]),
        (22, 18, cedar[2]), (23, 18, cedar[1]),
    ]:
        put(img, kx, ky, kc)

    # 7. High bentwood handle upper arch and left post (in front)
    draw_handle_subset(lambda px, py: py < 12 or px < 16)
    # Left clamp wooden rivet peg
    put(img, 3, 22, cream[5])
    put(img, 3, 23, wood[2])

    return img


def build_fern_scroll_sofa():
    W, H = 48, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    foliage = PAL["foliage"]
    moss = PAL["moss"]
    midori = PAL["midori"]
    cream = PAL["cream"]
    kinari = PAL["kinari"]
    wood = PAL["wood"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the four splayed root feet and low apron
    for x in range(2, 46):
        if 3 <= x <= 44:
            put(img, x, 28, asphalt[1] if (x <= 5 or x >= 42) else asphalt[0])
        if 5 <= x <= 14 or 33 <= x <= 42:
            put(img, x, 29, asphalt[0] if (7 <= x <= 12 or 35 <= x <= 40) else asphalt[1])
        if 15 <= x <= 32:
            put(img, x, 29, asphalt[1])
        if 6 <= x <= 12 or 35 <= x <= 41:
            put(img, x, 30, asphalt[1])

    # 2. Outer/back pair of splayed root feet (visible at left x=1..6 and right x=41..46)
    back_left_foot = [
        "....00",
        "...054",
        "..0542",
        ".05320",
        "04310.",
    ]
    back_right_foot = [
        "00....",
        "430...",
        "3320..",
        "02210.",
        ".01120",
    ]
    foot_map = {
        "0": wood[0],
        "1": wood[1],
        "2": wood[2],
        "3": wood[3],
        "4": wood[4],
        "5": wood[5],
        "6": wood[6],
    }
    for ry, row in enumerate(back_left_foot):
        for rx, ch in enumerate(row):
            if ch != ".":
                put(img, 1 + rx, 22 + ry, foot_map[ch])
    for ry, row in enumerate(back_right_foot):
        for rx, ch in enumerate(row):
            if ch != ".":
                put(img, 41 + rx, 22 + ry, foot_map[ch])

    # 3. Low green sofa backrest (3/4 top plane + tufted front cushion face)
    for x in range(10, 38):
        y_crest = int(round(6.0 + 1.8 * (((x - 23.5) / 13.5) ** 2)))
        # Top outline
        put(img, x, y_crest, foliage[0])
        # Visible 3/4 top thickness plane (3px deep)
        put(img, x, y_crest + 1, foliage[5] if x <= 26 else foliage[4])
        put(img, x, y_crest + 2, foliage[4] if x <= 29 else foliage[3])
        put(img, x, y_crest + 3, midori[6] if x <= 24 else foliage[4])
        # Front cushion face of backrest
        for y in range(y_crest + 4, 16):
            if y == 15:
                put(img, x, y, foliage[1])
            elif x in (16, 21, 26, 31):
                put(img, x, y, foliage[1])
            elif x in (17, 22, 27, 32) and y <= 13:
                put(img, x, y, foliage[4] if x <= 27 else foliage[3])
            else:
                put(img, x, y, foliage[3] if (x <= 27 and y <= 13) else foliage[2])

    # 4. Lower green sofa apron rail under seat (x=8..39, y=22..26)
    for x in range(8, 40):
        y_bot = 25 if 20 <= x <= 27 else 26
        for y in range(22, y_bot + 1):
            if y == y_bot or x in (8, 39):
                put(img, x, y, foliage[0])
            elif y == 22:
                put(img, x, y, foliage[2])
            elif y == 23:
                # Carved botanical molding strip
                put(img, x, y, moss[4] if x <= 25 else moss[3])
            elif y == 24:
                put(img, x, y, foliage[2] if x <= 27 else foliage[1])
            else:
                put(img, x, y, foliage[1])

    # 5. Pale linen seat cushion (wide 3/4 top plane y=14..19 + plump front face y=20..22)
    for x in range(11, 37):
        # 3/4 Top plane of pale linen seat
        for y in range(14, 20):
            if y == 14:
                # Soft contact crease against green backrest
                put(img, x, y, cream[3] if x <= 27 else cream[2])
            elif y == 19:
                # Stitched front piping highlight of cushion top
                put(img, x, y, cream[6] if x <= 28 else cream[5])
            else:
                # Subtle woven linen cross-grain texture
                weave = (x * 3 + y * 5) % 7 == 0
                if x <= 26:
                    put(img, x, y, kinari[4] if weave else (cream[6] if y >= 16 else cream[5]))
                elif x <= 32:
                    put(img, x, y, cream[4] if weave else cream[5])
                else:
                    put(img, x, y, kinari[3] if weave else cream[4])

        # Front thickness of pale linen seat (y=20..22)
        put(img, x, 20, cream[3] if x <= 27 else cream[2])
        if x in (18, 24, 30):
            put(img, x, 21, kinari[1])
        else:
            put(img, x, 21, cream[2] if x <= 26 else kinari[2])
        put(img, x, 22, cream[0])

    # 6. Two thick carved fern curls (fiddlehead scrolls) rising at opposite ends
    scroll_map = {
        "0": moss[0],
        "f": foliage[0],
        "1": moss[1],
        "2": moss[2],
        "3": moss[3],
        "4": moss[4],
        "5": moss[5],
    }

    left_scroll = [
        "...000000...",
        "..05545540..",
        ".0554554320.",
        "054340000320",
        ".04305554420",
        "05320540042f",
        ".0420553031f",
        "05320443021f",
        ".0321000221f",
        "04322344321.",
        ".043234321f.",
        "0431233221f.",
        ".03223321f..",
        ".04322321f..",
        "..0321321f..",
        "..0432221f..",
        "...032211f..",
        "...03321ff..",
        "....0321f...",
        "....021ff...",
        ".....0ff....",
    ]

    right_scroll = [
        "...000000...",
        "..05545430..",
        ".0544543320.",
        "054000033210",
        "04345430320.",
        "04300540221f",
        "0420453021f.",
        "04203430221f",
        "0322000121f.",
        ".0433432211f",
        ".043343221f.",
        ".0432321211f",
        "..04322211f.",
        "..04322211f.",
        "..0432121f..",
        "..0432211f..",
        "..042211f...",
        "..03321f....",
        "...0321f....",
        "...021f.....",
        "....0ff.....",
    ]

    for ry, row in enumerate(left_scroll):
        for rx, ch in enumerate(row):
            if ch != ".":
                put(img, 2 + rx, 4 + ry, scroll_map[ch])

    for ry, row in enumerate(right_scroll):
        for rx, ch in enumerate(row):
            if ch != ".":
                put(img, 34 + rx, 4 + ry, scroll_map[ch])

    # 7. Front pair of splayed root feet (left x=6..12, right x=35..41, y=25..30)
    front_left_foot = [
        "...0540",
        "..06530",
        ".065320",
        "0653020",
        "0530.0.",
        "000....",
    ]
    front_right_foot = [
        "0430...",
        "04420..",
        "034320.",
        "0204320",
        ".0.0320",
        "....000",
    ]
    for ry, row in enumerate(front_left_foot):
        for rx, ch in enumerate(row):
            if ch != ".":
                put(img, 6 + rx, 25 + ry, foot_map[ch])
    for ry, row in enumerate(front_right_foot):
        for rx, ch in enumerate(row):
            if ch != ".":
                put(img, 35 + rx, 25 + ry, foot_map[ch])

    return img


def build_maple_seed_scales():
    W, H = 48, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    floorwood = PAL["floorwood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    rooftile = PAL["rooftile"]
    maple = PAL["maple"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the broad central foot
    for y in range(24, 31):
        for x in range(13, 35):
            d_sh = ((x - 23.5) / 10.2) ** 2 + ((y - 27.2) / 3.3) ** 2
            if y >= 25 and d_sh <= 1.0:
                put(img, x, y, asphalt[0] if d_sh <= 0.72 else asphalt[1])

    # 2. Broad maplewood foot supporting the middle (x=14..33, y=22..29)
    fcx, fcy_top = 23.5, 24.6
    frx, fry = 9.0, 2.8
    foot_top = set()
    foot_all = set()

    for y in range(21, 30):
        for x in range(14, 34):
            dt = ((x - fcx) / frx) ** 2 + ((y - fcy_top) / fry) ** 2
            if dt <= 1.0:
                foot_top.add((x, y))
                foot_all.add((x, y))
            else:
                for dy_b in (0.8, 1.5, 2.2):
                    if ((x - fcx) / (frx + 0.3)) ** 2 + ((y - (fcy_top + dy_b)) / (fry + 0.1)) ** 2 <= 1.0:
                        if y > fcy_top:
                            foot_all.add((x, y))
                        break

    for (x, y) in foot_all:
        if is_edge_4(foot_all, x, y):
            put(img, x, y, floorwood[0])
        elif (x, y) in foot_top:
            d_ring = ((x - fcx) / 5.0) ** 2 + ((y - (fcy_top - 0.3)) / 1.6) ** 2
            if 0.75 <= d_ring <= 1.15:
                put(img, x, y, floorwood[5] if x < 24 else floorwood[3])
            elif x <= 22:
                put(img, x, y, floorwood[5] if y <= 24 else floorwood[4])
            elif x <= 28:
                put(img, x, y, floorwood[4] if y <= 24 else floorwood[3])
            else:
                put(img, x, y, floorwood[2])
        else:
            # Front bevel thickness of broad foot
            if x <= 20:
                put(img, x, y, floorwood[3])
            elif x <= 26:
                put(img, x, y, floorwood[2])
            else:
                put(img, x, y, floorwood[1])

    # 3. Maplewood stem & back-left Y-fork prong (drawn before silver beam)
    # Central vertical stem (x=22..25, y=14..24)
    for y in range(14, 25):
        if y == 19:
            # Carved wooden collar ring
            put(img, 21, y, floorwood[0])
            put(img, 22, y, floorwood[5])
            put(img, 23, y, floorwood[4])
            put(img, 24, y, floorwood[3])
            put(img, 25, y, floorwood[1])
            put(img, 26, y, floorwood[0])
        else:
            put(img, 22, y, floorwood[0])
            put(img, 23, y, floorwood[5] if y < 22 else floorwood[4])
            put(img, 24, y, floorwood[3])
            put(img, 25, y, floorwood[0])
    # Stem base flare blending smoothly into broad foot
    put(img, 21, 24, floorwood[4])
    put(img, 26, 24, floorwood[2])

    # Back-left fork branch curving from (22.5, 14.5) up-left to (19.5, 5.5)
    back_fork = [
        (19, 5, floorwood[0]), (20, 5, floorwood[0]),
        (18, 6, floorwood[0]), (19, 6, floorwood[5]), (20, 6, floorwood[3]), (21, 6, floorwood[0]),
        (18, 7, floorwood[0]), (19, 7, floorwood[5]), (20, 7, floorwood[3]), (21, 7, floorwood[0]),
        (19, 8, floorwood[0]), (20, 8, floorwood[4]), (21, 8, floorwood[2]), (22, 8, floorwood[0]),
        (19, 9, floorwood[0]), (20, 9, floorwood[4]), (21, 9, floorwood[3]), (22, 9, floorwood[0]),
        (20, 10, floorwood[0]), (21, 10, floorwood[4]), (22, 10, floorwood[2]), (23, 10, floorwood[0]),
        (20, 11, floorwood[0]), (21, 11, floorwood[4]), (22, 11, floorwood[3]), (23, 11, floorwood[0]),
        (21, 12, floorwood[0]), (22, 12, floorwood[4]), (23, 12, floorwood[2]),
        (21, 13, floorwood[0]), (22, 13, floorwood[5]), (23, 13, floorwood[3]),
    ]
    for bx, by, bc in back_fork:
        put(img, bx, by, bc)

    # 4. Short tilted silver beam (left end high at x=13,y=5 -> right end low at x=34,y=9)
    # Plus upright silver balance pointer needle in the middle
    needle_pixels = [
        (24, 2, steel[0]), (25, 2, steel[0]),
        (24, 3, steel[6]), (25, 3, steel[2]),
        (23, 4, steel[0]), (24, 4, coolwhite[5]), (25, 4, steel[1]),
        (23, 5, steel[5]), (24, 5, steel[3]),
        (23, 6, steel[6]), (24, 6, steel[4]),
    ]
    for nx, ny, nc in needle_pixels:
        put(img, nx, ny, nc)

    for x in range(12, 36):
        t = (x - 13.0) / 21.0
        yb = int(round(5.0 + 4.0 * t))
        if x == 12:
            put(img, x, yb, steel[0])
            put(img, x, yb + 1, steel[5])
            put(img, x, yb + 2, steel[0])
        elif x == 35:
            put(img, x, yb, steel[0])
            put(img, x, yb + 1, steel[4])
            put(img, x, yb + 2, steel[0])
        else:
            put(img, x, yb - 1, steel[1])
            put(img, x, yb, coolwhite[5] if x <= 25 else steel[6])
            put(img, x, yb + 1, steel[4] if x <= 27 else steel[3])
            put(img, x, yb + 2, steel[0])

    # 5. Front-right maplewood Y-fork prong straddling the silver beam (with silver axle pin!)
    front_fork = [
        (26, 7, floorwood[0]), (27, 7, floorwood[0]),
        (25, 8, floorwood[0]), (26, 8, steel[6]), (27, 8, floorwood[3]), (28, 8, floorwood[0]),
        (25, 9, floorwood[0]), (26, 9, floorwood[4]), (27, 9, floorwood[2]), (28, 9, floorwood[0]),
        (25, 10, floorwood[0]), (26, 10, floorwood[4]), (27, 10, floorwood[2]), (28, 10, floorwood[0]),
        (24, 11, floorwood[0]), (25, 11, floorwood[4]), (26, 11, floorwood[2]), (27, 11, floorwood[0]),
        (24, 12, floorwood[0]), (25, 12, floorwood[4]), (26, 12, floorwood[2]), (27, 12, floorwood[0]),
        (23, 13, floorwood[4]), (24, 13, floorwood[3]), (25, 13, floorwood[2]), (26, 13, floorwood[0]),
        (23, 14, floorwood[5]), (24, 14, floorwood[3]), (25, 14, floorwood[1]),
    ]
    for fx, fy, fc in front_fork:
        put(img, fx, fy, fc)

    # 6. Back silver suspension stirrup arms (attach to back rims of the two pans)
    draw_line(img, 13, 6, 9, 10, steel[3])
    put(img, 11, 8, steel[5])
    draw_line(img, 34, 10, 31, 14, steel[3])
    put(img, 33, 12, steel[5])

    # 7. Helper to draw a wide 3/4 maple-seed (samara) pan
    def draw_samara_pan(x_inner, dir_sign, y_base):
        # dir_sign = -1 for left pan (sweeping left from x_inner=18 to x=1)
        # dir_sign = +1 for right pan (sweeping right from x_inner=29 to x=46)
        span = 17.0
        top_mask = set()
        pan_mask = set()
        col_bounds = {}

        for step_x in range(18):
            x = x_inner + dir_sign * step_x
            u = step_x / span  # 0 at seed-pod inner cup, 1 at wide outer wingtip

            # Maple samara profile: plump rounded seed head (u=0..0.2), slight waist (u=0.25),
            # wide flaring curved wing blade (u=0.35..0.85), rounded asymmetrical wingtip (u=1)
            y_mid = y_base + 0.9 * math.sin(u * math.pi) - 2.0 * (u ** 1.75)

            if u < 0.24:
                # Plump seed-head end
                s = u / 0.24
                ry = 1.4 + 1.15 * math.sin(s * math.pi * 0.75)
            else:
                # Flaring samara wing
                w = (u - 0.24) / 0.76
                ry = 2.0 + 1.75 * math.sin(w * math.pi * 0.86) * ((1.0 - w ** 3.2) ** 0.45)
                if u > 0.94:
                    ry = max(0.8, ry * 0.65)

            y_back = int(round(y_mid - ry))
            y_front = int(round(y_mid + ry))
            # Thick leading-rib front wall depth (2px)
            wall_h = 1 if (u < 0.08 or u > 0.93) else 2
            y_bot = y_front + wall_h
            col_bounds[x] = (y_back, y_front, y_bot, u, y_mid)

            for y in range(y_back, y_front + 1):
                top_mask.add((x, y))
                pan_mask.add((x, y))
            for y in range(y_front + 1, y_bot + 1):
                pan_mask.add((x, y))

        for (x, y) in pan_mask:
            y_back, y_front, y_bot, u, y_mid = col_bounds[x]
            is_outer = is_edge_4(pan_mask, x, y)

            if is_outer and (y == y_back or y == y_bot or u < 0.04 or u > 0.96):
                put(img, x, y, cedar[0])
            elif y == y_front:
                # Thick woody leading rib lip along front rim of samara pan
                if dir_sign == -1:
                    put(img, x, y, cream[5] if u > 0.25 else cedar[5])
                else:
                    put(img, x, y, straw[5] if u < 0.75 else cedar[4])
            elif y > y_front:
                # Front wall depth below leading rib
                if dir_sign == -1:
                    put(img, x, y, cedar[4] if u > 0.35 else cedar[3])
                else:
                    put(img, x, y, cedar[3] if u < 0.6 else cedar[2])
            else:
                # Concave 3/4 interior bowl of the maple-seed pan
                if u <= 0.24:
                    # Russet-amber seed-pod pocket at inner end
                    if abs(y - y_mid) <= 0.9:
                        put(img, x, y, maple[3] if y <= y_mid else rooftile[4])
                    else:
                        put(img, x, y, rooftile[5] if y > y_mid else cedar[3])
                else:
                    # Wide golden-amber samara wing bowl (top-left directional concave lighting)
                    on_left_slope = (dir_sign == -1 and u > 0.72) or (dir_sign == 1 and u < 0.40)
                    if y == y_back + 1:
                        put(img, x, y, cedar[3] if on_left_slope else straw[3])
                    elif on_left_slope:
                        put(img, x, y, straw[3] if y < y_mid else straw[4])
                    else:
                        put(img, x, y, straw[5] if y >= y_mid else straw[4])

        # Branching samara wing veins across the concave pan interior
        if dir_sign == -1:
            draw_line(img, 14, int(y_base), 4, int(y_base) - 2, cedar[2])
            draw_line(img, 11, int(y_base), 6, int(y_base) + 1, straw[2])
            draw_line(img, 8, int(y_base) - 1, 3, int(y_base), straw[2])
        else:
            draw_line(img, 33, int(y_base), 43, int(y_base) - 2, cedar[2])
            draw_line(img, 36, int(y_base), 41, int(y_base) + 1, straw[2])
            draw_line(img, 39, int(y_base) - 1, 44, int(y_base), straw[2])

    # Draw Left Maple-Seed Pan (tilted UP: y_base = 12.6, x = 1..18)
    draw_samara_pan(x_inner=18, dir_sign=-1, y_base=12.6)

    # Draw Right Maple-Seed Pan (tilted DOWN: y_base = 16.8, x = 29..46)
    draw_samara_pan(x_inner=29, dir_sign=1, y_base=16.8)

    # 8. Front silver suspension stirrup arms clamping onto front rims of the two pans
    draw_line(img, 13, 7, 15, 13, steel[4])
    put(img, 14, 10, coolwhite[5])
    put(img, 15, 14, steel[6])
    put(img, 15, 15, steel[1])

    draw_line(img, 34, 11, 37, 17, steel[4])
    put(img, 35, 13, steel[6])
    put(img, 37, 18, steel[6])
    put(img, 37, 19, steel[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-birch-cake-carrier", 32, 32, build_birch_cake_carrier),
        ("fa-elven-fern-scroll-sofa", 48, 32, build_fern_scroll_sofa),
        ("fa-elven-maple-seed-scales", 48, 32, build_maple_seed_scales),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()