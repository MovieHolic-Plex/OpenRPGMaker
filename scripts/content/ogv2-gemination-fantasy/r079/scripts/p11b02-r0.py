import math
import os
import random
import sys
from PIL import Image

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
ALLOWED_RGB = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put_px(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def neighbors4(x, y):
    return ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))


def mask_has_outside_neighbor(mask, x, y):
    for nx, ny in neighbors4(x, y):
        if nx < 0 or nx >= 32 or ny < 0 or ny >= 32 or not mask[ny][nx]:
            return True
    return False


def draw_contact_shadow(px, cx, cy, rx, ry):
    for y in range(32):
        for x in range(32):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d <= 1.0:
                if d >= 0.72:
                    put_px(px, x, y, PAL["pavement"][0])
                else:
                    put_px(px, x, y, PAL["asphalt"][0])


def draw_sunflower_parade_shield():
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # 1. Ground contact shadow under the wooden stand base
    draw_contact_shadow(px, 15.5, 28.2, 12.0, 2.2)

    # 2. Short horizontal 3/4 wooden display stand plinth (solid wooden base, no legs)
    stand_mask = [[False] * 32 for _ in range(32)]
    for y in range(21, 29):
        if y == 21:
            x0, x1 = 7, 24
        elif y in (22, 23):
            x0, x1 = 6, 25
        elif y in (24, 25, 26, 27):
            x0, x1 = 5, 26
        else:
            x0, x1 = 6, 25
        for x in range(x0, x1 + 1):
            stand_mask[y][x] = True

    for y in range(21, 29):
        for x in range(32):
            if not stand_mask[y][x]:
                continue
            if mask_has_outside_neighbor(stand_mask, x, y):
                put_px(px, x, y, PAL["wood"][0])
            elif y <= 24:
                # Visible 3/4 horizontal top deck of wooden stand
                if 11 <= x <= 20 and y >= 23:
                    col = PAL["wood"][2] if x <= 15 else PAL["wood"][1]
                elif x <= 12:
                    col = PAL["cedar"][4] if (y % 2 == 0) else PAL["cedar"][3]
                elif x <= 19:
                    col = PAL["cedar"][3] if (y % 2 == 0) else PAL["wood"][4]
                else:
                    col = PAL["wood"][4] if (y % 2 == 0) else PAL["wood"][3]
                put_px(px, x, y, col)
            elif y == 25:
                # Lit front bevel edge between top plane and front vertical face
                if x <= 13:
                    col = PAL["cedar"][5]
                elif x <= 19:
                    col = PAL["cedar"][4]
                else:
                    col = PAL["cedar"][2]
                put_px(px, x, y, col)
            else:
                # Front vertical plinth apron (solid horizontal block)
                if y == 27 and 7 <= x <= 12:
                    col = PAL["wood"][4]
                elif x <= 13:
                    col = PAL["wood"][3]
                elif x <= 19:
                    col = PAL["wood"][2]
                else:
                    col = PAL["wood"][1]
                put_px(px, x, y, col)

    # 3. Tilted round wooden parade shield in 3/4 top-down view
    # Rear/top cylinder offset upward by 3.2px reveals a thick wooden upper edge plane
    cx = 15.5
    cy_front = 14.5
    cy_back = 11.3
    rx = 11.5
    ry = 9.0

    cyl_mask = [[False] * 32 for _ in range(32)]
    front_mask = [[False] * 32 for _ in range(32)]

    for y in range(32):
        for x in range(32):
            d_front = math.hypot((x - cx) / rx, (y - cy_front) / ry)
            d_back = math.hypot((x - cx) / rx, (y - cy_back) / ry)
            in_bridge = (cy_back <= y <= cy_front) and (abs(x - cx) <= rx)
            if d_front <= 1.0:
                front_mask[y][x] = True
            if d_front <= 1.0 or d_back <= 1.0 or in_bridge:
                cyl_mask[y][x] = True

    # Draw visible 3/4 top thickness plane of the tilted wooden shield
    for y in range(32):
        for x in range(32):
            if not cyl_mask[y][x] or front_mask[y][x]:
                continue
            if mask_has_outside_neighbor(cyl_mask, x, y):
                if x <= 15 and y <= 11:
                    put_px(px, x, y, PAL["cedar"][0])
                else:
                    put_px(px, x, y, PAL["wood"][0])
            else:
                # Shaded curved wooden top thickness with subtle plank joints
                if x in (10, 16, 21):
                    col = PAL["cedar"][3] if x <= 16 else PAL["wood"][2]
                elif x <= 10:
                    col = PAL["cedar"][5]
                elif x <= 14:
                    col = PAL["cedar"][6] if y <= 4 else PAL["cedar"][5]
                elif x <= 18:
                    col = PAL["cedar"][4]
                elif x <= 22:
                    col = PAL["wood"][4]
                else:
                    col = PAL["wood"][3] if y <= 9 else PAL["wood"][2]
                put_px(px, x, y, col)

    # Precompute shield front-face coordinates and 8 blunt sunflower petals
    petal_mask = [[False] * 32 for _ in range(32)]
    petal_idx = [[-1] * 32 for _ in range(32)]
    petal_u = [[0.0] * 32 for _ in range(32)]
    ur_grid = [[0.0] * 32 for _ in range(32)]
    ux_grid = [[0.0] * 32 for _ in range(32)]
    uy_grid = [[0.0] * 32 for _ in range(32)]

    aspect = rx / ry
    half_sector = math.pi / 8.0
    full_sector = math.pi / 4.0

    for y in range(32):
        for x in range(32):
            if not front_mask[y][x]:
                continue
            ux = x - cx
            uy = (y - cy_front) * aspect
            ur = math.hypot(ux, uy)
            ux_grid[y][x] = ux
            uy_grid[y][x] = uy
            ur_grid[y][x] = ur

            angle = math.atan2(uy, ux)
            s_pos = (angle + half_sector) % (2.0 * math.pi)
            p_id = int(s_pos // full_sector) % 8
            local_a = (s_pos % full_sector) - half_sector
            u_frac = abs(local_a) / half_sector

            # Blunt outer petal contour with distinct V-notches inside the wooden shield rim
            if u_frac <= 0.64:
                r_outer = 8.65 - 0.25 * ((u_frac / 0.64) ** 2)
            else:
                t = (u_frac - 0.64) / 0.36
                r_outer = 8.40 - 1.95 * (t ** 1.45)

            if 3.4 <= ur <= r_outer:
                petal_mask[y][x] = True
                petal_idx[y][x] = p_id
                petal_u[y][x] = u_frac

    # Render shield front face: wooden rim, dark recessed wooden board, 8 yellow petals
    for y in range(32):
        for x in range(32):
            if not front_mask[y][x]:
                continue
            ux = ux_grid[y][x]
            uy = uy_grid[y][x]
            ur = ur_grid[y][x]

            if mask_has_outside_neighbor(front_mask, x, y):
                if mask_has_outside_neighbor(cyl_mask, x, y):
                    put_px(px, x, y, PAL["wood"][0])
                else:
                    # Crisp lit front bevel edge separating top plane from front face
                    if x <= 16:
                        put_px(px, x, y, PAL["cedar"][5])
                    elif x <= 22:
                        put_px(px, x, y, PAL["cedar"][3])
                    else:
                        put_px(px, x, y, PAL["wood"][3])
                continue

            if ur >= 9.0:
                # Raised wooden shield rim
                if ur < 9.55:
                    # Inner bevel step around the recessed painted board
                    col = PAL["wood"][1] if (ux + uy < 0.0) else PAL["cedar"][3]
                else:
                    light = (-0.7 * ux - 0.7 * uy) / 11.5
                    if light > 0.45:
                        col = PAL["cedar"][4]
                    elif light > 0.05:
                        col = PAL["cedar"][3]
                    elif light > -0.35:
                        col = PAL["wood"][4]
                    else:
                        col = PAL["wood"][2]
                put_px(px, x, y, col)
            elif not petal_mask[y][x]:
                # Dark painted/lacquered wooden shield field visible around blunt petal tips
                col = PAL["wood"][1] if (ux + uy < 1.5) else PAL["wood"][2]
                put_px(px, x, y, col)
            else:
                # Painted blunt yellow sunflower petal inside the shield
                is_petal_outline = False
                for nx, ny in neighbors4(x, y):
                    if not (0 <= nx < 32 and 0 <= ny < 32):
                        continue
                    if not petal_mask[ny][nx]:
                        if ur_grid[ny][nx] > 5.2:
                            is_petal_outline = True
                            break
                    elif petal_idx[ny][nx] != petal_idx[y][x]:
                        if petal_u[y][x] > petal_u[ny][nx]:
                            is_petal_outline = True
                            break

                if is_petal_outline:
                    put_px(px, x, y, PAL["yellow"][0])
                else:
                    g_light = (-0.707 * ux - 0.707 * uy) / 8.6
                    spine = 1.0 - petal_u[y][x]
                    score = 0.62 * g_light + 0.32 * spine
                    if score > 0.56:
                        y_idx = 5
                    elif score > 0.22:
                        y_idx = 4
                    elif score > -0.14:
                        y_idx = 3
                    elif score > -0.46:
                        y_idx = 2
                    else:
                        y_idx = 1

                    # Cast shadow down-right from the protruding central boss
                    d_boss_shadow = math.hypot((x - 16.3) / 4.2, (y - 15.1) / 3.4)
                    if d_boss_shadow <= 1.0:
                        y_idx = max(1, y_idx - 2)

                    put_px(px, x, y, PAL["yellow"][y_idx])

    # Small metal shield rivets on the wooden rim
    rivets = [
        (6, 12, True),
        (12, 7, True),
        (19, 7, True),
        (25, 12, False),
        (25, 17, False),
        (19, 22, False),
        (12, 22, False),
        (6, 17, True),
    ]
    for rx_p, ry_p, is_lit in rivets:
        if front_mask[ry_p][rx_p] and not mask_has_outside_neighbor(front_mask, rx_p, ry_p):
            put_px(px, rx_p, ry_p, PAL["steel"][5] if is_lit else PAL["steel"][3])

    # 4. Thick brown central shield boss (protruding 3D dome shifted slightly up-left)
    boss_cx, boss_cy = 15.2, 13.9
    boss_rx, boss_ry = 4.1, 3.4
    boss_mask = [[False] * 32 for _ in range(32)]
    for y in range(32):
        for x in range(32):
            if math.hypot((x - boss_cx) / boss_rx, (y - boss_cy) / boss_ry) <= 1.0:
                boss_mask[y][x] = True

    for y in range(32):
        for x in range(32):
            if not boss_mask[y][x]:
                continue
            bx = (x - boss_cx) / boss_rx
            by = (y - boss_cy) / boss_ry
            if mask_has_outside_neighbor(boss_mask, x, y):
                put_px(px, x, y, PAL["cha"][1] if (bx + by < -0.3) else PAL["cha"][0])
            else:
                br2 = min(1.0, bx * bx + by * by)
                bz = math.sqrt(max(0.0, 1.0 - br2))
                ndotl = -0.55 * bx - 0.55 * by + 0.62 * bz
                stipple = 0.07 if ((x + y) % 2 == 0 and br2 < 0.45) else -0.04
                val = ndotl + stipple
                if val > 0.78:
                    col = PAL["cha"][6]
                elif val > 0.56:
                    col = PAL["cha"][5]
                elif val > 0.34:
                    col = PAL["cha"][4]
                elif val > 0.12:
                    col = PAL["cha"][3]
                elif val > -0.12:
                    col = PAL["cha"][2]
                else:
                    col = PAL["cha"][1]
                put_px(px, x, y, col)

    # 5. Front wooden cradle chocks on top of the stand holding the lower shield rim upright
    for x in range(11, 21):
        put_px(px, x, 24, PAL["wood"][0])

    # Left wooden chock block (x = 7..10, y = 21..24)
    for y in range(21, 25):
        for x in range(7, 11):
            if y == 21 or x in (7, 10):
                put_px(px, x, y, PAL["wood"][0])
            elif y == 22:
                put_px(px, x, y, PAL["cedar"][5] if x == 8 else PAL["cedar"][4])
            else:
                put_px(px, x, y, PAL["wood"][4] if x == 8 else PAL["wood"][3])

    # Right wooden chock block (x = 21..24, y = 21..24)
    for y in range(21, 25):
        for x in range(21, 25):
            if y == 21 or x in (21, 24):
                put_px(px, x, y, PAL["wood"][0])
            elif y == 22:
                put_px(px, x, y, PAL["cedar"][3] if x == 22 else PAL["wood"][4])
            else:
                put_px(px, x, y, PAL["wood"][2] if x == 22 else PAL["wood"][1])

    return img


def draw_small_berry_wheel_4x4(px, x0, y0, shaded=False):
    # 4x4 round berry/red-wood wheel (corners omitted -> 12px circle) with wooden hub peg
    for dy in range(4):
        for dx in range(4):
            if (dx in (0, 3)) and (dy in (0, 3)):
                continue
            x, y = x0 + dx, y0 + dy
            is_border = (dy == 0) or (dy == 3) or (dx == 0) or (dx == 3)
            if is_border:
                if dx + dy <= 2 and not shaded:
                    put_px(px, x, y, PAL["red"][0])
                else:
                    put_px(px, x, y, PAL["maple"][0])
            else:
                if dx == 1 and dy == 1:
                    put_px(px, x, y, PAL["red"][3] if shaded else PAL["red"][4])
                elif dx == 1 and dy == 2:
                    # Wooden axle peg
                    put_px(px, x, y, PAL["cedar"][4] if shaded else PAL["cedar"][5])
                elif dx == 2 and dy == 1:
                    put_px(px, x, y, PAL["red"][2] if shaded else PAL["red"][3])
                else:
                    put_px(px, x, y, PAL["red"][1])


def draw_front_berry_wheel_5x5(px, x0, y0, shaded=False):
    # 5x5 round red-berry wheel (corners omitted -> 21px circle) with wooden axle hub center
    for dy in range(5):
        for dx in range(5):
            if (dx in (0, 4)) and (dy in (0, 4)):
                continue
            x, y = x0 + dx, y0 + dy
            is_border = (
                dy == 0
                or dy == 4
                or dx == 0
                or dx == 4
            )
            if is_border:
                if dx + dy <= 3:
                    put_px(px, x, y, PAL["red"][0])
                else:
                    put_px(px, x, y, PAL["maple"][0])
            elif dx == 2 and dy == 2:
                # Wooden axle hub pin
                put_px(px, x, y, PAL["cedar"][5] if not shaded else PAL["cedar"][4])
            elif dx == 1 and dy == 1:
                put_px(px, x, y, PAL["red"][5] if not shaded else PAL["red"][4])
            elif (dx == 2 and dy == 1) or (dx == 1 and dy == 2):
                put_px(px, x, y, PAL["red"][3])
            elif (dx == 3 and dy == 1) or (dx == 1 and dy == 3):
                put_px(px, x, y, PAL["red"][2])
            elif dx == 3 and dy == 3:
                put_px(px, x, y, PAL["maple"][1])
            else:
                put_px(px, x, y, PAL["red"][1])


def draw_walnut_baby_walker():
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque contact shadow underneath the four-wheeled walker
    draw_contact_shadow(px, 15.5, 27.2, 12.2, 2.2)

    # 2. Back pair of short angled wooden caster legs and round red-berry wheels
    # Back-left short leg (splayed gently to x = 4..7, y = 21..24)
    for i, y in enumerate(range(17, 22)):
        xc = 7 - (i // 2)
        put_px(px, xc - 1, y, PAL["wood"][0])
        put_px(px, xc, y, PAL["wood"][4])
        put_px(px, xc + 1, y, PAL["wood"][0])
    draw_small_berry_wheel_4x4(px, 4, 21, shaded=False)

    # Back-right short leg (splayed gently to x = 24..27, y = 21..24)
    for i, y in enumerate(range(17, 22)):
        xc = 24 + (i // 2)
        put_px(px, xc - 1, y, PAL["wood"][0])
        put_px(px, xc, y, PAL["wood"][2])
        put_px(px, xc + 1, y, PAL["wood"][0])
    draw_small_berry_wheel_4x4(px, 24, 21, shaded=True)

    # 3. Giant walnut shell half seen from the side in 3/4 top-down view (solid shell, NO holes)
    shell_mask = [[False] * 32 for _ in range(32)]
    y_front_rim_col = [0.0] * 32
    y_top_rim_col = [0.0] * 32
    y_belly_col = [0.0] * 32

    for x in range(3, 29):
        t = (x - 15.0) / 12.6
        prof = math.sqrt(max(0.0, 1.0 - ((t / 1.05) ** 2)))
        # Plump left walnut base, gently tapered walnut beak at right (x = 28)
        pinch = 1.0 - 0.34 * (max(0.0, t) ** 1.8)
        wf = prof * pinch

        y_top = 10.2 - 4.1 * wf
        y_front = 10.2 + 4.3 * wf
        belly_d = (
            7.7
            * (math.sqrt(max(0.0, 1.0 - ((t / 1.04) ** 2))) ** 0.85)
            * (1.0 - 0.36 * (max(0.0, t) ** 2.0))
        )
        y_bot = y_front + belly_d

        y_top_rim_col[x] = y_top
        y_front_rim_col[x] = y_front
        y_belly_col[x] = y_bot

        for y in range(32):
            if y_top <= y <= y_bot:
                shell_mask[y][x] = True

    for y in range(32):
        for x in range(3, 29):
            if not shell_mask[y][x]:
                continue
            if mask_has_outside_neighbor(shell_mask, x, y):
                if x <= 14 and y <= 10:
                    put_px(px, x, y, PAL["cedar"][0])
                else:
                    put_px(px, x, y, PAL["wood"][0])
                continue

            y_front = y_front_rim_col[x]
            if y <= y_front + 0.75:
                # Flat woody split-seam rim flange of the walnut half-shell
                if x in (25, 26) and y == 10:
                    put_px(px, x, y, PAL["wood"][3])
                elif x <= 14:
                    put_px(px, x, y, PAL["cedar"][5])
                elif x <= 22:
                    put_px(px, x, y, PAL["cedar"][4])
                else:
                    put_px(px, x, y, PAL["cedar"][3])
            elif y <= y_front + 1.75:
                # Crisp undercut crease directly beneath the walnut split-seam lip
                put_px(px, x, y, PAL["wood"][2] if x <= 16 else PAL["wood"][1])
            else:
                # Curved walnut exterior belly with wavy shell ridges (no holes, no dark dots)
                nx = (x - 14.8) / 13.0
                ny = (y - 11.0) / 11.5
                nz = math.sqrt(max(0.08, 1.0 - 0.65 * nx * nx - 0.72 * ny * ny))
                base_l = -0.55 * nx - 0.45 * ny + 0.70 * nz

                # Flowing longitudinal walnut shell ridges converging toward right walnut tip
                ridge = 0.14 * math.sin(
                    1.4 * (y - 11.2) * (1.0 + 0.32 * nx) + 0.65 * math.sin(0.5 * x)
                ) + 0.07 * math.cos(0.6 * x - 0.75 * y)
                val = base_l + ridge

                if val > 0.72:
                    col = PAL["cedar"][5]
                elif val > 0.54:
                    col = PAL["cedar"][4]
                elif val > 0.36:
                    col = PAL["wood"][5]
                elif val > 0.18:
                    col = PAL["wood"][4]
                elif val > 0.00:
                    col = PAL["wood"][3]
                elif val > -0.20:
                    col = PAL["wood"][2]
                else:
                    col = PAL["wood"][1]
                put_px(px, x, y, col)

    # 4. Open 3/4 top seat with plush cream cloth pad (single smooth hollow seat well)
    pad_cx, pad_cy = 14.2, 9.3
    pad_rx, pad_ry = 9.6, 4.2
    hole_cx, hole_cy = 14.5, 9.2
    hole_rx, hole_ry = 5.7, 2.05

    pad_mask = [[False] * 32 for _ in range(32)]
    hole_mask = [[False] * 32 for _ in range(32)]

    for y in range(32):
        for x in range(32):
            # Slight raised padded backrest bolster curve on the left-rear of the baby seat
            backrest_lift = 1.15 * max(0.0, (14.5 - x) / 9.5) if y < 9 else 0.0
            dp = math.hypot((x - pad_cx) / pad_rx, (y + backrest_lift * 0.55 - pad_cy) / pad_ry)
            if dp <= 1.0:
                pad_mask[y][x] = True

            dh = math.hypot((x - hole_cx) / hole_rx, (y - hole_cy) / hole_ry)
            if dh <= 1.0:
                hole_mask[y][x] = True

    for y in range(32):
        for x in range(32):
            if not pad_mask[y][x]:
                continue

            if hole_mask[y][x]:
                # Single smooth concave open seat interior (top-left overhang shadow -> lit far inner wall)
                hx = (x - hole_cx) / hole_rx
                hy = (y - hole_cy) / hole_ry
                if hx + hy < -0.35:
                    col = PAL["kinari"][0]
                elif hx + hy < 0.20:
                    col = PAL["cream"][0]
                elif hx > 0.35 and hy < 0.25:
                    col = PAL["cream"][2]
                else:
                    col = PAL["cream"][1]
                put_px(px, x, y, col)
                continue

            if mask_has_outside_neighbor(pad_mask, x, y):
                put_px(px, x, y, PAL["cream"][0])
                continue

            # Check if adjacent to the open seat inner rim
            near_hole = False
            for nx_p, ny_p in neighbors4(x, y):
                if 0 <= nx_p < 32 and 0 <= ny_p < 32 and hole_mask[ny_p][nx_p]:
                    near_hole = True
                    break

            bx = (x - pad_cx) / pad_rx
            by = (y - pad_cy) / pad_ry

            if near_hole:
                col = PAL["cream"][2] if (bx + by > 0.1) else PAL["cream"][1]
                put_px(px, x, y, col)
                continue

            # Soft quilted cloth pleats around the cream seat bolster
            ang = math.atan2(by, bx)
            is_pleat = any(
                abs(((ang - a + math.pi) % (2 * math.pi)) - math.pi) < 0.11
                for a in (-2.3, -1.1, 0.2, 1.35, 2.45)
            )

            light = -0.60 * bx - 0.55 * by + 0.35
            if is_pleat:
                light -= 0.28

            if light > 0.62:
                col = PAL["cream"][6]
            elif light > 0.32:
                col = PAL["cream"][5]
            elif light > 0.04:
                col = PAL["cream"][4]
            elif light > -0.24:
                col = PAL["cream"][3]
            else:
                col = PAL["cream"][2]
            put_px(px, x, y, col)

    # 5. Front pair of short wooden caster legs and round red-berry wheels
    # Front-left short wooden leg (x = 10..12, y = 20..24) + 5x5 wheel (x = 9..13, y = 24..28)
    for x in range(10, 13):
        put_px(px, x, 20, PAL["wood"][0])
    for y in range(21, 25):
        put_px(px, 10, y, PAL["wood"][0])
        put_px(px, 11, y, PAL["cedar"][4] if y <= 22 else PAL["wood"][4])
        put_px(px, 12, y, PAL["wood"][0])
    draw_front_berry_wheel_5x5(px, 9, 24, shaded=False)

    # Front-right short wooden leg (x = 19..21, y = 20..24) + 5x5 wheel (x = 18..22, y = 24..28)
    for x in range(19, 22):
        put_px(px, x, 20, PAL["wood"][0])
    for y in range(21, 25):
        put_px(px, 19, y, PAL["wood"][0])
        put_px(px, 20, y, PAL["wood"][4] if y <= 22 else PAL["wood"][3])
        put_px(px, 21, y, PAL["wood"][0])
    draw_front_berry_wheel_5x5(px, 18, 24, shaded=True)

    return img


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-sunflower-parade-shield": draw_sunflower_parade_shield(),
        "fa-walnut-baby-walker": draw_walnut_baby_walker(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()