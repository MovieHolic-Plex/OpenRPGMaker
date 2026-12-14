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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def C(ramp, idx):
    return PAL[ramp][idx]


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def get_a(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))[3]
    return 0


def seg_signed_dist(px, py, x0, y0, x1, y1):
    dx = x1 - x0
    dy = y1 - y0
    length_sq = dx * dx + dy * dy
    if length_sq <= 1e-9:
        return math.hypot(px - x0, py - y0), 0.0, 0.0
    t = ((px - x0) * dx + (py - y0) * dy) / length_sq
    tc = max(0.0, min(1.0, t))
    cx = x0 + tc * dx
    cy = y0 + tc * dy
    dist = math.hypot(px - cx, py - cy)
    length = math.sqrt(length_sq)
    nx = -dy / length
    ny = dx / length
    if nx + ny > 0:
        nx = -nx
        ny = -ny
    side = (px - cx) * nx + (py - cy) * ny
    signed = -dist if side >= 0 else dist
    return dist, signed, t


def draw_line_px(img, x0, y0, x1, y1, col):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        put(img, x, y, col)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid mode {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x},{y})")


def build_rhubarb_tart_fan():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cx, cy = 15.5, 2.2
    yscale = 1.68
    num_scallops = 7

    def fan_polar(x, y):
        u = x - cx
        v = (y - cy) * yscale
        r = math.hypot(u, v)
        ang = math.degrees(math.atan2(v, u))
        return r, ang

    board_top = set()
    tart_top = set()
    custard_top = set()

    for y in range(h):
        for x in range(w):
            r, ang = fan_polar(x, y)
            phase = (ang - 20.0) / 136.0 * num_scallops
            sc = abs(math.sin(math.pi * max(0.0, min(float(num_scallops), phase))))

            in_heel_lug = math.hypot((x - cx) * 0.9, (y - 1.7) * 1.35) <= 2.35
            in_board_sector = (15.0 <= ang <= 161.0) and (r <= 14.35 + 0.45 * sc)
            if (in_heel_lug or in_board_sector) and y >= 1:
                board_top.add((x, y))

            in_tart_heel = math.hypot((x - cx) * 0.95, (y - 2.5) * 1.35) <= 1.9
            in_tart_sector = (20.0 <= ang <= 156.0) and (1.1 <= r <= 12.45 + 0.95 * sc)
            if (in_tart_heel or in_tart_sector) and y >= 2:
                tart_top.add((x, y))

            if (28.0 <= ang <= 148.0) and (2.3 <= r <= 10.45 + 0.40 * sc) and y >= 3:
                custard_top.add((x, y))

    # 1. Soft opaque contact shadow under the maple board
    board_all = set(board_top)
    for x, y in list(board_top):
        for dy in (1, 2):
            if y + dy < h - 1:
                board_all.add((x, y + dy))

    for x, y in board_all:
        for sx, sy, shade in ((x + 1, y + 1, 0), (x, y + 1, 0), (x + 2, y + 1, 1)):
            if 0 <= sx < w and 0 <= sy < h and (sx, sy) not in board_all:
                cur = img.getpixel((sx, sy))
                if cur[3] == 0 or (shade == 0 and cur == C("asphalt", 1)):
                    put(img, sx, sy, C("asphalt", shade))

    # 2. Maple board front depth & top plane (warm blonde maple wood -> cedar ramp)
    for x, y in sorted(board_all, key=lambda p: p[1]):
        if (x, y) not in board_top:
            if (x, y + 1) not in board_all:
                put(img, x, y, C("cedar", 0))
            else:
                if x < 10:
                    col = C("cedar", 4)
                elif x < 20:
                    col = C("cedar", 3)
                else:
                    col = C("cedar", 2)
                if (x + y) % 5 == 0:
                    col = C("cedar", 2 if x < 18 else 1)
                put(img, x, y, col)

    for x, y in board_top:
        is_edge = any((x + dx, y + dy) not in board_all for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        is_front_rim = (x, y + 1) not in board_top
        if is_edge and not ((x, y + 1) in board_all and not (x, y + 1) in board_top):
            put(img, x, y, C("cedar", 0))
        elif (x - 1, y) not in board_all or (x + 1, y) not in board_all or (x, y - 1) not in board_all:
            put(img, x, y, C("cedar", 0))
        else:
            if x < 13 and y < 7:
                col = C("cedar", 6)
            elif x < 21:
                col = C("cedar", 5)
            else:
                col = C("cedar", 4)
            if y % 3 == 0 and (x + y) % 4 == 0:
                col = C("cedar", 4 if x < 18 else 3)
            if is_front_rim:
                col = C("cedar", 5 if x < 17 else 4)
            put(img, x, y, col)

    # Small hanging hole on the board's narrow heel tab
    put(img, 15, 1, C("cedar", 0))
    put(img, 16, 1, C("cedar", 0))

    # 3. Tart scalloped golden crust (2px vertical baked wall + top scalloped rim)
    tart_all = set(tart_top)
    for x, y in list(tart_top):
        for dy in (1, 2):
            if y + dy <= 13:
                tart_all.add((x, y + dy))

    # Front wall of golden crust
    for x, y in sorted(tart_all, key=lambda p: p[1]):
        if (x, y) not in tart_top:
            r_ref, ang_ref = fan_polar(x, y - 1.2)
            phase = (ang_ref - 20.0) / 136.0 * num_scallops
            lobe = abs(math.sin(math.pi * max(0.0, min(float(num_scallops), phase))))
            is_bottom = (x, y + 1) not in tart_all
            is_side = (x - 1, y) not in tart_all or (x + 1, y) not in tart_all
            if is_bottom or is_side:
                put(img, x, y, C("orange", 0 if x >= 15 else 1))
            else:
                if lobe < 0.34:
                    put(img, x, y, C("orange", 1))
                elif x < 14:
                    put(img, x, y, C("yellow", 3) if lobe > 0.72 else C("orange", 3))
                elif x < 22:
                    put(img, x, y, C("orange", 3) if lobe > 0.65 else C("orange", 2))
                else:
                    put(img, x, y, C("orange", 2))

    # Top surface of golden crust
    for x, y in tart_top:
        if (x, y) in custard_top:
            continue
        r, ang = fan_polar(x, y)
        phase = (ang - 20.0) / 136.0 * num_scallops
        lobe = abs(math.sin(math.pi * max(0.0, min(float(num_scallops), phase))))
        outer_neighbor_out = any((x + dx, y + dy) not in tart_all for dx, dy in ((-1, 0), (1, 0), (0, -1)))
        front_crest = (x, y + 1) not in tart_top
        if outer_neighbor_out:
            put(img, x, y, C("orange", 1 if x < 18 else 0))
        elif lobe < 0.28 and r > 10.2:
            put(img, x, y, C("orange", 2))
        elif front_crest:
            if lobe > 0.68 and x < 21:
                put(img, x, y, C("yellow", 5 if x < 13 else 4))
            else:
                put(img, x, y, C("yellow", 3) if x < 20 else C("orange", 3))
        else:
            if x < 15 and y < 7:
                put(img, x, y, C("yellow", 5) if (x + y) % 2 == 0 else C("yellow", 4))
            elif x < 22:
                put(img, x, y, C("yellow", 4) if lobe > 0.5 else C("yellow", 3))
            else:
                put(img, x, y, C("orange", 4) if lobe > 0.55 else C("orange", 3))

    # 4. Baked vanilla-custard bed inside the fan crust
    for x, y in custard_top:
        near_crust = any((x + dx, y + dy) not in custard_top for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if near_crust:
            if (x - 1, y) not in custard_top or (x, y - 1) not in custard_top:
                put(img, x, y, C("orange", 3))
            else:
                put(img, x, y, C("cream", 4))
        else:
            if x < 15 and y < 7:
                put(img, x, y, C("cream", 6))
            else:
                put(img, x, y, C("cream", 5))

    # 5. Thick pink rhubarb stalks radiating from the narrow heel to the scalloped crust
    stalk_angles = [35.0, 61.5, 88.0, 114.5, 141.0]
    stalk_segs = []
    for a in stalk_angles:
        rad = math.radians(a)
        x0 = cx + 1.9 * math.cos(rad)
        y0 = 2.4 + (1.9 * math.sin(rad)) / yscale
        x1 = cx + 10.35 * math.cos(rad)
        y1 = 2.3 + (10.35 * math.sin(rad)) / yscale
        stalk_segs.append((x0, y0, x1, y1))

    for x, y in custard_top:
        best = None
        for idx, (x0, y0, x1, y1) in enumerate(stalk_segs):
            dist, sdist, t = seg_signed_dist(x + 0.1, y + 0.1, x0, y0, x1, y1)
            half_w = 0.58 + 0.58 * t
            if -0.05 <= t <= 1.03 and dist <= half_w:
                if best is None or dist < best[0]:
                    best = (dist, sdist, t, half_w, idx)
        if best is not None:
            dist, sdist, t, half_w, idx = best
            if t > 0.93 or t < 0.04:
                put(img, x, y, C("pink", 1) if sdist > 0 else C("pink", 2))
            elif sdist < -0.32 * half_w:
                put(img, x, y, C("pink", 5) if (x + y + idx) % 2 == 0 else C("pink", 4))
            elif sdist < 0.22 * half_w:
                put(img, x, y, C("pink", 4) if x < 21 else C("pink", 3))
            elif sdist < 0.68 * half_w:
                put(img, x, y, C("pink", 3) if x < 19 else C("pink", 2))
            else:
                put(img, x, y, C("pink", 1))
        else:
            # Subtle ruby rhubarb glaze pockets right where stalks meet custard near heel
            r, ang = fan_polar(x, y)
            if 2.4 <= r <= 3.8:
                put(img, x, y, C("pink", 2))
            elif 9.6 <= r <= 10.6 and (x + y) % 3 == 0:
                put(img, x, y, C("red", 2))

    # Heel cap highlight where crust pinches the radiating stalks
    put(img, 15, 3, C("yellow", 4))
    put(img, 16, 3, C("yellow", 3))
    put(img, 14, 3, C("yellow", 5))

    return img


def build_bluebell_bonnet_stand():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the circular beech stand base
    scx, scy = 16.3, 43.2
    for y in range(39, 47):
        for x in range(4, 29):
            d = math.hypot((x - scx) / 10.6, (y - scy) / 3.2)
            if d <= 0.86:
                put(img, x, y, C("asphalt", 0))
            elif d <= 1.0:
                put(img, x, y, C("asphalt", 1))

    # 2. Freestanding beech hat stand (warm blonde beechwood -> cedar ramp)
    bcx, bcy = 15.5, 40.2
    brx, bry = 9.6, 3.1
    base_top = set()
    for y in range(36, 45):
        for x in range(5, 27):
            if math.hypot((x - bcx) / brx, (y - bcy) / bry) <= 1.0:
                base_top.add((x, y))

    base_all = set(base_top)
    for x, y in list(base_top):
        for dy in (1, 2, 3):
            base_all.add((x, y + dy))

    for x, y in sorted(base_all, key=lambda p: p[1]):
        if (x, y) not in base_top:
            is_edge = any((x + dx, y + dy) not in base_all for dx, dy in ((-1, 0), (1, 0), (0, 1)))
            if is_edge:
                put(img, x, y, C("cedar", 0))
            else:
                if x < 11:
                    put(img, x, y, C("cedar", 4))
                elif x < 17:
                    put(img, x, y, C("cedar", 3))
                elif x < 22:
                    put(img, x, y, C("cedar", 2))
                else:
                    put(img, x, y, C("cedar", 1))

    for x, y in base_top:
        is_outer = any((x + dx, y + dy) not in base_all for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        is_front_crest = (x, y + 1) not in base_top
        ring_d = math.hypot((x - bcx) / 5.2, (y - (bcy - 0.5)) / 1.8)
        if is_outer and (y <= bcy or (x - 1, y) not in base_all or (x + 1, y) not in base_all):
            put(img, x, y, C("cedar", 0))
        elif 0.86 <= ring_d <= 1.06:
            put(img, x, y, C("cedar", 3) if x < 16 else C("cedar", 2))
        elif ring_d < 0.86:
            put(img, x, y, C("cedar", 6) if x < 15 else C("cedar", 4))
        elif is_front_crest:
            put(img, x, y, C("cedar", 5) if x < 16 else C("cedar", 4))
        else:
            if x < 14 and y < 40:
                put(img, x, y, C("cedar", 6))
            elif x < 19:
                put(img, x, y, C("cedar", 5))
            else:
                put(img, x, y, C("cedar", 4))

    # Turned vertical beech post with baluster rings
    for y in range(21, 40):
        if y in (37, 38):
            x0, x1 = 12, 19
        elif y in (29, 30, 31):
            x0, x1 = 12, 19
        elif y in (22, 23):
            x0, x1 = 12, 18
        else:
            x0, x1 = 13, 17
        span = x1 - x0
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                put(img, x, y, C("cedar", 0))
            else:
                rel = (x - x0) / float(span)
                if rel < 0.34:
                    col = C("cedar", 6 if y in (29, 30, 37) else 5)
                elif rel < 0.62:
                    col = C("cedar", 4)
                else:
                    col = C("cedar", 2 if y not in (31, 23) else 1)
                put(img, x, y, col)
        if y in (28, 32, 36):
            for x in range(x0 + 1, x1):
                put(img, x, y, C("cedar", 2 if x < 16 else 1))

    # 3. Deep blue bell-shaped bonnet held sideways
    # Gathered bluebell calyx ruffle on back-left (x=2..7, y=9..18)
    calyx_mask = set()
    for y in range(8, 20):
        for x in range(2, 9):
            ang = math.atan2((y - 13.5), (x - 6.0))
            petal = 0.7 * math.sin(ang * 5.0)
            d = math.hypot((x - 5.2) / (2.7 + 0.4 * petal), (y - 13.6) / (4.1 + 0.5 * petal))
            if d <= 1.0 and x <= 7:
                calyx_mask.add((x, y))

    for x, y in calyx_mask:
        edge = any((x + dx, y + dy) not in calyx_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            put(img, x, y, C("navy", 0))
        elif y < 12:
            put(img, x, y, C("blue", 4) if x < 5 else C("blue", 3))
        elif y < 16:
            put(img, x, y, C("blue", 2))
        else:
            put(img, x, y, C("navy", 1))

    # Main bell hood + flared scalloped bell brim
    hood_mask = set()
    for y in range(2, 26):
        for x in range(5, 30):
            t = (x - 5.5) / 21.5
            if t < -0.05 or t > 1.12:
                continue
            tc = max(0.0, min(1.08, t))
            cy_axis = 13.2 + 1.5 * (tc ** 1.4)
            # Bell profile: rounded dome that pinches slightly then flares wide at mouth
            if tc < 0.62:
                rad_y = 3.2 + 6.7 * math.sin((tc / 0.62) * (math.pi * 0.52))
            else:
                u = (tc - 0.62) / 0.46
                rad_y = 9.65 + 2.35 * (u ** 1.35)
            # Petal scallop modulation near brim
            petal_wave = 0.0
            if tc > 0.65:
                petal_wave = 0.65 * math.cos((y - cy_axis) * 0.85) * ((tc - 0.65) / 0.43)
            if abs(y - cy_axis) <= rad_y + petal_wave:
                # Round off the right outer edge into the 3/4 tilted bell mouth ellipse
                mouth_d = math.hypot((x - 22.0) / 7.2, (y - 14.7) / 10.5)
                if x <= 22 or mouth_d <= 1.02:
                    hood_mask.add((x, y))

    for x, y in hood_mask:
        edge = any((x + dx, y + dy) not in hood_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            put(img, x, y, C("navy", 0) if (y > 14 or x > 22) else C("blue", 0))
            continue

        t = max(0.0, min(1.0, (x - 5.5) / 21.5))
        cy_axis = 13.2 + 1.5 * (t ** 1.4)
        ny = (y - cy_axis) / 10.5  # -1 top plane, +1 bottom belly

        # Top-left lighting across 3/4 top plane (top ~38% of bonnet) and curved bell front
        light = -0.68 * ny - 0.24 * ((x - 14.0) / 14.0)
        # Subtle bell-petal longitudinal seams
        rib = math.sin((ny * 3.1) - 0.35 * t)
        if abs(rib) < 0.14 and 7 < x < 21:
            light -= 0.18

        if light > 0.46:
            col = C("blue", 5) if (x < 16 and y < 7) else C("blue", 4)
        elif light > 0.18:
            col = C("blue", 3)
        elif light > -0.14:
            col = C("blue", 2)
        elif light > -0.40:
            col = C("blue", 1)
        else:
            col = C("navy", 1)
        put(img, x, y, col)

    # Flared brim ridge highlight separating bell crown from flared poke brim
    for y in range(4, 24):
        bx = int(round(16.2 - 1.6 * math.cos((y - 14.5) / 9.5 * (math.pi * 0.5))))
        if (bx, y) in hood_mask and (bx - 1, y) in hood_mask:
            if y < 12:
                put(img, bx, y, C("blue", 5))
                put(img, bx - 1, y, C("blue", 2))
            elif y < 19:
                put(img, bx, y, C("blue", 4))
                put(img, bx - 1, y, C("blue", 1))

    # 4. Pale cup-shaped opening facing the front-right aisle
    cup_cx, cup_cy = 22.7, 14.8
    cup_rx, cup_ry = 5.3, 8.3
    cup_mask = set()
    for y in range(6, 24):
        for x in range(17, 29):
            # Tilted oval opening with soft scalloped right lip
            u = (x - cup_cx) + 0.12 * (y - cup_cy)
            v = (y - cup_cy) - 0.08 * (x - cup_cx)
            sc = 0.25 * math.cos(v * 0.9) if u > 0 else 0.0
            if math.hypot(u / (cup_rx + sc), v / cup_ry) <= 0.96 and (x, y) in hood_mask:
                # Keep at least 1px of outer blue bell rim on far right/top/bottom
                if (x + 1, y) in hood_mask and (x, y - 1) in hood_mask and (x, y + 1) in hood_mask:
                    cup_mask.add((x, y))

    for x, y in cup_mask:
        edge_left = (x - 1, y) not in cup_mask
        edge_top = (x, y - 1) not in cup_mask
        edge_right = (x + 1, y) not in cup_mask
        edge_bot = (x, y + 1) not in cup_mask

        # Concave cup lighting: top-left tucked inside hood is shadowed; lower-right inner wall catches light
        dx_n = (x - cup_cx) / cup_rx
        dy_n = (y - cup_cy) / cup_ry
        concave_light = 0.55 * dx_n + 0.42 * dy_n

        # Radiating silk pleat lines inside the cup lining
        ang = math.atan2(dy_n, dx_n + 0.55)
        pleat = abs(math.sin(ang * 5.0)) < 0.18

        if edge_left or edge_top:
            put(img, x, y, C("coolwhite", 0) if y < 14 else C("cream", 1))
        elif edge_right or edge_bot:
            put(img, x, y, C("cream", 3) if y > 18 else C("cream", 5))
        else:
            if concave_light < -0.30:
                col = C("coolwhite", 1)
            elif concave_light < -0.02:
                col = C("coolwhite", 2) if y < 14 else C("cream", 3)
            elif concave_light < 0.28:
                col = C("cream", 4) if pleat else C("cream", 5)
            elif concave_light < 0.58:
                col = C("cream", 5) if pleat else C("cream", 6)
            else:
                col = C("cream", 6) if pleat else C("white", 6)
            put(img, x, y, col)

    # Beech hat-stand rounded support dome peeking inside the lower-left throat of the bonnet cup
    for y in range(16, 22):
        for x in range(17, 22):
            if (x, y) in cup_mask:
                kd = math.hypot((x - 18.6) / 2.4, (y - 19.2) / 2.5)
                if kd <= 1.0:
                    if kd > 0.78:
                        put(img, x, y, C("cedar", 1))
                    elif x <= 18 and y <= 18:
                        put(img, x, y, C("cedar", 5))
                    elif x <= 19:
                        put(img, x, y, C("cedar", 4))
                    else:
                        put(img, x, y, C("cedar", 3))

    # Crisp foreground blue brim lip framing the left side of the pale cup
    for x, y in cup_mask:
        if (x - 1, y) not in cup_mask and (x - 1, y) in hood_mask:
            put(img, x - 1, y, C("blue", 4 if y < 13 else (3 if y < 19 else 2)))

    # 5. Gathered bow knot & two broad pale silk ribbon tails facing the aisle
    # Bow knot at chin of cup opening (x=17..23, y=21..24)
    for y in range(21, 25):
        for x in range(17, 24):
            d = math.hypot((x - 20.2) / 3.3, (y - 22.6) / 1.9)
            if d <= 1.0:
                if d > 0.76:
                    put(img, x, y, C("cream", 0))
                elif y == 22 and 18 <= x <= 21:
                    put(img, x, y, C("white", 6))
                elif x in (19, 20):
                    put(img, x, y, C("cream", 3))
                else:
                    put(img, x, y, C("cream", 5))

    def draw_broad_ribbon(xc_fn, y_top, y_bot, notch_depth):
        rib_pixels = set()
        for y in range(y_top, y_bot + 1):
            xc = int(round(xc_fn(y)))
            for x in range(xc - 2, xc + 3):
                # Swallowtail V-notch cut at bottom end
                dist_from_center = abs(x - xc)
                max_y_here = y_bot - (notch_depth - dist_from_center)
                if y <= max_y_here:
                    rib_pixels.add((x, y))

        for x, y in rib_pixels:
            xc = int(round(xc_fn(y)))
            edge = (
                (x - 1, y) not in rib_pixels
                or (x + 1, y) not in rib_pixels
                or (x, y + 1) not in rib_pixels
                or (y == y_top and (x, y - 1) not in rib_pixels)
            )
            if edge and y > y_top:
                put(img, x, y, C("cream", 0))
            else:
                wave = math.sin((y - y_top) * 0.55)
                if wave > 0.45:
                    col = C("white", 6) if x <= xc else C("cream", 6)
                elif wave > -0.20:
                    col = C("cream", 6) if x < xc else C("cream", 5)
                else:
                    col = C("cream", 4) if x < xc else C("cream", 3)
                put(img, x, y, col)

    # Left-front broad ribbon tail (x ~ 18, y=23..39)
    draw_broad_ribbon(
        lambda y: 18.0 + 0.65 * math.sin((y - 23.0) * 0.28),
        23,
        39,
        2,
    )
    # Right-front broad ribbon tail (x ~ 24..25, y=22..36)
    draw_broad_ribbon(
        lambda y: 23.6 + 0.10 * (y - 22.0) + 0.55 * math.sin((y - 22.0) * 0.32),
        22,
        36,
        2,
    )

    return img


def build_folded_quilt_barrows():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under legs, barrow belly, and wooden wheel
    shadow_ellipses = [
        (15.5, 28.6, 5.8, 1.8),
        (25.5, 28.0, 8.0, 1.7),
        (40.5, 28.8, 5.6, 1.8),
    ]
    for y in range(26, 31):
        for x in range(8, 47):
            min_d = min(math.hypot((x - cx) / rx, (y - cy) / ry) for cx, cy, rx, ry in shadow_ellipses)
            if min_d <= 0.78:
                put(img, x, y, C("asphalt", 0))
            elif min_d <= 1.0:
                put(img, x, y, C("asphalt", 1))

    # 2. Back wheelbarrow elements (far handle, back leg, far axle bracket)
    # Back handle (x=2..10, y=12..14)
    for x in range(2, 11):
        yc = 12 if x < 6 else 13
        put(img, x, yc - 1, C("wood", 0))
        put(img, x, yc, C("cedar", 4) if x < 6 else C("wood", 4))
        put(img, x, yc + 1, C("wood", 0))
    put(img, 1, 12, C("wood", 0))

    # Back wooden leg (x=11..13, y=22..28)
    for y in range(22, 28):
        put(img, 11, y, C("wood", 0))
        put(img, 12, y, C("wood", 2))
        put(img, 13, y, C("wood", 0))
    put(img, 12, 28, C("wood", 0))

    # Far axle strut behind wheel
    draw_line_px(img, 34, 19, 40, 20, C("wood", 0))
    draw_line_px(img, 34, 20, 40, 21, C("wood", 2))

    # 3. Spoked wooden wheel on right (x=35..46, y=15..29)
    wcx, wcy = 41.2, 22.0
    wrx, wry = 5.0, 6.8

    # Back 3D rim thickness shifted 1.3px left-up
    back_rim = set()
    front_rim = set()
    inner_hole = set()
    for y in range(14, 30):
        for x in range(34, 47):
            db = math.hypot((x - (wcx - 1.2)) / wrx, (y - (wcy - 0.3)) / wry)
            df = math.hypot((x - wcx) / wrx, (y - wcy) / wry)
            if 0.60 <= db <= 1.02 and x <= wcx + 1:
                back_rim.add((x, y))
            if df <= 1.02:
                if df >= 0.58:
                    front_rim.add((x, y))
                else:
                    inner_hole.add((x, y))

    for x, y in back_rim:
        if (x, y) not in front_rim:
            edge = any((x + dx, y + dy) not in (back_rim | front_rim) for dx, dy in ((-1, 0), (0, -1), (0, 1)))
            put(img, x, y, C("darkwood", 0) if edge else C("wood", 2))

    # Spokes inside wheel hole (6 radial wooden spokes with transparent gaps between)
    spoke_angles = [0, 58, 122, 180, 238, 302]
    for a in spoke_angles:
        rad = math.radians(a)
        x1 = int(round(wcx + 3.8 * math.cos(rad)))
        y1 = int(round(wcy + 5.0 * math.sin(rad)))
        draw_line_px(img, int(round(wcx)), int(round(wcy)), x1, y1, C("wood", 3))
        if a in (180, 238, 302):
            draw_line_px(img, int(round(wcx)), int(round(wcy)) - 1, x1, y1 - 1, C("cedar", 4))

    # Wooden felloe rim
    for x, y in front_rim:
        df = math.hypot((x - wcx) / wrx, (y - wcy) / wry)
        outer_e = any((x + dx, y + dy) not in (front_rim | inner_hole | back_rim) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        inner_e = any((x + dx, y + dy) in inner_hole for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if outer_e:
            put(img, x, y, C("wood", 0))
        elif inner_e and df < 0.68:
            put(img, x, y, C("wood", 1))
        else:
            if x <= wcx and y <= wcy:
                put(img, x, y, C("cedar", 5))
            elif x <= wcx + 1:
                put(img, x, y, C("cedar", 4))
            else:
                put(img, x, y, C("wood", 4) if y < wcy else C("wood", 3))

    # Central iron-banded wooden hub
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            hx, hy = int(round(wcx)) + dx, int(round(wcy)) + dy
            if abs(dx) + abs(dy) == 2:
                put(img, hx, hy, C("wood", 0))
            elif dx <= 0 and dy <= 0:
                put(img, hx, hy, C("steel", 5) if (dx == 0 and dy == 0) else C("steel", 3))
            else:
                put(img, hx, hy, C("steel", 1))

    # 4. Low green wheelbarrow basin (green ramp)
    tray_poly = [
        (8, 15),
        (30, 16),
        (37, 14),
        (36, 19),
        (31, 24),
        (12, 24),
        (9, 20),
    ]
    tray_mask = set()
    for y in range(13, 26):
        for x in range(7, 39):
            if point_in_poly(x + 0.5, y + 0.5, tray_poly):
                tray_mask.add((x, y))

    for x, y in tray_mask:
        edge = any((x + dx, y + dy) not in tray_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        top_rim = (x, y - 1) not in tray_mask
        under_rim = (x, y - 2) not in tray_mask and not top_rim

        if top_rim:
            put(img, x, y, C("green", 5 if x < 18 else (4 if x < 31 else 3)))
        elif edge:
            put(img, x, y, C("green", 0))
        elif under_rim:
            put(img, x, y, C("green", 1) if x >= 30 else C("green", 2))
        else:
            # Front-right angled nose board is shaded darker than left/front wall
            if x >= 31:
                col = C("green", 1)
            elif y <= 19:
                col = C("green", 3) if x < 25 else C("green", 2)
            elif y <= 21:
                col = C("green", 2)
            else:
                col = C("green", 1)
            # Painted vertical barrow ribs
            if x in (16, 24) and 17 <= y <= 22:
                col = C("green", 1)
            elif x in (17, 25) and 17 <= y <= 22:
                col = C("green", 4 if y < 20 else 3)
            put(img, x, y, col)

    # Top outline above rolled green rim where exposed on left/right ends
    for x, y in list(tray_mask):
        if (x, y - 1) not in tray_mask and (x < 10 or x > 35):
            put(img, x, y - 1, C("green", 0))

    # 5. Front wooden handle, main undercarriage beam to wheel axle, and front wooden leg
    # Continuous beam: grip (1,18) -> under tray (13,24)..(31,24) -> axle (40,22)
    beam_pts = []
    for x in range(1, 41):
        if x <= 13:
            yb = 18.0 + (x - 1.0) * (6.0 / 12.0)
        elif x <= 31:
            yb = 24.0
        else:
            yb = 24.0 - (x - 31.0) * (2.0 / 9.0)
        beam_pts.append((x, int(round(yb))))

    for x, yb in beam_pts:
        put(img, x, yb - 1, C("wood", 0) if x < 10 else C("wood", 1))
        if x <= 5:
            # Turned wooden handgrip
            put(img, x, yb, C("cedar", 6 if x in (2, 3) else 5))
        elif x < 28:
            put(img, x, yb, C("cedar", 4))
        else:
            put(img, x, yb, C("wood", 4))
        put(img, x, yb + 1, C("wood", 0))
    put(img, 0, 18, C("wood", 0))

    # Front wooden V-leg and brace (x=14..22, y=24..29)
    for y in range(25, 30):
        lx = 14 + (1 if y >= 27 else 0)
        put(img, lx, y, C("wood", 0))
        put(img, lx + 1, y, C("cedar", 4) if y < 28 else C("wood", 4))
        put(img, lx + 2, y, C("wood", 3))
        put(img, lx + 3, y, C("wood", 0))
    for x in range(15, 18):
        put(img, x, 29, C("wood", 0))
    # Angled wooden leg brace
    for step in range(5):
        bx = 17 + step
        by = 28 - step
        put(img, bx, by, C("wood", 3))
        put(img, bx + 1, by, C("wood", 0))

    # 6. Thick patchwork quilt folded into THREE clearly offset layers
    # Helper to select patchwork ramp by grid cell so it reads as one continuous heirloom quilt
    patch_grid = [
        ["blue", "cream", "red", "yellow", "teal", "cream"],
        ["yellow", "red", "cream", "blue", "pink", "yellow"],
        ["teal", "cream", "yellow", "red", "cream", "blue"],
        ["red", "yellow", "blue", "cream", "teal", "red"],
    ]

    def patch_ramp(col_idx, row_idx):
        return patch_grid[row_idx % len(patch_grid)][col_idx % len(patch_grid[0])]

    def shade_patch(ramp, level):
        # Map level 0..4 (0=outline, 1=deep shadow, 2=mid, 3=lit, 4=highlight) to each ramp's valid indices
        n = len(PAL[ramp])
        idx_map = {
            0: 0,
            1: 1,
            2: min(n - 1, max(2, n // 2)),
            3: min(n - 1, n - 2),
            4: n - 1,
        }
        return C(ramp, idx_map[level])

    # Layer 1 (Bottom offset layer: shifted LEFT, x=9..35, y=10..16, sitting inside barrow rim)
    l1_mask = set()
    for y in range(10, 17):
        for x in range(9, 36):
            # Tucks neatly behind/on the green barrow rim along y=15..16
            rim_y = 15 if x < 24 else (16 if x < 31 else 15)
            if y <= rim_y:
                if (x == 9 and y in (10, 15)) or (x == 35 and y in (10, 15)):
                    continue
                l1_mask.add((x, y))

    for x, y in l1_mask:
        c_idx = (x - 9) // 4
        ramp = patch_ramp(c_idx, 3)
        seam = ((x - 9) % 4 == 0) and 11 < x < 34
        edge = (
            (x - 1, y) not in l1_mask
            or (x + 1, y) not in l1_mask
            or (x, y - 1) not in l1_mask
        )
        bottom_tuck = (x, y + 1) not in l1_mask
        if edge and (x <= 10 or x >= 34 or y == 10):
            put(img, x, y, shade_patch(ramp, 0))
        elif bottom_tuck:
            put(img, x, y, shade_patch(ramp, 1))
        elif y <= 12:
            # Exposed left top ledge & upper rounded bolster of Layer 1
            put(img, x, y, shade_patch(ramp, 3 if not seam else 2))
        elif y == 13:
            put(img, x, y, shade_patch(ramp, 2 if not seam else 1))
        else:
            put(img, x, y, shade_patch(ramp, 1))

    # Rounded left U-fold connecting Layer 1 up into Layer 2 on the left (x=9..13, y=9..14)
    for y in range(9, 15):
        for x in range(9, 13):
            d = math.hypot((x - 11.2) / 2.4, (y - 11.8) / 2.8)
            if d <= 1.0:
                ramp = "red" if y < 12 else "teal"
                if d > 0.78 and x <= 10:
                    put(img, x, y, shade_patch(ramp, 0))
                elif y <= 10:
                    put(img, x, y, shade_patch(ramp, 4 if x == 10 else 3))
                elif y <= 12:
                    put(img, x, y, shade_patch(ramp, 3))
                else:
                    put(img, x, y, shade_patch(ramp, 2))

    # Layer 2 (Middle offset layer: shifted RIGHT, x=12..37, y=6..12)
    l2_mask = set()
    for y in range(6, 13):
        for x in range(12, 38):
            if (x == 12 and y in (6, 12)) or (x == 37 and y in (6, 12)):
                continue
            if x >= 35 and y == 6:
                continue
            l2_mask.add((x, y))

    for x, y in l2_mask:
        c_idx = (x - 11) // 4
        ramp = patch_ramp(c_idx, 2)
        seam = ((x - 11) % 4 == 0) and 13 < x < 36
        outer_e = (x - 1, y) not in l2_mask or (x + 1, y) not in l2_mask or (x, y - 1) not in l2_mask
        crease_bot = (x, y + 1) not in l2_mask

        if crease_bot:
            # Deep fold crease separating Layer 2 from Layer 1
            put(img, x, y, shade_patch(ramp, 0))
        elif outer_e and (x <= 13 or x >= 36 or y == 6):
            put(img, x, y, shade_patch(ramp, 0))
        elif y <= 8:
            # Exposed 3/4 top ledge on right offset + upper curve of Layer 2
            put(img, x, y, shade_patch(ramp, 4 if (x > 32 and not seam) else (3 if not seam else 2)))
        elif y <= 10:
            put(img, x, y, shade_patch(ramp, 3 if (not seam and x < 30) else 2))
        else:
            put(img, x, y, shade_patch(ramp, 1))

    # Rounded right U-fold loop connecting Layer 2 up into Layer 3 on the right (x=32..37, y=5..11)
    for y in range(5, 12):
        for x in range(32, 38):
            d = math.hypot((x - 34.2) / 3.0, (y - 8.2) / 3.2)
            if d <= 1.0:
                ramp = "cream" if y < 8 else "yellow"
                if d > 0.78 and (x >= 36 or y <= 5):
                    put(img, x, y, shade_patch(ramp, 0))
                elif y <= 7:
                    put(img, x, y, shade_patch(ramp, 3))
                elif y <= 9:
                    put(img, x, y, shade_patch(ramp, 2))
                else:
                    put(img, x, y, shade_patch(ramp, 1))

    # Layer 3 (Top offset layer: shifted LEFT/CENTER, x=10..34, y=1..9)
    # Shows broad 3/4 top plane (y=1..6) + plump rounded front bolster (y=6..9)
    l3_poly = [
        (13, 1),
        (33, 1),
        (34, 4),
        (33, 8),
        (31, 9),
        (11, 9),
        (10, 7),
        (10, 4),
    ]
    l3_mask = set()
    for y in range(1, 10):
        for x in range(10, 35):
            if point_in_poly(x + 0.5, y + 0.5, l3_poly):
                l3_mask.add((x, y))

    for x, y in l3_mask:
        # Slight 3/4 perspective skew on top plane grid
        skew_x = x - int((6 - min(6, y)) * 0.45)
        c_idx = max(0, (skew_x - 10) // 4)
        r_idx = 0 if y <= 3 else 1
        ramp = patch_ramp(c_idx, r_idx)

        v_seam = ((skew_x - 10) % 4 == 0) and 11 < x < 32
        h_seam = (y == 4) and 11 < x < 33

        outer_e = any((x + dx, y + dy) not in l3_mask for dx, dy in ((-1, 0), (1, 0), (0, -1)))
        crease_bot = (x, y + 1) not in l3_mask

        if crease_bot:
            # Deep fold crease separating Layer 3 from Layer 2
            put(img, x, y, shade_patch(ramp, 0))
        elif outer_e:
            put(img, x, y, shade_patch(ramp, 0))
        elif y <= 6:
            # 3/4 Top plane of the patchwork quilt!
            if y == 6:
                # Front rounded crest catching bright top-left highlight
                lvl = 4 if (x < 27 and not v_seam) else 3
            elif v_seam or h_seam:
                lvl = 2
            else:
                lvl = 4 if (x < 24 and (x + y) % 3 != 0) else 3
            put(img, x, y, shade_patch(ramp, lvl))
        elif y == 7:
            # Front vertical bolster upper face
            put(img, x, y, shade_patch(ramp, 2 if v_seam else 3))
        else:
            # Front vertical bolster lower roll
            put(img, x, y, shade_patch(ramp, 1 if v_seam else 2))

    # 7. Red triangular corner hanging beside the wooden wheel (x=26..35, y=13..25)
    tri_poly = [
        (26, 13),
        (35, 14),
        (31, 25),
    ]
    tri_mask = set()
    for y in range(13, 26):
        for x in range(26, 36):
            if point_in_poly(x + 0.5, y + 0.5, tri_poly):
                tri_mask.add((x, y))
    # Guarantee crisp bottom tip pixel right beside the wheel
    tri_mask.add((31, 24))
    tri_mask.add((31, 25))

    # Cast shadow from the hanging red triangle onto the green barrow side
    for x, y in tri_mask:
        if (x + 1, y) in tray_mask and (x + 1, y) not in tri_mask:
            put(img, x + 1, y, C("green", 0))
        if (x + 1, y + 1) in tray_mask and (x + 1, y + 1) not in tri_mask:
            put(img, x + 1, y + 1, C("green", 0))

    for x, y in tri_mask:
        edge_l = (x - 1, y) not in tri_mask
        edge_r = (x + 1, y) not in tri_mask
        edge_b = (x, y + 1) not in tri_mask
        edge_t = (x, y - 1) not in tri_mask

        if edge_l or edge_r or edge_b:
            put(img, x, y, C("red", 0))
        elif edge_t:
            # Top fold bending out of the quilt over the barrow lip
            put(img, x, y, C("red", 1) if x > 32 else C("red", 2))
        elif y in (14, 15):
            # Rounded bend over the green barrow rim catches bright highlight
            put(img, x, y, C("red", 5) if x <= 31 else C("red", 4))
        else:
            # Hanging triangular fabric face shaded top-left to bottom-right
            rel_x = x - 27
            if rel_x <= 2 and y < 20:
                col = C("red", 4)
            elif rel_x <= 4 and y < 22:
                col = C("red", 3)
            else:
                col = C("red", 2 if y < 22 else 1)
            # Subtle quilted stitch line parallel to the hanging triangle hem
            if (x - 1, y) in tri_mask and (x - 2, y) not in tri_mask and y in (17, 19, 21):
                col = C("red", 5) if y == 17 else C("red", 4)
            put(img, x, y, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-market-rhubarb-tart-fan", (32, 16), build_rhubarb_tart_fan),
        ("fa-market-bluebell-bonnet-stand", (32, 48), build_bluebell_bonnet_stand),
        ("fa-market-folded-quilt-barrows", (48, 32), build_folded_quilt_barrows),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()