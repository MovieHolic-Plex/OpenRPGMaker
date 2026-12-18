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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    ramp: [hex_to_rgba(c) for c in shades]
    for ramp, shades in PALETTE_HEX.items()
}

ALLOWED_RGBS = {
    (c[0], c[1], c[2])
    for shades in PAL.values()
    for c in shades
}


def put_px(img, x, y, rgba):
    ix, iy = int(x), int(y)
    if 0 <= ix < img.width and 0 <= iy < img.height:
        img.putpixel((ix, iy), rgba)


def composite_opaque(dst, src):
    w, h = dst.size
    src_px = src.load()
    dst_px = dst.load()
    for y in range(h):
        for x in range(w):
            c = src_px[x, y]
            if c[3] == 255:
                dst_px[x, y] = c


def outline_layer(layer, outline_rgba, skip_fn=None):
    w, h = layer.size
    px = layer.load()
    to_outline = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 255:
                if skip_fn is not None and skip_fn(x, y):
                    continue
                is_edge = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if nx < 0 or nx >= w or ny < 0 or ny >= h or px[nx, ny][3] == 0:
                        is_edge = True
                        break
                if is_edge:
                    to_outline.append((x, y))
    for x, y in to_outline:
        px[x, y] = outline_rgba


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_hollow_acorn_cup():
    """16x16 empty giant acorn cup tilted in soil, smooth ochre hollow, squat knobbled shell."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    soil = PAL["soil"]
    ochre = PAL["floorwood"]
    gold = PAL["cha"][7]
    ink0 = PAL["ink"][0]

    # Base polygons for soil mound and squat cup silhouette using ImageDraw
    draw.polygon([(1, 12), (4, 11), (13, 11), (14, 12), (12, 14), (4, 14)], fill=soil[0])
    draw.polygon([(2, 2), (8, 1), (12, 3), (14, 5), (14, 10), (12, 12), (4, 12), (1, 9), (1, 3)], fill=wood[0])

    # Exact pixel-crafted 16x16 map for crisp tilted hollow, knobbled front rim, scales, and soil
    cmap = {
        ".": None,
        "k": ink0,
        "s": soil[0],
        "S": soil[1],
        "e": soil[2],
        "E": soil[3],
        "t": soil[4],
        "w": wood[0],
        "d": wood[1],
        "b": wood[2],
        "m": wood[3],
        "B": wood[4],
        "L": wood[5],
        "H": wood[6],
        "c": ochre[0],
        "o": ochre[2],
        "O": ochre[3],
        "y": ochre[4],
        "Y": ochre[5],
        "G": gold,
    }

    rows = [
        "................",
        "...wwwwww.......",
        "..wHLLBBmwww....",
        ".wHcoOOyyYLBw...",
        ".wLoOOyyYGGmbw..",
        ".wHLcoOyyYGYmbw.",
        ".wbHLLcoyYYHLbw.",
        ".wBmbHHLccHLmbw.",
        ".wLBmbbHLLBmddw.",
        ".wdmBBLBmmBmbdw.",
        "..wdbBmmBBmbddw.",
        ".stEwdbmmmbddEs.",
        ".sEeSwddddddSes.",
        "..ssSSkkkkkSss..",
        "....ssssssss....",
        "................",
    ]

    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            col = cmap[ch]
            if col is not None:
                put_px(img, x, y, col)

    return img


def draw_meadow_parasol_cap():
    """32x32 leaning tan parasol mushroom on stout cream stem, broad dark gill wedge under speckled cap."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = PAL["ink"]
    soil = PAL["soil"]
    darkwood = PAL["darkwood"]
    cream = PAL["cream"]
    cedar = PAL["cedar"]

    # 1. Soft opaque contact shadow on ground beneath stem base and leaning right overhang
    shadow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow_layer)
    s_draw.ellipse([5, 27, 23, 30], fill=soil[0])
    s_draw.ellipse([7, 27, 20, 30], fill=ink[1])
    s_draw.ellipse([8, 28, 17, 30], fill=ink[0])
    composite_opaque(img, shadow_layer)

    def y_cap_top(x):
        # Tilted parasol dome arching from left lifted rim (x=2.5, y=9.5) over umbo to right droop (x=29, y=17.5)
        u = (x - 15.8) / 13.4
        if abs(u) > 1.0:
            return 99.0
        dome = math.sqrt(max(0.0, 1.0 - u * u)) * 9.8
        tilt_line = 13.6 + 0.30 * (x - 15.8)
        umbo = 1.35 * math.exp(-((x - 16.5) / 3.0) ** 2)
        return tilt_line - dome - umbo

    def y_front_rim(x):
        # Raised front-left edge arching high on left/front and descending to right margin
        t = (x - 2.5) / 26.5
        t = max(0.0, min(1.0, t))
        base_line = 9.8 + 8.0 * t
        arch_lift = 3.6 * math.sin(math.pi * (t ** 0.78))
        return base_line - arch_lift

    def y_gill_bottom(x):
        # Lower/back underside contour forming broad gill wedge on left-center tapering right
        t = (x - 2.5) / 26.5
        if t < 0.0 or t > 1.0:
            return -99.0
        base_line = 10.2 + 7.6 * t
        belly = 6.2 * math.sin(math.pi * (t ** 0.72))
        return base_line + belly

    # 2. Broad wedge of dark gills beneath raised front edge
    gill_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hub_x, hub_y = 15.5, 15.2
    for x in range(3, 29):
        yt = int(math.floor(y_front_rim(x)))
        yb = int(math.round(y_gill_bottom(x))) if hasattr(math, "round") else int(round(y_gill_bottom(x)))
        for y in range(yt, yb + 1):
            if 1 <= y < h - 1:
                # Radial gill blades fanning from stem insertion hub
                ang = math.atan2(y - hub_y, (x - hub_x) * 0.72)
                ridge = math.sin(ang * 19.0)
                dist_from_lip = y - yt
                if dist_from_lip <= 1:
                    col = darkwood[1]
                elif ridge < -0.22:
                    col = darkwood[1] if x > 18 else darkwood[2]
                else:
                    if x < 12 and dist_from_lip >= 3:
                        col = darkwood[5]
                    elif x < 19 and ridge > 0.35:
                        col = darkwood[4]
                    else:
                        col = darkwood[3]
                put_px(gill_layer, x, y, col)

    outline_layer(gill_layer, darkwood[0])
    composite_opaque(img, gill_layer)

    # 3. Stout cream stem leaning sideways into the gill pocket, with flared parasol ring
    stem_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(15, 29):
        # Leaning axis from bulbous base (x~11.2, y=28) up-right into gill hub (x~15.5, y=15)
        t = (28.0 - y) / 13.0
        cx = 11.2 + 4.3 * (t ** 0.92)
        if y >= 26:
            hw = 3.3 + 0.45 * (y - 25)  # Bulbous base
        elif y in (20, 21):
            hw = 3.9 if y == 20 else 3.5  # Parasol skirt/annulus ring
        else:
            hw = 2.85 - 0.25 * t

        x_min = int(round(cx - hw))
        x_max = int(round(cx + hw))
        for x in range(x_min, x_max + 1):
            u = (x - cx) / max(1.0, hw)
            if y == 15:
                # Cast shadow right where stem tucks into dark gills
                col = cream[1] if u > 0 else cream[2]
            elif y == 20:
                # Lit flared ring collar
                if u < -0.25:
                    col = cream[6]
                elif u < 0.35:
                    col = cream[5]
                else:
                    col = cream[3]
            elif y == 21:
                # Ruffled ring lower lip + shadow
                if (x + y) % 2 == 0 and u < 0.2:
                    col = cream[4]
                else:
                    col = cream[2] if u < 0.2 else cream[1]
            elif y == 22:
                # Subtle shadow directly below skirt ring
                col = cream[3] if u < -0.2 else (cream[2] if u < 0.35 else cream[1])
            else:
                # Top-left lit stout cylinder with subtle fibrous parasol mottling
                mottle = ((x * 3 + y * 5) % 7 == 0) and (y > 22)
                if u < -0.45:
                    col = cream[5]
                elif u < -0.05:
                    col = cream[6] if not mottle else cream[4]
                elif u < 0.35:
                    col = cream[4] if not mottle else cream[3]
                elif u < 0.68:
                    col = cream[2]
                else:
                    col = cream[1]
            put_px(stem_layer, x, y, col)

    outline_layer(
        stem_layer,
        cream[0],
        skip_fn=lambda x, y: y == 15 and 14 <= x <= 17,
    )
    # Crisp shadow crease where stem meets gills
    for x in range(13, 18):
        if stem_layer.getpixel((x, 15))[3] == 255:
            put_px(stem_layer, x, 15, darkwood[0] if x in (13, 17) else cream[1])
    composite_opaque(img, stem_layer)

    # 4. Speckled tan parasol cap top plane with umbo and raised front lip
    cap_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for x in range(2, 30):
        yt = int(round(y_cap_top(x)))
        yb = int(round(y_front_rim(x)))
        if yt > yb:
            continue
        for y in range(yt, yb + 1):
            if 1 <= y < h - 1:
                # Surface normal estimate relative to dome center (15.0, 9.0) with top-left light
                nx = (x - 14.5) / 13.5
                ny = (y - 8.5) / 8.5
                light = -0.68 * nx - 0.62 * ny + 0.28

                # Central parasol umbo mound around (16.5, 4.8)
                du = math.hypot((x - 16.5) / 2.6, (y - 4.8) / 1.9)
                if du < 1.0:
                    if x <= 16 and y <= 4:
                        col = cedar[5]
                    elif du < 0.65:
                        col = cedar[1]
                    else:
                        col = cedar[2]
                else:
                    if light > 0.52:
                        col = cedar[6]
                    elif light > 0.22:
                        col = cedar[5]
                    elif light > -0.08:
                        col = cedar[4]
                    elif light > -0.35:
                        col = cedar[3]
                    else:
                        col = cedar[2]
                put_px(cap_layer, x, y, col)

    outline_layer(cap_layer, cedar[0])

    # Crisp bright highlight along the raised front lip right above the dark rim outline
    for x in range(4, 27):
        yb = int(round(y_front_rim(x)))
        if cap_layer.getpixel((x, yb - 1))[3] == 255 and cap_layer.getpixel((x, yb - 2))[3] == 255:
            lip_col = cream[5] if x < 13 else (cedar[6] if x < 20 else cedar[5])
            put_px(cap_layer, x, yb - 1, lip_col)

    # Hand-placed concentric parasol scales / speckles (2px clusters + pale flake edge)
    speckles = [
        (7, 7), (10, 5), (12, 7), (9, 8),
        (15, 8), (19, 7), (21, 6), (23, 8),
        (18, 10), (22, 11), (25, 11), (26, 14),
    ]
    for sx, sy in speckles:
        if cap_layer.getpixel((sx, sy))[3] == 255 and cap_layer.getpixel((sx, sy)) != cedar[0]:
            put_px(cap_layer, sx, sy, cedar[2])
        if sx + 1 < w and cap_layer.getpixel((sx + 1, sy))[3] == 255 and cap_layer.getpixel((sx + 1, sy)) != cedar[0]:
            put_px(cap_layer, sx + 1, sy, cedar[1])
        if sy - 1 >= 0 and cap_layer.getpixel((sx, sy - 1))[3] == 255 and cap_layer.getpixel((sx, sy - 1)) != cedar[0]:
            put_px(cap_layer, sx, sy - 1, cream[5] if sx < 17 else cedar[6])

    composite_opaque(img, cap_layer)
    return img


def draw_broad_rhubarb_leaf(w, h, x0, y0, x1, y1, width_rad, shade_bias=0):
    """Draws a ruffled broad green rhubarb leaf from base (x0,y0) to tip (x1,y1) with red basal vein."""
    foliage = PAL["foliage"]
    red = PAL["red"]
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    dx = x1 - x0
    dy = y1 - y0
    length = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / length, dy / length
    px_n, py_n = -uy, ux

    for y in range(1, h - 1):
        for x in range(1, w - 1):
            rx, ry = x - x0, y - y0
            along = rx * ux + ry * uy
            across = rx * px_n + ry * py_n
            t = along / length
            if -0.05 <= t <= 1.03:
                tc = max(0.0, min(1.0, t))
                # Broad heart/ovate rhubarb leaf envelope with crinkled margin waves
                profile = math.sin(math.pi * (tc ** 0.68))
                ruffle = 1.0 + 0.12 * math.sin(tc * 15.0 + (1.2 if across > 0 else -0.6))
                half_w = width_rad * profile * ruffle
                if abs(across) <= half_w and half_w > 0.6:
                    # Top-left directional lighting + ruffle undulation
                    wave_light = 0.22 * math.sin(tc * 13.0)
                    top_left = -0.045 * (x - 14.0) - 0.04 * (y - 32.0)
                    l_val = 0.45 + top_left + wave_light + 0.08 * shade_bias
                    if l_val > 0.72:
                        idx = 6
                    elif l_val > 0.52:
                        idx = 5
                    elif l_val > 0.34:
                        idx = 4
                    elif l_val > 0.16:
                        idx = 3
                    else:
                        idx = 2
                    col = foliage[max(1, min(6, idx))]

                    # Central midrib (red at petiole base transitioning to bright green)
                    if abs(across) < 0.85 and 0.05 <= tc <= 0.88:
                        if tc < 0.38:
                            col = red[4] if tc < 0.22 else red[3]
                        else:
                            col = foliage[6] if idx < 6 else foliage[5]
                    # Lateral branching veins
                    elif 0.22 <= tc <= 0.82 and abs((tc * 9.0) - abs(across) * 0.45 - round((tc * 9.0) - abs(across) * 0.45)) < 0.11:
                        col = foliage[min(6, idx + 1)]

                    put_px(layer, x, y, col)

    outline_layer(layer, foliage[0])
    return layer


def draw_wild_rhubarb_bolt():
    """32x48 bolting wild rhubarb: thick red stalk, branching cream plume, green leaves + folded front leaf."""
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = PAL["ink"]
    foliage = PAL["foliage"]
    midori = PAL["midori"]
    red = PAL["red"]
    pink = PAL["pink"]
    cream = PAL["cream"]

    # 1. Soft opaque contact shadow under rosette and overhanging folded leaf
    shadow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow_layer)
    s_draw.ellipse([3, 38, 28, 45], fill=foliage[0])
    s_draw.ellipse([6, 40, 25, 46], fill=ink[1])
    s_draw.ellipse([8, 42, 23, 46], fill=ink[0])
    composite_opaque(img, shadow_layer)

    # 2. Back broad green rhubarb leaves (3/4 rosette upper half)
    back_left = draw_broad_rhubarb_leaf(w, h, 14.0, 33.5, 2.5, 24.0, 5.4, shade_bias=1)
    back_right = draw_broad_rhubarb_leaf(w, h, 17.0, 33.5, 28.5, 24.5, 5.4, shade_bias=-1)
    composite_opaque(img, back_left)
    composite_opaque(img, back_right)

    # 3. Broad spreading left and right side leaves
    side_left = draw_broad_rhubarb_leaf(w, h, 13.5, 34.5, 1.2, 37.5, 6.2, shade_bias=1)
    side_right = draw_broad_rhubarb_leaf(w, h, 17.5, 34.5, 29.8, 38.0, 6.2, shade_bias=-2)
    composite_opaque(img, side_left)
    composite_opaque(img, side_right)

    # 4. Thick red stalk rising from crown and branching into upper flower panicles
    stalk_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    st_draw = ImageDraw.Draw(stalk_layer)

    # Sub-branches reaching out to lateral cream flower clusters
    branches = [
        [(14, 21), (8, 18), (9, 16), (15, 19)],   # Lower-left red branch
        [(17, 21), (23, 18), (22, 16), (16, 19)], # Lower-right red branch
        [(14, 17), (8, 11), (10, 10), (15, 15)],  # Upper-left red branch
        [(17, 17), (23, 11), (21, 10), (16, 15)], # Upper-right red branch
    ]
    for poly in branches:
        st_draw.polygon(poly, fill=red[3])

    # Thick main crimson stalk trunk (6px wide at base tapering to 4.5px up top)
    for y in range(9, 36):
        t = (35.0 - y) / 26.0
        cx = 15.5 - 0.35 * math.sin(t * math.pi)
        hw = 2.9 - 0.75 * t
        x0 = int(round(cx - hw))
        x1 = int(round(cx + hw))
        for x in range(x0, x1 + 1):
            u = (x - cx) / max(1.0, hw)
            if u < -0.35:
                col = red[5]
            elif u < 0.0:
                col = red[4]
            elif abs(u - 0.12) < 0.22 and y > 15:
                # Vertical ribbed rhubarb groove
                col = red[2]
            elif u < 0.55:
                col = red[3]
            else:
                col = red[1]
            put_px(stalk_layer, x, y, col)

    # Highlight upper-left edges of side branches
    for bx, by in [(10, 17), (11, 18), (12, 18), (10, 11), (11, 12), (12, 13), (20, 12), (19, 13)]:
        if stalk_layer.getpixel((bx, by))[3] == 255:
            put_px(stalk_layer, bx, by, red[4])

    outline_layer(stalk_layer, red[0])
    composite_opaque(img, stalk_layer)

    # 5. Heavy front leaf folded forward to expose its pale underside
    # 5A: Upper green arch emerging from stalk base before folding forward
    arch_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(33, 39):
        hw = 3.2 + (y - 33) * 1.15
        cx = 15.2
        for x in range(int(round(cx - hw)), int(round(cx + hw)) + 1):
            if y <= 34:
                col = foliage[4] if x < 16 else foliage[3]
            elif y == 35:
                col = foliage[6] if x < 18 else foliage[5]
            else:
                col = foliage[5] if x < 17 else foliage[4]
            if abs(x - 15.2) <= 0.8 and y <= 35:
                col = red[4] if x <= 15 else red[3]
            put_px(arch_layer, x, y, col)
    outline_layer(arch_layer, foliage[0])
    composite_opaque(img, arch_layer)

    # 5B: Heavy folded-over front blade exposing pale silvery-celadon underside & rosy rib
    fold_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def y_fold_crease(x):
        return 35.6 + 0.045 * ((x - 15.2) ** 2)

    for y in range(35, 46):
        for x in range(7, 24):
            yc = y_fold_crease(x)
            if y >= yc:
                # Heart-tongue drooping flap tapering cleanly to rounded tip at (15.0, 45)
                dy = (y - 36.0) / 9.0
                dy_c = max(0.0, min(1.0, dy))
                max_hw = 8.0 * math.sin(math.pi * (0.18 + 0.80 * dy_c)) + 1.1 * (1.0 - dy_c)
                if dy > 0.88:
                    max_hw *= max(0.0, (1.02 - dy) / 0.14)
                ruffle = 0.45 * math.sin(y * 1.4 + (0.5 if x < 15 else -0.5))
                if abs(x - 15.2) <= max_hw + ruffle:
                    # Smooth pale underside lighting (top-left rolled edge brightest)
                    u = (x - 15.2) / max(1.0, max_hw)
                    if y - yc < 1.15:
                        col = midori[7] if u < 0.35 else midori[6]
                    else:
                        l_score = -0.38 * u - 0.32 * dy_c + 0.55
                        if l_score > 0.52:
                            col = midori[7]
                        elif l_score > 0.28:
                            col = midori[6]
                        elif l_score > 0.05:
                            col = midori[5]
                        else:
                            col = midori[4]

                    # Prominent raised rosy-pale underside midrib
                    if abs(x - 15.0) <= 0.65 and 36 <= y <= 43:
                        col = pink[4] if y <= 40 else pink[3]
                    elif abs(x - 16.0) <= 0.45 and 37 <= y <= 42:
                        # Subtle underside shadow next to raised midrib
                        col = midori[4]
                    # Pale lateral underside veins fanning down-outward
                    elif 37 <= y <= 43 and abs(((y - 36.5) - abs(x - 15.0) * 0.55) % 2.4) < 0.38:
                        col = midori[7] if u < 0.45 else midori[6]

                    put_px(fold_layer, x, y, col)

    # Outline hanging sides & bottom tip in midori[0], keeping top fold turnover seamless
    outline_layer(
        fold_layer,
        midori[0],
        skip_fn=lambda x, y: y <= int(round(y_fold_crease(x))),
    )
    composite_opaque(img, fold_layer)

    # 6. Branching cream flower plume (5 distinct frothy panicle branches)
    plume_branches = [
        # Lower-left branch
        [(10.2, 19.0, 2.2), (7.6, 18.2, 2.5), (5.5, 17.2, 2.0)],
        # Lower-right branch
        [(20.8, 19.0, 2.2), (23.4, 18.2, 2.5), (25.5, 17.2, 2.0)],
        # Upper-left branch
        [(11.0, 12.8, 2.3), (8.4, 11.2, 2.7), (6.2, 9.6, 2.1)],
        # Upper-right branch
        [(20.0, 12.8, 2.3), (22.6, 11.2, 2.7), (24.8, 9.6, 2.1)],
        # Tall central apical panicle spire
        [
            (15.5, 12.5, 2.9),
            (13.8, 9.5, 3.0),
            (17.2, 9.6, 2.9),
            (15.3, 6.4, 2.8),
            (15.6, 3.8, 2.2),
            (15.5, 2.0, 1.5),
        ],
    ]

    for puffs in plume_branches:
        b_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        # Compute branch bounding centroid for macro lighting
        avg_x = sum(p[0] for p in puffs) / len(puffs)
        avg_y = sum(p[1] for p in puffs) / len(puffs)

        for y in range(1, 24):
            for x in range(2, 30):
                best_val = -1.0
                best_puff = None
                for px_c, py_c, rad in puffs:
                    d = math.hypot(x - px_c, y - py_c)
                    if d <= rad:
                        val = 1.0 - (d / rad)
                        if val > best_val:
                            best_val = val
                            best_puff = (px_c, py_c, rad)
                if best_puff is not None:
                    px_c, py_c, rad = best_puff
                    # Local puff spherical top-left normal + macro branch normal
                    lx = (x - px_c) / max(1.0, rad)
                    ly = (y - py_c) / max(1.0, rad)
                    mx = (x - avg_x) / 6.0
                    my = (y - avg_y) / 6.0
                    light = -0.45 * lx - 0.48 * ly - 0.22 * mx - 0.20 * my + 0.42

                    # Tiny floret bead texture so panicle looks foamy rather than smooth plastic
                    bead = ((x * 5 + y * 3) % 6 == 0)
                    if bead and light > 0.15:
                        light -= 0.24

                    if light > 0.66:
                        col = cream[6]
                    elif light > 0.42:
                        col = cream[5]
                    elif light > 0.20:
                        col = cream[4]
                    elif light > -0.02:
                        col = cream[3]
                    elif light > -0.24:
                        col = cream[2]
                    else:
                        col = cream[1]
                    put_px(b_layer, x, y, col)

        outline_layer(b_layer, cream[0])
        composite_opaque(img, b_layer)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wild-rhubarb-bolt", (32, 48), draw_wild_rhubarb_bolt()),
        ("fa-hollow-acorn-cup", (16, 16), draw_hollow_acorn_cup()),
        ("fa-meadow-parasol-cap", (32, 32), draw_meadow_parasol_cap()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()