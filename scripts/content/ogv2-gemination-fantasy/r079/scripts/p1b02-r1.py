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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"Non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_date_bread_stamp_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    cha = PAL["cha"]
    dw = PAL["darkwood"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow on ground under the 3-legged stool
    for y in range(23, 31):
        for x in range(3, 29):
            d_main = ((x - 15.5) / 10.6) ** 2 + ((y - 26.2) / 3.0) ** 2
            d_fl = ((x - 5.6) / 2.6) ** 2 + ((y - 26.2) / 1.4) ** 2
            d_fr = ((x - 25.4) / 2.6) ** 2 + ((y - 26.2) / 1.4) ** 2
            d_fc = ((x - 15.5) / 2.8) ** 2 + ((y - 29.2) / 1.4) ** 2
            if d_main <= 1.0 or d_fl <= 1.0 or d_fr <= 1.0 or d_fc <= 1.0:
                if d_main <= 0.52 or d_fl <= 0.55 or d_fr <= 0.55 or d_fc <= 0.55:
                    put_px(img, x, y, pav[0])
                else:
                    put_px(img, x, y, pav[1])

    # 2. Three dark palmwood legs (left, right, and front-center tripod)
    # Left leg (y=15..26, slightly splayed outward-left)
    for y in range(15, 27):
        t = (y - 15) / 11.0
        cx = 7.4 - 1.8 * t
        x0 = int(round(cx - 1.5))
        if y == 26:
            put_px(img, x0 + 1, y, dw[0])
            put_px(img, x0 + 2, y, dw[0])
        else:
            put_px(img, x0, y, dw[0])
            put_px(img, x0 + 3, y, dw[0])
            if y <= 16:
                c1, c2 = dw[2], dw[1]
            elif y in (18, 21, 24):
                c1, c2 = dw[3], dw[1]  # palmwood fibrous ring
            elif y in (19, 22):
                c1, c2 = dw[5], dw[2]  # lit palmwood highlight
            else:
                c1, c2 = dw[4], dw[2]
            put_px(img, x0 + 1, y, c1)
            put_px(img, x0 + 2, y, c2)

    # Right leg (y=15..26, slightly splayed outward-right)
    for y in range(15, 27):
        t = (y - 15) / 11.0
        cx = 23.6 + 1.8 * t
        x0 = int(round(cx - 1.5))
        if y == 26:
            put_px(img, x0 + 1, y, dw[0])
            put_px(img, x0 + 2, y, dw[0])
        else:
            put_px(img, x0, y, dw[0])
            put_px(img, x0 + 3, y, dw[0])
            if y <= 16:
                c1, c2 = dw[2], dw[1]
            elif y in (18, 21, 24):
                c1, c2 = dw[2], dw[1]
            elif y in (19, 22):
                c1, c2 = dw[4], dw[2]
            else:
                c1, c2 = dw[3], dw[2]
            put_px(img, x0 + 1, y, c1)
            put_px(img, x0 + 2, y, c2)

    # Front-center leg (y=18..29)
    for y in range(18, 30):
        if y == 29:
            put_px(img, 15, y, dw[0])
            put_px(img, 16, y, dw[0])
        else:
            put_px(img, 14, y, dw[0])
            put_px(img, 17, y, dw[0])
            if y <= 20:
                c1, c2 = dw[2], dw[1]
            elif y in (22, 25, 27):
                c1, c2 = dw[3], dw[2]
            elif y in (21, 24):
                c1, c2 = dw[5], dw[3]
            else:
                c1, c2 = dw[4], dw[2]
            put_px(img, 15, y, c1)
            put_px(img, 16, y, c2)

    # 3. Six-lobed cushion shaped like a date bun (3/4 top-down extruded volume)
    cx_bun, cy_top = 15.5, 8.3
    rx_bun, ry_bun = 12.6, 5.9
    thickness = 5.4

    def lobe_radius(theta):
        # 6 peaks at 0, 60, 120, 180, 240, 300 deg; 6 notches at 30, 90, 150, 210, 270, 330 deg
        return 0.89 + 0.135 * math.cos(6.0 * theta)

    cushion_mask = {}
    for y in range(1, 22):
        for x in range(1, 31):
            best_layer = None
            # Check vertical slices from top plane (s=0) to bottom underside (s=1)
            for step in range(23):
                s = step / 22.0
                cy_s = cy_top + thickness * s
                # Plump bun belly profile: slightly fuller at mid-height, tucked at underside
                scale = 0.92 + 0.10 * math.sin(s * math.pi) - 0.05 * (s ** 2)
                nx = (x - cx_bun) / (rx_bun * scale)
                ny = (y - cy_s) / (ry_bun * scale)
                r = math.hypot(nx, ny)
                theta = math.atan2(ny, nx)
                rl = lobe_radius(theta)
                if r <= rl:
                    if best_layer is None or s < best_layer[0]:
                        best_layer = (s, r / rl, theta, nx, ny)
            if best_layer is not None:
                cushion_mask[(x, y)] = best_layer

    # Render cushion base shading & outline
    for (x, y), (s, rnorm, theta, nx, ny) in cushion_mask.items():
        is_outline = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in cushion_mask:
                is_outline = True
                break
        if is_outline:
            put_px(img, x, y, cha[0])
            continue

        # Lobe dome factor: 0 on the 6 seam rays, 1 along the middle of each lobe
        lobe_arch = abs(math.sin(3.0 * (theta - math.pi / 6.0)))
        # Directional top-left light
        dir_light = -0.58 * nx - 0.68 * ny

        if s <= 0.08:
            # Top plane of the date bun
            dome = (1.0 - (rnorm ** 2) * 0.45) * 0.35 + lobe_arch * 0.32
            val = 0.46 + 0.36 * dir_light + dome
            if val > 0.96 and rnorm > 0.28:
                col = cha[7]
            elif val > 0.80:
                col = cha[6]
            elif val > 0.63:
                col = cha[5]
            elif val > 0.46:
                col = cha[4]
            else:
                col = cha[3]
        else:
            # Plump scalloped front/side cushion wall
            wall_light = -0.50 * nx + 0.28 * lobe_arch - 0.55 * s
            if wall_light > 0.12:
                col = cha[6]
            elif wall_light > -0.06:
                col = cha[5]
            elif wall_light > -0.24:
                col = cha[4]
            elif wall_light > -0.42:
                col = cha[3]
            elif s < 0.85:
                col = cha[2]
            else:
                col = cha[1]
        put_px(img, x, y, col)

    def is_interior_cushion(px_x, px_y):
        if (px_x, px_y) not in cushion_mask:
            return False
        for ddx, ddy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (px_x + ddx, px_y + ddy) not in cushion_mask:
                return False
        return True

    # 4. Six deep radial seams from brown center to scalloped edge + front wall creases
    seam_angles = [math.radians(a) for a in (30, 90, 150, 210, 270, 330)]
    for deg, ang in zip((30, 90, 150, 210, 270, 330), seam_angles):
        last_pt = None
        for i in range(8, 28):
            rad_frac = i / 33.5
            sx = int(round(cx_bun + rx_bun * rad_frac * math.cos(ang)))
            sy = int(round(cy_top + ry_bun * rad_frac * math.sin(ang)))
            if (sx, sy) == last_pt:
                continue
            last_pt = (sx, sy)
            if is_interior_cushion(sx, sy):
                seam_col = cha[1] if deg in (30, 90, 330) else cha[2]
                put_px(img, sx, sy, seam_col)
                # Subtle catch-light / bevel adjacent to deep seam
                if deg in (90, 270) and is_interior_cushion(sx + 1, sy):
                    put_px(img, sx + 1, sy, cha[6] if sy < 9 else cha[5])
                elif deg in (150, 330) and is_interior_cushion(sx, sy + 1) and sy < 11:
                    put_px(img, sx, sy + 1, cha[6])

        # Vertical crease continuation down the plump front wall for front-visible notches
        if deg in (30, 90, 150):
            nx_end = int(round(cx_bun + rx_bun * 0.76 * math.cos(ang)))
            ny_start = int(round(cy_top + ry_bun * 0.76 * math.sin(ang)))
            for vy in range(ny_start, 20):
                if is_interior_cushion(nx_end, vy):
                    put_px(img, nx_end, vy, cha[1] if deg != 150 else cha[2])
                    if deg == 90 and is_interior_cushion(nx_end + 1, vy):
                        put_px(img, nx_end + 1, vy, cha[4] if vy < 17 else cha[3])

    # 5. Stamped dark date-brown center medallion on top plane
    for y in range(5, 12):
        for x in range(11, 21):
            rc = math.hypot((x - cx_bun) / 3.4, (y - cy_top) / 2.0)
            if rc <= 1.0 and is_interior_cushion(x, y):
                if rc > 0.72:
                    # Recessed stamp rim (shadowed top-left, lit bottom-right)
                    if (x - cx_bun) + (y - cy_top) < 0:
                        put_px(img, x, y, cha[1])
                    else:
                        put_px(img, x, y, cha[3])
                else:
                    put_px(img, x, y, cha[1])

    # Stamped date-bun rosette details inside the brown center
    put_px(img, 15, 8, cha[0])
    put_px(img, 16, 8, cha[0])
    for sx, sy in ((14, 8), (17, 8), (15, 7), (16, 9)):
        if is_interior_cushion(sx, sy):
            put_px(img, sx, sy, cha[4])

    return img


def draw_sand_sunk_copper_tuba():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    aka = PAL["aka"]
    yel = PAL["yellow"]
    crm = PAL["cream"]
    soil = PAL["soil"]

    # 1. Sculpted desert sand mound base (kept below y=20 inside U-gap x=20..24 so gap stays clear)
    def sand_top_y(x):
        # Slightly lower horizon across x=19..25 so the U-tubing gap above is wide open
        dip = 1.2 * math.exp(-((x - 22.0) / 3.2) ** 2)
        wave = 0.7 * math.sin(x * 0.35 + 0.6)
        edge_drop = 3.6 * (((x - 15.5) / 14.5) ** 2)
        return 19.3 + dip + wave + edge_drop

    def sand_bot_y(x):
        edge_rise = 4.2 * (((x - 15.5) / 14.5) ** 2)
        return 30.2 - edge_rise

    sand_mask = set()
    for x in range(1, 31):
        yt = sand_top_y(x)
        yb = sand_bot_y(x)
        for y in range(int(math.ceil(yt)), int(math.floor(yb)) + 1):
            if 0 <= y < 32:
                sand_mask.add((x, y))

    for (x, y) in sand_mask:
        is_top = (x, y - 1) not in sand_mask
        is_bot = (x, y + 1) not in sand_mask
        is_side = (x - 1, y) not in sand_mask or (x + 1, y) not in sand_mask

        if is_bot:
            put_px(img, x, y, soil[0] if x > 10 else soil[1])
        elif is_top or is_side:
            put_px(img, x, y, crm[1] if x > 18 else crm[2])
        else:
            # Wind-rippled desert sand lit from top-left, with tuba shadow toward center-right
            ripple = math.sin(x * 0.55 + y * 1.15) * 0.14
            val = 0.72 - 0.022 * (x - 6) - 0.045 * (y - 20) + ripple
            # Cast shadow from sunken tuba body
            if 9 <= x <= 28 and 21 <= y <= 27:
                val -= 0.18
            if val > 0.68:
                col = crm[6]
            elif val > 0.54:
                col = crm[5]
            elif val > 0.40:
                col = crm[4]
            elif val > 0.25:
                col = crm[3]
            elif val > 0.10:
                col = crm[2]
            else:
                col = crm[1]
            put_px(img, x, y, col)

    # 2. Exposed U-shaped copper tubing on right with clear transparent gap inside (x=20..24, y=10..19)
    u_pts = []
    # Left leg rising slightly tilted from sand (17.2, 22.0) to (18.1, 11.2)
    for i in range(36):
        t = i / 35.0
        px = 17.2 + 0.9 * t
        py = 22.0 - 10.8 * t
        u_pts.append((px, py))
    # Top 180-deg semicircular arch around (22.55, 11.6) from left leg to right leg
    arc_cx, arc_cy, arc_r = 22.55, 11.6, 4.47
    start_a = math.atan2(11.2 - arc_cy, 18.1 - arc_cx)
    end_a = math.atan2(12.0 - arc_cy, 27.0 - arc_cx)  # ~0.09 rad
    # Sweep clockwise in screen coords (through -pi/2 at top y ~ 7.1)
    if start_a > 0:
        start_a -= 2.0 * math.pi
    for i in range(1, 45):
        t = i / 45.0
        a = start_a + (end_a - start_a) * t
        u_pts.append((arc_cx + arc_r * math.cos(a), arc_cy + arc_r * math.sin(a)))
    # Right leg descending from (27.0, 12.0) into sand (26.1, 22.8)
    for i in range(36):
        t = i / 35.0
        px = 27.0 - 0.9 * t
        py = 12.0 + 10.8 * t
        u_pts.append((px, py))

    utube_mask = {}
    r_tube = 1.92
    for y in range(5, 24):
        for x in range(14, 31):
            best_d = 999.0
            best_vec = (0.0, 0.0)
            for (cx_p, cy_p) in u_pts:
                dx = x - cx_p
                dy = y - cy_p
                d = math.hypot(dx, dy)
                if d < best_d:
                    best_d = d
                    best_vec = (dx, dy)
            if best_d <= r_tube:
                utube_mask[(x, y)] = (best_d, best_vec[0], best_vec[1])

    for (x, y), (d, dx, dy) in utube_mask.items():
        is_edge = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in utube_mask:
                is_edge = True
                break
        if is_edge:
            put_px(img, x, y, aka[0])
        else:
            # Cylindrical top-left metallic highlight across the copper tubing
            lit = (-0.72 * dx - 0.70 * dy) / max(0.35, r_tube)
            if lit > 0.42 and y <= 11:
                col = aka[7]
            elif lit > 0.15:
                col = aka[6]
            elif lit > -0.15:
                col = aka[5]
            elif lit > -0.45:
                col = aka[4]
            else:
                col = aka[2]
            put_px(img, x, y, col)

    # Brass slide ferrule collars on the two legs of the U-tubing (at y=15, leaving gap untouched)
    for fx_start in (16, 25):
        put_px(img, fx_start, 15, yel[0])
        put_px(img, fx_start + 1, 15, yel[5])
        put_px(img, fx_start + 2, 15, yel[3])
        put_px(img, fx_start + 3, 15, yel[0])

    # 3. Middle copper valve casing & 3 brass piston buttons tucked beside the bell (x=13..16)
    for y in range(14, 21):
        for x in range(13, 17):
            if y == 14 or y == 20:
                put_px(img, x, y, aka[0])
            elif x == 16:
                put_px(img, x, y, aka[2])
            elif x == 14:
                put_px(img, x, y, aka[5])
            else:
                put_px(img, x, y, aka[4])

    # Three tiny gleaming brass valve caps stepping diagonally
    for vx, vy in ((13, 12), (14, 13), (15, 14)):
        put_px(img, vx, vy, yel[5])
        put_px(img, vx + 1, vy, yel[2])
        put_px(img, vx, vy + 1, yel[3])

    # 4. Large flared copper bell facing upward (tilted ~10 deg in the sand)
    bell_cx, bell_cy = 9.2, 6.8
    bell_rx, bell_ry = 7.0, 3.9
    tilt = math.radians(9.0)
    cos_t, sin_t = math.cos(tilt), math.sin(tilt)

    # 4a. Exterior conical bell stack tapering down into the sand (y=7..23)
    cone_mask = {}
    for y in range(7, 24):
        t = (y - 6.8) / 16.2
        cx_y = 9.2 + 2.1 * t
        flare = max(0.0, 1.0 - t / 0.56)
        hw = 2.95 + 4.05 * (flare ** 2.15)
        for x in range(1, 20):
            u = (x - cx_y) / hw
            if abs(u) <= 1.0:
                cone_mask[(x, y)] = (u, t)

    for (x, y), (u, t) in cone_mask.items():
        is_side_edge = (x - 1, y) not in cone_mask or (x + 1, y) not in cone_mask
        is_bot_edge = (x, y + 1) not in cone_mask
        if is_side_edge or is_bot_edge:
            put_px(img, x, y, aka[0])
        else:
            if -0.52 <= u <= -0.20:
                col = aka[7] if t < 0.36 else aka[6]
            elif -0.82 <= u < -0.52:
                col = aka[5]
            elif u < -0.82:
                col = aka[3]
            elif -0.20 < u <= 0.16:
                col = aka[5]
            elif 0.16 < u <= 0.48:
                col = aka[4]
            elif 0.48 < u <= 0.76:
                col = aka[2]
            else:
                col = aka[1]
            put_px(img, x, y, col)

    # 4b. Upward-facing flared bell top plane & deep bore opening
    bell_top = {}
    for y in range(2, 13):
        for x in range(1, 18):
            dx = x - bell_cx
            dy = y - bell_cy
            rx_loc = (dx * cos_t + dy * sin_t) / bell_rx
            ry_loc = (-dx * sin_t + dy * cos_t) / bell_ry
            r_ell = math.hypot(rx_loc, ry_loc)
            if r_ell <= 1.0:
                bell_top[(x, y)] = (r_ell, rx_loc, ry_loc)

    for (x, y), (r_ell, rx_loc, ry_loc) in bell_top.items():
        is_rim_edge = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in bell_top:
                is_rim_edge = True
                break

        if is_rim_edge:
            # Dark copper outline around upper rim and crisp dark lip line along front edge
            put_px(img, x, y, aka[0])
        elif r_ell >= 0.73:
            # Gleaming rolled copper bell rim
            rim_lit = -0.6 * rx_loc - 0.5 * ry_loc
            if rim_lit > -0.1:
                put_px(img, x, y, aka[7])
            elif rim_lit > -0.45:
                put_px(img, x, y, aka[6])
            else:
                put_px(img, x, y, aka[5])
        else:
            # Inner upward-facing flared throat (dark center bore + opposite wall bounce reflection)
            r_bore = math.hypot(rx_loc - 0.08, ry_loc - 0.16)
            if r_bore <= 0.23:
                put_px(img, x, y, aka[0])
            elif r_bore <= 0.38:
                put_px(img, x, y, aka[1])
            else:
                # Top-left light enters upward-facing bell: inner top-left is shaded, inner bottom-right gleams
                inner_bounce = 0.65 * rx_loc + 0.55 * ry_loc
                if inner_bounce > 0.28:
                    put_px(img, x, y, aka[6])
                elif inner_bounce > 0.06:
                    put_px(img, x, y, aka[5])
                elif inner_bounce > -0.18:
                    put_px(img, x, y, aka[4])
                elif inner_bounce > -0.38:
                    put_px(img, x, y, aka[3])
                else:
                    put_px(img, x, y, aka[2])

    # 5. Foreground banked sand ridges overlapping the sunken base of the bell & U-tubing legs
    burial_ridges = [
        # Sand lip banked over submerged base of bell stack (x=8..16, y=22..25)
        (8, 22, soil[1]), (9, 22, soil[1]), (10, 23, soil[1]), (11, 23, soil[1]),
        (12, 23, soil[1]), (13, 22, soil[1]), (14, 22, soil[1]), (15, 21, soil[1]),
        (8, 23, crm[5]), (9, 23, crm[6]), (10, 24, crm[5]), (11, 24, crm[5]),
        (12, 24, crm[4]), (13, 23, crm[4]), (14, 23, crm[3]), (15, 22, crm[3]),
        (9, 24, crm[4]), (10, 25, crm[4]), (11, 25, crm[3]), (12, 25, crm[3]), (13, 24, crm[2]),
        # Sand lip banked over left leg of U-tubing (x=16..19, y=21..23)
        (16, 21, soil[1]), (17, 21, soil[1]), (18, 21, soil[1]), (19, 21, soil[1]),
        (16, 22, crm[4]), (17, 22, crm[4]), (18, 22, crm[3]), (19, 22, crm[3]),
        (16, 23, crm[3]), (17, 23, crm[3]), (18, 23, crm[2]),
        # Sand lip banked over right leg of U-tubing (x=24..28, y=22..24)
        (25, 22, soil[1]), (26, 22, soil[1]), (27, 22, soil[1]), (28, 22, soil[1]),
        (24, 23, crm[3]), (25, 23, crm[3]), (26, 23, crm[2]), (27, 23, crm[2]), (28, 23, crm[1]),
        (25, 24, crm[2]), (26, 24, crm[2]), (27, 24, crm[1]),
    ]
    for bx, by, bcol in burial_ridges:
        put_px(img, bx, by, bcol)

    return img


def draw_oasis_pigeon_pea_basket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cha = PAL["cha"]
    red = PAL["red"]
    crm = PAL["cream"]
    strw = PAL["straw"]
    moss = PAL["moss"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the low harvest basket
    for y in range(25, 30):
        for x in range(5, 27):
            d = ((x - 15.5) / 10.4) ** 2 + ((y - 27.2) / 2.2) ** 2
            if d <= 1.0:
                put_px(img, x, y, pav[0] if d <= 0.56 else pav[1])

    # 2. Low woven harvest basket bowl (front & side woven palm/reed face, y=10..27)
    bowl_mask = {}
    for y in range(10, 28):
        t = max(0.0, (y - 10.2) / 16.8)
        hw = 13.3 * math.sqrt(max(0.0, 1.0 - 0.78 * (t ** 1.88)))
        for x in range(2, 30):
            if abs(x - 15.5) <= hw:
                bowl_mask[(x, y)] = (x - 15.5) / max(1.0, hw)

    for (x, y), u in bowl_mask.items():
        is_edge = (
            (x - 1, y) not in bowl_mask
            or (x + 1, y) not in bowl_mask
            or (x, y + 1) not in bowl_mask
        )
        if is_edge and y >= 11:
            put_px(img, x, y, cha[0])
        else:
            # Staggered plaited basket weave texture
            course = (y - 11) // 2
            row_in_course = (y - 11) % 2
            plait = (x + (course % 2) * 2) % 4

            # Lit from top-left, darker toward right & bottom
            shade = 5.4 - 1.5 * u - 1.6 * ((y - 11) / 16.0)
            if plait == 0:
                shade -= 1.5  # vertical plait gap
            elif row_in_course == 1 and plait in (1, 3):
                shade -= 0.9  # horizontal reed shadow
            elif row_in_course == 0 and plait in (1, 2):
                shade += 0.7  # raised reed crown

            idx = max(1, min(6, int(round(shade))))
            put_px(img, x, y, cha[idx])

    # 3. Dark basket interior hollow + Back half of braided red rim
    rim_cx, rim_cy = 15.5, 10.2
    for y in range(4, 17):
        for x in range(2, 30):
            r_in = math.hypot((x - rim_cx) / 11.1, (y - rim_cy) / 4.2)
            if r_in <= 1.0:
                put_px(img, x, y, strw[0])

    # Back arc of the red rim (y <= 11)
    back_rim = {}
    for y in range(4, 12):
        for x in range(2, 30):
            r_out = math.hypot((x - rim_cx) / 13.5, (y - rim_cy) / 5.6)
            r_in = math.hypot((x - rim_cx) / 10.8, (y - rim_cy) / 3.9)
            if r_out <= 1.0 and r_in >= 0.95:
                back_rim[(x, y)] = (x - rim_cx) / 13.5

    for (x, y), u in back_rim.items():
        is_top_out = (x, y - 1) not in back_rim and y <= 9
        is_side_out = ((x - 1, y) not in back_rim and x < 6) or ((x + 1, y) not in back_rim and x > 25)
        if is_top_out or is_side_out:
            put_px(img, x, y, red[0])
        else:
            wrap = (x + y) % 3
            base = 4.6 - 1.3 * u - (0.8 if wrap == 0 else 0.0)
            idx = max(1, min(5, int(round(base))))
            put_px(img, x, y, red[idx])

    # 4. Fat pale chickpea pods heaped inside the basket
    def draw_fat_pale_pod(x1, y1, x2, y2, radius):
        pod_px = {}
        min_x = max(3, int(min(x1, x2) - radius - 2))
        max_x = min(28, int(max(x1, x2) + radius + 2))
        min_y = max(4, int(min(y1, y2) - radius - 2))
        max_y = min(16, int(max(y1, y2) + radius + 2))
        vx, vy = x2 - x1, y2 - y1
        seg_len2 = max(0.001, vx * vx + vy * vy)

        for py in range(min_y, max_y + 1):
            for px in range(min_x, max_x + 1):
                t = ((px - x1) * vx + (py - y1) * vy) / seg_len2
                if -0.06 <= t <= 1.06:
                    tc = max(0.0, min(1.0, t))
                    proj_x = x1 + tc * vx
                    proj_y = y1 + tc * vy
                    # Plump two-pea pod profile tapering cleanly at tips
                    swell = math.sin(math.pi * tc) * (0.94 - 0.12 * math.cos(4.0 * math.pi * tc))
                    r_loc = max(0.55, radius * swell)
                    dx = px - proj_x
                    dy = py - proj_y
                    d = math.hypot(dx, dy)
                    if d <= r_loc:
                        pod_px[(px, py)] = (dx / max(0.5, r_loc), dy / max(0.5, r_loc), tc)

        for (px, py), (nx, ny, tc) in pod_px.items():
            is_border = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if (px + ox, py + oy) not in pod_px:
                    is_border = True
                    break
            if is_border:
                # Pale pod outline using dark shades of cream/straw ramp
                if nx + ny > 0.25:
                    put_px(img, px, py, crm[0])
                else:
                    put_px(img, px, py, crm[1])
            else:
                lit = -0.62 * nx - 0.72 * ny
                if lit > 0.25:
                    put_px(img, px, py, crm[6])
                elif lit > -0.08:
                    put_px(img, px, py, crm[5])
                elif lit > -0.38:
                    put_px(img, px, py, crm[4])
                else:
                    put_px(img, px, py, crm[3])

        # Tiny calyx stem accent on one tip
        sx, sy = int(round(x1)), int(round(y1))
        if (sx, sy) in pod_px:
            put_px(img, sx, sy, moss[2])

    # Layer plump pale pods from back to front for a full, readable heap
    pods = [
        (6.0, 8.2, 12.2, 6.2, 2.25),
        (19.0, 6.2, 25.0, 8.5, 2.25),
        (11.8, 6.0, 19.2, 5.8, 2.35),
        (4.8, 11.2, 11.2, 8.8, 2.35),
        (20.0, 8.8, 26.2, 11.4, 2.35),
        (10.5, 9.2, 17.8, 8.2, 2.45),
        (15.2, 10.6, 22.4, 9.8, 2.40),
        (6.2, 13.0, 13.4, 11.4, 2.40),
        (18.0, 13.2, 25.2, 11.8, 2.40),
        (11.8, 12.4, 19.2, 12.6, 2.45),
    ]
    for p in pods:
        draw_fat_pale_pod(*p)

    # 5. Near half of the thick braided red rim wrapping around the front of the pods
    near_rim = {}
    for y in range(10, 18):
        for x in range(2, 30):
            ang = math.atan2((y - rim_cy) / 5.8, (x - rim_cx) / 13.5)
            if -0.12 <= ang <= math.pi + 0.12:
                r_out = math.hypot((x - rim_cx) / 13.5, (y - rim_cy) / 6.0)
                r_in = math.hypot((x - rim_cx) / 10.9, (y - rim_cy) / 3.95)
                if r_out <= 1.0 and r_in >= 0.96:
                    near_rim[(x, y)] = ((x - rim_cx) / 13.5, r_out, r_in)

    # Cast 1px overhang shadow from near red rim onto the woven basket wall right below
    for (x, y) in near_rim:
        if (x, y + 1) not in near_rim and (x, y + 1) in bowl_mask:
            if abs(x - 15.5) < 12.2:
                put_px(img, x, y + 1, cha[1] if x > 14 else cha[2])

    for (x, y), (u, r_out, r_in) in near_rim.items():
        is_bot_edge = (x, y + 1) not in near_rim
        is_top_lip = (x, y - 1) not in near_rim and y >= 12
        is_outer_side = (x - 1, y) not in near_rim or (x + 1, y) not in near_rim
        if is_bot_edge or is_outer_side:
            put_px(img, x, y, red[0])
        elif is_top_lip:
            put_px(img, x, y, red[1] if u < 0.2 else red[0])
        else:
            wrap = (x - y) % 3
            val = 4.8 - 1.35 * u - (0.95 if wrap == 0 else 0.0)
            idx = max(1, min(5, int(round(val))))
            put_px(img, x, y, red[idx])

    # 6. Hero focal detail: One broad split pod laid across the near rim showing two round peas
    # Drop shadow cast onto the near red rim and upper woven basket wall
    for sx in range(10, 22):
        sy = 21 if 12 <= sx <= 19 else 20
        cur = img.getpixel((sx, sy))
        if cur[3] == 255:
            if cur in red:
                put_px(img, sx, sy, red[0])
            else:
                put_px(img, sx, sy, cha[1])
    put_px(img, 23, 18, red[0])

    # Pixel-exact broad split pod shell & dark split cavity (x=7..23, y=13..20)
    O = strw[0]   # crisp dark pod outline
    H = crm[6]    # sunlit pale pod shell highlight
    L = crm[5]    # light pale pod shell
    M = crm[4]    # mid cream pod shell
    S = crm[3]    # shaded lower pod shell
    D = crm[2]    # deep shaded right pod shell
    C = moss[0]   # dark split pod interior hollow

    pod_rows = {
        13: (12, [O, O, O, O, O, O, O, O]),
        14: (10, [O, O, H, H, H, L, L, L, M, M, O, O]),
        15: (8,  [moss[2], O, L, M, C, C, C, C, C, C, C, C, C, C, S, O]),
        16: (7,  [moss[1], O, H, M, C, C, C, C, C, C, C, C, C, C, C, S, O]),
        17: (8,  [O, M, C, C, C, C, C, C, C, C, C, C, C, C, D, O]),
        18: (9,  [O, M, S, C, C, C, C, C, C, C, C, C, C, D, O]),
        19: (10, [O, O, M, M, S, S, S, D, D, D, O, O]),
        20: (12, [O, O, O, O, O, O, O, O]),
    }
    for py, (start_x, cols) in pod_rows.items():
        for offset, col in enumerate(cols):
            put_px(img, start_x + offset, py, col)

    # Two distinct round 4x4 peas nestled side-by-side inside the dark split cavity
    def draw_round_pea(x0, y0):
        # 12-pixel round circle inside 4x4 box (corners remain dark cavity C)
        pea_map = [
            (1, 0, moss[5]), (2, 0, moss[4]),
            (0, 1, moss[5]), (1, 1, crm[6]),  (2, 1, moss[4]), (3, 1, moss[3]),
            (0, 2, moss[4]), (1, 2, moss[4]), (2, 2, moss[3]), (3, 2, moss[2]),
            (1, 3, moss[3]), (2, 3, moss[2]),
        ]
        for dx, dy, pcol in pea_map:
            put_px(img, x0 + dx, y0 + dy, pcol)

    draw_round_pea(12, 15)  # Left round pea (x=12..15, y=15..18)
    draw_round_pea(17, 15)  # Right round pea (x=17..20, y=15..18), separated by x=16 dark gap

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-date-bread-stamp-stool": draw_date_bread_stamp_stool(),
        "fa-sand-sunk-copper-tuba": draw_sand_sunk_copper_tuba(),
        "fa-oasis-pigeon-pea-basket": draw_oasis_pigeon_pea_basket(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()