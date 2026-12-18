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


RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for shades in RAMP.values() for c in shades}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def put_many(img, coords, color):
    for x, y in coords:
        put(img, x, y, color)


def draw_ellipse_shadow(img, cx, cy, rx, ry, inner_col, outer_col):
    for y in range(img.height):
        for x in range(img.width):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 0.62:
                put(img, x, y, inner_col)
            elif d2 <= 1.0:
                cur = img.getpixel((x, y))
                if cur != inner_col:
                    put(img, x, y, outer_col)


def quad_bezier(p0, p1, p2, t):
    u = 1.0 - t
    x = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
    y = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
    return (x, y)


def quad_tangent(p0, p1, p2, t):
    dx = 2.0 * (1.0 - t) * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
    dy = 2.0 * (1.0 - t) * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
    mag = math.hypot(dx, dy)
    if mag < 1e-6:
        return (1.0, 0.0)
    return (dx / mag, dy / mag)


def render_tapered_shape(
    img,
    p0,
    p1,
    p2,
    width_fn,
    shade_fn,
    outline_col,
    margin=1,
    sharp_tip=True,
    cutout_set=None,
):
    samples = []
    steps = 80
    for i in range(steps + 1):
        t = i / steps
        bx, by = quad_bezier(p0, p1, p2, t)
        tx, ty = quad_tangent(p0, p1, p2, t)
        nx, ny = -ty, tx
        samples.append((t, bx, by, nx, ny, width_fn(t)))

    interior = {}
    lo = margin
    hi_x = img.width - 1 - margin
    hi_y = img.height - 1 - margin

    for y in range(lo, hi_y + 1):
        for x in range(lo, hi_x + 1):
            if cutout_set and (x, y) in cutout_set:
                continue
            best_d = 999.0
            best_info = None
            for t, bx, by, nx, ny, w in samples:
                dx = x - bx
                dy = y - by
                dist = math.hypot(dx, dy)
                if dist < best_d:
                    best_d = dist
                    signed = dx * nx + dy * ny
                    best_info = (t, signed, w, nx, ny)
            if best_info is not None:
                t, signed, w, nx, ny = best_info
                if best_d <= w:
                    interior[(x, y)] = shade_fn(x, y, t, signed, max(w, 0.35), nx, ny)

    for i in range(int(steps * 0.92)):
        t, bx, by, nx, ny, w = samples[i]
        rx, ry = int(round(bx)), int(round(by))
        if lo <= rx <= hi_x and lo <= ry <= hi_y:
            if not (cutout_set and (rx, ry) in cutout_set):
                if (rx, ry) not in interior and w >= 0.25:
                    interior[(rx, ry)] = shade_fn(rx, ry, t, 0.0, max(w, 0.35), nx, ny)

    outlines = set()
    for x, y in interior:
        for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= ox < img.width and 0 <= oy < img.height:
                if (ox, oy) not in interior:
                    outlines.add((ox, oy))

    if sharp_tip:
        tx_end, ty_end = int(round(p2[0])), int(round(p2[1]))
        if 0 <= tx_end < img.width and 0 <= ty_end < img.height:
            if (tx_end, ty_end) not in interior:
                outlines.add((tx_end, ty_end))

    for ox, oy in outlines:
        put(img, ox, oy, outline_col)
    for (ix, iy), col in interior.items():
        put(img, ix, iy, col)
    return interior, outlines


def outline_region(img, coords_map, outline_col):
    for x, y in coords_map:
        for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= ox < img.width and 0 <= oy < img.height:
                if (ox, oy) not in coords_map:
                    put(img, ox, oy, outline_col)
    for (x, y), col in coords_map.items():
        put(img, x, y, col)


def build_split_cobble_spruce():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ib = RAMP["ibushi"]
    gl = RAMP["glass"]
    wd = RAMP["wood"]
    sl = RAMP["soil"]
    ms = RAMP["moss"]
    asph = RAMP["asphalt"]

    # 1. Ground contact shadow under both stone halves and center cleft
    draw_ellipse_shadow(img, 8.5, 27.6, 6.8, 2.3, asph[0], asph[1])
    draw_ellipse_shadow(img, 22.5, 27.6, 6.8, 2.3, asph[0], asph[1])
    draw_ellipse_shadow(img, 15.5, 27.3, 5.2, 1.8, asph[0], asph[1])

    # 2. Soil bed inside cleft between the two halves
    soil_pixels = {}
    for y in range(22, 28):
        for x in range(12, 20):
            if y == 22 and x in (12, 19):
                continue
            if y == 27 and x in (12, 19):
                continue
            if y <= 23:
                soil_pixels[(x, y)] = sl[2] if x <= 15 else sl[1]
            elif y <= 25:
                soil_pixels[(x, y)] = sl[1] if (x + y) % 2 == 0 else sl[2]
            else:
                soil_pixels[(x, y)] = sl[0]
    soil_pixels[(14, 25)] = ms[2]
    soil_pixels[(17, 26)] = ms[1]
    outline_region(img, soil_pixels, sl[0])

    # 3. Left half of the split rounded grey stone (3/4 top dome + front face + split inner wall)
    left_stone = {}
    for y in range(15, 28):
        split_edge = 11 if y not in (18, 19, 22, 23) else 12
        inner_wall = split_edge + 1
        dy = (y - 20.5) / (5.8 if y < 20.5 else 7.0)
        span = math.sqrt(max(0.0, 1.0 - dy * dy))
        left_x = int(round(12.2 - 9.8 * span))
        left_x = max(2, left_x)
        for x in range(left_x, inner_wall + 1):
            if x == inner_wall:
                # Freshly cleaved right-facing wall inside cleft (in shadow)
                left_stone[(x, y)] = ib[2] if y < 21 else ib[1]
            elif x == split_edge:
                # Sharp freshly split stone edge catching light
                if y <= 19:
                    left_stone[(x, y)] = ib[7]
                elif y <= 24:
                    left_stone[(x, y)] = ib[6]
                else:
                    left_stone[(x, y)] = ib[4]
            else:
                # Rounded cobble top plane (y=15..20) vs front face (y=21..27)
                if y <= 17:
                    col = ib[6] if x <= 8 else ib[5]
                elif y <= 19:
                    col = ib[6] if (4 <= x <= 7 and y == 18) else ib[5]
                elif y == 20:
                    col = ib[4] if x <= 9 else ib[5]
                elif y <= 22:
                    col = ib[4] if x <= 6 else ib[3]
                elif y <= 24:
                    col = ib[3] if x <= 7 else ib[2]
                elif y <= 26:
                    col = ib[2] if x <= 6 else ib[1]
                else:
                    col = ib[1]
                left_stone[(x, y)] = col

    # Subtle weathered stone pits & bough contact shadow on left upper split edge
    left_stone[(5, 22)] = ib[2]
    left_stone[(7, 24)] = ib[3]
    left_stone[(6, 17)] = ib[6]
    for sx, sy in ((8, 19), (9, 19), (10, 19), (11, 19), (9, 20), (10, 20), (11, 20)):
        if (sx, sy) in left_stone:
            left_stone[(sx, sy)] = ib[2] if sx < 11 else ib[3]

    outline_region(img, left_stone, ib[0])

    # 4. Right half of the split rounded grey stone (matching half, lit left-facing split plane)
    right_stone = {}
    for y in range(15, 28):
        inner_left = 19 if y not in (18, 19, 22, 23) else 20
        split_crest = inner_left + 2
        dy = (y - 20.5) / (5.8 if y < 20.5 else 7.0)
        span = math.sqrt(max(0.0, 1.0 - dy * dy))
        right_x = int(round(18.8 + 9.8 * span))
        right_x = min(29, right_x)
        for x in range(inner_left, right_x + 1):
            if x < split_crest:
                # Freshly split planar face facing top-left light
                if y <= 18:
                    col = ib[6]
                elif y <= 22:
                    col = ib[6] if x == inner_left else ib[5]
                elif y <= 24:
                    col = ib[5] if x == inner_left else ib[4]
                else:
                    col = ib[3] if y == 25 else ib[2]
                right_stone[(x, y)] = col
            elif x == split_crest:
                # Freshly split upper-inner ridge
                if y <= 19:
                    right_stone[(x, y)] = ib[7]
                elif y <= 23:
                    right_stone[(x, y)] = ib[6]
                else:
                    right_stone[(x, y)] = ib[3]
            else:
                # Top rounded plane (y=15..20) sloping down-right + darker right front face (y=21..27)
                if y <= 17:
                    col = ib[5] if x <= 25 else ib[4]
                elif y <= 19:
                    col = ib[5] if x <= 23 else (ib[4] if x <= 26 else ib[3])
                elif y == 20:
                    col = ib[4] if x <= 24 else ib[3]
                elif y <= 22:
                    col = ib[3] if x <= 24 else ib[2]
                elif y <= 25:
                    col = ib[2] if x <= 26 else ib[1]
                else:
                    col = ib[1]
                right_stone[(x, y)] = col

    # Cleavage striation & weathered pits + bough shadow on right upper split edge
    if (20, 21) in right_stone:
        right_stone[(20, 21)] = ib[3]
    if (21, 22) in right_stone:
        right_stone[(21, 22)] = ib[3]
    if (25, 23) in right_stone:
        right_stone[(25, 23)] = ib[1]
    if (24, 18) in right_stone:
        right_stone[(24, 18)] = ib[5]
    for sx, sy in ((20, 19), (21, 19), (22, 19), (23, 19), (20, 20), (21, 20), (22, 20)):
        if (sx, sy) in right_stone:
            right_stone[(sx, sy)] = ib[3] if sx <= 21 else ib[2]

    outline_region(img, right_stone, ib[0])

    # 5. Short woody spruce trunk rising out of the center cleft
    for y in range(18, 26):
        put(img, 14, y, wd[0])
        put(img, 15, y, wd[4] if y < 23 else wd[3])
        put(img, 16, y, wd[2] if y < 23 else wd[1])
        put(img, 17, y, wd[0])
    put(img, 15, 26, wd[0])
    put(img, 16, 26, wd[0])

    # 6. Tiny Blue Spruce (layered 3/4 conical whorls; lowest boughs rest across both split edges)
    # Tier 4a: Left lowest bough resting across left freshly split stone edge
    render_tapered_shape(
        img,
        (14.5, 15.0),
        (10.0, 16.5),
        (5.5, 19.0),
        lambda t: 1.9 * (1.0 - 0.55 * t),
        lambda x, y, t, s, w, nx, ny: (
            gl[5] if s < -0.25 and t < 0.65 else (gl[4] if s < 0.2 else (gl[3] if t < 0.5 else gl[2]))
        ),
        gl[0],
    )
    # Secondary lower-left drooping needle cluster resting on split rim
    render_tapered_shape(
        img,
        (14.0, 15.8),
        (11.5, 17.8),
        (9.0, 19.5),
        lambda t: 1.35 * (1.0 - 0.5 * t),
        lambda x, y, t, s, w, nx, ny: gl[4] if s < 0.0 else gl[2],
        gl[0],
    )

    # Tier 4b: Right lowest bough resting across right freshly split stone edge
    render_tapered_shape(
        img,
        (16.5, 15.0),
        (21.0, 16.5),
        (25.5, 19.0),
        lambda t: 1.9 * (1.0 - 0.55 * t),
        lambda x, y, t, s, w, nx, ny: (
            gl[4] if s < -0.25 and t < 0.5 else (gl[3] if s < 0.15 else (gl[2] if t < 0.6 else gl[1]))
        ),
        gl[0],
    )
    # Secondary lower-right drooping needle cluster resting on right split rim
    render_tapered_shape(
        img,
        (17.0, 15.8),
        (19.5, 17.8),
        (22.0, 19.5),
        lambda t: 1.35 * (1.0 - 0.5 * t),
        lambda x, y, t, s, w, nx, ny: gl[3] if s < 0.0 else gl[1],
        gl[0],
    )

    # Tier 4c: Center-front lowest bough tuft (leaves trunk & cleft visible below y=20)
    t4_center = {}
    for y in range(15, 20):
        for x in range(13, 19):
            if y == 19 and x in (13, 18):
                continue
            t4_center[(x, y)] = gl[4] if (x <= 15 and y <= 17) else (gl[3] if x <= 16 else gl[2])
    outline_region(img, t4_center, gl[0])

    # Helper to build rich scalloped 3/4 conical spruce whorls
    def draw_spruce_whorl(top_y, bot_y, half_w_top, half_w_bot, lobes, highlight_frost=False):
        whorl = {}
        cx = 15.5
        h = max(1.0, float(bot_y - top_y))
        for y in range(top_y, bot_y + 2):
            v = min(1.0, max(0.0, (y - top_y) / h))
            hw = half_w_top + (half_w_bot - half_w_top) * (v ** 0.85)
            x0 = int(math.floor(cx - hw))
            x1 = int(math.ceil(cx + hw))
            for x in range(x0, x1 + 1):
                u = (x - cx) / max(0.8, hw)
                if abs(u) > 1.0:
                    continue
                # 3/4 perspective front ellipse droop + spiky needle lobes
                arc_droop = 1.4 * math.sqrt(max(0.0, 1.0 - u * u))
                lobe_wave = 0.85 * abs(math.cos(u * math.pi * lobes))
                local_bot = top_y + h - 1.1 + arc_droop * 0.7 + lobe_wave * 0.8
                if y > local_bot:
                    continue
                # Lighting: top-left bright glaucous blue, bottom-right deep pine blue
                if y >= local_bot - 0.65:
                    col = gl[2] if u < -0.1 else gl[1]
                elif u < -0.25 and v < 0.72:
                    col = gl[5]
                elif u < 0.18 and v < 0.68:
                    col = gl[4]
                elif u < 0.45:
                    col = gl[3]
                else:
                    col = gl[2] if v < 0.65 else gl[1]
                whorl[(x, y)] = col

        # Cast 1px under-shadow onto the whorl below before outlining
        for x, y in list(whorl.keys()):
            if (x, y + 1) not in whorl and 0 <= y + 2 < 32:
                below = img.getpixel((x, y + 2))
                if below in gl and below != gl[0]:
                    put(img, x, y + 2, gl[1])

        outline_region(img, whorl, gl[0])
        if highlight_frost:
            for fx, fy in highlight_frost:
                if (fx, fy) in whorl:
                    put(img, fx, fy, gl[6])

    # Tier 3: Lower-mid whorl
    draw_spruce_whorl(10, 15, 1.8, 7.6, 2.5, highlight_frost=[(10, 13), (13, 12)])
    # Tier 2: Upper-mid whorl
    draw_spruce_whorl(6, 11, 1.3, 5.4, 2.0, highlight_frost=[(12, 8), (14, 9)])
    # Tier 1: Crown whorl + leader spire
    draw_spruce_whorl(3, 7, 0.7, 3.4, 1.5, highlight_frost=[(14, 5)])

    # Crisp pointed spruce leader apex at top (y=1..3)
    put(img, 15, 1, gl[0])
    put(img, 14, 2, gl[0])
    put(img, 15, 2, gl[5])
    put(img, 16, 2, gl[0])
    put(img, 15, 3, gl[5])
    put(img, 16, 3, gl[3])

    return img


def build_wild_tiger_lily():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fl = RAMP["foliage"]
    og = RAMP["orange"]
    rd = RAMP["red"]
    br = RAMP["brick"]
    asph = RAMP["asphalt"]

    # 1. Soft opaque ground contact shadow under the leaf skirt
    draw_ellipse_shadow(img, 15.5, 28.4, 10.2, 2.0, asph[0], asph[1])

    def dark_leaf_width(max_w):
        return lambda t: max_w * math.sin(math.pi * (t ** 0.72)) * (1.0 - 0.25 * t)

    def dark_leaf_shade(lit_bias=0.0):
        def _fn(x, y, t, s, w, nx, ny):
            # Central vein + 3/4 arched upper blade plane vs dark pointed droop
            light = (-0.65 * nx - 0.75 * ny) * (s / w) + (0.45 - 0.85 * abs(t - 0.35)) + lit_bias
            if abs(s) < 0.28 and 0.15 < t < 0.75:
                return fl[3] if light > -0.1 else fl[2]
            if light > 0.42:
                return fl[4]
            if light > 0.08:
                return fl[3]
            if light > -0.28:
                return fl[2]
            return fl[1]
        return _fn

    # 2. Back half of the dark pointed leaf skirt (3/4 rosette behind stem)
    render_tapered_shape(
        img, (15.5, 22.5), (9.5, 18.0), (3.0, 19.0),
        dark_leaf_width(1.35), dark_leaf_shade(0.12), fl[0],
    )
    render_tapered_shape(
        img, (16.5, 22.5), (22.5, 18.0), (28.5, 19.0),
        dark_leaf_width(1.35), dark_leaf_shade(-0.18), fl[0],
    )
    render_tapered_shape(
        img, (15.0, 23.2), (7.5, 20.2), (1.5, 25.0),
        dark_leaf_width(1.6), dark_leaf_shade(0.15), fl[0],
    )
    render_tapered_shape(
        img, (17.0, 23.2), (24.5, 20.2), (30.0, 25.0),
        dark_leaf_width(1.6), dark_leaf_shade(-0.2), fl[0],
    )

    # 3. Bent green stem rising above the skirt and branching to two blooms
    # Small stem bract leaves at the bend
    render_tapered_shape(
        img, (16.8, 17.5), (19.5, 15.8), (22.0, 17.0),
        dark_leaf_width(0.95), dark_leaf_shade(-0.1), fl[0],
    )
    render_tapered_shape(
        img, (16.0, 15.2), (13.2, 14.0), (11.2, 16.0),
        dark_leaf_width(0.95), dark_leaf_shade(0.15), fl[0],
    )

    # Pedicel branching right to Right Lily
    render_tapered_shape(
        img,
        (16.2, 13.5),
        (18.8, 10.0),
        (21.5, 8.2),
        lambda t: 0.9 - 0.15 * t,
        lambda x, y, t, s, w, nx, ny: fl[5] if s < -0.1 else (fl[4] if s < 0.25 else fl[2]),
        fl[0],
        sharp_tip=False,
    )

    # Main bent green stem rising from skirt center (16, 23.5), bending right then arching up-left
    render_tapered_shape(
        img,
        (16.0, 23.8),
        (17.8, 16.5),
        (15.8, 11.5),
        lambda t: 1.15 - 0.15 * t,
        lambda x, y, t, s, w, nx, ny: fl[5] if x <= 16 and s <= 0.1 else (fl[4] if s <= 0.25 else fl[2]),
        fl[0],
        sharp_tip=False,
    )
    render_tapered_shape(
        img,
        (15.8, 12.0),
        (14.5, 5.5),
        (10.2, 6.2),
        lambda t: 1.0 - 0.2 * t,
        lambda x, y, t, s, w, nx, ny: fl[5] if (y <= 7 or s < -0.1) else (fl[4] if s < 0.25 else fl[2]),
        fl[0],
        sharp_tip=False,
    )

    # 4. Front overlapping pointed leaves completing the dark skirt around stem base
    render_tapered_shape(
        img, (15.2, 23.5), (10.0, 24.0), (5.5, 29.0),
        dark_leaf_width(1.55), dark_leaf_shade(0.08), fl[0],
    )
    render_tapered_shape(
        img, (16.8, 23.5), (22.0, 24.0), (26.0, 29.0),
        dark_leaf_width(1.55), dark_leaf_shade(-0.18), fl[0],
    )
    render_tapered_shape(
        img, (16.0, 23.8), (15.6, 26.2), (15.0, 29.5),
        dark_leaf_width(1.45), dark_leaf_shade(-0.02), fl[0],
    )

    # Helper for broad backward-curled orange tiger lily petals
    def petal_width(max_w):
        return lambda t: max_w * math.sin(math.pi * (t ** 0.65)) * (1.05 - 0.2 * t)

    def petal_shade(light_boost=0.0):
        def _fn(x, y, t, s, w, nx, ny):
            # Top arch of the recurved petal (0.2 < t < 0.65) catches top-left light;
            # curled-back tip (t > 0.72) tucks into warm dark orange shade
            arch_top = 0.55 - 1.35 * abs(t - 0.42)
            side_lit = (-0.6 * x_dir(nx, ny, s)) * 0.25
            val = arch_top + side_lit + light_boost - (0.45 if t > 0.78 else 0.0)
            if t < 0.16:
                return rd[3]
            if val > 0.42:
                return og[5]
            if val > 0.14:
                return og[4]
            if val > -0.16:
                return og[3]
            if val > -0.42:
                return og[2]
            return og[1]
        return _fn

    def x_dir(nx, ny, s):
        return (nx + ny) * s

    # 5. Lily 1 (Upper-Left Orange Tiger Lily, centered ~(8, 8.5), petals curling backward)
    # Back-upper recurved petals
    render_tapered_shape(
        img, (8.5, 7.2), (5.5, 2.2), (9.5, 2.0),
        petal_width(1.45), petal_shade(0.22), og[0],
    )
    render_tapered_shape(
        img, (9.2, 7.4), (13.8, 5.2), (12.2, 2.8),
        petal_width(1.35), petal_shade(-0.05), og[0],
    )

    # Protruding stamens & rust anthers below Lily 1 throat
    for st_pts, anth in (
        ([(7, 10), (6, 12), (5, 13), (4, 14)], [(3, 14), (4, 15)]),
        ([(7, 11), (7, 13), (6, 14), (6, 15)], [(5, 15), (7, 15)]),
        ([(8, 11), (9, 13), (9, 14)], [(9, 15), (10, 14)]),
    ):
        for sx, sy in st_pts:
            put(img, sx, sy, rd[3])
        put(img, anth[0][0], anth[0][1], br[1])
        put(img, anth[1][0], anth[1][1], br[2])

    # Left, right-lower, and center-front broad backward-curling petals of Lily 1
    p1_left, _ = render_tapered_shape(
        img, (7.5, 8.0), (2.2, 9.8), (2.0, 5.2),
        petal_width(1.55), petal_shade(0.18), og[0],
    )
    p1_right, _ = render_tapered_shape(
        img, (8.8, 8.6), (12.8, 12.2), (13.5, 8.2),
        petal_width(1.45), petal_shade(-0.15), og[0],
    )
    p1_front, _ = render_tapered_shape(
        img, (8.0, 7.5), (6.5, 9.8), (8.2, 12.5),
        petal_width(1.65), petal_shade(0.12), og[0],
    )
    # Green calyx junction & tiger speckles on Lily 1
    put_many(img, [(10, 6), (10, 7)], fl[3])
    put(img, 11, 6, fl[4])
    for sp in ((6, 4), (4, 8), (7, 8), (7, 10), (8, 9), (11, 10)):
        if sp in p1_left or sp in p1_right or sp in p1_front or img.getpixel(sp) in og[2:]:
            put(img, sp[0], sp[1], og[0])

    # 6. Lily 2 (Mid-Right Orange Tiger Lily, centered ~(23.5, 10.5), petals curling backward)
    # Back-upper recurved petals
    render_tapered_shape(
        img, (22.5, 9.0), (18.5, 6.2), (21.0, 4.0),
        petal_width(1.35), petal_shade(0.18), og[0],
    )
    render_tapered_shape(
        img, (23.5, 8.8), (26.8, 4.2), (23.2, 3.8),
        petal_width(1.45), petal_shade(0.08), og[0],
    )

    # Protruding stamens & rust anthers below Lily 2 throat
    for st_pts, anth in (
        ([(23, 12), (23, 14), (22, 15), (22, 16)], [(21, 16), (22, 17)]),
        ([(24, 12), (25, 14), (25, 16)], [(24, 17), (26, 17)]),
        ([(25, 12), (26, 14), (27, 15), (28, 16)], [(28, 17), (29, 16)]),
    ):
        for sx, sy in st_pts:
            put(img, sx, sy, rd[3])
        put(img, anth[0][0], anth[0][1], br[1])
        put(img, anth[1][0], anth[1][1], br[2])

    # Far-right, lower-left, and center-front broad backward-curling petals of Lily 2
    p2_right, _ = render_tapered_shape(
        img, (24.2, 9.8), (29.5, 11.8), (29.8, 7.0),
        petal_width(1.55), petal_shade(-0.12), og[0],
    )
    p2_left, _ = render_tapered_shape(
        img, (22.8, 10.2), (19.0, 13.5), (18.5, 9.8),
        petal_width(1.4), petal_shade(0.05), og[0],
    )
    p2_front, _ = render_tapered_shape(
        img, (23.5, 9.2), (25.0, 11.5), (23.2, 14.2),
        petal_width(1.65), petal_shade(0.06), og[0],
    )
    # Green calyx junction & tiger speckles on Lily 2
    put_many(img, [(21, 8), (22, 8)], fl[4])
    put(img, 21, 9, fl[2])
    for sp in ((25, 6), (20, 11), (24, 10), (24, 12), (25, 11), (28, 10)):
        if sp in p2_right or sp in p2_left or sp in p2_front or img.getpixel(sp) in og[2:]:
            put(img, sp[0], sp[1], og[0])

    return img


def build_dry_sunflower_stalk():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = RAMP["straw"]
    ms = RAMP["moss"]
    wd = RAMP["wood"]
    yl = RAMP["yellow"]
    asph = RAMP["asphalt"]

    # 1. Soft opaque ground contact shadow under the thick stalk base
    draw_ellipse_shadow(img, 12.5, 28.8, 7.2, 1.8, asph[0], asph[1])

    # 2. Two large drooping dry leaves (attached left & right below the flower head)
    # Ragged dry cutouts for authentic parched leaf margins
    left_cutouts = {(2, 22), (6, 25)}
    render_tapered_shape(
        img,
        (10.5, 17.5),
        (4.2, 15.8),
        (3.0, 26.8),
        lambda t: 2.15 * math.sin(math.pi * (t ** 0.65)) * (1.0 - 0.22 * t),
        lambda x, y, t, s, w, nx, ny: (
            wd[3] if t > 0.84 else (
                wd[2] if t > 0.75 and s > 0.2 else (
                    st[4] if (y <= 18 and t < 0.55) else (
                        ms[3] if (0.2 < t < 0.5 and abs(s) < 0.5) else (
                            st[3] if y <= 21 and s < 0.2 else (st[2] if y <= 24 else st[1])
                        )
                    )
                )
            )
        ),
        st[0],
        cutout_set=left_cutouts,
    )

    # Right drooping leaf (stays cleanly at y >= 19, leaving y=18 open below ochre petals)
    right_cutouts = {(16, 18), (17, 18), (18, 18), (19, 18), (20, 18), (24, 24)}
    render_tapered_shape(
        img,
        (13.2, 20.5),
        (20.5, 19.5),
        (24.5, 28.2),
        lambda t: 2.05 * math.sin(math.pi * (t ** 0.65)) * (1.0 - 0.22 * t),
        lambda x, y, t, s, w, nx, ny: (
            wd[2] if t > 0.84 else (
                wd[3] if t > 0.74 and s < 0.0 else (
                    st[3] if (y <= 21 and t < 0.55) else (
                        ms[2] if (0.2 < t < 0.55 and abs(s) < 0.55) else (
                            st[2] if y <= 24 else st[1]
                        )
                    )
                )
            )
        ),
        st[0],
        cutout_set=right_cutouts,
    )

    # 3. Thick bent stalk rising from rooted base and arching heavily over top-left into head
    # Root flare at base
    root_flare = {
        (10, 28): st[3], (11, 28): st[4], (12, 28): st[3], (13, 28): st[2], (14, 28): st[1],
        (11, 29): st[2], (12, 29): st[2], (13, 29): st[1],
    }
    outline_region(img, root_flare, st[0])

    # Lower-to-mid thick vertical shaft
    render_tapered_shape(
        img,
        (12.2, 28.2),
        (10.5, 19.5),
        (10.2, 10.5),
        lambda t: 1.72 - 0.12 * t,
        lambda x, y, t, s, w, nx, ny: (
            ms[2] if int(round(y)) in (17, 23) and abs(s) < 0.7 else (
                st[4] if s > 0.35 else (st[3] if s > -0.25 else st[1])
            )
        ),
        st[0],
        sharp_tip=False,
    )

    # Heavy bent upper arch (top plane lit brightly from top-left)
    render_tapered_shape(
        img,
        (10.2, 11.2),
        (10.0, 3.8),
        (18.5, 5.8),
        lambda t: 1.62 + 0.45 * (t ** 1.4),
        lambda x, y, t, s, w, nx, ny: (
            st[5] if (y <= 5 and s < 0.0) else (
                st[4] if (y <= 6 or s < -0.15) else (
                    st[3] if s < 0.32 else st[1]
                )
            )
        ),
        st[0],
        sharp_tip=False,
    )

    # Seamless petiole connection hints where leaves join stalk
    put_many(img, [(9, 17), (10, 17)], st[3])
    put_many(img, [(13, 20), (14, 20)], st[2])

    # 4. Fringe of ragged ochre petals around the heavy seed disc
    # Back/upper ragged foreshortened ochre petals (y=2..7)
    back_petals = [
        ((16.5, 6.0), (14.5, 3.5), (13.8, 2.2), 0.95, 0.25),
        ((18.5, 5.5), (17.8, 3.0), (18.2, 2.0), 1.05, 0.25),
        ((20.8, 5.5), (21.5, 3.0), (22.2, 2.0), 1.0, 0.18),
        ((23.0, 6.0), (24.8, 3.8), (26.2, 3.0), 1.0, 0.05),
        ((24.8, 7.0), (27.5, 5.2), (29.0, 5.0), 0.95, -0.05),
    ]
    for p0, p1, p2, mw, lb in back_petals:
        render_tapered_shape(
            img,
            p0, p1, p2,
            lambda t, m=mw: m * math.sin(math.pi * (t ** 0.6)) * (1.1 - 0.3 * t),
            lambda x, y, t, s, w, nx, ny, b=lb: (
                yl[5] if (t > 0.35 and s < 0.0 and b > 0.15) else (
                    yl[4] if (s < 0.25 and b >= 0.0) else (yl[3] if t < 0.75 else yl[2])
                )
            ),
            yl[0],
        )

    # Dry olive-straw involucre calyx bracts cupping the upper-left back of the seed head
    calyx = {
        (16, 5): st[4], (17, 5): ms[3], (18, 5): ms[2], (19, 5): st[3],
        (15, 6): st[3], (16, 6): ms[2], (17, 6): ms[2], (18, 6): ms[1], (19, 6): ms[1], (20, 6): ms[2],
        (15, 7): ms[1], (16, 7): ms[1],
    }
    outline_region(img, calyx, ms[0])

    # Left, right, and drooping bottom ragged ochre petals (stopping at y <= 17)
    bottom_cutout = {(x, y) for x in range(0, 32) for y in range(18, 32)}
    front_petals = [
        # Left twisted ragged petals
        ((15.8, 8.2), (13.2, 7.8), (11.5, 8.8), 1.0, 0.2),
        ((15.5, 10.2), (12.8, 10.8), (11.5, 12.2), 1.05, 0.15),
        ((16.2, 12.0), (14.0, 13.8), (13.0, 15.5), 0.95, 0.05),
        # Right ragged shriveled petals
        ((25.5, 8.5), (28.2, 8.2), (30.0, 9.2), 1.0, -0.08),
        ((25.8, 10.5), (28.5, 11.2), (29.8, 12.8), 1.05, -0.15),
        ((25.0, 12.2), (27.2, 13.8), (28.2, 15.5), 0.95, -0.2),
        # Bottom drooping ragged petals (stop cleanly at y=16..17)
        ((17.5, 13.2), (16.2, 15.0), (15.5, 16.5), 1.0, 0.0),
        ((19.8, 13.8), (19.2, 15.5), (18.8, 16.8), 1.05, -0.08),
        ((22.2, 13.8), (22.5, 15.5), (22.8, 16.8), 1.0, -0.14),
        ((24.0, 13.0), (25.2, 14.8), (25.8, 16.2), 0.95, -0.18),
    ]
    for p0, p1, p2, mw, lb in front_petals:
        render_tapered_shape(
            img,
            p0, p1, p2,
            lambda t, m=mw: m * math.sin(math.pi * (t ** 0.6)) * (1.1 - 0.28 * t),
            lambda x, y, t, s, w, nx, ny, b=lb: (
                yl[4] if (b > 0.05 and s < 0.15 and t < 0.7) else (
                    yl[3] if (s < 0.2 and t < 0.68 and b > -0.15) else (
                        yl[2] if t < 0.72 else yl[1]
                    )
                )
            ),
            yl[0],
            cutout_set=bottom_cutout,
        )

    # 5. Heavy brown seed disc (tilted 3/4 convex oval with packed seed grid & central dimple)
    disc = {}
    cx, cy = 20.6, 10.2
    ang = math.radians(16.0)
    ca, sa = math.cos(ang), math.sin(ang)
    rx, ry = 5.3, 3.85

    for y in range(5, 16):
        for x in range(14, 28):
            dx = x - cx
            dy = y - cy
            ux = (dx * ca + dy * sa) / rx
            uy = (-dx * sa + dy * ca) / ry
            r2 = ux * ux + uy * uy
            if r2 <= 1.0:
                # 3D convex dome normal + top-left light + central floret dimple + seed checkerboard
                nz = math.sqrt(max(0.0, 1.0 - r2))
                light = -0.58 * ux - 0.62 * uy + 0.52 * nz
                dimple = math.hypot(x - 21.0, y - 10.5)
                if dimple < 1.35:
                    light -= 0.28
                checker = 0.18 if (x + y) % 2 == 0 else -0.16
                val = light + checker
                if r2 > 0.82 and (ux > 0.2 or uy > 0.2):
                    col = wd[1]
                elif val > 0.62:
                    col = wd[5]
                elif val > 0.36:
                    col = wd[4]
                elif val > 0.08:
                    col = wd[3]
                elif val > -0.18:
                    col = wd[2]
                else:
                    col = wd[1]
                disc[(x, y)] = col

    outline_region(img, disc, wd[0])

    return img


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-split-cobble-spruce": build_split_cobble_spruce(),
        "fa-wild-tiger-lily": build_wild_tiger_lily(),
        "fa-dry-sunflower-stalk": build_dry_sunflower_stalk(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()