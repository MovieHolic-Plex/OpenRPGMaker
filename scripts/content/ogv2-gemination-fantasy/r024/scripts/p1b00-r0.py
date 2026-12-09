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


RAMP_RGBA = {
    name: [hex_to_rgba(c) for c in colors]
    for name, colors in PALETTE.items()
}

ALLOWED_RGB = {
    hex_to_rgba(c)[:3]
    for colors in PALETTE.values()
    for c in colors
}


def set_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def boundary_4(pixel_set, w, h):
    edges = set()
    for x, y in pixel_set:
        if (
            x == 0
            or x == w - 1
            or y == 0
            or y == h - 1
            or (x - 1, y) not in pixel_set
            or (x + 1, y) not in pixel_set
            or (x, y - 1) not in pixel_set
            or (x, y + 1) not in pixel_set
        ):
            edges.add((x, y))
    return edges


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_stone_3d(img, cx, cy_top, rx, ry, height):
    w, h = img.size
    stone = RAMP_RGBA["stone"]
    pts = set()
    steps = 12
    for i in range(steps + 1):
        t = i / steps
        cy = cy_top + t * height
        cur_rx = rx * (1.0 + 0.05 * math.sin(t * math.pi))
        cur_ry = ry
        for y in range(w):
            for x in range(w):
                if y < h:
                    dx = (x - cx) / cur_rx
                    dy = (y - cy) / cur_ry
                    if dx * dx + dy * dy <= 1.0:
                        pts.add((x, y))

    edges = boundary_4(pts, w, h)
    for x, y in pts - edges:
        in_top = ((x - cx) / (rx * 0.92)) ** 2 + ((y - cy_top) / (ry * 0.95)) ** 2 <= 1.0
        u = (x - cx) / rx
        if in_top:
            if u < -0.35 and y <= cy_top:
                c = stone[6]
            elif u < 0.15:
                c = stone[5]
            else:
                c = stone[4]
        else:
            if u < -0.30:
                c = stone[4] if y <= cy_top + 1.2 else stone[3]
            elif u < 0.25:
                c = stone[2]
            else:
                c = stone[1]
        set_px(img, x, y, c)

    for x, y in edges:
        set_px(img, x, y, stone[0])


def make_desert_tagine():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = RAMP_RGBA["ink"]
    pavement = RAMP_RGBA["pavement"]
    asphalt = RAMP_RGBA["asphalt"]
    brick = RAMP_RGBA["brick"]
    orange = RAMP_RGBA["orange"]
    teal = RAMP_RGBA["teal"]
    aka = RAMP_RGBA["aka"]

    # 1. Opaque contact shadow beneath stones and dish
    shadow_pts = set()
    for y in range(22, 31):
        for x in range(1, 31):
            in_main = ((x - 15.5) / 11.8) ** 2 + ((y - 26.5) / 3.1) ** 2 <= 1.0
            in_left = ((x - 5.5) / 4.2) ** 2 + ((y - 26.8) / 1.8) ** 2 <= 1.0
            in_right = ((x - 25.5) / 4.2) ** 2 + ((y - 26.8) / 1.8) ** 2 <= 1.0
            in_front = ((x - 15.5) / 4.6) ** 2 + ((y - 29.1) / 1.5) ** 2 <= 1.0
            if in_main or in_left or in_right or in_front:
                shadow_pts.add((x, y))
    shadow_edges = boundary_4(shadow_pts, w, h)
    for x, y in shadow_pts:
        set_px(img, x, y, pavement[0] if (x, y) in shadow_edges else ink[0])

    # Subtle ash and glowing embers tucked between the three stones
    draw.ellipse([9, 24, 22, 27], fill=asphalt[0])
    draw.ellipse([10, 25, 21, 26], fill=asphalt[1])
    for ex, ey, ec in [
        (10, 25, orange[2]),
        (11, 26, brick[3]),
        (20, 26, brick[3]),
        (21, 25, orange[3]),
    ]:
        set_px(img, ex, ey, ec)

    # 2. Three low cooking stones in 3/4 tripod layout (left, right, front-center)
    draw_stone_3d(img, 5.5, 23.4, 3.6, 1.7, 2.5)
    draw_stone_3d(img, 25.5, 23.4, 3.6, 1.7, 2.5)
    draw_stone_3d(img, 15.5, 25.9, 4.1, 1.5, 2.5)

    # 3. Broad terracotta cooking dish bowl resting on the three stones
    bowl_pts = set()
    for i in range(26):
        t = i / 25.0
        cy = 19.0 + t * 2.5
        rx = 12.2 - t * 3.4
        ry = 4.6 - t * 1.0
        for y in range(13, 27):
            for x in range(2, 30):
                if ((x - 15.5) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    bowl_pts.add((x, y))
    bowl_edges = boundary_4(bowl_pts, w, h)
    for x, y in bowl_pts - bowl_edges:
        u = (x - 15.5) / 12.2
        v = (y - 20.0) / 5.0
        lit = -0.72 * u - 0.35 * v
        if lit > 0.42:
            c = aka[6] if (x in (5, 6) and y in (20, 21)) else aka[5]
        elif lit > 0.12:
            c = aka[4]
        elif lit > -0.18:
            c = aka[3]
        elif lit > -0.45:
            c = aka[2]
        else:
            c = aka[1]
        set_px(img, x, y, c)
    for x, y in bowl_edges:
        set_px(img, x, y, aka[0])

    # 4. Glazed turquoise rim encircling the broad dish top
    rim_pts = set()
    for i in range(16):
        t = i / 15.0
        cy = 17.8 + t * 1.5
        rx = 13.2 - 0.3 * (t - 0.4) ** 2
        ry = 4.9 - 0.2 * (t - 0.4) ** 2
        for y in range(12, 26):
            for x in range(1, 31):
                if ((x - 15.5) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    rim_pts.add((x, y))
    rim_edges = boundary_4(rim_pts, w, h)
    for x, y in rim_pts - rim_edges:
        u = (x - 15.5) / 13.0
        v = (y - 17.8) / 4.9
        in_top_ring = ((x - 15.5) / 12.5) ** 2 + ((y - 17.8) / 4.6) ** 2 <= 1.0
        if in_top_ring:
            if u < -0.52 and -0.35 < v < 0.45:
                c = teal[5]
            elif -0.45 < u < -0.12 and v > 0.62:
                c = teal[5]
            elif u < -0.18:
                c = teal[4]
            elif u < 0.32:
                c = teal[3]
            elif u < 0.72:
                c = teal[2]
            else:
                c = teal[1]
        else:
            if u < -0.20:
                c = teal[3]
            elif u < 0.35:
                c = teal[2]
            else:
                c = teal[1]
        set_px(img, x, y, c)
    for x, y in rim_edges:
        set_px(img, x, y, teal[0])

    # 5. Tall conical terracotta lid rising to a blunt knob
    cone_pts = set()
    for i in range(61):
        t = i / 60.0
        cy = 6.0 + t * 11.6
        rx = 2.0 + 7.8 * (t ** 0.92)
        ry = 0.85 + 2.65 * (t ** 0.95)
        for y in range(4, 23):
            for x in range(4, 28):
                if ((x - 15.5) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    cone_pts.add((x, y))

    knob_pts = set()
    for i in range(21):
        s = i / 20.0
        cy = 3.4 + s * 2.4
        rx = 3.3 - 0.6 * (s ** 1.3)
        ry = 1.45 - 0.35 * (s ** 1.3)
        for y in range(1, 8):
            for x in range(11, 21):
                if ((x - 15.5) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    knob_pts.add((x, y))

    lid_pts = cone_pts | knob_pts
    lid_edges = boundary_4(lid_pts, w, h)

    for x, y in lid_pts - lid_edges:
        if (x, y) in knob_pts:
            in_knob_top = ((x - 15.5) / 2.7) ** 2 + ((y - 3.45) / 1.15) ** 2 <= 1.0
            if in_knob_top:
                if x in (15, 16) and y == 3:
                    c = aka[4]
                elif x <= 15:
                    c = aka[7]
                else:
                    c = aka[6]
            else:
                u = (x - 15.5) / 3.2
                if u < -0.35:
                    c = aka[6]
                elif u < 0.05:
                    c = aka[5]
                elif u < 0.45:
                    c = aka[3]
                else:
                    c = aka[2]
        else:
            t_approx = max(0.01, min(1.0, (y - 6.0) / 12.2))
            hw = 2.0 + 7.8 * (t_approx ** 0.92)
            u = (x - 15.5) / hw
            if u < -0.68:
                idx = 5
            elif u < -0.38:
                idx = 7 if (9 <= y <= 16 and abs(u + 0.53) < 0.11) else 6
            elif u < -0.05:
                idx = 5
            elif u < 0.28:
                idx = 4
            elif u < 0.58:
                idx = 3
            elif u < 0.80:
                idx = 2
            else:
                idx = 1

            # Overhang shadow directly beneath the blunt knob
            if y in (6, 7):
                idx = max(1, idx - 2)

            # Decorative wheel-thrown incised ring around mid-cone
            ring_d = ((x - 15.5) / 5.8) ** 2 + ((y - 12.2) / 2.05) ** 2
            if y >= 12 and 0.82 < ring_d < 1.18:
                idx = max(1, idx - 1)

            c = aka[idx]
        set_px(img, x, y, c)

    for x, y in lid_edges:
        set_px(img, x, y, aka[0])

    return img


def draw_papyrus_stalk(img, x_top, y_top, x_mid, y_mid, x_bot, y_bot):
    foliage = RAMP_RGBA["foliage"]
    straw = RAMP_RGBA["straw"]
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / span
        cx = ((1.0 - t) ** 2) * x_top + 2.0 * (1.0 - t) * t * x_mid + (t ** 2) * x_bot
        ix = int(round(cx))
        if y < y_top + 2:
            set_px(img, ix - 1, y, foliage[0])
            set_px(img, ix, y, foliage[2])
            set_px(img, ix + 1, y, foliage[0])
        elif y <= y_bot - 3:
            left_lit = foliage[6] if (0.22 < t < 0.65) else foliage[5]
            mid_tone = foliage[4] if (0.20 < t < 0.55) else foliage[3]
            if y == y_top + 2:
                left_lit = foliage[3]
                mid_tone = foliage[2]
            set_px(img, ix - 2, y, foliage[0])
            set_px(img, ix - 1, y, left_lit)
            set_px(img, ix, y, mid_tone)
            set_px(img, ix + 1, y, foliage[0])
        else:
            # Papery triangular basal sheath emerging from mud clump
            set_px(img, ix - 2, y, straw[0])
            set_px(img, ix - 1, y, straw[3] if y < y_bot else straw[2])
            set_px(img, ix, y, straw[2] if y < y_bot else straw[1])
            set_px(img, ix + 1, y, straw[0])
            if y == y_bot - 2:
                set_px(img, ix - 1, y - 1, straw[3])


def draw_papyrus_umbel(img, cx, cy, rx, ry):
    w, h = img.size
    foliage = RAMP_RGBA["foliage"]
    moss = RAMP_RGBA["moss"]
    straw = RAMP_RGBA["straw"]

    # Bract cup beneath the umbrella hub
    ix = int(round(cx))
    yc = int(round(cy + ry))
    set_px(img, ix - 1, yc, foliage[0])
    set_px(img, ix, yc, straw[3])
    set_px(img, ix + 1, yc, foliage[0])

    umbel_pts = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            if y <= cy:
                dy = (y - cy) / (ry * 0.88)
                if dx * dx + dy * dy <= 1.0:
                    umbel_pts.add((x, y))
            else:
                if abs(dx) <= 1.02:
                    max_dy = math.sqrt(max(0.0, 1.04 - dx * dx))
                    scallop = 0.30 if ((x + ix) % 2 == 0) else -0.06
                    if (y - cy) / ry <= max_dy + scallop:
                        umbel_pts.add((x, y))

    edges = boundary_4(umbel_pts, w, h)
    hx, hy = cx, cy + 0.32 * ry

    for x, y in umbel_pts - edges:
        ang = math.atan2((y - hy) / ry, (x - hx) / rx)
        dist = math.hypot((x - hx) / rx, (y - hy) / ry)
        spoke = int(round(ang * 6.0)) % 2

        if y <= cy + 0.35 * ry:
            # Flat 3/4 top plane of radiating umbrella filaments
            lit = -0.60 * ((x - cx) / rx) - 0.50 * ((y - cy) / ry)
            idx = 4 + (1 if lit > -0.05 else 0)
            if lit > 0.22 and spoke == 1:
                idx += 1
            elif lit < -0.35 and spoke == 0:
                idx -= 1
            idx = max(3, min(6, idx))
            c = foliage[idx]

            if dist < 0.22:
                c = foliage[6] if x <= cx else foliage[5]
            elif 0.68 < dist < 0.96 and (int(round(ang * 5.0)) % 3 == 0) and ((x + y) % 2 == 0):
                c = moss[5] if x <= cx else moss[4]
        else:
            # Drooping front ray skirt showing depth and ribs
            rib = (x + ix) % 2 == 0
            if x < cx - 0.18 * rx:
                c = foliage[4] if rib else foliage[2]
            elif x <= cx + 0.18 * rx:
                c = foliage[3] if rib else foliage[2]
            else:
                c = foliage[3] if rib else foliage[1]

        set_px(img, x, y, c)

    for x, y in edges:
        set_px(img, x, y, foliage[0])


def make_oasis_papyrus():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = RAMP_RGBA["ink"]
    pavement = RAMP_RGBA["pavement"]
    soil = RAMP_RGBA["soil"]

    # 1. Opaque contact shadow beneath muddy root clump
    shadow_pts = set()
    for y in range(25, 31):
        for x in range(5, 27):
            s1 = ((x - 15.5) / 9.8) ** 2 + ((y - 28.2) / 2.2) ** 2 <= 1.0
            s2 = ((x - 10.5) / 4.5) ** 2 + ((y - 28.5) / 1.6) ** 2 <= 1.0
            s3 = ((x - 20.5) / 4.5) ** 2 + ((y - 28.5) / 1.6) ** 2 <= 1.0
            if s1 or s2 or s3:
                shadow_pts.add((x, y))
    shadow_edges = boundary_4(shadow_pts, w, h)
    for x, y in shadow_pts:
        set_px(img, x, y, pavement[0] if (x, y) in shadow_edges else ink[0])

    # 2. Single muddy root clump with lumpy wet clods and creeping roots
    mud_pts = set()
    for y in range(22, 30):
        for x in range(6, 26):
            m1 = ((x - 15.5) / 5.6) ** 2 + ((y - 25.6) / 2.5) ** 2 <= 1.0
            m2 = ((x - 11.0) / 3.8) ** 2 + ((y - 26.5) / 2.0) ** 2 <= 1.0
            m3 = ((x - 20.0) / 3.8) ** 2 + ((y - 26.5) / 2.0) ** 2 <= 1.0
            m4 = ((x - 15.2) / 4.4) ** 2 + ((y - 27.2) / 1.9) ** 2 <= 1.0
            if m1 or m2 or m3 or m4:
                mud_pts.add((x, y))
    for rx, ry in [(7, 27), (8, 27), (23, 27), (24, 27), (13, 29), (18, 29)]:
        mud_pts.add((rx, ry))

    mud_edges = boundary_4(mud_pts, w, h)
    for x, y in mud_pts - mud_edges:
        if y <= 25 or (y == 26 and 12 <= x <= 17):
            c = soil[4] if x <= 15 else soil[3]
        else:
            if x < 12:
                c = soil[3]
            elif x <= 18:
                c = soil[2]
            else:
                c = soil[1]
        set_px(img, x, y, c)

    for hx, hy, hc in [
        (10, 25, soil[5]),
        (14, 24, soil[5]),
        (15, 24, soil[4]),
        (19, 25, soil[4]),
        (13, 26, soil[1]),
        (18, 26, soil[1]),
    ]:
        if (hx, hy) in mud_pts - mud_edges:
            set_px(img, hx, hy, hc)

    for x, y in mud_edges:
        set_px(img, x, y, soil[0])

    # 3. Three stout green stalks and flat umbrella-shaped heads at 3 heights
    # Tallest stalk (back-center) + medium stalk (right)
    draw_papyrus_stalk(img, 14.5, 7, 14.8, 16, 15.5, 25)
    draw_papyrus_stalk(img, 23.5, 13, 21.8, 19, 18.8, 25)

    # Tallest umbrella head (y ~ 2..9) and medium umbrella head (y ~ 9..15)
    draw_papyrus_umbel(img, 14.5, 5.2, 8.2, 3.1)
    draw_papyrus_umbel(img, 23.5, 11.8, 6.8, 2.7)

    # Lowest stalk (front-left) and lowest umbrella head (y ~ 13..19)
    draw_papyrus_stalk(img, 7.5, 17, 9.6, 21, 12.2, 25)
    draw_papyrus_umbel(img, 7.5, 15.8, 6.5, 2.6)

    # Anchor mud nodules overlapping front base of sheaths so stalks root inside clump
    for mx, my, mc in [
        (11, 25, soil[4]),
        (12, 26, soil[2]),
        (15, 25, soil[4]),
        (16, 26, soil[2]),
        (19, 25, soil[3]),
        (20, 26, soil[1]),
    ]:
        set_px(img, mx, my, mc)

    return img


def make_caravan_flatbread_stack():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = RAMP_RGBA["ink"]
    soil = RAMP_RGBA["soil"]
    straw = RAMP_RGBA["straw"]
    cha = RAMP_RGBA["cha"]
    cream = RAMP_RGBA["cream"]

    # 1. Soft opaque contact shadow under the low platter
    for x in range(4, 28):
        set_px(img, x, 14, soil[0] if (x < 7 or x > 24) else ink[0])
    for x in range(8, 24):
        set_px(img, x, 15, soil[0] if (x < 11 or x > 20) else ink[0])

    # 2. Low woven reed platter cradling the flatbread stack
    platter_pts = set()
    for i in range(11):
        t = i / 10.0
        cy = 10.1 + t * 1.1
        rx = 14.6 - t * 0.8
        ry = 3.1 - t * 0.1
        for y in range(6, 15):
            for x in range(1, 31):
                if ((x - 15.5) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    platter_pts.add((x, y))

    platter_edges = boundary_4(platter_pts, w, h)
    for x, y in platter_pts - platter_edges:
        in_well = ((x - 15.5) / 11.4) ** 2 + ((y - 10.1) / 2.1) ** 2 <= 1.0
        weave = ((x // 2) + y) % 2
        if in_well:
            c = straw[2] if weave == 1 else straw[1]
        else:
            if x < 11:
                c = straw[5] if (weave == 1 and y <= 11) else (straw[4] if weave == 1 else straw[3])
            elif x <= 20:
                c = straw[4] if weave == 1 else straw[2]
            else:
                c = straw[3] if weave == 1 else straw[1]
        set_px(img, x, y, c)
    for x, y in platter_edges:
        set_px(img, x, y, straw[0])

    # Helper for broad stacked flatbread layers
    def draw_flatbread_layer(cx, cy, rx, ry, wave_phase):
        pts = set()
        for y in range(2, 14):
            for x in range(3, 29):
                ry_w = ry + 0.14 * math.sin(x * 0.75 + wave_phase)
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry_w) ** 2 <= 1.0:
                    pts.add((x, y))
        edges = boundary_4(pts, w, h)
        interior = pts - edges
        for x, y in interior:
            u = (x - cx) / rx
            v = (y - cy) / ry
            if u < -0.30 and v < 0.35:
                c = cream[5]
            elif u < 0.25:
                c = cha[7]
            elif u < 0.65:
                c = cha[6]
            else:
                c = cha[5]
            # Plump front dough rim shading
            if v > 0.58:
                c = cha[7] if u < -0.15 else (cha[6] if u < 0.35 else cha[5])
            set_px(img, x, y, c)
        for x, y in edges:
            set_px(img, x, y, cha[0])
        return pts, interior

    # 3. Three broad stacked loaves in the platter
    draw_flatbread_layer(15.5, 9.5, 11.3, 2.9, 0.0)
    draw_flatbread_layer(15.6, 7.9, 11.1, 2.8, 1.4)
    loaf3_pts, loaf3_int = draw_flatbread_layer(15.5, 6.2, 10.8, 2.75, 2.6)

    # Baked charred blisters on exposed right/front top plane of Loaf 3
    loaf3_blisters = [
        (21, 5, cream[5]), (22, 5, cha[1]), (23, 5, cha[2]),
        (18, 6, cream[5]), (19, 6, cha[1]), (20, 6, cha[3]),
        (23, 6, cha[7]), (24, 6, cha[2]),
        (13, 7, cream[5]), (14, 7, cha[2]), (15, 7, cha[4]),
        (17, 5, cha[5]), (25, 6, cha[5]),
    ]
    for bx, by, bc in loaf3_blisters:
        if (bx, by) in loaf3_int:
            set_px(img, bx, by, bc)

    # 4. Top loaf folded back into a thick half-moon on the upper-left/back
    def y_fold_line(x):
        return 6.35 - 0.13 * (x - 6.0) + 0.22 * math.sin((x - 6.0) * 0.28)

    halfmoon_pts = set()
    for y in range(1, 8):
        for x in range(5, 23):
            in_arch = ((x - 13.8) / 8.5) ** 2 + ((y - 4.65) / 3.6) ** 2 <= 1.0
            if in_arch and y <= y_fold_line(x):
                halfmoon_pts.add((x, y))

    # Drop shadow cast by the thick folded half-moon onto Loaf 3's top plane
    for x, y in halfmoon_pts:
        if (x, y + 1) not in halfmoon_pts and (x, y + 1) in loaf3_int:
            set_px(img, x, y + 1, cha[4] if x < 15 else cha[3])

    hm_edges = boundary_4(halfmoon_pts, w, h)
    hm_int = halfmoon_pts - hm_edges

    for x, y in hm_int:
        yf = y_fold_line(x)
        dist_to_fold = yf - y
        u = (x - 13.5) / 8.5
        if dist_to_fold <= 1.85:
            # Plump 180-degree folded roll along the front crease
            if u < -0.15:
                c = cream[6]
            elif u < 0.35:
                c = cream[5]
            else:
                c = cha[7]
        else:
            # Sunlit top plane of the folded half-moon
            if u < -0.20:
                c = cream[5]
            elif u < 0.30:
                c = cha[7]
            else:
                c = cha[6]
        set_px(img, x, y, c)

    # Charred oven blisters and toasted patches on the half-moon top plane
    hm_blisters = [
        (10, 3, cream[6]), (11, 3, cha[1]), (12, 3, cha[2]),
        (14, 2, cream[6]), (15, 2, cha[2]),
        (15, 4, cream[6]), (16, 4, cha[1]), (17, 4, cha[3]),
        (8, 3, cream[5]), (8, 4, cha[2]),
        (13, 4, cha[5]), (18, 3, cha[5]),
    ]
    for bx, by, bc in hm_blisters:
        if (bx, by) in hm_int:
            set_px(img, bx, by, bc)

    for x, y in hm_edges:
        set_px(img, x, y, cha[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-desert-tagine", (32, 32), make_desert_tagine()),
        ("fa-oasis-papyrus", (32, 32), make_oasis_papyrus()),
        ("fa-caravan-flatbread-stack", (32, 16), make_caravan_flatbread_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()