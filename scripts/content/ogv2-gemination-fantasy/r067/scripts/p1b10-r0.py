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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def composite_outlined(base_img, part_pixels, outline_color):
    w, h = base_img.size
    for (x, y) in part_pixels:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in part_pixels and 0 <= nx < w and 0 <= ny < h:
                base_img.putpixel((nx, ny), outline_color)
    for (x, y), col in part_pixels.items():
        if 0 <= x < w and 0 <= y < h:
            base_img.putpixel((x, y), col)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-bamboo-shoot-hod (32x32)
# Three fat golden bamboo shoots stand point-up in a slanted green carrying bin,
# with layered husks above the cutaway front and a broad strap along one side.
# ---------------------------------------------------------------------------
def build_bamboo_shoot(cx, y_tip, y_bottom, half_w_bottom, seam_phase=0):
    yel = PAL["yellow"]
    crm = PAL["cream"]
    pixels = {}
    height = max(1, y_bottom - y_tip)

    for y in range(y_tip, y_bottom + 1):
        t = (y - y_tip) / height
        if y == y_tip:
            hw = 0.45
        elif y == y_tip + 1:
            hw = 1.15
        else:
            # Fat barrel-conical bamboo shoot silhouette
            hw = half_w_bottom * (math.pow(t, 0.68) * (1.06 - 0.10 * t))
        x_min = int(math.ceil(cx - hw))
        x_max = int(math.floor(cx + hw))
        if x_max < x_min:
            x_min = x_max = int(round(cx))

        for x in range(x_min, x_max + 1):
            u = (x - cx) / max(1.0, hw)
            # Base cylindrical shading with top-left light
            if t < 0.16:
                col = crm[5] if u <= 0.1 else yel[4]
            else:
                if u < -0.72:
                    col = yel[3]
                elif u < -0.20:
                    col = yel[4]
                elif u < 0.25:
                    col = yel[3]
                elif u < 0.62:
                    col = yel[2]
                else:
                    col = yel[1]

                # Overlapping chevron / diagonal layered husks
                dx = x - cx
                s1 = y - (y_tip + int(0.30 * height) + int(0.45 * dx * (1 if seam_phase == 0 else -1)))
                s2 = y - (y_tip + int(0.54 * height) - int(0.45 * dx * (1 if seam_phase == 0 else -1)))
                s3 = y - (y_tip + int(0.77 * height) + int(0.42 * dx * (1 if seam_phase == 0 else -1)))

                if s1 == 0 or s2 == 0 or s3 == 0:
                    col = yel[1] if u < 0.25 else yel[0]
                elif s1 == -1 or s2 == -1 or s3 == -1:
                    if u < 0.15:
                        col = yel[5]
                    elif u < 0.55:
                        col = yel[4]
                    else:
                        col = yel[3]
                elif s1 == 1 or s2 == 1 or s3 == 1:
                    if u < -0.15:
                        col = yel[3]
                    elif u < 0.45:
                        col = yel[2]
                    else:
                        col = yel[1]

                # Specular vertical ridge on upper-left swell
                if -0.52 <= u <= -0.28 and (s1 < -1 and s2 != 0 and s3 != 0) and (y % 3 != 0):
                    col = yel[5]

            pixels[(x, y)] = col

    return pixels


def draw_bamboo_shoot_hod():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    grn = PAL["green"]
    yel = PAL["yellow"]
    cha = PAL["cha"]
    ink = PAL["ink"]

    # 1. Soft stepped contact shadow under the carrying bin
    for y in range(27, 31):
        for x in range(5, 26):
            nx = (x - 14.5) / 9.8
            ny = (y - 28.6) / 1.9
            d = nx * nx + ny * ny
            if d <= 0.68:
                px(img, x, y, ink[0])
            elif d <= 1.0:
                px(img, x, y, ink[1])

    # 2. Back rim and dark hollow interior of the slanted green carrying bin
    # Top plane spans y=6..19 (open slanted mouth)
    bin_back = {}
    for y in range(6, 22):
        if y == 6:
            xl, xr = 8, 20
        elif y == 7:
            xl, xr = 6, 22
        elif y <= 12:
            xl, xr = 5, 23
        else:
            xl, xr = 6, 23
        for x in range(xl, xr + 1):
            # Top rolled back rim (y=6..8)
            if y == 6 or (y == 7 and (x <= 8 or x >= 20)):
                bin_back[(x, y)] = grn[5] if x < 13 else (grn[4] if x < 18 else grn[3])
            elif y == 7 or (y == 8 and (x <= 6 or x >= 22)):
                bin_back[(x, y)] = grn[4] if x < 14 else grn[3]
            else:
                # Shaded bin interior: left inner wall shaded dark, far right inner wall catches slight light
                if x <= 8:
                    col = grn[0]
                elif x >= 20:
                    col = grn[2] if (y % 3 != 0) else grn[1]
                else:
                    col = grn[1] if y < 14 else grn[0]
                bin_back[(x, y)] = col
    composite_outlined(img, bin_back, grn[0])

    # 3. Three fat golden bamboo shoots standing point-up inside the bin
    # Back-center tall fat shoot
    shoot_center = build_bamboo_shoot(cx=14.5, y_tip=2, y_bottom=20, half_w_bottom=4.5, seam_phase=0)
    composite_outlined(img, shoot_center, yel[0])
    px(img, 14, 1, yel[0])
    px(img, 15, 1, yel[0])

    # Front-left fat shoot
    shoot_left = build_bamboo_shoot(cx=9.0, y_tip=5, y_bottom=21, half_w_bottom=4.1, seam_phase=1)
    composite_outlined(img, shoot_left, yel[0])
    px(img, 9, 4, yel[0])

    # Front-right fat shoot
    shoot_right = build_bamboo_shoot(cx=19.8, y_tip=5, y_bottom=21, half_w_bottom=4.1, seam_phase=1)
    composite_outlined(img, shoot_right, yel[0])
    px(img, 20, 4, yel[0])

    # 4. Slanted side walls and cutaway front face of the green carrying bin
    bin_front = {}
    for x in range(5, 24):
        # Slanted cutaway rim profile: high at back-sides (y=9), dipping steeply to cutaway front (y=19)
        if x == 5:
            y_rim = 9
        elif x == 6:
            y_rim = 11
        elif x == 7:
            y_rim = 14
        elif x == 8:
            y_rim = 16
        elif x == 9:
            y_rim = 18
        elif 10 <= x <= 18:
            y_rim = 19
        elif x == 19:
            y_rim = 18
        elif x == 20:
            y_rim = 16
        elif x == 21:
            y_rim = 14
        elif x == 22:
            y_rim = 11
        else:
            y_rim = 9

        # Bottom contour of the carrying bin (curved 3/4 base)
        if x in (5, 23):
            y_bot = 23
        elif x in (6, 22):
            y_bot = 26
        elif x in (7, 21):
            y_bot = 27
        else:
            y_bot = 28

        for y in range(y_rim, y_bot + 1):
            # Rim lip highlight along the slanted sides and cutaway U-front
            if y == y_rim:
                if x <= 13:
                    col = grn[5] if x in (7, 8, 10, 11, 12) else grn[4]
                elif x <= 18:
                    col = grn[4]
                else:
                    col = grn[3]
            elif y == y_rim + 1 and 9 <= x <= 19:
                col = grn[4] if x <= 13 else grn[3]
            else:
                # 3/4 cylindrical/box lighting from top-left + woven horizontal ribs
                if x <= 7:
                    base_idx = 4
                elif x <= 14:
                    base_idx = 3
                elif x <= 19:
                    base_idx = 2
                else:
                    base_idx = 1

                # Horizontal rib grooves and bottom reinforced band
                if y in (22, 25):
                    idx = max(1, base_idx - 1)
                elif y == 23 and 8 <= x <= 15 and (x % 3 != 0):
                    idx = min(4, base_idx + 1)
                elif y >= y_bot - 1:
                    idx = max(1, base_idx - 1)
                else:
                    # Subtle vertical weave texture
                    if (x + y) % 4 == 0 and 8 <= x <= 20:
                        idx = max(1, base_idx - 1)
                    else:
                        idx = base_idx
                col = grn[idx]
            bin_front[(x, y)] = col

    composite_outlined(img, bin_front, grn[0])

    # 5. Broad carrying strap along the right side (with visible loop gap at x=24..25)
    strap = {}
    # Upper attachment tab on upper-right side of bin
    for x in range(22, 26):
        for y in range(10, 13):
            strap[(x, y)] = cha[6] if y == 10 else (cha[5] if x < 25 else cha[4])
    # Broad curved strap ribbon bowing along the right side (3px wide interior, x=26..28)
    for y in range(12, 25):
        if y <= 13:
            xs = (25, 26, 27)
        elif y <= 22:
            xs = (26, 27, 28)
        else:
            xs = (25, 26, 27)
        for i, x in enumerate(xs):
            if i == 0:
                col = cha[3] if y > 18 else cha[4]
            elif i == 1:
                col = cha[6] if y < 18 else cha[5]
            else:
                col = cha[5] if y < 16 else cha[4]
            strap[(x, y)] = col
    # Lower attachment tab anchored near bin base
    for x in range(21, 26):
        for y in range(24, 27):
            strap[(x, y)] = cha[5] if y == 24 and x < 24 else (cha[4] if y < 26 else cha[2])

    composite_outlined(img, strap, cha[0])
    # Brass rivets on upper and lower strap mounts
    px(img, 23, 11, yel[5])
    px(img, 22, 25, yel[4])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-copper-bundt-stack (32x32)
# Two large copper ring pans rest upright against a third lying flat,
# with broad fluted rims and clear round holes through their centers.
# ---------------------------------------------------------------------------
def draw_upright_bundt(base_img, cx, cy, rx, ry, hole_rx, hole_ry, depth_dx, depth_dy, flutes=12):
    cop = PAL["orange"]
    part = {}

    # 3D back/side fluted thickness of upright ring pan
    bcx = cx + depth_dx
    bcy = cy + depth_dy
    for y in range(0, 32):
        for x in range(0, 32):
            ndx = (x - bcx) / rx
            ndy = (y - bcy) / ry
            r = math.hypot(ndx, ndy)
            ang = math.atan2(ndy, ndx)
            scallop = 1.0 + 0.035 * math.cos(flutes * ang)
            h_dist = math.hypot((x - cx) / (hole_rx + 0.35), (y - cy) / (hole_ry + 0.35))
            if r <= scallop and h_dist > 1.0:
                flute_w = math.sin(flutes * ang)
                light = (-0.68 * ndx - 0.68 * ndy) + 0.28 * flute_w
                if light > 0.45:
                    col = cop[4]
                elif light > 0.05:
                    col = cop[3]
                elif light > -0.35:
                    col = cop[2]
                else:
                    col = cop[1]
                part[(x, y)] = col

    # Front/main broad fluted face + central chimney collar
    for y in range(0, 32):
        for x in range(0, 32):
            ndx = (x - cx) / rx
            ndy = (y - cy) / ry
            r = math.hypot(ndx, ndy)
            ang = math.atan2(ndy, ndx)
            scallop = 1.0 + 0.045 * math.cos(flutes * ang)
            h_dist = math.hypot((x - cx) / (hole_rx + 0.35), (y - cy) / (hole_ry + 0.35))

            if r <= scallop and h_dist > 1.0:
                rn = r / scallop
                flute_v = math.cos(flutes * ang)
                flute_slope = math.sin(flutes * ang)
                dir_light = -0.68 * ndx - 0.68 * ndy

                if rn >= 0.77:
                    # Broad fluted outer rim flange
                    if abs(rn - 0.79) < 0.045:
                        # Crisp step groove between mold dome and broad outer rim
                        col = cop[1] if dir_light < 0.1 else cop[2]
                    else:
                        v = dir_light * 0.75 + 0.38 * flute_v
                        if v > 0.55:
                            col = cop[5]
                        elif v > 0.18:
                            col = cop[4]
                        elif v > -0.22:
                            col = cop[3]
                        elif v > -0.55:
                            col = cop[2]
                        else:
                            col = cop[1]
                elif h_dist < 1.48:
                    # Raised central chimney collar framing the clear round center hole
                    # Inner ring catches light on lower-right inner lip and top-left outer ridge
                    collar_l = -0.55 * ndx - 0.55 * ndy
                    if collar_l > 0.22:
                        col = cop[5]
                    elif collar_l > -0.05:
                        col = cop[4]
                    elif collar_l > -0.25:
                        col = cop[3]
                    else:
                        col = cop[2]
                else:
                    # Deeply fluted toroidal bundt ring dome
                    dome_curve = math.cos((rn - 0.58) * 4.5)
                    v = dir_light * 0.85 + 0.44 * flute_slope + 0.22 * dome_curve
                    if v > 0.68:
                        col = cop[5]
                    elif v > 0.26:
                        col = cop[4]
                    elif v > -0.14:
                        col = cop[3]
                    elif v > -0.50:
                        col = cop[2]
                    else:
                        col = cop[1]

                part[(x, y)] = col

    composite_outlined(base_img, part, cop[0])

    # Ensure the round hole through the center is completely clear (alpha=0) inside its dark copper outline
    icx = int(round(cx))
    icy = int(round(cy))
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            hx = dx / max(1.0, hole_rx - 0.45)
            hy = dy / max(1.0, hole_ry - 0.45)
            if hx * hx + hy * hy <= 1.0:
                px(base_img, icx + dx, icy + dy, (0, 0, 0, 0))


def draw_flat_bundt(base_img, cx, cy, rx, ry, skirt_h, flutes=14):
    cop = PAL["orange"]
    part = {}

    # 1. Vertical fluted front wall/skirt (3/4 front face showing pan depth)
    for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
        ndx = (x - cx) / rx
        if abs(ndx) <= 1.0:
            y_edge = cy + ry * math.sqrt(max(0.0, 1.0 - ndx * ndx))
            y_start = int(math.floor(cy))
            y_end = int(round(y_edge + skirt_h))
            flute_wave = math.cos(flutes * math.acos(max(-1.0, min(1.0, ndx))) * 0.85)
            for y in range(y_start, y_end + 1):
                # Vertical flutes along front copper wall, shaded darker toward right and bottom
                v = -0.62 * ndx + 0.36 * flute_wave - 0.14 * ((y - y_edge) / max(1.0, skirt_h))
                if y >= y_end:
                    col = cop[1]
                elif v > 0.48:
                    col = cop[4]
                elif v > 0.08:
                    col = cop[3]
                elif v > -0.32:
                    col = cop[2]
                else:
                    col = cop[1]
                part[(x, y)] = col

    # 2. 3/4 Top plane of flat-lying ring pan (broad fluted rim + fluted dome + center chimney)
    for y in range(int(cy - ry) - 2, int(cy + ry) + 3):
        for x in range(int(cx - rx) - 2, int(cx + rx) + 3):
            ndx = (x - cx) / rx
            ndy = (y - cy) / ry
            r = math.hypot(ndx, ndy)
            ang = math.atan2(ndy, ndx)
            scallop = 1.0 + 0.04 * math.cos(flutes * ang)
            if r <= scallop:
                rn = r / scallop
                flute_v = math.cos(flutes * ang)
                flute_s = math.sin(flutes * ang)
                dir_light = -0.62 * ndx - 0.72 * ndy

                if rn >= 0.76:
                    # Broad fluted horizontal rim flange
                    if abs(rn - 0.78) < 0.05:
                        col = cop[1] if dir_light < 0 else cop[2]
                    else:
                        v = dir_light * 0.7 + 0.36 * flute_v + 0.18
                        if v > 0.55:
                            col = cop[5]
                        elif v > 0.15:
                            col = cop[4]
                        elif v > -0.22:
                            col = cop[3]
                        else:
                            col = cop[2]
                elif r < 0.40:
                    # Raised central copper chimney collar around the center hole
                    if ndx + ndy < -0.05:
                        col = cop[5]
                    elif ndx + ndy < 0.15:
                        col = cop[4]
                    else:
                        col = cop[3]
                else:
                    # Fluted 3/4 top bundt ring body
                    v = dir_light * 0.8 + 0.42 * flute_s + 0.25
                    if v > 0.65:
                        col = cop[5]
                    elif v > 0.22:
                        col = cop[4]
                    elif v > -0.18:
                        col = cop[3]
                    elif v > -0.52:
                        col = cop[2]
                    else:
                        col = cop[1]
                part[(x, y)] = col

    # Carve central hole pixels out of `part` so composite_outlined automatically wraps the hole in cop[0]
    hole_clear = [
        (19, 20), (20, 20),
        (18, 21), (19, 21), (20, 21), (21, 21),
        (19, 22), (20, 22),
    ]
    hole_outline_ring = set()
    for hx, hy in hole_clear:
        part.pop((hx, hy), None)
        for ddx, ddy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            hole_outline_ring.add((hx + ddx, hy + ddy))
    for rx_p, ry_p in hole_outline_ring:
        if (rx_p, ry_p) not in hole_clear:
            part.pop((rx_p, ry_p), None)

    composite_outlined(base_img, part, cop[0])

    # Clear the flat pan's center through-hole to transparent (alpha=0) inside its dark copper inner rim
    for hx, hy in hole_clear:
        px(base_img, hx, hy, (0, 0, 0, 0))


def draw_copper_bundt_stack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]

    # 1. Soft stepped contact shadow under the stack of 3 pans
    for y in range(23, 31):
        for x in range(3, 30):
            d_left = ((x - 9.5) / 6.8) ** 2 + ((y - 25.0) / 2.2) ** 2
            d_flat = ((x - 19.5) / 10.2) ** 2 + ((y - 27.8) / 2.6) ** 2
            d = min(d_left, d_flat)
            if d <= 0.72:
                px(img, x, y, ink[0])
            elif d <= 1.0:
                px(img, x, y, ink[1])

    # 2. Upright Pan 1 (back-right large copper ring pan resting upright against the flat pan)
    draw_upright_bundt(
        img,
        cx=20.0,
        cy=10.0,
        rx=8.2,
        ry=7.6,
        hole_rx=2.35,
        hole_ry=2.35,
        depth_dx=-1.4,
        depth_dy=-1.3,
        flutes=12,
    )

    # 3. Flat Pan 3 (large copper ring pan lying flat in 3/4 view)
    draw_flat_bundt(
        img,
        cx=19.5,
        cy=21.2,
        rx=9.6,
        ry=4.8,
        skirt_h=3.6,
        flutes=14,
    )

    # 4. Upright Pan 2 (mid-left large copper ring pan resting upright against the left side of the flat pan)
    draw_upright_bundt(
        img,
        cx=9.2,
        cy=15.8,
        rx=7.3,
        ry=8.1,
        hole_rx=2.25,
        hole_ry=2.35,
        depth_dx=-1.5,
        depth_dy=-1.1,
        flutes=12,
    )

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-spilling-snap-pea-basket (32x16)
# A shallow buff basket tips forward on its rim, with three plump green pea pods
# spilling out and one split pod exposing a row of pale peas.
# ---------------------------------------------------------------------------
def build_plump_pod(x0, y0, x1, y1, arch_dy, half_thick, bulges=3):
    fol = PAL["foliage"]
    part = {}
    steps = 40
    centers = []
    for i in range(steps + 1):
        t = i / steps
        cx = x0 + (x1 - x0) * t
        cy = y0 + (y1 - y0) * t + arch_dy * math.sin(math.pi * t)
        # Plump snow/snap pea envelope with subtle pea-bulge modulation
        env = math.sin(math.pi * (0.08 + 0.84 * t))
        bulge = 1.0 + 0.10 * math.sin(bulges * math.pi * t)
        rad = half_thick * env * bulge
        centers.append((t, cx, cy, rad))

    xmin = max(0, int(min(x0, x1) - half_thick - 2))
    xmax = min(31, int(max(x0, x1) + half_thick + 2))
    ymin = max(0, int(min(y0, y1) - abs(arch_dy) - half_thick - 2))
    ymax = min(15, int(max(y0, y1) + abs(arch_dy) + half_thick + 2))

    for y in range(ymin, ymax + 1):
        for x in range(xmin, xmax + 1):
            best_d = 999.0
            best_t = 0.5
            best_cy = y
            best_rad = 1.0
            for t, cx, cy, rad in centers:
                d = math.hypot(x - cx, y - cy) / max(0.45, rad)
                if d < best_d:
                    best_d = d
                    best_t = t
                    best_cy = cy
                    best_rad = rad
            if best_d <= 1.0:
                # Top-left light + 3 plump pea domes along the pod
                ny = (y - best_cy) / max(0.6, best_rad)
                pea_dome = max(0.0, math.sin(bulges * math.pi * best_t))
                if best_t < 0.09:
                    # Tiny pale-green calyx cap at stem end
                    col = fol[6] if ny <= 0 else fol[4]
                elif ny < -0.32:
                    col = fol[6] if pea_dome > 0.62 else fol[5]
                elif ny < 0.18:
                    col = fol[5] if pea_dome > 0.55 else fol[4]
                elif ny < 0.58:
                    col = fol[3]
                else:
                    col = fol[2]
                part[(x, y)] = col

    return part


def draw_spilling_snap_pea_basket():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ced = PAL["cedar"]
    fol = PAL["foliage"]
    mid = PAL["midori"]
    ink = PAL["ink"]

    # 1. Soft stepped contact shadow along the ground under tipped rim & spilled pods
    for x in range(4, 29):
        if 6 <= x <= 14 or 17 <= x <= 27:
            px(img, x, 15, ink[0])
        else:
            px(img, x, 15, ink[1])
    for x in range(4, 15):
        px(img, x, 14, ink[0] if 6 <= x <= 12 else ink[1])

    # 2. Shallow buff basket tipped forward-right on its rim (3/4 top-down view)
    # Shows curved woven buff exterior dome on upper-left (x=2..9, y=2..13)
    # AND tilted 3/4 oval mouth + rolled woven rim + shaded interior (x=6..14, y=2..13)
    basket = {}
    for y in range(2, 14):
        for x in range(2, 15):
            # Outer shallow dome boundary + tilted mouth ellipse
            d_outer = ((x - 7.8) / 6.2) ** 2 + ((y - 7.6) / 5.9) ** 2
            # Tilted oval mouth opening shifted forward-right
            mx = (x - 10.2) * 0.94 + (y - 8.0) * 0.25
            my = -(x - 10.2) * 0.25 + (y - 8.0) * 0.94
            d_mouth = (mx / 3.9) ** 2 + (my / 5.4) ** 2

            if d_outer <= 1.0 or d_mouth <= 1.0:
                if d_mouth < 0.64:
                    # Dark shaded woven interior inside the tipped basket mouth
                    weave = ((x + y) % 2 == 0)
                    if y <= 6 or x <= 8:
                        col = ced[1] if weave else ced[2]
                    else:
                        col = ced[2] if weave else ced[3]
                elif d_mouth <= 1.0:
                    # Thick rolled buff basket rim resting forward on its bottom edge
                    cord = ((x - y) % 3 == 0)
                    if y <= 5:
                        col = ced[4] if cord else ced[6]
                    elif y <= 9 and x <= 9:
                        col = ced[4] if cord else ced[5]
                    elif y <= 11:
                        col = ced[3] if cord else ced[5]
                    else:
                        col = ced[2] if cord else ced[4]
                else:
                    # Curved upper-left / top woven buff exterior of the shallow basket
                    weave = ((x + y) % 2 == 0)
                    rib = (y % 3 == 0)
                    light = -0.65 * ((x - 6.0) / 5.0) - 0.70 * ((y - 7.0) / 5.5)
                    if light > 0.32:
                        col = ced[5] if (weave or rib) else ced[6]
                    elif light > -0.08:
                        col = ced[4] if weave else ced[5]
                    elif light > -0.42:
                        col = ced[3] if weave else ced[4]
                    else:
                        col = ced[2] if weave else ced[3]
                basket[(x, y)] = col

    composite_outlined(img, basket, ced[0])

    # 3. Three plump green pea pods spilling out of the tipped basket
    # Pod 1: Upper-center plump pod emerging from upper basket mouth
    pod1 = build_plump_pod(x0=9.5, y0=4.2, x1=20.0, y1=4.2, arch_dy=-1.1, half_thick=1.75, bulges=3)
    composite_outlined(img, pod1, fol[0])

    # Pod 2: Upper-right plump pod tumbled further right above the split pod
    pod2 = build_plump_pod(x0=17.5, y0=6.2, x1=28.8, y1=6.8, arch_dy=-0.9, half_thick=1.65, bulges=3)
    composite_outlined(img, pod2, fol[0])

    # Pod 3: Lower-left plump pod spilling forward over the lower resting basket rim
    pod3 = build_plump_pod(x0=8.2, y0=9.2, x1=16.2, y1=12.6, arch_dy=0.6, half_thick=1.75, bulges=3)
    composite_outlined(img, pod3, fol[0])

    # 4. Foreground split pod exposing a crisp row of four round pale peas (x=15..30, y=9..14)
    split_pod = {}
    # Upper green pod valve (y=10)
    split_pod[(16, 10)] = fol[5]
    for x in range(17, 29):
        split_pod[(x, 10)] = fol[6] if x in (18, 21, 24) else (fol[5] if x < 26 else fol[4])
    split_pod[(29, 10)] = fol[4]

    # Open dark pod cavity holding a neat row of 4 plump 2x2 pale peas (y=11..12)
    split_pod[(16, 11)] = fol[4]
    split_pod[(16, 12)] = fol[2]
    split_pod[(28, 11)] = fol[1]
    split_pod[(28, 12)] = fol[2]
    split_pod[(29, 11)] = fol[3]
    split_pod[(29, 12)] = fol[2]

    pea_starts = (17, 20, 23, 26)
    for px0 in pea_starts:
        # 2x2 spherical pale pea shaded from top-left
        split_pod[(px0, 11)] = mid[7]      # pale highlight (#d0dcb8)
        split_pod[(px0 + 1, 11)] = mid[6]  # pale midtone (#a8c49a)
        split_pod[(px0, 12)] = mid[6]      # pale midtone (#a8c49a)
        split_pod[(px0 + 1, 12)] = mid[5]  # soft lower-right pea shade (#7ea67e)

    # Dark inner pod trough dividers between the 4 pale peas
    for div_x in (19, 22, 25):
        split_pod[(div_x, 11)] = fol[1]
        split_pod[(div_x, 12)] = fol[0]

    # Lower green pod valve cradling the row of pale peas (y=13)
    for x in range(17, 29):
        if x <= 21:
            split_pod[(x, 13)] = fol[4]
        elif x <= 25:
            split_pod[(x, 13)] = fol[3]
        else:
            split_pod[(x, 13)] = fol[2]

    composite_outlined(img, split_pod, fol[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-bamboo-shoot-hod", (32, 32), draw_bamboo_shoot_hod()),
        ("fa-copper-bundt-stack", (32, 32), draw_copper_bundt_stack()),
        ("fa-spilling-snap-pea-basket", (32, 16), draw_spilling_snap_pea_basket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()