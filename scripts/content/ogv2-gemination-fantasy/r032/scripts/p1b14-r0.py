import math
import os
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
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def rect_fill(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, col)


def rect_box(img, x0, y0, x1, y1, outline_col, fill_col=None):
    if fill_col is not None:
        rect_fill(img, x0, y0, x1, y1, fill_col)
    hline(img, x0, x1, y0, outline_col)
    hline(img, x0, x1, y1, outline_col)
    vline(img, x0, y0, y1, outline_col)
    vline(img, x1, y0, y1, outline_col)


def dist_point_to_seg(px, py, x0, y0, x1, y1):
    dx = x1 - x0
    dy = y1 - y0
    l2 = dx * dx + dy * dy
    if l2 == 0.0:
        return math.hypot(px - x0, py - y0), 0.0
    t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / l2))
    proj_x = x0 + t * dx
    proj_y = y0 + t * dy
    return math.hypot(px - proj_x, py - proj_y), t


def draw_brass_pipe(img, bx, by, tx, ty):
    yel = PAL["yellow"]
    steps = max(abs(int(round(by - ty))), 1)
    for step in range(steps + 1):
        t = step / steps
        y = int(round(by + (ty - by) * t))
        cx = bx + (tx - bx) * t
        x0 = int(math.floor(cx - 1.5))
        put(img, x0, y, yel[0])
        put(img, x0 + 1, y, yel[4] if t < 0.72 else yel[5])
        put(img, x0 + 2, y, yel[2] if t < 0.55 else yel[3])
        put(img, x0 + 3, y, yel[0])

    bx0 = int(math.floor(bx - 1.5))
    hline(img, bx0, bx0 + 3, int(round(by)), yel[0])
    hline(img, bx0 + 1, bx0 + 2, int(round(by)) - 1, yel[2])

    cx_top = int(math.floor(tx - 1.5))
    ty_i = int(round(ty))
    # Flared lily-bell mouth in 3/4 view (5-6px wide bell rim + dark pipe aperture)
    hline(img, cx_top - 1, cx_top + 4, ty_i - 1, yel[0])
    put(img, cx_top - 1, ty_i, yel[0])
    put(img, cx_top, ty_i, yel[5])
    put(img, cx_top + 1, ty_i, yel[0])
    put(img, cx_top + 2, ty_i, yel[1])
    put(img, cx_top + 3, ty_i, yel[4])
    put(img, cx_top + 4, ty_i, yel[0])

    put(img, cx_top - 1, ty_i + 1, yel[0])
    put(img, cx_top, ty_i + 1, yel[5])
    put(img, cx_top + 1, ty_i + 1, yel[5])
    put(img, cx_top + 2, ty_i + 1, yel[4])
    put(img, cx_top + 3, ty_i + 1, yel[2])
    put(img, cx_top + 4, ty_i + 1, yel[0])


def build_lily_bellows_organ():
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    oak = PAL["cedar"]
    yel = PAL["yellow"]
    crm = PAL["cream"]
    ebn = PAL["wood"]
    red = PAL["red"]
    shd = PAL["pavement"]

    # Ground contact shadow (opaque dark pixels only)
    hline(img, 5, 43, 45, shd[0])
    hline(img, 6, 42, 46, shd[1])
    hline(img, 12, 22, 46, shd[0])
    hline(img, 25, 35, 46, shd[0])

    # Upper white-oak cabinet windchest top plane (y=15..20) & front music/stop fascia (y=21..24)
    rect_box(img, 6, 15, 41, 24, oak[0], oak[4])
    # Clear corner chamfers on back of top plane
    img.putpixel((6, 15), (0, 0, 0, 0))
    img.putpixel((41, 15), (0, 0, 0, 0))
    put(img, 7, 15, oak[0])
    put(img, 40, 15, oak[0])
    put(img, 6, 16, oak[0])
    put(img, 41, 16, oak[0])

    # Top plane shading (3/4 view top surface y=16..20)
    rect_fill(img, 7, 16, 40, 19, oak[5])
    hline(img, 7, 26, 16, oak[6])
    hline(img, 7, 32, 20, oak[6])
    hline(img, 33, 40, 20, oak[5])
    vline(img, 7, 16, 20, oak[6])
    vline(img, 40, 16, 20, oak[3])
    # Subtle oak woodgrain & pipe-rack recesses on top deck
    hline(img, 8, 20, 18, oak[2])
    hline(img, 27, 39, 18, oak[2])
    hline(img, 9, 19, 19, oak[4])
    hline(img, 28, 38, 19, oak[4])

    # Central carved white-oak lily crest finial between the two pipe fans
    rect_box(img, 22, 11, 25, 19, oak[0], oak[5])
    hline(img, 23, 24, 10, oak[0])
    put(img, 23, 11, oak[6])
    put(img, 24, 11, oak[5])
    vline(img, 23, 12, 18, oak[6])
    vline(img, 24, 12, 18, oak[4])
    hline(img, 23, 24, 14, yel[4])

    # Two fan-shaped banks of short brass pipes flaring from the white oak cabinet
    # Left fan bank (painter's order: outer pipes first, inner-center front pipe last)
    left_pipes = [
        (8.5, 18, 4.0, 10),
        (18.5, 18, 20.5, 10),
        (11.0, 18, 8.0, 6),
        (16.0, 18, 16.5, 6),
        (13.5, 18, 12.2, 3),
    ]
    for bx, by, tx, ty in left_pipes:
        draw_brass_pipe(img, bx, by, tx, ty)

    # Right fan bank (mirrored geometry, top-left lighting preserved)
    right_pipes = [
        (28.5, 18, 26.5, 10),
        (38.5, 18, 43.0, 10),
        (31.0, 18, 30.5, 6),
        (36.0, 18, 39.0, 6),
        (33.5, 18, 34.8, 3),
    ]
    for bx, by, tx, ty in right_pipes:
        draw_brass_pipe(img, bx, by, tx, ty)

    # Front fascia below windchest top plane (y=21..24)
    hline(img, 7, 40, 21, oak[2])
    rect_fill(img, 7, 22, 40, 24, oak[3])
    vline(img, 7, 21, 24, oak[4])
    vline(img, 40, 21, 24, oak[2])
    # Recessed oak panels + brass stop drawknobs + central music desk
    rect_fill(img, 9, 22, 17, 23, oak[2])
    rect_fill(img, 30, 22, 38, 23, oak[2])
    for kx in (10, 14, 33, 37):
        put(img, kx, 22, yel[5])
        put(img, kx + 1, 22, yel[2])
        put(img, kx, 23, yel[3])
        put(img, kx + 1, 23, yel[0])
    rect_fill(img, 19, 22, 28, 24, oak[4])
    hline(img, 20, 27, 22, oak[5])

    # Protruding 3/4 keydesk: left & right oak cheek blocks + cream manual keys (y=25..32)
    rect_box(img, 4, 25, 43, 32, oak[0], oak[3])
    # Left oak cheek block (x=4..8)
    rect_fill(img, 5, 25, 8, 29, oak[5])
    hline(img, 5, 7, 25, oak[6])
    vline(img, 5, 25, 29, oak[6])
    hline(img, 5, 8, 29, oak[6])
    rect_fill(img, 5, 30, 8, 31, oak[4])
    vline(img, 8, 25, 31, oak[0])

    # Right oak cheek block (x=39..43)
    rect_fill(img, 39, 25, 42, 29, oak[4])
    hline(img, 40, 42, 29, oak[5])
    rect_fill(img, 39, 30, 42, 31, oak[2])
    vline(img, 39, 25, 31, oak[0])

    # Cream keys (x=9..38, y=25..31)
    hline(img, 9, 38, 25, crm[0])
    rect_fill(img, 9, 26, 38, 29, crm[5])
    hline(img, 9, 38, 29, crm[6])
    hline(img, 9, 38, 30, crm[3])
    hline(img, 9, 38, 31, crm[0])

    # Natural key dividers every 3px -> 10 crisp 2px-wide cream keys
    for kx in range(11, 38, 3):
        vline(img, kx, 26, 29, crm[2])
        put(img, kx, 30, crm[1])

    # Dark wood sharp/accidental keys at the back of the manual in 2-3 organ groupings
    for sx in (11, 14, 20, 23, 26, 32, 35):
        vline(img, sx, 26, 28, ebn[0])
        vline(img, sx + 1, 26, 28, ebn[0])
        put(img, sx, 26, ebn[3])
        put(img, sx, 27, ebn[2])

    # Lower white oak cabinet body (y=33..44, x=5..42)
    rect_box(img, 5, 33, 42, 44, oak[0], oak[2])
    # Left solid oak pilaster & stepped plinth foot (x=5..10)
    rect_fill(img, 6, 33, 10, 43, oak[4])
    vline(img, 6, 33, 43, oak[5])
    vline(img, 10, 33, 43, oak[2])
    vline(img, 11, 33, 43, oak[0])
    rect_box(img, 4, 41, 11, 44, oak[0], oak[4])
    hline(img, 5, 10, 41, oak[6])
    hline(img, 5, 10, 42, oak[5])

    # Right solid oak pilaster & stepped plinth foot (x=37..42)
    rect_fill(img, 37, 33, 41, 43, oak[3])
    vline(img, 37, 33, 43, oak[4])
    vline(img, 41, 33, 43, oak[2])
    vline(img, 36, 33, 43, oak[0])
    rect_box(img, 36, 41, 43, 44, oak[0], oak[3])
    hline(img, 37, 42, 41, oak[5])
    hline(img, 37, 42, 42, oak[3])

    # Recessed central bellows knee-bay (x=12..35, y=33..43)
    hline(img, 12, 35, 33, oak[1])
    hline(img, 12, 35, 34, oak[1])
    for ry in range(35, 41):
        hline(img, 12, 35, ry, oak[3] if ry % 2 == 1 else oak[1])
    hline(img, 12, 35, 41, oak[4])
    hline(img, 12, 35, 42, oak[3])
    hline(img, 12, 35, 43, oak[2])

    # Pair of broad red foot pedals jutting forward in 3/4 view (y=37..45)
    for px0, px1, is_left in ((12, 22, True), (25, 35, False)):
        rect_box(img, px0, 37, px1, 45, red[0], red[3])
        # Slanted 3/4 top pedal surface (y=38..42)
        top_main = red[4] if is_left else red[3]
        rect_fill(img, px0 + 1, 38, px1 - 1, 42, top_main)
        hline(img, px0 + 1, px1 - 2, 38, red[5] if is_left else red[4])
        vline(img, px0 + 1, 38, 42, red[5])
        hline(img, px0 + 1, px1 - 1, 42, red[5] if is_left else red[4])
        vline(img, px1 - 1, 38, 42, red[2])
        # Grip tread ribs across broad pedal top
        for tx in range(px0 + 2, px1 - 1, 2):
            put(img, tx, 39, red[2])
            put(img, tx, 41, red[2])
        # Front vertical thickness of foot pedal (y=43..44)
        hline(img, px0 + 1, px1 - 1, 43, red[2])
        hline(img, px0 + 1, px1 - 1, 44, red[1])
        put(img, px0 + 1, 43, red[3])

    return img


def build_pilgrim_shell_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    lim = PAL["concrete"]
    shd = PAL["pavement"]

    # Ground contact shadow under the two solid feet
    hline(img, 5, 12, 29, shd[0])
    hline(img, 6, 12, 30, shd[1])
    hline(img, 20, 27, 29, shd[0])
    hline(img, 20, 26, 30, shd[1])

    # Scallop-shell backrest with FIVE blunt lobes radiating from hinge (15.5, 15.0)
    hinge_x, hinge_y = 15.5, 15.0
    lobes = [
        (6.0, 10.2, 2.55),   # Lobe 1: far left
        (10.0, 5.6, 2.55),   # Lobe 2: upper-left
        (15.5, 4.0, 2.65),   # Lobe 3: center top
        (21.0, 5.6, 2.55),   # Lobe 4: upper-right
        (25.0, 10.2, 2.55),  # Lobe 5: far right
    ]

    shell_mask = set()
    lobe_owner = {}
    for y in range(1, 17):
        for x in range(2, 30):
            best_score = 999.0
            best_idx = -1
            for idx, (lx, ly, lr) in enumerate(lobes):
                d, t = dist_point_to_seg(x, y, hinge_x, hinge_y, lx, ly)
                rad = 2.0 + (lr - 2.0) * (t ** 0.7)
                # Flatten extreme tip slightly so lobes read distinctly blunt
                tip_dx = x - lx
                tip_dy = y - ly
                ray_len = math.hypot(lx - hinge_x, ly - hinge_y)
                ux = (lx - hinge_x) / ray_len
                uy = (ly - hinge_y) / ray_len
                along = tip_dx * ux + tip_dy * uy
                if along > lr * 0.72:
                    d += (along - lr * 0.72) * 1.4
                score = d - rad
                if score < best_score:
                    best_score = score
                    best_idx = idx
            if best_score <= 0.0:
                shell_mask.add((x, y))
                lobe_owner[(x, y)] = best_idx

    # Carve 2px crisp outer valley notches between adjacent blunt lobes so all 5 count clearly at 1x
    valley_rays = [-42.0, -14.0, 14.0, 42.0]
    flute_pixels = set()
    for ang_deg in valley_rays:
        rad = math.radians(ang_deg)
        vx = math.sin(rad)
        vy = -math.cos(rad)
        for r_step in range(10, 15):
            nx = int(round(hinge_x + vx * r_step))
            ny = int(round(hinge_y + vy * r_step))
            shell_mask.discard((nx, ny))
        for r_step in range(3, 10):
            fx = int(round(hinge_x + vx * r_step))
            fy = int(round(hinge_y + vy * r_step))
            flute_pixels.add((fx, fy))

    # Render scallop-shell back with 3/4 top rim thickness & concave radial flutes
    for (x, y) in sorted(shell_mask):
        is_edge = any(
            (nx, ny) not in shell_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put(img, x, y, lim[0])
            continue

        # Check distance from top boundary for 3/4 stone crest bevel
        top_thick = ((x, y - 1) not in shell_mask) or ((x, y - 2) not in shell_mask)
        owner = lobe_owner.get((x, y), 2)
        if top_thick:
            col = lim[6] if x <= 18 else lim[5]
        else:
            if (x, y) in flute_pixels:
                col = lim[2] if x >= 15 else lim[3]
            elif (x - 1, y) in flute_pixels:
                col = lim[6] if x <= 19 else lim[5]
            else:
                if owner in (0, 1):
                    col = lim[5] if y < 11 else lim[4]
                elif owner == 2:
                    col = lim[5] if x <= 15 else lim[4]
                else:
                    col = lim[4] if x <= 21 else lim[3]
        put(img, x, y, col)

    # Shallow dished limestone seat in 3/4 top-down view (y=14..23, x=4..27)
    seat_mask = set()
    for y in range(14, 24):
        for x in range(3, 29):
            # Rounded trapezoid/elliptical horizontal seat slab + front stone apron
            nx = (x - 15.5) / 12.2
            ny = (y - 18.0) / 4.3 if y <= 20 else (y - 18.2) / 5.2
            if nx * nx + ny * ny <= 1.0:
                seat_mask.add((x, y))

    for (x, y) in sorted(seat_mask):
        is_left_foot = 5 <= x <= 11 and y >= 22
        is_right_foot = 20 <= x <= 26 and y >= 22
        is_edge = any(
            (nx, ny) not in seat_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge and not (y == 14 and (x, y) in shell_mask) and not is_left_foot and not is_right_foot:
            if y == 14 and (x, 13) in shell_mask:
                put(img, x, y, lim[2])
            else:
                put(img, x, y, lim[0])
            continue

        # Front vertical apron thickness of seat (y=21..22)
        if y >= 21:
            if x < 11:
                col = lim[4] if y == 21 else lim[3]
            elif x <= 20:
                col = lim[3] if y == 21 else lim[2]
            else:
                col = lim[2] if y == 21 else lim[1]
            put(img, x, y, col)
            continue

        # Seat top horizontal plane (y=14..20) with shallow dished center
        dx = (x - 15.5) / 8.8
        dy = (y - 17.2) / 2.35
        dish_r2 = dx * dx + dy * dy
        if dish_r2 <= 1.0:
            # Concave dish shading: top-left inner slope shaded, bottom-right inner slope bright
            slope_light = dx * 0.55 + dy * 0.75
            if slope_light < -0.32:
                col = lim[2]
            elif slope_light < 0.08:
                col = lim[3]
            elif slope_light < 0.42:
                col = lim[4]
            elif slope_light < 0.74:
                col = lim[5]
            else:
                col = lim[6]
        else:
            # Raised flat outer rim of the limestone seat
            if y >= 19 and x <= 19:
                col = lim[6]
            elif x <= 10:
                col = lim[6]
            elif x <= 21:
                col = lim[5]
            else:
                col = lim[4]
        put(img, x, y, col)

    # Crisp hinge crease where shell backrest meets back of seat rim
    hline(img, 7, 24, 14, lim[2])
    hline(img, 9, 15, 14, lim[3])

    # Two solid limestone feet visible below (left x=5..11, right x=20..26, y=22..28)
    # Left solid foot
    rect_box(img, 5, 22, 11, 28, lim[0], lim[3])
    hline(img, 6, 10, 22, lim[3])
    vline(img, 6, 23, 27, lim[5])
    vline(img, 7, 23, 27, lim[4])
    vline(img, 8, 23, 27, lim[4])
    vline(img, 9, 23, 27, lim[3])
    vline(img, 10, 23, 27, lim[2])
    # 3/4 stepped toe chamfer on left foot
    hline(img, 6, 9, 26, lim[6])
    put(img, 10, 26, lim[4])
    hline(img, 6, 8, 27, lim[4])
    hline(img, 9, 10, 27, lim[3])

    # Right solid foot
    rect_box(img, 20, 22, 26, 28, lim[0], lim[2])
    hline(img, 21, 25, 22, lim[2])
    vline(img, 21, 23, 27, lim[4])
    vline(img, 22, 23, 27, lim[3])
    vline(img, 23, 23, 27, lim[3])
    vline(img, 24, 23, 27, lim[2])
    vline(img, 25, 23, 27, lim[1])
    # 3/4 stepped toe chamfer on right foot
    hline(img, 21, 24, 26, lim[5])
    put(img, 25, 26, lim[3])
    hline(img, 21, 23, 27, lim[3])
    hline(img, 24, 25, 27, lim[2])

    # Carved under-seat arch shadow between the two solid feet
    hline(img, 12, 19, 23, lim[0])
    put(img, 12, 24, lim[0])
    put(img, 19, 24, lim[0])
    hline(img, 13, 18, 24, shd[0])

    return img


def build_paired_pour_bowls():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    stn = PAL["brick"]
    blu = PAL["blue"]
    wht = PAL["white"]
    shd = PAL["pavement"]

    # Ground contact shadow under the low red stone base
    hline(img, 4, 44, 29, shd[0])
    hline(img, 5, 43, 30, shd[1])
    put(img, 45, 28, shd[1])
    put(img, 44, 28, shd[0])

    # One low red stone base spanning both vessels (x=2..44, y=18..28)
    base_mask = set()
    for y in range(18, 29):
        for x in range(2, 45):
            if y == 18 and (x < 5 or x > 41):
                continue
            if y == 19 and (x < 3 or x > 43):
                continue
            if y == 28 and (x < 4 or x > 43):
                continue
            base_mask.add((x, y))

    for (x, y) in sorted(base_mask):
        is_edge = any(
            (nx, ny) not in base_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put(img, x, y, stn[0])
            continue

        # Top horizontal 3/4 plane of red stone plinth (y=19..24)
        if y <= 24:
            if y == 24:
                col = stn[6] if x <= 28 else stn[5]
            elif x <= 5:
                col = stn[6]
            elif x <= 24 and y <= 21:
                col = stn[5]
            elif x >= 38:
                col = stn[3]
            else:
                col = stn[4]
        else:
            # Front vertical carved red stone face (y=25..27)
            if y == 25:
                col = stn[4] if x <= 12 else (stn[3] if x <= 35 else stn[2])
            elif y == 26:
                col = stn[3] if x <= 14 else (stn[2] if x <= 36 else stn[1])
            else:
                col = stn[2] if x <= 12 else stn[1]
        put(img, x, y, col)

    # Carved ashlar stone joints & chisel texture on the low red stone base
    for jx in (16, 31):
        vline(img, jx, 25, 27, stn[1])
        vline(img, jx + 1, 25, 26, stn[4] if jx == 16 else stn[3])
    hline(img, 6, 40, 19, stn[3])
    put(img, 9, 23, stn[5])
    put(img, 22, 23, stn[3])
    put(img, 39, 21, stn[2])

    # Fixed stone mounting sockets & cast shadows on the red stone top plane
    # Left tilted collar socket + shadow for tall blue bowl
    rect_fill(img, 14, 20, 21, 22, stn[1])
    hline(img, 7, 13, 22, stn[5])
    hline(img, 14, 19, 22, stn[2])
    put(img, 7, 21, stn[6])
    # Right recessed collar socket + shadow for lower white bowl
    rect_fill(img, 28, 21, 42, 23, stn[1])
    hline(img, 25, 32, 23, stn[5])
    hline(img, 33, 40, 23, stn[2])

    # Lower white bowl fixed to the right half of the red stone base (x=23..42, y=11..22)
    w_cx, w_cy = 32.8, 14.2
    w_rx, w_ry = 9.6, 3.2
    white_mask = set()
    for y in range(10, 23):
        for x in range(22, 44):
            # Top ellipse
            dx_top = (x - w_cx) / w_rx
            dy_top = (y - w_cy) / w_ry
            in_top = (dx_top * dx_top + dy_top * dy_top) <= 1.0
            # Lower curved bowl belly down to fixed foot at y=22
            in_belly = False
            if 14 <= y <= 22:
                t = (y - 14.0) / 8.0
                half_w = w_rx * math.sqrt(max(0.0, 1.0 - 0.52 * (t ** 1.35)))
                if y == 22:
                    half_w = 6.8  # Fixed base ring collar
                if abs(x - w_cx) <= half_w:
                    in_belly = True
            if in_top or in_belly:
                white_mask.add((x, y))

    for (x, y) in sorted(white_mask):
        is_edge = any(
            (nx, ny) not in white_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put(img, x, y, wht[0])
            continue

        dx_in = (x - w_cx) / 7.7
        dy_in = (y - w_cy) / 2.1
        in_hollow = (dx_in * dx_in + dy_in * dy_in) <= 1.0
        on_rim = ((x - w_cx) / w_rx) ** 2 + ((y - w_cy) / w_ry) ** 2 <= 1.05 and y <= 17

        if in_hollow:
            # Concave white bowl interior + shadow cast by overhanging blue bowl on left
            if x <= 28:
                col = wht[1] if y <= 14 else wht[2]
            else:
                slope = dx_in * 0.55 + dy_in * 0.75
                if slope < -0.25:
                    col = wht[2]
                elif slope < 0.15:
                    col = wht[3]
                elif slope < 0.50:
                    col = wht[4]
                elif slope < 0.78:
                    col = wht[5]
                else:
                    col = wht[6]
        elif on_rim:
            if x <= 27:
                col = wht[3]
            elif x <= 37 and y >= 15:
                col = wht[6]
            elif x <= 36:
                col = wht[5]
            else:
                col = wht[4]
        else:
            # Exterior curved belly of lower white bowl
            rel_x = (x - w_cx) / w_rx
            if y == 21:
                col = wht[3] if rel_x < -0.1 else (wht[2] if rel_x < 0.35 else wht[1])
            elif rel_x < -0.35:
                col = wht[6] if y <= 19 else wht[5]
            elif rel_x < 0.08:
                col = wht[5]
            elif rel_x < 0.45:
                col = wht[4]
            elif rel_x < 0.72:
                col = wht[3]
            else:
                col = wht[2]
        put(img, x, y, col)

    # Tall blue bowl fixed to left side of red stone base, tipping right over the lower white bowl
    b_cx, b_cy = 14.8, 6.6
    b_rx, b_ry = 9.4, 3.5
    tilt = math.radians(19.0)
    cos_t = math.cos(tilt)
    sin_t = math.sin(tilt)

    def to_rim_uv(px, py):
        dx = px - b_cx
        dy = py - b_cy
        u = dx * cos_t + dy * sin_t
        v = -dx * sin_t + dy * cos_t
        return u, v

    blue_mask = set()
    for y in range(2, 22):
        for x in range(4, 28):
            u, v = to_rim_uv(x, y)
            in_rim = (u / b_rx) ** 2 + (v / b_ry) ** 2 <= 1.0

            # Tall tilted vessel body sweeping down to fixed red-stone socket at (x=8..18, y=21)
            in_body = False
            if 5 <= y <= 21:
                # Left wall from (5.6, 5) curving out to (5.0, 11) then in to (8.0, 21)
                if y <= 11:
                    wt = (y - 5.0) / 6.0
                    x_left = 5.7 - 0.8 * math.sin(wt * math.pi * 0.7)
                else:
                    wt = (y - 11.0) / 10.0
                    x_left = 5.1 + 3.1 * (wt ** 1.35)

                # Right leaning wall from overhanging rim (23.8, 10) down to foot (18.2, 21)
                if y >= 9:
                    rt = (y - 9.0) / 12.0
                    x_right = 24.0 - 5.8 * (rt ** 1.05)
                else:
                    x_right = b_cx + 4.0

                # Below rim centerline only
                rim_mid_y = b_cy + (x - b_cx) * math.tan(tilt)
                if y >= rim_mid_y - 0.5 and x_left <= x <= x_right:
                    in_body = True

                # Flared ceramic base ring fixed into the red stone base at y=20..21
                if y in (20, 21) and 8 <= x <= 18:
                    in_body = True

            if in_rim or in_body:
                blue_mask.add((x, y))

    # Add protruding overhanging notched pouring lip at the lower-right tip of tilted rim (x=22..27, y=8..12)
    spout_pixels = [
        (23, 8), (24, 8), (25, 8), (26, 8),
        (23, 9), (24, 9), (25, 9), (26, 9), (27, 9),
        (23, 10), (24, 10), (25, 10), (26, 10),
        (22, 11), (23, 11), (24, 11), (25, 11), (26, 11), (27, 11),
        (22, 12), (23, 12), (24, 12), (25, 12), (26, 12),
    ]
    for sp in spout_pixels:
        blue_mask.add(sp)

    for (x, y) in sorted(blue_mask):
        is_edge = any(
            (nx, ny) not in blue_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put(img, x, y, blu[0])
            continue

        u, v = to_rim_uv(x, y)
        in_hollow = (u / 7.5) ** 2 + (v / 2.1) ** 2 <= 1.0
        in_rim_band = (u / b_rx) ** 2 + (v / b_ry) ** 2 <= 1.06

        if in_hollow:
            # Tilted concave blue bowl interior
            slope = (u / 7.5) * 0.55 + (v / 2.1) * 0.75
            if v < -1.25:
                col = blu[0]
            elif slope < -0.15:
                col = blu[1]
            elif slope < 0.28:
                col = blu[2]
            elif slope < 0.68:
                col = blu[3]
            else:
                col = blu[4]
        elif in_rim_band:
            if v > 0.5 or u < -3.0:
                col = blu[5]
            else:
                col = blu[4]
        else:
            # Tall tilted exterior belly shading + tilted decorative temple band
            band_dist = abs(v - 4.8)
            if y == 20 and 9 <= x <= 17:
                col = blu[4] if x <= 11 else (blu[3] if x <= 14 else blu[2])
            elif x <= 8 and 8 <= y <= 15:
                col = blu[5]
            elif x <= 12:
                col = blu[5] if band_dist < 0.55 else blu[4]
            elif x <= 16:
                col = blu[4] if band_dist < 0.55 else blu[3]
            elif x <= 19:
                col = blu[2]
            else:
                col = blu[1]
        put(img, x, y, col)

    # Hand-sculpt the overhanging notched pouring lip (x=21..27, y=8..12) so the V-notch reads unmistakably
    # Upper spout cheek
    put(img, 23, 8, blu[4])
    put(img, 24, 8, blu[5])
    put(img, 25, 8, blu[5])
    put(img, 26, 8, blu[0])
    put(img, 27, 9, blu[0])
    # Open dark V-notch channel slicing right across the bright pouring rim
    put(img, 21, 9, blu[1])
    put(img, 22, 9, blu[1])
    put(img, 23, 9, blu[1])
    put(img, 24, 9, blu[2])
    put(img, 25, 9, blu[1])
    put(img, 26, 9, blu[2])
    put(img, 22, 10, blu[2])
    put(img, 23, 10, blu[1])
    put(img, 24, 10, blu[1])
    put(img, 25, 10, blu[1])
    put(img, 26, 10, blu[0])
    # Front lit spout cheek & crisp overhanging dark outline above the white bowl
    put(img, 21, 10, blu[5])
    put(img, 22, 11, blu[5])
    put(img, 23, 11, blu[5])
    put(img, 24, 11, blu[5])
    put(img, 25, 11, blu[5])
    put(img, 26, 11, blu[4])
    put(img, 27, 11, blu[0])
    for sx in range(22, 27):
        put(img, sx, 12, blu[0])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    random.seed(1634)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    # Confirm ImageDraw availability per contract while keeping zero anti-aliasing
    _ = ImageDraw

    specs = [
        ("fa-temple-lily-bellows-organ", (48, 48), build_lily_bellows_organ),
        ("fa-temple-pilgrim-shell-seat", (32, 32), build_pilgrim_shell_seat),
        ("fa-temple-paired-pour-bowls", (48, 32), build_paired_pour_bowls),
    ]

    for sprite_id, expected_size, builder in specs:
        img = builder()
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()