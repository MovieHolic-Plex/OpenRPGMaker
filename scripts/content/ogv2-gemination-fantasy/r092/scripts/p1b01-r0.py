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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMP = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}


def put(px, x, y, col):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = col


def expand_outline_4(core_set, w=32, h=32):
    out = set()
    for x, y in core_set:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in core_set:
                out.add((nx, ny))
    return out


def ellipse_norm(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2


def seg_param_and_dist(px_val, py_val, x1, y1, x2, y2):
    vx, vy = x2 - x1, y2 - y1
    l2 = vx * vx + vy * vy
    if l2 == 0.0:
        return 0.0, math.hypot(px_val - x1, py_val - y1)
    t = max(0.0, min(1.0, ((px_val - x1) * vx + (py_val - y1) * vy) / l2))
    proj_x = x1 + t * vx
    proj_y = y1 + t * vy
    return t, math.hypot(px_val - proj_x, py_val - proj_y)


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid mode {img.mode}; expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid size {img.size}; expected {expected_size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in the locked palette")


def draw_lid_sled():
    """fa-camp-lid-sled: Upside-down broad iron pot lid sled, square blue parcel inside lip, thick tow loop."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    kuro = RAMP["kuro"]
    steel = RAMP["steel"]
    blue = RAMP["blue"]
    straw = RAMP["straw"]
    asphalt = RAMP["asphalt"]
    pavement = RAMP["pavement"]
    ink = RAMP["ink"]

    cx, cy = 15.5, 13.0
    rx, ry = 13.0, 7.0

    # 1. Opaque ground contact shadow under sled belly and rope tow loop
    for y in range(16, 26):
        for x in range(3, 29):
            d = ellipse_norm(x, y, cx + 0.4, 17.5, 12.6, 7.4)
            if d <= 1.0:
                put(px, x, y, pavement[0] if d > 0.78 else asphalt[0])
            if d <= 0.55:
                put(px, x, y, ink[0])

    # Precompute thick rope tow loop core on ground (front of sled)
    loop_cx, loop_cy = 15.5, 25.5
    rope_core = set()
    for y in range(22, 30):
        for x in range(7, 25):
            d_out = ellipse_norm(x, y, loop_cx, loop_cy, 7.6, 3.1)
            d_in = ellipse_norm(x, y, loop_cx, loop_cy + 0.15, 4.1, 1.15)
            if d_out <= 1.0 and d_in > 1.0:
                rope_core.add((x, y))
    rope_outline = expand_outline_4(rope_core)

    # Contact shadow directly beneath rope loop (opaque)
    for x, y in rope_core | rope_outline:
        if y + 1 < 32:
            # Keep open loop center crisp except 1px shadow cast by back strand
            d_hole = ellipse_norm(x, y + 1, loop_cx, loop_cy + 0.2, 3.5, 0.75)
            if d_hole > 1.0 or y <= 24:
                put(px, x, y + 1, asphalt[0])

    # 2. Broad iron pot lid lying upside down (top upturned rim + concave dish + 3/4 curved sled belly)
    lid_top = set()
    lid_belly = set()
    for y in range(4, 25):
        for x in range(2, 30):
            if ellipse_norm(x, y, cx, cy, rx, ry) <= 1.0:
                lid_top.add((x, y))
            else:
                # Extrude front curved sled underside downward up to 3.2 px near center
                x_norm = abs(x - cx) / rx
                if x_norm <= 0.98 and y > cy:
                    depth = 3.2 * math.sqrt(max(0.0, 1.0 - x_norm * x_norm * 0.85))
                    if ellipse_norm(x, y - depth, cx, cy, rx * 0.97, ry) <= 1.0:
                        lid_belly.add((x, y))

    lid_core = lid_top | lid_belly
    lid_outline = expand_outline_4(lid_core)

    for x, y in lid_outline:
        put(px, x, y, kuro[0])

    # Shade 3/4 exterior curved iron sled belly (front face)
    for x, y in lid_belly:
        xn = (x - cx) / rx
        if xn < -0.35:
            col = steel[3]
        elif xn < 0.05:
            col = kuro[4]
        elif xn < 0.45:
            col = kuro[3]
        else:
            col = kuro[2]
        # Bottom-most belly curve shadow and scraped sled runner sheen
        if (x, y + 1) in lid_outline:
            col = kuro[2] if xn < 0.1 else kuro[1]
        elif -0.52 < xn < -0.05 and (x, y + 2) in lid_outline:
            col = steel[4]
        put(px, x, y, col)

    # Shade upturned iron lip & concave interior dish
    in_rx, in_ry = 10.8, 5.4
    for x, y in lid_top:
        d_in = ellipse_norm(x, y, cx, cy + 0.25, in_rx, in_ry)
        xn = (x - cx) / rx
        yn = (y - cy) / ry
        if d_in > 1.0:
            # Upturned lip flange: lit on top-left, shaded on bottom-right
            light = -(xn * 0.7 + yn * 0.7)
            if light > 0.48:
                col = steel[5]
            elif light > 0.15:
                col = steel[4]
            elif light > -0.22:
                col = kuro[4]
            elif light > -0.55:
                col = kuro[3]
            else:
                col = kuro[2]
            if -0.75 < xn < -0.25 and yn < -0.55:
                col = steel[6]
            put(px, x, y, col)
        else:
            # Concave hollow interior: inner wall shaded on top-left, opposite bowl slope lit on bottom-right
            d_wall = ellipse_norm(x, y - 1.3, cx - 0.8, cy + 0.25, in_rx * 0.94, in_ry * 0.90)
            if d_wall > 1.0 and (xn * 0.6 + yn * 0.8) < 0.15:
                col = kuro[1]
            else:
                bowl_light = xn * 0.45 + yn * 0.65
                if bowl_light > 0.35:
                    col = kuro[4]
                elif bowl_light > -0.10:
                    col = kuro[3]
                else:
                    col = kuro[2]
            put(px, x, y, col)

    # Subtle rivets & hammered iron detail on visible left/right concave bed
    put(px, 7, 13, steel[4])
    put(px, 7, 14, kuro[1])
    put(px, 24, 13, kuro[4])
    put(px, 24, 14, kuro[1])

    # Cast shadow of the square provision parcel onto the right concave floor of the lid
    for y in range(11, 18):
        for x in range(21, 25):
            if (x, y) in lid_top and ellipse_norm(x, y, cx, cy + 0.25, in_rx, in_ry) <= 1.0:
                put(px, x, y, kuro[1])

    # 3. Square blue provision parcel sitting inside the upturned lip (strict 3/4 view)
    parcel_core = set()
    for y in range(4, 18):
        for x in range(10, 22):
            # Softly tucked square parcel corners
            if (x in (10, 21)) and (y in (4, 17)):
                continue
            parcel_core.add((x, y))

    parcel_outline = expand_outline_4(parcel_core)
    for x, y in parcel_outline:
        if y <= 18:
            put(px, x, y, blue[0])

    # Top plane of parcel (y = 4..9, ~43% of parcel height) and front face (y = 10..17)
    for x, y in parcel_core:
        if y <= 9:
            # Top plane
            col = blue[4]
            if y == 4 or (x == 10 and y <= 8):
                col = blue[5]
            elif y == 9 and x <= 19:
                col = blue[5] if x <= 14 else blue[4]
            elif (x == y + 6) or (x + y == 25):
                # Subtle folded oilcloth envelope creases
                col = blue[3]
            if x == 21 and y >= 6:
                col = blue[3]
        else:
            # Front face showing depth & cloth folds
            if x <= 12:
                col = blue[3]
            elif x <= 18:
                col = blue[2]
            else:
                col = blue[1]
            if y >= 16:
                col = blue[1]
            if y == 10 and x <= 17:
                col = blue[3]
        put(px, x, y, col)

    # Hemp twine cross-lashing tying the provision parcel
    # Horizontal top twine band (y = 6..7) with pinched side wraps
    put(px, 9, 6, straw[0])
    put(px, 9, 7, straw[0])
    put(px, 22, 6, straw[0])
    put(px, 22, 7, straw[0])
    for x in range(10, 22):
        put(px, x, 6, straw[4] if x < 18 else straw[3])
        put(px, x, 7, straw[3] if x < 18 else straw[2])
    # Vertical twine band across top (x = 15..16, y = 4..9) and down front face (y = 10..17)
    put(px, 15, 3, straw[0])
    put(px, 16, 3, straw[0])
    for y in range(4, 18):
        if y <= 9:
            put(px, 15, y, straw[5] if y <= 6 else straw[4])
            put(px, 16, y, straw[4] if y <= 6 else straw[3])
        else:
            put(px, 15, y, straw[3] if y < 16 else straw[2])
            put(px, 16, y, straw[2] if y < 16 else straw[1])
    # Twine center knot on top plane
    put(px, 15, 6, straw[5])
    put(px, 16, 6, straw[4])
    put(px, 15, 7, straw[4])
    put(px, 16, 7, straw[1])

    # 4. Re-assert front upturned iron lip wrapping IN FRONT OF the parcel's bottom edge
    for y in range(17, 22):
        for x in range(8, 24):
            if (x, y) in lid_top:
                d_in = ellipse_norm(x, y, cx, cy + 0.25, in_rx, in_ry)
                if d_in > 1.0:
                    xn = (x - cx) / rx
                    col = kuro[4] if xn < -0.15 else (kuro[3] if xn < 0.25 else kuro[2])
                    if (x, y - 1) in parcel_core or (x, y - 1) in parcel_outline:
                        put(px, x, y - 1, kuro[0])
                    put(px, x, y, col)

    # 5. Thick braided rope tow loop resting on the ground + iron front mooring ring
    for x, y in rope_outline:
        put(px, x, y, straw[0])

    for x, y in rope_core:
        twist = (x + y) % 3
        is_top_bevel = (x, y - 1) in rope_outline or (x - 1, y) in rope_outline
        is_bot_bevel = (x, y + 1) in rope_outline
        if twist == 0:
            col = straw[5] if is_top_bevel else straw[4]
        elif twist == 1:
            col = straw[4] if is_top_bevel else straw[3]
        else:
            col = straw[2] if not is_bot_bevel else straw[1]
        if is_bot_bevel and y >= 27:
            col = straw[2] if twist == 0 else straw[1]
        put(px, x, y, col)

    # Heavy iron mooring staple/ring bolted to front prow of sled clamping the rope loop
    draw.rectangle([14, 21, 17, 23], outline=kuro[0], fill=kuro[3])
    put(px, 14, 21, steel[4])
    put(px, 15, 21, steel[5])
    put(px, 16, 21, steel[3])
    put(px, 15, 22, steel[4])
    put(px, 16, 22, kuro[2])

    return img


def draw_cairn_cookstool():
    """fa-cairn-cookstool: Round red cedar slab seat on three pale river stones, front crescent dark bark notch."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    aka = RAMP["aka"]
    cedar = RAMP["cedar"]
    darkwood = RAMP["darkwood"]
    concrete = RAMP["concrete"]
    stone = RAMP["stone"]
    asphalt = RAMP["asphalt"]
    pavement = RAMP["pavement"]
    ink = RAMP["ink"]

    # 1. Opaque ground contact shadows under the three river stones
    stone_defs = [
        (7.5, 21.8, 3.9, 3.5, 24),   # Left pale river stone
        (23.5, 21.8, 3.9, 3.5, 24),  # Right pale river stone
        (15.5, 24.2, 4.2, 3.5, 27),  # Front-center pale river stone
    ]
    for scx, scy, srx, sry, flat_y in stone_defs:
        for y in range(int(scy), flat_y + 4):
            for x in range(2, 30):
                d = ellipse_norm(x, y, scx + 0.3, flat_y + 0.6, srx + 0.9, 2.0)
                if d <= 1.0:
                    put(px, x, y, pavement[0] if d > 0.7 else asphalt[0])

    # Deep ambient core shadow under the center of the stool between the three stones
    for y in range(18, 25):
        for x in range(8, 24):
            if ellipse_norm(x, y, 15.5, 21.2, 7.0, 2.8) <= 1.0:
                put(px, x, y, ink[0])

    # 2. Helper to render one plump, rounded pale river stone with top-left light and under-slab cast shadow
    def render_river_stone(scx, scy, srx, sry, flat_y, cast_shadow_y):
        s_core = set()
        for y in range(16, 30):
            if y > flat_y:
                continue
            for x in range(2, 30):
                if ellipse_norm(x, y, scx, scy, srx, sry) <= 1.0:
                    s_core.add((x, y))
        s_out = expand_outline_4(s_core)
        for x, y in s_out:
            put(px, x, y, concrete[0])
        for x, y in s_core:
            xn = (x - scx) / srx
            yn = (y - scy) / sry
            if y <= cast_shadow_y:
                col = concrete[1] if y < cast_shadow_y else concrete[2]
            else:
                light = -(xn * 0.65 + yn * 0.55)
                if light > 0.42:
                    col = concrete[6]
                elif light > 0.14:
                    col = concrete[5] if (x + y) % 4 != 0 else stone[6]
                elif light > -0.22:
                    col = concrete[4] if (x * 3 + y) % 5 != 0 else stone[5]
                elif light > -0.55:
                    col = concrete[3]
                else:
                    col = concrete[2]
                if y == flat_y and xn > -0.1:
                    col = concrete[2] if xn < 0.4 else concrete[1]
            put(px, x, y, col)

    # Render left and right stones first, then front-center stone slightly forward
    render_river_stone(7.5, 21.8, 3.9, 3.5, 24, 19)
    render_river_stone(23.5, 21.8, 3.9, 3.5, 24, 19)
    render_river_stone(15.5, 24.2, 4.2, 3.5, 27, 20)

    # 3. Round slab of red cedar with crescent notch in front edge showing dark bark
    cx, cy = 15.5, 9.2
    rx, ry = 12.6, 5.4
    ncx, ncy = 15.5, 14.8
    nrx, nry = 4.6, 2.7
    slab_thickness = 5

    def in_slab_2d(x, y_plane):
        return (
            ellipse_norm(x, y_plane, cx, cy, rx, ry) <= 1.0
            and ellipse_norm(x, y_plane, ncx, ncy, nrx, nry) > 1.0
        )

    top_plane = set()
    front_wall = {}  # (x, y) -> is_notch_bark_wall
    for y in range(3, 22):
        for x in range(2, 30):
            if in_slab_2d(x, y):
                top_plane.add((x, y))
            else:
                # Check vertical extrusion from top plane downward by slab_thickness
                hit_dy = None
                for dy in range(1, slab_thickness + 1):
                    if in_slab_2d(x, y - dy):
                        hit_dy = dy
                        break
                if hit_dy is not None:
                    # Determine whether this vertical wall pixel belongs to the carved crescent notch
                    y_src = y - hit_dy
                    in_unnotched = ellipse_norm(x, y_src + 1, cx, cy, rx, ry) <= 1.0
                    is_notch = in_unnotched and (10 <= x <= 21)
                    front_wall[(x, y)] = (is_notch, hit_dy)

    slab_core = top_plane | set(front_wall.keys())
    slab_outline = expand_outline_4(slab_core)

    # Material-specific outline: darkwood[0] around dark bark crescent notch, aka[0]/cedar[0] around red cedar
    for x, y in slab_outline:
        near_bark = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (x + dx, y + dy)
            if nb in front_wall and front_wall[nb][0]:
                near_bark = True
                break
        if near_bark or (11 <= x <= 20 and 12 <= y <= 20):
            put(px, x, y, darkwood[0])
        elif y <= 9:
            put(px, x, y, cedar[0])
        else:
            put(px, x, y, aka[0])

    # Shade 3/4 vertical front face of slab (red cedar outer edge vs dark bark inside crescent notch)
    for (x, y), (is_notch, hit_dy) in front_wall.items():
        if is_notch:
            # Concave crescent notch showing rough vertical dark bark
            # Left inner curve faces away from top-left light; right inner curve catches light
            ridge = (x * 7 + (y // 3)) % 3
            if x <= 14:
                col = darkwood[1] if ridge != 0 else darkwood[0]
                if x == 14 and hit_dy in (2, 3):
                    col = darkwood[2]
            elif x <= 17:
                col = darkwood[2] if ridge == 0 else (darkwood[3] if ridge == 1 else darkwood[1])
            else:
                col = darkwood[4] if ridge == 1 else (darkwood[3] if ridge == 2 else darkwood[2])
            if hit_dy == slab_thickness or (x, y + 1) in slab_outline:
                col = darkwood[1] if x >= 16 else darkwood[0]
            put(px, x, y, col)
        else:
            # Split red cedar front wall flanking the crescent notch
            xn = (x - cx) / rx
            grain = (x * 5 + y) % 4
            if xn < -0.45:
                col = aka[5] if grain != 0 else aka[4]
            elif xn < 0.0:
                col = aka[4] if grain != 0 else aka[3]
            elif xn < 0.5:
                col = aka[3] if grain != 0 else aka[2]
            else:
                col = aka[2] if grain != 0 else aka[1]
            if hit_dy == slab_thickness:
                col = aka[2] if xn < 0.0 else aka[1]
            put(px, x, y, col)

    # Shade red cedar top seat plane (concentric heartwood rings, pale sapwood rim, dark bark crescent lip)
    for x, y in top_plane:
        d_rad = math.sqrt(ellipse_norm(x, y, cx, cy - 0.1, rx, ry))
        d_notch = ellipse_norm(x, y, ncx, ncy, nrx + 1.0, nry + 0.85)
        xn = (x - cx) / rx
        yn = (y - cy) / ry
        light = -(xn * 0.6 + yn * 0.6)

        if d_notch <= 1.0 and y >= 11:
            # Thin dark cambium/bark rim along the top edge of the crescent notch
            col = darkwood[2] if x < 16 else darkwood[3]
        elif d_rad > 0.84:
            # Narrow pale cedar sapwood outer bevel
            if light > 0.35:
                col = cedar[6]
            elif light > -0.15:
                col = cedar[5]
            else:
                col = cedar[4]
        else:
            # Warm red cedar heartwood with concentric annual growth rings
            ring_wave = abs(d_rad - 0.24) < 0.06 or abs(d_rad - 0.50) < 0.055 or abs(d_rad - 0.72) < 0.045
            if d_rad < 0.09:
                col = aka[2]
            elif ring_wave:
                col = aka[4] if light > 0.1 else aka[3]
            else:
                if light > 0.38:
                    col = aka[6]
                elif light > -0.15:
                    col = aka[5]
                else:
                    col = aka[4]
        put(px, x, y, col)

    # Fine radial seasoning check on the cedar seat top
    put(px, 17, 8, aka[3])
    put(px, 18, 8, aka[3])
    put(px, 19, 7, aka[4])

    return img


def draw_frying_pan_case():
    """fa-camp-frying-pan-case: Open round ochre leather case in two halves, black frying pans, broad outward handles."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    yellow = RAMP["yellow"]
    floorwood = RAMP["floorwood"]
    rooftile = RAMP["rooftile"]
    kuro = RAMP["kuro"]
    steel = RAMP["steel"]
    asphalt = RAMP["asphalt"]
    pavement = RAMP["pavement"]

    # Two open round clamshell halves angled naturally on ground in 3/4 view
    cx1, cy1 = 11.8, 10.5  # Upper-left half
    cx2, cy2 = 19.2, 19.2  # Lower-right half
    crx, cry = 6.7, 4.6

    # 1. Opaque ground contact shadows under both case halves, front clasp, and projecting handles
    for y in range(9, 31):
        for x in range(1, 31):
            d1 = ellipse_norm(x, y, cx1 + 0.3, cy1 + 3.2, crx + 0.5, cry + 0.3)
            d2 = ellipse_norm(x, y, cx2 + 0.3, cy2 + 3.5, crx + 0.6, cry + 0.4)
            _, dh1 = seg_param_and_dist(x, y, 7.2, 11.2, 2.4, 9.8)
            _, dh2 = seg_param_and_dist(x, y, 23.8, 21.8, 28.5, 23.4)
            if d1 <= 1.0 or d2 <= 1.0 or dh1 <= 1.7 or dh2 <= 1.7:
                edge = (0.8 < d1 <= 1.0) or (0.8 < d2 <= 1.0)
                put(px, x, y, pavement[0] if edge else asphalt[0])
    put(px, 21, 29, asphalt[0])
    put(px, 22, 30, asphalt[0])
    put(px, 23, 30, pavement[0])

    # Helper to build and render one open round ochre leather case half
    def render_leather_half(hcx, hcy, wall_depth, has_top_tab=False, has_front_strap=False):
        top_set = set()
        wall_set = set()
        extra_set = set()
        for y in range(2, 30):
            for x in range(1, 31):
                if ellipse_norm(x, y, hcx, hcy, crx, cry) <= 1.0:
                    top_set.add((x, y))
                elif y > hcy and abs(x - hcx) <= crx:
                    # 3/4 vertical front leather wall
                    for step in (1.0, 1.8, wall_depth):
                        if step <= wall_depth and ellipse_norm(x, y - step, hcx, hcy, crx * 0.99, cry) <= 1.0:
                            wall_set.add((x, y))
                            break
        if has_top_tab:
            # Small unbuckled snap tab on outer upper-left rim
            for tx, ty in ((8, 5), (9, 5), (8, 6)):
                extra_set.add((tx, ty))
        if has_front_strap:
            # Unfastened leather closure strap & buckle flap on front-right rim
            for ty in range(26, 29):
                for tx in range(21, 24):
                    if not (tx == 21 and ty == 28):
                        extra_set.add((tx, ty))

        half_core = top_set | wall_set | extra_set
        half_out = expand_outline_4(half_core)
        for x, y in half_out:
            put(px, x, y, yellow[0])

        # Shade 3/4 vertical front ochre leather wall
        for x, y in wall_set:
            xn = (x - hcx) / crx
            if xn < -0.35:
                col = yellow[3]
            elif xn < 0.15:
                col = yellow[2]
            elif xn < 0.55:
                col = rooftile[4]
            else:
                col = yellow[1]
            if (x, y + 1) in half_out:
                col = yellow[1] if xn < 0.2 else floorwood[1]
            elif (x + y) % 3 == 0 and -0.5 < xn < 0.4:
                # Subtle front saddle-stitching seam
                col = yellow[4] if xn < 0.0 else yellow[3]
            put(px, x, y, col)

        # Shade padded ochre leather top rim & interior leather lining
        for x, y in top_set:
            d_rad = math.sqrt(ellipse_norm(x, y, hcx, hcy, crx, cry))
            xn = (x - hcx) / crx
            yn = (y - hcy) / cry
            light = -(xn * 0.65 + yn * 0.65)
            if d_rad > 0.72:
                if light > 0.35:
                    col = yellow[4]
                elif light > -0.15:
                    col = yellow[3]
                elif light > -0.5:
                    col = rooftile[5]
                else:
                    col = yellow[2]
                # Saddle stitching ticks along rolled leather perimeter
                if d_rad > 0.84 and (x * 2 + y * 3) % 4 == 0:
                    col = yellow[5] if light > 0.0 else yellow[4]
            else:
                # Recessed ochre suede interior bed beneath the pan
                col = yellow[1] if light < 0.1 else yellow[2]
            put(px, x, y, col)

        if has_top_tab:
            put(px, 8, 5, yellow[3])
            put(px, 9, 5, steel[5])
            put(px, 8, 6, yellow[2])
        if has_front_strap:
            for tx, ty in extra_set:
                put(px, tx, ty, yellow[2] if ty < 28 else yellow[1])
            put(px, 22, 27, steel[5])
            put(px, 23, 27, steel[3])

    # Helper to render one nested black cast-iron frying pan with broad outward handle
    def render_nested_pan(pcx, pcy, hx1, hy1, hx2, hy2, hole_xy, glint_xy):
        prx, pry = 4.9, 3.2
        bowl_set = set()
        handle_top = set()
        handle_side = set()

        for y in range(2, 30):
            for x in range(1, 31):
                if ellipse_norm(x, y, pcx, pcy, prx, pry) <= 1.0:
                    bowl_set.add((x, y))
                t, dist = seg_param_and_dist(x, y, hx1, hy1, hx2, hy2)
                # Broad skillet handle flares from neck (1.15) toward broad rounded paddle tip (1.55)
                hw = 1.15 + 0.42 * t
                if dist <= hw:
                    handle_top.add((x, y))
                else:
                    t_up, dist_up = seg_param_and_dist(x, y - 1.0, hx1, hy1, hx2, hy2)
                    hw_up = 1.15 + 0.42 * t_up
                    if dist_up <= hw_up:
                        handle_side.add((x, y))

        pan_core = bowl_set | handle_top | handle_side
        pan_out = expand_outline_4(pan_core)
        for x, y in pan_out:
            put(px, x, y, kuro[0])

        # 3/4 underside thickness of broad handle
        for x, y in handle_side:
            put(px, x, y, kuro[1])

        # Broad handle top face
        for x, y in handle_top:
            is_upper_edge = (x, y - 1) in pan_out or (x - 1, y) in pan_out
            if is_upper_edge:
                col = kuro[4]
            else:
                col = kuro[3] if (x + y) % 3 != 0 else kuro[2]
            put(px, x, y, col)

        # Nested round frying pan lip, vertical inner cast-iron wall, and flat seasoned cooking floor
        irx, iry = 3.7, 2.2
        for x, y in bowl_set:
            d_in = ellipse_norm(x, y, pcx, pcy + 0.15, irx, iry)
            xn = (x - pcx) / prx
            yn = (y - pcy) / pry
            if d_in > 1.0:
                # Raised cast-iron skillet rim
                light = -(xn * 0.65 + yn * 0.65)
                if light > 0.38:
                    col = kuro[5]
                elif light > -0.1:
                    col = kuro[4]
                elif light > -0.5:
                    col = kuro[3]
                else:
                    col = kuro[2]
            else:
                # Recessed pan interior: dark inner wall on top-left, flat cooking bed with diagonal sheen
                d_wall = ellipse_norm(x, y - 1.0, pcx - 0.7, pcy + 0.15, irx * 0.92, iry * 0.88)
                if d_wall > 1.0 and (xn * 0.6 + yn * 0.8) < 0.2:
                    col = kuro[1]
                else:
                    sheen = abs((x - pcx) + (y - pcy) * 1.2)
                    if sheen < 0.95:
                        col = kuro[4]
                    elif sheen < 2.1:
                        col = kuro[3]
                    else:
                        col = kuro[2]
            put(px, x, y, col)

        # Hanging eyelet hole and metallic rim glint near broad tip of handle
        put(px, hole_xy[0], hole_xy[1], kuro[0])
        put(px, glint_xy[0], glint_xy[1], kuro[5])

    # 2. Render Upper-Left leather case half and its nested black frying pan (broad handle pointing outward left)
    render_leather_half(cx1, cy1, wall_depth=2.4, has_top_tab=True, has_front_strap=False)
    render_nested_pan(
        pcx=cx1,
        pcy=cy1 + 0.15,
        hx1=7.2,
        hy1=9.9,
        hx2=2.6,
        hy2=8.3,
        hole_xy=(3, 8),
        glint_xy=(4, 8),
    )

    # 3. Stitched ochre leather central hinge strap connecting the two halves
    hinge_core = set()
    for y in range(12, 18):
        for x in range(12, 19):
            _, dh = seg_param_and_dist(x, y, 14.3, 13.5, 16.7, 15.8)
            if dh <= 2.1:
                hinge_core.add((x, y))
    for x, y in hinge_core:
        if x + y == 30:
            # Central fold crease of open leather hinge
            put(px, x, y, yellow[1])
        elif x + y == 29:
            put(px, x, y, yellow[4])
        else:
            put(px, x, y, yellow[2] if x > 15 else yellow[3])
    put(px, 13, 16, yellow[0])
    put(px, 17, 13, yellow[0])

    # 4. Render Lower-Right leather case half and its nested black frying pan (broad handle pointing outward right)
    render_leather_half(cx2, cy2, wall_depth=2.9, has_top_tab=False, has_front_strap=True)
    render_nested_pan(
        pcx=cx2,
        pcy=cy2 + 0.15,
        hx1=23.8,
        hy1=19.9,
        hx2=28.4,
        hy2=21.6,
        hole_xy=(28, 22),
        glint_xy=(27, 21),
    )

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-camp-lid-sled": draw_lid_sled(),
        "fa-cairn-cookstool": draw_cairn_cookstool(),
        "fa-camp-frying-pan-case": draw_frying_pan_case(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()