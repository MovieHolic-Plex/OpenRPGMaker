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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def dist_point_to_segment(px, py, x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    len_sq = dx * dx + dy * dy
    if len_sq == 0.0:
        return math.hypot(px - x1, py - y1), 0.0
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / len_sq))
    proj_x = x1 + t * dx
    proj_y = y1 + t * dy
    return math.hypot(px - proj_x, py - proj_y), t


def in_rotated_ellipse(px, py, cx, cy, rx, ry, angle_rad):
    dx = px - cx
    dy = py - cy
    ca = math.cos(angle_rad)
    sa = math.sin(angle_rad)
    u = dx * ca + dy * sa
    v = -dx * sa + dy * ca
    return (u * u) / (rx * rx) + (v * v) / (ry * ry)


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is empty")


def draw_water_skin():
    """Draw fa-desert-water-skin: smooth plump teardrop russet leather bag lying on its side,
    tied neck leaning sideways with wooden stopper, thick cream stitched front seam,
    and buckled brown leather carrying strap; no leg stubs."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    brick = PAL["brick"]
    cream = PAL["cream"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    soil = PAL["soil"]

    # 1. Compute smooth plump teardrop/pear leather body footprint (x = 7..29)
    body_mask = [[False] * 32 for _ in range(32)]
    col_bounds = {}
    for x in range(7, 30):
        u = (x - 7.0) / 22.4
        half_h = 2.35 * ((1.0 - u) ** 3) + 20.5 * (u ** 0.78) * ((1.0 - u) ** 0.52)
        cy = 14.75 - 1.05 * u
        y_top_f = cy - 1.04 * half_h
        y_bot_f = cy + 0.94 * half_h
        y_seam_f = cy + 0.42 * max(0.0, half_h - 2.2)
        y0 = int(math.ceil(y_top_f - 0.35))
        y1 = int(math.floor(y_bot_f + 0.35))
        col_bounds[x] = (y_top_f, y_bot_f, y_seam_f, cy, half_h, y0, y1)
        for y in range(max(0, y0), min(32, y1 + 1)):
            body_mask[y][x] = True

    # Soft opaque ground contact shadow directly under the heavy slumped belly
    for x in range(9, 29):
        _, _, _, _, _, _, y1 = col_bounds[x]
        if 11 <= x <= 27:
            put_px(img, x, y1 + 1, soil[0])
        else:
            put_px(img, x, y1 + 1, soil[1])

    # 2. Shade plump russet leather body (3/4 top dome + shaded lower front belly)
    for x in range(7, 30):
        y_top_f, y_bot_f, y_seam_f, cy, half_h, y0, y1 = col_bounds[x]
        u = (x - 7.0) / 22.4
        for y in range(y0, y1 + 1):
            if not body_mask[y][x]:
                continue
            # Check outer silhouette outline (left side at x==7 joins the tied neck)
            is_outline = False
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y - 1), (x, y + 1)):
                if nx < 7:
                    continue
                if nx < 0 or nx >= 32 or ny < 0 or ny >= 32 or not body_mask[ny][nx]:
                    is_outline = True
                    break
            if is_outline:
                put_px(img, x, y, brick[0])
                continue

            if y < y_seam_f - 1.0:
                # Upper 3/4 top plane: plump water-filled leather dome lit from top-left
                span = max(1.0, (y_seam_f - 1.0) - y_top_f)
                vy = ((y - y_top_f) / span) * 2.0 - 1.0  # -1 at top rim, +1 near seam
                vx = (u - 0.56) * 1.45
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, vx * vx * 0.55 + vy * vy * 0.65)))
                # Light vector from top-left (-0.52, -0.62, 0.59)
                ndotl = -0.52 * vx - 0.62 * vy + 0.59 * nz

                if ndotl > 0.78 and 13 <= x <= 22 and y <= y_top_f + 4.2:
                    col = brick[6]
                elif ndotl > 0.60:
                    col = brick[5]
                elif ndotl > 0.40:
                    col = brick[4]
                elif ndotl > 0.22:
                    col = brick[3]
                else:
                    col = brick[2]

                # Subtle gathered leather pleats radiating from the tied neck
                if 9 <= x <= 12 and y in (13, 15):
                    col = brick[3] if y == 13 else brick[2]
                put_px(img, x, y, col)
            else:
                # Lower front face beneath the front seam showing depth & fullness
                lower_span = max(1.0, y_bot_f - (y_seam_f + 1.0))
                ly = (y - (y_seam_f + 1.0)) / lower_span
                if ly < 0.25:
                    # Crease shadow directly under the overhanging cream seam
                    col = brick[2] if x < 18 else brick[1]
                elif ly < 0.68:
                    # Plump bulging lower front wall catching subtle mid-russet bounce
                    if x < 16:
                        col = brick[4]
                    elif x < 23:
                        col = brick[3]
                    else:
                        col = brick[2]
                else:
                    # Deep underside shadow rolling into bottom outline
                    col = brick[1]
                put_px(img, x, y, col)

    # 3. Thick cream stitched welt/seam curving around the front edge
    for x in range(8, 30):
        _, _, y_seam_f, _, _, y0, y1 = col_bounds[x]
        ys = int(round(y_seam_f))
        if x == 29:
            # Wrap seam neatly around the rounded tail tip
            put_px(img, 29, ys - 1, cream[0])
            put_px(img, 29, ys, cream[2])
            put_px(img, 29, ys + 1, cream[0])
            continue

        # Top ridge of thick cream welt
        if y0 < ys - 1 < y1:
            ridge = cream[5] if x < 19 else (cream[4] if x < 25 else cream[3])
            put_px(img, x, ys - 1, ridge)

        # Center stitch line: distinct alternating saddle-stitches
        if y0 < ys < y1:
            if x % 2 == 0:
                stitch = cream[6] if x < 20 else cream[5]
            else:
                stitch = cream[2] if x < 21 else cream[1]
            put_px(img, x, ys, stitch)

        # Shaded lower edge of the thick welt
        if y0 < ys + 1 < y1:
            under = cream[2] if x < 17 else (cream[1] if x < 24 else cream[0])
            put_px(img, x, ys + 1, under)

    # 4. Carrying strap loop resting on the sand in front (drawn with clean gap below belly)
    # Cubic Bezier from neck ring (6.8, 18.2) curving across foreground sand to tail ring (28.5, 15.2)
    p0 = (6.8, 18.2)
    p1 = (8.0, 29.6)
    p2 = (27.4, 30.4)
    p3 = (28.5, 15.2)
    strap_pts = []
    steps = 64
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        sx = (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * p1[0] + 3 * mt * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        sy = (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * p1[1] + 3 * mt * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        strap_pts.append((sx, sy))

    strap_core = set()
    for sx, sy in strap_pts:
        strap_core.add((int(round(sx)), int(round(sy))))

    # Ground contact shadow under front resting portion of strap
    for sx, sy in strap_core:
        if sy >= 25 and (sx, sy + 1) not in strap_core and (sx, sy + 2) not in strap_core:
            if img.getpixel((sx, min(31, sy + 2)))[3] == 0:
                put_px(img, sx, min(31, sy + 2), soil[0])

    # Strap dark wood[0] outline
    strap_outline = set()
    for sx, sy in strap_core:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                nx, ny = sx + dx, sy + dy
                if (nx, ny) not in strap_core and 0 <= nx < 32 and 0 <= ny < 32:
                    strap_outline.add((nx, ny))

    for ox, oy in strap_outline:
        # Keep body silhouette clean above neck/tail attachment points
        if oy >= 16 or ox <= 8 or ox >= 28:
            put_px(img, ox, oy, wood[0])

    for sx, sy in strap_core:
        if sx < 14:
            scol = wood[6] if sy < 26 else wood[5]
        elif sx < 22:
            scol = wood[5]
        else:
            scol = wood[4] if sy < 24 else wood[3]
        put_px(img, sx, sy, scol)

    # Small brass D-rings at neck and tail strap mounts + center brass strap buckle
    # Neck ring at (7, 18)
    put_px(img, 6, 18, yellow[0])
    put_px(img, 7, 18, yellow[5])
    put_px(img, 8, 18, yellow[3])
    put_px(img, 7, 19, yellow[2])

    # Tail seam ring at (28..29, 15..16)
    put_px(img, 28, 15, yellow[5])
    put_px(img, 29, 15, yellow[3])
    put_px(img, 28, 16, yellow[2])
    put_px(img, 29, 16, yellow[0])
    put_px(img, 30, 15, yellow[0])

    # Brass buckle on foreground strap (x = 16..18, y = 26..28)
    draw.rectangle([16, 26, 18, 28], outline=yellow[0])
    put_px(img, 16, 26, yellow[4])
    put_px(img, 17, 26, yellow[5])
    put_px(img, 16, 27, yellow[5])
    put_px(img, 17, 27, wood[2])
    put_px(img, 18, 27, yellow[3])
    put_px(img, 17, 28, yellow[2])
    put_px(img, 18, 28, yellow[1])

    # 5. Plugged neck leaning slightly sideways (front-left) with cord tie & wooden stopper
    # Tight cream cord binding at x = 7..8, y = 12..17
    for cx_cord in (7, 8):
        put_px(img, cx_cord, 12, cream[0])
        put_px(img, cx_cord, 13, cream[6] if cx_cord == 7 else cream[5])
        put_px(img, cx_cord, 14, cream[4] if cx_cord == 7 else cream[5])
        put_px(img, cx_cord, 15, cream[3] if cx_cord == 7 else cream[4])
        put_px(img, cx_cord, 16, cream[2] if cx_cord == 7 else cream[1])
        put_px(img, cx_cord, 17, cream[0])

    # Flared russet leather mouth leaning sideways-left (x = 4..6, y = 12..18)
    mouth_pixels = {
        (6, 12): brick[0], (6, 13): brick[5], (6, 14): brick[4], (6, 15): brick[3], (6, 16): brick[2], (6, 17): brick[1], (6, 18): brick[0],
        (5, 12): brick[0], (5, 13): brick[6], (5, 14): brick[5], (5, 15): brick[4], (5, 16): brick[2], (5, 17): brick[1], (5, 18): brick[0],
        (4, 12): brick[0], (4, 13): brick[4], (4, 14): brick[1], (4, 15): brick[1], (4, 16): brick[1], (4, 17): brick[2], (4, 18): brick[0],
    }
    for (mx, my), mcol in mouth_pixels.items():
        put_px(img, mx, my, mcol)

    # Carved wooden stopper / cork plug wedged into the mouth (x = 1..4, y = 13..17)
    stopper_pixels = {
        (3, 13): cedar[0], (4, 13): cedar[0],
        (2, 13): cedar[0], (1, 13): cedar[0],
        (1, 14): cedar[0], (2, 14): cedar[6], (3, 14): cedar[5], (4, 14): cedar[4],
        (1, 15): cedar[0], (2, 15): cedar[5], (3, 15): cedar[3], (4, 15): cedar[2],
        (1, 16): cedar[0], (2, 16): cedar[3], (3, 16): cedar[2], (4, 16): cedar[1],
        (1, 17): cedar[0], (2, 17): cedar[0], (3, 17): cedar[0], (4, 17): cedar[0],
    }
    for (px, py), pcol in stopper_pixels.items():
        put_px(img, px, py, pcol)

    return img


def draw_stick(img, x1, y1, x2, y2, radius, outline_col, ramp_cols):
    """Draw a shaded wooden stick segment with binary alpha and ramp[0] outline."""
    min_x = max(0, int(math.floor(min(x1, x2) - radius - 2)))
    max_x = min(img.width - 1, int(math.ceil(max(x1, x2) + radius + 2)))
    min_y = max(0, int(math.floor(min(y1, y2) - radius - 2)))
    max_y = min(img.height - 1, int(math.ceil(max(y1, y2) + radius + 2)))

    dx = x2 - x1
    dy = y2 - y1
    length = max(1e-5, math.hypot(dx, dy))
    # Normal pointing toward top-left light
    nx_vec = -dy / length
    ny_vec = dx / length
    if nx_vec * (-0.7) + ny_vec * (-0.7) < 0:
        nx_vec = -nx_vec
        ny_vec = -ny_vec

    core_pixels = {}
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            d, t = dist_point_to_segment(x + 0.5, y + 0.5, x1, y1, x2, y2)
            if d <= radius:
                px_off = (x + 0.5) - (x1 + t * dx)
                py_off = (y + 0.5) - (y1 + t * dy)
                side = (px_off * nx_vec + py_off * ny_vec) / max(0.2, radius)
                if side > 0.25:
                    col = ramp_cols[3]
                elif side > -0.20:
                    col = ramp_cols[2]
                else:
                    col = ramp_cols[1]
                # Subtle wood-grain variation
                if (x + y) % 5 == 0 and col == ramp_cols[2]:
                    col = ramp_cols[3]
                core_pixels[(x, y)] = col

    for (cx, cy) in core_pixels:
        for ox, oy in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if (ox, oy) not in core_pixels and 0 <= ox < img.width and 0 <= oy < img.height:
                put_px(img, ox, oy, outline_col)

    for (cx, cy), col in core_pixels.items():
        put_px(img, cx, cy, col)


def draw_sand_sieve():
    """Draw fa-desert-sand-sieve: wide round red-stained wooden hoop sieve with fine
    criss-cross wire mesh clearly visible from above, held tilted on two crossed wooden
    sticks on the right, with a 3D cone of fine yellow sand beneath it."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    aka = PAL["aka"]
    steel = PAL["steel"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    soil = PAL["soil"]

    # 1. Ground contact shadows for resting left rim, crossed sticks, and sand cone
    for x in range(4, 10):
        put_px(img, x, 19, soil[0] if 5 <= x <= 8 else soil[1])
    for x in (20, 21):
        put_px(img, x, 24, soil[0])
    for x in (28, 29, 30):
        put_px(img, x, 24, soil[0] if x == 29 else soil[1])

    # 2. Back stick of the X-support (Stick B: bottom-right ground (29.2, 23.0) up-left to (21.5, 2.5))
    # Drawn before hoop so its upper arm passes behind the hoop and pokes out at top
    stick_ramp = [cedar[1], cedar[2], cedar[4], cedar[5]]
    draw_stick(img, 29.2, 23.0, 21.6, 2.5, 0.72, wood[0], stick_ramp)

    # 3. Lower leg of front stick (Stick A: bottom-left ground (20.6, 23.0) up to cross (25.0, 11.2))
    draw_stick(img, 20.6, 23.0, 25.0, 11.2, 0.72, wood[0], stick_ramp)

    # 4. Cone of fine yellow sand underneath the tilted sieve
    apex_x, apex_y = 14.5, 18.2
    base_cx, base_cy = 14.5, 26.0
    base_rx, base_ry = 7.7, 2.75

    cone_mask = [[False] * 32 for _ in range(32)]
    for y in range(18, 30):
        py = y + 0.5
        for x in range(6, 24):
            px = x + 0.5
            in_cone = False
            # Elliptical base check
            if ((px - base_cx) / base_rx) ** 2 + ((py - base_cy) / base_ry) ** 2 <= 1.0:
                in_cone = True
            # Conical flank check (interpolating circles/ellipses from apex to base tangent y=25.2)
            elif apex_y <= py <= base_cy:
                t = (py - apex_y) / (base_cy - apex_y)
                cur_rx = 0.55 + t * (base_rx - 0.35)
                if abs(px - apex_x) <= cur_rx:
                    in_cone = True
            if in_cone:
                cone_mask[y][x] = True

    # Contact shadow along front-bottom rim of sand cone
    for x in range(7, 23):
        col_ys = [y for y in range(18, 30) if cone_mask[y][x]]
        if col_ys:
            max_cy = max(col_ys)
            if max_cy + 1 < 32:
                put_px(img, x, max_cy + 1, soil[0] if 9 <= x <= 20 else soil[1])

    # Render cone with radial conical lighting + fine granular texture
    for y in range(18, 30):
        row_xs = [x for x in range(6, 24) if cone_mask[y][x]]
        if not row_xs:
            continue
        x_min, x_max = min(row_xs), max(row_xs)
        hw = max(1.0, (x_max - x_min) / 2.0)
        mid_x = (x_min + x_max) / 2.0

        for x in row_xs:
            is_outline = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= 32 or ny < 0 or ny >= 32 or not cone_mask[ny][nx]:
                    is_outline = True
                    break
            if is_outline:
                put_px(img, x, y, yellow[0])
                continue

            # Radial coordinate across cone slope (-1 left lit face .. +1 right shaded face)
            u = (x - mid_x) / hw
            grain = ((x * 11 + y * 17) % 5 == 0)
            if u < -0.42:
                idx = 4 if grain else 5
            elif u < -0.04:
                idx = 5 if (grain and u < -0.25) else 4
            elif u < 0.34:
                idx = 4 if (grain and u < 0.12) else 3
            elif u < 0.68:
                idx = 3 if (grain and u < 0.48) else 2
            else:
                idx = 1

            # Slight base rounding right above bottom outline
            if y >= 27 and not cone_mask[min(31, y + 2)][x]:
                idx = max(1, idx - 1)
            put_px(img, x, y, yellow[idx])

    # Tiny scattered sand grains at cone base + falling sifted sand grains under the mesh
    put_px(img, 5, 27, yellow[2])
    put_px(img, 23, 27, yellow[1])
    put_px(img, 14, 17, yellow[5])
    put_px(img, 16, 16, yellow[4])
    put_px(img, 12, 17, yellow[3])
    put_px(img, 18, 16, yellow[3])

    # 5. Wide round red-wooden hoop sieve tilted up-right on the crossed sticks
    cx_top, cy_top = 13.0, 8.3
    ext_dx, ext_dy = 0.65, 2.85
    rx_out, ry_out = 11.2, 5.9
    rx_in, ry_in = 9.45, 4.45
    tilt_rad = math.radians(-21.0)

    # Solid 3D tilted hoop cylinder mask (sampled cleanly along cylinder depth s in [0, 1])
    hoop_mask = [[False] * 32 for _ in range(32)]
    top_face_mask = [[False] * 32 for _ in range(32)]
    in_top_mask = [[False] * 32 for _ in range(32)]
    mesh_plane_mask = [[False] * 32 for _ in range(32)]

    s_mesh = 0.38
    cx_mesh = cx_top + s_mesh * ext_dx
    cy_mesh = cy_top + s_mesh * ext_dy

    for y in range(1, 22):
        py = y + 0.5
        for x in range(1, 27):
            px = x + 0.5
            if in_rotated_ellipse(px, py, cx_top, cy_top, rx_out, ry_out, tilt_rad) <= 1.0:
                top_face_mask[y][x] = True
                hoop_mask[y][x] = True
            else:
                for step_i in range(1, 13):
                    s = step_i / 12.0
                    if in_rotated_ellipse(
                        px, py, cx_top + s * ext_dx, cy_top + s * ext_dy, rx_out, ry_out, tilt_rad
                    ) <= 1.0:
                        hoop_mask[y][x] = True
                        break

            if in_rotated_ellipse(px, py, cx_top, cy_top, rx_in, ry_in, tilt_rad) <= 1.0:
                in_top_mask[y][x] = True
            if in_rotated_ellipse(px, py, cx_mesh, cy_mesh, rx_in, ry_in, tilt_rad) <= 1.0:
                mesh_plane_mask[y][x] = True

    for y in range(1, 22):
        for x in range(1, 27):
            if not hoop_mask[y][x]:
                continue

            # Outer silhouette of the red-wooden hoop outlined with aka[0]
            is_outer_outline = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= 32 or ny < 0 or ny >= 32 or not hoop_mask[ny][nx]:
                    is_outer_outline = True
                    break
            if is_outer_outline:
                put_px(img, x, y, aka[0])
                continue

            if in_top_mask[y][x]:
                # Inside the open circular hoop aperture seen clearly from above
                if mesh_plane_mask[y][x]:
                    # Check 1px inner seating border where mesh meets the hoop rim
                    near_rim = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if not in_top_mask[ny][nx] or not mesh_plane_mask[ny][nx]:
                            near_rim = True
                            break

                    # Fine criss-cross steel wire mesh (1px grid with glinting crossings & dark holes)
                    lit_zone = (x + y) < 22
                    mid_zone = (x + y) < 28
                    if (x % 2 == 0) and (y % 2 == 0):
                        # Criss-cross wire intersection (+)
                        wcol = steel[5] if lit_zone else (steel[4] if mid_zone else steel[3])
                    elif (x % 2 == 0) or (y % 2 == 0):
                        # Wire segment (- or |)
                        wcol = steel[3] if lit_zone else steel[2]
                        if near_rim and not lit_zone:
                            wcol = steel[1]
                    else:
                        # Open 1px mesh hole
                        wcol = steel[0]
                    put_px(img, x, y, wcol)
                else:
                    # Recessed inner back wooden wall of the hoop above the mesh
                    # Inner-right wall faces top-left light; inner-left wall curves into shadow
                    if x < 9:
                        icol = aka[2]
                    elif x < 15:
                        icol = aka[3]
                    elif x < 20:
                        icol = aka[4]
                    else:
                        icol = aka[5]
                    # Dark crease right above mesh join
                    if mesh_plane_mask[min(31, y + 1)][x]:
                        icol = aka[1] if x < 14 else aka[2]
                    put_px(img, x, y, icol)

            elif top_face_mask[y][x]:
                # Top wooden hoop rim framing the circular aperture
                if (x + y) < 17:
                    rcol = aka[6]
                elif (x + y) < 24:
                    rcol = aka[5]
                elif x < 19:
                    rcol = aka[4]
                else:
                    rcol = aka[3]

                # Crisp inner bevel edge around aperture
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if in_top_mask[ny][nx]:
                        if ny > y or nx > x:
                            rcol = aka[6] if (x + y) < 20 else aka[5]
                        else:
                            rcol = aka[2]
                        break
                put_px(img, x, y, rcol)

            else:
                # Outer curved front wooden band of the hoop (3D depth face)
                if x < 7:
                    fcol = aka[4]
                elif x < 12:
                    fcol = aka[5] if top_face_mask[max(0, y - 1)][x] else aka[4]
                elif x < 17:
                    fcol = aka[3]
                elif x < 21:
                    fcol = aka[2]
                else:
                    fcol = aka[1]

                # Bentwood hoop overlap seam & tiny rivets at x == 13 on front face
                if x == 13:
                    fcol = aka[1]
                elif x == 14 and not hoop_mask[min(31, y + 2)][x]:
                    fcol = steel[3]
                put_px(img, x, y, fcol)

    # 6. Upper arm of front stick (Stick A: cradling the right hoop rim in front) + twine X-lashing
    draw_stick(img, 24.8, 11.4, 27.8, 4.2, 0.72, wood[0], stick_ramp)

    # Cream cord X-lashing binding the two crossed sticks at (25, 11)
    lashing = {
        (24, 10): cream[0], (25, 10): cream[5], (26, 10): cream[0],
        (23, 11): cream[0], (24, 11): cream[6], (25, 11): cream[4], (26, 11): cream[2], (27, 11): cream[0],
        (24, 12): cream[0], (25, 12): cream[3], (26, 12): cream[1], (27, 12): cream[0],
        (25, 13): cream[0],
    }
    for (lx, ly), lcol in lashing.items():
        put_px(img, lx, ly, lcol)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-desert-water-skin": draw_water_skin(),
        "fa-desert-sand-sieve": draw_sand_sieve(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()