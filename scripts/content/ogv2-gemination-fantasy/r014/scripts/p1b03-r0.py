import sys
import os
import math
import random
import pathlib
from PIL import Image, ImageDraw

PALETTE_RAW = {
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}

def validate_sprite(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: Invalid RGB {(r, g, b)} at ({x}, {y})")

def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)

def draw_ellipse_filled(img, cx, cy, rx, ry, col):
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            dx = (x - cx) / rx if rx > 0 else 0
            dy = (y - cy) / ry if ry > 0 else 0
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), col)

def draw_spice_cone(img, tip_x, tip_y, base_y, rx, ry, ramp, rng):
    w, h = img.size
    px = img.load()
    cone_pixels = set()

    # Fill cone body from tip down to base ellipse
    height = max(1, base_y - tip_y)
    for y in range(tip_y, int(base_y + ry + 2)):
        for x in range(max(0, int(tip_x - rx - 2)), min(w, int(tip_x + rx + 3))):
            in_shape = False
            if y <= base_y:
                t = (y - tip_y) / float(height)
                half_w = max(0.6, t * rx)
                if abs(x - tip_x) <= half_w:
                    in_shape = True
            else:
                dx = (x - tip_x) / float(rx)
                dy = (y - base_y) / float(ry)
                if dx * dx + dy * dy <= 1.0:
                    in_shape = True

            if in_shape:
                cone_pixels.add((x, y))

    for (x, y) in cone_pixels:
        # Determine local width at y for shading
        if y <= base_y:
            t = (y - tip_y) / float(height)
            half_w = max(1.0, t * rx)
        else:
            dy = min(1.0, (y - base_y) / float(ry))
            half_w = max(1.0, rx * math.sqrt(max(0.0, 1.0 - dy * dy)))

        nx = (x - tip_x) / half_w  # -1 (left) to +1 (right)
        ny = (y - tip_y) / float(height + ry)

        # Light from top-left
        if nx < -0.42:
            shade_idx = 4
        elif nx < -0.05:
            shade_idx = 4 if ny < 0.45 else 3
        elif nx < 0.35:
            shade_idx = 3
        elif nx < 0.72:
            shade_idx = 2
        else:
            shade_idx = 1

        # Top-left bright highlight near peak and left slope
        if nx < -0.25 and ny < 0.55 and (x + y) % 2 == 0:
            shade_idx = min(len(ramp) - 1, 5)
        if y <= tip_y + 2 and nx <= 0:
            shade_idx = min(len(ramp) - 1, 5)

        # Granular spice powder texture
        grain = rng.random()
        if grain < 0.16 and shade_idx < len(ramp) - 1:
            shade_idx += 1
        elif grain > 0.84 and shade_idx > 1:
            shade_idx -= 1

        # Base contact darkening
        if y >= base_y + ry - 1.2:
            shade_idx = max(1, shade_idx - 1)

        px[x, y] = ramp[shade_idx]

    # Material-specific darkest outline on exposed silhouette
    for (x, y) in cone_pixels:
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in cone_pixels:
                is_edge = True
                break
        if is_edge:
            # Top-left edges get ramp[1] or ramp[0] so silhouette pops cleanly
            px[x, y] = ramp[0]
    # Keep very tip crisp
    if (tip_x, tip_y) in cone_pixels:
        px[tip_x, tip_y] = ramp[0]
        if (tip_x, tip_y + 1) in cone_pixels:
            px[tip_x, tip_y + 1] = ramp[min(5, len(ramp) - 1)]

def make_spice_cone_tray():
    # id "fa-spice-cone-tray": 48x32 px
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    rng = random.Random(101)

    shadow_col = PAL["ink"][0]
    shadow_mid = PAL["asphalt"][0]
    brass = PAL["floorwood"]  # 6 shades: dark bronze-brown to bright hammered brass
    brass_hi = PAL["yellow"][5]

    # 1. Soft opaque contact shadow under the brass platter
    draw_ellipse_filled(img, 24, 23, 22.5, 7.5, shadow_mid)
    draw_ellipse_filled(img, 24, 23, 21.0, 6.8, shadow_col)

    # 2. Hammered brass platter (3/4 top-down oval + thick front rolled lip)
    cx, cy = 23.5, 19.5
    outer_rx, outer_ry = 21.5, 7.8
    inner_rx, inner_ry = 18.2, 5.6

    tray_pixels = set()
    # Lower front wall / foot thickness of platter (y shifted +3)
    for y in range(h):
        for x in range(w):
            # Front lip body (extruded down by 3px on front arc)
            dx_o = (x - cx) / outer_rx
            dy_top = (y - cy) / outer_ry
            dy_bot = (y - (cy + 2.8)) / outer_ry

            in_top = (dx_o * dx_o + dy_top * dy_top) <= 1.0
            in_bot = (dx_o * dx_o + dy_bot * dy_bot) <= 1.0 and y >= cy
            in_mid = abs(x - cx) <= outer_rx and cy <= y <= cy + 2.8 and (dx_o * dx_o + ((cy - cy)/outer_ry)**2 <= 1.0)

            if in_top or in_bot:
                tray_pixels.add((x, y))

    # Fill brass platter & hammered dimple texture
    for (x, y) in tray_pixels:
        dx_i = (x - cx) / inner_rx
        dy_i = (y - (cy + 0.3)) / inner_ry
        dist_i = dx_i * dx_i + dy_i * dy_i

        dx_o = (x - cx) / outer_rx
        dy_o = (y - cy) / outer_ry
        dist_o = dx_o * dx_o + dy_o * dy_o

        if dist_o > 1.0:
            # Front vertical/rolled outer wall of brass lip
            nx = (x - cx) / outer_rx
            if nx < -0.35:
                c = brass[4]
            elif nx < 0.2:
                c = brass[3]
            elif nx < 0.65:
                c = brass[2]
            else:
                c = brass[1]
            # Hammered facet speculars along front rolled rim
            if (x * 3 + y * 5) % 7 == 0 and nx < 0.4:
                c = brass[5]
            px[x, y] = c
        elif dist_i <= 1.0:
            # Recessed platter floor (shaded deeper under cones, lit at front-left/back-right)
            nx = dx_i
            ny = dy_i
            base_idx = 3 if (nx + ny) < 0.1 else 2
            if nx > 0.35 and ny < 0:
                base_idx = 4
            # Hammered brass dimples (checker/stagger pattern)
            if (x + y * 2) % 4 == 0:
                base_idx = min(5, base_idx + 1)
            elif (x * 2 - y) % 5 == 0:
                base_idx = max(1, base_idx - 1)
            px[x, y] = brass[base_idx]
        else:
            # Rolled upper rim torus
            nx = dx_o
            ny = dy_o
            if ny > 0.25:
                # Front rolled lip top highlight! Very prominent rolled lip
                if nx < -0.5:
                    idx = 4
                elif nx < 0.25:
                    idx = 5
                elif nx < 0.65:
                    idx = 4
                else:
                    idx = 3
            else:
                # Back & side rim
                if nx < -0.2:
                    idx = 5
                elif nx < 0.35:
                    idx = 4
                else:
                    idx = 3
            # Hammered brass texture along rolled lip
            if (x + y) % 3 == 0 and idx == 5 and nx < 0.15:
                c = brass_hi
            else:
                if (x * 5 + y * 3) % 6 == 0:
                    idx = max(2, idx - 1)
                c = brass[idx]
            px[x, y] = c

    # Outline platter in brass[0] and add inner recess crease
    for (x, y) in tray_pixels:
        is_outer = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in tray_pixels:
                is_outer = True
                break
        if is_outer:
            px[x, y] = brass[0]

    # Inner rim crease & rolled front lip groove
    for y in range(h):
        for x in range(w):
            if (x, y) not in tray_pixels:
                continue
            dx_i = (x - cx) / inner_rx
            dy_i = (y - (cy + 0.3)) / inner_ry
            d = dx_i * dx_i + dy_i * dy_i
            if 0.92 <= d <= 1.08 and y < cy + 1:
                px[x, y] = brass[1]
            # Crisp dark crease directly under the rolled front lip overhang
            dx_o = (x - cx) / outer_rx
            dy_o = (y - cy) / outer_ry
            d_o = dx_o * dx_o + dy_o * dy_o
            if 0.94 <= d_o <= 1.12 and y >= cy + 2:
                px[x, y] = brass[1] if dx_o < 0.2 else brass[0]

    # Subtle cast shadows of cones onto brass floor
    draw_ellipse_filled(img, 25, 17, 7.5, 2.5, brass[1])
    draw_ellipse_filled(img, 16, 20, 7.5, 2.5, brass[1])
    draw_ellipse_filled(img, 32, 20, 7.5, 2.5, brass[1])

    # 3. Three steep spice cones (painter's order: back-center amber, front-left saffron, front-right brick-red)
    # Cone 1 (Back-center): Amber spice (orange ramp)
    draw_spice_cone(
        img,
        tip_x=24, tip_y=2, base_y=16,
        rx=7.5, ry=2.6,
        ramp=PAL["orange"],
        rng=rng
    )

    # Cone 2 (Front-left): Saffron-yellow spice (yellow ramp)
    draw_spice_cone(
        img,
        tip_x=14, tip_y=4, base_y=19,
        rx=7.8, ry=2.8,
        ramp=PAL["yellow"],
        rng=rng
    )

    # Cone 3 (Front-right): Brick-red spice (red ramp)
    draw_spice_cone(
        img,
        tip_x=33, tip_y=5, base_y=19,
        rx=7.6, ry=2.8,
        ramp=PAL["red"],
        rng=rng
    )

    # Scattered fallen spice grains on the brass tray floor for extra realism
    spills = [
        (8, 20, PAL["yellow"][4]), (9, 21, PAL["yellow"][3]), (20, 22, PAL["yellow"][4]),
        (23, 21, PAL["orange"][4]), (25, 22, PAL["orange"][3]),
        (38, 20, PAL["red"][4]), (27, 22, PAL["red"][3]), (36, 21, PAL["red"][2])
    ]
    for sx, sy, scol in spills:
        put_px(img, sx, sy, scol)

    # Re-enforce the front rolled brass lip overlapping the very bottom of front spice cones
    for y in range(22, h):
        for x in range(w):
            if (x, y) not in tray_pixels:
                continue
            dx_o = (x - cx) / outer_rx
            dy_o = (y - cy) / outer_ry
            dist_o = dx_o * dx_o + dy_o * dy_o
            # Front rim curve sits around y=23..29
            is_outer = any((x + dx, y + dy) not in tray_pixels for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_outer:
                px[x, y] = brass[0]
            elif y <= 25 and dist_o <= 1.02:
                # Top highlight of rolled front lip
                if -0.55 < dx_o < 0.25:
                    px[x, y] = brass_hi if (x % 3 == 0 and -0.35 < dx_o < 0.05) else brass[5]
                elif dx_o <= -0.55:
                    px[x, y] = brass[4]
                else:
                    px[x, y] = brass[3]

    return img

def draw_salt_slab(img, x0, y0, x1, top_h, front_h, pink_ramp, chalk_ramp, rng, is_top=False):
    px = img.load()
    # 3/4 top-down rough rectangular salt block
    # Top plane: slight taper/perspective (back edge slightly narrower by 2px on each side)
    slab_pixels = set()
    top_pixels = set()
    front_pixels = set()

    for y in range(y0, y0 + top_h):
        t = (y - y0) / max(1.0, float(top_h - 1))
        inset = int(round((1.0 - t) * 2.0))
        # Subtle chipped crystalline edge wobble
        wob_l = 1 if (y == y0 and rng.random() < 0.5) else 0
        wob_r = 1 if (y == y0 and rng.random() < 0.5) else 0
        for x in range(x0 + inset + wob_l, x1 - inset - wob_r + 1):
            slab_pixels.add((x, y))
            top_pixels.add((x, y))

    fy0 = y0 + top_h
    fy1 = fy0 + front_h - 1
    for y in range(fy0, fy1 + 1):
        for x in range(x0, x1 + 1):
            # Slight bottom corner chip
            if y == fy1 and (x == x0 or x == x1):
                continue
            slab_pixels.add((x, y))
            front_pixels.add((x, y))

    # Shade top plane (rough crystalline pink rock salt)
    for (x, y) in top_pixels:
        nx = (x - x0) / max(1.0, float(x1 - x0))
        ny = (y - y0) / max(1.0, float(top_h))
        if is_top:
            idx = 4 if (nx * 0.6 + ny * 0.4) < 0.62 else 3
            # Rough crystal facets & pits on top slab
            r = rng.random()
            if r < 0.22 and nx < 0.7:
                idx = 5
            elif r > 0.82:
                idx = 2
            # Diagonal crystal vein on top face
            if abs((x - x0) - (y - y0) * 2 - 5) <= 1 and rng.random() < 0.7:
                idx = 5
            elif abs((x - x0) + (y - y0) * 2 - 19) <= 0:
                idx = 3
            px[x, y] = pink_ramp[idx]
        else:
            # Exposed lip of lower slabs
            idx = 3 if nx < 0.6 else 2
            px[x, y] = pink_ramp[idx]

    # Shade front face with pink salt + horizontal chalk-white sedimentary strata!
    chalk_band_y = fy0 + max(1, front_h // 2)
    for (x, y) in front_pixels:
        nx = (x - x0) / max(1.0, float(x1 - x0))
        # Right side of slab curves/steps into shadow
        in_right_shadow = nx > 0.76
        in_left_light = nx < 0.24

        # Wavy chalk-white layer along the front face
        wave = 0 if ((x // 4) % 2 == 0) else -1
        is_chalk = (y == chalk_band_y + wave) or (front_h >= 5 and y == chalk_band_y + wave + 1 and (x % 3 != 0))

        if is_chalk:
            if in_right_shadow:
                col = chalk_ramp[3]
            elif in_left_light:
                col = chalk_ramp[6]
            else:
                col = chalk_ramp[5] if (x % 2 == 0) else chalk_ramp[4]
            px[x, y] = col
        else:
            if y == fy0:
                # Top-front bevel catchlight
                col = pink_ramp[5] if nx < 0.55 else (pink_ramp[4] if not in_right_shadow else pink_ramp[3])
            else:
                if in_right_shadow:
                    col = pink_ramp[1] if y == fy1 else pink_ramp[2]
                elif in_left_light:
                    col = pink_ramp[4] if rng.random() < 0.4 else pink_ramp[3]
                else:
                    col = pink_ramp[3] if rng.random() < 0.6 else pink_ramp[2]
            px[x, y] = col

    # Outline slab with darkest pink ramp shade (pink[0])
    for (x, y) in slab_pixels:
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in slab_pixels:
                is_edge = True
                break
        if is_edge:
            px[x, y] = pink_ramp[0]

    # Front-top edge bevel line (separating top plane from front plane)
    for x in range(x0 + 1, x1):
        if (x, fy0) in front_pixels:
            nx = (x - x0) / float(x1 - x0)
            if nx < 0.65:
                px[x, fy0] = pink_ramp[5] if (x % 4 != 3) else chalk_ramp[5]
            else:
                px[x, fy0] = pink_ramp[3]

def make_salt_slab_bundle():
    # id "fa-salt-slab-bundle": 32x32 px
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    rng = random.Random(202)

    pink = PAL["pink"]
    chalk = PAL["white"]
    indigo = PAL["navy"]
    shadow_dark = PAL["ink"][0]
    shadow_mid = PAL["asphalt"][0]

    # 1. Ground contact shadow under squat bundle
    for y in range(26, 31):
        inset = (y - 26) if y >= 28 else (28 - y)
        for x in range(2 + inset, 30 - inset):
            px[x, y] = shadow_mid if (y == 30 or x <= 3 + inset or x >= 28 - inset) else shadow_dark

    # 2. Four broad pink salt slabs stacked bottom-to-top in squat 3/4 view
    # Each slab slightly offset by 1px for natural stacked quarry slab look
    # Slab 1 (Bottom): y_front = 24..28 (5px)
    draw_salt_slab(img, x0=3, y0=21, x1=28, top_h=3, front_h=6, pink_ramp=pink, chalk_ramp=chalk, rng=rng, is_top=False)

    # Cast shadow line above bottom slab
    for x in range(4, 28):
        put_px(img, x, 24, pink[0])

    # Slab 2 (Second from bottom): front face y = 20..24
    draw_salt_slab(img, x0=2, y0=17, x1=27, top_h=3, front_h=5, pink_ramp=pink, chalk_ramp=chalk, rng=rng, is_top=False)
    for x in range(3, 27):
        put_px(img, x, 21, pink[0])

    # Slab 3 (Third from bottom): front face y = 16..20
    draw_salt_slab(img, x0=3, y0=12, x1=28, top_h=4, front_h=5, pink_ramp=pink, chalk_ramp=chalk, rng=rng, is_top=False)
    for x in range(4, 28):
        put_px(img, x, 17, pink[0])

    # Slab 4 (Top slab - rough broad top face clearly visible ~35% of bundle height: y=3..11, front=12..16)
    draw_salt_slab(img, x0=3, y0=3, x1=28, top_h=9, front_h=5, pink_ramp=pink, chalk_ramp=chalk, rng=rng, is_top=True)

    # Extra crisp chalk-white mineral veins & rough salt crystals on front faces of all 4 slabs
    front_chalk_rows = [
        (14, 4, 27),  # Slab 4 chalk band
        (18, 4, 27),  # Slab 3 chalk band
        (22, 3, 26),  # Slab 2 chalk band
        (26, 4, 27),  # Slab 1 chalk band
    ]
    for ry, lx, rx_end in front_chalk_rows:
        for x in range(lx, rx_end + 1):
            y_off = 0 if ((x // 5) % 2 == 0) else 1
            yy = ry + y_off
            nx = (x - lx) / float(rx_end - lx)
            if nx > 0.78:
                c = chalk[3]
            elif nx < 0.25:
                c = chalk[6]
            else:
                c = chalk[5] if (x % 3 != 0) else chalk[4]
            put_px(img, x, yy, c)

    # Extra rough crystalline bumps/highlights on the top slab surface (y=4..10)
    top_crystals = [
        (7, 5, pink[5]), (8, 5, chalk[5]), (8, 6, pink[5]),
        (19, 5, pink[5]), (20, 6, pink[4]), (23, 8, pink[2]),
        (11, 9, pink[5]), (12, 9, chalk[5]), (22, 9, pink[4]), (24, 10, pink[2])
    ]
    for cx_p, cy_p, ccol in top_crystals:
        put_px(img, cx_p, cy_p, ccol)

    # 3. Crossed indigo straps on the rough top slab, wrapping down the front & back!
    # Diagonal X across top plane from (9, 3)->(22, 11) and (22, 3)->(9, 11)
    # Then vertical straps down the front face at x=9..11 and x=20..22 from y=12..28!
    strap_top_pixels = set()
    # Top plane X-straps (width ~3px with indigo[0] border and indigo[2..4] woven center)
    for y in range(3, 12):
        t = (y - 3) / 8.0
        cx1 = 9.5 + t * 11.5   # top-left to front-right
        cx2 = 21.5 - t * 11.5  # top-right to front-left
        for x in range(4, 28):
            d1 = abs(x - cx1)
            d2 = abs(x - cx2)
            if d1 <= 1.65 or d2 <= 1.65:
                strap_top_pixels.add((x, y, d1, d2))

    for (x, y, d1, d2) in strap_top_pixels:
        d_min = min(d1, d2)
        # Overlap knot/crossing in center (15..16, 6..8)
        in_cross = (d1 <= 1.65 and d2 <= 1.65)
        if d_min > 1.05 and not in_cross:
            px[x, y] = indigo[0]
        else:
            # Top-left lit woven indigo fabric
            if in_cross:
                # Over-under strap crossing detail
                if abs(d1) < 0.85:
                    px[x, y] = indigo[4] if (x + y) % 2 == 0 else indigo[3]
                else:
                    px[x, y] = indigo[1]
            else:
                nx = (x - 4) / 24.0
                if nx < 0.45:
                    px[x, y] = indigo[4] if (x + y) % 2 == 0 else indigo[3]
                elif nx < 0.75:
                    px[x, y] = indigo[3] if (x + y) % 2 == 0 else indigo[2]
                else:
                    px[x, y] = indigo[2]

    # Wrap straps over the top-back edge (y=3)
    for sx in (8, 9, 10, 11, 20, 21, 22, 23):
        if sx in (8, 11, 20, 23):
            put_px(img, sx, 3, indigo[0])
        else:
            put_px(img, sx, 3, indigo[3])

    # Vertical straps cinching down the front face across all 4 slabs (left strap x=8..11, right strap x=20..23)
    for strap_x in (8, 20):
        is_right_strap = (strap_x == 20)
        for y in range(11, 29):
            # Slight indent at slab seams (y=16, 20, 24) to show tension over uneven slabs
            seam = y in (16, 20, 24)
            put_px(img, strap_x, y, indigo[0])
            put_px(img, strap_x + 3, y, indigo[0])
            if y == 28:
                put_px(img, strap_x + 1, y, indigo[0])
                put_px(img, strap_x + 2, y, indigo[0])
            elif y == 11 or y == 12:
                # Top-front bend highlight where strap turns corner
                c1 = indigo[4] if not is_right_strap else indigo[3]
                c2 = indigo[3] if not is_right_strap else indigo[2]
                put_px(img, strap_x + 1, y, c1)
                put_px(img, strap_x + 2, y, c2)
            elif seam:
                put_px(img, strap_x + 1, y, indigo[1])
                put_px(img, strap_x + 2, y, indigo[0] if is_right_strap else indigo[1])
            else:
                c1 = indigo[3] if not is_right_strap else indigo[2]
                c2 = indigo[2] if not is_right_strap else indigo[1]
                if y % 2 == 0 and not is_right_strap:
                    c1 = indigo[4]
                put_px(img, strap_x + 1, y, c1)
                put_px(img, strap_x + 2, y, c2)

    return img

def make_oasis_reed_mat():
    # id "fa-oasis-reed-mat": 48x16 px
    # Pale reed sleeping mat half unrolled on the sand, thick cylindrical end,
    # dark teal zigzag woven across the exposed front edge.
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    rng = random.Random(303)

    reed = PAL["cream"]     # 7 shades: #5e4f5c (dark outline) -> #faf3dc (pale reed highlight)
    straw = PAL["straw"]    # warm reed weave accents
    teal = PAL["teal"]      # 6 shades: #0c2a34 (dark teal) -> #a4dcc0
    shadow_dark = PAL["ink"][0]
    shadow_warm = PAL["soil"][0]

    # Layout in 48x16 (3/4 top-down):
    # Left side (x=2..14): Thick cylindrical rolled-up end of the reed mat, tilted slightly in 3/4 view
    #   Top/back of roll around y=1..2, bottom/front spiral spiral cross-section around y=6..13
    # Right side (x=13..45): Half-unrolled flat sleeping mat lying on ground
    #   Top plane (woven pale reed stems): y=4..10 (7px tall top surface)
    #   Exposed front edge / woven binding thickness: y=11..13 (with dark teal zigzag across y=8..12 along front border!)
    #   Soft contact shadow: y=14 (and x=46, y=6..14)

    # 1. Contact shadow under roll and unrolled mat
    for x in range(3, 46):
        put_px(img, x, 14, shadow_dark if 5 <= x <= 44 else shadow_warm)
    for x in range(4, 15):
        put_px(img, x, 15, shadow_warm)
    for y in range(6, 14):
        put_px(img, 46, y, shadow_warm)

    # 2. Unrolled flat mat portion (x=12..45, y=3..13)
    # Slight 3/4 perspective skew: back edge x=14..44 at y=3, front edge x=12..45 at y=13
    mat_pixels = set()
    for y in range(3, 14):
        t = (y - 3) / 10.0
        lx = int(round(14 - t * 2))
        rx = int(round(43 + t * 2))
        for x in range(lx, rx + 1):
            mat_pixels.add((x, y))

    for (x, y) in mat_pixels:
        if y == 3:
            px[x, y] = reed[0]
        elif y == 13:
            # Bottom outline of exposed front edge
            px[x, y] = reed[0]
        elif x == int(round(43 + ((y - 3) / 10.0) * 2)):
            # Right raw reed fringe / outline
            px[x, y] = reed[0] if (y % 2 == 0) else straw[1]
        else:
            # Pale reed woven texture: horizontal reed stalks + vertical warp threads every 4px
            is_warp = (x % 4 == 1)
            if y <= 7:
                # Upper top plane of pale reed mat (lit from top-left)
                if is_warp:
                    col = straw[3] if (y % 2 == 0) else reed[3]
                else:
                    if y == 4:
                        col = reed[6] if (x % 3 != 0) else reed[5]
                    elif y == 5:
                        col = reed[5] if (x % 2 == 0) else reed[6]
                    elif y == 6:
                        col = reed[5] if (x % 3 != 0) else reed[4]
                    else:
                        col = reed[4] if (x % 2 == 0) else reed[5]
                # Subtle cast shadow right next to the tall cylinder roll (x <= 16)
                if x <= 15:
                    col = reed[2]
                elif x == 16:
                    col = reed[3]
                px[x, y] = col
            elif y <= 11:
                # Front border strip of the exposed mat surface (y=8..11): pale reed background for dark teal zigzag!
                base_c = reed[4] if y <= 9 else reed[3]
                if x <= 15:
                    base_c = reed[2]
                px[x, y] = base_c
            else:
                # y == 12: Thick front edge thickness of reed mat (vertical front face)
                col = reed[2] if (x % 2 == 0) else straw[2]
                if x > 38:
                    col = reed[1]
                px[x, y] = col

    # Dark teal zigzag woven across the exposed front edge (x=15..44, spanning y=8..12)
    # Period of 6 pixels: V-peaks going 8 -> 9 -> 10 -> 11 -> 10 -> 9 -> 8, 2px thick bold woven chevron!
    for x in range(15, 45):
        phase = (x - 15) % 6
        if phase <= 3:
            zy = 8 + phase      # 8, 9, 10, 11
        else:
            zy = 8 + (6 - phase) # 10, 9

        # Draw crisp 2px-tall woven dark teal zigzag band so it reads unmistakably at 1x
        # Upper pixel of zigzag
        c_top = teal[2] if x < 34 else teal[1]
        if phase == 0:
            c_top = teal[3]  # subtle woven highlight on top peak
        # Lower pixel of zigzag (darker teal / front edge wrap)
        c_bot = teal[0] if (zy + 1 >= 11 or x >= 36) else teal[1]

        if (x, zy) in mat_pixels and zy < 13:
            px[x, zy] = c_top
        if (x, zy + 1) in mat_pixels and (zy + 1) < 13:
            px[x, zy + 1] = c_bot

        # Small teal binding stitches on front edge lip (y=12) at bottom zigzag vertices
        if phase == 3 and (x, 12) in mat_pixels:
            px[x, 12] = teal[0]

    # Crisp pale reed fringe tips along right edge (x=44..45)
    for y in range(4, 13):
        rx = int(round(43 + ((y - 3) / 10.0) * 2))
        put_px(img, rx, y, reed[0])
        if y % 2 == 1 and rx + 1 < w:
            put_px(img, rx + 1, y, straw[1])

    # 3. Thick cylindrical rolled end on the left (x=2..15, y=1..14)
    # In 3/4 top-down view:
    # - Back/top end cap around (cx=9.5, cy=3.5), curving forward-left to front spiral cross-section at (cx=7.5, cy=9.5)
    # Let's build the cylinder connecting back circle (cx=10, cy=4.5, rx=4.2, ry=3.5) to front circle (cx=7.5, cy=9.5, rx=5.0, ry=4.5)
    cyl_pixels = set()
    steps = 24
    for i in range(steps + 1):
        t = i / float(steps)
        ccx = 10.0 * (1.0 - t) + 7.5 * t
        ccy = 4.5 * (1.0 - t) + 9.5 * t
        crx = 4.5 * (1.0 - t) + 5.2 * t
        cry = 3.5 * (1.0 - t) + 4.5 * t
        for y in range(h):
            for x in range(w):
                dx = (x - ccx) / crx
                dy = (y - ccy) / cry
                if dx * dx + dy * dy <= 1.0:
                    cyl_pixels.add((x, y))

    # Separate front spiral cross-section face from the curved barrel top/side
    f_cx, f_cy, f_rx, f_ry = 7.5, 9.5, 5.2, 4.5
    front_cap = set()
    for (x, y) in cyl_pixels:
        dx = (x - f_cx) / f_rx
        dy = (y - f_cy) / f_ry
        if dx * dx + dy * dy <= 1.0:
            front_cap.add((x, y))

    # Shade cylinder barrel (top-left bright pale reed, curving down-right into shadow)
    for (x, y) in cyl_pixels:
        if (x, y) in front_cap:
            continue
        # Position across cylinder barrel width
        # Axis goes from (10, 4.5) to (7.5, 9.5); perpendicular normal points top-left (-0.89, -0.45)
        ax_dx = x - 8.8
        ax_dy = y - 7.0
        # Dot with top-left light vector (-0.75, -0.66)
        light = (-0.75 * ax_dx - 0.66 * ax_dy)
        if light > 2.2:
            c = reed[5]
        elif light > 0.6:
            c = reed[6] if ((x + y) % 2 == 0) else reed[5]
        elif light > -1.2:
            c = reed[4] if (y % 2 == 0) else straw[4]
        elif light > -2.8:
            c = reed[3]
        else:
            c = reed[2]

        # Reed stem lines running along the roll + subtle teal stripe peeking on cylinder edge
        if (x - y) % 3 == 0 and c in (reed[4], reed[5]):
            c = straw[4] if c == reed[4] else reed[6]
        px[x, y] = c

    # Shade front circular end-cap of the rolled mat with a clear spiral coil!
    for (x, y) in front_cap:
        dx = (x - f_cx)
        dy = (y - f_cy)
        r = math.hypot(dx / f_rx, dy / f_ry)
        angle = math.atan2(dy, dx)  # -pi..pi
        # Archimedean spiral test: r_spiral = (angle + pi)/(2*pi) + k * 0.42
        spiral_val = (r * 2.4 - (angle + math.pi) / (2.0 * math.pi)) % 1.0

        if r < 0.24:
            # Dark hollow center core of rolled reed mat
            col = reed[0] if r < 0.16 else reed[1]
        elif spiral_val < 0.34:
            # Dark spiral gap between rolled layers
            col = reed[1] if dx < 1.5 else reed[0]
        else:
            # Pale coiled reed layer thickness (lit on top-left, shaded bottom-right)
            if dx + dy < -1.0:
                col = reed[5]
            elif dx + dy < 1.5:
                col = reed[4]
            else:
                col = reed[3]
            # Touch of dark teal edge binding visible in the spiral rim!
            if 0.68 <= r <= 0.88 and dy > 0 and int(abs(dx)) % 2 == 0:
                col = teal[1]
        px[x, y] = col

    # Crisp dark outline around the cylindrical roll silhouette + front cap separation
    for (x, y) in cyl_pixels:
        is_sil = False
        for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ndx, y + ndy) not in cyl_pixels:
                is_sil = True
                break
        if is_sil:
            px[x, y] = reed[0]

    # Subtle crease separating front spiral cap from cylinder top barrel
    for (x, y) in front_cap:
        for ndx, ndy in ((0, -1), (1, 0)):
            nb = (x + ndx, y + ndy)
            if nb in cyl_pixels and nb not in front_cap:
                # Rim highlight on top-left of front cap, dark crease on right
                if x <= 9:
                    px[x, y] = reed[5]
                else:
                    px[x, y] = reed[1]

    # Tuck shadow where unrolled flat mat emerges from under the right side of the roll (x=12..14, y=7..13)
    for y in range(6, 13):
        for x in range(12, 16):
            if (x, y) not in cyl_pixels and (x, y) in mat_pixels:
                if (x - 1, y) in cyl_pixels:
                    px[x, y] = reed[1]

    return img

def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-spice-cone-tray": (make_spice_cone_tray(), (48, 32)),
        "fa-salt-slab-bundle": (make_salt_slab_bundle(), (32, 32)),
        "fa-oasis-reed-mat": (make_oasis_reed_mat(), (48, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: Image mode is {img.mode}, expected RGBA")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Image size is {img.size}, expected {expected_size}")
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")

if __name__ == "__main__":
    main()