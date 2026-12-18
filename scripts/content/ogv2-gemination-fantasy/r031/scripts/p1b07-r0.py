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
ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def render_masked_layer(img, interior_map, outline_col, eight_conn=False):
    w, h = img.size
    neighbors = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if eight_conn:
        neighbors += [(-1, -1), (1, -1), (-1, 1), (1, 1)]
    for (x, y) in interior_map:
        for dx, dy in neighbors:
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in interior_map:
                img.putpixel((nx, ny), outline_col)
    for (x, y), col in interior_map.items():
        if 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), col)


def draw_shadow_ellipse(img, cx, cy, rx, ry, outer_col, inner_col):
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                img.putpixel((x, y), inner_col if d <= 0.48 else outer_col)


def quad_bezier(p0, p1, p2, t):
    u = 1.0 - t
    return (
        u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
        u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1],
    )


def cubic_bezier(p0, p1, p2, p3, t):
    u = 1.0 - t
    return (
        (u ** 3) * p0[0] + 3 * (u ** 2) * t * p1[0] + 3 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0],
        (u ** 3) * p0[1] + 3 * (u ** 2) * t * p1[1] + 3 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1],
    )


def draw_fire_bucket_stand():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    kuro = PAL["kuro"]
    red = PAL["red"]
    wood = PAL["wood"]
    straw = PAL["straw"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadows under splayed feet and floating buckets
    draw_shadow_ellipse(img, 3.8, 25.8, 2.8, 1.4, asphalt[2], asphalt[1])
    draw_shadow_ellipse(img, 9.5, 28.8, 3.0, 1.4, asphalt[2], asphalt[1])
    draw.line([(4, 26), (9, 28)], fill=asphalt[2], width=2)

    draw_shadow_ellipse(img, 43.2, 25.8, 2.8, 1.4, asphalt[2], asphalt[1])
    draw_shadow_ellipse(img, 37.5, 28.8, 3.0, 1.4, asphalt[2], asphalt[1])
    draw.line([(43, 26), (38, 28)], fill=asphalt[2], width=2)

    # Drop shadows on floor below hanging buckets (buckets end at y=26, shadow at y=28..30)
    draw_shadow_ellipse(img, 16.5, 29.0, 4.2, 1.4, asphalt[2], asphalt[1])
    draw_shadow_ellipse(img, 30.5, 29.0, 4.2, 1.4, asphalt[2], asphalt[1])

    # 2. Back splayed iron feet (left back & right back)
    back_feet = {}
    for step in range(16):
        t = step / 15.0
        lx = 6.5 - 3.5 * t
        ly = 21.0 + 4.2 * t
        rx = 40.5 + 3.5 * t
        ry = 21.0 + 4.2 * t
        for y in range(20, 27):
            for x in range(1, 47):
                if math.hypot(x - lx, y - ly) <= 1.05:
                    back_feet[(x, y)] = kuro[3] if (y - ly) < 0 else kuro[2]
                if math.hypot(x - rx, y - ry) <= 1.05:
                    back_feet[(x, y)] = kuro[3] if (y - ry) < 0 else kuro[1]
    # Flat splayed rear footpads
    for x in (2, 3, 4):
        back_feet[(x, 25)] = kuro[3] if x < 4 else kuro[2]
    for x in (43, 44, 45):
        back_feet[(x, 25)] = kuro[3] if x == 43 else kuro[1]
    render_masked_layer(img, back_feet, kuro[0])

    # 3. Upright iron posts + horizontal 3/4 top rail + corner gussets
    frame = {}
    # Left upright post (interior x=6..7, outline x=5,8)
    for y in range(5, 22):
        frame[(6, y)] = kuro[4] if y < 16 else kuro[3]
        frame[(7, y)] = kuro[2]
    # Right upright post (interior x=40..41, outline x=39,42)
    for y in range(5, 22):
        frame[(40, y)] = kuro[3]
        frame[(41, y)] = kuro[1]

    # Forged corner brackets under rail
    frame[(8, 6)] = kuro[2]
    frame[(9, 6)] = kuro[2]
    frame[(8, 7)] = kuro[1]
    frame[(39, 6)] = kuro[2]
    frame[(38, 6)] = kuro[1]
    frame[(39, 7)] = kuro[1]

    # Top horizontal rail (y=4 is visible top plane, y=5 is front face; outlines at y=3, y=6)
    for x in range(4, 44):
        if x < 18:
            top_c = kuro[5]
        elif x < 34:
            top_c = kuro[4]
        else:
            top_c = kuro[3]
        frame[(x, 4)] = top_c
        frame[(x, 5)] = kuro[2] if x < 28 else kuro[1]

    # End ball finials on rail
    for fx in (3, 44):
        frame[(fx, 3)] = kuro[5] if fx == 3 else kuro[4]
        frame[(fx, 4)] = kuro[4] if fx == 3 else kuro[3]
        frame[(fx, 5)] = kuro[2] if fx == 3 else kuro[1]
    frame[(2, 4)] = kuro[5]
    frame[(45, 4)] = kuro[2]

    render_masked_layer(img, frame, kuro[0])
    # Specular glints on top-left of iron rail & finial
    put_px(img, 3, 3, kuro[6])
    for x in (6, 7, 8, 11, 12, 22, 23):
        put_px(img, x, 4, kuro[6])

    # 4. Front splayed iron feet + forged joint collars at y=20..22
    front_feet = {}
    for step in range(18):
        t = step / 17.0
        lx = 6.6 + 3.1 * t
        ly = 21.0 + 7.2 * t
        rx = 40.4 - 3.1 * t
        ry = 21.0 + 7.2 * t
        for y in range(20, 30):
            for x in range(4, 44):
                if math.hypot(x - lx, y - ly) <= 1.05:
                    front_feet[(x, y)] = kuro[4] if (x - lx) < 0 else kuro[2]
                if math.hypot(x - rx, y - ry) <= 1.05:
                    front_feet[(x, y)] = kuro[3] if (x - rx) < 0 else kuro[1]
    # Joint collars
    for x in (6, 7):
        front_feet[(x, 20)] = kuro[5] if x == 6 else kuro[3]
        front_feet[(x, 21)] = kuro[3] if x == 6 else kuro[2]
    for x in (40, 41):
        front_feet[(x, 20)] = kuro[4] if x == 40 else kuro[2]
        front_feet[(x, 21)] = kuro[2] if x == 40 else kuro[1]
    # Flat front footpads
    for x in (9, 10, 11):
        front_feet[(x, 28)] = kuro[4] if x == 9 else kuro[2]
    for x in (36, 37, 38):
        front_feet[(x, 28)] = kuro[3] if x == 36 else kuro[1]
    render_masked_layer(img, front_feet, kuro[0])

    # 5. Two hanging red leather fire buckets with broad handles & rounded bottoms
    def draw_bucket(x0):
        # Broad leather handle arching from rim ears up to rail hook
        strap = {}
        p_left = (x0 + 1.0, 14.2)
        p_top_l = (x0 + 2.2, 6.2)
        p_top_r = (x0 + 8.8, 6.2)
        p_right = (x0 + 10.0, 14.2)
        for step in range(45):
            t = step / 44.0
            bx, by = cubic_bezier(p_left, p_top_l, p_top_r, p_right, t)
            for y in range(5, 16):
                for x in range(x0, x0 + 12):
                    # Broad 2px interior strap (+ 1px wood[0] outline = 4px broad handle)
                    if abs(x - bx) <= 0.85 and abs(y - by) <= 0.85:
                        if y <= 8:
                            strap[(x, y)] = wood[5] if x < x0 + 6 else wood[4]
                        elif x < x0 + 6:
                            strap[(x, y)] = wood[5] if (x - bx) < 0.1 else wood[3]
                        else:
                            strap[(x, y)] = wood[4] if (x - bx) < 0 else wood[2]
        render_masked_layer(img, strap, wood[0])

        # Iron hook wrapping over rail at x0+5..x0+6, holding the broad leather handle
        put_px(img, x0 + 5, 3, kuro[0])
        put_px(img, x0 + 6, 3, kuro[0])
        put_px(img, x0 + 5, 4, kuro[6])
        put_px(img, x0 + 6, 4, kuro[4])
        put_px(img, x0 + 5, 5, kuro[3])
        put_px(img, x0 + 6, 5, kuro[1])
        put_px(img, x0 + 5, 6, kuro[4])
        put_px(img, x0 + 6, 6, kuro[2])
        put_px(img, x0 + 5, 7, kuro[5])
        put_px(img, x0 + 6, 7, kuro[0])
        put_px(img, x0 + 5, 8, kuro[0])

        # Red leather bucket body with 3/4 elliptical top opening & rounded hemispherical bottom
        body = {}
        row_spans = {
            13: (3, 8),
            14: (2, 9),
            15: (1, 10),
            16: (1, 10),
            17: (1, 10),
            18: (1, 10),
            19: (1, 10),
            20: (1, 10),
            21: (1, 10),
            22: (2, 9),
            23: (2, 9),
            24: (3, 8),
            25: (4, 7),
        }
        for y, (c_min, c_max) in row_spans.items():
            for c in range(c_min, c_max + 1):
                # Cylindrical + spherical bottom shading from top-left light
                nx = (c - 5.5) / 5.0
                ny = max(0.0, (y - 19.0) / 6.5)
                light = -0.68 * nx - 0.52 * ny + 0.22
                if light > 0.52:
                    shade = red[4]
                elif light > 0.14:
                    shade = red[3]
                elif light > -0.24:
                    shade = red[2]
                else:
                    shade = red[1]
                body[(x0 + c, y)] = shade

        render_masked_layer(img, body, red[0])

        # Carve & shade 3/4 top plane: rolled leather rim + dark hollow bucket interior
        # Back rolled rim (y=13)
        for c in range(3, 9):
            put_px(img, x0 + c, 13, red[4] if c < 6 else red[3])
        # Hollow interior opening (y=14..15): left-inside shadowed, back-right inner wall softly lit
        put_px(img, x0 + 2, 14, red[4])
        put_px(img, x0 + 3, 14, red[0])
        put_px(img, x0 + 4, 14, red[1])
        put_px(img, x0 + 5, 14, red[1])
        put_px(img, x0 + 6, 14, red[2])
        put_px(img, x0 + 7, 14, red[2])
        put_px(img, x0 + 8, 14, red[1])
        put_px(img, x0 + 9, 14, red[3])

        put_px(img, x0 + 1, 15, red[4])
        put_px(img, x0 + 2, 15, red[3])
        put_px(img, x0 + 3, 15, red[1])
        put_px(img, x0 + 4, 15, red[0])
        put_px(img, x0 + 5, 15, red[1])
        put_px(img, x0 + 6, 15, red[1])
        put_px(img, x0 + 7, 15, red[2])
        put_px(img, x0 + 8, 15, red[1])
        put_px(img, x0 + 9, 15, red[2])
        put_px(img, x0 + 10, 15, red[2])

        # Front rolled leather rim lip (y=16) + under-rim crease (y=17)
        put_px(img, x0 + 1, 16, red[4])
        put_px(img, x0 + 2, 16, red[5])
        put_px(img, x0 + 3, 16, red[5])
        put_px(img, x0 + 4, 16, red[5])
        put_px(img, x0 + 5, 16, red[4])
        put_px(img, x0 + 6, 16, red[4])
        put_px(img, x0 + 7, 16, red[3])
        put_px(img, x0 + 8, 16, red[3])
        put_px(img, x0 + 9, 16, red[2])
        put_px(img, x0 + 10, 16, red[1])

        for c in range(2, 10):
            put_px(img, x0 + c, 17, red[2] if c < 6 else red[1])

        # Specular leather sheen on upper-left rounded wall & stitched leather band at y=20
        put_px(img, x0 + 2, 18, red[5])
        put_px(img, x0 + 3, 18, red[5])
        put_px(img, x0 + 2, 19, red[5])
        put_px(img, x0 + 3, 21, red[4])
        for c in (2, 4, 6, 8):
            put_px(img, x0 + c, 20, red[2] if c < 6 else red[1])
        for c in (3, 5, 7):
            put_px(img, x0 + c, 20, red[4] if c == 3 else (red[3] if c == 5 else red[2]))

        # Broad handle ear tabs & brass rivets on left and right sides of bucket rim
        put_px(img, x0 + 1, 15, wood[4])
        put_px(img, x0 + 1, 16, straw[4])
        put_px(img, x0 + 0, 15, wood[0])
        put_px(img, x0 + 0, 16, wood[0])

        put_px(img, x0 + 10, 15, wood[2])
        put_px(img, x0 + 10, 16, straw[3])
        put_px(img, x0 + 11, 15, wood[0])
        put_px(img, x0 + 11, 16, wood[0])

    draw_bucket(11)
    draw_bucket(25)

    return img


def draw_silver_candle_crowns():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    asphalt = PAL["asphalt"]

    # 1. Contact shadow on ground under circular ring base (preserving open center transparency!)
    cx, cy_sh = 15.5, 22.8
    for y in range(17, 30):
        for x in range(4, 28):
            d_out = ((x - cx) / 10.2) ** 2 + ((y - cy_sh) / 5.8) ** 2
            d_in = ((x - cx) / 3.4) ** 2 + ((y - 21.8) / 1.5) ** 2
            if d_out <= 1.0 and d_in >= 1.0:
                img.putpixel((x, y), asphalt[1] if d_out < 0.72 else asphalt[2])
    # Contact shadows under the two low front arm curls
    draw_shadow_ellipse(img, 7.5, 28.5, 2.8, 1.3, asphalt[2], asphalt[1])
    draw_shadow_ellipse(img, 23.5, 28.5, 2.8, 1.3, asphalt[2], asphalt[1])

    # 2. Stout Back-Center Arm #1 (curling up from back of ring to top-center cup)
    arm1 = {}
    for y in range(6, 17):
        # Scrolled stout profile widening mid-curl at y=10..13
        half_w = 1.6 if 9 <= y <= 13 else 1.1
        for x in range(13, 19):
            if abs(x - 15.5) <= half_w:
                if x <= 14:
                    arm1[(x, y)] = steel[5]
                elif x == 15:
                    arm1[(x, y)] = steel[6] if y < 12 else steel[5]
                elif x == 16:
                    arm1[(x, y)] = steel[3]
                else:
                    arm1[(x, y)] = steel[2]
    render_masked_layer(img, arm1, steel[0])

    # 3. Circular Silver Base Ring with Open Center (CSG 3D hollow cylinder in 3/4 view)
    ring = {}
    rcx, rcy_top, rcy_bot = 15.5, 21.0, 22.8
    rx_out, ry_out = 9.0, 4.8
    rx_in, ry_in = 5.3, 2.7

    def in_ring_slice(px, py, cy_c):
        do = ((px - rcx) / rx_out) ** 2 + ((py - cy_c) / ry_out) ** 2
        di = ((px - rcx) / rx_in) ** 2 + ((py - cy_c) / ry_in) ** 2
        return do <= 1.0 and di >= 1.0

    for y in range(15, 29):
        for x in range(5, 27):
            in_top = in_ring_slice(x, y, rcy_top)
            in_mid = in_ring_slice(x, y, 0.5 * (rcy_top + rcy_bot))
            in_bot = in_ring_slice(x, y, rcy_bot)
            if in_top:
                # Top flat face of unfinished hammered silver ring
                ang_light = -0.65 * ((x - rcx) / rx_out) - 0.55 * ((y - rcy_top) / ry_out)
                # Subtle unfinished hammered facets
                facet = ((x + y) % 3 == 0)
                if ang_light > 0.35:
                    col = steel[6] if not facet else steel[5]
                elif ang_light > 0.0:
                    col = steel[5] if not facet else steel[4]
                elif ang_light > -0.35:
                    col = steel[4] if not facet else steel[3]
                else:
                    col = steel[3] if not facet else steel[2]
                ring[(x, y)] = col
            elif in_mid or in_bot:
                # Vertical front wall OR inner back rim wall inside the open center
                if y < rcy_top + 1.0:
                    # Inner vertical back wall of the open center hole (lit on right-back)
                    ring[(x, y)] = steel[2] if x < 15 else (steel[4] if x > 16 else steel[3])
                else:
                    # Outer front vertical edge of the circular base
                    ring[(x, y)] = steel[3] if x < 13 else (steel[2] if x < 19 else steel[1])

    render_masked_layer(img, ring, steel[0])

    # Crisp rim separation & unfinished weld bosses on the circular base
    for x in range(12, 20):
        if (x, 18) in ring and (x, 19) in ring:
            put_px(img, x, 18, steel[5] if x < 16 else steel[4])
    for x in range(9, 23):
        if (x, 25) in ring and (x, 26) in ring:
            put_px(img, x, 25, coolwhite[5] if 10 <= x <= 14 else (steel[5] if x < 18 else steel[3]))
    # Unfinished weld collar at back-center arm joint
    for x in range(14, 18):
        put_px(img, x, 16, steel[5] if x < 16 else steel[3])
        put_px(img, x, 17, steel[2])

    # 4. Helper for stout upward-curling scroll arms (Bezier curve with thick metallic shading)
    def draw_stout_arm(p0, p1, p2, p3, is_left):
        arm = {}
        for step in range(45):
            t = step / 44.0
            bx, by = cubic_bezier(p0, p1, p2, p3, t)
            r = 1.32 - 0.18 * t
            for y in range(max(0, int(by - 3)), min(32, int(by + 4))):
                for x in range(max(0, int(bx - 3)), min(32, int(bx + 4))):
                    if math.hypot(x - bx, y - by) <= r:
                        dx = x - bx
                        dy = y - by
                        light = -0.6 * dx - 0.65 * dy
                        if light > 0.45:
                            c = steel[6]
                        elif light > 0.05:
                            c = steel[5]
                        elif light > -0.35:
                            c = steel[3] if is_left else steel[4]
                        else:
                            c = steel[2] if is_left else steel[1]
                        arm[(x, y)] = c
        render_masked_layer(img, arm, steel[0])

    # Upper-Left Arm #2 & Upper-Right Arm #3
    draw_stout_arm((8.0, 17.8), (2.4, 15.8), (2.4, 13.0), (4.5, 11.2), True)
    draw_stout_arm((23.0, 17.8), (28.6, 15.8), (28.6, 13.0), (26.5, 11.2), False)
    # Unfinished forged clamp collars on upper-left & upper-right ring attachments
    for dx, bx in [(-1, 8), (0, 8), (0, 23), (1, 23)]:
        put_px(img, bx + dx, 17, steel[5] if bx == 8 else steel[4])
        put_px(img, bx + dx, 18, steel[3] if bx == 8 else steel[2])

    # Front-Left Arm #4 & Front-Right Arm #5 (curling downward then sweeping upward)
    draw_stout_arm((10.8, 25.0), (8.6, 28.0), (6.0, 27.0), (6.5, 23.0), True)
    draw_stout_arm((20.2, 25.0), (22.4, 28.0), (25.0, 27.0), (24.5, 23.0), False)
    # Unfinished forged clamp collars on front-left & front-right ring attachments
    put_px(img, 10, 24, steel[5])
    put_px(img, 11, 24, steel[4])
    put_px(img, 11, 25, steel[2])
    put_px(img, 20, 24, steel[4])
    put_px(img, 21, 24, steel[3])
    put_px(img, 20, 25, steel[1])

    # 5. Five Empty Silver Candle Cups (8x6 px each, wide 3/4 open top rim + dark empty socket)
    def draw_empty_candle_cup(x0, y0):
        # Back rim outline
        for c in range(2, 6):
            put_px(img, x0 + c, y0, steel[0])
        # Row +1: upper elliptical rim & empty socket back wall
        put_px(img, x0 + 1, y0 + 1, steel[0])
        put_px(img, x0 + 2, y0 + 1, steel[5])
        put_px(img, x0 + 3, y0 + 1, steel[2])
        put_px(img, x0 + 4, y0 + 1, steel[2])
        put_px(img, x0 + 5, y0 + 1, steel[4])
        put_px(img, x0 + 6, y0 + 1, steel[0])
        # Row +2: widest rim & deep empty hollow center
        put_px(img, x0 + 0, y0 + 2, steel[0])
        put_px(img, x0 + 1, y0 + 2, coolwhite[5])
        put_px(img, x0 + 2, y0 + 2, steel[0])
        put_px(img, x0 + 3, y0 + 2, steel[0])
        put_px(img, x0 + 4, y0 + 2, steel[1])
        put_px(img, x0 + 5, y0 + 2, steel[1])
        put_px(img, x0 + 6, y0 + 2, steel[3])
        put_px(img, x0 + 7, y0 + 2, steel[0])
        # Row +3: flared front bobeche lip catching top-left light
        put_px(img, x0 + 0, y0 + 3, steel[0])
        put_px(img, x0 + 1, y0 + 3, steel[5])
        put_px(img, x0 + 2, y0 + 3, coolwhite[5])
        put_px(img, x0 + 3, y0 + 3, steel[6])
        put_px(img, x0 + 4, y0 + 3, steel[4])
        put_px(img, x0 + 5, y0 + 3, steel[3])
        put_px(img, x0 + 6, y0 + 3, steel[2])
        put_px(img, x0 + 7, y0 + 3, steel[0])
        # Row +4: lower rounded cup bowl
        put_px(img, x0 + 1, y0 + 4, steel[0])
        put_px(img, x0 + 2, y0 + 4, steel[5])
        put_px(img, x0 + 3, y0 + 4, steel[4])
        put_px(img, x0 + 4, y0 + 4, steel[2])
        put_px(img, x0 + 5, y0 + 4, steel[1])
        put_px(img, x0 + 6, y0 + 4, steel[0])
        # Row +5: stout bottom cup socket collar
        put_px(img, x0 + 2, y0 + 5, steel[0])
        put_px(img, x0 + 3, y0 + 5, steel[4])
        put_px(img, x0 + 4, y0 + 5, steel[2])
        put_px(img, x0 + 5, y0 + 5, steel[0])

    draw_empty_candle_cup(12, 1)   # Back-Center
    draw_empty_candle_cup(1, 6)    # Upper-Left
    draw_empty_candle_cup(23, 6)   # Upper-Right
    draw_empty_candle_cup(3, 18)   # Front-Left
    draw_empty_candle_cup(21, 18)  # Front-Right

    return img


def draw_forge_oil_can():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    aka = PAL["aka"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    cx = 16.5

    # 1. Soft opaque contact shadow under the flat circular base
    draw_shadow_ellipse(img, cx + 0.6, 25.5, 9.8, 4.6, asphalt[2], asphalt[1])

    # 2. Flat Circular Copper Base Flange (wider footplate protruding around the squat drum)
    base_plate = {}
    rx_base, ry_base = 8.4, 4.1
    for y in range(19, 30):
        for x in range(6, 27):
            d_top = ((x - cx) / rx_base) ** 2 + ((y - 24.0) / ry_base) ** 2
            d_bot = ((x - cx) / rx_base) ** 2 + ((y - 25.2) / ry_base) ** 2
            if d_top <= 1.0:
                nx = (x - cx) / rx_base
                if nx < -0.35:
                    base_plate[(x, y)] = aka[6]
                elif nx < 0.15:
                    base_plate[(x, y)] = aka[5]
                elif nx < 0.55:
                    base_plate[(x, y)] = aka[4]
                else:
                    base_plate[(x, y)] = aka[2]
            elif d_bot <= 1.0 and y > 24:
                nx = (x - cx) / rx_base
                base_plate[(x, y)] = aka[4] if nx < -0.2 else (aka[2] if nx < 0.35 else aka[1])
    render_masked_layer(img, base_plate, aka[0])

    # 3. Squat Cylindrical Copper Drum + Clearly Visible 3/4 Domed Top Shoulder Plane
    drum = {}
    rx_drum, ry_drum = 6.6, 3.5
    cy_top = 15.5
    cy_bot = 23.6

    for y in range(11, 28):
        for x in range(8, 25):
            # Slight dome lift near center of top plane
            r_norm_x = abs(x - cx) / rx_drum
            dome_lift = 0.9 * max(0.0, 1.0 - r_norm_x ** 2)
            d_top = ((x - cx) / rx_drum) ** 2 + ((y - (cy_top - dome_lift)) / ry_drum) ** 2
            d_bot = ((x - cx) / rx_drum) ** 2 + ((y - cy_bot) / ry_drum) ** 2
            in_cyl = (abs(x - cx) <= rx_drum) and (cy_top <= y <= cy_bot)

            if d_top <= 1.0:
                # 3/4 Top Shoulder Plane (about 40% of total height)
                nx = (x - cx) / rx_drum
                ny = (y - (cy_top - dome_lift)) / ry_drum
                light = -0.62 * nx - 0.58 * ny + 0.25
                if light > 0.62:
                    col = aka[6]
                elif light > 0.25:
                    col = aka[5]
                elif light > -0.15:
                    col = aka[4]
                else:
                    col = aka[3]
                drum[(x, y)] = col
            elif in_cyl or (d_bot <= 1.0 and y > cy_top):
                # Squat Vertical Front Copper Wall
                nx = (x - cx) / rx_drum
                if -0.68 <= nx <= -0.32:
                    col = aka[6]
                elif -0.32 < nx <= 0.05:
                    col = aka[5]
                elif -0.90 <= nx < -0.68:
                    col = aka[5]
                elif 0.05 < nx <= 0.42:
                    col = aka[4]
                elif 0.42 < nx <= 0.74:
                    col = aka[2]
                else:
                    col = aka[1]
                drum[(x, y)] = col

    render_masked_layer(img, drum, aka[0])

    # Crisp rolled shoulder seam ridge separating 3/4 top plane from squat vertical front wall
    for x in range(10, 24):
        nx = (x - cx) / rx_drum
        if abs(nx) <= 0.98:
            sy = int(round(cy_top + ry_drum * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if 10 <= x <= 14:
                put_px(img, x, sy, aka[7])
                put_px(img, x, sy + 1, aka[4])
            elif 15 <= x <= 18:
                put_px(img, x, sy, aka[6])
                put_px(img, x, sy + 1, aka[3])
            else:
                put_px(img, x, sy, aka[4])
                put_px(img, x, sy + 1, aka[2])

    # Specular vertical metallic copper sheen & subtle hammered forge texture on squat drum
    for y in range(19, 25):
        put_px(img, 12, y, aka[7] if y < 23 else aka[6])
    put_px(img, 15, 22, aka[4])
    put_px(img, 18, 21, aka[3])
    put_px(img, 20, 23, aka[1])
    # Specular highlight on protruding front-left flat circular base flange
    put_px(img, 9, 26, aka[7])
    put_px(img, 10, 27, aka[7])
    put_px(img, 11, 27, aka[6])

    # 4. Broad Copper Strap Handle on the Right Shoulder (3D flat ribbon loop with open hole)
    handle = {}
    # Ribbon loop outer curve from upper-right shoulder (23, 14) out to x=29 and down to (23, 23)
    for y in range(13, 25):
        for x in range(23, 30):
            # Outer rounded D-loop boundary
            in_outer = False
            if 15 <= y <= 21 and x <= 29:
                in_outer = True
            elif y == 14 and 23 <= x <= 28:
                in_outer = True
            elif y == 13 and 24 <= x <= 27:
                in_outer = True
            elif y == 22 and 23 <= x <= 28:
                in_outer = True
            elif y == 23 and 23 <= x <= 27:
                in_outer = True

            # Inner window hole (x=24..26, y=16..20)
            in_hole = (24 <= x <= 26 and 16 <= y <= 20) or (x == 27 and 17 <= y <= 19)

            if in_outer and not in_hole and (x, y) not in drum:
                # Top broad ribbon face (y=13..15) catches bright top-left light; vertical broad strap shaded 3D
                if y <= 14:
                    handle[(x, y)] = aka[6] if x <= 26 else aka[5]
                elif y == 15:
                    handle[(x, y)] = aka[5] if x <= 27 else aka[4]
                elif y <= 19:
                    handle[(x, y)] = aka[5] if x == 28 else aka[3]
                elif y <= 21:
                    handle[(x, y)] = aka[4] if x == 28 else aka[2]
                else:
                    handle[(x, y)] = aka[2] if x <= 26 else aka[1]

    render_masked_layer(img, handle, aka[0])
    # Clean transparent window inside the broad handle loop (guaranteeing crisp silhouette)
    for hy in range(17, 20):
        put_px(img, 25, hy, (0, 0, 0, 0))
        put_px(img, 26, hy, aka[0])
    put_px(img, 25, 16, aka[0])
    put_px(img, 25, 20, aka[0])
    # Upper & lower copper handle attachment tabs + specular rivets on right shoulder/wall
    put_px(img, 23, 14, aka[6])
    put_px(img, 24, 14, aka[7])
    put_px(img, 23, 15, aka[4])
    put_px(img, 23, 22, aka[3])
    put_px(img, 24, 22, aka[5])

    # 5. Central Brass Threaded Filler Screw-Cap on Top Plane
    cap = {}
    for y in range(12, 16):
        for x in range(14, 20):
            d_ct = ((x - cx) / 2.4) ** 2 + ((y - 13.0) / 1.3) ** 2
            d_cb = ((x - cx) / 2.4) ** 2 + ((y - 14.3) / 1.3) ** 2
            if d_ct <= 1.0:
                cap[(x, y)] = yellow[5] if x <= 16 else yellow[4]
            elif d_cb <= 1.0 and y >= 13:
                # Knurled brass vertical edge
                if x == 15:
                    cap[(x, y)] = yellow[4]
                elif x == 16:
                    cap[(x, y)] = yellow[3]
                elif x == 17:
                    cap[(x, y)] = yellow[2]
                else:
                    cap[(x, y)] = yellow[1]
    render_masked_layer(img, cap, yellow[0])

    # 6. Long Tapered Copper Spout on the Left Shoulder
    spout = {}
    p0 = (11.2, 15.2)
    p1 = (6.4, 10.6)
    p2 = (2.0, 4.5)

    # Flared soldered copper collar where spout joins left shoulder
    for y in range(13, 18):
        for x in range(9, 14):
            if ((x - 11.3) / 2.1) ** 2 + ((y - 15.3) / 1.9) ** 2 <= 1.0:
                spout[(x, y)] = aka[5] if (y - x) < 4 else aka[3]

    # Smoothly tapered spout cone from shoulder (r=1.85) to fine nozzle tip (r=0.55)
    for step in range(60):
        t = step / 59.0
        bx, by = quad_bezier(p0, p1, p2, t)
        r = 1.85 * (1.0 - t) + 0.52 * t
        for y in range(max(1, int(by - 3)), min(30, int(by + 4))):
            for x in range(max(1, int(bx - 3)), min(30, int(bx + 4))):
                dist = math.hypot(x - bx, y - by)
                if dist <= r:
                    # Cross-axis normal pointing toward top-right ridge vs bottom-left underside
                    cross = (x - bx) - (y - by)
                    if cross > 0.35:
                        col = aka[7] if t < 0.75 else aka[6]
                    elif cross > -0.25:
                        col = aka[5]
                    elif cross > -0.85:
                        col = aka[3]
                    else:
                        col = aka[2]
                    spout[(x, y)] = col

    # Fine nozzle tip at (2, 4)
    spout[(2, 4)] = aka[6]
    spout[(2, 5)] = aka[4]
    render_masked_layer(img, spout, aka[0])

    # Soldered collar ring crease & tiny dark oil orifice at spout tip
    put_px(img, 12, 14, aka[6])
    put_px(img, 12, 15, aka[4])
    put_px(img, 11, 16, aka[2])
    put_px(img, 1, 4, aka[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: pixel {idx} has non-binary alpha {a}")
        if a == 255 and (r, g, b) not in ALLOWED_RGBS:
            raise ValueError(
                f"{sprite_id}: pixel {idx} has RGB #{r:02x}{g:02x}{b:02x} outside locked palette"
            )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fire-bucket-stand", (48, 32), draw_fire_bucket_stand()),
        ("fa-silver-candle-crowns", (32, 32), draw_silver_candle_crowns()),
        ("fa-forge-oil-can", (32, 32), draw_forge_oil_can()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()