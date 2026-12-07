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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_allowed_rgbs():
    allowed = set()
    for ramp in PALETTE.values():
        for h in ramp:
            rgba = hex_to_rgba(h)
            allowed.add(rgba[:3])
    return allowed


def put_px(img, x, y, hex_color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def clear_px(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (0, 0, 0, 0))


def validate_sprite(img, expected_size, allowed_rgbs):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) == (0, 0, 0) or (r, g, b) not in allowed_rgbs:
                    raise ValueError(f"Illegal color {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


def draw_stranded_channel_buoy():
    """Draw 16x32 wide horizontal barrel buoy lying on its side in a sand wedge."""
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cream = PALETTE["cream"]
    straw = PALETTE["straw"]
    earth = PALETTE["earth"]
    soil = PALETTE["soil"]
    red = PALETTE["red"]
    white = PALETTE["white"]
    coolwhite = PALETTE["coolwhite"]
    steel = PALETTE["steel"]
    kuro = PALETTE["kuro"]

    # 1. Sand wedge cradling the horizontal barrel (wider than tall, sloping down-right)
    sand_top = [16, 16, 17, 18, 18, 18, 19, 19, 19, 19, 19, 19, 19, 19, 18, 18]
    sand_bot = [25, 26, 27, 27, 28, 28, 28, 28, 28, 28, 28, 27, 27, 26, 26, 25]

    for x in range(16):
        yt = sand_top[x]
        yb = sand_bot[x]
        for y in range(yt, yb + 1):
            if y == yb:
                # Bottom ground contact shadow / dark wet sand outline
                col = soil[0] if 3 <= x <= 12 else (soil[1] if 1 <= x <= 14 else cream[0])
            elif y == yb - 1:
                # Shaded front face of sand wedge
                col = earth[2] if x >= 9 else (cream[2] if x >= 4 else cream[3])
            elif y == yb - 2:
                col = cream[2] if x >= 11 else (cream[3] if x >= 6 else cream[4])
            else:
                # Sunlit top plane of sand wedge (light from top-left)
                if x <= 5 and y <= 23:
                    col = cream[5]
                elif x <= 10 and y <= 24:
                    col = cream[4]
                else:
                    col = cream[3]
            put_px(img, x, y, col)

    # Subtle sunlit sand ripple & grain texture on the sand wedge
    for sx, sy in [(1, 21), (2, 22), (3, 22), (4, 23), (5, 23)]:
        put_px(img, sx, sy, cream[6])
    for sx, sy in [(8, 24), (11, 23), (13, 22)]:
        put_px(img, sx, sy, straw[4])
    put_px(img, 0, 16, cream[1])
    put_px(img, 15, 18, cream[1])

    # 2. Wide round-bellied barrel buoy lying horizontally on its side (full 16px width x ~10px height)
    # Gentle 1px tilt nestled into the sand wedge
    barrel_bounds = [
        (13, 17),  # x=0  (5px rounded left end)
        (11, 18),  # x=1  (8px)
        (11, 19),  # x=2  (9px)
        (10, 19),  # x=3  (10px)
        (10, 20),  # x=4  (11px fat belly)
        (10, 20),  # x=5  (11px)
        (10, 20),  # x=6  (11px)
        (10, 20),  # x=7  (11px)
        (10, 20),  # x=8  (11px)
        (11, 20),  # x=9  (10px)
        (11, 21),  # x=10 (11px)
        (11, 21),  # x=11 (11px)
        (11, 20),  # x=12 (10px)
        (12, 20),  # x=13 (9px)
        (12, 19),  # x=14 (8px)
        (14, 18),  # x=15 (5px rounded 3/4 right end)
    ]

    # Contact trough & pushed-up dry sand ridge directly beneath the heavy barrel
    for x in range(1, 15):
        _, yb_buoy = barrel_bounds[x]
        put_px(img, x, yb_buoy + 1, soil[0] if 3 <= x <= 12 else soil[1])
        if 2 <= x <= 13:
            put_px(img, x, yb_buoy + 2, earth[0] if x >= 9 else cream[1])
        if 2 <= x <= 11 and yb_buoy + 3 < sand_bot[x] - 1:
            put_px(img, x, yb_buoy + 3, cream[5] if x <= 7 else cream[4])

    for x in range(16):
        yt, yb = barrel_bounds[x]
        yc = 0.5 * (yt + yb)
        half_h = max(1.0, 0.5 * (yb - yt))

        for y in range(yt, yb + 1):
            ny = (y - yc) / half_h  # -1.0 at top to +1.0 at bottom

            # Curved 3D band wrapping around cylinder toward the visible right end-cap
            curve_shift = 1.15 * math.sqrt(max(0.0, 1.0 - ny * ny))
            x_axial = x + curve_shift

            # Determine band material: broad Red - broad White - broad Red
            is_white = 4.9 <= x_axial < 10.3

            is_top_edge = (y == yt)
            is_bot_edge = (y == yb)
            is_left_edge = (x == 0) or (y < barrel_bounds[x - 1][0]) or (y > barrel_bounds[x - 1][1])
            is_right_edge = (x == 15) or (y < barrel_bounds[x + 1][0]) or (y > barrel_bounds[x + 1][1])

            if is_white:
                if is_bot_edge or is_right_edge:
                    col = coolwhite[0]
                elif is_top_edge or is_left_edge:
                    col = white[0]
                else:
                    # Top plane (~35% height) brightly lit from top-left, front belly shaded
                    if ny <= -0.30:
                        col = white[6] if x <= 7 else white[5]
                    elif ny <= 0.12:
                        col = white[5] if x <= 6 else white[4]
                    elif ny <= 0.52:
                        col = white[3]
                    else:
                        col = white[2] if x <= 6 else white[1]
            else:
                if is_bot_edge or is_right_edge:
                    col = red[0]
                elif is_top_edge or is_left_edge:
                    col = red[1] if ny < 0 else red[0]
                else:
                    if ny <= -0.35:
                        col = red[5] if x <= 4 else red[4]
                    elif ny <= 0.08:
                        col = red[4] if x <= 4 else red[3]
                    elif ny <= 0.50:
                        col = red[3] if x <= 3 else red[2]
                    else:
                        col = red[1]

            put_px(img, x, y, col)

    # 3/4 elliptical recessed right barrel head (x=12..15) + small dark conical end boss
    put_px(img, 12, 14, red[1])
    put_px(img, 12, 15, red[1])
    put_px(img, 12, 16, red[1])
    put_px(img, 12, 17, red[0])

    for ey in range(13, 19):
        put_px(img, 13, ey, red[2] if ey <= 15 else red[1])
    put_px(img, 13, 12, red[0])
    put_px(img, 13, 19, red[0])

    put_px(img, 14, 13, red[2])
    put_px(img, 14, 14, red[1])
    put_px(img, 14, 15, kuro[2])
    put_px(img, 14, 16, kuro[1])
    put_px(img, 14, 17, red[1])
    put_px(img, 14, 18, red[0])

    put_px(img, 15, 14, red[0])
    put_px(img, 15, 15, kuro[1])
    put_px(img, 15, 16, kuro[0])
    put_px(img, 15, 17, red[0])

    # Chipped white paint details on front belly of white stripe revealing rusted red & steel
    put_px(img, 5, 16, white[5])
    put_px(img, 5, 17, red[2])
    put_px(img, 6, 17, steel[2])
    put_px(img, 7, 16, red[3])

    # Small overlap of windblown sand at lower-left corner so barrel sits nestled in the sand
    put_px(img, 0, 17, cream[4])
    put_px(img, 1, 18, cream[5])
    put_px(img, 2, 19, cream[4])

    # 3. Heavy forged iron ring mounted on the top side of the barrel (with open 2x2 hole)
    # Mounting bracket/staple on the barrel's lit top plane (y=10..11)
    draw.rectangle([6, 10, 9, 11], fill=hex_to_rgba(steel[1]))
    put_px(img, 7, 10, steel[4])
    put_px(img, 8, 10, steel[2])
    put_px(img, 6, 11, steel[0])
    put_px(img, 7, 11, steel[3])
    put_px(img, 8, 11, steel[1])
    put_px(img, 9, 11, steel[0])

    # Iron ring loop above top plane (x=5..10, y=6..9)
    ring_pixels = {
        (6, 6): steel[1], (7, 6): steel[5], (8, 6): steel[4], (9, 6): steel[0],
        (5, 7): steel[1], (6, 7): steel[5], (9, 7): steel[3], (10, 7): steel[0],
        (5, 8): steel[0], (6, 8): steel[4], (9, 8): steel[2], (10, 8): steel[0],
        (5, 9): steel[0], (6, 9): steel[2], (7, 9): steel[3], (8, 9): steel[2], (9, 9): steel[1], (10, 9): steel[0],
    }
    for (rx, ry), col in ring_pixels.items():
        put_px(img, rx, ry, col)

    # Ensure 2x2 center hole of the iron ring is cleanly transparent
    for hx in (7, 8):
        for hy in (7, 8):
            clear_px(img, hx, hy)

    return img


def angle_diff(a, b):
    return (a - b + math.pi) % (2.0 * math.pi) - math.pi


def draw_salvaged_ship_screw():
    """Draw 32x32 clean bronze 3-bladed ship propeller lying flat in 3/4 view."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    bronze = PALETTE["yellow"]
    patina = PALETTE["teal"]
    kuro = PALETTE["kuro"]
    cha = PALETTE["cha"]
    soil = PALETTE["soil"]

    cx = 15.5
    cy = 14.3
    y_scale = 0.85

    # Three identical curved blades evenly spaced 120 degrees apart
    # Blade 0 points upward (12 o'clock), Blade 1 down-right (4 o'clock), Blade 2 down-left (8 o'clock)
    base_angles = [
        -0.5 * math.pi - 0.13,
        -0.5 * math.pi - 0.13 + (2.0 * math.pi / 3.0),
        -0.5 * math.pi - 0.13 + (4.0 * math.pi / 3.0),
    ]

    r_min = 3.4
    r_max = 14.2

    top_blade = [[False] * w for _ in range(h)]
    blade_idx_grid = [[-1] * w for _ in range(h)]
    blade_r_grid = [[0.0] * w for _ in range(h)]
    blade_u_grid = [[0.0] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = (y - cy) / y_scale
            r = math.hypot(dx, dy)
            if r < r_min or r > r_max:
                continue
            ang = math.atan2(dy, dx)
            t = max(0.0, min(1.0, (r - 4.4) / (r_max - 4.4)))
            envelope = math.sqrt(max(0.0, 1.0 - (t ** 3.2)))
            flare = 0.36 + 0.23 * math.sin(t * math.pi * 0.66)
            half_w = flare * envelope

            for k, b_ang in enumerate(base_angles):
                center_ang = b_ang + 0.24 * ((r - 4.4) / (r_max - 4.4))
                d_ang = angle_diff(ang, center_ang)
                if abs(d_ang) <= half_w and half_w > 0.02:
                    top_blade[y][x] = True
                    blade_idx_grid[y][x] = k
                    blade_r_grid[y][x] = r
                    blade_u_grid[y][x] = d_ang / half_w
                    break

    # Morphological cleanup to remove any 1px burrs or pinholes
    for _ in range(2):
        cleaned = [row[:] for row in top_blade]
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                nbrs = (
                    top_blade[y - 1][x]
                    + top_blade[y + 1][x]
                    + top_blade[y][x - 1]
                    + top_blade[y][x + 1]
                )
                if top_blade[y][x] and nbrs <= 1:
                    cleaned[y][x] = False
                elif (not top_blade[y][x]) and nbrs >= 3:
                    cleaned[y][x] = True
                    for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                        if blade_idx_grid[ny][nx] != -1:
                            blade_idx_grid[y][x] = blade_idx_grid[ny][nx]
                            blade_r_grid[y][x] = blade_r_grid[ny][nx]
                            blade_u_grid[y][x] = blade_u_grid[ny][nx]
                            break
        top_blade = cleaned

    # Compute blade centroids on top plane so each blade's top face is cleanly top-left lit
    blade_centroids = []
    for k in range(3):
        pts = [(x, y) for y in range(h) for x in range(w) if top_blade[y][x] and blade_idx_grid[y][x] == k]
        mx = sum(p[0] for p in pts) / max(1, len(pts))
        my = sum(p[1] for p in pts) / max(1, len(pts))
        blade_centroids.append((mx, my))

    # Extrude blades downward by 3 pixels for 3/4 depth front face
    extrude_blade = 3
    side_blade = [[False] * w for _ in range(h)]
    side_owner = [[-1] * w for _ in range(h)]
    side_r = [[0.0] * w for _ in range(h)]
    side_u = [[0.0] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            if not top_blade[y][x]:
                for d in range(1, extrude_blade + 1):
                    if y - d >= 0 and top_blade[y - d][x]:
                        side_blade[y][x] = True
                        side_owner[y][x] = blade_idx_grid[y - d][x]
                        side_r[y][x] = blade_r_grid[y - d][x]
                        side_u[y][x] = blade_u_grid[y - d][x]
                        break

    full_blade = [[top_blade[y][x] or side_blade[y][x] for x in range(w)] for y in range(h)]

    def is_patina(k, r_val, u_val):
        if k != 0:
            return False
        threshold = 10.1 + 0.55 * math.sin(u_val * 3.5)
        return r_val >= threshold

    # Render blades (front thickness face + lit top face + material-matched dark outline)
    for y in range(h):
        for x in range(w):
            if not full_blade[y][x]:
                continue

            on_outer = (
                x == 0 or x == w - 1 or y == 0 or y == h - 1
                or not full_blade[y - 1][x]
                or not full_blade[y + 1][x]
                or not full_blade[y][x - 1]
                or not full_blade[y][x + 1]
            )

            if top_blade[y][x]:
                k = blade_idx_grid[y][x]
                rv = blade_r_grid[y][x]
                uv = blade_u_grid[y][x]
                ramp = patina if is_patina(k, rv, uv) else bronze

                if on_outer:
                    shade = 0
                else:
                    bx, by = blade_centroids[k]
                    tl_score = ((bx - x) * 0.72 + (by - y) * 0.72) / 5.5 - 0.22 * (uv ** 2)
                    top_left_bevel = (not top_blade[y - 1][x]) or (not top_blade[y][x - 1])
                    if top_left_bevel and tl_score > -0.25:
                        shade = 5 if tl_score > 0.62 else 4
                    elif tl_score > 0.35:
                        shade = 4
                    elif tl_score > -0.48:
                        shade = 3
                    else:
                        shade = 2

                put_px(img, x, y, ramp[shade])
            else:
                # 3D extruded vertical front/bottom thickness wall
                k = side_owner[y][x]
                rv = side_r[y][x]
                uv = side_u[y][x]
                ramp = patina if is_patina(k, rv, uv) else bronze

                if on_outer:
                    shade = 0
                else:
                    # Subtle top-left response on left-facing vertical edge
                    bx, _ = blade_centroids[k]
                    shade = 2 if x < bx - 1.5 else 1
                put_px(img, x, y, ramp[shade])

    # Central raised round bronze hub framing a dark axle hole
    hub_cy = cy - 0.5
    rx_hub = 4.65
    ry_hub = rx_hub * y_scale
    extrude_hub = 3

    top_hub = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            nx = (x - cx) / rx_hub
            ny = (y - hub_cy) / ry_hub
            if nx * nx + ny * ny <= 1.0:
                top_hub[y][x] = True

    side_hub = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not top_hub[y][x]:
                for d in range(1, extrude_hub + 1):
                    if y - d >= 0 and top_hub[y - d][x]:
                        side_hub[y][x] = True
                        break

    full_hub = [[top_hub[y][x] or side_hub[y][x] for x in range(w)] for y in range(h)]

    rx_hole = 2.05
    ry_hole = 1.80

    for y in range(h):
        for x in range(w):
            if not full_hub[y][x]:
                continue

            on_hub_outer = (
                not full_hub[y - 1][x]
                or not full_hub[y + 1][x]
                or not full_hub[y][x - 1]
                or not full_hub[y][x + 1]
            )

            if top_hub[y][x]:
                hx = (x - cx) / rx_hole
                hy = (y - hub_cy) / ry_hole
                hole_d2 = hx * hx + hy * hy
                if hole_d2 <= 1.0:
                    # Dark axle bore hole (palette darks, never #000000)
                    if hx > 0.25 and hy > 0.25:
                        put_px(img, x, y, kuro[1])
                    else:
                        put_px(img, x, y, kuro[0])
                elif on_hub_outer:
                    put_px(img, x, y, bronze[0])
                else:
                    nx = (x - cx) / rx_hub
                    ny = (y - hub_cy) / ry_hub
                    lit = (-nx * 0.7 - ny * 0.7)
                    if lit > 0.55:
                        put_px(img, x, y, bronze[5])
                    elif lit > 0.15:
                        put_px(img, x, y, bronze[4])
                    elif lit > -0.35:
                        put_px(img, x, y, bronze[3])
                    else:
                        put_px(img, x, y, bronze[2])
            else:
                # Hub cylindrical front wall
                if on_hub_outer:
                    put_px(img, x, y, bronze[0])
                else:
                    nx = (x - cx) / rx_hub
                    if nx < -0.25:
                        put_px(img, x, y, bronze[2])
                    else:
                        put_px(img, x, y, bronze[1])

    # Opaque dark contact shadow hugging directly beneath the flat-lying propeller
    opaque_mask = [[img.getpixel((x, y))[3] == 255 for x in range(w)] for y in range(h)]
    for y in range(1, h):
        for x in range(1, w - 1):
            if not opaque_mask[y][x] and opaque_mask[y - 1][x]:
                if opaque_mask[y - 1][x - 1] or opaque_mask[y - 1][x + 1]:
                    col = cha[0] if (x + y) % 2 == 0 else soil[0]
                    put_px(img, x, y, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgbs = build_allowed_rgbs()

    sprites = [
        ("fa-stranded-channel-buoy", (16, 32), draw_stranded_channel_buoy()),
        ("fa-salvaged-ship-screw", (32, 32), draw_salvaged_ship_screw()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, allowed_rgbs)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()