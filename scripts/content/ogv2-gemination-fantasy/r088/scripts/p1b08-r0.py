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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for shades in PAL.values() for c in shades}


def col(ramp, idx):
    shades = PAL[ramp]
    idx = max(0, min(len(shades) - 1, idx))
    return shades[idx]


def put(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hline(img, x1, x2, y, rgba):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, rgba)


def composite(dst, src):
    w, h = dst.size
    sp = src.load()
    dp = dst.load()
    for y in range(h):
        for x in range(w):
            if sp[x, y][3] == 255:
                dp[x, y] = sp[x, y]


def add_outline_1px(img, outline_rgba):
    w, h = img.size
    px = img.load()
    to_set = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] == 255:
                        to_set.append((x, y))
                        break
    for x, y in to_set:
        px[x, y] = outline_rgba


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid mode {img.mode}, expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid size {img.size}, expected {expected_size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Alpha {a} at ({x},{y}) is not binary 0 or 255")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Color {(r, g, b)} at ({x},{y}) is not in locked palette")


def draw_bowtie_topiary_pair():
    """32x48: Boxwood clipped into two broad green cones meeting tip to tip,
    rising from a square rust-red pot, with a sliver of trunk visible below the lower cone."""
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(101)

    # 1. Opaque ground contact shadow under the square pot
    hline(img, 7, 25, 46, col("asphalt", 0))
    put(img, 6, 46, col("pavement", 0))
    put(img, 26, 46, col("pavement", 0))
    hline(img, 5, 26, 45, col("asphalt", 0))
    put(img, 27, 45, col("pavement", 0))
    put(img, 5, 44, col("pavement", 0))
    hline(img, 26, 27, 44, col("pavement", 0))

    # 2. Square rust-red pot (strict 3/4 top-down view: rectangular top plane + front face)
    # Back rim top outline and surface (y=32..35)
    hline(img, 6, 25, 32, col("brick", 0))
    put(img, 5, 33, col("brick", 0))
    hline(img, 6, 16, 33, col("brick", 5))
    hline(img, 17, 23, 33, col("brick", 4))
    hline(img, 24, 25, 33, col("brick", 3))
    put(img, 26, 33, col("brick", 0))

    for y in (34, 35):
        put(img, 5, y, col("brick", 0))
        put(img, 6, y, col("brick", 6))
        put(img, 7, y, col("brick", 5))
        put(img, 24, y, col("brick", 3))
        put(img, 25, y, col("brick", 4))
        put(img, 26, y, col("brick", 0))

    # Potting soil visible inside the pot's square top opening (x=8..23, y=34..35)
    hline(img, 8, 23, 34, col("soil", 1))
    hline(img, 9, 13, 34, col("soil", 2))
    put(img, 8, 34, col("soil", 0))
    hline(img, 18, 23, 34, col("soil", 0))

    hline(img, 8, 23, 35, col("soil", 2))
    hline(img, 9, 12, 35, col("soil", 3))
    put(img, 10, 35, col("soil", 4))
    hline(img, 17, 22, 35, col("soil", 1))
    put(img, 23, 35, col("soil", 0))

    # Sliver of trunk rising from the pot soil up into the lower cone (x=13..18, y=28..35)
    # Drawn before the pot's front rim and before the lower cone so depth overlap is exact
    hline(img, 13, 18, 35, col("soil", 0))
    put(img, 13, 35, col("soil", 1))
    for y in range(28, 35):
        under_shadow = y <= 29
        put(img, 13, y, col("wood", 0))
        put(img, 14, y, col("wood", 3 if under_shadow else 5))
        put(img, 15, y, col("wood", 2 if under_shadow else 4))
        put(img, 16, y, col("wood", 1 if under_shadow else 3))
        put(img, 17, y, col("wood", 1))
        put(img, 18, y, col("wood", 0))
    # Subtle vertical bark highlight & knot on exposed trunk sliver
    put(img, 15, 31, col("wood", 5))
    put(img, 15, 32, col("wood", 6))
    put(img, 16, 33, col("wood", 2))

    # Pot front rim top lip (y=36) & overhanging vertical rim face (y=37)
    put(img, 5, 36, col("brick", 0))
    hline(img, 6, 10, 36, col("brick", 5))
    hline(img, 11, 16, 36, col("brick", 6))
    hline(img, 17, 21, 36, col("brick", 5))
    hline(img, 22, 25, 36, col("brick", 4))
    put(img, 26, 36, col("brick", 0))

    put(img, 5, 37, col("brick", 0))
    hline(img, 6, 9, 37, col("brick", 4))
    hline(img, 10, 17, 37, col("brick", 3))
    hline(img, 18, 22, 37, col("brick", 2))
    hline(img, 23, 25, 37, col("brick", 1))
    put(img, 26, 37, col("brick", 0))

    # Under-rim shadow groove (y=38)
    put(img, 6, 38, col("brick", 0))
    hline(img, 7, 24, 38, col("brick", 1))
    put(img, 25, 38, col("brick", 0))

    # Pot square front body (y=39..43)
    for y in range(39, 44):
        put(img, 6, y, col("brick", 0))
        put(img, 7, y, col("brick", 5))
        put(img, 8, y, col("brick", 4))
        hline(img, 9, 16, y, col("brick", 3))
        hline(img, 17, 22, y, col("brick", 2))
        hline(img, 23, 24, y, col("brick", 1))
        put(img, 25, y, col("brick", 0))

    # Recessed square decorative panel on pot front face (x=10..21, y=40..42)
    hline(img, 10, 21, 40, col("brick", 1))
    put(img, 10, 41, col("brick", 1))
    hline(img, 11, 15, 41, col("brick", 3))
    hline(img, 16, 20, 41, col("brick", 2))
    put(img, 21, 41, col("brick", 4))
    hline(img, 10, 16, 42, col("brick", 4))
    hline(img, 17, 21, 42, col("brick", 3))

    # Pot base molding (y=44) and bottom outline (y=45)
    put(img, 6, 44, col("brick", 0))
    hline(img, 7, 13, 44, col("brick", 4))
    hline(img, 14, 19, 44, col("brick", 3))
    hline(img, 20, 22, 44, col("brick", 2))
    hline(img, 23, 24, 44, col("brick", 1))
    put(img, 25, 44, col("brick", 0))
    hline(img, 6, 25, 45, col("brick", 0))

    # 3. Lower cone (upright cone: apex at y=16 meeting upper cone tip-to-tip, broad base y=25..28)
    cx = 15.5
    lower_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(16, 28):
        if y <= 25:
            hw = 1.3 + (y - 16) * (10.3 / 9.0)  # flares from ~1.3 to 11.6 (with outline -> x=3..28)
        else:
            # Elliptical 3/4 bottom curve centered at y=25.0, ry=2.6
            dy = (y - 25.0) / 2.6
            if dy >= 1.0:
                continue
            hw = 11.6 * math.sqrt(max(0.0, 1.0 - dy * dy))
        x_min = int(math.ceil(cx - hw))
        x_max = int(math.floor(cx + hw))
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / max(hw, 1.0)
            if nx < -0.38:
                s = 5
            elif nx < 0.08:
                s = 4
            elif nx < 0.48:
                s = 3
            else:
                s = 2
            # Subtle leaf-cluster texture
            if ((x * 3 + y * 5) % 7 == 0) and nx < 0.25 and y > 18:
                s = min(6, s + 1)
            elif ((x * 5 + y * 3) % 8 == 0) and nx > -0.1:
                s = max(1, s - 1)
            # Shadow near apex cast by upper cone & rounded bottom rim tuck
            if y <= 18:
                s = max(1, s - 1)
            if y >= 26:
                s = max(1, s - 1)
            if nx > 0.72:
                s = 1
            put(lower_layer, x, y, col("foliage", s))

    # Leafy boxwood tufts on lower cone left sunlit slope
    for tx, ty in ((8, 22), (9, 22), (10, 20), (11, 20), (7, 24), (11, 23)):
        put(lower_layer, tx, ty, col("foliage", 6))
    add_outline_1px(lower_layer, col("foliage", 0))
    composite(img, lower_layer)

    # 4. Upper cone (inverted cone: broad 3/4 circular top plane y=2..8, tapering to tip at y=15)
    upper_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    top_cy = 5.2
    top_rx = 11.6
    top_ry = 2.8

    for y in range(3, 16):
        # Check membership in the top elliptical disk or downward-tapering cone frustum
        in_top_y = abs(y - top_cy) <= top_ry
        hw_top = top_rx * math.sqrt(max(0.0, 1.0 - ((y - top_cy) / top_ry) ** 2)) if in_top_y else 0.0
        if y >= 5:
            hw_cone = 11.6 - (y - 5) * (10.3 / 10.0)  # tapers smoothly to ~1.3 at y=15
        else:
            hw_cone = 0.0
        hw = max(hw_top, hw_cone)
        if hw <= 0.4:
            continue
        x_min = int(math.ceil(cx - hw))
        x_max = int(math.floor(cx + hw))
        for x in range(x_min, x_max + 1):
            dx_norm = (x - cx) / top_rx
            if abs(dx_norm) <= 1.0:
                y_front_rim = top_cy + top_ry * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
            else:
                y_front_rim = top_cy

            nx = (x - cx) / max(hw, 1.0)
            if y <= y_front_rim + 0.15:
                # Visible 3/4 clipped circular top plane ( ~30% of foliage height )
                if nx < -0.15:
                    s = 5
                elif nx < 0.42:
                    s = 4
                else:
                    s = 3
                # Sunlit boxwood clusters on top-left of flat clipped top
                if nx < 0.15 and y <= 6 and ((x + y) % 3 != 0):
                    s = 6
                # Crisp lit front rim bevel separating top plane from downward slope
                if abs(y - y_front_rim) <= 0.65 and nx < 0.35:
                    s = min(6, s + 1)
            else:
                # Downward-sloping conical wall (1 step darker than top plane)
                if nx < -0.35:
                    s = 4
                elif nx < 0.12:
                    s = 3
                elif nx < 0.52:
                    s = 2
                else:
                    s = 1
                if ((x * 7 + y * 3) % 6 == 0) and nx < 0.0:
                    s = min(5, s + 1)
                elif ((x * 3 + y * 7) % 7 == 0) and nx > 0.1:
                    s = max(1, s - 1)
            put(upper_layer, x, y, col("foliage", s))

    add_outline_1px(upper_layer, col("foliage", 0))
    composite(img, upper_layer)

    # Ensure crisp continuous living tip-to-tip junction at the bowtie waist (y=15..16)
    put(img, 14, 15, col("foliage", 0))
    put(img, 15, 15, col("foliage", 3))
    put(img, 16, 15, col("foliage", 2))
    put(img, 17, 15, col("foliage", 0))
    put(img, 14, 16, col("foliage", 0))
    put(img, 15, 16, col("foliage", 3))
    put(img, 16, 16, col("foliage", 1))
    put(img, 17, 16, col("foliage", 0))

    # Extra rng-seeded micro-highlights for natural clipped boxwood texture
    for _ in range(5):
        rx_pt = rng.randint(7, 14)
        ry_pt = rng.randint(4, 6)
        put(img, rx_pt, ry_pt, col("foliage", 6))

    return img


def draw_hazel_stick(w, h, pts, cut_tip=None):
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        for st in range(steps + 1):
            t = st / steps
            fx = x0 + (x1 - x0) * t
            fy = y0 + (y1 - y0) * t
            ix = int(round(fx))
            iy = int(round(fy))
            # Lit top-left wood pixel + shaded bottom-right cylinder pixel
            put(layer, ix, iy, col("cedar", 4))
            if abs(x1 - x0) >= abs(y1 - y0):
                put(layer, ix, iy + 1, col("cedar", 2))
            else:
                put(layer, ix + 1, iy, col("cedar", 2))
            if (ix + iy) % 4 == 0:
                put(layer, ix, iy, col("cedar", 5))
    if cut_tip is not None:
        tx, ty = cut_tip
        put(layer, tx, ty, col("cedar", 6))
        put(layer, tx + 1, ty, col("cedar", 5))
    add_outline_1px(layer, col("cedar", 0))
    return layer


def draw_cantaloupe_sling():
    """32x32: One large ribbed melon sits in a low fork of three hazel sticks,
    with a broad vine leaf shading its top and the green stem curling down onto the soil."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soil bed + soft contact shadow in 3/4 top-down view (y=22..30, x=2..29)
    soil_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    scx, scy = 15.5, 26.0
    srx, sry = 12.6, 3.3
    for y in range(22, 30):
        for x in range(3, 29):
            dx = (x - scx) / srx
            dy = (y - scy) / sry
            wobble = 0.06 * math.sin(x * 1.1 + y * 0.7)
            if dx * dx + dy * dy <= 1.0 + wobble:
                # Top-left lit earth, dark shadow directly under melon & sticks
                dist_center = math.hypot((x - 14.5) / 7.5, (y - 25.0) / 2.2)
                if dist_center < 0.75:
                    s = 0
                elif dist_center < 1.08:
                    s = 1
                elif x < 13 and y < 27:
                    s = 3
                else:
                    s = 2
                if (x * 5 + y * 3) % 7 == 0 and s >= 2:
                    s = min(4, s + 1)
                if y >= 28:
                    s = max(1, s - 1)
                put(soil_layer, x, y, col("soil", s))
    add_outline_1px(soil_layer, col("soil", 0))
    # Extra grounded contact shadow along bottom rim
    hline(img, 7, 24, 30, col("asphalt", 0))
    composite(img, soil_layer)

    # 2. Stick 1 upper-back prong (emerges behind the melon to upper-right-back)
    stick1_back = draw_hazel_stick(w, h, [(17, 12), (23, 4)], cut_tip=(23, 4))
    composite(img, stick1_back)

    # 3. Large ribbed cantaloupe melon (x=6..24, y=7..23)
    melon_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mcx, mcy = 14.8, 15.2
    mrx, mry = 8.4, 7.2
    for y in range(8, 23):
        s_lat = math.sin(math.pi * max(0.05, min(0.95, (y - 7.5) / 15.5)))
        grooves = [
            14.8 - 6.1 * s_lat,
            14.8 - 2.3 * s_lat,
            14.8 + 1.7 * s_lat,
            14.8 + 5.4 * s_lat,
        ]
        for x in range(6, 24):
            nx = (x - mcx) / mrx
            ny = (y - mcy) / mry
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                nz = math.sqrt(max(0.0, 1.0 - r2))
                # Directional top-left lighting
                dot = nx * (-0.52) + ny * (-0.58) + nz * 0.62
                if dot > 0.62:
                    shade = 5
                elif dot > 0.34:
                    shade = 4
                elif dot > 0.02:
                    shade = 3
                elif dot > -0.28:
                    shade = 2
                else:
                    shade = 1

                # Carve longitudinal meridian rib sutures & plump lobe crests
                min_g = min(abs(x - gx) for gx in grooves)
                nearest_gx = min(grooves, key=lambda gx: abs(x - gx))
                if min_g < 0.56 and y >= 9:
                    shade = max(1, shade - 2)
                elif 0.6 <= (nearest_gx - x) <= 1.45 and dot > 0.05:
                    shade = min(5, shade + 1)

                # Subtle cantaloupe rind netting texture
                if (x * 7 + y * 11) % 9 == 0 and min_g >= 0.6:
                    if shade in (3, 4):
                        put(melon_layer, x, y, col("straw", 4 if shade == 4 else 3))
                        continue

                # Cast shadow on upper melon rind from the broad shading vine leaf
                if y <= 11 and 7 <= x <= 17:
                    shade = max(1, shade - 1)
                if y == 11 and 8 <= x <= 16:
                    shade = max(1, shade - 1)

                put(melon_layer, x, y, col("orange", shade))

    add_outline_1px(melon_layer, col("orange", 0))
    composite(img, melon_layer)

    # 4. Low fork of three hazel sticks cradling the melon
    # Stick 1 lower-left leg (connects visually with stick1_back through the low fork)
    stick1_front = draw_hazel_stick(w, h, [(5, 26), (14, 23)])
    # Stick 2: left fork prong jutting up-left (2, 12), passing under melon to foot (19, 28)
    stick2 = draw_hazel_stick(w, h, [(2, 12), (8, 18), (14, 23), (19, 28)], cut_tip=(2, 12))
    # Stick 3: right fork prong jutting up-right (28, 12), crossing fork to foot (11, 28)
    stick3 = draw_hazel_stick(w, h, [(28, 12), (22, 18), (15, 23), (11, 28)], cut_tip=(28, 12))

    composite(img, stick1_front)
    composite(img, stick2)
    composite(img, stick3)

    # Tuck the three stick bases into the soil with 1-2px dark soil collars
    for fx, fy in ((5, 27), (6, 27), (11, 29), (12, 29), (19, 29), (20, 29)):
        put(img, fx, fy, col("soil", 0))
    for fx, fy in ((4, 26), (10, 28), (20, 28)):
        put(img, fx, fy, col("soil", 2))

    # 5. Broad vine leaf shading the melon's top (3/4 palmate cucurbit leaf, x=5..18, y=2..11)
    leaf_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    leaf_rows = {
        3: (10, 14),
        4: (8, 16),
        5: (6, 17),
        6: (6, 17),
        7: (6, 16),
        8: (7, 15),
        9: (8, 14),
        10: (10, 12),
    }
    for y, (x1, x2) in leaf_rows.items():
        for x in range(x1, x2 + 1):
            # Scalloped notches between lobes
            if (x == 9 and y == 9) or (x == 14 and y == 9) or (x == 16 and y == 4):
                continue
            if x + y <= 16:
                s = 5
            elif x <= 14 and y <= 8:
                s = 4
            else:
                s = 3
            if y >= 9:
                s = max(2, s - 1)
            put(leaf_layer, x, y, col("foliage", s))

    # Palmate leaf veins radiating from stem attachment at (15, 6)
    for vx, vy in ((14, 6), (13, 6), (11, 5), (9, 6), (12, 7), (10, 8), (12, 4)):
        put(leaf_layer, vx, vy, col("foliage", 6))
    add_outline_1px(leaf_layer, col("foliage", 0))
    composite(img, leaf_layer)

    # 6. Green stem emerging from crown (16, 7) and curling down onto the right soil patch
    stem_upper = [
        (16, 7), (17, 7), (18, 8), (19, 9), (20, 11),
        (21, 13), (21, 15), (21, 17), (22, 19), (22, 21), (23, 23),
    ]
    # Draw dark outline/shadow first around the descending vine stem
    for sx, sy in stem_upper:
        put(img, sx - 1, sy, col("foliage", 0))
        put(img, sx + 1, sy, col("foliage", 0))
        put(img, sx, sy + 1, col("foliage", 0))
    for i, (sx, sy) in enumerate(stem_upper):
        put(img, sx, sy, col("foliage", 6 if i < 5 else 5))
        if sy <= 20:
            put(img, sx + 1, sy, col("foliage", 3))
            put(img, sx + 2, sy, col("foliage", 0))

    # Open spiral vine curl resting directly on the dark soil (x=21..26, y=24..28)
    curl_shadow = [(24, 25), (26, 27), (25, 28), (24, 28), (23, 28), (22, 28), (21, 27)]
    for cx_p, cy_p in curl_shadow:
        put(img, cx_p, cy_p, col("foliage", 0))

    curl_lit = [
        (23, 24, 5), (24, 24, 6), (25, 24, 6), (26, 25, 5),
        (26, 26, 5), (25, 27, 4), (24, 27, 5), (23, 27, 5),
        (22, 27, 4), (21, 26, 5), (22, 25, 6), (23, 25, 6),
    ]
    for cx_p, cy_p, sh in curl_lit:
        put(img, cx_p, cy_p, col("foliage", sh))

    return img


def draw_frond_lobe(layer, pts, base_shade):
    draw = ImageDraw.Draw(layer)
    draw.polygon(pts, fill=col("foliage", base_shade))


def draw_carrot_shoulder_bed():
    """32x32: One broad orange carrot shoulder bulges through a split mound of dark soil,
    crowned by three chunky green fronds that fan in different directions."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the soil mound
    hline(img, 6, 25, 30, col("asphalt", 0))
    put(img, 5, 30, col("pavement", 0))
    put(img, 26, 30, col("pavement", 0))
    hline(img, 4, 27, 29, col("asphalt", 0))

    # 2. Split mound of dark soil (back & side heaved lobes, x=2..29, y=16..29)
    mound_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(17, 29):
        for x in range(3, 29):
            # Two pushed-up shoulders flanking the bulging carrot + wide earthy base
            d_base = ((x - 15.5) / 12.8) ** 2 + ((y - 24.2) / 5.2) ** 2
            d_left = ((x - 8.2) / 5.2) ** 2 + ((y - 21.2) / 4.2) ** 2
            d_right = ((x - 22.8) / 5.2) ** 2 + ((y - 21.4) / 4.2) ** 2
            # Small V-cleft notch at bottom-center where the split reaches front edge
            if y == 28 and 15 <= x <= 16:
                continue
            if min(d_base, d_left, d_right) <= 1.0:
                if x < 10 and y < 22:
                    s = 3
                elif x < 15 and y < 25:
                    s = 2
                elif x < 22 and y < 24:
                    s = 2
                else:
                    s = 1
                # Earthy clod texture keeping overall mound dark soil
                if (x * 3 + y * 5) % 8 == 0 and y < 25 and x < 23:
                    s = min(4, s + 1)
                elif (x * 7 + y * 3) % 7 == 0 or y >= 27:
                    s = max(0, s - 1)
                put(mound_layer, x, y, col("soil", s))

    add_outline_1px(mound_layer, col("soil", 0))
    composite(img, mound_layer)

    # 3. Broad orange carrot shoulder bulging up in 3/4 view (x=9..22, y=13..24)
    carrot_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ccx = 15.5
    top_cy, top_rx, top_ry = 16.0, 5.6, 2.5
    for y in range(14, 25):
        for x in range(10, 22):
            in_top = ((x - ccx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2 <= 1.0
            # Broad barrel/shoulder tapering slightly as it enters soil
            body_hw = 5.7 - max(0.0, (y - 18) * 0.22)
            in_body = (y >= 16) and (abs(x - ccx) <= body_hw)
            if in_top or in_body:
                nx = (x - ccx) / 5.7
                dx_n = (x - ccx) / top_rx
                y_rim = top_cy + top_ry * math.sqrt(max(0.0, 1.0 - min(1.0, dx_n * dx_n)))

                if y <= y_rim:
                    # 3/4 visible top shoulder crown plane
                    if nx < -0.2:
                        s = 5
                    elif nx < 0.35:
                        s = 4
                    else:
                        s = 3
                    # Root crown collar ring around frond attachment
                    if abs(x - ccx) <= 2.3 and abs(y - 15.0) <= 1.1:
                        put(carrot_layer, x, y, col("moss", 2 if nx < 0 else 1))
                        continue
                else:
                    # Bulging front face of the broad carrot shoulder
                    if nx < -0.45:
                        s = 4
                    elif nx < -0.1:
                        s = 4 if y < 21 else 3
                    elif nx < 0.35:
                        s = 3
                    elif nx < 0.7:
                        s = 2
                    else:
                        s = 1
                put(carrot_layer, x, y, col("orange", s))

    # Characteristic horizontal carrot root creases / lenticels
    for lx1, lx2, ly, lsh in (
        (11, 13, 17, 5),
        (13, 16, 18, 2),
        (18, 20, 19, 1),
        (11, 14, 20, 3),
        (15, 19, 21, 2),
        (12, 15, 22, 2),
    ):
        hline(carrot_layer, lx1, lx2, ly, col("orange", lsh))

    add_outline_1px(carrot_layer, col("orange", 0))
    composite(img, carrot_layer)

    # 4. Foreground split soil lips & jagged dark cracks rupturing around the carrot base
    # Left overlapping heaved soil lip
    for x, y_top in ((9, 21), (10, 22), (11, 22), (12, 23), (13, 23), (14, 24)):
        put(img, x, y_top, col("soil", 0))
        put(img, x, y_top + 1, col("soil", 3 if x <= 12 else 2))
        put(img, x, y_top + 2, col("soil", 2))

    # Right overlapping heaved soil lip
    for x, y_top in ((17, 24), (18, 23), (19, 23), (20, 22), (21, 22), (22, 21)):
        put(img, x, y_top, col("soil", 0))
        put(img, x, y_top + 1, col("soil", 3 if x <= 18 else 1))
        put(img, x, y_top + 2, col("soil", 1))

    # Deep V-shaped central split fissure down the front mound + radial side split cracks
    split_pixels = [
        (15, 24), (16, 24), (15, 25), (16, 25), (15, 26), (16, 27), (15, 28),
        # Left radial split crack
        (8, 20), (7, 20), (6, 21), (5, 21),
        # Right radial split crack
        (23, 20), (24, 21), (25, 21), (26, 22),
    ]
    for sx, sy in split_pixels:
        put(img, sx, sy, col("soil", 0))
    # Sunlit broken earth edges catching light beside the cracks
    for hx, hy in ((17, 25), (17, 26), (6, 22), (7, 21), (24, 22)):
        put(img, hx, hy, col("soil", 3))
    put(img, 17, 25, col("soil", 4))

    # 5. Three chunky green fronds crowning the carrot, fanning in 3 distinct directions
    # Frond A: Center-upright chunky pinnate plume (x=12..19, y=1..14)
    center_frond = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_frond_lobe(center_frond, [(15, 13), (16, 13), (16, 3), (15, 3)], 4)
    draw_frond_lobe(center_frond, [(13, 8), (18, 8), (17, 10), (14, 10)], 3)
    draw_frond_lobe(center_frond, [(13, 5), (18, 5), (18, 7), (13, 7)], 4)
    draw_frond_lobe(center_frond, [(14, 2), (17, 2), (17, 4), (14, 4)], 5)
    # Lighting & pinnate notches on center frond
    for fx, fy in ((14, 2), (15, 2), (14, 3), (13, 5), (14, 5), (15, 6), (15, 8)):
        put(center_frond, fx, fy, col("foliage", 6))
    for fx, fy in ((17, 4), (18, 6), (18, 7), (17, 9), (16, 11)):
        put(center_frond, fx, fy, col("foliage", 2))
    add_outline_1px(center_frond, col("foliage", 0))

    # Frond B: Left-arching chunky frond fanning up-left / left (x=2..13, y=4..14)
    left_frond = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_frond_lobe(left_frond, [(14, 13), (12, 11), (8, 8), (4, 7), (4, 9), (9, 11), (13, 14)], 4)
    draw_frond_lobe(left_frond, [(5, 5), (9, 5), (10, 8), (5, 8)], 5)
    draw_frond_lobe(left_frond, [(3, 7), (6, 7), (6, 10), (3, 10)], 4)
    draw_frond_lobe(left_frond, [(7, 9), (11, 10), (10, 12), (6, 12)], 3)
    # Highlights along upper-left rib and lobes, deeper shade underneath
    for fx, fy in ((5, 5), (6, 5), (7, 5), (6, 6), (8, 6), (4, 7), (5, 7), (9, 8), (11, 10)):
        put(left_frond, fx, fy, col("foliage", 6))
    for fx, fy in ((4, 10), (6, 12), (7, 12), (8, 12), (9, 12), (10, 12)):
        put(left_frond, fx, fy, col("foliage", 2))
    add_outline_1px(left_frond, col("foliage", 0))

    # Frond C: Right-arching chunky frond fanning up-right / right (x=18..29, y=5..15)
    right_frond = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_frond_lobe(right_frond, [(17, 13), (19, 11), (23, 9), (27, 8), (27, 10), (22, 12), (18, 14)], 3)
    draw_frond_lobe(right_frond, [(22, 6), (26, 6), (26, 9), (21, 9)], 4)
    draw_frond_lobe(right_frond, [(25, 8), (28, 9), (28, 12), (25, 11)], 3)
    draw_frond_lobe(right_frond, [(20, 10), (24, 10), (24, 13), (20, 13)], 2)
    # Highlights on upper ridge, shaded lower-right tips
    for fx, fy in ((22, 6), (23, 6), (24, 6), (22, 7), (25, 7), (20, 10), (26, 8)):
        put(right_frond, fx, fy, col("foliage", 5))
    put(right_frond, 23, 6, col("foliage", 6))
    for fx, fy in ((28, 11), (28, 12), (23, 13), (24, 13), (21, 13)):
        put(right_frond, fx, fy, col("foliage", 1))
    add_outline_1px(right_frond, col("foliage", 0))

    composite(img, center_frond)
    composite(img, left_frond)
    composite(img, right_frond)

    # Unify petiole stems emerging smoothly out of the carrot crown collar (x=13..18, y=13..15)
    put(img, 14, 14, col("foliage", 5))
    put(img, 15, 14, col("foliage", 4))
    put(img, 16, 14, col("foliage", 3))
    put(img, 17, 14, col("foliage", 2))
    put(img, 14, 15, col("moss", 2))
    put(img, 15, 15, col("foliage", 3))
    put(img, 16, 15, col("foliage", 2))
    put(img, 17, 15, col("moss", 1))

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-bowtie-topiary-pair", (32, 48), draw_bowtie_topiary_pair()),
        ("fa-garden-cantaloupe-sling", (32, 32), draw_cantaloupe_sling()),
        ("fa-garden-carrot-shoulder-bed", (32, 32), draw_carrot_shoulder_bed()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()