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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def ellipse_mask(cx, cy, rx, ry, w=32, h=32):
    pts = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def rotated_ellipse_mask(cx, cy, ru, rv, angle_rad, w=32, h=32):
    ca = math.cos(angle_rad)
    sa = math.sin(angle_rad)
    pts = set()
    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = y - cy
            u = (dx * ca + dy * sa) / ru
            v = (-dx * sa + dy * ca) / rv
            if u * u + v * v <= 1.0:
                pts.add((x, y))
    return pts


def boundary_4(mask, w=32, h=32):
    b = set()
    for x, y in mask:
        if (
            x == 0
            or x == w - 1
            or y == 0
            or y == h - 1
            or (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            b.add((x, y))
    return b


def paint_mask(img, mask, shade_fn, outline_color):
    b = boundary_4(mask, img.width, img.height)
    for x, y in mask:
        if (x, y) in b:
            put_px(img, x, y, outline_color)
        else:
            put_px(img, x, y, shade_fn(x, y))


def tube_mask(points, radii, w=32, h=32):
    pts = set()
    steps = 40
    for i in range(len(points) - 1):
        x0, y0 = points[i]
        x1, y1 = points[i + 1]
        r0 = radii[i]
        r1 = radii[i + 1]
        for s in range(steps + 1):
            t = s / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            r = r0 + (r1 - r0) * t
            r2 = r * r
            ymin = max(0, int(math.floor(cy - r - 1)))
            ymax = min(h - 1, int(math.ceil(cy + r + 1)))
            xmin = max(0, int(math.floor(cx - r - 1)))
            xmax = min(w - 1, int(math.ceil(cx + r + 1)))
            for y in range(ymin, ymax + 1):
                for x in range(xmin, xmax + 1):
                    if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                        pts.add((x, y))
    return pts


def draw_rhubarb_cloche():
    rng = random.Random(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    aka = PAL["aka"]
    soil = PAL["soil"]
    pink = PAL["pink"]
    foliage = PAL["foliage"]
    straw = PAL["straw"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft stepped opaque contact shadow under dark soil bed
    shadow_outer = ellipse_mask(16.2, 26.2, 13.6, 4.4)
    shadow_inner = ellipse_mask(16.0, 25.8, 12.6, 3.8)
    for x, y in shadow_outer:
        put_px(img, x, y, asphalt[1])
    for x, y in shadow_inner:
        put_px(img, x, y, ink[0])

    # 2. Lumpy dark soil mound in 3/4 perspective
    soil_mask = (
        ellipse_mask(15.5, 24.8, 13.0, 4.5)
        | ellipse_mask(6.2, 24.8, 3.6, 2.4)
        | ellipse_mask(25.0, 25.2, 3.6, 2.3)
        | ellipse_mask(14.5, 27.0, 7.8, 2.6)
    )

    def shade_soil(x, y):
        # Cast shadow from pot toward bottom-right
        dist_pot = ((x - 16.5) / 10.8) ** 2 + ((y - 23.2) / 3.8) ** 2
        if dist_pot <= 1.05:
            return soil[0] if x > 15 else soil[1]
        light = (15.5 - x) * 0.6 + (24.5 - y) * 1.1
        n = rng.random()
        if light > 4.5:
            return soil[3] if n > 0.45 else soil[2]
        if light > -1.5:
            return soil[2] if n > 0.35 else soil[1]
        return soil[1] if n > 0.3 else soil[0]

    paint_mask(img, soil_mask, shade_soil, soil[0])
    # Soil clod highlights on top-left rim
    for sx, sy, c in [
        (4, 24, soil[3]),
        (5, 23, soil[4]),
        (7, 26, soil[3]),
        (17, 28, soil[2]),
        (22, 27, soil[2]),
        (8, 27, soil[0]),
        (19, 27, soil[0]),
    ]:
        if (sx, sy) in soil_mask:
            put_px(img, sx, sy, c)

    # 3. Bell-shaped terracotta forcing pot (surface of revolution in 3/4 view)
    pot_mask = set()
    steps = 70
    for i in range(steps + 1):
        t = i / steps
        cy = 9.8 + 12.5 * t
        rx = 7.2 + 2.1 * (t ** 1.45)
        if t > 0.86:
            rx += 0.9 * ((t - 0.86) / 0.14)
        ry = rx * 0.39
        pot_mask |= ellipse_mask(15.5, cy, rx, ry)

    # Chipped front rim notch
    chip_hole = {
        (11, 24), (11, 25), (11, 26),
        (12, 22), (12, 23), (12, 24), (12, 25), (12, 26),
        (13, 21), (13, 22), (13, 23), (13, 24), (13, 25), (13, 26),
        (14, 21), (14, 22), (14, 23), (14, 24), (14, 25), (14, 26),
        (15, 23), (15, 24), (15, 25), (15, 26),
    }

    # Dark cavity interior inside the chipped gap
    for x, y in chip_hole:
        if (x, y) in pot_mask:
            put_px(img, x, y, aka[0] if y <= 22 else soil[0])

    pot_chipped = pot_mask - chip_hole

    def shade_pot(x, y):
        # Top shoulder plane ellipse around (15.5, 9.8), rx=7.2, ry=2.8
        top_d = ((x - 15.5) / 6.8) ** 2 + ((y - 9.6) / 2.65) ** 2
        nx = (x - 15.5) / 10.0

        # Molded collar ring & decorative belly rib following 3/4 elliptic arcs
        front_arc_y1 = 15.4 + 3.1 * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - 15.5) / 8.5) ** 2)))
        front_arc_y2 = 21.8 + 3.9 * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - 15.5) / 10.0) ** 2)))

        if top_d <= 1.0:
            # Visible 3/4 top crown plane
            # Lid shadow cast toward bottom-right of crown
            lid_sh = ((x - 16.4) / 5.1) ** 2 + ((y - 9.0) / 2.2) ** 2
            if lid_sh <= 1.0:
                return aka[2] if x > 16 else aka[3]
            if nx < -0.25 and y <= 10:
                return aka[7] if nx < -0.45 else aka[6]
            if nx < 0.25:
                return aka[5]
            return aka[4] if nx < 0.5 else aka[3]

        # Rolled bottom rim highlight & shadow
        if abs(y - front_arc_y2) <= 0.75:
            if nx < -0.2:
                return aka[6]
            if nx < 0.25:
                return aka[5]
            return aka[3] if nx < 0.6 else aka[2]

        # Mid-body decorative horizontal pottery rib
        if abs(y - front_arc_y1) <= 0.55:
            return aka[6] if nx < -0.1 else (aka[4] if nx < 0.35 else aka[2])
        if 0.55 < (y - front_arc_y1) <= 1.35:
            return aka[3] if nx < 0.0 else (aka[2] if nx < 0.45 else aka[1])

        # Smooth cylindrical bell shading (top-left light)
        light = -nx * 1.15 + (17.0 - y) * 0.035
        if light > 0.52:
            return aka[6]
        if light > 0.15:
            return aka[5]
        if light > -0.22:
            return aka[4]
        if light > -0.58:
            return aka[3]
        return aka[2] if light > -0.82 else aka[1]

    paint_mask(img, pot_chipped, shade_pot, aka[0])

    # Exposed fractured clay edge highlight on the chipped rim wall
    put_px(img, 15, 22, aka[6])
    put_px(img, 15, 23, aka[5])
    put_px(img, 13, 20, aka[5])
    put_px(img, 14, 20, aka[4])

    # 4. Squat round lid sitting on the crown
    lid_mask = set()
    for i in range(25):
        t = i / 24
        cy = 5.4 + 2.7 * t
        rx = 4.3 + 0.25 * t
        ry = rx * 0.42
        lid_mask |= ellipse_mask(15.5, cy, rx, ry)
    # Small top lip / knob on lid
    knob_mask = ellipse_mask(15.5, 4.3, 2.0, 1.05)
    lid_full = lid_mask | knob_mask

    def shade_lid(x, y):
        nx = (x - 15.5) / 4.5
        top_lid = ((x - 15.5) / 3.9) ** 2 + ((y - 5.4) / 1.55) ** 2
        if (x, y) in knob_mask and y <= 4:
            return aka[7] if x <= 15 else aka[5]
        if y == 5 and 14 <= x <= 17:
            return aka[3] if x >= 16 else aka[5]
        if top_lid <= 1.0:
            if nx < -0.2:
                return aka[7]
            if nx < 0.3:
                return aka[6]
            return aka[4]
        # Squat cylindrical front wall of lid
        if nx < -0.25:
            return aka[6]
        if nx < 0.15:
            return aka[5]
        if nx < 0.5:
            return aka[3]
        return aka[2]

    paint_mask(img, lid_full, shade_lid, aka[0])

    # 5. Pink rhubarb stalk peeking out from beneath the chipped front rim
    stalk_core = {
        (13, 22), (14, 22),
        (12, 23), (13, 23), (14, 23),
        (11, 24), (12, 24), (13, 24),
        (10, 25), (11, 25), (12, 25),
        (9, 26), (10, 26), (11, 26),
    }
    stalk_mask = set(stalk_core)
    for x, y in list(stalk_core):
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx_p, ny_p = x + dx, y + dy
            if ny_p >= 22:
                stalk_mask.add((nx_p, ny_p))

    def shade_stalk(x, y):
        # Diagonal axis across stalk thickness (top-left lit ridge)
        cross = (x - y) - (12 - 24)
        if cross <= -1:
            return pink[5] if y >= 24 else pink[4]
        if cross == 0:
            return pink[4] if y >= 24 else pink[3]
        if cross == 1:
            return pink[3]
        return pink[2]

    paint_mask(img, stalk_mask, shade_stalk, pink[0])
    # Re-assert overhanging chipped terracotta arch above stalk so stalk tucks underneath
    put_px(img, 12, 21, aka[0])
    put_px(img, 13, 21, aka[0])
    put_px(img, 14, 21, aka[0])
    put_px(img, 15, 22, aka[6])
    put_px(img, 15, 21, aka[0])

    # Small curled yellow-green forced rhubarb leaf bud at tip of stalk
    bud_mask = {
        (7, 26), (8, 26), (9, 26),
        (6, 27), (7, 27), (8, 27), (9, 27), (10, 27),
        (7, 28), (8, 28), (9, 28),
    }
    paint_mask(
        img,
        bud_mask,
        lambda x, y: straw[5] if (x <= 7 and y <= 27) else (foliage[6] if x <= 8 else foliage[4]),
        foliage[0],
    )
    # Soft seam where pink stalk meets leaf bud
    put_px(img, 9, 26, pink[4])
    put_px(img, 10, 26, pink[3])

    return img


def draw_watering_can():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    midori = PAL["midori"]
    yellow = PAL["yellow"]
    teal = PAL["teal"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Stepped opaque contact shadow under can & spout base
    sh_outer = ellipse_mask(14.8, 27.0, 9.2, 3.3) | ellipse_mask(21.5, 26.2, 3.5, 1.8)
    sh_inner = ellipse_mask(14.5, 26.6, 8.0, 2.7)
    for x, y in sh_outer:
        put_px(img, x, y, asphalt[1])
    for x, y in sh_inner:
        put_px(img, x, y, ink[0])

    # 2. High loop handle arching from rear-left wall high over top-rear rim
    handle_pts = [
        (6.8, 21.0),
        (3.8, 18.8),
        (2.7, 14.5),
        (3.6, 9.5),
        (6.4, 5.4),
        (10.2, 4.1),
        (13.4, 5.5),
        (14.3, 9.8),
    ]
    handle_r = [1.55, 1.55, 1.6, 1.6, 1.6, 1.6, 1.55, 1.5]
    handle_mask = tube_mask(handle_pts, handle_r)

    def shade_handle(x, y):
        # Top-left side of tube brighter
        if y <= 5:
            return midori[7] if x <= 10 else midori[5]
        if x <= 4:
            return midori[6] if y <= 14 else midori[5]
        if y <= 8 and x <= 12:
            return midori[6]
        return midori[4] if y <= 16 else midori[3]

    paint_mask(img, handle_mask, shade_handle, midori[0])

    # 3. Squat sage-green cylindrical drum body in 3/4 view
    body_mask = set()
    steps = 55
    for i in range(steps + 1):
        t = i / steps
        cy = 13.4 + 11.4 * t
        rx = 7.2 + 0.65 * t
        if t < 0.08 or t > 0.90:
            rx += 0.35
        ry = rx * 0.44
        body_mask |= ellipse_mask(14.2, cy, rx, ry)

    top_plane = ellipse_mask(14.2, 13.4, 7.1, 3.1)
    hole_collar = ellipse_mask(14.8, 13.6, 4.6, 2.15)
    hole_open = ellipse_mask(14.8, 13.7, 3.7, 1.6)

    def shade_body(x, y):
        nx = (x - 14.2) / 7.8
        if (x, y) in hole_open:
            # Open oval filling hole showing dark interior & water glint
            if y <= 13:
                return midori[0]
            if y == 14:
                return teal[1] if x >= 14 else midori[1]
            return teal[3] if (14 <= x <= 16) else teal[2]

        if (x, y) in hole_collar:
            # Rolled lip around the open oval filling hole
            b_open = (
                (x - 1, y) in hole_open
                or (x + 1, y) in hole_open
                or (x, y - 1) in hole_open
                or (x, y + 1) in hole_open
            )
            if b_open:
                return midori[0] if y <= 13 else midori[6]
            return midori[7] if (x <= 14 and y <= 13) else midori[5]

        if (x, y) in top_plane:
            # Visible 3/4 top surface of can
            b_top_front = (x, y + 1) not in top_plane
            if b_top_front:
                return midori[7] if nx < -0.1 else (midori[6] if nx < 0.35 else midori[4])
            if nx < -0.25:
                return midori[6]
            if nx < 0.25:
                return midori[5]
            return midori[4] if nx < 0.6 else midori[3]

        # Front cylindrical wall with mid-body horizontal bead & base rim
        rib_y = 19.3 + 3.2 * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - 14.2) / 7.6) ** 2)))
        base_y = 24.5 + 3.4 * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - 14.2) / 7.9) ** 2)))

        if abs(y - rib_y) <= 0.55:
            return midori[6] if nx < -0.1 else (midori[5] if nx < 0.3 else midori[3])
        if 0.55 < (y - rib_y) <= 1.3:
            return midori[3] if nx < 0.0 else (midori[2] if nx < 0.4 else midori[1])
        if abs(y - base_y) <= 0.8:
            return midori[5] if nx < 0.0 else (midori[3] if nx < 0.4 else midori[2])

        # Vertical cylinder specular band on front-left, deep shadow on right
        if -0.62 <= nx <= -0.28:
            return midori[6] if y < 22 else midori[5]
        if -0.28 < nx <= 0.08:
            return midori[5]
        if -0.85 <= nx < -0.62:
            return midori[4]
        if 0.08 < nx <= 0.42:
            return midori[4] if y < 20 else midori[3]
        if 0.42 < nx <= 0.72:
            return midori[2]
        return midori[1]

    paint_mask(img, body_mask, shade_body, midori[0])

    # Smooth weld where top handle attaches to rear rim
    put_px(img, 14, 10, midori[4])
    put_px(img, 15, 10, midori[3])

    # 4. Upswept sage-green spout emerging from lower front-right wall
    spout_pts = [
        (19.6, 23.8),
        (22.2, 21.6),
        (24.2, 17.6),
        (25.6, 13.6),
    ]
    spout_r = [2.25, 1.95, 1.65, 1.45]
    spout_mask = tube_mask(spout_pts, spout_r)

    def shade_spout(x, y):
        # Axis normal pointing up-left gets highlight
        axis_d = (x - 19.6) * (-0.75) + (y - 23.8) * (-0.45)
        # Relative transverse offset from centerline
        cx_line = 19.6 + (25.6 - 19.6) * max(0.0, min(1.0, (23.8 - y) / 10.2))
        off = x - cx_line
        if off <= -0.4:
            return midori[6]
        if off <= 0.35:
            return midori[4]
        return midori[2]

    paint_mask(img, spout_mask, shade_spout, midori[0])
    # Clean weld where spout meets lower-right can body
    for wx, wy, wc in [
        (19, 23, midori[3]),
        (20, 23, midori[3]),
        (19, 24, midori[2]),
        (20, 24, midori[2]),
        (20, 22, midori[4]),
    ]:
        put_px(img, wx, wy, wc)

    # 5. Broad perforated brass rose at end of upswept spout
    # Flared brass cone behind rose face
    cone_pts = [(25.0, 14.0), (26.2, 11.8), (27.0, 10.6)]
    cone_r = [1.55, 2.5, 3.2]
    cone_mask = tube_mask(cone_pts, cone_r)

    def shade_brass_cone(x, y):
        if (x - y) < 13:
            return yellow[4]
        if (x - y) <= 15:
            return yellow[3]
        return yellow[2] if y <= 13 else yellow[1]

    paint_mask(img, cone_mask, shade_brass_cone, yellow[0])

    # Broad tilted 3/4 oval perforated brass face
    rose_face = rotated_ellipse_mask(27.0, 10.2, 4.1, 2.55, math.radians(38))
    rose_b = boundary_4(rose_face)
    rose_interior = rose_face - rose_b

    for x, y in rose_face:
        if (x, y) in rose_b:
            put_px(img, x, y, yellow[0])
        else:
            lit = (27.0 - x) * 0.5 + (10.2 - y) * 0.8
            if lit > 0.7:
                put_px(img, x, y, yellow[5])
            elif lit > -0.8:
                put_px(img, x, y, yellow[4])
            else:
                put_px(img, x, y, yellow[3])

    # Crisp perforation holes across the brass rose face
    hole_candidates = [
        (25, 9),
        (27, 9),
        (26, 10),
        (28, 10),
        (27, 11),
        (29, 11),
        (28, 12),
    ]
    for hx, hy in hole_candidates:
        if (hx, hy) in rose_interior:
            put_px(img, hx, hy, yellow[1] if (hx + hy) % 2 == 0 else yellow[0])

    return img


def draw_berry(img, cx, cy, small=False):
    red = PAL["red"]
    cream = PAL["cream"]
    if small:
        rel = [
            (-1, 0), (0, 0), (1, 0),
            (-2, 1), (-1, 1), (0, 1), (1, 1),
            (-2, 2), (-1, 2), (0, 2), (1, 2),
            (-1, 3), (0, 3),
        ]
    else:
        rel = [
            (-1, 0), (0, 0), (1, 0),
            (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1),
            (-2, 2), (-1, 2), (0, 2), (1, 2), (2, 2),
            (-2, 3), (-1, 3), (0, 3), (1, 3), (2, 3),
            (-1, 4), (0, 4), (1, 4),
            (0, 5),
        ]
    mask = {(cx + dx, cy + dy) for dx, dy in rel}

    def shade_b(x, y):
        dx = x - cx
        dy = y - cy
        if dx == -1 and dy == 1:
            return red[5]
        if not small and dx == 0 and dy == 2:
            return cream[5]
        if small and dx == -1 and dy == 2:
            return cream[5]
        if dx <= 0 and dy <= 2:
            return red[4]
        if dx <= 0 and dy <= 3:
            return red[3]
        if dx >= 1 and dy >= 3:
            return red[1]
        return red[2]

    paint_mask(img, mask, shade_b, red[0])


def draw_leaf_cluster(img, leaves):
    foliage = PAL["foliage"]
    for cx, cy, ru, rv, ang, bias in leaves:
        m = rotated_ellipse_mask(cx, cy, ru, rv, math.radians(ang))

        def shade_l(x, y, cx=cx, cy=cy, bias=bias):
            lit = (cx - x) * 0.45 + (cy - y) * 0.65 + bias
            if lit > 1.1:
                return foliage[6]
            if lit > 0.25:
                return foliage[5]
            if lit > -0.55:
                return foliage[4]
            if lit > -1.2:
                return foliage[3]
            return foliage[2]

        paint_mask(img, m, shade_l, foliage[0])


def draw_strawberry_tub():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    aka = PAL["aka"]
    soil = PAL["soil"]
    foliage = PAL["foliage"]
    white = PAL["white"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Stepped opaque contact shadow under broad terracotta jar
    sh_outer = ellipse_mask(15.8, 27.6, 10.2, 3.0)
    sh_inner = ellipse_mask(15.6, 27.2, 8.8, 2.4)
    for x, y in sh_outer:
        put_px(img, x, y, asphalt[1])
    for x, y in sh_inner:
        put_px(img, x, y, ink[0])

    # 2. Left & Right protruding side planting pockets (drawn slightly overlapping jar sides)
    left_pocket = (
        ellipse_mask(5.5, 17.8, 3.6, 2.2)
        | ellipse_mask(6.2, 19.6, 3.2, 2.6)
        | ellipse_mask(7.0, 21.0, 2.6, 2.0)
    )
    right_pocket = (
        ellipse_mask(25.5, 17.8, 3.6, 2.2)
        | ellipse_mask(24.8, 19.6, 3.2, 2.6)
        | ellipse_mask(24.0, 21.0, 2.6, 2.0)
    )

    paint_mask(
        img,
        left_pocket,
        lambda x, y: soil[0] if y <= 17 else (aka[6] if x <= 4 else (aka[5] if x <= 6 else aka[4])),
        aka[0],
    )
    paint_mask(
        img,
        right_pocket,
        lambda x, y: soil[0] if y <= 17 else (aka[4] if x <= 25 else (aka[3] if x <= 27 else aka[2])),
        aka[0],
    )

    # 3. Main broad terracotta strawberry jar body in 3/4 view
    jar_mask = set()
    steps = 65
    for i in range(steps + 1):
        t = i / steps
        cy = 9.8 + 15.6 * t
        # Broad rounded belly profile with wide rolled top rim and sturdy base
        belly = math.sin(t * math.pi)
        rx = 7.4 + 2.3 * (belly ** 0.75)
        if t < 0.11:
            rx = max(rx, 8.8 - 4.0 * t)
        if t > 0.90:
            rx += 0.35
        ry = rx * 0.40
        jar_mask |= ellipse_mask(15.5, cy, rx, ry)

    top_rim = ellipse_mask(15.5, 9.8, 8.8, 3.5)
    top_soil = ellipse_mask(15.5, 9.7, 7.0, 2.5)

    def shade_jar(x, y):
        nx = (x - 15.5) / 9.8
        if (x, y) in top_soil:
            return soil[2] if (x < 14 and y > 9) else (soil[1] if x < 18 else soil[0])
        if (x, y) in top_rim:
            b_front = (x, y + 1) not in top_rim
            if b_front:
                return aka[7] if nx < -0.15 else (aka[6] if nx < 0.3 else aka[4])
            return aka[6] if nx < 0.0 else (aka[5] if nx < 0.45 else aka[3])

        # Drop shadow under front pocket & top rim overhang
        front_pock_sh = ((x - 15.8) / 4.8) ** 2 + ((y - 24.5) / 2.2) ** 2
        if front_pock_sh <= 1.0 and y >= 23:
            return aka[1] if x >= 15 else aka[2]

        neck_y = 11.4 + 3.4 * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - 15.5) / 8.6) ** 2)))
        if 0.0 < (y - neck_y) <= 1.1:
            return aka[3] if nx < 0.0 else (aka[2] if nx < 0.45 else aka[1])

        light = -nx * 1.1 + (17.0 - y) * 0.03
        if light > 0.55:
            return aka[6]
        if light > 0.18:
            return aka[5]
        if light > -0.22:
            return aka[4]
        if light > -0.58:
            return aka[3]
        return aka[2] if light > -0.82 else aka[1]

    paint_mask(img, jar_mask, shade_jar, aka[0])

    # Blend side pocket attachments & sculpt their protruding lip rims
    for sy in range(17, 22):
        put_px(img, 7, sy, aka[3] if sy < 20 else aka[2])
        put_px(img, 24, sy, aka[1])
    for lx in range(3, 7):
        put_px(img, lx, 17, aka[6] if lx <= 5 else aka[5])
    for rx_p in range(25, 29):
        put_px(img, rx_p, 17, aka[4] if rx_p <= 26 else aka[3])

    # 4. Side pockets foliage & spilling red strawberries
    draw_leaf_cluster(
        img,
        [
            (5.2, 15.2, 2.6, 1.5, -25, 0.4),
            (6.8, 15.6, 2.2, 1.4, 20, 0.1),
            (25.8, 15.2, 2.5, 1.5, 25, -0.3),
            (24.2, 15.6, 2.2, 1.4, -20, -0.2),
        ],
    )
    # Left pocket spilling fruit
    draw_berry(img, 6, 16, small=True)
    draw_berry(img, 4, 17, small=False)
    # Calyx caps on left berries
    put_px(img, 3, 17, foliage[5])
    put_px(img, 4, 17, foliage[6])
    put_px(img, 5, 17, foliage[4])

    # Right pocket spilling fruit
    draw_berry(img, 25, 16, small=True)
    draw_berry(img, 27, 17, small=False)
    put_px(img, 26, 17, foliage[4])
    put_px(img, 27, 17, foliage[5])
    put_px(img, 28, 17, foliage[3])

    # 5. Center-front protruding planting pocket
    front_cup = (
        ellipse_mask(15.5, 19.5, 4.7, 2.2)
        | ellipse_mask(15.5, 21.4, 4.4, 2.8)
        | ellipse_mask(15.5, 22.8, 3.6, 2.2)
    )

    def shade_front_cup(x, y):
        if y <= 19:
            return soil[0]
        nx = (x - 15.5) / 4.6
        rim_y = 19.2 + 1.6 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))
        if abs(y - rim_y) <= 0.7:
            return aka[7] if nx < -0.15 else (aka[6] if nx < 0.3 else aka[4])
        if nx < -0.25:
            return aka[6]
        if nx < 0.2:
            return aka[5]
        if nx < 0.55:
            return aka[3]
        return aka[2]

    paint_mask(img, front_cup, shade_front_cup, aka[0])

    # Front pocket leaves & two plump spilling strawberries
    draw_leaf_cluster(
        img,
        [
            (13.2, 17.8, 2.6, 1.5, -20, 0.3),
            (17.8, 17.8, 2.6, 1.5, 20, -0.1),
            (15.5, 17.4, 2.5, 1.5, 0, 0.2),
        ],
    )
    draw_berry(img, 18, 19, small=False)
    draw_berry(img, 14, 19, small=False)
    # Crisp green strawberry calyx tops
    for cx_b in (14, 18):
        put_px(img, cx_b - 1, 19, foliage[5])
        put_px(img, cx_b, 19, foliage[6] if cx_b == 14 else foliage[4])
        put_px(img, cx_b + 1, 19, foliage[3])

    # 6. Lush leafy crown mounding in open top
    crown_leaves = [
        (11.5, 6.2, 3.6, 2.1, -22, 0.4),
        (19.5, 6.4, 3.6, 2.1, 22, -0.3),
        (15.5, 4.8, 3.8, 2.2, 0, 0.5),
        (9.6, 8.8, 3.4, 2.0, -30, 0.3),
        (21.4, 9.0, 3.4, 2.0, 30, -0.4),
        (13.2, 8.8, 3.5, 2.2, -12, 0.35),
        (18.0, 8.9, 3.5, 2.2, 14, -0.15),
        (15.5, 7.2, 3.4, 2.1, 5, 0.45),
    ]
    draw_leaf_cluster(img, crown_leaves)

    # Small white strawberry blossom tucked into the leafy crown
    for bx, by in [(11, 6), (13, 6), (12, 5), (12, 7)]:
        put_px(img, bx, by, white[6] if bx <= 12 and by <= 6 else white[4])
    put_px(img, 12, 6, yellow[4])

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: image size must be (32, 32), got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-garden-rhubarb-cloche": draw_rhubarb_cloche(),
        "fa-garden-watering-can": draw_watering_can(),
        "fa-garden-strawberry-tub": draw_strawberry_tub(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()