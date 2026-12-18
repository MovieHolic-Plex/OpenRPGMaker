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


PALETTE = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {rgba[:3] for shades in PALETTE.values() for rgba in shades}


def col(ramp, idx):
    return PALETTE[ramp][idx]


def set_px(img, x, y, rgba):
    ix, iy = int(x), int(y)
    if 0 <= ix < img.width and 0 <= iy < img.height:
        img.putpixel((ix, iy), rgba)


def is_border_4(mask, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def blit_with_outline(img, core_map, outline_rgba):
    for x, y in list(core_map.keys()):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in core_map:
                set_px(img, nx, ny, outline_rgba)
    for (x, y), rgba in core_map.items():
        set_px(img, x, y, rgba)


def prune_spurs(mask):
    cleaned = set(mask)
    changed = True
    while changed:
        changed = False
        for x, y in list(cleaned):
            n_count = sum(
                1 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (x + dx, y + dy) in cleaned
            )
            if n_count <= 1:
                cleaned.remove((x, y))
                changed = True
    return cleaned


def dist_to_segment(px, py, x0, y0, x1, y1):
    vx, vy = x1 - x0, y1 - y0
    wx, wy = px - x0, py - y0
    seg_len2 = vx * vx + vy * vy
    if seg_len2 <= 1e-9:
        return math.hypot(px - x0, py - y0), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / seg_len2))
    proj_x = x0 + t * vx
    proj_y = y0 + t * vy
    return math.hypot(px - proj_x, py - proj_y), t


def draw_comet_washbasin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cx = 13.5

    # 1. Soft grounded contact shadow (opaque dark ramp shades)
    for y in range(25, 31):
        for x in range(4, 25):
            d = math.hypot((x - 14.2) / 9.0, (y - 28.1) / 2.2)
            if d <= 0.74:
                set_px(img, x, y, col("asphalt", 0))
            elif d <= 1.0:
                set_px(img, x, y, col("asphalt", 1))

    # 2. Three swept golden fins forming a comet tail behind the blue water
    # Rear golden mounting bar linking the fins behind the upper basin rim
    rear_mount = {}
    for y in range(12, 16):
        for x in range(9, 21):
            if ((x - 14.5) / 6.0) ** 2 + ((y - 13.8) / 1.8) ** 2 <= 1.0:
                rear_mount[(x, y)] = col("yellow", 2 if x > 15 else 3)
    blit_with_outline(img, rear_mount, col("yellow", 0))

    fins_spec = [
        # (P0_root, P1_ctrl, P2_tip, base_radius)
        ((9.5, 13.2), (11.0, 6.6), (17.5, 2.5), 1.25),
        ((14.2, 12.4), (18.0, 6.2), (25.5, 2.0), 1.38),
        ((19.5, 14.3), (23.6, 9.8), (28.5, 6.8), 1.22),
    ]

    for p0, p1, p2, r_base in fins_spec:
        fin_core = {}
        samples = []
        steps = 80
        for i in range(steps + 1):
            t = i / steps
            mt = 1.0 - t
            bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
            ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
            tlen = max(1e-6, math.hypot(tx, ty))
            # Normal pointing toward top-left leading edge of swept fin
            nx, ny = ty / tlen, -tx / tlen
            if nx + ny > 0:
                nx, ny = -nx, -ny
            rad = r_base * (1.0 - 0.58 * (t ** 1.15))
            samples.append((bx, by, nx, ny, rad, t))

        for y in range(1, 17):
            for x in range(6, 31):
                best_d = 999.0
                best_s = None
                for bx, by, nx, ny, rad, t in samples:
                    d = math.hypot(x - bx, y - by) - rad
                    if d < best_d:
                        best_d = d
                        best_s = (bx, by, nx, ny, rad, t)
                if best_d <= 0.0 and best_s is not None:
                    bx, by, nx, ny, rad, t = best_s
                    off = (x - bx) * nx + (y - by) * ny
                    norm_off = off / max(0.45, rad)
                    if norm_off > 0.35:
                        c = col("yellow", 5 if t > 0.25 else 4)
                    elif norm_off > -0.18:
                        c = col("yellow", 4 if t > 0.45 else 3)
                    elif norm_off > -0.60:
                        c = col("yellow", 2)
                    else:
                        c = col("yellow", 1)
                    fin_core[(x, y)] = c

        blit_with_outline(img, fin_core, col("yellow", 0))

    # 3. Low cobalt foot
    foot_mask = set()
    for y in range(23, 30):
        for x in range(5, 23):
            in_flare = ((x - cx) / 7.6) ** 2 + ((y - 27.0) / 2.25) ** 2 <= 1.0
            in_waist = 23 <= y <= 27 and abs(x - cx) <= 6.1
            if in_flare or in_waist:
                foot_mask.add((x, y))
    foot_mask = prune_spurs(foot_mask)

    for x, y in foot_mask:
        if is_border_4(foot_mask, x, y):
            set_px(img, x, y, col("blue", 0))
        else:
            nx = (x - cx) / 7.2
            if y <= 25:
                # Overhang shadow cast by silver bowl
                set_px(img, x, y, col("blue", 1 if nx < -0.1 else 0))
            else:
                if nx < -0.45:
                    set_px(img, x, y, col("blue", 4 if y == 26 else 3))
                elif nx < 0.05:
                    set_px(img, x, y, col("blue", 3))
                elif nx < 0.45:
                    set_px(img, x, y, col("blue", 2))
                else:
                    set_px(img, x, y, col("blue", 1))
    # Specular cobalt highlight on left flared molding
    set_px(img, 8, 27, col("blue", 4))
    set_px(img, 9, 27, col("blue", 4))
    set_px(img, 10, 27, col("blue", 3))

    # 4. Round silver basin (3/4 top rim + curved metallic front face)
    cy_rim = 16.5
    rx_rim, ry_rim = 10.6, 4.6
    rx_bowl, ry_bowl = 10.2, 8.7

    basin_mask = set()
    rim_mask = set()
    for y in range(11, 27):
        for x in range(2, 26):
            in_rim = ((x - cx) / rx_rim) ** 2 + ((y - cy_rim) / ry_rim) ** 2 <= 1.0
            in_bowl = y >= 16 and (((x - cx) / rx_bowl) ** 2 + ((y - cy_rim) / ry_bowl) ** 2 <= 1.0)
            if in_rim:
                rim_mask.add((x, y))
            if in_rim or in_bowl:
                basin_mask.add((x, y))
    basin_mask = prune_spurs(basin_mask)

    for x, y in basin_mask:
        if is_border_4(basin_mask, x, y):
            set_px(img, x, y, col("steel", 0))
            continue

        nx = (x - cx) / rx_rim
        if (x, y) in rim_mask:
            # Rolled silver top rim
            ny = (y - cy_rim) / ry_rim
            light = -0.65 * nx - 0.55 * ny
            if light > 0.36:
                c = col("steel", 6)
            elif light > 0.06:
                c = col("steel", 5)
            elif light > -0.24:
                c = col("steel", 4)
            elif light > -0.52:
                c = col("steel", 3)
            else:
                c = col("steel", 2)
            set_px(img, x, y, c)
        else:
            # Curved silver front face below rolled rim
            under_lip = (x, y - 1) in rim_mask
            if under_lip:
                set_px(img, x, y, col("steel", 2 if nx < 0.0 else 1))
            else:
                ny_bowl = (y - cy_rim) / ry_bowl
                light = -0.72 * nx - 0.25 * ny_bowl + 0.12
                if light > 0.50:
                    c = col("steel", 6)
                elif light > 0.25:
                    c = col("steel", 5)
                elif light > -0.02:
                    c = col("steel", 4)
                elif light > -0.28:
                    c = col("steel", 3)
                elif light > -0.52:
                    c = col("steel", 2)
                else:
                    # Subtle right-edge bounce light inside dark outline
                    c = col("steel", 2 if (x + 2, y) not in basin_mask else 1)
                set_px(img, x, y, c)

    # Extra silver bowl specular gleam on upper-left front face
    set_px(img, 6, 19, col("steel", 6))
    set_px(img, 7, 20, col("steel", 6))
    set_px(img, 8, 20, col("steel", 5))

    # 5. Visible blue water inside the top plane
    cx_w, cy_w = 13.5, 16.6
    rx_w, ry_w = 8.1, 2.95
    water_mask = set()
    for y in range(13, 21):
        for x in range(5, 23):
            if ((x - cx_w) / rx_w) ** 2 + ((y - cy_w) / ry_w) ** 2 <= 1.0:
                water_mask.add((x, y))

    for x, y in water_mask:
        nx = (x - cx_w) / rx_w
        ny = (y - cy_w) / ry_w
        # Inner silver wall casts shadow on top-left edge of water; bottom-right catches sunlight
        if (x, y - 1) not in water_mask and ny < 0:
            set_px(img, x, y, col("glass", 1 if nx < 0.2 else 2))
        elif (x - 1, y) not in water_mask and nx < -0.4:
            set_px(img, x, y, col("glass", 1))
        else:
            pool_val = 0.45 * nx + 0.65 * ny
            if pool_val < -0.35:
                set_px(img, x, y, col("blue", 2))
            elif pool_val < 0.05:
                set_px(img, x, y, col("blue", 3))
            elif pool_val < 0.38:
                set_px(img, x, y, col("glass", 4))
            else:
                set_px(img, x, y, col("blue", 4))

    # Crisp water surface ripples and comet-light sparkles
    draw.line([(9, 16), (13, 16)], fill=col("blue", 5))
    set_px(img, 10, 16, col("glass", 6))
    set_px(img, 11, 16, col("glass", 6))
    draw.line([(13, 18), (17, 18)], fill=col("blue", 5))
    set_px(img, 15, 18, col("glass", 6))
    set_px(img, 17, 15, col("glass", 5))
    set_px(img, 18, 15, col("blue", 5))

    # Small golden crest clasps anchoring the comet fins over the rear silver rim edge
    for gx, gy in ((9, 13), (14, 12), (19, 14)):
        set_px(img, gx, gy, col("yellow", 4))
        set_px(img, gx + 1, gy, col("yellow", 2))

    return img


def draw_sunbeam_cradle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cx = 15.5
    amber_out = col("orange", 0)

    # 1. Grounded contact shadow beneath front & rear curved runners
    for x in range(8, 24):
        set_px(img, x, 29, col("asphalt", 0 if 10 <= x <= 21 else 1))
        if 11 <= x <= 20:
            set_px(img, x, 30, col("asphalt", 1))
    # Deep shadow in the rocker gap beneath the cradle box
    draw.rectangle([10, 26, 21, 27], fill=col("asphalt", 0))
    for x in (5, 6, 25, 26):
        set_px(img, x, 19, col("asphalt", 1))

    # 2. Rear curved runner ends peeking behind left & right back corners
    rear_runner_core = {}
    for side in (-1, 1):
        for step in range(5):
            rx = int(15.5 + side * (8.5 + step))
            ry = 18 - (1 if step >= 2 else 0) - (1 if step >= 4 else 0)
            c = col("orange", 3 if (side == -1 and step >= 2) else (2 if side == -1 else 1))
            rear_runner_core[(rx, ry)] = c
    blit_with_outline(img, rear_runner_core, amber_out)

    # 3. Five blunt rays spreading radially from the semicircular headboard
    hb_cx, hb_cy = 15.5, 12.2
    ray_angles_deg = [-70.0, -35.0, 0.0, 35.0, 70.0]
    for deg in ray_angles_deg:
        rad = math.radians(deg)
        ux, uy = math.sin(rad), -math.cos(rad)
        px_v, py_v = math.cos(rad), math.sin(rad)
        ray_core = {}
        for y in range(1, 14):
            for x in range(3, 29):
                dx, dy = x - hb_cx, y - hb_cy
                along = dx * ux + dy * uy
                perp = dx * px_v + dy * py_v
                # Blunt squared-off flat tip at along == 10.2
                if 6.2 <= along <= 10.2 and abs(perp) <= 0.98:
                    # Top-left directional lighting across each ray
                    lit = -0.7 * (perp * px_v + (along - 8.0) * 0.1 * ux) - 0.3 * deg / 70.0
                    if perp < -0.25 or (deg <= 0 and along > 9.0):
                        c = col("orange", 5 if deg <= 0 else 4)
                    elif lit > -0.1:
                        c = col("orange", 4)
                    else:
                        c = col("orange", 3 if deg < 35 else 2)
                    ray_core[(x, y)] = c
        blit_with_outline(img, ray_core, amber_out)

    # 4. Semicircular amber headboard above the cream blanket
    hb_mask = set()
    r_hb = 7.35
    for y in range(4, 14):
        for x in range(7, 25):
            if y <= 12 and math.hypot(x - hb_cx, y - 12.2) <= r_hb:
                hb_mask.add((x, y))
            elif y == 13 and 8 <= x <= 23:
                hb_mask.add((x, y))

    for x, y in hb_mask:
        if is_border_4(hb_mask, x, y) and y < 13:
            set_px(img, x, y, amber_out)
        else:
            dist = math.hypot(x - hb_cx, y - 12.2)
            nx = (x - hb_cx) / r_hb
            if dist > 5.3:
                # Outer arched headboard frame with top-left highlight
                if nx < -0.25:
                    set_px(img, x, y, col("orange", 5 if dist > 6.1 else 4))
                elif nx < 0.25:
                    set_px(img, x, y, col("orange", 4))
                else:
                    set_px(img, x, y, col("orange", 3 if nx < 0.6 else 2))
            elif dist > 4.3:
                # Recessed carved arch groove
                set_px(img, x, y, col("orange", 1 if nx < 0.2 else 2))
            else:
                # Glowing amber sun-core panel on headboard
                set_px(img, x, y, col("yellow", 4) if nx < 0.1 else col("orange", 4))

    # 5. Top plane: cozy mattress, pillow, and quilted cream blanket (y=12..20)
    draw.rectangle([9, 12, 22, 20], fill=col("cream", 2))
    # Headboard cast shadow & tucked sheet recess
    draw.rectangle([9, 12, 22, 12], fill=col("cream", 0))
    draw.rectangle([9, 13, 22, 14], fill=col("cream", 1))

    # Plump cream pillow below headboard
    for y in (13, 14):
        for x in range(11, 21):
            if y == 13 and x in (11, 20):
                continue
            if x <= 14:
                c = col("cream", 6 if y == 13 else 5)
            elif x <= 18:
                c = col("cream", 5 if y == 13 else 4)
            else:
                c = col("cream", 3)
            set_px(img, x, y, c)

    # Turned-down top cuff of cream blanket
    for x in range(9, 23):
        if x in (9, 22):
            c = col("cream", 2)
        elif x <= 15:
            c = col("cream", 6)
        elif x <= 19:
            c = col("cream", 5)
        else:
            c = col("cream", 4)
        set_px(img, x, 15, c)

    # Main draped cream blanket body with soft quilted folds
    for y in range(16, 20):
        for x in range(9, 23):
            if x == 9:
                c = col("cream", 2)
            elif x == 22:
                c = col("cream", 1)
            elif y == 16 and x in (11, 12, 17, 18):
                # Subtle crease just under folded cuff
                c = col("cream", 3)
            elif 10 <= x <= 13:
                c = col("cream", 6 if (x in (11, 12) and y in (17, 18)) else 5)
            elif x in (14, 15):
                # Gentle longitudinal blanket fold valley
                c = col("cream", 4 if y < 19 else 3)
            elif 16 <= x <= 19:
                c = col("cream", 5 if x <= 17 else 4)
            else:
                c = col("cream", 3 if x == 20 else 2)
            set_px(img, x, y, c)

    # Cream blanket outline tuck along front footboard
    draw.line([(9, 20), (22, 20)], fill=col("cream", 0))

    # 6. Amber wooden side rails (3/4 perspective walls) & carved front footboard
    for y in range(12, 26):
        # Left side rail + corner post
        set_px(img, 6, y, amber_out)
        set_px(img, 7, y, col("orange", 5 if y < 17 else (4 if y < 21 else 3)))
        set_px(img, 8, y, amber_out if y == 25 else col("orange", 2 if y < 20 else 3))

        # Right side rail + corner post
        set_px(img, 23, y, amber_out if y == 25 else col("orange", 3 if y < 20 else 2))
        set_px(img, 24, y, col("orange", 3 if y < 18 else 2))
        set_px(img, 25, y, amber_out)

    # Top caps of left & right side rails / front corner finials
    set_px(img, 7, 11, amber_out)
    set_px(img, 8, 11, amber_out)
    set_px(img, 23, 11, amber_out)
    set_px(img, 24, 11, amber_out)
    set_px(img, 7, 20, col("orange", 5))
    set_px(img, 24, 20, col("orange", 4))

    # Carved amber front footboard face (y=21..25, x=9..22)
    for x in range(9, 23):
        # Sunlit top bevel of footboard
        set_px(img, x, 21, col("orange", 5 if x <= 14 else (4 if x <= 19 else 3)))
        # Upper panel rail
        set_px(img, x, 22, col("orange", 3 if x <= 15 else 2))
        # Recessed decorative amber panel
        if 10 <= x <= 21:
            if x == 10 or x <= 14:
                set_px(img, x, 23, col("floorwood", 4))
            elif x <= 18:
                set_px(img, x, 23, col("orange", 2))
            else:
                set_px(img, x, 23, col("orange", 1))
        else:
            set_px(img, x, 23, col("orange", 2))
        # Lower footboard apron
        set_px(img, x, 24, col("orange", 3 if x <= 13 else (2 if x <= 18 else 1)))
        # Bottom dark amber outline of cradle box
        set_px(img, x, 25, amber_out)

    # 7. Rocker struts and curved front runner
    for sx in (8, 9, 22, 23):
        set_px(img, sx, 26, amber_out if sx in (8, 23) else col("orange", 2))
        set_px(img, sx, 27, col("orange", 2))

    front_runner_core = {}
    for x in range(4, 28):
        dx = abs(x - cx)
        if dx < 4.0:
            ry = 28
        elif dx < 7.5:
            ry = 27
        elif dx < 10.5:
            ry = 26
        else:
            ry = 25

        if x <= 8:
            c = col("orange", 5 if x <= 5 else 4)
        elif x <= 16:
            c = col("orange", 4 if x <= 12 else 3)
        elif x <= 23:
            c = col("orange", 2)
        else:
            c = col("orange", 3 if x >= 26 else 2)

        front_runner_core[(x, ry)] = c
        # Slight scroll thickness at upturned runner tips
        if dx >= 10.5:
            front_runner_core[(x, ry - 1)] = col("orange", 5 if x < 16 else 3)

    blit_with_outline(img, front_runner_core, amber_out)

    return img


def make_broad_leaf_mask(p0, p1, p2, max_hw):
    samples = []
    steps = 70
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        tlen = max(1e-6, math.hypot(tx, ty))
        nx, ny = -ty / tlen, tx / tlen
        # Broad ovate leaf profile: slender stem -> wide blade -> pointed tip
        hw = 0.85 * (1.0 - t) + max_hw * (math.sin(math.pi * (t ** 0.78)) ** 0.82)
        if t > 0.92:
            hw *= (1.0 - t) / 0.08
        samples.append((bx, by, nx, ny, max(0.45, hw), t))

    mask = {}
    for y in range(0, 17):
        for x in range(7, 32):
            best_margin = -999.0
            best_info = None
            for bx, by, nx, ny, hw, t in samples:
                d = math.hypot(x - bx, y - by)
                margin = hw - d
                if margin > best_margin:
                    best_margin = margin
                    side = (x - bx) * nx + (y - by) * ny
                    best_info = (side, hw, t, d)
            if best_margin >= 0.0 and best_info is not None:
                mask[(x, y)] = best_info
    return mask


def render_broad_leaf(img, leaf_data, light_bias=0.0):
    mask_pts = set(leaf_data.keys())
    outline_c = col("coolwhite", 0)
    for (x, y), (side, hw, t, d) in leaf_data.items():
        if is_border_4(mask_pts, x, y) and y < 13:
            set_px(img, x, y, outline_c)
            continue

        # Central midrib vein + top-left lit broad leaf blade shading
        if abs(side) <= 0.52 and 0.12 < t < 0.84:
            c = col("white", 6) if t > 0.3 else col("coolwhite", 3)
        else:
            # Top-left illumination check in screen space
            lit = (-0.55 * (x - 19.5) / 10.0 - 0.55 * (y - 7.5) / 6.0) + light_bias
            if side * (-1.0) > 0.15:
                lit += 0.18
            if t < 0.18:
                c = col("coolwhite", 2 if lit < 0 else 3)
            elif lit > 0.28:
                c = col("white", 6)
            elif lit > 0.02:
                c = col("coolwhite", 5)
            elif lit > -0.25:
                c = col("coolwhite", 4)
            else:
                c = col("coolwhite", 3)
        set_px(img, x, y, c)


def draw_wizards_sleeve_planter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Violet ceramic sleeve mask (resting horizontal/angled arm + baggy elbow bend + upward forearm)
    sleeve_mask = set()
    for y in range(13, 30):
        for x in range(2, 27):
            # Segment A: upper arm resting along the floor from left to elbow
            da, ta = dist_to_segment(x, y, 5.2, 19.0, 16.5, 24.4)
            ra = 3.55 + 1.25 * ta
            in_arm = da <= ra

            # Gathered ceramic sleeve end cuff/pleat on far left
            in_end = ((x - 3.8) / 1.9) ** 2 + ((y - 18.8) / 3.7) ** 2 <= 1.0

            # Segment B: draped pointed wizard-robe outer elbow resting on floor
            in_elbow_drape = ((x - 19.8) / 4.4) ** 2 + ((y - 25.8) / 2.5) ** 2 <= 1.0

            # Segment C: upward-turned forearm rising to the gold cuff waist
            dc, tc = dist_to_segment(x, y, 17.4, 24.0, 19.5, 16.5)
            rc = 4.65 + 0.65 * tc
            in_forearm = dc <= rc

            if (in_arm or in_end or in_elbow_drape or in_forearm) and y <= 28:
                sleeve_mask.add((x, y))

    # Carve a crisp inner elbow crook notch so the bend reads unmistakably at 1x
    for (cx_n, cy_n) in ((12, 17), (13, 17), (13, 18)):
        sleeve_mask.discard((cx_n, cy_n))
    sleeve_mask = prune_spurs(sleeve_mask)

    # 2. Grounded contact shadow beneath the resting sleeve arm and elbow
    for x, y in sleeve_mask:
        for sy, shade in ((y + 1, 0), (y + 2, 1)):
            if sy <= 30 and (x, sy) not in sleeve_mask:
                curr = img.getpixel((x, sy))
                if curr[3] == 0 or (shade == 0 and curr == col("asphalt", 1)):
                    set_px(img, x, sy, col("asphalt", shade))

    # 3. Shade the violet ceramic sleeve (ink + concrete + white + warm plum crease accents)
    for x, y in sleeve_mask:
        if is_border_4(sleeve_mask, x, y):
            set_px(img, x, y, col("ink", 0))
            continue

        if x <= 14:
            # Left resting arm cylinder normal
            _, ta = dist_to_segment(x, y, 5.2, 19.0, 16.5, 24.4)
            center_y = 19.0 + ta * (24.4 - 19.0)
            ny = (y - center_y) / 4.2
            nx = (x - 9.0) / 10.0
            light = -0.35 * nx - 0.78 * ny
        else:
            # Elbow & upward forearm cylinder normal
            center_x = 18.5
            nx = (x - center_x) / 5.5
            ny = (y - 22.5) / 6.0
            light = -0.68 * nx - 0.48 * ny

        if x <= 4:
            # Gathered left sleeve end pleat shading
            c = col("ink", 1) if y >= 19 else col("concrete", 1)
        elif light > 0.42:
            c = col("white", 1)
        elif light > 0.16:
            c = col("concrete", 2)
        elif light > -0.10:
            c = col("concrete", 1)
        elif light > -0.36:
            c = col("ink", 2)
        else:
            c = col("ink", 1)
        set_px(img, x, y, c)

    # Sculpted ceramic elbow fold creases & warm plum shadow bounce
    crease_dark = [(13, 19), (14, 20), (15, 21), (16, 22), (17, 23), (14, 18), (15, 19), (16, 19)]
    crease_ridge = [(12, 19), (13, 20), (14, 21), (15, 22), (16, 23)]
    plum_accent = [(18, 26), (19, 26), (20, 26), (21, 26), (9, 23), (10, 24), (11, 24)]
    for px_x, px_y in plum_accent:
        if (px_x, px_y) in sleeve_mask and not is_border_4(sleeve_mask, px_x, px_y):
            set_px(img, px_x, px_y, col("rooftile", 1))
    for px_x, px_y in crease_dark:
        if (px_x, px_y) in sleeve_mask and not is_border_4(sleeve_mask, px_x, px_y):
            set_px(img, px_x, px_y, col("rooftile", 1))
    for px_x, px_y in crease_ridge:
        if (px_x, px_y) in sleeve_mask and not is_border_4(sleeve_mask, px_x, px_y):
            set_px(img, px_x, px_y, col("concrete", 2))

    # Crisp glazed ceramic specular highlights along top-left surfaces
    for px_x, px_y in ((6, 17), (7, 17), (8, 18), (15, 21)):
        set_px(img, px_x, px_y, col("white", 3))
    set_px(img, 9, 18, col("white", 1))
    set_px(img, 16, 22, col("white", 1))

    # 4. Flared gold cuff turned upward around the opening
    cuff_cx = 19.5
    top_cy, top_rx, top_ry = 13.0, 8.2, 3.2
    bot_cy, bot_rx, bot_ry = 16.8, 5.6, 2.1

    cuff_mask = set()
    for y in range(9, 20):
        for x in range(10, 29):
            in_top = ((x - cuff_cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2 <= 1.0
            in_cone = False
            if 13 <= y <= 18:
                t = max(0.0, min(1.0, (y - top_cy) / (bot_cy - top_cy)))
                rx_y = top_rx * (1.0 - t) + bot_rx * t
                ry_y = top_ry * (1.0 - t) + bot_ry * t
                if ((x - cuff_cx) / rx_y) ** 2 + ((y - (top_cy + t * (bot_cy - top_cy))) / (ry_y + 1.2)) ** 2 <= 1.0:
                    if abs(x - cuff_cx) <= rx_y:
                        in_cone = True
            if in_top or in_cone:
                cuff_mask.add((x, y))
    # Decorative wizard-cuff V-notches at bottom gold trim
    for vx in (16, 20, 23):
        cuff_mask.add((vx, 18))
    cuff_mask = prune_spurs(cuff_mask)

    soil_mask = set()
    for y in range(11, 16):
        for x in range(13, 27):
            if ((x - cuff_cx) / 6.1) ** 2 + ((y - 13.0) / 2.05) ** 2 <= 1.0:
                soil_mask.add((x, y))

    def paint_cuff_pixel(x, y):
        if is_border_4(cuff_mask, x, y):
            set_px(img, x, y, col("yellow", 0))
            return
        nx = (x - cuff_cx) / top_rx
        ny = (y - top_cy) / 5.0
        # Top flared gold lip vs exterior gold cuff cone
        is_lip = ((x - cuff_cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2 <= 1.0
        if is_lip:
            lit = -0.65 * nx - 0.45 * ny + 0.15
        else:
            lit = -0.75 * nx - 0.15 * ny
        if lit > 0.46:
            c = col("yellow", 5)
        elif lit > 0.18:
            c = col("yellow", 4)
        elif lit > -0.14:
            c = col("yellow", 3)
        elif lit > -0.44:
            c = col("yellow", 2)
        else:
            c = col("yellow", 1)
        set_px(img, x, y, c)

    for x, y in cuff_mask:
        paint_cuff_pixel(x, y)

    # Dark potting soil visible inside the upturned gold cuff
    for x, y in soil_mask:
        if (x, y - 1) not in soil_mask:
            set_px(img, x, y, col("yellow", 1) if x < 20 else col("soil", 0))
        else:
            c = col("soil", 2 if (x + y) % 3 == 0 and x > 18 else (1 if x > 16 else 0))
            set_px(img, x, y, c)

    # 5. Three broad white leaves fanning upward out of the flared gold cuff
    leaf_center = make_broad_leaf_mask((19.5, 12.6), (19.0, 6.5), (18.8, 1.0), 3.45)
    leaf_left = make_broad_leaf_mask((17.3, 12.9), (13.3, 8.0), (9.0, 5.0), 3.05)
    leaf_right = make_broad_leaf_mask((21.7, 12.9), (26.0, 8.0), (30.0, 7.2), 3.05)

    render_broad_leaf(img, leaf_center, light_bias=0.08)
    # Subtle overlap shadow on center leaf where left & right leaves cross in front
    for (lx, ly) in list(leaf_left.keys()) + list(leaf_right.keys()):
        for sx, sy in ((lx + 1, ly), (lx - 1, ly)):
            if (sx, sy) in leaf_center and sy >= 7 and not is_border_4(set(leaf_center.keys()), sx, sy):
                set_px(img, sx, sy, col("coolwhite", 2))

    render_broad_leaf(img, leaf_left, light_bias=0.14)
    render_broad_leaf(img, leaf_right, light_bias=-0.08)

    # 6. Re-stroke the front upturned lip of the flared gold cuff in front of leaf stems
    for x, y in cuff_mask:
        if y >= 15 and (x, y) not in soil_mask:
            paint_cuff_pixel(x, y)
    for x in range(15, 25):
        if (x, 15) in cuff_mask and (x, 14) in soil_mask:
            set_px(img, x, 15, col("yellow", 4 if x <= 19 else 3))

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected 32x32 size, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in locked palette"
                )


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-comet-washbasin": draw_comet_washbasin(),
        "fa-sunbeam-cradle": draw_sunbeam_cradle(),
        "fa-wizards-sleeve-planter": draw_wizards_sleeve_planter(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()