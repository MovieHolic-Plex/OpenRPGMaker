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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols}


def set_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def dist_seg(px, py, x0, y0, x1, y1):
    dx = x1 - x0
    dy = y1 - y0
    l2 = dx * dx + dy * dy
    if l2 == 0:
        return math.hypot(px - x0, py - y0)
    t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / l2))
    proj_x = x0 + t * dx
    proj_y = y0 + t * dy
    return math.hypot(px - proj_x, py - proj_y)


def signed_side(px, py, x0, y0, x1, y1):
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    if length == 0:
        return 0.0
    nx = -dy / length
    ny = dx / length
    if ny > 0 or (ny == 0 and nx > 0):
        nx, ny = -nx, -ny
    return (px - x0) * nx + (py - y0) * ny


def make_mask(w, h, fn):
    return [[bool(fn(x, y)) for x in range(w)] for y in range(h)]


def mask_poly(w, h, pts):
    m = Image.new("1", (w, h), 0)
    d = ImageDraw.Draw(m)
    d.polygon(pts, fill=1, outline=1)
    return [[m.getpixel((x, y)) != 0 for x in range(w)] for y in range(h)]


def mask_union(*masks):
    h = len(masks[0])
    w = len(masks[0][0])
    return [[any(m[y][x] for m in masks) for x in range(w)] for y in range(h)]


def is_border(mask, x, y):
    h = len(mask)
    w = len(mask[0])
    if not mask[y][x]:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def render_mask(img, mask, outline_col, shade_fn):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            if mask[y][x]:
                if is_border(mask, x, y):
                    img.putpixel((x, y), outline_col)
                else:
                    img.putpixel((x, y), shade_fn(x, y))


def draw_beam(img, x0, y0, x1, y1, r, ramp, dark_bias=0):
    w, h = img.size
    m = make_mask(w, h, lambda x, y: dist_seg(x, y, x0, y0, x1, y1) <= r)

    def shade(x, y):
        s = signed_side(x, y, x0, y0, x1, y1)
        if s >= 0.45:
            idx = 5 - dark_bias
        elif s >= -0.25:
            idx = 4 - dark_bias
        else:
            idx = 2 - min(1, dark_bias)
        idx = max(1, min(len(ramp) - 1, idx))
        return ramp[idx]

    render_mask(img, m, ramp[0], shade)


def draw_line_px(img, x0, y0, x1, y1, col):
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        set_px(img, x, y, col)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def fill_contact_shadow(img, cx, cy, rx, ry):
    w, h = img.size
    pav = RAMPS["pavement"]
    asp = RAMPS["asphalt"]
    for y in range(h):
        for x in range(w):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.48:
                set_px(img, x, y, asp[0])
            elif d <= 1.0:
                set_px(img, x, y, pav[0])


def build_water_skin_cradle():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(101)

    wood = RAMPS["wood"]
    brick = RAMPS["brick"]
    cedar = RAMPS["cedar"]
    cream = RAMPS["cream"]
    straw = RAMPS["straw"]

    # 1. Soft opaque contact shadow under the cradle
    fill_contact_shadow(img, 15.5, 27.5, 11.5, 2.3)

    # 2. Back crossed-wood cradle rails and rear leg tips
    draw_beam(img, 4.5, 9.5, 25.0, 9.5, 1.55, wood, dark_bias=1)
    draw_beam(img, 3.5, 8.0, 10.5, 25.0, 1.4, wood, dark_bias=1)
    draw_beam(img, 10.5, 8.0, 4.0, 25.0, 1.4, wood, dark_bias=1)
    draw_beam(img, 19.5, 8.0, 26.5, 25.0, 1.4, wood, dark_bias=1)
    draw_beam(img, 26.5, 9.0, 20.0, 25.0, 1.4, wood, dark_bias=1)

    # Side cradle bars linking back tips to front X-frames
    draw_beam(img, 3.8, 9.5, 5.0, 16.5, 1.4, wood, dark_bias=1)
    draw_beam(img, 26.2, 10.5, 25.5, 16.5, 1.4, wood, dark_bias=1)

    # 3. Bulging russet waterskin with upward-tipped neck
    m_belly_l = make_mask(w, h, lambda x, y: ((x - 12.2) / 7.8) ** 2 + ((y - 14.8) / 6.7) ** 2 <= 1.0)
    m_belly_r = make_mask(w, h, lambda x, y: ((x - 17.8) / 6.4) ** 2 + ((y - 14.2) / 5.7) ** 2 <= 1.0)
    m_neck = make_mask(w, h, lambda x, y: dist_seg(x, y, 18.8, 13.5, 24.8, 7.2) <= 3.1)
    m_lip = make_mask(w, h, lambda x, y: dist_seg(x, y, 24.2, 7.8, 26.2, 5.8) <= 2.3)
    m_tail = make_mask(w, h, lambda x, y: ((x - 4.0) / 1.8) ** 2 + ((y - 14.8) / 2.2) ** 2 <= 1.0)
    skin_mask = mask_union(m_belly_l, m_belly_r, m_neck, m_lip, m_tail)

    def shade_skin(x, y):
        # 3/4 top-down volume: top plane (y 8..14) lit from top-left, front belly (y 15..21) shaded
        d_hi = dist_seg(x, y, 9.5, 11.2, 16.5, 11.0)
        d_neck_hi = dist_seg(x, y, 20.5, 10.5, 24.0, 6.8)
        if d_hi <= 1.7 and (x + y) % 2 == 0:
            return brick[6]
        if d_hi <= 3.6 or d_neck_hi <= 1.4:
            return brick[5]
        if y <= 14 and x <= 21:
            return brick[4]
        if y <= 16 and x <= 19:
            return brick[3] if x > 14 else brick[4]
        if y >= 19 or x >= 23:
            return brick[1] if (y >= 20 or x >= 25) else brick[2]
        return brick[3] if rng.random() > 0.2 else brick[2]

    render_mask(img, skin_mask, brick[0], shade_skin)

    # Gathered leather tail cinch on left end
    for yy in range(13, 17):
        set_px(img, 5, yy, straw[3] if yy < 15 else straw[1])
        set_px(img, 6, yy, brick[1])

    # Heavy stitched seam running down the near side of the front face
    for x in range(6, 24):
        sy = round(15.6 + 1.3 * math.sin((x - 6) / 15.0 * math.pi) - max(0.0, (x - 17) * 0.65))
        if skin_mask[sy][x] and not is_border(skin_mask, x, sy):
            set_px(img, x, sy - 1, brick[5] if x < 16 else brick[4])
            set_px(img, x, sy, brick[0])
            if sy + 1 < h and skin_mask[sy + 1][x]:
                set_px(img, x, sy + 1, brick[1])

    for x in range(7, 23, 2):
        sy = round(15.6 + 1.3 * math.sin((x - 6) / 15.0 * math.pi) - max(0.0, (x - 17) * 0.65))
        top_stitch = cream[5] if x < 15 else cream[4]
        bot_stitch = cream[3] if x < 17 else cream[2]
        set_px(img, x, sy - 1, top_stitch)
        set_px(img, x, sy, bot_stitch)

    # Cord lashing around the tipped neck throat
    cord_pts = [(23, 6), (24, 7), (25, 8), (26, 9)]
    for i, (cx, cy) in enumerate(cord_pts):
        col = cream[4] if i < 2 else straw[2]
        set_px(img, cx, cy, col)
        set_px(img, cx - 1, cy + 1, straw[3] if i < 2 else straw[1])

    # Wooden/cork stopper plug tipped upward out of the neck (showing 3/4 top plane)
    plug_mask = make_mask(
        w,
        h,
        lambda x, y: dist_seg(x, y, 25.6, 6.2, 27.6, 4.2) <= 1.9
        or (((x - 27.8) / 1.9) ** 2 + ((y - 3.8) / 1.5) ** 2 <= 1.0),
    )

    def shade_plug(x, y):
        if x >= 27 and y <= 4:
            return cedar[6] if x == 27 else cedar[5]
        if y <= 5:
            return cedar[4]
        return cedar[2]

    render_mask(img, plug_mask, cedar[0], shade_plug)
    set_px(img, 27, 3, cedar[6])
    set_px(img, 28, 4, cedar[5])

    # 4. Front low crossed-wood cradle overlapping lower belly (leaving stitched seam clear)
    draw_beam(img, 7.5, 21.5, 22.5, 21.5, 1.55, wood, dark_bias=0)

    # Left front X-legs
    draw_beam(img, 4.5, 16.5, 11.5, 27.0, 1.45, wood, dark_bias=0)
    draw_beam(img, 11.0, 17.2, 4.5, 27.0, 1.45, wood, dark_bias=0)

    # Right front X-legs
    draw_beam(img, 25.5, 16.5, 19.0, 27.0, 1.45, wood, dark_bias=0)
    draw_beam(img, 19.5, 17.2, 26.0, 27.0, 1.45, wood, dark_bias=0)

    # Wooden joinery pegs at X-intersections
    set_px(img, 8, 21, cedar[5])
    set_px(img, 8, 22, wood[1])
    set_px(img, 22, 21, cedar[5])
    set_px(img, 23, 22, wood[1])

    return img


def build_cooling_jar():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(202)

    yellow = RAMPS["yellow"]
    floorwood = RAMPS["floorwood"]
    brick = RAMPS["brick"]
    soil = RAMPS["soil"]
    earth = RAMPS["earth"]
    straw = RAMPS["straw"]

    # 1. Soft opaque contact shadow
    fill_contact_shadow(img, 15.5, 28.2, 9.6, 2.1)

    # 2. Wide ochre outer jar body & rolled rim
    def jar_rx(y):
        if y < 9:
            return 0.0
        if y <= 12:
            # Slight neck pinch below rolled rim
            return 10.8 - 0.35 * (y - 9)
        if y <= 18:
            # Swell to wide rounded belly
            t = (y - 12) / 6.0
            return 9.8 + 2.8 * math.sin(t * math.pi * 0.5)
        if y <= 25:
            t = (y - 18) / 7.0
            return 12.6 - 3.1 * (t ** 1.35)
        return 0.0

    def in_outer_jar(x, y):
        # Upper rolled rim ellipse (top plane ~42% of total jar height)
        if ((x - 15.5) / 11.2) ** 2 + ((y - 8.8) / 4.8) ** 2 <= 1.0:
            return True
        # Lower rounded clay base ellipse
        if y >= 22 and ((x - 15.5) / 9.9) ** 2 + ((y - 23.2) / 5.1) ** 2 <= 1.0:
            return True
        rx = jar_rx(y)
        if rx > 0 and abs(x - 15.5) <= rx:
            return True
        return False

    jar_mask = make_mask(w, h, in_outer_jar)

    def wet_field(x, y):
        # Organic downward-spreading moisture stain soaking across the outer belly
        c1 = 1.0 / ((((x - 16.5) / 6.0) ** 2 + ((y - 19.8) / 6.4) ** 2) + 0.01)
        c2 = 0.65 / ((((x - 12.0) / 3.1) ** 2 + ((y - 22.0) / 4.0) ** 2) + 0.01)
        c3 = 0.70 / ((((x - 20.6) / 3.4) ** 2 + ((y - 18.6) / 4.8) ** 2) + 0.01)
        c4 = 0.60 / ((((x - 16.8) / 3.3) ** 2 + ((y - 24.4) / 2.8) ** 2) + 0.01)
        ripple = 0.08 * math.sin(x * 1.6 + y * 1.1)
        return c1 + c2 + c3 + c4 + ripple

    def shade_outer_jar(x, y):
        rx = max(6.0, jar_rx(min(24, max(10, y))))
        nx = max(-1.0, min(1.0, (x - 15.5) / rx))
        ny = max(-1.0, min(1.0, (y - 17.5) / 10.5))
        nz = math.sqrt(max(0.05, 1.0 - 0.72 * nx * nx - 0.42 * ny * ny))
        dot = -0.64 * nx - 0.48 * ny + 0.60 * nz

        # Front rim overhang y boundary
        rim_front_y = 8.8 + 4.8 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 11.2) ** 2))

        w_val = wet_field(x, y) if y > rim_front_y + 0.3 else 0.0

        # Deep water stain spreading down the outer belly
        if w_val >= 1.35:
            if dot > 0.58 and 12 <= x <= 14 and 16 <= y <= 18:
                return yellow[2]
            if dot > 0.30:
                return floorwood[2]
            if dot > -0.08:
                return floorwood[1]
            return floorwood[0]
        if w_val >= 1.05:
            # Dark evaporative tidemark border of the stain
            return floorwood[1] if dot > 0.25 else floorwood[0]
        if w_val >= 0.88:
            # Damp transition halo
            return floorwood[3] if dot > 0.2 else yellow[1]

        # Dry ochre belly shading
        if dot > 0.78:
            return yellow[5]
        if dot > 0.52:
            return yellow[4]
        if dot > 0.22:
            return yellow[3]
        if dot > -0.05:
            return floorwood[4] if (x + y) % 3 == 0 else yellow[2]
        if dot > -0.32:
            return yellow[1]
        return floorwood[1]

    render_mask(img, jar_mask, yellow[0], shade_outer_jar)

    # Sculpt the thick rolled outer ochre rim top plane & front overhang crease
    rim_outer = make_mask(w, h, lambda x, y: ((x - 15.5) / 11.2) ** 2 + ((y - 8.8) / 4.8) ** 2 <= 1.0)
    for y in range(h):
        for x in range(w):
            if rim_outer[y][x] and not is_border(jar_mask, x, y):
                d_out = ((x - 15.5) / 11.2) ** 2 + ((y - 8.8) / 4.8) ** 2
                d_in = ((x - 15.5) / 8.7) ** 2 + ((y - 8.9) / 3.5) ** 2
                if d_in > 1.0:
                    # Rolled ochre lip surface
                    if y >= 12 and d_out > 0.78:
                        set_px(img, x, y, yellow[1] if x > 14 else yellow[2])
                    elif x < 14 and y < 9:
                        set_px(img, x, y, yellow[5] if d_out < 0.78 else yellow[4])
                    elif x < 18 and y <= 12:
                        set_px(img, x, y, yellow[4])
                    else:
                        set_px(img, x, y, yellow[3] if y < 11 else yellow[2])

    # Crisp under-lip shadow line where the wide rolled rim overhangs the belly
    for x in range(6, 26):
        ry_bot = round(8.8 + 4.8 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 11.2) ** 2)))
        if 11 <= ry_bot <= 14 and jar_mask[ry_bot][x] and not is_border(jar_mask, x, ry_bot):
            set_px(img, x, ry_bot, yellow[1] if x < 14 else yellow[0])

    # 3. Damp sand ring packed between the outer ochre rim and inner small clay pot
    sand_mask = make_mask(w, h, lambda x, y: ((x - 15.5) / 8.6) ** 2 + ((y - 8.9) / 3.5) ** 2 <= 1.0)

    def shade_sand(x, y):
        # Inner wall shadow on top-left from outer jar lip, granular damp sand across surface
        if x < 12 and y < 8:
            return soil[1]
        r = rng.random()
        if x > 17 and y >= 8:
            if r < 0.25:
                return straw[2]
            if r < 0.65:
                return soil[3]
            return earth[3]
        if r < 0.28:
            return soil[1]
        if r < 0.72:
            return soil[2]
        return soil[3]

    render_mask(img, sand_mask, yellow[0], shade_sand)

    # Dark wet contact ring in the sand directly around the nested clay pot
    for y in range(6, 12):
        for x in range(8, 24):
            d_pot_base = ((x - 15.5) / 6.2) ** 2 + ((y - 8.3) / 2.6) ** 2
            if 0.85 <= d_pot_base <= 1.25 and sand_mask[y][x] and not is_border(sand_mask, x, y):
                set_px(img, x, y, soil[0] if x > 14 else soil[1])

    # 4. Small open terracotta clay pot nested inside, sticking up slightly above the damp sand
    def in_inner_pot(x, y):
        # Short visible clay neck rising from sand (y 6..10) + open rolled rim at y 4..9
        if ((x - 15.5) / 5.7) ** 2 + ((y - 6.4) / 2.4) ** 2 <= 1.0:
            return True
        if 6 <= y <= 9 and abs(x - 15.5) <= 5.5:
            if ((x - 15.5) / 5.5) ** 2 + ((y - 7.9) / 2.2) ** 2 <= 1.0:
                return True
        return False

    pot_mask = make_mask(w, h, in_inner_pot)

    def shade_inner_pot(x, y):
        # Open hollow dark interior of the small clay pot
        d_mouth = ((x - 15.5) / 4.0) ** 2 + ((y - 6.2) / 1.45) ** 2
        if d_mouth <= 1.0:
            if x <= 15 and y <= 6:
                return brick[0]
            if x <= 17 and y <= 6:
                return brick[1]
            return brick[2]
        # Terracotta rim & short exposed outer wall above the sand
        if y <= 6:
            return brick[6] if x < 14 else (brick[5] if x < 18 else brick[4])
        if y == 7:
            return brick[5] if x < 15 else brick[3]
        return brick[4] if x < 13 else (brick[3] if x < 17 else brick[2])

    render_mask(img, pot_mask, brick[0], shade_inner_pot)
    # Highlight glint on top-left rim of the small inner clay pot
    set_px(img, 12, 5, brick[6])
    set_px(img, 13, 5, brick[6])

    return img


def build_sand_sailer():
    w, h = 48, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(303)

    wood = RAMPS["wood"]
    darkwood = RAMPS["darkwood"]
    steel = RAMPS["steel"]
    blue = RAMPS["blue"]
    orange = RAMPS["orange"]
    yellow = RAMPS["yellow"]
    cream = RAMPS["cream"]
    straw = RAMPS["straw"]
    soil = RAMPS["soil"]

    # 1. Ground contact shadow under front wheel & low chassis + rear sand drift base
    fill_contact_shadow(img, 16.0, 39.0, 12.5, 2.3)
    fill_contact_shadow(img, 6.5, 38.5, 4.8, 1.6)

    # Small sandy ground patch under front nose wheel
    front_sand = make_mask(w, h, lambda x, y: ((x - 7.0) / 5.2) ** 2 + ((y - 38.8) / 1.7) ** 2 <= 1.0)
    render_mask(
        img,
        front_sand,
        soil[0],
        lambda x, y: cream[3] if y <= 38 and x < 8 else (straw[3] if x < 9 else straw[2]),
    )

    # Background portion of the sand mound behind the broad near wheel
    back_dune = make_mask(
        w,
        h,
        lambda x, y: (((x - 34.5) / 11.5) ** 2 + ((y - 40.8) / 4.6) ** 2 <= 1.0)
        or (((x - 26.0) / 6.2) ** 2 + ((y - 41.2) / 3.2) ** 2 <= 1.0),
    )

    def shade_back_dune(x, y):
        if y <= 38:
            return cream[4] if x < 35 else cream[3]
        if y <= 41:
            return straw[3] if (x + y) % 3 != 0 else cream[3]
        return straw[2] if x < 36 else soil[2]

    render_mask(img, back_dune, soil[0], shade_back_dune)

    # 2. Far rear wheel peeking behind the upper-right rear axle in 3/4 view
    far_w_back = make_mask(w, h, lambda x, y: ((x - 38.0) / 4.2) ** 2 + ((y - 24.5) / 4.2) ** 2 <= 1.0)
    far_w_front = make_mask(w, h, lambda x, y: ((x - 36.2) / 4.2) ** 2 + ((y - 25.5) / 4.2) ** 2 <= 1.0)
    far_wheel = mask_union(far_w_back, far_w_front)

    def shade_far_wheel(x, y):
        d_f = math.hypot(x - 36.2, y - 25.5)
        if d_f > 4.0:
            return wood[5] if y < 24 else wood[3]
        if d_f <= 1.5:
            return steel[3]
        if d_f >= 3.0:
            return wood[4] if y < 25 else wood[2]
        return darkwood[2]

    render_mask(img, far_wheel, wood[0], shade_far_wheel)

    # 3. Low three-wheeled wooden chassis (3/4 top-down view showing wide planked deck + front thickness)
    chassis_top_pts = [
        (5, 30),
        (15, 26),
        (34, 25),
        (38, 24),
        (40, 25),
        (38, 36),
        (15, 36),
        (5, 32),
    ]
    chassis_front_pts = [
        (5, 32),
        (15, 36),
        (37, 36),
        (37, 38),
        (15, 38),
        (5, 34),
    ]
    m_top = mask_poly(w, h, chassis_top_pts)
    m_front = mask_poly(w, h, chassis_front_pts)
    chassis_mask = mask_union(m_top, m_front)

    def shade_chassis(x, y):
        # Front vertical side-rail face showing depth
        if not m_top[y][x]:
            return wood[2] if x < 20 else wood[1]
        # Reinforced metal/hardwood pointed nose cap
        if x <= 8:
            return steel[4] if y <= 31 else steel[2]
        # Rear cross-axle heavy timber beam
        if x >= 34:
            if x == 35:
                return wood[5]
            return wood[4] if y < 31 else wood[3]
        # Far and near raised perimeter frame rails on top plane
        if y <= 27 or y >= 35:
            return wood[6] if (y <= 27 and x < 24) else wood[5]
        # Recessed horizontal deck planks with seam lines
        if y in (30, 33):
            return wood[2]
        if x in (13, 25):
            return wood[4]
        return wood[4] if (x + y) % 5 != 0 else wood[3]

    render_mask(img, chassis_mask, wood[0], shade_chassis)
    # Crisp edge line separating top deck plane from front side-rail thickness
    draw_line_px(img, 6, 32, 15, 36, wood[1])
    draw_line_px(img, 15, 36, 35, 36, wood[1])

    # 4. Front steering wheel mounted at the pointed nose in a wooden fork
    fw_tread = make_mask(w, h, lambda x, y: ((x - 6.8) / 3.6) ** 2 + ((y - 32.8) / 4.4) ** 2 <= 1.0)
    fw_face = make_mask(w, h, lambda x, y: ((x - 5.4) / 3.6) ** 2 + ((y - 33.6) / 4.4) ** 2 <= 1.0)
    front_wheel = mask_union(fw_tread, fw_face)

    def shade_front_wheel(x, y):
        d = math.hypot((x - 5.4) / 3.6, (y - 33.6) / 4.4)
        if d > 0.98:
            return wood[6] if y < 32 else wood[4]
        if d <= 0.35:
            return steel[4] if y <= 33 else steel[2]
        if d >= 0.72:
            return wood[5] if (x + y) < 38 else wood[3]
        if x == 5 or y == 34:
            return wood[3]
        return darkwood[2]

    render_mask(img, front_wheel, wood[0], shade_front_wheel)
    # Nose steering fork arm overlapping upper wheel hub
    draw_line_px(img, 5, 33, 8, 30, wood[5])
    draw_line_px(img, 5, 34, 8, 31, wood[2])

    # 5. Blue seat mounted directly behind the pointed nose (3/4 top cushion + angled backrest)
    seat_pad = mask_poly(w, h, [(13, 29), (16, 27), (22, 27), (22, 33), (14, 33)])
    seat_back = mask_poly(w, h, [(19, 23), (23, 23), (24, 32), (20, 32)])
    seat_mask = mask_union(seat_pad, seat_back)

    def shade_seat(x, y):
        # Backrest (right portion of seat)
        if x >= 20 and y <= 31:
            if y <= 24:
                return blue[5]
            if x == 20:
                return blue[4] if y < 28 else blue[3]
            if x >= 22:
                return blue[1] if y > 27 else blue[2]
            return blue[3]
        # Front cushion thickness
        if y >= 32:
            return blue[1] if x > 18 else blue[2]
        # Top plane of blue seat pad
        if y <= 29 and x <= 18:
            return blue[5] if (x + y) < 45 else blue[4]
        if y == 30 and 15 <= x <= 19:
            return blue[3]
        return blue[4]

    render_mask(img, seat_mask, blue[0], shade_seat)
    # Subtle crease separating backrest from seat pad
    draw_line_px(img, 19, 27, 19, 31, blue[2])

    # 6. Mast step & vertical wooden mast behind the blue seat
    mast_mask = mask_poly(w, h, [(24, 5), (27, 5), (27, 30), (24, 30)])

    def shade_mast(x, y):
        return wood[5] if x == 25 else wood[3]

    render_mask(img, mast_mask, wood[0], shade_mast)
    # Mast deck collar block
    for xx in range(23, 29):
        set_px(img, xx, 29, wood[5] if xx < 26 else wood[3])
        set_px(img, xx, 30, wood[2])
    set_px(img, 23, 29, wood[0])
    set_px(img, 28, 29, wood[0])

    # Rigging ropes (forestay to pointed nose & aft sheet to rear frame)
    draw_line_px(img, 10, 20, 6, 29, cream[3])
    draw_line_px(img, 42, 18, 37, 25, cream[2])

    # 7. Single triangular saffron sail rising over the chassis
    # Build curved wind-billowed triangle: V_tack=(10,20), V_peak=(32,2), V_clew=(42,18)
    sail_pts = []
    # Top-left luff edge along spar
    for i in range(13):
        t = i / 12.0
        sx = round(10 + t * (32 - 10))
        sy = round(20 + t * (2 - 20))
        sail_pts.append((sx, sy))
    # Right leech curving outward with wind
    for i in range(1, 13):
        t = i / 12.0
        bow_x = 1.9 * math.sin(t * math.pi)
        sx = round(32 + t * (42 - 32) + bow_x)
        sy = round(2 + t * (18 - 2))
        sail_pts.append((sx, sy))
    # Bottom foot arching gently upward over the cockpit
    for i in range(1, 16):
        t = i / 15.0
        arch_y = -1.8 * math.sin(t * math.pi)
        sx = round(42 + t * (10 - 42))
        sy = round(18 + t * (20 - 18) + arch_y)
        sail_pts.append((sx, sy))

    sail_mask = mask_poly(w, h, sail_pts)

    def shade_sail(x, y):
        # 3D wind-filled saffron cloth volume lit from top-left + diagonal cloth seams
        d_bulge = math.hypot((x - 26.0) / 8.5, (y - 10.2) / 5.5)
        seam_val = (x * 2 + y * 3) % 19
        if seam_val == 0 and x > 16:
            return orange[2] if x > 30 else orange[3]
        if d_bulge <= 0.48:
            return yellow[5] if (x + y) % 2 == 0 else orange[5]
        if d_bulge <= 0.85 or (y <= 11 and x <= 32):
            return orange[5] if y < 9 else yellow[4]
        if x <= 28 and y <= 16:
            return orange[4]
        if x >= 37 or y >= 16:
            return orange[1] if (x >= 40 and y >= 16) else orange[2]
        return orange[3]

    render_mask(img, sail_mask, orange[0], shade_sail)

    # Diagonal wooden yardarm spar supporting the upper-left edge of the triangular sail
    draw_beam(img, 9.2, 20.5, 32.8, 1.8, 1.35, wood, dark_bias=0)
    # Rope lashings tying the saffron sail & masthead to the wooden spar
    for t in (0.18, 0.42, 0.68, 0.88):
        lx = round(9.2 + t * (32.8 - 9.2))
        ly = round(20.5 + t * (1.8 - 20.5))
        set_px(img, lx, ly, cream[5])
        set_px(img, lx + 1, ly + 1, cream[3])

    # 8. Broad near wheel on the rear axle (wide 3/4 cylindrical barrel tread + spoked front face)
    def in_broad_wheel(x, y):
        # Wide 3D cylinder formed by sweeping r=5.4 circle from back (36.0, 36.2) to front (31.8, 37.8)
        for i in range(9):
            t = i / 8.0
            cx = 31.8 + t * (36.0 - 31.8)
            cy = 37.8 + t * (36.2 - 37.8)
            if ((x - cx) / 5.4) ** 2 + ((y - cy) / 5.4) ** 2 <= 1.0:
                return True
        return False

    broad_wheel = make_mask(w, h, in_broad_wheel)

    def shade_broad_wheel(x, y):
        d_front = math.hypot(x - 31.8, y - 37.8)
        # Wide cylindrical top/right roller tread band (4-5px broad!)
        if d_front > 5.2:
            # Transverse wooden slat grooves across the broad tread
            angle = math.atan2(y - 36.8, x - 34.0)
            groove = int((angle + 3.14) * 5.2) % 3 == 0
            if groove:
                return wood[2] if y < 35 else wood[1]
            if y <= 33 and x <= 37:
                return wood[6] if x < 35 else wood[5]
            if y <= 36:
                return wood[4]
            return wood[3] if y < 38 else wood[2]
        # Front wheel rim bevel
        if d_front >= 3.9:
            if x < 31 and y < 37:
                return wood[5]
            if y < 36:
                return wood[4]
            return wood[2] if x > 34 else wood[3]
        # Central iron hub right above the sand line
        if d_front <= 1.7:
            return steel[5] if (x <= 32 and y <= 37) else steel[2]
        # Recessed wheel dish with wooden spokes
        if abs(x - 32) <= 0 or abs(y - 38) <= 0 or abs((x - 32) - (y - 38)) <= 0:
            return wood[3]
        return darkwood[2]

    render_mask(img, broad_wheel, wood[0], shade_broad_wheel)

    # 9. Foreground sculpted sand crest burying the lower half of the broad near wheel
    def sand_crest_top(x):
        if x < 21 or x > 45:
            return 99
        if x < 26:
            return 41 - (x - 21) * 0.6
        if x <= 29:
            # Pushed-up sand wave at left rim of broad wheel
            return 37.2
        if x <= 37:
            # Cuts straight across mid-wheel right under the axle hub
            return 38.0
        if x <= 41:
            # Pushed-up sand wave at right tread of broad wheel
            return 37.0
        return 37.5 + (x - 41) * 0.9

    def sand_crest_bot(x):
        if x < 21 or x > 45:
            return -1
        norm = (x - 33.5) / 12.5
        return 45.2 - 3.2 * (norm * norm)

    fg_sand = make_mask(
        w,
        h,
        lambda x, y: 21 <= x <= 45 and sand_crest_top(x) <= y <= sand_crest_bot(x),
    )

    for y in range(h):
        for x in range(w):
            if fg_sand[y][x]:
                top_y = math.ceil(sand_crest_top(x))
                bot_y = math.floor(sand_crest_bot(x))
                if y == bot_y or x in (21, 45):
                    set_px(img, x, y, soil[0])
                elif y == top_y:
                    # Sunlit displaced sand lip directly overlapping the half-sunk wheel
                    if 27 <= x <= 41:
                        set_px(img, x, y, cream[5] if x < 36 else cream[4])
                        if x in (27, 28, 39, 40) and broad_wheel[y - 1][x]:
                            set_px(img, x, y - 1, soil[1])
                    else:
                        set_px(img, x, y, cream[4] if x < 35 else straw[4])
                elif y == top_y + 1:
                    set_px(img, x, y, cream[4] if x < 35 else cream[3])
                elif y <= top_y + 3:
                    col = cream[3] if (x + y) % 3 != 0 else yellow[4]
                    if x > 38:
                        col = straw[3]
                    set_px(img, x, y, col)
                else:
                    r = rng.random()
                    if x > 37 or y >= bot_y - 1:
                        set_px(img, x, y, soil[2] if r < 0.5 else straw[2])
                    else:
                        set_px(img, x, y, straw[3] if r < 0.6 else straw[2])

    return img


def validate_sprite(img, sprite_id, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at pixel {idx}"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-water-skin-cradle", 32, 32, build_water_skin_cradle()),
        ("fa-cooling-jar", 32, 32, build_cooling_jar()),
        ("fa-sand-sailer", 48, 48, build_sand_sailer()),
    ]

    for sprite_id, exp_w, exp_h, img in sprites:
        validate_sprite(img, sprite_id, exp_w, exp_h)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()