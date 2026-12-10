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


def hex_to_rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


HEX_RGBA = {}
ALLOWED_RGB = set()
for _ramp in PALETTE.values():
    for _hex in _ramp:
        _rgb = hex_to_rgb(_hex)
        HEX_RGBA[_hex] = (_rgb[0], _rgb[1], _rgb[2], 255)
        ALLOWED_RGB.add(_rgb)


def put(img, x, y, hex_color):
    if 0 <= x < 32 and 0 <= y < 32:
        img.putpixel((x, y), HEX_RGBA[hex_color])


def is_boundary(mask, x, y):
    if not mask[y][x]:
        return False
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= 32 or ny < 0 or ny >= 32 or not mask[ny][nx]:
            return True
    return False


def validate_sprite(img):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"Invalid mode/size: {img.mode} {img.size}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_tarred_crow_nest():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = PALETTE["kuro"]
    steel = PALETTE["steel"]
    darkwood = PALETTE["darkwood"]
    asphalt = PALETTE["asphalt"]

    cx = 15.5
    cy_top, rx_top, ry_top = 9.0, 13.5, 5.0
    cy_bot, rx_bot, ry_bot = 24.5, 9.5, 3.5

    # 1. Soft stepped opaque contact shadow on the quay
    for y in range(21, 31):
        for x in range(4, 29):
            d = ((x - 16.2) / 10.6) ** 2 + ((y - 25.6) / 4.0) ** 2
            if d <= 1.0:
                put(img, x, y, asphalt[0] if d < 0.76 else asphalt[1])

    # 2. Inner cavity (empty oval opening + area visible through deep boarding notch)
    for y in range(5, 25):
        for x in range(3, 29):
            in_top_opening = ((x - cx) / 11.3) ** 2 + ((y - 9.2) / 3.6) ** 2 <= 1.0
            in_notch_cavity = (12 <= x <= 19) and (9 <= y <= 22)
            if in_top_opening or in_notch_cavity:
                floor_dx = (x - cx) / 8.5
                y_floor = 18.6 - 2.2 * math.sqrt(max(0.0, 1.0 - min(1.0, floor_dx * floor_dx)))
                if y >= y_floor:
                    # Recessed dark wooden floorboards at bottom of empty basket
                    nx = (x - cx) / 8.5
                    if (y == 19 or y == 21):
                        col = darkwood[0]
                    elif abs(x - 15.5) <= 1.6 and 19 <= y <= 20:
                        col = steel[2] if x >= 16 else steel[1]
                    else:
                        if nx < -0.2:
                            col = darkwood[1]
                        elif nx < 0.35:
                            col = darkwood[2]
                        else:
                            col = darkwood[3]
                    put(img, x, y, col)
                else:
                    # Inner back wall of flared black staves (top-left light hits right inner wall)
                    t_est = max(0.0, min(1.0, (y - 5.5) / 14.0))
                    rx_in_t = 11.2 - 3.0 * t_est
                    u_in = (x - cx) / max(1.0, rx_in_t)
                    stave_phase = (u_in + 1.0) * 5.0
                    is_seam = abs(stave_phase - round(stave_phase)) < 0.13
                    if is_seam or y <= 6:
                        col = kuro[0]
                    elif 12 <= y <= 13:
                        # Inner iron/tarred batten band on back wall
                        col = kuro[1] if u_in < 0.0 else (kuro[3] if u_in > 0.3 else kuro[2])
                    else:
                        if u_in < -0.25:
                            col = kuro[0] if y > 13 else kuro[1]
                        elif u_in < 0.15:
                            col = kuro[1] if y > 14 else kuro[2]
                        elif u_in < 0.55:
                            col = kuro[2] if y > 15 else kuro[3]
                        else:
                            col = kuro[3] if y > 14 else kuro[4]
                    put(img, x, y, col)

    # 3. Back half of the thick tarred top rim rail
    for y in range(3, 12):
        for x in range(2, 30):
            if y <= 9.5:
                d_out = ((x - cx) / rx_top) ** 2 + ((y - cy_top) / ry_top) ** 2
                d_in = ((x - cx) / 11.0) ** 2 + ((y - 9.3) / 3.4) ** 2
                if d_out <= 1.0 and d_in >= 1.0:
                    if d_out >= 0.83 or d_in <= 1.24:
                        col = kuro[0]
                    else:
                        nx = (x - cx) / rx_top
                        if nx < -0.35:
                            col = kuro[5] if y <= 6 else kuro[4]
                        elif nx < 0.15:
                            col = kuro[6] if (x in (11, 12, 13) and y == 5) else kuro[4]
                        elif nx < 0.6:
                            col = kuro[3]
                        else:
                            col = kuro[2]
                    put(img, x, y, col)

    # 4. Flared exterior front wall with deep boarding notch in the near rim
    front_mask = [[False] * 32 for _ in range(32)]
    front_t = [[0.0] * 32 for _ in range(32)]
    front_u = [[0.0] * 32 for _ in range(32)]

    for y in range(9, 29):
        for x in range(2, 30):
            dx = abs(x - cx)
            if dx > rx_top:
                continue
            t_hi = min(1.0, (rx_top - dx) / (rx_top - rx_bot)) if dx > rx_bot else 1.0
            t_lo = 0.0
            rx0 = rx_top - (rx_top - rx_bot) * t_lo
            ry0 = ry_top - (ry_top - ry_bot) * t_lo
            cy0 = cy_top + (cy_bot - cy_top) * t_lo
            y0 = cy0 + ry0 * math.sqrt(max(0.0, 1.0 - (dx / rx0) ** 2))

            rx1 = rx_top - (rx_top - rx_bot) * t_hi
            ry1 = ry_top - (ry_top - ry_bot) * t_hi
            cy1 = cy_top + (cy_bot - cy_top) * t_hi
            y1 = cy1 + ry1 * math.sqrt(max(0.0, 1.0 - min(1.0, (dx / rx1) ** 2)))

            if y0 - 0.55 <= y <= y1 + 0.45:
                lo, hi = t_lo, t_hi
                for _ in range(18):
                    mid = 0.5 * (lo + hi)
                    rxm = rx_top - (rx_top - rx_bot) * mid
                    rym = ry_top - (ry_top - ry_bot) * mid
                    cym = cy_top + (cy_bot - cy_top) * mid
                    ym = cym + rym * math.sqrt(max(0.0, 1.0 - min(1.0, (dx / rxm) ** 2)))
                    if ym < y:
                        lo = mid
                    else:
                        hi = mid
                t_val = 0.5 * (lo + hi)
                rxt = rx_top - (rx_top - rx_bot) * t_val
                u_val = (x - cx) / rxt

                # Deep U/trapezoid boarding notch cut out of the near front rim
                notch_half_w = 0.255 - 0.03 * t_val
                if t_val < 0.54 and abs(u_val) < notch_half_w:
                    continue

                front_mask[y][x] = True
                front_t[y][x] = t_val
                front_u[y][x] = u_val

    for y in range(9, 29):
        for x in range(2, 30):
            if not front_mask[y][x]:
                continue
            t_val = front_t[y][x]
            u_val = front_u[y][x]
            notch_half_w = 0.255 - 0.03 * t_val

            is_hoop_mid = 0.34 <= t_val <= 0.45
            is_hoop_low = 0.76 <= t_val <= 0.87

            # Silhouette & notch boundary check
            on_edge = is_boundary(front_mask, x, y)
            near_right_notch_wall = (t_val < 0.56) and (notch_half_w <= u_val <= notch_half_w + 0.095)
            near_left_notch_wall = (t_val < 0.56) and (-notch_half_w - 0.08 <= u_val <= -notch_half_w)
            on_notch_sill = (0.54 <= t_val <= 0.62) and (abs(u_val) <= notch_half_w + 0.04)

            if on_edge:
                if is_hoop_mid or is_hoop_low:
                    col = steel[0]
                else:
                    col = kuro[0]
            elif on_notch_sill:
                # Lit horizontal step threshold at bottom of boarding notch
                col = steel[4] if u_val < 0.05 else steel[3]
            elif near_right_notch_wall:
                # Right notch cut-wall faces top-left light directly
                col = kuro[5] if t_val < 0.25 else kuro[4]
            elif near_left_notch_wall:
                col = kuro[1]
            elif t_val <= 0.11:
                # Front left & right segments of the thick tarred top rim rail
                if u_val < -0.55:
                    col = kuro[5]
                elif u_val < -0.25:
                    col = kuro[6] if t_val < 0.06 else kuro[4]
                elif u_val < 0.55:
                    col = kuro[3]
                else:
                    col = kuro[2]
            elif is_hoop_mid or is_hoop_low:
                # Tarred/iron binding hoops with rivets
                stave_pos = (u_val + 1.0) * 5.5
                near_rivet = abs(stave_pos - round(stave_pos) - 0.5) < 0.12
                if u_val < -0.45:
                    col = steel[5] if near_rivet else steel[4]
                elif u_val < 0.05:
                    col = steel[4] if near_rivet else steel[3]
                elif u_val < 0.55:
                    col = steel[3] if near_rivet else steel[2]
                else:
                    col = steel[2] if near_rivet else steel[1]
            else:
                # Individual flared black tarred wooden staves
                stave_pos = (u_val + 1.0) * 5.5
                frac = stave_pos - math.floor(stave_pos)
                if frac < 0.16:
                    col = kuro[0] if u_val > -0.1 else kuro[1]
                else:
                    local_sheen = frac < 0.42
                    if u_val < -0.55:
                        col = kuro[4] if (local_sheen and t_val < 0.55) else kuro[3]
                    elif u_val < -0.15:
                        col = kuro[5] if (local_sheen and t_val < 0.32) else (kuro[4] if local_sheen else kuro[3])
                    elif u_val < 0.28:
                        col = kuro[3] if local_sheen else kuro[2]
                    elif u_val < 0.68:
                        col = kuro[2] if local_sheen else kuro[1]
                    else:
                        col = kuro[1]
            put(img, x, y, col)

    # 5. Reinforced iron corner brackets/rivets flanking the boarding notch rim caps
    put(img, 11, 14, steel[5])
    put(img, 11, 15, steel[2])
    put(img, 20, 14, steel[4])
    put(img, 20, 15, steel[1])
    # Hoop terminal rivets beside the boarding notch
    put(img, 11, 18, steel[5])
    put(img, 20, 18, steel[3])

    return img


def draw_coconut(img, cx, cy, rx, ry, angle_deg, eye_side=1):
    wood = PALETTE["wood"]
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    mask = [[False] * 32 for _ in range(32)]
    coords = {}
    for y in range(max(0, int(cy - ry - 2)), min(32, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(32, int(cx + rx + 3))):
            dx, dy = x - cx, y - cy
            ux = (dx * ca + dy * sa) / rx
            uy = (-dx * sa + dy * ca) / ry
            # Slight ovoid coconut taper toward one pole
            taper = 1.0 - 0.08 * ux * eye_side
            d2 = ux * ux + (uy / max(0.7, taper)) ** 2
            if d2 <= 1.0:
                mask[y][x] = True
                coords[(x, y)] = (dx / rx, dy / ry, ux, uy, d2)

    for (x, y), (nx, ny, ux, uy, d2) in coords.items():
        if is_boundary(mask, x, y):
            put(img, x, y, wood[0])
            continue
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
        light = -0.58 * nx - 0.62 * ny + 0.53 * nz
        # Fibrous longitudinal husk ridges
        ridge = math.sin(uy * 6.5 + ux * 1.5) * 0.08
        val = light + ridge
        if val > 0.66:
            col = wood[6] if val > 0.78 else wood[5]
        elif val > 0.42:
            col = wood[4]
        elif val > 0.14:
            col = wood[3]
        elif val > -0.15:
            col = wood[2]
        else:
            col = wood[1]
        put(img, x, y, col)

    # Three characteristic dark coconut "eyes" clustered near one end
    ex = int(round(cx + eye_side * rx * 0.36 * ca))
    ey = int(round(cy + eye_side * rx * 0.36 * sa))
    for ox, oy in ((0, -1), (1, 1), (-1, 1)):
        px, py = ex + ox, ey + oy
        if 0 <= px < 32 and 0 <= py < 32 and mask[py][px] and not is_boundary(mask, px, py):
            put(img, px, py, wood[0])


def draw_split_coconut_sack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    straw = PALETTE["straw"]
    asphalt = PALETTE["asphalt"]

    # 1. Soft opaque contact shadow under slumped sack and spilled coconuts
    for y in range(20, 31):
        for x in range(3, 31):
            d_sack = ((x - 12.5) / 9.8) ** 2 + ((y - 23.8) / 3.8) ** 2
            d_coco = ((x - 22.0) / 8.8) ** 2 + ((y - 24.8) / 4.0) ** 2
            d = min(d_sack, d_coco)
            if d <= 1.0:
                put(img, x, y, asphalt[0] if d < 0.72 else asphalt[1])

    # 2. Lower torn burlap apron splayed under the coconuts
    apron_pts = [(13, 21), (26, 17), (30, 22), (27, 25), (26, 28), (21, 26), (18, 28), (13, 26)]
    apron_img = Image.new("L", (32, 32), 0)
    ImageDraw.Draw(apron_img).polygon(apron_pts, fill=255)
    apron_mask = [[apron_img.getpixel((x, y)) > 0 for x in range(32)] for y in range(32)]
    for y in range(16, 30):
        for x in range(12, 31):
            if not apron_mask[y][x]:
                continue
            if is_boundary(apron_mask, x, y):
                put(img, x, y, straw[0])
            else:
                if x >= 27 and y <= 23:
                    col = straw[3] if (x + y) % 2 == 0 else straw[4]
                elif y >= 26:
                    col = straw[2] if (x + y) % 2 == 0 else straw[3]
                else:
                    col = straw[1]
                put(img, x, y, col)

    # 3. Slumped coarse tan burlap sack body (closed left ears -> bulging middle -> wide torn right mouth)
    sack_mask = [[False] * 32 for _ in range(32)]
    ear_img = Image.new("L", (32, 32), 0)
    edraw = ImageDraw.Draw(ear_img)
    # Gathered tied/stitched bottom corners ("ears") on the left end
    edraw.polygon([(2, 9), (7, 8), (7, 13), (3, 13)], fill=255)
    edraw.polygon([(2, 21), (4, 17), (8, 18), (6, 23)], fill=255)
    # Jagged torn flaps on right mouth
    edraw.polygon([(17, 6), (25, 8), (23, 12), (16, 12)], fill=255)

    blobs = [
        (9.5, 14.8, 5.8, 7.6),
        (14.5, 14.5, 6.4, 8.2),
        (18.8, 14.8, 5.4, 7.8),
    ]
    for y in range(5, 27):
        for x in range(2, 27):
            inside = ear_img.getpixel((x, y)) > 0
            if not inside:
                for bx, by, brx, bry in blobs:
                    if ((x - bx) / brx) ** 2 + ((y - by) / bry) ** 2 <= 1.0:
                        inside = True
                        break
            if inside:
                sack_mask[y][x] = True

    for y in range(5, 27):
        for x in range(2, 27):
            if not sack_mask[y][x]:
                continue
            if is_boundary(sack_mask, x, y):
                put(img, x, y, straw[0])
                continue

            # Dark interior cavity of the wide torn mouth on the right half
            in_mouth_cavity = ((x - 20.5) / 5.5) ** 2 + ((y - 16.5) / 6.2) ** 2 <= 1.0
            # Deep horizontal/diagonal split tear ripping leftward into the front of the sack
            in_split_rip = (10 <= x <= 16) and (abs((y - 16.2) - 0.18 * (x - 10)) <= (0.55 + 0.14 * (x - 10)))

            if in_mouth_cavity or in_split_rip:
                col = straw[0] if (x < 18 or y < 14) else straw[1]
                put(img, x, y, col)
                continue

            # 3/4 top-down lighting across top plane vs slumped front belly + coarse burlap weave
            weave = ((x + y) % 2 == 0) and ((x * 3 + y * 5) % 4 != 0)
            crease1 = abs((x - 9.5) - 0.25 * (y - 8)) < 0.65 and (8 <= y <= 19)
            crease2 = abs((x - 14.2) - 0.22 * (y - 7)) < 0.65 and (7 <= y <= 14)

            if crease1 or crease2:
                col = straw[2] if y < 14 else straw[1]
            elif (10 <= x <= 15) and abs((y - 17.6) - 0.18 * (x - 10)) <= 0.75:
                # Sunlit lower lip of the leftward split tear
                col = straw[4]
            elif y <= 10:
                col = straw[5] if (weave and 7 <= x <= 16) else straw[4]
            elif y <= 14:
                col = straw[4] if weave else straw[3]
            elif y <= 19:
                col = straw[3] if (weave and x < 14) else straw[2]
            else:
                col = straw[2] if (weave and y < 22) else straw[1]

            # Gathered seam shadow near the left sack corners
            if x <= 6 and y in (12, 18):
                col = straw[1]
            put(img, x, y, col)

    # 4. Three whole brown coconuts bulging from the wide torn mouth (back-to-front)
    # Coconut 1: upper-right coconut nestled high in the torn mouth
    draw_coconut(img, 23.2, 13.8, 4.6, 4.1, 15.0, eye_side=1)

    # Ragged upper burlap flap overlapping just the top-left back shoulder of Coconut 1
    flap_pts = [(15, 7), (22, 7), (24, 9), (21, 10), (19, 9), (17, 11), (15, 10)]
    flap_img = Image.new("L", (32, 32), 0)
    ImageDraw.Draw(flap_img).polygon(flap_pts, fill=255)
    flap_mask = [[flap_img.getpixel((x, y)) > 0 for x in range(32)] for y in range(32)]
    for y in range(6, 13):
        for x in range(14, 26):
            if not flap_mask[y][x]:
                continue
            if is_boundary(flap_mask, x, y):
                if x >= 16:
                    put(img, x, y, straw[0])
            else:
                put(img, x, y, straw[5] if y <= 8 else straw[4])

    # Coconut 2: front-right whole brown coconut
    draw_coconut(img, 25.0, 21.0, 4.6, 4.2, -12.0, eye_side=1)

    # Coconut 3: front-left whole brown coconut bulging out of the split front mouth
    draw_coconut(img, 17.4, 20.6, 4.7, 4.3, 22.0, eye_side=-1)

    # Small ragged burlap tongue curling around the left cheek of Coconut 3 + frayed jute threads
    for px, py, c in (
        (12, 18, straw[3]), (13, 19, straw[4]), (13, 20, straw[0]), (12, 20, straw[2]),
        (25, 8, straw[4]), (26, 8, straw[0]), (14, 27, straw[4]),
    ):
        put(img, px, py, c)

    return img


def draw_sponge(img, lobes, macro_cx, macro_cy, macro_rx, macro_ry, pores, cast_shadow_onto=None):
    yellow = PALETTE["yellow"]
    mask = [[False] * 32 for _ in range(32)]
    lobe_h = [[0.0] * 32 for _ in range(32)]

    for y in range(32):
        for x in range(32):
            best = -1.0
            for lx, ly, lrx, lry in lobes:
                d2 = ((x - lx) / lrx) ** 2 + ((y - ly) / lry) ** 2
                if d2 <= 1.0:
                    h = math.sqrt(1.0 - d2)
                    if h > best:
                        best = h
            if best >= 0.0:
                mask[y][x] = True
                lobe_h[y][x] = best

    # Optional 1px ambient occlusion cast onto rear sponges so front sponge separates cleanly
    if cast_shadow_onto is not None:
        for y in range(1, 31):
            for x in range(1, 31):
                if not mask[y][x] and cast_shadow_onto[y][x]:
                    near = False
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < 32 and 0 <= ny < 32 and mask[ny][nx]:
                            near = True
                            break
                    if near and img.getpixel((x, y))[3] == 255:
                        cur_rgb = img.getpixel((x, y))[:3]
                        if cur_rgb != hex_to_rgb(yellow[0]):
                            put(img, x, y, yellow[1])

    for y in range(32):
        for x in range(32):
            if not mask[y][x]:
                continue
            if is_boundary(mask, x, y):
                put(img, x, y, yellow[0])
                continue

            nx = (x - macro_cx) / macro_rx
            ny = (y - macro_cy) / macro_ry
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
            macro_light = -0.55 * nx - 0.62 * ny + 0.56 * nz

            # Combine overall 3D crown volume with local cauliflower-lobe crevices
            lh = lobe_h[y][x]
            val = 0.64 * macro_light + 0.42 * (lh - 0.5)

            if val > 0.56:
                col = yellow[5] if (val > 0.72 and lh > 0.78) else yellow[4]
            elif val > 0.24:
                col = yellow[3]
            elif val > -0.04:
                col = yellow[2]
            else:
                col = yellow[1]
            put(img, x, y, col)

    # Stamp organic sea-sponge pores and oscula with lit lower-right crater rims
    for px, py, big in pores:
        if 0 <= px < 32 and 0 <= py < 32 and mask[py][px] and not is_boundary(mask, px, py):
            if big:
                put(img, px, py, yellow[0])
                if px + 1 < 32 and mask[py][px + 1] and not is_boundary(mask, px + 1, py):
                    put(img, px + 1, py, yellow[1])
                if py + 1 < 32 and px + 1 < 32 and mask[py + 1][px + 1] and not is_boundary(mask, px + 1, py + 1):
                    put(img, px + 1, py + 1, yellow[4])
            else:
                put(img, px, py, yellow[1])
                if py + 1 < 32 and mask[py + 1][px] and not is_boundary(mask, px, py + 1):
                    cur = img.getpixel((px, py + 1))[:3]
                    if cur == hex_to_rgb(yellow[3]):
                        put(img, px, py + 1, yellow[4])

    return mask


def draw_sponge_hamper():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    darkwood = PALETTE["darkwood"]
    asphalt = PALETTE["asphalt"]

    # 1. Soft opaque contact shadow under the wicker hamper
    for y in range(23, 31):
        for x in range(4, 29):
            d = ((x - 16.2) / 11.2) ** 2 + ((y - 26.8) / 3.4) ** 2
            if d <= 1.0:
                put(img, x, y, asphalt[0] if d < 0.75 else asphalt[1])

    # 2. Open dark wicker hamper back rim and deep interior cavity
    for y in range(10, 21):
        for x in range(3, 29):
            d_rim = ((x - 15.5) / 12.2) ** 2 + ((y - 13.8) / 3.5) ** 2
            if d_rim <= 1.0:
                if d_rim >= 0.80 and y <= 14:
                    put(img, x, y, darkwood[0] if d_rim >= 0.90 else darkwood[3])
                else:
                    put(img, x, y, darkwood[0] if x < 16 else darkwood[1])

    # 3. Three lumpy mustard-yellow bath sponges whose crowns rise well above the low front lip (y=18)
    # Sponge 1: tall left-back sponge (crown rises to y=3)
    lobes_1 = [
        (10.0, 11.8, 5.0, 5.2),
        (6.8, 11.2, 3.1, 3.6),
        (8.4, 6.8, 3.3, 3.5),
        (11.6, 6.4, 3.0, 3.2),
        (6.2, 14.8, 2.6, 2.8),
    ]
    pores_1 = [
        (8, 6, True), (11, 8, True), (6, 11, False), (9, 11, False),
        (12, 11, False), (7, 14, False), (10, 14, False),
    ]
    m1 = draw_sponge(img, lobes_1, 9.5, 10.5, 5.8, 6.8, pores_1)

    # Sponge 2: tall right-back sponge (crown rises to y=4, clear valley at x=15..16)
    lobes_2 = [
        (21.4, 12.0, 4.9, 5.0),
        (24.4, 11.8, 3.0, 3.5),
        (22.6, 7.4, 3.3, 3.4),
        (19.3, 7.6, 2.9, 3.2),
        (25.0, 14.8, 2.5, 2.8),
    ]
    pores_2 = [
        (22, 7, True), (19, 9, True), (24, 10, False), (21, 11, False),
        (18, 12, False), (24, 14, False), (21, 14, False),
    ]
    m2 = draw_sponge(img, lobes_2, 21.5, 11.0, 5.8, 6.5, pores_2)

    rear_sponges = [[m1[y][x] or m2[y][x] for x in range(32)] for y in range(32)]

    # Sponge 3: plump front-center sponge nestled behind low front lip (crown rises to y=8)
    lobes_3 = [
        (15.5, 14.8, 5.0, 4.2),
        (12.2, 14.6, 3.1, 3.2),
        (18.8, 14.6, 3.1, 3.2),
        (13.6, 11.2, 2.9, 2.9),
        (17.4, 11.2, 2.9, 2.9),
        (15.5, 10.4, 2.6, 2.5),
    ]
    pores_3 = [
        (14, 11, True), (17, 12, True), (12, 14, False), (15, 14, False),
        (19, 15, False), (14, 16, False), (17, 16, False),
    ]
    draw_sponge(img, lobes_3, 15.5, 13.8, 6.2, 5.2, pores_3, cast_shadow_onto=rear_sponges)

    # 4. Dark wicker hamper front wall with dipped low front lip (y=18) and side woven handles
    hamper_mask = [[False] * 32 for _ in range(32)]
    y_lip_col = [32] * 32
    y_base_col = [0] * 32

    for x in range(3, 29):
        # Tapered width from top side rim (x=3..28) to flat base (x=5..26)
        u = (x - 15.5) / 12.5
        # Low front lip dips smoothly to y=18 across the center while curving up to y=13 at side rims
        yl = int(round(18.2 - 5.2 * (u * u) ** 1.2))
        yb = int(round(25.2 + 3.0 * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - 15.5) / 11.2) ** 2)))))
        y_lip_col[x] = yl
        y_base_col[x] = yb
        for y in range(yl, yb + 1):
            dx_max = 12.5 - 1.8 * ((y - 13.0) / 15.0)
            if abs(x - 15.5) <= dx_max:
                hamper_mask[y][x] = True

    for y in range(12, 30):
        for x in range(3, 29):
            if not hamper_mask[y][x]:
                continue
            yl = y_lip_col[x]
            yb = y_base_col[x]
            u = (x - 15.5) / 12.0

            if is_boundary(hamper_mask, x, y):
                put(img, x, y, darkwood[0])
                continue

            if y <= yl + 2:
                # Braided low front wicker lip (2px thick rope-twist rim)
                twist = (x + y) % 2 == 0
                if u < -0.35:
                    col = darkwood[5] if twist else darkwood[4]
                elif u < 0.25:
                    col = darkwood[4] if twist else darkwood[3]
                else:
                    col = darkwood[3] if twist else darkwood[2]
            elif y == yb - 1:
                # Braided bottom foot rim
                col = darkwood[3] if u < -0.1 else (darkwood[2] if u < 0.4 else darkwood[1])
            else:
                # Crisscross dark wicker basketweave
                row = y - (yl + 3)
                stake = (x + (row % 2) * 2) % 4
                is_pit = (stake == 0)
                if u < -0.4:
                    col = darkwood[2] if is_pit else (darkwood[5] if stake == 2 else darkwood[4])
                elif u < 0.15:
                    col = darkwood[1] if is_pit else (darkwood[4] if stake == 2 else darkwood[3])
                elif u < 0.6:
                    col = darkwood[1] if is_pit else (darkwood[3] if stake == 2 else darkwood[2])
                else:
                    col = darkwood[0] if is_pit else darkwood[2]
            put(img, x, y, col)

    # Woven side loop ear-handles on left (x=2..3) and right (x=28..29)
    for hy in range(14, 19):
        put(img, 2, hy, darkwood[0])
    put(img, 3, 14, darkwood[0])
    put(img, 3, 15, darkwood[5])
    put(img, 3, 16, darkwood[4])
    put(img, 3, 17, darkwood[3])
    put(img, 3, 18, darkwood[0])

    for hy in range(14, 19):
        put(img, 29, hy, darkwood[0])
    put(img, 28, 14, darkwood[0])
    put(img, 28, 15, darkwood[3])
    put(img, 28, 16, darkwood[2])
    put(img, 28, 17, darkwood[1])
    put(img, 28, 18, darkwood[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-harbor-tarred-crow-nest": draw_tarred_crow_nest(),
        "fa-harbor-split-coconut-sack": draw_split_coconut_sack(),
        "fa-harbor-sponge-hamper": draw_sponge_hamper(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()