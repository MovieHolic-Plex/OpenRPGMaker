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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def dist_to_seg(px, py, x1, y1, x2, y2):
    vx, vy = x2 - x1, y2 - y1
    wx, wy = px - x1, py - y1
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(px - x1, py - y1), 0.0
    t = clamp((wx * vx + wy * vy) / l2, 0.0, 1.0)
    proj_x = x1 + t * vx
    proj_y = y1 + t * vy
    return math.hypot(px - proj_x, py - proj_y), t


def is_mask_border(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def draw_twig(img, x1, y1, x2, y2, radius, shaded_back=False, stubs=None):
    w, h = img.size
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    mask = set()
    for y in range(h):
        for x in range(w):
            d, _ = dist_to_seg(x, y, x1, y1, x2, y2)
            if d <= radius:
                mask.add((x, y))
            if stubs:
                for sx1, sy1, sx2, sy2, sr in stubs:
                    sd, _ = dist_to_seg(x, y, sx1, sy1, sx2, sy2)
                    if sd <= sr:
                        mask.add((x, y))

    vx, vy = x2 - x1, y2 - y1
    vlen = math.hypot(vx, vy) or 1.0
    # Normal pointing toward top-left light (-0.7, -0.7)
    nx1, ny1 = -vy / vlen, vx / vlen
    if nx1 * (-0.7) + ny1 * (-0.7) < 0:
        nx1, ny1 = -nx1, -ny1

    for (x, y) in mask:
        if is_mask_border(mask, x, y, w, h):
            put(img, x, y, wood[0])
        else:
            _, t = dist_to_seg(x, y, x1, y1, x2, y2)
            cx = x1 + t * vx
            cy = y1 + t * vy
            off = (x - cx) * nx1 + (y - cy) * ny1
            if shaded_back:
                idx = 4 if off > 0.25 else (3 if off > -0.25 else 2)
                if 0.35 < t < 0.65:
                    idx = max(1, idx - 1)
            else:
                idx = 6 if off > 0.45 else (5 if off > 0.0 else (4 if off > -0.45 else 2))
                if x > 18:
                    idx = max(2, idx - 1)
            put(img, x, y, wood[idx])

    # Cut wood end grain dot on bottom foot
    fx, fy = int(round(x2)), int(round(y2))
    if (fx, fy - 1) in mask and not is_mask_border(mask, fx, fy - 1, w, h):
        put(img, fx, fy - 1, cedar[3 if shaded_back else 5])


def draw_leaf_paper_fan_chair():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ink = PAL["ink"]
    foliage = PAL["foliage"]
    pink = PAL["pink"]
    rooftile = PAL["rooftile"]
    wood = PAL["wood"]
    straw = PAL["straw"]

    # 1. Soft contact shadow on ground (opaque dark ramp pixels)
    for y in range(26, 31):
        for x in range(4, 28):
            d_main = ((x - 15.5) / 11.2) ** 2 + ((y - 28.2) / 2.2) ** 2
            d_fl = ((x - 8.0) / 3.0) ** 2 + ((y - 29.0) / 1.4) ** 2
            d_fr = ((x - 23.0) / 3.0) ** 2 + ((y - 29.0) / 1.4) ** 2
            d_bl = ((x - 6.0) / 2.4) ** 2 + ((y - 27.2) / 1.2) ** 2
            d_br = ((x - 25.0) / 2.4) ** 2 + ((y - 27.2) / 1.2) ** 2
            d = min(d_main, d_fl, d_fr, d_bl, d_br)
            if d <= 0.55:
                put(img, x, y, ink[0])
            elif d <= 1.0:
                put(img, x, y, ink[1])

    # 2. Back twig legs tucked under rear corners for 3/4 depth
    draw_twig(img, 7.5, 20.0, 6.0, 27.0, 1.5, shaded_back=True)
    draw_twig(img, 23.5, 20.0, 25.0, 27.0, 1.5, shaded_back=True)

    # 3. Semicircular pleated lime leaf fan back (y=2..17, x=3..28)
    fan_mask = set()
    fan_info = {}
    cx, cy = 15.5, 16.8
    pleat_step = math.radians(23.5)
    max_ang = math.radians(85.0)

    for y in range(1, 18):
        for x in range(2, 30):
            dx = x - cx
            dy = cy - y
            if dy < -0.5:
                continue
            r = math.hypot(dx * 0.97, dy)
            theta = math.atan2(dx * 0.97, max(0.2, dy))
            if abs(theta) > max_ang:
                continue
            # Slight single-leaf pointed apex at top-center
            tip = 1.35 * max(0.0, 1.0 - abs(theta) / 0.30)
            u = theta / pleat_step
            frac = u - math.floor(u)
            tri = 1.0 - 4.0 * abs(frac - 0.5)  # +1 ridge, -1 valley
            r_outer = 12.65 + tip + 0.85 * tri
            if r <= r_outer:
                fan_mask.add((x, y))
                fan_info[(x, y)] = (r, r_outer, theta, frac, tri)

    for (x, y) in fan_mask:
        if is_mask_border(fan_mask, x, y, w, h):
            put(img, x, y, foliage[0])
            continue
        r, r_outer, theta, frac, tri = fan_info[(x, y)]
        # 3/4 top-down visible folded upper rim bevel
        is_top_bevel = (r >= r_outer - 1.75) and (abs(theta) < math.radians(77.0))

        if r < 4.2:
            # Gathered leaf base behind seat
            idx = 4 if theta < -0.15 else (3 if theta < 0.35 else 2)
        else:
            # Left-facing pleat slope catches top-left light; right-facing slope is shaded
            if frac >= 0.5:
                idx = 6 if (frac > 0.82 or is_top_bevel) else 5
            else:
                idx = 2 if frac > 0.34 else 3
                if is_top_bevel:
                    idx = min(6, idx + 2)

            # Global top-left to bottom-right curvature shading
            if theta > 0.62:
                idx = max(1, idx - 1)
            elif theta < -0.55 and frac < 0.5:
                idx = min(5, idx + 1)

        # Central leaf midrib highlight along apex
        if abs(x - 15.5) <= 0.6 and y >= 3 and y <= 14:
            idx = 6 if x <= 15 else 5

        put(img, x, y, foliage[clamp(idx, 1, 6)])

    # 4. Rustic wooden under-seat support rail (y=19..22)
    rail_mask = set()
    for y in range(18, 24):
        for x in range(5, 27):
            d = ((x - 15.5) / 10.2) ** 2 + ((y - 19.6) / 3.4) ** 2
            if d <= 1.0:
                rail_mask.add((x, y))
    for (x, y) in rail_mask:
        if is_mask_border(rail_mask, x, y, w, h):
            put(img, x, y, wood[0])
        else:
            idx = 4 if x < 13 else (3 if x < 19 else 2)
            put(img, x, y, wood[idx])

    # 5. Flat plum-colored seat with clear 3/4 top plane (y=13..22)
    seat_top = set()
    seat_all = set()
    for y in range(13, 23):
        for x in range(5, 27):
            # Flat oval-D top surface (7-8px visible vertical depth)
            dt = ((x - 15.5) / 10.6) ** 2 + ((y - 16.8) / 3.6) ** 2
            db = ((x - 15.5) / 10.6) ** 2 + ((y - 18.4) / 3.6) ** 2
            in_mid = (abs(x - 15.5) <= 10.6) and (16.8 <= y <= 18.4)
            if dt <= 1.0:
                seat_top.add((x, y))
                seat_all.add((x, y))
            elif db <= 1.0 or in_mid:
                seat_all.add((x, y))

    for (x, y) in seat_all:
        if is_mask_border(seat_all, x, y, w, h):
            put(img, x, y, pink[0])
            continue
        if (x, y) in seat_top and (x, y + 1) in seat_top:
            # Horizontal top plane of the flat plum seat
            if y <= 14:
                # Subtle contact shadow from leaf fan back
                col = pink[1]
            else:
                if x < 13 and y <= 17:
                    col = pink[3]
                elif x > 20 and y >= 17:
                    col = pink[1]
                else:
                    col = pink[2]
                # Front-left top bevel catching top-left light
                if (x, y + 2) not in seat_top and x < 18:
                    col = pink[4] if x < 13 else pink[3]
            put(img, x, y, col)
        else:
            # Front 2px vertical edge of the flat plum cushion
            if x < 11:
                col = pink[2]
            elif x < 19:
                col = pink[1]
            else:
                col = rooftile[1]
            put(img, x, y, col)

    # Subtle woven/tufted seat top detail on flat plum surface
    for tx, ty in ((11, 17), (15, 17), (20, 17)):
        put(img, tx, ty, pink[1])
        put(img, tx + 1, ty, pink[3] if tx < 18 else pink[2])

    # 6. Chunky crossed twig legs visible at the front (y=21..29)
    # Back-crossing front twig (top-right to bottom-left) with little twig knot stub
    draw_twig(
        img,
        23.0,
        21.8,
        8.0,
        28.8,
        1.82,
        shaded_back=True,
        stubs=[(20.5, 23.0, 24.2, 23.8, 1.15)],
    )
    # Front-crossing twig (top-left to bottom-right) passing cleanly over the X
    draw_twig(
        img,
        8.0,
        21.8,
        23.0,
        28.8,
        1.82,
        shaded_back=False,
        stubs=[(10.5, 23.0, 6.8, 23.8, 1.15)],
    )

    # Rustic twine lashing at the front X-intersection (x=14..17, y=24..26)
    put(img, 15, 24, straw[4])
    put(img, 16, 24, straw[3])
    put(img, 15, 25, straw[3])
    put(img, 16, 25, straw[2])
    put(img, 15, 26, straw[1])

    return img


def pear_half_width(y):
    # Smooth pear profile: narrow upper neck (y=5..16), plump round lower belly (y=24..35)
    if y < 4:
        return 0.0
    if y <= 9:
        t = (y - 4.0) / 5.0
        return 3.8 + 3.6 * math.sin(t * math.pi * 0.5)
    if y <= 16:
        t = (y - 9.0) / 7.0
        return 7.4 + 0.9 * t
    if y <= 31:
        t = (y - 16.0) / 15.0
        s = t * t * (3.0 - 2.0 * t)
        return 8.3 + 3.4 * s
    if y <= 40:
        t = (y - 31.0) / 9.0
        return 11.7 * math.sqrt(max(0.0, 1.0 - 0.52 * t * t))
    return 0.0


def draw_seedpod_cuckoo_clock():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ink = PAL["ink"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    foliage = PAL["foliage"]
    moss = PAL["moss"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    straw = PAL["straw"]
    orange = PAL["orange"]

    # 1. Soft contact shadow under the broad cut base
    for y in range(42, 47):
        for x in range(1, 31):
            d = ((x - 15.5) / 14.2) ** 2 + ((y - 44.3) / 2.3) ** 2
            if d <= 0.62:
                put(img, x, y, ink[0])
            elif d <= 1.0:
                put(img, x, y, ink[1])

    # 2. Broad cut wooden base in 3/4 top-down view (y=35..45, x=2..29)
    base_top = set()
    base_all = set()
    for y in range(35, 46):
        for x in range(2, 30):
            # Rustic V-cut notch on front-right edge
            notch = (x == 22 and y >= 41)
            dt = ((x - 15.5) / 13.4) ** 2 + ((y - 38.8) / 3.8) ** 2
            db = ((x - 15.5) / 13.4) ** 2 + ((y - 41.6) / 3.8) ** 2
            in_cyl = (abs(x - 15.5) <= 13.4) and (38.8 <= y <= 41.6)
            if not notch:
                if dt <= 1.0:
                    base_top.add((x, y))
                    base_all.add((x, y))
                elif db <= 1.0 or in_cyl:
                    base_all.add((x, y))

    for (x, y) in base_all:
        if is_mask_border(base_all, x, y, w, h):
            put(img, x, y, wood[0])
            continue
        if (x, y) in base_top and (x, y + 1) in base_top:
            # Broad cut wood cross-section top plane with tree rings
            r_ring = math.hypot((x - 15.5) / 12.5, (y - 38.8) / 3.4)
            idx = 5 if x < 14 else (4 if x < 21 else 3)
            if 0.68 <= r_ring <= 0.78:
                idx = max(2, idx - 1)
            if (x, y + 2) not in base_top and x < 18:
                idx = 6 if x < 12 else 5
            # Contact shadow ring where pear clock rests on the cut base
            if ((x - 15.5) / 9.2) ** 2 + ((y - 38.6) / 2.5) ** 2 <= 1.0:
                idx = 2
            put(img, x, y, cedar[idx])
        else:
            # Vertical bark/cut front rim
            idx = 4 if x < 10 else (3 if x < 18 else (2 if x < 24 else 1))
            if x % 3 == 0 and idx > 1:
                idx -= 1
            put(img, x, y, wood[idx])

    # 3. Pear-shaped green seedpod body (y=4..40)
    pod_mask = set()
    for y in range(4, 42):
        hw = pear_half_width(y)
        if hw <= 0:
            continue
        # Curve the bottom front edge in 3/4 view onto the broad base
        for x in range(3, 29):
            dx = abs(x - 15.5)
            if dx <= hw:
                y_bot = 38.4 + 2.2 * math.sqrt(max(0.0, 1.0 - (dx / max(1.0, hw)) ** 2))
                if y <= y_bot:
                    pod_mask.add((x, y))

    for (x, y) in pod_mask:
        if is_mask_border(pod_mask, x, y, w, h):
            put(img, x, y, foliage[0])
            continue
        hw = max(1.0, pear_half_width(y))
        nx = (x - 15.5) / hw  # -1..+1

        # 3/4 top-down upper dome plane (y=4..11)
        d_top_dome = ((x - 15.5) / 6.8) ** 2 + ((y - 7.8) / 3.4) ** 2
        if d_top_dome <= 1.0:
            idx = 6 if (nx < 0.15 and y < 9) else (5 if nx < 0.55 else 4)
        else:
            # Main pear volume lit from top-left
            light = -0.68 * nx - 0.25 * ((y - 22.0) / 18.0)
            if light > 0.36:
                idx = 5
            elif light > 0.02:
                idx = 4
            elif light > -0.32:
                idx = 3
            elif light > -0.58:
                idx = 2
            else:
                idx = 1

            # Specular highlight on upper-left neck & left pear belly swell
            if -0.72 <= nx <= -0.38 and (8 <= y <= 13 or 24 <= y <= 31):
                idx = 6

        # Organic longitudinal seedpod ribs curving down the pear
        for rib_nx in (-0.52, 0.52):
            if abs(nx - rib_nx) < (0.95 / hw) and 8 <= y <= 38:
                if x < 15.5 + rib_nx * hw:
                    idx = min(6, idx + 1)
                else:
                    idx = max(1, idx - 1)

        put(img, x, y, foliage[idx])

    # 4. Calyx star cap & curled woody stem seated inside the 3/4 top dome (y=2..9)
    for sx, sy, scol in (
        (14, 7, moss[3]), (15, 7, moss[4]), (16, 7, moss[3]), (17, 7, moss[2]),
        (13, 8, moss[4]), (14, 8, moss[3]), (15, 8, moss[2]), (16, 8, moss[2]), (17, 8, moss[1]),
        (15, 6, moss[4]), (16, 6, moss[2]),
    ):
        put(img, sx, sy, scol)

    # Curled stem rising from center of top dome (15,6) up-right to (19,3)
    stem_pts = [
        (15, 6, wood[4]), (16, 6, wood[2]),
        (15, 5, wood[5]), (16, 5, wood[3]), (17, 5, wood[0]),
        (14, 5, wood[0]), (14, 6, wood[0]),
        (15, 4, wood[0]), (16, 4, wood[5]), (17, 4, wood[3]), (18, 4, wood[0]),
        (16, 3, wood[0]), (17, 3, wood[6]), (18, 3, wood[4]), (19, 3, wood[2]), (20, 3, wood[0]),
        (17, 2, wood[0]), (18, 2, wood[0]), (19, 2, wood[0]),
        (19, 4, wood[0]),
    ]
    for sx, sy, scol in stem_pts:
        put(img, sx, sy, scol)

    # 5. Small open cuckoo hatch above the cream dial (y=10..17, centered x=15..16)
    # Recessed wooden arch frame
    for y in range(10, 17):
        for x in range(12, 20):
            if y == 10 and (x == 12 or x == 19):
                continue
            if x == 12 or x == 19 or y == 10:
                put(img, x, y, cedar[4] if (x <= 15 and y <= 12) else cedar[2])
            else:
                put(img, x, y, darkwood[0])

    # Tiny swung-open hatch shutter doors on left (x=10..11) and right (x=20..21)
    for y in range(11, 16):
        put(img, 9, y, wood[0])
        put(img, 10, y, cedar[5] if y == 11 else cedar[4])
        put(img, 11, y, cedar[3] if y > 11 else cedar[5])
        put(img, 20, y, cedar[4] if y == 11 else cedar[2])
        put(img, 21, y, cedar[3] if y == 11 else cedar[1])
        put(img, 22, y, wood[0])
    for x in (10, 11, 20, 21):
        put(img, x, 10, wood[0])
        put(img, x, 16, wood[0])

    # Protruding 3/4 cuckoo perch sill (y=15..17)
    for x in range(12, 20):
        put(img, x, 15, cedar[6] if x < 16 else cedar[5])
        put(img, x, 16, cedar[3] if x < 16 else cedar[2])
        put(img, x, 17, wood[0])

    # Tiny golden cuckoo bird peeking out on the sill
    put(img, 15, 12, yellow[5])
    put(img, 16, 12, yellow[4])
    put(img, 14, 13, orange[4])  # little beak
    put(img, 15, 13, ink[0])     # eye
    put(img, 16, 13, yellow[4])
    put(img, 15, 14, yellow[4])
    put(img, 16, 14, yellow[3])
    put(img, 17, 14, yellow[2])

    # 6. Cream clock dial (y=18..28, x=10..21)
    for y in range(18, 29):
        for x in range(9, 23):
            d = ((x - 15.5) / 6.1) ** 2 + ((y - 23.0) / 5.2) ** 2
            if d <= 1.0:
                d_in = ((x - 15.5) / 4.8) ** 2 + ((y - 23.0) / 4.0) ** 2
                if d > 0.78:
                    put(img, x, y, wood[0])
                elif d_in > 1.0:
                    # Carved wooden bezel ring (top-left shaded recess, bottom-right lit inner lip)
                    bcol = cedar[2] if (x + y < 38) else cedar[5]
                    put(img, x, y, bcol)
                else:
                    # Cream dial face with subtle inner top bezel shadow
                    if y <= 20 and x <= 17:
                        ccol = cream[3]
                    elif x >= 15 and y >= 22:
                        ccol = cream[6]
                    else:
                        ccol = cream[5]
                    put(img, x, y, ccol)

    # Cardinal tick dots & clock hands on cream dial
    for tx, ty in ((15, 20), (19, 23), (15, 26), (12, 23)):
        put(img, tx, ty, cream[1])
    # Minute hand pointing up-right, hour hand pointing left
    for hx, hy in ((16, 22), (17, 21), (18, 20), (14, 23), (13, 23)):
        put(img, hx, hy, wood[0])
    put(img, 15, 23, yellow[3])

    # 7. Lower pendulum alcove & seed-shaped pendulum below (y=29..38)
    alcove = set()
    for y in range(29, 39):
        for x in range(10, 22):
            d = ((x - 15.5) / 5.6) ** 2 + ((y - 33.8) / 4.9) ** 2
            if d <= 1.0 and y <= 38:
                alcove.add((x, y))

    for (x, y) in alcove:
        if is_mask_border(alcove, x, y, w, h):
            # 3/4 visible lit bottom inner lip of the carved seedpod cutout
            if y >= 37 and (x, y + 1) not in alcove:
                put(img, x, y, moss[4] if x < 17 else moss[3])
            else:
                put(img, x, y, foliage[0])
        else:
            if y == 37:
                put(img, x, y, moss[3] if x < 17 else moss[2])
            else:
                put(img, x, y, darkwood[0] if y < 35 else darkwood[1])

    # Thin pendulum rod
    put(img, 16, 30, straw[3])
    put(img, 16, 31, straw[4])

    # Plump teardrop seed-shaped pendulum bob (x=13..19, y=31..37, slightly swung right)
    seed_mask = set()
    for y in range(31, 38):
        t = (y - 31.0) / 6.0  # 0 at top point, 1 at rounded bottom
        shw = 2.6 * math.sin(math.pow(clamp(t, 0.0, 1.0), 0.72) * math.pi)
        if y == 31:
            shw = 0.6
        for x in range(12, 21):
            if abs(x - 16.0) <= shw:
                seed_mask.add((x, y))

    for (x, y) in seed_mask:
        if is_mask_border(seed_mask, x, y, w, h):
            put(img, x, y, yellow[0])
        else:
            if x <= 15 and y <= 34:
                put(img, x, y, yellow[5])
            elif x <= 16:
                put(img, x, y, yellow[4])
            else:
                put(img, x, y, yellow[3] if y <= 34 else yellow[2])

    return img


def draw_folded_leaf(img, poly_upper, poly_lower, side_bias=0):
    w, h = img.size
    foliage = PAL["foliage"]

    tmp_u = Image.new("L", (w, h), 0)
    ImageDraw.Draw(tmp_u).polygon(poly_upper, fill=255)
    tmp_l = Image.new("L", (w, h), 0)
    ImageDraw.Draw(tmp_l).polygon(poly_lower, fill=255)

    mask_u = {(x, y) for y in range(h) for x in range(w) if tmp_u.getpixel((x, y)) > 0}
    mask_l = {(x, y) for y in range(h) for x in range(w) if tmp_l.getpixel((x, y)) > 0}
    mask_all = mask_u | mask_l

    for (x, y) in mask_all:
        if is_mask_border(mask_all, x, y, w, h):
            put(img, x, y, foliage[0])
            continue
        if (x, y) in mask_u:
            # Bright upward-facing folded leaf plane + crisp highlight along fold crease
            near_fold = (x, y + 1) in mask_l and (x, y + 1) not in mask_u
            idx = (6 if near_fold else 5) + side_bias
            put(img, x, y, foliage[clamp(idx, 2, 6)])
        else:
            # Tucked downward-folded front/under leaf face
            idx = 3 + side_bias if x < 16 else 2 + side_bias
            put(img, x, y, foliage[clamp(idx, 1, 4)])


def draw_strawberry_jam_bath():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ink = PAL["ink"]
    red = PAL["red"]
    maple = PAL["maple"]
    pink = PAL["pink"]
    yellow = PAL["yellow"]
    white = PAL["white"]
    foliage = PAL["foliage"]

    # 1. Grounded contact shadow beneath the three folded supporting leaves
    for y in range(25, 31):
        for x in range(2, 30):
            d_c = ((x - 15.5) / 8.5) ** 2 + ((y - 27.6) / 2.2) ** 2
            d_l = ((x - 6.8) / 4.8) ** 2 + ((y - 27.2) / 1.7) ** 2
            d_r = ((x - 24.2) / 4.8) ** 2 + ((y - 27.2) / 1.7) ** 2
            d_f = ((x - 15.5) / 5.4) ** 2 + ((y - 28.8) / 1.8) ** 2
            d = min(d_c, d_l, d_r, d_f)
            if d <= 0.58:
                put(img, x, y, ink[0])
            elif d <= 1.0:
                put(img, x, y, ink[1])

    # 2. Left & right folded green leaves cradling the strawberry's pointed base
    draw_folded_leaf(
        img,
        poly_upper=[(11, 22), (6, 20), (2, 23), (5, 24), (11, 24)],
        poly_lower=[(2, 23), (2, 26), (7, 27), (12, 26), (11, 24), (5, 24)],
        side_bias=0,
    )
    draw_folded_leaf(
        img,
        poly_upper=[(20, 22), (25, 20), (29, 23), (26, 24), (20, 24)],
        poly_lower=[(29, 23), (29, 26), (24, 27), (19, 26), (20, 24), (26, 24)],
        side_bias=-1,
    )

    # 3. Round hollow red strawberry bathtub body tapering to a pointed base (y=4..26)
    berry_mask = set()
    rim_top_mask = set()
    cavity_mask = set()

    for y in range(4, 28):
        # Round plump strawberry width profile from rim center (y=9.5) down to pointed tip (y=26.5)
        if y <= 11:
            hw_body = 12.6
        else:
            t = clamp((y - 11.0) / 15.6, 0.0, 1.0)
            # Plump heart-berry curve tapering cleanly to a pointed base
            hw_body = 12.6 * math.pow(1.0 - t * t, 0.68) * (1.0 - 0.25 * t)

        for x in range(2, 30):
            d_rim_out = ((x - 15.5) / 12.6) ** 2 + ((y - 9.5) / 5.4) ** 2
            d_rim_in = ((x - 15.5) / 10.2) ** 2 + ((y - 9.6) / 3.9) ** 2

            in_top_ellipse = d_rim_out <= 1.0
            dx = abs(x - 15.5)
            in_lower_berry = (y >= 9.5) and (dx <= hw_body) and (y <= 26)

            if in_top_ellipse or in_lower_berry:
                berry_mask.add((x, y))
                if in_top_ellipse:
                    if d_rim_in <= 1.0:
                        cavity_mask.add((x, y))
                    else:
                        rim_top_mask.add((x, y))

    for (x, y) in berry_mask:
        if is_mask_border(berry_mask, x, y, w, h):
            put(img, x, y, red[0])
            continue

        if (x, y) in cavity_mask:
            # Warm glossy strawberry-jam tinted bath interior just inside the rim
            put(img, x, y, maple[2] if x > 15 else red[2])
            continue

        if (x, y) in rim_top_mask:
            # Cut juicy strawberry rim plane (clearly visible 3/4 top rim)
            d_in_edge = ((x - 15.5) / 10.9) ** 2 + ((y - 9.6) / 4.4) ** 2
            if d_in_edge <= 1.0:
                put(img, x, y, pink[4] if x < 17 else pink[3])
            else:
                put(img, x, y, red[5] if (x < 16 and y > 6) else red[4])
            continue

        # Plump outer red strawberry shading (top-left light)
        t = clamp((y - 11.0) / 15.6, 0.0, 1.0)
        hw = max(1.5, 12.6 * math.pow(1.0 - t * t, 0.68) * (1.0 - 0.25 * t))
        nx = (x - 15.5) / hw
        light = -0.68 * nx - 0.36 * t

        if light > 0.34:
            col = red[4]
        elif light > -0.05:
            col = red[3]
        elif light > -0.38:
            col = red[2]
        else:
            col = red[1]

        # Glossy berry cheek highlight on upper-left swell
        if 5 <= x <= 8 and 13 <= y <= 16 and nx > -0.85:
            col = red[5]

        put(img, x, y, col)

    # Sunken golden strawberry seeds (achenes) across the front berry curve
    seeds = [
        (6, 16), (10, 17), (15, 18), (20, 17), (24, 16),
        (8, 20), (13, 21), (18, 21), (22, 20),
        (11, 23), (16, 24), (19, 23),
    ]
    for sx, sy in seeds:
        if (sx, sy) in berry_mask and not is_mask_border(berry_mask, sx, sy, w, h):
            put(img, sx, sy - 1, red[1] if sx < 20 else red[0])
            put(img, sx, sy, yellow[4] if sx < 19 else yellow[3])

    # 4. Third folded green leaf in front cupping the strawberry's pointed base (y=25..30)
    draw_folded_leaf(
        img,
        poly_upper=[(11, 25), (15, 26), (20, 25), (21, 27), (10, 27)],
        poly_lower=[(10, 27), (21, 27), (18, 29), (15, 30), (13, 29)],
        side_bias=0,
    )
    # Central leaf vein crease on front supporting leaf
    put(img, 15, 27, foliage[6])
    put(img, 15, 28, foliage[2])

    # 5. Fluffy white bath bubbles filling the broad opening (y=2..13, x=5..26)
    bubbles = [
        # Back tall bubble mounds rising above the rear rim
        (11.0, 5.4, 3.1),
        (15.8, 4.8, 3.5),
        (20.5, 5.6, 3.0),
        (7.4, 7.3, 2.5),
        (23.4, 7.6, 2.4),
        # Mid & front overlapping foam spheres filling the broad hollow opening
        (9.5, 9.0, 2.8),
        (14.0, 8.4, 3.1),
        (18.5, 8.6, 2.9),
        (22.2, 9.6, 2.2),
        (6.8, 9.5, 2.0),
        (11.4, 10.9, 2.3),
        (15.8, 11.0, 2.5),
        (19.8, 10.8, 2.1),
        # Tiny foam cluster spilling playfully onto front-left rim
        (10.5, 12.6, 1.5),
    ]

    foam_owner = {}
    foam_mask = set()
    for idx_b, (bx, by, br) in enumerate(bubbles):
        for y in range(1, 16):
            for x in range(4, 28):
                # Keep lower bubbles nestled cleanly inside the strawberry opening
                d_open = ((x - 15.5) / 10.5) ** 2 + ((y - 9.6) / 4.2) ** 2
                if y >= 9 and d_open > 1.06 and idx_b != len(bubbles) - 1:
                    continue
                if math.hypot(x - bx, y - by) <= br:
                    foam_mask.add((x, y))
                    foam_owner[(x, y)] = (idx_b, bx, by, br)

    for (x, y) in foam_mask:
        idx_b, bx, by, br = foam_owner[(x, y)]
        # Outer foam silhouette above the back strawberry rim gets white[0] outline
        above_rim = ((x, y) not in berry_mask)
        ext_border = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in foam_mask and (nx, ny) not in berry_mask:
                ext_border = True
                break

        if ext_border or (above_rim and is_mask_border(foam_mask, x, y, w, h)):
            put(img, x, y, white[0])
            continue

        # Soft crease where an overlapping front bubble meets an older bubble or berry rim
        crease = False
        for nx, ny in ((x - 1, y), (x, y - 1)):
            if (nx, ny) in foam_owner and foam_owner[(nx, ny)][0] < idx_b:
                # Top-left edge of overlapping sphere stays bright, bottom-right casts crease
                pass
        for nx, ny in ((x + 1, y), (x, y + 1)):
            if (nx, ny) in foam_owner and foam_owner[(nx, ny)][0] > idx_b:
                crease = True

        dx = (x - bx) / max(1.0, br)
        dy = (y - by) / max(1.0, br)
        light = -0.65 * dx - 0.65 * dy

        if crease:
            col = white[2]
        elif light > 0.42:
            col = white[6]
        elif light > 0.08:
            col = white[5]
        elif light > -0.28:
            col = white[4]
        elif light > -0.58:
            col = white[3]
        else:
            col = white[2]

        # Subtle shaded seat where foam meets the inner red strawberry rim
        if (x, y + 1) not in foam_mask and y >= 11:
            col = white[2] if x < 18 else white[1]

        put(img, x, y, col)

    # Tiny detached floating bubble hovering at top-right (x=24..27, y=1..4)
    float_b = set()
    for y in range(1, 6):
        for x in range(23, 29):
            if math.hypot(x - 25.5, y - 3.0) <= 1.85:
                float_b.add((x, y))
    for (x, y) in float_b:
        if is_mask_border(float_b, x, y, w, h):
            put(img, x, y, white[0])
        else:
            if x <= 25 and y <= 3:
                put(img, x, y, white[6])
            else:
                put(img, x, y, white[4])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at pixel index {idx} is not in palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image contains no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-leaf-paper-fan-chair", (32, 32), draw_leaf_paper_fan_chair()),
        ("fa-seedpod-cuckoo-clock", (32, 48), draw_seedpod_cuckoo_clock()),
        ("fa-strawberry-jam-bath", (32, 32), draw_strawberry_jam_bath()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()