import sys
import os
import math
import random
from pathlib import Path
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)


def draw_line(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put_px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def verify_sprite(img, name):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: Invalid RGB ({r}, {g}, {b}) at ({x}, {y})")


def draw_swing_out_pantry():
    """
    id: fa-camp-swing-out-pantry (32x48)
    Three semicircular pine drawers swing out from a single corner of a squat red cabinet,
    exposing pale tray tops above curved fronts.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    red = PAL["red"]
    pine = PAL["cedar"]
    cream = PAL["cream"]
    steel = PAL["steel"]
    shadow = PAL["ink"]

    # Soft opaque contact shadow under cabinet & swung-out drawers
    fill_ellipse(img, 12.0, 44.0, 10.5, 2.5, shadow[1])
    fill_ellipse(img, 19.5, 42.0, 10.0, 3.5, shadow[1])
    fill_ellipse(img, 14.0, 43.5, 8.5, 2.0, shadow[0])

    # Squat red cabinet on left/back (x: 2..20, y: 4..44)
    # Cabinet stubby feet
    d.rectangle([3, 42, 6, 44], fill=red[0])
    d.rectangle([4, 42, 5, 43], fill=red[1])
    d.rectangle([16, 42, 19, 44], fill=red[0])
    d.rectangle([17, 42, 18, 43], fill=red[1])

    # Cabinet main body outline
    d.rectangle([2, 4, 20, 42], fill=red[0])

    # Cabinet top plane (3/4 top-down: y 5..14, ~10px high above 28px front face)
    d.rectangle([3, 5, 19, 13], fill=red[4])
    # Top plane bevels and top-left highlight
    d.line([3, 5, 19, 5], fill=red[5])
    d.line([3, 5, 3, 13], fill=red[5])
    d.rectangle([4, 6, 17, 11], fill=red[4])
    # Subtle recessed top panel on red cabinet
    d.rectangle([5, 7, 16, 11], fill=red[3])
    d.line([5, 11, 16, 11], fill=red[4])
    d.line([16, 7, 16, 11], fill=red[4])
    # Front lip of cabinet top
    d.line([3, 13, 19, 13], fill=red[5])
    d.line([2, 14, 20, 14], fill=red[0])

    # Cabinet front & recessed interior cavity (where drawers swing out from)
    # Left pillar (x: 3..5)
    d.rectangle([3, 15, 5, 41], fill=red[3])
    d.line([3, 15, 3, 41], fill=red[4])
    d.line([5, 15, 5, 41], fill=red[1])

    # Bottom baseboard (y: 39..41)
    d.rectangle([3, 39, 19, 41], fill=red[2])
    d.line([3, 39, 18, 39], fill=red[3])

    # Recessed dark interior cavity behind swung drawers (x: 6..17, y: 15..38)
    d.rectangle([6, 15, 17, 38], fill=red[0])
    d.rectangle([7, 16, 16, 37], fill=red[1])
    # Shelf dividers inside cavity
    d.line([6, 22, 17, 22], fill=red[0])
    d.line([6, 30, 17, 30], fill=red[0])

    # Right pivot post (single front-right corner hinge column at x: 18..19)
    d.rectangle([18, 15, 19, 41], fill=red[2])
    d.line([18, 15, 18, 40], fill=red[3])
    d.line([19, 15, 19, 41], fill=red[1])

    # Helper to draw a swung-out semicircular pine drawer pivoting around (px, py_base)
    def draw_semicircular_drawer(piv_x, piv_y, radius_x, radius_y, height, angle_start_deg):
        """
        Draws a 3/4 view semicircular drawer of thickness `height` (vertical pixels),
        top face centered near (piv_x, piv_y) spanning a 180-degree semicircle rotated
        by `angle_start_deg` so the straight back edge radiates from the pivot corner
        and the curved front swings out to the right/front.
        """
        ang0 = math.radians(angle_start_deg)
        ang1 = ang0 + math.pi

        # Precompute points inside semicircle in 3/4 compressed space
        top_mask = set()
        for y in range(0, 48):
            for x in range(0, 32):
                dx = (x - piv_x) / radius_x
                dy = (y - piv_y) / radius_y
                dist2 = dx * dx + dy * dy
                if dist2 <= 1.0:
                    # Check half-plane for semicircle
                    # Normal vector pointing outward into the curved bulge
                    mid_ang = ang0 + math.pi * 0.5
                    nx = math.cos(mid_ang)
                    ny = math.sin(mid_ang)
                    if dx * nx + dy * ny >= -0.08:
                        top_mask.add((x, y))

        if not top_mask:
            return

        # Extrude downward by `height` for curved front face
        front_mask = set()
        for (x, y) in top_mask:
            for dh in range(1, height + 1):
                if (x, y + dh) not in top_mask:
                    front_mask.add((x, y + dh))

        all_drawer = top_mask | front_mask

        # Draw curved front face with cylindrical top-left lighting + pine wood grain
        mid_ang = ang0 + math.pi * 0.5
        for (x, y) in sorted(front_mask, key=lambda p: (p[1], p[0])):
            # Check if boundary of entire drawer
            is_border = False
            for ox, oy in ((-1, 0), (1, 0), (0, 1), (0, -1)):
                if (x + ox, y + oy) not in all_drawer:
                    is_border = True
                    break
            if is_border:
                put_px(img, x, y, pine[0])
            else:
                # Find horizontal position along curve for cylindrical shading
                dx = (x - piv_x) / radius_x
                # Shade lighter on left-facing part of curve, darker on far right
                if dx < -0.25:
                    shade = pine[4]
                elif dx < 0.25:
                    shade = pine[5]  # Specular warm wood highlight on front-left curve
                elif dx < 0.65:
                    shade = pine[3]
                else:
                    shade = pine[2]

                # Subtle horizontal pine grain line
                if (y + (x // 3)) % 3 == 0 and shade != pine[2]:
                    shade_idx = max(1, pine.index(shade) - 1)
                    shade = pine[shade_idx]
                put_px(img, x, y, shade)

        # Draw pale tray top + pine rim around top plane
        for (x, y) in top_mask:
            # Check distance to edge of top_mask to form pine rim vs recessed pale tray top
            is_outer_rim = False
            is_inner_rim = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if (x + ox, y + oy) not in top_mask:
                    is_outer_rim = True
                    break
            if not is_outer_rim:
                for ox, oy in ((-1, -1), (1, -1), (-1, 1), (1, 1), (-2, 0), (2, 0)):
                    if (x + ox, y + oy) not in top_mask:
                        is_inner_rim = True
                        break

            if is_outer_rim:
                # Outline top back edge in pine[0], front lip separating top & front in pine[5]/pine[1]
                if (x, y + 1) in front_mask:
                    # Front curved rim lip
                    dx = (x - piv_x) / radius_x
                    put_px(img, x, y, pine[5] if dx < 0.35 else pine[3])
                else:
                    put_px(img, x, y, pine[0])
            elif is_inner_rim:
                # Pine tray wall thickness visible from top
                put_px(img, x, y, pine[6] if (x - piv_x) < 2 else pine[4])
            else:
                # Exposed pale tray interior (cream ramp) with recessed shadow under back/left wall
                if (x, y - 1) not in top_mask or (x, y - 2) not in top_mask:
                    put_px(img, x, y, cream[3])
                elif (x - 1, y) not in top_mask or (x - 2, y) not in top_mask:
                    put_px(img, x, y, cream[4])
                else:
                    put_px(img, x, y, cream[5] if (x + y) % 5 != 0 else cream[6])

        # Small metal pull knob on curved front
        knob_ang = ang0 + math.pi * 0.52
        kx = int(round(piv_x + math.cos(knob_ang) * (radius_x - 1.2)))
        ky = int(round(piv_y + math.sin(knob_ang) * (radius_y - 0.5) + height * 0.5))
        put_px(img, kx, ky, steel[1])
        put_px(img, kx - 1, ky, steel[5])

    # Pivot corner at x=18 (front-right corner of red cabinet)
    # Draw from bottom drawer to top drawer so upper drawers overlap lower ones cleanly!
    # Bottom drawer (swung out widest to lower-right, ~ -15 deg)
    draw_semicircular_drawer(piv_x=18.0, piv_y=33.5, radius_x=11.5, radius_y=6.5, height=6, angle_start_deg=-25)

    # Middle drawer (swung out furthest right, ~ -55 deg)
    draw_semicircular_drawer(piv_x=18.5, piv_y=25.0, radius_x=11.5, radius_y=6.2, height=6, angle_start_deg=-52)

    # Top drawer (swung out toward front-right, ~ -10 deg)
    draw_semicircular_drawer(piv_x=18.0, piv_y=17.0, radius_x=11.0, radius_y=6.0, height=5, angle_start_deg=-15)

    # Brass/steel hinge pin caps along the single pivot corner (x=18)
    for hy in (15, 23, 31, 39):
        put_px(img, 18, hy, steel[5])
        put_px(img, 19, hy, steel[2])
        put_px(img, 18, hy + 1, steel[1])

    # Small camp pantry detail on top of red cabinet (folded cloth / jar rim highlight kept pure red/pine)
    # Re-enforce crisp cabinet top-right corner over top drawer pivot
    put_px(img, 19, 13, red[3])
    put_px(img, 20, 13, red[0])
    put_px(img, 20, 14, red[0])

    return img


def draw_dumpling_pot():
    """
    id: fa-camp-dumpling-pot (32x32)
    Three plump white dumplings rise above the oval rim of a black iron pot
    with broad ear handles and three stubby feet.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    iron = PAL["kuro"]       # 8-shade rich dark iron ramp (#14121f -> #b9bdbc)
    dump = PAL["white"]      # 7-shade warm dumpling white (#6e6a84 -> #fcfaf4)
    broth = PAL["cream"]     # Simmering pale broth inside rim
    shadow = PAL["ink"]

    # Contact shadow on ground (y: 26..30)
    fill_ellipse(img, 15.5, 28.0, 11.5, 2.8, shadow[1])
    fill_ellipse(img, 15.5, 28.0, 8.5, 1.8, shadow[0])

    # Three stubby iron feet visible under pot belly (left-front, center-right-front, back-right peek)
    feet = [
        (7, 25, 10, 29),    # Front-left stubby foot
        (17, 26, 20, 30),   # Front-center-right stubby foot
        (23, 23, 25, 27),   # Right-side/back stubby foot
    ]
    for fx0, fy0, fx1, fy1 in feet:
        d.rectangle([fx0, fy0, fx1, fy1], fill=iron[0])
        d.rectangle([fx0 + 1, fy0, fx1 - 1, fy1 - 1], fill=iron[2])
        put_px(img, fx0 + 1, fy1 - 2, iron[3])  # Left highlight on foot

    # Broad ear handles on left (x: 1..5) and right (x: 26..30)
    # Left broad loop ear handle
    for y in range(12, 19):
        for x in range(1, 7):
            if (y in (12, 18) and x >= 2) or x == 1 or (x == 2 and y in (13, 17)):
                put_px(img, x, y, iron[0])
            elif y == 13 and x in (2, 3, 4, 5):
                put_px(img, x, y, iron[4])  # Top surface catches top-left light
            elif x == 2 and 14 <= y <= 16:
                put_px(img, x, y, iron[3])
            elif y == 17 and x in (3, 4, 5):
                put_px(img, x, y, iron[1])
            elif 14 <= y <= 16 and x in (3, 4):
                # Open loop hole or thick recessed tab
                put_px(img, x, y, iron[1])
    put_px(img, 2, 13, iron[5])

    # Right broad loop ear handle
    for y in range(12, 19):
        for x in range(25, 31):
            if (y in (12, 18) and x <= 29) or x == 30 or (x == 29 and y in (13, 17)):
                put_px(img, x, y, iron[0])
            elif y == 13 and x in (26, 27, 28, 29):
                put_px(img, x, y, iron[3])
            elif x == 29 and 14 <= y <= 16:
                put_px(img, x, y, iron[1])
            elif y == 17 and x in (26, 27, 28):
                put_px(img, x, y, iron[1])
            elif 14 <= y <= 16 and x in (27, 28):
                put_px(img, x, y, iron[0])

    # Black iron pot body: rounded cauldron belly below oval rim
    # Oval rim center = (15.5, 11.5), rx = 11.0, ry = 5.5
    # Pot belly spans y = 11..27
    pot_mask = set()
    for y in range(7, 28):
        for x in range(4, 28):
            # Upper rim ellipse check
            dx_rim = (x - 15.5) / 11.2
            dy_rim = (y - 11.5) / 5.2
            in_rim = (dx_rim * dx_rim + dy_rim * dy_rim) <= 1.0

            # Belly shape below y=11.5
            in_belly = False
            if y >= 11:
                # Smooth rounded cauldron profile tapering gently at bottom
                t = (y - 11.0) / 15.5  # 0 at rim, 1 at bottom (y=26.5)
                if t <= 1.0:
                    # Slight outward swell around t=0.3, then round bottom
                    swell = math.sqrt(max(0.0, 1.0 - (t * 0.92) ** 2.1))
                    half_w = 11.4 * swell if t > 0.25 else 11.2 + 0.4 * math.sin(t / 0.25 * math.pi * 0.5)
                    if abs(x - 15.5) <= half_w:
                        in_belly = True

            if in_rim or in_belly:
                pot_mask.add((x, y))

    # Shade pot exterior
    for (x, y) in pot_mask:
        is_outline = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in pot_mask:
                is_outline = True
                break
        if is_outline:
            put_px(img, x, y, iron[0])
        else:
            # 3D spherical/cylindrical iron shading with top-left light
            nx = (x - 15.5) / 11.4
            ny = (y - 17.5) / 10.0
            # Light direction from top-left (-0.6, -0.5)
            dot = -0.62 * nx - 0.45 * ny + 0.45
            # Add rough cast-iron dither texture
            checker = ((x * 7 + y * 13) % 5 == 0)
            if dot > 0.72:
                col = iron[4] if not checker else iron[3]
            elif dot > 0.50:
                col = iron[3] if not checker else iron[2]
            elif dot > 0.25:
                col = iron[2]
            else:
                col = iron[1]
            # Subtle bottom bounce/occlusion
            if y >= 25:
                col = iron[1] if nx < 0 else iron[0]
            put_px(img, x, y, col)

    # Cast-iron specular sheen band on front-left belly
    for y in range(17, 23):
        put_px(img, 8, y, iron[4])
        if y in (18, 19, 20):
            put_px(img, 9, y, iron[5])

    # Pot oval opening / thick iron rim at top (center 15.5, 11.5, outer rx=11.2, ry=5.2)
    for y in range(6, 18):
        for x in range(4, 28):
            dx_o = (x - 15.5) / 11.2
            dy_o = (y - 11.5) / 5.2
            d_outer = dx_o * dx_o + dy_o * dy_o

            dx_i = (x - 15.5) / 9.4
            dy_i = (y - 11.7) / 3.9
            d_inner = dx_i * dx_i + dy_i * dy_i

            if d_outer <= 1.0 and d_inner > 1.0:
                # Rim lip
                # Outer contour gets dark iron[0], top surface gets bright iron[4..6]
                dx_edge = (x - 15.5) / 10.4
                dy_edge = (y - 11.5) / 4.5
                if dx_o * dx_o + dy_o * dy_o > 0.84 and y < 11:
                    put_px(img, x, y, iron[0])
                elif y >= 15 and dx_o * dx_o + dy_o * dy_o > 0.86:
                    # Front outer edge of rim overhanging belly
                    put_px(img, x, y, iron[1])
                else:
                    # Top plane of iron rim: bright on top-left & front-left lip
                    if x < 14 and y < 12:
                        put_px(img, x, y, iron[5])
                    elif y >= 13 and x < 19:
                        put_px(img, x, y, iron[5] if x < 14 else iron[4])
                    else:
                        put_px(img, x, y, iron[3])
            elif d_inner <= 1.0:
                # Inside pot cavity: dark inner back wall at top, warm broth surface below
                if y <= 9:
                    put_px(img, x, y, iron[1])
                else:
                    put_px(img, x, y, broth[2] if y == 10 else broth[3])

    # Helper to draw one plump pleated white dumpling sitting in the pot and rising above the rim
    def draw_dumpling(cx, cy, rx, ry):
        d_mask = set()
        for y in range(max(0, int(cy - ry - 2)), min(31, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 2)), min(31, int(cx + rx + 2))):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                # Slightly squat bun base and pinched top knot
                pinch = 0.0
                if dy < -0.5 and abs(dx) < 0.45:
                    pinch = 0.16 * (1.0 - abs(dx) / 0.45)
                if dx * dx + (dy + pinch) * (dy + pinch) <= 1.0:
                    # Clip bottom slightly flat where immersed in broth
                    if dy <= 0.78:
                        d_mask.add((x, y))

        for (x, y) in d_mask:
            is_border = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if (x + ox, y + oy) not in d_mask:
                    is_border = True
                    break

            dx = (x - cx) / rx
            dy = (y - cy) / ry

            if is_border:
                # Outline dumpling with darkest shade of white ramp (white[0])
                put_px(img, x, y, dump[0])
            else:
                # Spherical shading from top-left
                light = -0.55 * dx - 0.65 * dy + 0.5
                if light > 0.78:
                    col = dump[6]
                elif light > 0.52:
                    col = dump[5]
                elif light > 0.25:
                    col = dump[4]
                elif light > 0.05:
                    col = dump[3]
                else:
                    col = dump[2]
                put_px(img, x, y, col)

        # Pleated twist lines at top crown of dumpling
        kx, ky = int(round(cx)), int(round(cy - ry * 0.45))
        put_px(img, kx, ky, dump[2])
        put_px(img, kx - 1, ky + 1, dump[3])
        put_px(img, kx + 1, ky + 1, dump[2])
        put_px(img, kx, ky - 1, dump[4])
        # Bright plump highlight on top-left cheek
        put_px(img, int(round(cx - rx * 0.35)), int(round(cy - ry * 0.25)), dump[6])

    # Three plump white dumplings rising well above the back & middle rim!
    # 1. Back-left dumpling (rises up to y=3)
    draw_dumpling(cx=11.5, cy=8.2, rx=4.8, ry=4.6)
    # 2. Back-right dumpling (rises up to y=4)
    draw_dumpling(cx=19.8, cy=8.6, rx=4.8, ry=4.5)
    # 3. Front-center dumpling nestled slightly lower & overlapping the two behind
    draw_dumpling(cx=15.5, cy=10.8, rx=5.2, ry=4.6)

    # Re-draw the very front iron rim lip (y >= 14) so the dumplings clearly sit *inside* the oval rim
    for y in range(14, 18):
        for x in range(6, 26):
            dx_o = (x - 15.5) / 11.2
            dy_o = (y - 11.5) / 5.2
            d_outer = dx_o * dx_o + dy_o * dy_o

            dx_i = (x - 15.5) / 9.4
            dy_i = (y - 11.7) / 3.9
            d_inner = dx_i * dx_i + dy_i * dy_i

            if d_outer <= 1.0 and d_inner > 1.0:
                if d_inner <= 1.22:
                    put_px(img, x, y, iron[0])  # Crisp inner rim edge overlapping dumpling base
                elif d_outer > 0.88:
                    put_px(img, x, y, iron[1])
                else:
                    put_px(img, x, y, iron[5] if x < 15 else iron[3])

    return img


def draw_pack_roll_chair():
    """
    id: fa-camp-pack-roll-chair (32x32)
    A thick ochre canvas roll forms the back of a low sling seat,
    with two leather straps stretched from its ends to the front corners.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    ochre = PAL["yellow"]     # Thick ochre canvas roll (#4a3020 -> #f8eca0)
    sling = PAL["cream"]      # Pale/tan canvas sling seat (#5e4f5c -> #faf3dc)
    leather = PAL["wood"]     # Rich dark leather straps (#1e1420 -> #b88c5c)
    frame = PAL["cha"]        # Low wooden camp frame bars (#24142a -> #e8c890)
    buckle = PAL["steel"]     # Small metal strap buckles
    shadow = PAL["ink"]

    # Contact shadow under low camp chair (y: 25..30)
    fill_ellipse(img, 16.0, 27.5, 13.0, 3.0, shadow[1])
    fill_ellipse(img, 16.0, 27.2, 10.0, 2.0, shadow[0])

    # Low wooden camp chair base rails & stubby corner legs
    # Oriented in 3/4 view, angled slightly forward-right for strong depth, or clean front-3/4 trapezoid:
    # Back-left foot (5, 22), Back-right foot (26, 22), Front-left corner (3, 28), Front-right corner (28, 28)

    # Back leg stubs under the ochre roll
    d.rectangle([5, 17, 7, 24], fill=frame[0])
    d.line([6, 17, 6, 23], fill=frame[3])

    d.rectangle([24, 17, 26, 24], fill=frame[0])
    d.line([25, 17, 25, 23], fill=frame[2])

    # Side low wooden rails connecting back posts to front corners
    # Left side rail
    for step in range(8):
        rx = 5 - (step // 3)
        ry = 21 + step
        put_px(img, rx - 1, ry, frame[0])
        put_px(img, rx, ry, frame[4])
        put_px(img, rx + 1, ry, frame[2])
        put_px(img, rx + 2, ry, frame[0])

    # Right side rail
    for step in range(8):
        rx = 26 + (step // 3)
        ry = 21 + step
        put_px(img, rx - 2, ry, frame[0])
        put_px(img, rx - 1, ry, frame[3])
        put_px(img, rx, ry, frame[1])
        put_px(img, rx + 1, ry, frame[0])

    # Front wooden stretcher bar (between front corners x=3..28 at y=25..27) and front corner posts
    d.rectangle([4, 25, 27, 27], fill=frame[0])
    d.line([5, 25, 26, 25], fill=frame[5])
    d.line([5, 26, 26, 26], fill=frame[3])

    # Front-left corner post (x: 2..5, y: 22..29)
    d.rectangle([2, 22, 5, 29], fill=frame[0])
    d.rectangle([3, 22, 4, 28], fill=frame[4])
    put_px(img, 3, 22, frame[6])
    put_px(img, 4, 22, frame[5])

    # Front-right corner post (x: 26..29, y: 22..29)
    d.rectangle([26, 22, 29, 29], fill=frame[0])
    d.rectangle([27, 22, 28, 28], fill=frame[3])
    put_px(img, 27, 22, frame[5])
    put_px(img, 28, 23, frame[2])

    # Low sling seat stretched from under the thick back roll down to the front stretcher bar
    # Top plane of sling seat is clearly visible (y: 13..25) with gentle concave sag!
    for y in range(13, 26):
        t = (y - 13.0) / 12.0  # 0 at back under roll, 1 at front bar
        x_left = int(round(6.5 - 2.0 * t))
        x_right = int(round(24.5 + 2.0 * t))
        # Sag depth curve across X and Y
        sag_y = math.sin(t * math.pi)
        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right:
                put_px(img, x, y, sling[0])
            elif y == 25:
                # Front wrapped canvas edge over stretcher bar
                put_px(img, x, y, sling[0])
            elif y == 24:
                # Rolled front lip highlight of canvas seat
                put_px(img, x, y, sling[5] if x < 20 else sling[4])
            else:
                nx = (x - 15.5) / 10.0  # -1..1
                # Concave sling bowl shading: shadow right under the thick back roll, bright towards front-left/center
                if y <= 15:
                    col = sling[1] if y == 13 else sling[2]
                else:
                    bowl = (1.0 - nx * nx * 0.4) * sag_y
                    if nx < -0.4:
                        col = sling[5]  # Left rim of sling catches top-left light
                    elif nx > 0.55:
                        col = sling[2]  # Right slope shaded
                    elif bowl > 0.55:
                        col = sling[3]  # Deepest pocket of seat sag
                    elif y >= 21:
                        col = sling[5] if nx < 0.2 else sling[4]
                    else:
                        col = sling[4]
                    # Subtle woven canvas texture
                    if (x + y) % 4 == 0 and col == sling[4]:
                        col = sling[3]
                put_px(img, x, y, col)

    # Front canvas wrap skirt hanging 2px over front bar (y: 25..27, x: 6..25)
    for x in range(6, 26):
        put_px(img, x, 24, sling[5] if x < 18 else sling[4])
        put_px(img, x, 25, sling[3] if x < 18 else sling[2])
        put_px(img, x, 26, sling[0])

    # Thick ochre canvas roll forming the back of the chair (x: 4..27, y: 4..16)
    # Huge, unmistakable cylindrical bolster in 3/4 view with spiral rolled end visible on left!
    roll_mask = set()
    for y in range(4, 17):
        for x in range(4, 28):
            # Left circular end cap centered at (7.0, 10.0), rx=3.0, ry=5.5
            if x <= 7:
                dx = (x - 7.0) / 3.0
                dy = (y - 10.0) / 5.6
                if dx * dx + dy * dy <= 1.0:
                    roll_mask.add((x, y))
            elif x >= 24:
                # Right rounded end centered at (24.0, 10.0), rx=3.2, ry=5.6
                dx = (x - 24.0) / 3.2
                dy = (y - 10.0) / 5.6
                if dx * dx + dy * dy <= 1.0:
                    roll_mask.add((x, y))
            else:
                # Main thick cylinder body with very slight central dip/softness
                sag = 0.4 * math.sin(((x - 7.0) / 17.0) * math.pi)
                dy = (y - (10.0 + sag)) / 5.6
                if abs(dy) <= 1.0:
                    roll_mask.add((x, y))

    for (x, y) in roll_mask:
        is_border = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in roll_mask:
                is_border = True
                break
        if is_border:
            put_px(img, x, y, ochre[0])
        else:
            sag = 0.4 * math.sin(max(0.0, min(1.0, (x - 7.0) / 17.0)) * math.pi)
            ny = (y - (10.0 + sag)) / 5.6  # -1 at top, +1 at bottom
            if x <= 8:
                # Left end-cap of rolled canvas showing spiral coil!
                dx = (x - 6.8) / 2.5
                dist = math.sqrt(dx * dx + ny * ny)
                if 0.35 < dist < 0.62:
                    col = ochre[1]  # Dark spiral seam of rolled pack
                elif ny < 0:
                    col = ochre[4]
                else:
                    col = ochre[3]
            else:
                # Cylindrical top-left lighting across thick ochre canvas roll
                if ny < -0.55:
                    col = ochre[4]
                elif ny < -0.15:
                    col = ochre[5] if x < 21 else ochre[4]  # Bright top-front ochre highlight
                elif ny < 0.30:
                    col = ochre[3]
                elif ny < 0.68:
                    col = ochre[2]
                else:
                    col = ochre[1]

                # Soft canvas creases & texture
                if x in (13, 19) and abs(ny) < 0.6:
                    col = ochre[max(1, ochre.index(col) - 1)]
                elif (x * 3 + y * 5) % 9 == 0 and col in (ochre[3], ochre[4]):
                    col = ochre[ochre.index(col) - 1]
            put_px(img, x, y, col)

    # Cinch binding straps wrapped vertically around the ochre pack roll near its ends (x=9 and x=22)
    for bx in (9, 22):
        for y in range(4, 17):
            if (bx, y) in roll_mask:
                if y in (4, 15, 16):
                    put_px(img, bx, y, leather[0])
                elif y <= 7:
                    put_px(img, bx, y, leather[5])
                elif y <= 11:
                    put_px(img, bx, y, leather[3])
                else:
                    put_px(img, bx, y, leather[1])
        # Small steel cinch buckle on roll binding
        put_px(img, bx, 9, buckle[5])
        put_px(img, bx, 10, buckle[2])

    # Two taut leather straps stretched from the ends of the ochre roll down to the front corners!
    # Left strap: from left roll end (6, 11) -> front-left corner post (3, 23)
    # Right strap: from right roll end (25, 11) -> front-right corner post (28, 23)

    def draw_leather_strap(x0, y0, x1, y1, is_left):
        steps = max(abs(x1 - x0), abs(y1 - y0))
        strap_pts = []
        for i in range(steps + 1):
            t = i / float(steps)
            sx = int(round(x0 + (x1 - x0) * t))
            sy = int(round(y0 + (y1 - y0) * t))
            strap_pts.append((sx, sy))

        # Draw 3px wide leather strap (dark leather[0] edges, lit leather[4..5] center)
        for idx, (sx, sy) in enumerate(strap_pts):
            # Dark outline edges
            put_px(img, sx - 1, sy, leather[0])
            put_px(img, sx + 2, sy, leather[0])
            # Strap face (2px wide)
            t = idx / float(len(strap_pts))
            if is_left:
                c_hi = leather[5] if t < 0.7 else leather[4]
                c_mid = leather[3]
            else:
                c_hi = leather[4] if t < 0.6 else leather[3]
                c_mid = leather[2]
            put_px(img, sx, sy, c_hi)
            put_px(img, sx + 1, sy, c_mid)

        # Anchor caps at top & bottom of strap
        put_px(img, strap_pts[0][0], strap_pts[0][1] - 1, leather[0])
        put_px(img, strap_pts[0][0] + 1, strap_pts[0][1] - 1, leather[0])
        put_px(img, strap_pts[-1][0], strap_pts[-1][1] + 1, leather[0])
        put_px(img, strap_pts[-1][0] + 1, strap_pts[-1][1] + 1, leather[0])

        # Metal adjustment buckle midway down each leather strap
        mid_x, mid_y = strap_pts[len(strap_pts) // 2]
        put_px(img, mid_x, mid_y, buckle[5])
        put_px(img, mid_x + 1, mid_y, buckle[3])
        put_px(img, mid_x, mid_y + 1, buckle[2])
        put_px(img, mid_x + 1, mid_y + 1, buckle[1])

    draw_leather_strap(5, 11, 3, 23, is_left=True)
    draw_leather_strap(25, 11, 27, 23, is_left=False)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-swing-out-pantry", (32, 48), draw_swing_out_pantry),
        ("fa-camp-dumpling-pot", (32, 32), draw_dumpling_pot),
        ("fa-camp-pack-roll-chair", (32, 32), draw_pack_roll_chair),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected RGBA {expected_size}, got {img.mode} {img.size}")
        verify_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()