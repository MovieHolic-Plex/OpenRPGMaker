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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_ellipse_mask(w, h, cx, cy, rx, ry):
    mask = set()
    if rx <= 0 or ry <= 0:
        return mask
    for y in range(max(0, int(math.floor(cy - ry - 1))), min(h, int(math.ceil(cy + ry + 2)))):
        for x in range(max(0, int(math.floor(cx - rx - 1))), min(w, int(math.ceil(cx + rx + 2)))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                mask.add((x, y))
    return mask


def draw_ellipse_filled(img, cx, cy, rx, ry, color):
    w, h = img.size
    for x, y in fill_ellipse_mask(w, h, cx, cy, rx, ry):
        img.putpixel((x, y), color)


def apply_interior_outline(layer_dict, w, h, outline_color):
    coords = set(layer_dict.keys())
    for x, y in list(coords):
        is_border = (
            x == 0
            or x == w - 1
            or y == 0
            or y == h - 1
            or (x - 1, y) not in coords
            or (x + 1, y) not in coords
            or (x, y - 1) not in coords
            or (x, y + 1) not in coords
        )
        if is_border:
            layer_dict[(x, y)] = outline_color


def composite_layer(img, layer_dict):
    w, h = img.size
    for (x, y), col in layer_dict.items():
        if 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), col)


def normalize3(vx, vy, vz):
    m = math.sqrt(vx * vx + vy * vy + vz * vz)
    if m < 1e-9:
        return (0.0, 0.0, 1.0)
    return (vx / m, vy / m, vz / m)


# ---------------------------------------------------------------------------
# SPRITE 1: fa-desert-rosewater-sprinkler (32x32)
# ---------------------------------------------------------------------------
def sprinkler_profile(z):
    # Returns (radius, section_name)
    if z < 0.55:
        return (6.8, "foot")
    if z < 3.3:
        t = (z - 0.55) / 2.75
        r = 3.0 + 3.8 * math.pow(1.0 - t, 1.65)
        return (r, "foot")
    if z < 4.0:
        t = (z - 3.3) / 0.7
        r = 3.0 + 0.65 * math.sin(math.pi * t)
        return (r, "waist_ring")
    if z < 8.9:
        t = (z - 4.0) / 4.9
        r = 3.0 + 6.6 * math.pow(math.sin(0.5 * math.pi * t), 0.78)
        return (r, "belly")
    if z < 14.7:
        t = (z - 8.9) / 5.8
        s = t * t * (3.0 - 2.0 * t)
        r = 2.6 + 7.0 * math.pow(1.0 - s, 1.1)
        return (r, "belly")
    if z < 15.7:
        t = (z - 14.7) / 1.0
        r = 2.6 + 1.15 * math.sin(math.pi * t)
        return (r, "collar")
    if z < 22.3:
        if 18.5 <= z <= 19.6:
            t = (z - 18.5) / 1.1
            r = 2.4 + 1.05 * math.sin(math.pi * t)
            return (r, "neck_ring")
        return (2.4, "neck")
    if z < 24.7:
        t = (z - 22.3) / 2.4
        r = 2.4 + 5.1 * math.pow(math.sin(0.5 * math.pi * t), 0.85)
        return (r, "head_cup")
    return (7.5, "head_rim")


def draw_rosewater_sprinkler():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    copper = PAL["orange"]
    cream = PAL["cream"]
    gold = PAL["yellow"]
    shadow = PAL["pavement"]

    # Contact shadow shifted down-right (top-left light)
    draw_ellipse_filled(img, 16.2, 28.5, 8.2, 2.4, shadow[1])
    draw_ellipse_filled(img, 15.9, 28.3, 6.4, 1.7, shadow[0])

    # 3/4 camera pitch (~28.5 deg down from vertical so top planes read clearly)
    pitch = math.radians(28.5)
    sin_p = math.sin(pitch)
    cos_p = math.cos(pitch)
    cx_base = 15.5
    y_origin = 26.6

    # Z-buffer: (x, y) -> (depth, z, phi, nx, ny, nz, section)
    zbuf = {}

    dz = 0.04
    num_steps = int(25.35 / dz) + 1
    for i in range(num_steps):
        z = i * dz
        r, sec = sprinkler_profile(z)
        r_prev, _ = sprinkler_profile(max(0.0, z - dz))
        r_next, _ = sprinkler_profile(min(25.35, z + dz))
        dr_dz = (r_next - r_prev) / (2.0 * dz)

        cy = y_origin - z * cos_p
        x_min = max(0, int(math.floor(cx_base - r)))
        x_max = min(w - 1, int(math.ceil(cx_base + r)))
        for ix in range(x_min, x_max + 1):
            dx = ix - cx_base
            if abs(dx) > r:
                continue
            cos_phi = dx / r if r > 1e-6 else 0.0
            sin_mag = math.sqrt(max(0.0, 1.0 - cos_phi * cos_phi))
            for sin_phi in (-sin_mag, sin_mag):
                sy = cy + r * sin_phi * sin_p
                iy = int(round(sy))
                if 0 <= iy < h:
                    depth = z * sin_p + r * sin_phi * cos_p
                    nx, ny, nz = normalize3(cos_phi, sin_phi, -dr_dz)
                    phi = math.atan2(sin_phi, cos_phi)
                    prev = zbuf.get((ix, iy))
                    if prev is None or depth > prev[0]:
                        zbuf[(ix, iy)] = (depth, z, phi, nx, ny, nz, sec)

    # Broad pierced top dome/plate closing z = 25.35
    max_plate_r = 7.45
    for ri in range(int(max_plate_r / 0.04) + 1):
        rr = ri * 0.04
        z_plate = 25.35 + 0.65 * (1.0 - (rr / max_plate_r) ** 2)
        cy = y_origin - z_plate * cos_p
        sec = "head_rim" if rr > 6.35 else "head_top"
        x_min = max(0, int(math.floor(cx_base - rr)))
        x_max = min(w - 1, int(math.ceil(cx_base + rr)))
        for ix in range(x_min, x_max + 1):
            dx = ix - cx_base
            if abs(dx) > rr + 1e-6:
                continue
            cos_phi = dx / rr if rr > 1e-6 else 0.0
            sin_mag = math.sqrt(max(0.0, 1.0 - cos_phi * cos_phi))
            for sin_phi in (-sin_mag, sin_mag):
                sy = cy + rr * sin_phi * sin_p
                iy = int(round(sy))
                if 0 <= iy < h:
                    depth = z_plate * sin_p + rr * sin_phi * cos_p + 0.15
                    slope = 0.28 * (rr / max_plate_r)
                    nx, ny, nz = normalize3(slope * cos_phi, slope * sin_phi, 1.0)
                    phi = math.atan2(sin_phi, cos_phi)
                    prev = zbuf.get((ix, iy))
                    if prev is None or depth > prev[0]:
                        zbuf[(ix, iy)] = (depth, z_plate, phi, nx, ny, nz, sec)

    # Fill any isolated 4-connected interior pinhole
    for iy in range(1, h - 1):
        for ix in range(1, w - 1):
            if (ix, iy) not in zbuf:
                nbrs = [
                    zbuf.get((ix - 1, iy)),
                    zbuf.get((ix + 1, iy)),
                    zbuf.get((ix, iy - 1)),
                    zbuf.get((ix, iy + 1)),
                ]
                if all(n is not None for n in nbrs):
                    zbuf[(ix, iy)] = nbrs[0]

    # Top-left directional light
    lx, ly, lz = normalize3(-0.62, 0.35, 0.70)
    layer = {}

    for (ix, iy), (_, z, phi, nx, ny, nz, sec) in zbuf.items():
        ndotl = nx * lx + ny * ly + nz * lz

        if sec == "head_top":
            # Recessed perforated plate tilted toward viewer
            if ndotl > 0.72 and ix < 15:
                col = copper[4]
            elif ndotl > 0.56:
                col = copper[3]
            else:
                col = copper[2]
        elif sec == "head_rim":
            if ix < 15 and iy <= 4:
                col = copper[5]
            elif ndotl > 0.45:
                col = copper[4]
            elif ndotl > 0.1:
                col = copper[3]
            else:
                col = copper[2]
        else:
            if ndotl > 0.80:
                col = copper[5]
            elif ndotl > 0.50:
                col = copper[4]
            elif ndotl > 0.15:
                col = copper[3]
            elif ndotl > -0.22:
                col = copper[2]
            else:
                # Subtle rim bounce on extreme right edge
                col = copper[2] if nx > 0.88 else copper[1]

            # Cast shadow directly under overhanging sprinkler head onto upper neck
            if sec == "neck" and z > 20.6:
                col = copper[1]

            # Crisp accent on decorative turned rings
            if sec in ("collar", "neck_ring", "waist_ring"):
                if ndotl > 0.35:
                    col = copper[5] if ndotl > 0.68 else copper[4]
                elif ndotl < -0.1:
                    col = copper[1]

            # Engraved Middle-Eastern band around the onion belly equator
            if sec == "belly" and 8.2 <= z <= 9.7:
                if 8.65 <= z <= 9.25:
                    motif = int(round((phi + math.pi) / (math.pi / 6.0))) % 2
                    if motif == 0 and ndotl > -0.05:
                        col = gold[4] if ndotl > 0.35 else copper[4]
                    else:
                        col = copper[2] if ndotl > 0.1 else copper[1]
                else:
                    col = copper[1] if ndotl < 0.25 else copper[2]

            # Bright specular gleam on upper-left onion shoulder
            if sec == "belly" and 10.6 <= z <= 13.4 and ndotl > 0.85:
                col = cream[6] if ndotl > 0.91 else copper[5]

        layer[(ix, iy)] = col

    # Internal bezel crease around the pierced top plate
    for (ix, iy), entry in list(zbuf.items()):
        if entry[6] == "head_top":
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nb = zbuf.get((ix + dx, iy + dy))
                if nb is not None and nb[6] != "head_top":
                    if dy < 0 or dx < 0:
                        layer[(ix, iy)] = copper[1]
                    break

    # Apply 1px dark copper silhouette outline
    apply_interior_outline(layer, w, h, copper[0])

    # Crisp pierced holes across the broad head top plane (non-touching honeycomb)
    holes = [
        (13, 3), (18, 3),
        (11, 4), (15, 4), (20, 4),
        (13, 5), (18, 5),
    ]
    for hx, hy in holes:
        if (hx, hy) in zbuf and zbuf[(hx, hy)][6] == "head_top":
            layer[(hx, hy)] = copper[0]
            if (hx + 1, hy) in zbuf and zbuf[(hx + 1, hy)][6] == "head_top":
                if (hx + 1, hy) not in holes:
                    layer[(hx + 1, hy)] = copper[5]

    composite_layer(img, layer)
    return img


# ---------------------------------------------------------------------------
# SPRITE 2: fa-desert-sun-cooker (32x32)
# ---------------------------------------------------------------------------
def add_thick_segment(mask, x0, y0, x1, y1, radius, w, h):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 4) + 1
    r2 = radius * radius
    for i in range(steps + 1):
        t = i / steps
        px = x0 + (x1 - x0) * t
        py = y0 + (y1 - y0) * t
        for iy in range(max(0, int(math.floor(py - radius - 1))), min(h, int(math.ceil(py + radius + 2)))):
            for ix in range(max(0, int(math.floor(px - radius - 1))), min(w, int(math.ceil(px + radius + 2)))):
                if (ix - px) ** 2 + (iy - py) ** 2 <= r2:
                    mask.add((ix, iy))


def draw_sun_cooker():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    brass = PAL["yellow"]
    cream = PAL["cream"]
    red = PAL["red"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    shadow = PAL["pavement"]

    # Ground contact shadow
    draw_ellipse_filled(img, 16.0, 28.2, 11.2, 2.4, shadow[1])
    draw_ellipse_filled(img, 15.8, 28.0, 8.8, 1.6, shadow[0])

    # 1. Squat red stand (base ring, three squat block feet, center post, side cradle arms)
    stand_mask = set()
    outer_ring = fill_ellipse_mask(w, h, 15.5, 26.2, 10.4, 2.8)
    inner_cut = fill_ellipse_mask(w, h, 15.5, 25.5, 6.6, 1.3)
    stand_mask |= (outer_ring - inner_cut)

    # Squat feet pads & center support strut
    for y in range(26, 30):
        for x in range(5, 10):
            stand_mask.add((x, y))
        for x in range(22, 27):
            stand_mask.add((x, y))
    for y in range(21, 30):
        for x in range(14, 18):
            stand_mask.add((x, y))

    # Side cradle arms up to pivots
    add_thick_segment(stand_mask, 6.8, 26.5, 3.2, 13.5, 1.45, w, h)
    add_thick_segment(stand_mask, 24.2, 26.5, 27.8, 13.5, 1.45, w, h)

    stand_layer = {}
    for x, y in stand_mask:
        # Shade squat red stand from top-left to bottom-right
        if y <= 24 and 11 <= x <= 20:
            # Cast shadow directly under dish belly
            col = red[1]
        elif x < 11 and y < 27:
            col = red[4] if (x <= 7 or y <= 17) else red[3]
        elif x < 18:
            col = red[3] if y <= 27 else red[2]
        else:
            col = red[2] if y <= 27 else red[1]
        stand_layer[(x, y)] = col

    apply_interior_outline(stand_layer, w, h, red[0])
    # Specular glints on sunlit red arm & front-left foot
    for gx, gy in ((6, 27), (7, 27), (5, 21), (4, 17)):
        if (gx, gy) in stand_layer and stand_layer[(gx, gy)] != red[0]:
            stand_layer[(gx, gy)] = red[5]
    composite_layer(img, stand_layer)

    # 2. Polished brass dish tilted skyward (concave face + curved lower front exterior)
    top_cx, top_cy, top_rx, top_ry = 15.5, 11.4, 12.0, 9.0
    top_face = fill_ellipse_mask(w, h, top_cx, top_cy, top_rx, top_ry)
    lower_shell = fill_ellipse_mask(w, h, 15.5, 13.7, 11.2, 9.5)
    # Keep lower shell only below mid-dish so side rims meet smoothly
    dish_mask = set(top_face)
    for x, y in lower_shell:
        if y >= 12:
            dish_mask.add((x, y))

    dish_layer = {}
    foc_cx, foc_cy = 15.5, 12.2

    for x, y in dish_mask:
        if (x, y) in top_face:
            dx = (x - top_cx) / top_rx
            dy = (y - top_cy) / top_ry
            r_norm = math.sqrt(dx * dx + dy * dy)

            if r_norm >= 0.85:
                # Rolled brass outer rim
                rim_light = -0.65 * dx - 0.75 * dy
                if rim_light > 0.45:
                    col = cream[6] if rim_light > 0.78 else brass[5]
                elif rim_light > -0.15:
                    col = brass[4]
                else:
                    col = brass[3] if rim_light > -0.55 else brass[2]
            else:
                # Concave parabolic reflector interior with bright solar center
                df = math.sqrt(((x - foc_cx) / 10.2) ** 2 + ((y - foc_cy) / 7.6) ** 2)
                # Concave bowl inner wall catches sunlight on bottom-right & focuses to center
                concave_val = 0.35 * dx + 0.40 * dy
                diag_sheen = abs((x - 15.5) + 0.95 * (y - 11.4))

                if df < 0.43:
                    col = cream[6]
                elif df < 0.60:
                    col = cream[6] if diag_sheen < 1.5 else brass[5]
                else:
                    if r_norm >= 0.77 and (dx + dy) < -0.35:
                        # Subtle inner lip shadow under top-left rim
                        col = brass[2]
                    elif diag_sheen < 1.65:
                        col = brass[5]
                    elif concave_val > 0.12:
                        col = brass[4]
                    elif concave_val > -0.16:
                        col = brass[3]
                    else:
                        col = brass[2]

                    # 8 radial parabolic reflector petal seams
                    ang = (math.atan2(y - foc_cy, x - foc_cx) + 2.0 * math.pi) % (math.pi / 4.0)
                    dist_seam = min(ang, (math.pi / 4.0) - ang) * (df * 8.5)
                    if dist_seam < 0.42 and df > 0.56:
                        col = brass[2] if col in (brass[3], brass[4]) else brass[3]
        else:
            # Curved 3D exterior underside of the tilted brass dish
            dx = (x - 15.5) / 11.2
            if dx < -0.35:
                col = brass[3]
            elif dx < 0.25:
                col = brass[2]
            else:
                col = brass[1]

        dish_layer[(x, y)] = col

    # Crisp front rim edge separating concave top face from curved underside
    for x, y in list(top_face):
        if y >= 14 and (x, y + 1) in dish_mask and (x, y + 1) not in top_face:
            dish_layer[(x, y)] = brass[1] if x > 18 else brass[2]
            if (x, y - 1) in top_face and x < 17:
                dish_layer[(x, y - 1)] = brass[4]

    apply_interior_outline(dish_layer, w, h, brass[0])
    composite_layer(img, dish_layer)

    # 3. Red side pivot brackets clamping the dish edges
    left_clamp = {}
    right_clamp = {}
    for y in range(11, 16):
        for x in range(2, 5):
            left_clamp[(x, y)] = red[4] if y < 14 else red[3]
        for x in range(27, 30):
            right_clamp[(x, y)] = red[3] if y < 13 else red[2]
    apply_interior_outline(left_clamp, w, h, red[0])
    apply_interior_outline(right_clamp, w, h, red[0])
    left_clamp[(3, 12)] = red[5]
    left_clamp[(3, 13)] = steel[5]
    right_clamp[(28, 13)] = steel[4]
    composite_layer(img, left_clamp)
    composite_layer(img, right_clamp)

    # 4. Iron cradle spider prongs holding the pot in the focal center
    draw = ImageDraw.Draw(img)
    draw.line([(8, 15), (13, 14)], fill=kuro[1])
    draw.line([(23, 15), (18, 14)], fill=kuro[1])
    draw.line([(15, 18), (15, 15)], fill=kuro[1])
    draw.line([(16, 18), (16, 15)], fill=kuro[1])

    # 5. Black cooking pot in strict 3/4 view (elliptical top lid + knob + cylindrical body)
    pot_mask = set()
    lid_mask = fill_ellipse_mask(w, h, 15.5, 9.8, 3.9, 1.95)
    base_mask = fill_ellipse_mask(w, h, 15.5, 14.5, 3.9, 1.85)
    pot_mask |= lid_mask
    pot_mask |= base_mask
    for y in range(10, 15):
        for x in range(12, 20):
            pot_mask.add((x, y))
    # Lid handle knob on top
    pot_mask.add((15, 7))
    pot_mask.add((16, 7))
    pot_mask.add((15, 8))
    pot_mask.add((16, 8))

    pot_layer = {}
    for x, y in pot_mask:
        if (x, y) in lid_mask:
            if x <= 14 and y <= 10:
                col = kuro[4]
            elif x <= 16:
                col = kuro[3]
            else:
                col = kuro[2]
        else:
            # Cylindrical front face of black pot
            if x == 13:
                col = kuro[4]
            elif x == 14:
                col = kuro[3]
            elif x == 15:
                col = kuro[2]
            elif x == 18:
                col = kuro[2]
            else:
                col = kuro[1]
        pot_layer[(x, y)] = col

    apply_interior_outline(pot_layer, w, h, kuro[0])

    # Crisp 3/4 lid rim seam & knob highlight
    for x in range(13, 19):
        sy = 11 if 14 <= x <= 17 else 10
        if (x, sy) in pot_layer and pot_layer[(x, sy)] != kuro[0]:
            pot_layer[(x, sy)] = kuro[5] if x <= 15 else kuro[3]
        if (x, sy + 1) in pot_layer and pot_layer[(x, sy + 1)] != kuro[0]:
            pot_layer[(x, sy + 1)] = kuro[0] if x >= 16 else kuro[1]

    pot_layer[(15, 8)] = kuro[5]
    pot_layer[(16, 8)] = kuro[2]

    composite_layer(img, pot_layer)

    # Small side pot handles
    for hy in (11, 12):
        put_px(img, 11, hy, kuro[0])
        put_px(img, 20, hy, kuro[0])
    put_px(img, 11, 11, kuro[2])

    return img


# ---------------------------------------------------------------------------
# SPRITE 3: fa-oasis-watermelon-cooler (48x32)
# ---------------------------------------------------------------------------
def scallop_dy(x):
    if 5 <= x <= 41:
        return (0, -1, -2, -2, -1, 0)[(x - 5) % 6]
    return 0


def draw_striped_watermelon(img, cx, cy, rx, ry, axis_vec, stem_pos, flip_stem):
    w, h = img.size
    foliage = PAL["foliage"]
    clay = PAL["floorwood"]
    glass = PAL["glass"]

    ax, ay, az = normalize3(axis_vec[0], axis_vec[1], axis_vec[2])
    # Orthonormal basis around stem axis A
    ux, uy, uz = normalize3(-az, 0.0, ax)
    vx = ay * uz - az * uy
    vy = az * ux - ax * uz
    vz = ax * uy - ay * ux

    lx, ly, lz = normalize3(-0.58, -0.58, 0.57)

    def waterline_y(px):
        u = max(-1.0, min(1.0, (px - cx) / (rx + 0.2)))
        return int(round(11.6 + 1.35 * math.sqrt(max(0.0, 1.0 - u * u))))

    # Subtle dark underwater silhouette below the waterline
    for x in range(int(math.floor(cx - rx)), int(math.ceil(cx + rx)) + 1):
        wly = waterline_y(x)
        u = abs(x - cx) / rx
        if u <= 0.92:
            put_px(img, x, wly + 1, glass[1])
            if u <= 0.72:
                put_px(img, x, wly + 2, glass[2])

    melon_pixels = {}
    for y in range(max(0, int(math.floor(cy - ry - 1))), min(h, int(math.ceil(cy + ry + 2)))):
        for x in range(max(0, int(math.floor(cx - rx - 1))), min(w, int(math.ceil(cx + rx + 2)))):
            if y > waterline_y(x):
                continue
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                continue
            nz = math.sqrt(max(0.0, 1.0 - r2))

            s = nx * ax + ny * ay + nz * az
            du = nx * ux + ny * uy + nz * uz
            dv = nx * vx + ny * vy + nz * vz
            theta = math.atan2(dv, du)

            # 7 wavy meridian stripes converging toward the stem pole
            wave = math.cos(7.0 * theta + 0.65 * math.sin(6.0 * s))
            ndotl = nx * lx + ny * ly + nz * lz

            is_dark_stripe = wave > 0.18
            if s > 0.91:
                col = foliage[1]
            elif is_dark_stripe:
                if ndotl > 0.62:
                    col = foliage[3]
                elif ndotl > 0.12:
                    col = foliage[2]
                else:
                    col = foliage[1]
            else:
                if ndotl > 0.84:
                    col = foliage[6]
                elif ndotl > 0.54:
                    col = foliage[5]
                elif ndotl > 0.14:
                    col = foliage[4]
                else:
                    col = foliage[3] if ndotl > -0.2 else foliage[2]

            melon_pixels[(x, y)] = col

    # Outline only dry above-water boundary so bottom blends wetly into water ripple
    coords = set(melon_pixels.keys())
    for x, y in list(coords):
        wly = waterline_y(x)
        if y == wly and (x - 1, y) in coords and (x + 1, y) in coords:
            continue
        is_dry_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx_p, ny_p = x + dx, y + dy
            if (nx_p, ny_p) not in coords:
                if dy == 1 and y >= wly:
                    continue
                is_dry_edge = True
                break
        if is_dry_edge:
            melon_pixels[(x, y)] = foliage[0]

    composite_layer(img, melon_pixels)

    # Curly stem stub at pole
    sx, sy = stem_pos
    put_px(img, sx, sy + 1, foliage[0])
    put_px(img, sx, sy, clay[0])
    put_px(img, sx + (-1 if flip_stem else 1), sy - 1, clay[3])

    # Crisp oasis water meniscus ripple hugging the half-submerged melon
    for x in range(int(math.floor(cx - rx)) - 1, int(math.ceil(cx + rx)) + 2):
        u = abs(x - cx) / (rx + 0.8)
        if u <= 1.0:
            wly = waterline_y(x)
            ry_pos = wly + 1 if u < 0.82 else wly
            if (x + int(cx)) % 4 != 0:
                ripple_col = glass[6] if (x < cx + 1 and (x % 2 == 0)) else glass[5]
                put_px(img, x, ry_pos, ripple_col)


def draw_watermelon_cooler():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(2026)

    clay = PAL["floorwood"]
    cha = PAL["cha"]
    glass = PAL["glass"]
    shadow = PAL["pavement"]

    # 1. Contact shadow under two block feet and long trough
    draw_ellipse_filled(img, 11.2, 28.8, 5.8, 1.8, shadow[1])
    draw_ellipse_filled(img, 36.8, 28.8, 5.8, 1.8, shadow[1])
    draw_ellipse_filled(img, 24.0, 28.2, 16.5, 1.7, shadow[1])
    draw_ellipse_filled(img, 11.0, 28.6, 4.3, 1.2, shadow[0])
    draw_ellipse_filled(img, 36.6, 28.6, 4.3, 1.2, shadow[0])
    draw_ellipse_filled(img, 24.0, 28.0, 13.0, 1.1, shadow[0])

    # 2. Two sturdy 3/4 ochre clay block feet (front face + stepped receding right side)
    for fx0, is_left in ((7, True), (33, False)):
        foot = {}
        for x in range(fx0, fx0 + 8):
            y_bot = 28 if x == fx0 + 7 else 29
            for y in range(23, y_bot + 1):
                dx = x - fx0
                if y <= 25:
                    col = clay[1]
                elif dx >= 6:
                    col = clay[1]
                elif dx == 5:
                    col = clay[2]
                elif is_left:
                    col = clay[4] if dx <= 2 else clay[3]
                else:
                    col = clay[3] if dx <= 2 else clay[2]
                foot[(x, y)] = col
        apply_interior_outline(foot, w, h, clay[0])
        # Vertical 3D corner crease separating front face from right depth face
        for y in range(25, 29):
            foot[(fx0 + 5, y)] = clay[1]
        composite_layer(img, foot)

    # 3. Back scalloped clay rim & curved side end rims
    back_rim = {}
    for x in range(5, 42):
        dy = scallop_dy(x)
        y_top = 8 + dy
        phase = (x - 5) % 6
        back_rim[(x, y_top)] = clay[0]
        if phase in (1, 2, 3):
            rim_hi = cha[7] if x < 24 else clay[5]
        elif phase == 4:
            rim_hi = clay[4]
        else:
            rim_hi = clay[2]
        back_rim[(x, y_top + 1)] = rim_hi
        for y in range(y_top + 2, 11):
            # Inner back clay wall (right side catches more top-left light)
            back_rim[(x, y)] = clay[3] if x > 22 else clay[2]

    # Left & right curved scalloped end rims
    for y in range(8, 18):
        lobe = -1 if y in (9, 10, 11, 14, 15, 16) else 0
        lx0 = 3 + lobe
        for x in range(lx0, 6):
            if x == lx0 or y == 8:
                back_rim[(x, y)] = clay[0]
            elif x == lx0 + 1:
                back_rim[(x, y)] = cha[7] if y < 13 else clay[5]
            else:
                back_rim[(x, y)] = clay[2]

        rx1 = 44 - lobe
        for x in range(41, rx1 + 1):
            if x == rx1 or y == 8:
                back_rim[(x, y)] = clay[0]
            elif x == rx1 - 1:
                back_rim[(x, y)] = clay[4] if y < 13 else clay[3]
            else:
                back_rim[(x, y)] = clay[3]

    composite_layer(img, back_rim)

    # 4. Cool oasis water filling the open top plane of the trough
    for y in range(9, 18):
        for x in range(5, 42):
            if y == 9 and (x <= 6 or x >= 40):
                continue
            if y == 9:
                col = glass[2]
            elif y == 10:
                col = glass[3]
            elif y <= 14:
                col = glass[4] if x > 8 else glass[3]
            else:
                col = glass[3]
            put_px(img, x, y, col)

    # Subtle oasis water surface glints
    for sx, sy in ((6, 12), (7, 12), (23, 11), (24, 11), (39, 12), (40, 12), (23, 14)):
        put_px(img, sx, sy, glass[5])

    # 5. Two plump striped green watermelons sitting half-submerged
    draw_striped_watermelon(
        img,
        cx=15.0,
        cy=9.7,
        rx=6.5,
        ry=5.5,
        axis_vec=(-0.28, -0.88, 0.38),
        stem_pos=(13, 4),
        flip_stem=True,
    )
    draw_striped_watermelon(
        img,
        cx=32.0,
        cy=9.8,
        rx=6.5,
        ry=5.5,
        axis_vec=(0.30, -0.87, 0.39),
        stem_pos=(34, 4),
        flip_stem=False,
    )

    # 6. Front ochre clay trough wall & overhanging front scalloped rim
    front_wall = {}
    for y in range(17, 26):
        if y <= 21:
            x0, x1 = 3, 44
        elif y <= 23:
            x0, x1 = 4, 43
        elif y == 24:
            x0, x1 = 5, 42
        else:
            x0, x1 = 6, 41

        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 25 or (y == 24 and (x == 5 or x == 42)) or (y == 23 and (x == 4 or x == 43)) or (y == 21 and (x == 3 or x == 44)):
                col = clay[0]
            else:
                # Top-left directional shading across the long ochre clay front face
                if x <= 7:
                    base_idx = 5 if y <= 20 else 4
                elif x <= 20:
                    base_idx = 4
                elif x <= 34:
                    base_idx = 3
                elif x <= 40:
                    base_idx = 2
                else:
                    base_idx = 1

                # Lower belly curvature shading
                if y == 24:
                    base_idx = max(1, base_idx - 1)
                # Wheel-thrown horizontal clay groove detail
                elif y == 21 and 7 <= x <= 40:
                    base_idx = max(1, base_idx - 1)
                elif y == 22 and 7 <= x <= 32:
                    base_idx = min(5, base_idx + 1)
                # Subtle terracotta firing grain
                elif rng.random() < 0.08:
                    base_idx = max(1, min(5, base_idx + rng.choice((-1, 1))))

                col = clay[base_idx]
            front_wall[(x, y)] = col

    composite_layer(img, front_wall)

    # Overhanging front scalloped rim (arches up to y=15, valleys at y=17)
    for x in range(4, 43):
        if 5 <= x <= 41:
            dy = scallop_dy(x)
            phase = (x - 5) % 6
        else:
            dy = -1
            phase = 2
        y_top = 17 + dy

        # Inner rim outline against oasis water
        put_px(img, x, y_top, clay[0])

        # Sunlit top thickness of scalloped clay lip
        if phase in (1, 2, 3):
            top_col = cha[7] if x < 26 else clay[5]
            mid_col = clay[5] if x < 20 else clay[4]
        elif phase == 4:
            top_col = clay[4] if x < 34 else clay[3]
            mid_col = clay[3]
        else:
            top_col = clay[3] if x < 30 else clay[2]
            mid_col = clay[2]

        put_px(img, x, y_top + 1, top_col)
        if dy <= -1:
            put_px(img, x, y_top + 2, mid_col)
            shadow_y = y_top + 3
        else:
            shadow_y = y_top + 2

        # Cast shadow under the overhanging scalloped lip onto front wall
        put_px(img, x, shadow_y, clay[1] if x > 14 else clay[2])

    # Close left & right outer vertical outline of the front rim corners
    for y in range(16, 22):
        put_px(img, 3, y, clay[0])
        put_px(img, 44, y, clay[0])

    return img


# ---------------------------------------------------------------------------
# VALIDATION & CLI ENTRY POINT
# ---------------------------------------------------------------------------
def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(
                f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
            )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-desert-rosewater-sprinkler", (32, 32), draw_rosewater_sprinkler()),
        ("fa-desert-sun-cooker", (32, 32), draw_sun_cooker()),
        ("fa-oasis-watermelon-cooler", (48, 32), draw_watermelon_cooler()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()