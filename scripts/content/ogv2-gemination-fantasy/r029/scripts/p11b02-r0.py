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
VALID_RGBS = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def set_px(px, x, y, col, w=32, h=32):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_spinning_sycamore_toy():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    straw = PAL["straw"]
    yellow = PAL["yellow"]
    moss = PAL["moss"]

    # Board 3/4 geometry: round wooden play board seen from above with carved rim and 4.5px front thickness
    bcx, bcy_top = 15.5, 14.5
    bcy_bot = 19.0
    brx, bry = 13.5, 9.2

    # 1. Soft opaque contact shadow underneath the wooden play board
    for y in range(20, 31):
        for x in range(1, 31):
            d2 = ((x - 16.0) / 13.6) ** 2 + ((y - 20.1) / 9.3) ** 2
            if d2 <= 1.0:
                set_px(px, x, y, darkwood[0])

    # Precompute board masks
    in_top = set()
    in_body = set()
    for y in range(32):
        for x in range(32):
            dt = ((x - bcx) / brx) ** 2 + ((y - bcy_top) / bry) ** 2
            db = ((x - bcx) / brx) ** 2 + ((y - bcy_bot) / bry) ** 2
            mid = (bcy_top <= y <= bcy_bot) and (abs(x - bcx) <= brx)
            if dt <= 1.0:
                in_top.add((x, y))
                in_body.add((x, y))
            elif db <= 1.0 or mid:
                in_body.add((x, y))

    # Precompute winged sycamore seed masks so we can project a crisp drop shadow onto the board
    hcx, hcy = 15.5, 13.2
    blade_dx, blade_dy = 14.0, 5.3
    blade_len = math.hypot(blade_dx, blade_dy)
    ux, uy = blade_dx / blade_len, blade_dy / blade_len
    nx, ny = -uy, ux  # points screen-downward

    wing_info = {}
    hub_mask = set()

    for y in range(32):
        for x in range(32):
            # Central paired seed nutlet hub
            hd2 = ((x - hcx) / 3.1) ** 2 + ((y - hcy) / 2.1) ** 2
            if hd2 <= 1.0:
                hub_mask.add((x, y))

            vx, vy = x - hcx, y - hcy
            # Test both opposed long thin sycamore blades (-1: top-left, +1: bottom-right)
            for sign in (-1, 1):
                t = (sign * vx) * ux + (sign * vy) * uy
                if 1.3 <= t <= 14.7:
                    u = (t - 1.3) / 13.4
                    s = vx * nx + vy * ny
                    taper = 1.0 if u < 0.80 else math.sqrt(max(0.0, (1.0 - u) / 0.20))
                    scale = 0.25 + 0.75 * taper
                    rib_half = (1.55 + 0.25 * math.sin(math.pi * u)) * scale
                    vane_half = (1.35 + 1.38 * math.sin(math.pi * (u ** 0.85))) * scale
                    if sign == -1:
                        s_top, s_bot = -rib_half, vane_half
                    else:
                        s_top, s_bot = -vane_half, rib_half
                    if s_top <= s <= s_bot:
                        s_frac = (s - s_top) / max(0.01, s_bot - s_top)
                        wing_info[(x, y)] = (sign, u, s_frac, t, s)

    seed_mask = set(wing_info.keys()) | hub_mask

    # 2. Draw round wooden play board (front wall + recessed carved play surface + spin groove)
    for (x, y) in in_body:
        # Outer silhouette outline of wooden board
        is_outer = any((x + dx, y + dy) not in in_body for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            set_px(px, x, y, wood[0])
            continue

        if (x, y) not in in_top:
            # Front 3D wooden board edge / thickness wall
            u_wall = (x - 2.0) / 27.0
            if u_wall < 0.10:
                idx = 3
            elif u_wall < 0.36:
                idx = 5
            elif u_wall < 0.62:
                idx = 4
            elif u_wall < 0.82:
                idx = 2
            else:
                idx = 1
            # Vertical wood grain / carved bark texture notches
            if x in (6, 11, 16, 21, 25) and (y + x) % 2 == 0:
                idx = max(1, idx - 1)
            elif x in (8, 13) and y < bcy_bot + 5:
                idx = min(6, idx + 1)
            set_px(px, x, y, wood[idx])
        else:
            # Top plane of wooden play board
            dx = x - bcx
            dy = y - bcy_top
            r = math.sqrt((dx / brx) ** 2 + (dy / bry) ** 2)

            # Front bevel lip separating top face from vertical front wall
            if (x, y + 1) not in in_top and y > bcy_top:
                if x < 18:
                    set_px(px, x, y, cedar[4])
                elif x < 24:
                    set_px(px, x, y, wood[5])
                else:
                    set_px(px, x, y, wood[3])
                continue

            if r >= 0.79:
                # Raised outer rim of play board
                light_val = -(dx * 0.7 + dy * 1.1)
                if light_val > 4.0:
                    col = wood[6]
                elif light_val > -4.0:
                    col = wood[5]
                else:
                    col = wood[4]
                set_px(px, x, y, col)
            elif r >= 0.71:
                # Inner carved rim step (top-left inner wall shaded, bottom-right inner wall lit)
                if dx + 1.4 * dy < 0.0:
                    col = wood[1] if dx + 1.4 * dy < -4.5 else wood[2]
                else:
                    col = cedar[4] if dx + 1.4 * dy > 4.0 else wood[5]
                set_px(px, x, y, col)
            else:
                # Flat recessed wooden play surface
                light_val = -(dx * 0.6 + dy * 1.0)
                if light_val > 3.5:
                    idx = 4
                elif light_val > -4.5:
                    idx = 3
                else:
                    idx = 2
                # Subtle horizontal wood-plank grain lines
                if y in (9, 13, 17, 20) and ((x + y * 3) % 6 in (0, 1)):
                    idx = max(2, idx - 1)
                elif y in (11, 15) and ((x + y * 2) % 7 == 0):
                    idx = min(5, idx + 1)
                col = wood[idx]

                # Carved circular spin track & scuffed motion arcs trailing behind the spinning blades
                if 0.45 <= r <= 0.54:
                    ang = math.degrees(math.atan2(dy / bry, dx / brx))
                    # Blades sit near -159 deg (top-left) and +21 deg (bottom-right)
                    # Clockwise rotational scuff wake just behind each blade
                    in_wake_1 = 152.0 <= ang <= 180.0 or -180.0 <= ang <= -167.0
                    in_wake_2 = -28.0 <= ang <= 13.0
                    if in_wake_1 or in_wake_2:
                        col = cedar[5] if ((-18.0 <= ang <= 8.0) or (162.0 <= ang <= 180.0)) else cedar[4]
                    elif (x + y) % 2 == 0:
                        col = wood[2]

                # Cast shadow of the elevated spinning sycamore seed onto the flat play board
                if (x - 1, y - 4) in seed_mask:
                    col = darkwood[1] if idx <= 2 else wood[1]

                set_px(px, x, y, col)

    # 3. Small wooden peg mount collar resting on board center below the seed hub
    for y in range(14, 17):
        for x in range(13, 19):
            d2 = ((x - 15.5) / 2.4) ** 2 + ((y - 15.3) / 1.4) ** 2
            if d2 <= 1.0:
                if y == 16:
                    set_px(px, x, y, wood[0])
                elif x <= 15:
                    set_px(px, x, y, wood[5])
                else:
                    set_px(px, x, y, wood[2])

    # 4. Draw the two long thin sycamore seed blades
    for (x, y), (sign, u, s_frac, t, s) in wing_info.items():
        if (x, y) in hub_mask:
            continue
        is_edge = any((x + dx, y + dy) not in seed_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            set_px(px, x, y, straw[0])
            continue

        # Blade interior: bright leading rib, golden-straw papery vane, fine diagonal branching veins
        vein = (int(round(t * 1.15 + s * 0.75)) % 3 == 0)
        if u < 0.16:
            # Narrow greenish-tan seed stalk transition near nutlet hub
            col = moss[4] if s_frac < 0.45 else moss[3]
        elif sign == -1:
            # Left-upper blade: thick rigid rib along top edge
            if s_frac < 0.36:
                col = yellow[5] if u < 0.72 else straw[5]
            elif s_frac < 0.72:
                col = straw[2] if vein else straw[4]
            else:
                col = straw[2] if vein else straw[3]
        else:
            # Right-lower blade: top edge catches top-left light, lower edge has rigid structural rib
            if s_frac < 0.34:
                col = straw[5]
            elif s_frac < 0.68:
                col = straw[2] if vein else straw[4]
            else:
                col = yellow[3] if not vein else straw[3]
        set_px(px, x, y, col)

    # 5. Draw central paired sycamore seed nutlet hub around the peg
    for (x, y) in hub_mask:
        is_hub_outer = any((x + dx, y + dy) not in seed_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_hub_outer:
            set_px(px, x, y, moss[0])
        else:
            dx = x - hcx
            dy = y - hcy
            if dx + dy < -1.2:
                set_px(px, x, y, moss[4])
            elif dx + dy < 0.8:
                set_px(px, x, y, straw[3] if abs(dx) > 1.2 else moss[3])
            else:
                set_px(px, x, y, moss[2])

    # 6. Draw central wooden peg rising vertically through the sycamore seed hub
    set_px(px, 15, 8, floorwood[0])
    set_px(px, 16, 8, floorwood[0])
    for py in range(9, 13):
        set_px(px, 14, py, floorwood[0])
        set_px(px, 17, py, floorwood[0])
    # Top cap of central peg
    set_px(px, 15, 9, cedar[6])
    set_px(px, 16, 9, cedar[5])
    # Vertical peg shaft
    for py in range(10, 13):
        set_px(px, 15, py, floorwood[5] if py == 10 else floorwood[4])
        set_px(px, 16, py, floorwood[3] if py < 12 else floorwood[2])
    # Peg socket crease inside the seed hub
    set_px(px, 15, 13, floorwood[1])
    set_px(px, 16, 13, floorwood[0])

    return img


def draw_single_thimble_drum(px, cx, cy_top, rx_top, ry_top, height, rx_bot, dimple_rows, dimple_step):
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    kinari = PAL["kinari"]
    cream = PAL["cream"]
    wood = PAL["wood"]

    def slice_geom(t):
        cy = cy_top + t * height
        if t <= 0.78:
            s = t / 0.78
            rx = rx_top * (1.0 - s) + rx_bot * s
            ry = ry_top * (1.0 - s) + (rx_bot * 0.52) * s
        else:
            s = (t - 0.78) / 0.22
            dome = math.sqrt(max(0.0, 1.0 - s * s))
            rx = rx_bot * dome
            ry = (rx_bot * 0.52) * dome
        return cy, rx, ry

    # Collect inverted thimble body pixels via front-most surface slice
    body_pixels = {}
    steps = 180
    for i in range(steps + 1):
        t = i / steps
        cy, rx, ry = slice_geom(t)
        if rx < 0.4 or ry < 0.3:
            continue
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(31, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(31, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d2 = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d2 <= 1.0:
                    # Front half of cross-section has y >= cy; prefer front-most visibility
                    is_front = y >= cy - 0.2
                    u = max(-1.0, min(1.0, (x - cx) / max(0.5, rx)))
                    prev = body_pixels.get((x, y))
                    if prev is None or (is_front and not prev[2]) or (is_front == prev[2] and t < prev[0]):
                        body_pixels[(x, y)] = (t, u, is_front)

    # Taut pale skin top plane and tight overhang collar masks
    rx_head = rx_top + 0.45
    ry_head = ry_top + 0.25
    collar_drop = 1.9

    head_mask = set()
    collar_mask = set()
    for y in range(32):
        for x in range(32):
            dh = ((x - cx) / rx_head) ** 2 + ((y - cy_top) / ry_head) ** 2
            if dh <= 1.0:
                head_mask.add((x, y))
                collar_mask.add((x, y))
            else:
                dc = ((x - cx) / rx_head) ** 2 + ((y - (cy_top + collar_drop)) / ry_head) ** 2
                mid_c = (cy_top <= y <= cy_top + collar_drop) and (abs(x - cx) <= rx_head)
                if dc <= 1.0 or mid_c:
                    collar_mask.add((x, y))

    full_drum_mask = set(body_pixels.keys()) | collar_mask
    body_shade_idx = {}

    # 1. Render tapered silver upside-down thimble body
    for (x, y), (t, u, _) in body_pixels.items():
        if (x, y) in collar_mask:
            continue
        is_outer = any((x + dx, y + dy) not in full_drum_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            set_px(px, x, y, steel[0])
            body_shade_idx[(x, y)] = 0
            continue

        # Conical + bottom-dome surface lighting from top-left
        nz = math.sqrt(max(0.0, 1.0 - u * u))
        ny = 0.20 if t <= 0.78 else 0.20 + 0.55 * ((t - 0.78) / 0.22)
        ndotl = u * (-0.58) + ny * (-0.42) + nz * 0.70

        if -0.50 <= u <= -0.22 and t < 0.80:
            idx = 6
        elif ndotl > 0.52:
            idx = 5
        elif ndotl > 0.24:
            idx = 4
        elif ndotl > -0.02:
            idx = 3
        elif ndotl > -0.26:
            idx = 2
        else:
            idx = 1

        # 1px cast shadow directly beneath the taut overhanging drumhead collar
        if (x, y - 1) in collar_mask:
            idx = max(1, idx - 2)

        col = steel[idx]
        if idx == 6 and -0.42 <= u <= -0.30 and 0.20 <= t <= 0.48:
            col = coolwhite[5]
        set_px(px, x, y, col)
        body_shade_idx[(x, y)] = idx

    # 2. Stamp staggered perspective-curved rows of thimble dimples onto the silver sides
    pit_positions = set()
    for r_idx, t_row in enumerate(dimple_rows):
        cy_r, rx_r, ry_r = slice_geom(t_row)
        offset = 0.5 * dimple_step if (r_idx % 2 == 1) else 0.0
        theta = -1.12 + offset
        while theta <= 1.12:
            dx_p = int(round(cx + rx_r * math.sin(theta)))
            dy_p = int(round(cy_r + ry_r * math.cos(theta)))
            if (dx_p, dy_p) in body_shade_idx and body_shade_idx[(dx_p, dy_p)] > 0:
                if (dx_p, dy_p - 1) not in collar_mask:
                    cur_idx = body_shade_idx[(dx_p, dy_p)]
                    pit_idx = max(1, cur_idx - 2) if cur_idx >= 3 else 1
                    set_px(px, dx_p, dy_p, steel[pit_idx])
                    pit_positions.add((dx_p, dy_p))
            theta += dimple_step

    # Subtle lower-edge rim catch on lit dimples so each pit reads cleanly as recessed metal
    for (dx_p, dy_p) in pit_positions:
        below = (dx_p, dy_p + 1)
        if below in body_shade_idx and below not in pit_positions and body_shade_idx[below] >= 3:
            hi_idx = min(6, body_shade_idx[below] + 1)
            set_px(px, dx_p, dy_p + 1, steel[hi_idx])

    # 3. Render taut stretched skin collar & dark binding cord around the thimble mouth
    for (x, y) in collar_mask:
        if (x, y) in head_mask:
            continue
        is_side_edge = (x - 1, y) not in collar_mask or (x + 1, y) not in collar_mask
        is_bottom_cord = (x, y + 1) not in collar_mask
        u_c = (x - cx) / max(1.0, rx_head)
        if is_side_edge:
            set_px(px, x, y, kinari[0])
        elif is_bottom_cord:
            # Taut cord lashing cinching the drum skin around the thimble rim
            set_px(px, x, y, cream[0] if (x % 2 == 0) else wood[2])
        else:
            if u_c < -0.25:
                set_px(px, x, y, kinari[4])
            elif u_c < 0.35:
                set_px(px, x, y, kinari[3])
            else:
                set_px(px, x, y, kinari[2])

    # 4. Render flat taut pale skin drumhead top
    skin_interior = set()
    for (x, y) in head_mask:
        is_head_outer = any((x + dx, y + dy) not in full_drum_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        is_front_crease = (x, y + 1) not in head_mask and y > cy_top
        dx = x - cx
        dy = y - cy_top
        r_h = math.sqrt((dx / rx_head) ** 2 + (dy / ry_head) ** 2)

        if is_head_outer:
            set_px(px, x, y, kinari[0])
        elif is_front_crease:
            set_px(px, x, y, kinari[3] if dx < 2.0 else kinari[2])
        elif r_h > 0.80:
            set_px(px, x, y, kinari[4] if (dx + dy < 0.0) else kinari[3])
            skin_interior.add((x, y))
        else:
            val = dx * 0.7 + dy * 1.3
            if val < -2.2:
                set_px(px, x, y, cream[6])
            elif val < 3.2:
                set_px(px, x, y, kinari[5])
            else:
                set_px(px, x, y, kinari[4])
            skin_interior.add((x, y))

    return skin_interior


def draw_thimble_kettledrums():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    ink = PAL["ink"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    maple = PAL["maple"]
    kinari = PAL["kinari"]

    # 1. Opaque soft contact shadow beneath both thimble drums and low twig supports
    for y in range(23, 31):
        for x in range(2, 31):
            d1 = ((x - 10.5) / 7.4) ** 2 + ((y - 26.2) / 2.7) ** 2
            d2 = ((x - 22.8) / 6.3) ** 2 + ((y - 27.4) / 2.4) ** 2
            if d1 <= 1.0 or d2 <= 1.0:
                set_px(px, x, y, ink[0])

    # 2. Low connecting twig brace behind/between the two rounded thimble bottoms
    for x in range(9, 23):
        yb = 24 if x < 16 else 25
        set_px(px, x, yb - 1, darkwood[0])
        set_px(px, x, yb, wood[4] if x < 15 else wood[3])
        set_px(px, x, yb + 1, darkwood[0])

    # 3. Large upside-down silver thimble kettledrum (back-left)
    large_skin = draw_single_thimble_drum(
        px,
        cx=10.5,
        cy_top=8.8,
        rx_top=8.2,
        ry_top=3.8,
        height=15.0,
        rx_bot=4.3,
        dimple_rows=[0.22, 0.40, 0.58, 0.74],
        dimple_step=0.47,
    )

    # 4. Small upside-down silver thimble kettledrum (front-right, different size)
    small_skin = draw_single_thimble_drum(
        px,
        cx=22.8,
        cy_top=12.6,
        rx_top=6.5,
        ry_top=3.0,
        height=12.8,
        rx_bot=3.5,
        dimple_rows=[0.25, 0.46, 0.67],
        dimple_step=0.55,
    )

    # 5. Low stubby twig cradle feet tucked strictly under the tapered thimble bases (no side handles)
    def stamp_twig_foot(pts):
        pt_set = set(pts)
        for (fx, fy) in pts:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = fx + dx, fy + dy
                if (nx, ny) not in pt_set and 0 <= nx < 32 and 0 <= ny < 32:
                    if px[nx, ny][3] == 0 or px[nx, ny] == ink[0]:
                        set_px(px, nx, ny, darkwood[0])
        for i, (fx, fy) in enumerate(pts):
            set_px(px, fx, fy, wood[5] if i == 0 else wood[3])

    stamp_twig_foot([(6, 24), (5, 25), (4, 26)])
    stamp_twig_foot([(13, 24), (14, 25), (14, 26)])
    stamp_twig_foot([(19, 25), (18, 26), (18, 27)])
    stamp_twig_foot([(26, 25), (27, 26), (28, 27)])

    all_skin = large_skin | small_skin

    # 6. Two tiny drumsticks lying across the taut pale drumheads
    # Drumstick 1 across Large Drumhead: shaft from front-left lip (2,12) up-right to mallet head at (12..13, 7..8)
    stick1_shaft = [
        (2, 12, floorwood[0]),
        (3, 12, floorwood[2]),
        (4, 11, floorwood[4]),
        (5, 11, floorwood[2]),
        (6, 10, floorwood[4]),
        (7, 10, floorwood[2]),
        (8, 9, floorwood[4]),
        (9, 9, floorwood[3]),
        (10, 8, floorwood[3]),
        (11, 8, floorwood[1]),
    ]
    for sx, sy, _ in stick1_shaft:
        if (sx, sy + 1) in all_skin:
            set_px(px, sx, sy + 1, kinari[2])
    for hx, hy in ((12, 9), (13, 9), (14, 8)):
        if (hx, hy) in all_skin:
            set_px(px, hx, hy, kinari[1])

    for sx, sy, col in stick1_shaft:
        set_px(px, sx, sy, col)
    # 2x2 round mallet beater head 1
    set_px(px, 12, 7, maple[5])
    set_px(px, 13, 7, maple[3])
    set_px(px, 12, 8, maple[3])
    set_px(px, 13, 8, maple[0])

    # Drumstick 2 across Small Drumhead: shaft from front-right lip (29,15) up-left to mallet head at (20..21, 11..12)
    stick2_shaft = [
        (29, 15, floorwood[0]),
        (28, 15, floorwood[2]),
        (27, 14, floorwood[4]),
        (26, 14, floorwood[2]),
        (25, 13, floorwood[4]),
        (24, 13, floorwood[2]),
        (23, 12, floorwood[3]),
        (22, 12, floorwood[1]),
    ]
    for sx, sy, _ in stick2_shaft:
        if (sx, sy + 1) in all_skin:
            set_px(px, sx, sy + 1, kinari[2])
    for hx, hy in ((20, 13), (21, 13), (19, 12)):
        if (hx, hy) in all_skin:
            set_px(px, hx, hy, kinari[1])

    for sx, sy, col in stick2_shaft:
        set_px(px, sx, sy, col)
    # 2x2 round mallet beater head 2
    set_px(px, 20, 11, maple[5])
    set_px(px, 21, 11, maple[3])
    set_px(px, 20, 12, maple[3])
    set_px(px, 21, 12, maple[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python generate_sprites.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-fairy-spinning-sycamore-toy": draw_spinning_sycamore_toy(),
        "fa-fairy-thimble-kettledrums": draw_thimble_kettledrums(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()