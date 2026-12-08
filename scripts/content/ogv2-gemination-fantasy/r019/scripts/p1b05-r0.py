import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

RAW_PALETTE = {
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


P = {name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()}
VALID_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in P.values()
    for rgba in cols
}


def put(img, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_pea(img, x0, y0):
    """Draws an oversized 5x6 3D green pea at (x0..x0+4, y0..y0+5)."""
    fol = P["foliage"]
    gleam = P["midori"][7]

    # Top and bottom scalloped outline
    put(img, x0 + 1, y0, fol[1])
    put(img, x0 + 2, y0, fol[0])
    put(img, x0 + 3, y0, fol[0])
    hline(img, x0 + 1, x0 + 3, y0 + 5, fol[0])

    # Left and right outlines
    vline(img, x0, y0 + 1, y0 + 4, fol[0])
    vline(img, x0 + 4, y0 + 1, y0 + 4, fol[0])

    # Spherical interior shading (top-left light source)
    put(img, x0 + 1, y0 + 1, gleam)
    put(img, x0 + 2, y0 + 1, fol[6])
    put(img, x0 + 3, y0 + 1, fol[5])

    put(img, x0 + 1, y0 + 2, fol[6])
    put(img, x0 + 2, y0 + 2, fol[5])
    put(img, x0 + 3, y0 + 2, fol[4])

    put(img, x0 + 1, y0 + 3, fol[5])
    put(img, x0 + 2, y0 + 3, fol[4])
    put(img, x0 + 3, y0 + 3, fol[3])

    put(img, x0 + 1, y0 + 4, fol[3])
    put(img, x0 + 2, y0 + 4, fol[2])
    put(img, x0 + 3, y0 + 4, fol[1])


def draw_peapod_abacus():
    """fa-fairy-peapod-abacus: 32x32 3/4 top-down hazel frame pea abacus."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cha = P["cha"]
    crm = P["cream"]
    asp = P["asphalt"]

    # 1. Soft opaque contact shadow under the broad flat foot
    hline(img, 3, 28, 30, asp[1])
    hline(img, 6, 25, 30, asp[0])
    put(img, 2, 29, asp[1])
    put(img, 29, 29, asp[1])

    # 2. Broad flat foot below (3/4 top-down: deep visible top plane y=21..25 + front face y=26..29)
    hline(img, 3, 28, 21, cha[0])

    # Top plane of broad flat foot
    put(img, 2, 22, cha[0])
    hline(img, 3, 16, 22, cha[6])
    hline(img, 17, 27, 22, cha[5])
    put(img, 28, 22, cha[4])
    put(img, 29, 22, cha[0])

    for y in (23, 24):
        put(img, 1, y, cha[0])
        hline(img, 2, 14, y, cha[6] if y == 23 else cha[5])
        hline(img, 15, 26, y, cha[5] if y == 23 else cha[4])
        hline(img, 27, 29, y, cha[4] if y == 23 else cha[3])
        put(img, 30, y, cha[0])

    # Wood grain & subtle overhead pea shadow on the broad foot top plane
    hline(img, 7, 13, 23, cha[4])
    hline(img, 19, 25, 23, cha[3])
    hline(img, 9, 12, 24, cha[4])
    hline(img, 20, 23, 24, cha[3])

    # Front bevel lip of the foot's top plane
    put(img, 1, 25, cha[0])
    hline(img, 2, 13, 25, cha[7])
    hline(img, 14, 24, 25, cha[6])
    hline(img, 25, 29, 25, cha[5])
    put(img, 30, 25, cha[0])

    # Front vertical face of the broad flat foot (y=26..29)
    put(img, 1, 26, cha[0])
    hline(img, 2, 11, 26, cha[4])
    hline(img, 12, 23, 26, cha[3])
    hline(img, 24, 29, 26, cha[2])
    put(img, 30, 26, cha[0])

    put(img, 1, 27, cha[0])
    hline(img, 2, 9, 27, cha[3])
    hline(img, 10, 21, 27, cha[2])
    hline(img, 22, 29, 27, cha[1])
    put(img, 30, 27, cha[0])
    # Subtle wood grain accent on front face
    hline(img, 6, 9, 27, cha[4])
    hline(img, 15, 18, 27, cha[3])

    put(img, 2, 28, cha[0])
    hline(img, 3, 13, 28, cha[2])
    hline(img, 14, 28, 28, cha[1])
    put(img, 29, 28, cha[0])

    hline(img, 3, 28, 29, cha[0])

    # 3. Upright hazel posts (left x=1..3, right x=28..30, anchored onto top plane of foot at y=23..24)
    vline(img, 1, 3, 23, cha[0])
    vline(img, 2, 4, 13, cha[6])
    vline(img, 2, 14, 23, cha[5])
    vline(img, 3, 6, 22, cha[2])
    put(img, 3, 23, cha[3])
    put(img, 2, 24, cha[3])
    put(img, 3, 24, cha[2])
    put(img, 4, 23, cha[3])

    vline(img, 28, 6, 22, cha[1])
    vline(img, 28, 6, 10, cha[2])
    vline(img, 29, 4, 13, cha[5])
    vline(img, 29, 14, 23, cha[4])
    vline(img, 30, 3, 23, cha[0])
    put(img, 28, 23, cha[2])
    put(img, 28, 24, cha[1])
    put(img, 29, 24, cha[2])

    # Organic hazel corner gussets
    put(img, 4, 6, cha[0])
    put(img, 27, 6, cha[0])
    put(img, 4, 21, cha[2])
    put(img, 27, 21, cha[1])

    # 4. Top hazel beam (3/4 top-down: visible top plane y=1..3 + front face y=4..6)
    hline(img, 3, 28, 1, cha[0])
    # Organic twig-knot crown details
    hline(img, 5, 7, 0, cha[0])
    hline(img, 5, 7, 1, cha[6])

    put(img, 2, 2, cha[0])
    hline(img, 3, 14, 2, cha[7])
    hline(img, 15, 25, 2, cha[6])
    hline(img, 26, 28, 2, cha[5])
    put(img, 29, 2, cha[0])

    put(img, 1, 3, cha[0])
    hline(img, 2, 17, 3, cha[6])
    hline(img, 18, 28, 3, cha[5])
    put(img, 29, 3, cha[4])
    put(img, 30, 3, cha[0])

    # Front face of top hazel beam
    hline(img, 2, 11, 4, cha[5])
    hline(img, 12, 23, 4, cha[4])
    hline(img, 24, 29, 4, cha[3])

    hline(img, 2, 9, 5, cha[4])
    hline(img, 10, 21, 5, cha[3])
    hline(img, 22, 29, 5, cha[2])
    # Hazel knot detail on front face
    put(img, 21, 4, cha[2])
    put(img, 22, 4, cha[5])

    hline(img, 4, 27, 6, cha[0])

    # 5. Two horizontal pale rods spanning x=4..27
    for rod_y in (9, 16):
        # Socket shadow at post walls
        vline(img, 3, rod_y, rod_y + 3, cha[0])
        vline(img, 28, rod_y, rod_y + 3, cha[0])
        hline(img, 4, 27, rod_y, crm[1])
        hline(img, 4, 27, rod_y + 1, crm[6])
        hline(img, 4, 27, rod_y + 2, crm[4])
        hline(img, 4, 27, rod_y + 3, crm[0])

    # 6. Two rows of oversized green peas with a clear 4px pale-rod gap between bead groups
    # Row 1 (y=8..13): 2px exposed rod on left (x=4..5), Group 1 (x=6..14), 4px clear gap (x=15..18), Group 2 (x=19..27)
    draw_pea(img, 6, 8)
    draw_pea(img, 10, 8)
    # Cast shadow from Group 1 onto the pale rod gap
    put(img, 15, 10, crm[3])
    put(img, 15, 11, crm[2])
    draw_pea(img, 19, 8)
    draw_pea(img, 23, 8)

    # Row 2 (y=15..20): Group 1 (x=4..12), 4px clear gap (x=13..16), Group 2 (x=17..25), 2px exposed rod on right (x=26..27)
    draw_pea(img, 4, 15)
    draw_pea(img, 8, 15)
    # Cast shadow from Group 1 onto the pale rod gap
    put(img, 13, 17, crm[3])
    put(img, 13, 18, crm[2])
    draw_pea(img, 17, 15)
    draw_pea(img, 21, 15)
    put(img, 26, 17, crm[3])
    put(img, 26, 18, crm[2])

    return img


def draw_ribbon_cake():
    """fa-fairy-ribbon-cake: 32x32 squat cake on broad violet leaf with pink petals & missing wedge."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = P["ink"]
    con = P["concrete"]
    wht = P["white"]
    rft = P["rooftile"]
    asp = P["asphalt"]
    crm = P["cream"]
    pnk = P["pink"]
    mpl = P["maple"]
    yel = P["yellow"]
    org = P["orange"]

    # 1. Broad violet leaf geometry (x=1..30, y=13..29)
    def in_leaf(x, y):
        # Curved petiole stem on the far left
        if 1 <= x <= 4 and abs(y - (20.0 + 0.3 * (4 - x))) <= 1.1:
            return True
        # Pointed botanical leaf tip on the right
        if 26 <= x <= 30:
            half_h = max(0.0, (30.4 - x) * 0.95)
            if abs(y - 21.0) <= half_h:
                return True
        dx = (x - 15.2) / 13.4
        dy = (y - 21.2) / 7.3
        ang = math.atan2(dy, dx)
        # Gentle scalloped leaf lobes
        lobe = 1.0 + 0.06 * math.cos(5.0 * ang)
        return (dx * dx + dy * dy) <= (lobe * lobe)

    leaf_mask = {(x, y) for y in range(12, 31) for x in range(0, 32) if in_leaf(x, y)}

    # Soft opaque contact shadow beneath the violet leaf
    for (x, y) in leaf_mask:
        for sy, col in ((y + 2, asp[1]), (y + 1, asp[0])):
            if (x, sy) not in leaf_mask and 0 <= sy < 32:
                if col == asp[0] or img.getpixel((x, sy))[3] == 0:
                    put(img, x, sy, col)

    # Fill violet leaf body and outline
    for (x, y) in leaf_mask:
        is_edge = any(
            (x + ox, y + oy) not in leaf_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, ink[0])
        else:
            # Top-left lit lavender-violet shading to deep plum-violet on bottom-right
            light_val = (15.5 - x) * 0.55 + (21.5 - y) * 1.1
            if light_val > 5.5:
                put(img, x, y, wht[1])
            elif light_val > 1.2:
                put(img, x, y, wht[0])
            elif light_val > -3.2:
                put(img, x, y, con[1])
            elif (x + y) % 2 == 0:
                put(img, x, y, rft[1])
            else:
                put(img, x, y, ink[2])

    # Botanical leaf veins (central midrib + diagonal lateral veins)
    for x in range(3, 29):
        vy = round(20.6 + 0.5 * math.sin((x - 3) * 0.2))
        if (x, vy) in leaf_mask and img.getpixel((x, vy)) != ink[0]:
            put(img, x, vy, ink[2])
        if (x, vy - 1) in leaf_mask and img.getpixel((x, vy - 1)) != ink[0]:
            put(img, x, vy - 1, wht[1] if x < 16 else wht[0])

    for vx0, dir_y in ((8, -1), (9, 1), (15, -1), (17, 1), (22, -1), (23, 1)):
        for step in range(1, 6):
            vx = vx0 + step
            vy = 21 + dir_y * step
            if (vx, vy) in leaf_mask and img.getpixel((vx, vy)) != ink[0]:
                put(img, vx, vy, wht[1] if (vx < 14 and dir_y < 0) else ink[2])

    # Under-cake cast shadow on the violet leaf (including inside the missing wedge footprint)
    for y in range(16, 26):
        for x in range(5, 27):
            dx = (x - 15.6) / 10.8
            dy = (y - 20.0) / 4.2
            if dx * dx + dy * dy <= 1.0 and (x, y) in leaf_mask:
                if img.getpixel((x, y)) != ink[0]:
                    put(img, x, y, ink[1])

    # Tiny honey sponge crumbs resting on the violet leaf inside the missing wedge
    put(img, 18, 22, yel[4])
    put(img, 19, 22, org[3])
    put(img, 21, 23, yel[3])

    # 2. Squat cake geometry: top ellipse (cx=15.0, cy=7.5, rx=10.2, ry=3.8), wall height H=12
    cx, cy, rx, ry, H = 15.0, 7.5, 10.2, 3.8, 12
    th1 = math.radians(16.0)   # Right cut angle (~x=24.8, y=8.5)
    th2 = math.radians(110.0)  # Left cut angle (~x=11.5, y=11.1)

    def in_wedge_angle(ang):
        return th1 <= ang <= th2

    # Exterior frosted cylinder wall (pale cream frosting + horizontal pink ribbon wrap)
    for x in range(5, 26):
        norm_x = (x - cx) / rx
        if abs(norm_x) > 1.0:
            continue
        # Front-facing rim y at this x
        y_front = cy + ry * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))
        ang_front = math.atan2((y_front - cy) / ry, norm_x)
        if in_wedge_angle(ang_front):
            continue

        y_top = round(y_front)
        is_side_outline = (x == 5) or (x == 25)
        for dy in range(0, H + 1):
            py = y_top + dy
            if is_side_outline or dy == H:
                put(img, x, py, crm[0])
            elif 5 <= dy <= 7:
                # Pink satin ribbon around the squat cake exterior
                if dy == 5:
                    col = pnk[4] if x < 10 else pnk[2]
                elif dy == 6:
                    col = pnk[5] if x < 8 else (pnk[4] if x < 11 else pnk[3])
                else:
                    col = pnk[1]
                put(img, x, py, col)
            else:
                # Smooth cream exterior frosting shaded left-to-right
                if x < 8:
                    col = crm[6]
                elif x < 11:
                    col = crm[5]
                else:
                    col = crm[3]
                put(img, x, py, col)

    # Vertical separation edge where frosted exterior stops at the left wedge cut (x=11)
    y_cut_left = round(cy + ry * math.sin(th2))
    for dy in range(1, H):
        put(img, 11, y_cut_left + dy, pnk[1] if 5 <= dy <= 7 else crm[1])
    put(img, 11, y_cut_left + H, crm[0])

    # 3. Exposed interior missing-wedge walls: thick alternating bands of honey sponge and berry cream
    ax, ay = 15.0, 8.0
    lx, ly = cx + rx * math.cos(th2), cy + ry * math.sin(th2)  # (~11.5, 11.1)
    rx_pt, ry_pt = cx + rx * math.cos(th1), cy + ry * math.sin(th1)  # (~24.8, 8.5)

    # Left interior cut wall (x=12..14, shaded because angled away from top-left light)
    for x in range(12, 15):
        t = (x - lx) / (ax - lx)
        yt = round(ly + t * (ay - ly))
        for dy in range(0, H + 1):
            py = yt + dy
            if dy == 0:
                col = pnk[1]
            elif dy == H:
                col = yel[0]
            elif dy in (1, 2, 5, 6, 7, 10, 11):
                # Shaded golden honey sponge band
                col = org[3] if (x + dy) % 3 != 0 else yel[2]
            else:
                # Shaded berry cream band (dy in 3,4 and 8,9)
                col = pnk[2] if (x + dy) % 2 == 0 else mpl[2]
            put(img, x, py, col)

    # Right interior cut wall (x=15..24, broad front-facing slice catching light)
    for x in range(15, 25):
        t = (x - ax) / (rx_pt - ax)
        yt = round(ay + t * (ry_pt - ay))
        is_apex = (x == 15)
        is_outer_edge = (x == 24)
        for dy in range(0, H + 1):
            py = yt + dy
            if dy == 0:
                col = pnk[1] if is_apex else pnk[2]
            elif dy == H:
                col = yel[0]
            elif dy in (1, 2, 5, 6, 7, 10, 11):
                # Thick golden honey sponge bands
                if is_apex or is_outer_edge:
                    col = yel[1]
                elif dy in (1, 5) and (x % 3 == 1):
                    col = yel[5]  # Airy golden sponge highlight crumb
                elif (x + dy) % 4 == 0:
                    col = org[4]  # Warm honey amber tone
                elif (x * 3 + dy) % 5 == 0:
                    col = yel[3]  # Sponge pore texture
                else:
                    col = yel[4]
            else:
                # Thick berry cream bands (dy in 3,4 and 8,9)
                if is_apex or is_outer_edge:
                    col = mpl[1]
                elif (x + dy) % 4 == 0:
                    col = mpl[3]  # Rich berry fruit fleck
                elif (x + dy) % 3 == 0:
                    col = pnk[5]  # Whipped berry cream highlight
                elif dy in (4, 9):
                    col = pnk[3]
                else:
                    col = pnk[4]
            put(img, x, py, col)

    # 4. Top plane of cake covered in overlapping pink petals (excluding missing wedge sector)
    def in_top_cake(x, y):
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        if dx * dx + dy * dy > 1.05:
            return False
        # Exclude wedge triangle/sector from apex (15, 8)
        ang = math.atan2((y - ay) / ry, (x - ax) / rx)
        if th1 + 0.04 <= ang <= th2 - 0.04 and (x > 11.5 and y > 7.8):
            return False
        return True

    top_mask = {(x, y) for y in range(3, 13) for x in range(4, 26) if in_top_cake(x, y)}

    # Base pink petal bed
    for (x, y) in top_mask:
        put(img, x, y, pnk[2])

    # Overlapping rosette of plump pink petals drawn back-to-front
    petals = [
        (19.5, 5.6, 3.6, 1.8, 0.25),
        (15.0, 5.0, 3.8, 1.7, 0.0),
        (10.2, 5.6, 3.6, 1.8, -0.25),
        (22.0, 7.3, 3.3, 1.8, 0.35),
        (7.8, 7.6, 3.4, 2.0, -0.15),
        (9.8, 9.6, 3.4, 1.9, 0.2),
        (18.5, 7.2, 3.0, 1.6, 0.1),
        (12.5, 7.2, 3.0, 1.6, -0.1),
        (15.0, 6.8, 2.8, 1.5, 0.0),
    ]

    for px0, py0, prx, pry, rot in petals:
        ca, sa = math.cos(rot), math.sin(rot)
        for (x, y) in top_mask:
            rx_l = ((x - px0) * ca + (y - py0) * sa) / prx
            ry_l = (-(x - px0) * sa + (y - py0) * ca) / pry
            d2 = rx_l * rx_l + ry_l * ry_l
            if d2 <= 1.0:
                if d2 > 0.72 and (rx_l > 0.1 or ry_l > 0.2):
                    # Crisp darker pink overlap crease on lower/right petal rim
                    put(img, x, y, pnk[1])
                elif rx_l < -0.25 and ry_l < -0.15:
                    put(img, x, y, pnk[5])
                elif rx_l + ry_l < 0.15:
                    put(img, x, y, pnk[4])
                else:
                    put(img, x, y, pnk[3])

    # Outer silhouette outline of the pink petal crown (darkest shade of pink ramp)
    for (x, y) in top_mask:
        is_outer_top = (y <= 8) and any(
            (x + ox, y + oy) not in top_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1))
        )
        if is_outer_top and not (12 <= x <= 23 and y >= 8):
            put(img, x, y, pnk[0])
        elif y == 4 or (x in (5, 25) and y <= 8):
            put(img, x, y, pnk[0])

    # Tiny golden honey-dew flower center right above the slice apex
    put(img, 14, 6, yel[5])
    put(img, 15, 6, yel[4])
    put(img, 15, 7, pnk[1])

    return img


def draw_stubby_foot(img, x0, y0):
    """Draws a 4x5 turned stubby walnut piano foot at (x0..x0+3, y0..y0+4)."""
    cha = P["cha"]
    vline(img, x0, y0, y0 + 3, cha[0])
    vline(img, x0 + 3, y0, y0 + 3, cha[0])
    hline(img, x0 + 1, x0 + 2, y0 + 4, cha[0])

    put(img, x0 + 1, y0, cha[4])
    put(img, x0 + 2, y0, cha[2])
    put(img, x0 + 1, y0 + 1, cha[6])
    put(img, x0 + 2, y0 + 1, cha[3])
    put(img, x0 + 1, y0 + 2, cha[5])
    put(img, x0 + 2, y0 + 2, cha[2])
    put(img, x0 + 1, y0 + 3, cha[3])
    put(img, x0 + 2, y0 + 3, cha[1])


def draw_walnut_piano():
    """fa-fairy-walnut-piano: 32x32 polished walnut-half grand piano on 3 stubby feet with ridged open lid."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cha = P["cha"]
    wod = P["wood"]
    dwd = P["darkwood"]
    flw = P["floorwood"]
    ced = P["cedar"]
    yel = P["yellow"]
    crm = P["cream"]
    wht = P["white"]
    asp = P["asphalt"]

    # 1. Soft opaque contact shadows under the three stubby feet and walnut belly
    hline(img, 4, 9, 30, asp[1])
    hline(img, 5, 8, 30, asp[0])
    hline(img, 18, 23, 30, asp[1])
    hline(img, 19, 22, 30, asp[0])
    hline(img, 9, 18, 29, asp[1])

    hline(img, 25, 30, 26, asp[1])
    hline(img, 26, 29, 26, asp[0])

    # 2. Three stubby feet (front-left, front-right, and back-right tail foot)
    draw_stubby_foot(img, 26, 21)
    draw_stubby_foot(img, 5, 25)
    draw_stubby_foot(img, 19, 25)

    # 3. Polished walnut-half body (rounded bowl below keys + pointed walnut tail on right)
    body_bounds = {}
    for x in range(2, 30):
        if x <= 4:
            yt = 14 - (x - 2)
            yb = 21 + (x - 2)
        elif x <= 21:
            yt = 11
            yb = 25 + (1 if 8 <= x <= 18 else 0)
        else:
            # Curves smoothly up to the pointed right walnut shell tip (x=29, y=16..18)
            t = (x - 21) / 8.0
            yt = round(11 + 4.5 * t)
            yb = round(25 - 7.5 * (t ** 1.15))
        body_bounds[x] = (yt, yb)

    for x, (yt, yb) in body_bounds.items():
        for y in range(yt, yb + 1):
            is_outline = (
                x == 2
                or x == 29
                or y == yt
                or y == yb
                or (x - 1 in body_bounds and (y < body_bounds[x - 1][0] or y > body_bounds[x - 1][1]))
                or (x + 1 in body_bounds and (y < body_bounds[x + 1][0] or y > body_bounds[x + 1][1]))
            )
            if is_outline:
                put(img, x, y, cha[0])
            else:
                # Glossy polished walnut bowl shading
                if x <= 5 and 16 <= y <= 20:
                    col = cha[7] if (x == 3 and y <= 18) else cha[6]
                elif y == 23 and 7 <= x <= 13:
                    col = cha[6]  # Polished belly highlight
                elif y == 23 and 14 <= x <= 18:
                    col = cha[5]
                elif x >= 23 and y <= yt + 2:
                    col = cha[6] if x <= 26 else cha[5]  # Flat walnut split-seam rim
                elif y >= yb - 1 or x >= 26:
                    col = cha[1] if x >= 24 or y == yb - 1 else cha[2]
                elif y >= 24 or x >= 22:
                    col = cha[3] if (x + y) % 4 != 0 else wod[2]
                else:
                    col = cha[4]
                put(img, x, y, col)

    # 4. Open interior golden soundboard & miniature harp strings (visible under propped lid)
    for x in range(6, 26):
        yt_s = 11 if x <= 21 else 12 + (x - 22) // 2
        yb_s = 14 if x <= 22 else 15
        for y in range(yt_s, yb_s + 1):
            if y == yt_s:
                put(img, x, y, cha[1])  # Recessed inner walnut rim
            elif (x + y * 2) % 3 == 0 and 8 <= x <= 24:
                put(img, x, y, yel[4] if x < 17 else yel[3])  # Taut golden harp strings
            else:
                put(img, x, y, ced[4] if x < 16 else flw[3])  # Warm soundboard wood
    # Soundboard bridge accent
    hline(img, 10, 21, 13, yel[2])
    put(img, 14, 12, wod[1])
    put(img, 19, 12, wod[1])

    # 5. Broad row of ivory and ebony keys (3/4 top-down keybed x=3..24, y=15..22)
    # Polished walnut fallboard rail behind keys
    put(img, 4, 15, cha[0])
    hline(img, 5, 14, 15, cha[6])
    hline(img, 15, 22, 15, cha[5])
    put(img, 23, 15, cha[0])
    hline(img, 5, 22, 16, cha[1])

    # Left & right walnut cheek blocks flanking the keyboard
    vline(img, 3, 16, 21, cha[0])
    vline(img, 4, 16, 19, cha[6])
    vline(img, 4, 20, 21, cha[4])

    vline(img, 23, 16, 19, cha[5])
    vline(img, 23, 20, 21, cha[3])
    vline(img, 24, 16, 21, cha[0])

    # Broad 18px top plane of white ivory keys (x=5..22, y=17..20) + 1px front face (y=21)
    rect(img, 5, 17, 22, 19, wht[6])
    hline(img, 5, 22, 20, crm[6])
    hline(img, 5, 22, 21, crm[4])

    # Subtle key dividers between white keys
    for kx in (7, 9, 12, 14, 16, 19, 21):
        put(img, kx, 19, crm[3])
        put(img, kx, 20, crm[3])
        put(img, kx, 21, crm[1])

    # Raised ebony keys in realistic [2] - [3] - [2] piano grouping on y=17..18
    for bx in (6, 8, 11, 13, 15, 18, 20):
        put(img, bx, 17, asp[3])  # Top specular edge on black key
        put(img, bx, 18, dwd[0])  # Deep ebony front
        if bx + 1 <= 22:
            put(img, bx + 1, 18, crm[3])  # Micro cast shadow on adjacent ivory key

    # Dark walnut keybed lip outline separating keys from curved walnut belly
    hline(img, 4, 23, 22, cha[0])

    # 6. Diagonal wooden prop stick propping the lid open on the right (x=22..25, y=7..14)
    prop_pts = [(22, 7), (22, 8), (23, 9), (23, 10), (24, 11), (24, 12), (25, 13), (25, 14)]
    for px, py in prop_pts:
        put(img, px, py, cha[7] if py < 11 else cha[6])
        put(img, px + 1, py, cha[0])
        put(img, px - 1, py, cha[0])

    # 7. Ridged walnut shell lid propped open at ~35 degrees (hinged on left, raised to right)
    lid_cols = {
        2: (11, 14),
        3: (8, 14),
        4: (6, 14),
        5: (5, 13),
        6: (4, 13),
        7: (3, 12),
        8: (2, 12),
        9: (2, 11),
        10: (1, 11),
        11: (1, 11),
        12: (1, 10),
        13: (1, 10),
        14: (1, 10),
        15: (1, 9),
        16: (1, 9),
        17: (1, 9),
        18: (2, 8),
        19: (2, 8),
        20: (2, 8),
        21: (3, 7),
        22: (3, 7),
        23: (4, 7),
        24: (4, 7),
        25: (5, 6),
        26: (5, 6),
    }

    for x, (yt, yb) in lid_cols.items():
        span = max(1, yb - yt)
        for y in range(yt, yb + 1):
            is_outline = (
                x == 2
                or x == 26
                or y == yt
                or y == yb
                or (x - 1 in lid_cols and (y < lid_cols[x - 1][0] or y > lid_cols[x - 1][1]))
                or (x + 1 in lid_cols and (y < lid_cols[x + 1][0] or y > lid_cols[x + 1][1]))
            )
            if is_outline:
                put(img, x, y, cha[0])
            elif y == yb - 1:
                # Pale walnut shell split-rim flange along open edge
                put(img, x, y, cha[6] if x < 18 else cha[5])
            else:
                # Longitudinal sculpted walnut shell ridges converging toward the walnut tip
                u = (y - yt) / float(span)
                nodule = (x % 3 == 0)
                if u < 0.32:
                    col = cha[7] if (x <= 15 and nodule) or u < 0.22 else cha[6]
                elif u < 0.44:
                    col = wod[1] if (x + y) % 2 == 0 else cha[2]  # Upper walnut furrow
                elif u < 0.62:
                    col = cha[7] if (x <= 13 and nodule) else (cha[6] if x < 18 else cha[5])
                elif u < 0.74:
                    col = cha[1] if (x + y) % 2 == 0 else cha[2]  # Lower walnut furrow
                else:
                    col = cha[5] if x < 16 else cha[4]
                put(img, x, y, col)

    # Brass/gold hinge glint where lid joins left walnut rim
    put(img, 4, 14, yel[4])
    put(img, 5, 13, yel[3])

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")

    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-fairy-peapod-abacus": draw_peapod_abacus(),
        "fa-fairy-ribbon-cake": draw_ribbon_cake(),
        "fa-fairy-walnut-piano": draw_walnut_piano(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()