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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def composite_outlined_layer(px, w, h, layer_map, outline_col):
    for (x, y), col in layer_map.items():
        if not (0 <= x < w and 0 <= y < h):
            continue
        is_edge = (
            x == 0
            or x == w - 1
            or y == 0
            or y == h - 1
            or (x - 1, y) not in layer_map
            or (x + 1, y) not in layer_map
            or (x, y - 1) not in layer_map
            or (x, y + 1) not in layer_map
        )
        px[x, y] = outline_col if is_edge else col


def validate_sprite(img, expected_size):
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
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Forbidden #000000 at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_spice_cake_ring():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    cake = PAL["floorwood"]
    cream = PAL["cream"]
    ink = PAL["ink"]

    # Soft opaque contact shadow under the square wooden board
    for x in range(3, 29):
        set_px(px, w, h, x, 15, ink[0])
    set_px(px, w, h, 2, 14, ink[0])
    set_px(px, w, h, 29, 14, ink[0])

    # Square wooden board in 3/4 top-down perspective (y=4..14, x=2..29)
    board = {}
    for y in range(4, 15):
        if y <= 12:
            t = (y - 4) / 8.0
            xl = int(round(4 - 2 * t))
            xr = int(round(27 + 2 * t))
        else:
            xl, xr = 2, 29
        for x in range(xl, xr + 1):
            if (x == 2 or x == 29) and y == 14:
                continue
            if y <= 11:
                # Top surface of board with wood grain & top-left lighting
                val = 4
                if x + (y - 4) * 1.4 < 16:
                    val = 5
                elif x + (y - 4) * 1.2 > 28:
                    val = 3
                if y in (7, 10) and (x + y) % 4 != 0:
                    val = max(2, val - 1)
                if y == 5 and x < 18:
                    val = 6
                if x == xl + 1 and y < 11:
                    val = 6
                # Cast shadow from the cake onto the right/front of board
                dx_c = x - 16.0
                dy_c = (y - 8.7) / 0.34
                if math.hypot(dx_c - 1.5, dy_c - 0.8) < 10.6:
                    val = 2 if dx_c < 4 else 1
                board[(x, y)] = wood[val]
            elif y == 12:
                # Front bevel edge of board top plane
                if x < 13:
                    board[(x, y)] = wood[5]
                elif x < 22:
                    board[(x, y)] = wood[4]
                else:
                    board[(x, y)] = wood[3]
            else:
                # Front vertical face thickness of wooden board
                if x < 11:
                    board[(x, y)] = wood[3]
                elif x < 21:
                    board[(x, y)] = wood[2]
                else:
                    board[(x, y)] = wood[1]

    composite_outlined_layer(px, w, h, board, wood[0])

    # 3D fluted brown ring cake with deep center hole & missing front slice
    cx = 15.5
    py0 = 8.7
    sy = 0.34
    sz = 0.94
    r_in = 2.35
    th1 = 0.23 * math.pi  # Right cut plane (~41.4 deg)
    th2 = 0.65 * math.pi  # Left cut plane (~117 deg)

    def cake_profile(r, th):
        flute = 0.5 + 0.5 * math.cos(12.0 * th)
        r_out = 9.0 + 0.72 * flute
        if r < r_in or r > r_out:
            return -1.0, r_out, flute
        u = (r - r_in) / (r_out - r_in)
        arch = max(0.0, 1.0 - (2.0 * u - 1.0) ** 2) ** 0.60
        z_max = (5.15 + 0.48 * flute) * arch
        return z_max, r_out, flute

    cake_hits = {}
    for py in range(0, 14):
        for x in range(4, 28):
            X = x - cx
            best_z = -1.0
            hit_kind = None
            hit_data = None

            # 1) Ray-march exterior fluted brown crust & deep center hole wall
            z = 5.8
            while z >= 0.0:
                Y = (py - py0 + sz * z) / sy
                r = math.hypot(X, Y)
                th = math.atan2(Y, X)
                in_missing = th1 < th < th2
                if not in_missing:
                    z_max, r_out, flute = cake_profile(r, th)
                    if z_max >= 0.0 and z <= z_max:
                        best_z = z
                        hit_kind = "crust"
                        hit_data = (X, Y, z, r, th, z_max, r_out, flute)
                        break
                z -= 0.04

            # 2) Exact intersection with right radial cut plane (th1)
            if X > 0.4:
                Y1 = X * math.tan(th1)
                z1 = (py0 + sy * Y1 - py) / sz
                r1 = math.hypot(X, Y1)
                z_max1, r_out1, fl1 = cake_profile(r1, th1)
                if z_max1 >= 0.0 and 0.0 <= z1 <= z_max1 and z1 > best_z:
                    best_z = z1
                    hit_kind = "cut_right"
                    hit_data = (X, Y1, z1, r1, th1, z_max1, r_out1, fl1)

            # 3) Exact intersection with left radial cut plane (th2)
            if X < -0.2:
                Y2 = X * math.tan(th2)
                z2 = (py0 + sy * Y2 - py) / sz
                r2 = math.hypot(X, Y2)
                z_max2, r_out2, fl2 = cake_profile(r2, th2)
                if z_max2 >= 0.0 and 0.0 <= z2 <= z_max2 and z2 > best_z:
                    best_z = z2
                    hit_kind = "cut_left"
                    hit_data = (X, Y2, z2, r2, th2, z_max2, r_out2, fl2)

            if hit_kind is not None:
                cake_hits[(x, py)] = (hit_kind, hit_data)

    # Darken the board right inside the deep center hole & slice gap shadow
    for y in range(4, 9):
        for x in range(13, 19):
            if (x, y) not in cake_hits and (x, y) in board:
                px[x, y] = wood[0] if y <= 6 else wood[1]

    # Render cake pixels with material-specific shading and outlines
    for (x, y), (kind, data) in cake_hits.items():
        X, Y, z, r, th, z_max, r_out, flute = data
        is_silhouette = (
            (x - 1, y) not in cake_hits
            or (x + 1, y) not in cake_hits
            or (x, y - 1) not in cake_hits
            or (x, y + 1) not in cake_hits
        )

        if kind == "crust":
            if is_silhouette:
                px[x, y] = cake[0]
                continue
            u = (r - r_in) / max(0.01, (r_out - r_in))
            # Deep center hole inner wall shading
            if u < 0.24:
                if z < 1.8:
                    col = cake[0]
                elif X > -0.5:
                    col = cake[2] if flute > 0.55 else cake[1]
                else:
                    col = cake[1]
            else:
                # Top-left directional lighting + fluted rib highlights
                eps = 0.15
                zp_x, _, _ = cake_profile(math.hypot(X + eps, Y), math.atan2(Y, X + eps))
                zp_y, _, _ = cake_profile(math.hypot(X, Y + eps), math.atan2(Y + eps, X))
                dzdx = (zp_x - z_max) / eps if zp_x >= 0 else (-1.5 if X > 0 else 1.5)
                dzdy = (zp_y - z_max) / eps if zp_y >= 0 else (-1.5 if Y > 0 else 1.5)
                nx, ny, nz = -dzdx, -dzdy, 1.0
                nlen = math.sqrt(nx * nx + ny * ny + nz * nz)
                nx, ny, nz = nx / nlen, ny / nlen, nz / nlen
                light = nx * (-0.58) + ny * (-0.48) + nz * 0.66
                light += (flute - 0.5) * 0.24

                if light > 0.66:
                    col = cake[5]
                elif light > 0.42:
                    col = cake[4]
                elif light > 0.14:
                    col = cake[3]
                elif light > -0.18:
                    col = cake[2]
                else:
                    col = cake[1]
            px[x, y] = col

        elif kind == "cut_right":
            # Faces front-left (directly catching top-left light): pale spiced crumb
            if (x, y + 1) not in cake_hits:
                px[x, y] = cream[0]
            elif z > z_max - 0.55 or r > r_out - 0.55 or (x, y - 1) not in cake_hits:
                px[x, y] = cake[1] if X > 4.5 else cake[2]
            else:
                if z > 3.0 and r < 7.0:
                    col = cream[6]
                elif z > 1.6:
                    col = cream[5]
                else:
                    col = cream[4]
                # Spiced crumb flecks
                if (x, y) in ((19, 7), (20, 9), (18, 8)):
                    col = cake[2] if (x + y) % 2 == 0 else cream[1]
                px[x, y] = col

        elif kind == "cut_left":
            # Faces front-right (turned away from top-left light): shaded pale crumb
            if (x, y + 1) not in cake_hits:
                px[x, y] = cream[0]
            elif z > z_max - 0.55 or r > r_out - 0.55 or (x, y - 1) not in cake_hits:
                px[x, y] = cake[1]
            else:
                col = cream[4] if z > 2.6 else cream[3]
                if (x, y) in ((13, 8), (12, 10)):
                    col = cream[1]
                px[x, y] = col

    # Tiny fallen pale spiced crumbs on the wooden board in the missing slice gap
    set_px(px, w, h, 16, 10, cream[5])
    set_px(px, w, h, 15, 11, cream[3])

    return img


def draw_keg_stave_cradle_rack():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    kuro = PAL["kuro"]
    copper = PAL["orange"]
    ink = PAL["ink"]

    # 1) Opaque contact shadow on ground under feet & cradle
    for x in range(5, 27):
        if 6 <= x <= 11 or 20 <= x <= 25:
            set_px(px, w, h, x, 30, ink[0])
        if 5 <= x <= 26:
            set_px(px, w, h, x, 29, ink[0])
    for x in range(8, 24):
        set_px(px, w, h, x, 28, ink[1])

    # 2) Back curved barrel stave (upturned left/right ends framing back of lid)
    back_stave = {}
    for y in range(4, 21):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.6
            dy = (y - 8.2) / 11.2
            d_out = dx * dx + dy * dy
            dxi = (x - 15.5) / 8.8
            dyi = (y - 7.6) / 8.6
            d_in = dxi * dxi + dyi * dyi
            if d_out <= 1.0 and d_in >= 1.0 and y >= 4:
                # Top plane of upturned stave tips (3/4 perspective thickness)
                if y <= 6:
                    col = wood[5] if x < 16 else wood[4]
                else:
                    col = wood[4] if x < 16 else wood[2]
                back_stave[(x, y)] = col
    composite_outlined_layer(px, w, h, back_stave, wood[0])

    # 3) Wooden cradle feet (left foot x=6..10, right foot x=21..25, y=22..29)
    for fx0, fx1, is_left in ((6, 10, True), (21, 25, False)):
        foot = {}
        for y in range(22, 30):
            for x in range(fx0, fx1 + 1):
                if is_left:
                    col = wood[4] if x <= fx0 + 2 else wood[3]
                else:
                    col = wood[3] if x <= fx0 + 2 else wood[1]
                foot[(x, y)] = col
        composite_outlined_layer(px, w, h, foot, wood[0])

    # 4) Black soup pot belly + side lug handles (kuro ramp)
    pot_body = {}
    for y in range(11, 24):
        for x in range(5, 27):
            # Side cast-iron ear handles at y=13..14
            if y in (13, 14) and (x in (5, 6) or x in (25, 26)):
                pot_body[(x, y)] = kuro[4] if x < 16 else kuro[2]
                continue
            dx = (x - 15.5) / 8.8
            dy = (y - 16.0) / 7.2
            if dx * dx + dy * dy <= 1.0 and 7 <= x <= 24:
                # Cylindrical + spherical cast-iron shading with top-left sheen
                if x <= 10:
                    col = kuro[3] if y < 19 else kuro[2]
                elif x <= 13:
                    col = kuro[4] if y < 19 else kuro[3]
                elif x <= 17:
                    col = kuro[2]
                else:
                    col = kuro[1]
                pot_body[(x, y)] = col
    composite_outlined_layer(px, w, h, pot_body, kuro[0])

    # 5) Round black soup pot lid in 3/4 view (x=7..24, y=6..15)
    lid = {}
    for y in range(6, 16):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.7
            dy = (y - 10.7) / 4.6
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                # Raised rolled outer rim + domed top plane
                if r2 >= 0.66:
                    if dx + dy < -0.35:
                        col = kuro[6]
                    elif dx + dy < 0.35:
                        col = kuro[4]
                    else:
                        col = kuro[2]
                else:
                    lval = (-dx * 0.55 - dy * 0.65)
                    if lval > 0.38:
                        col = kuro[5]
                    elif lval > 0.10:
                        col = kuro[4]
                    elif lval > -0.20:
                        col = kuro[3]
                    elif lval > -0.45:
                        col = kuro[2]
                    else:
                        col = kuro[1]
                lid[(x, y)] = col
    composite_outlined_layer(px, w, h, lid, kuro[0])

    # Central arched loop handle on top of the round lid
    for x in range(14, 18):
        set_px(px, w, h, x, 8, kuro[0])
        set_px(px, w, h, x, 9, kuro[6])
    set_px(px, w, h, 14, 9, kuro[7])
    set_px(px, w, h, 13, 9, kuro[0])
    set_px(px, w, h, 18, 9, kuro[0])
    set_px(px, w, h, 13, 10, kuro[5])
    set_px(px, w, h, 18, 10, kuro[3])
    set_px(px, w, h, 12, 10, kuro[0])
    set_px(px, w, h, 19, 10, kuro[0])
    for x in range(14, 18):
        set_px(px, w, h, x, 10, kuro[0])
    set_px(px, w, h, 16, 11, kuro[1])
    set_px(px, w, h, 17, 11, kuro[1])

    # 6) Front curved barrel stave cradling the pot & framing the round lid
    front_stave = {}
    for y in range(9, 26):
        for x in range(1, 31):
            dx = (x - 15.5) / 14.6
            dy = (y - 11.2) / 14.2
            d_out = dx * dx + dy * dy
            dxi = (x - 15.5) / 10.1
            dyi = (y - 10.6) / 10.3
            d_in = dxi * dxi + dyi * dyi
            if d_out <= 1.0 and d_in >= 1.0 and y >= 9:
                # Top beveled end-grain & upper concave rim of stave
                if y <= 11 and (x <= 5 or x >= 26):
                    col = wood[6] if x < 16 else wood[5]
                elif d_in <= 1.24:
                    col = wood[6] if x < 13 else (wood[5] if x < 21 else wood[4])
                else:
                    if x < 9:
                        col = wood[5] if (x + y) % 3 != 0 else wood[4]
                    elif x < 17:
                        col = wood[4] if y < 23 else wood[3]
                    elif x < 24:
                        col = wood[3] if y < 23 else wood[2]
                    else:
                        col = wood[2] if x < 28 else wood[1]
                front_stave[(x, y)] = col
    composite_outlined_layer(px, w, h, front_stave, wood[0])

    # Small dark barrel-stave iron nail/peg details near upturned stave tips
    set_px(px, w, h, 3, 13, wood[1])
    set_px(px, w, h, 28, 13, wood[0])

    # 7) Strip of copper joining the two wooden feet across the front (x=7..24, y=25..28)
    copper_strip = {}
    for y in range(25, 29):
        for x in range(7, 25):
            if y == 26:
                if x < 13:
                    col = copper[5] if 9 <= x <= 11 else copper[4]
                elif x < 20:
                    col = copper[4]
                else:
                    col = copper[3]
            else:
                if x < 15:
                    col = copper[3]
                elif x < 21:
                    col = copper[2]
                else:
                    col = copper[1]
            copper_strip[(x, y)] = col
    composite_outlined_layer(px, w, h, copper_strip, copper[0])

    # Hammered copper rivets fastening the copper strip to the left and right feet
    set_px(px, w, h, 8, 26, copper[5])
    set_px(px, w, h, 9, 27, copper[1])
    set_px(px, w, h, 22, 26, copper[5])
    set_px(px, w, h, 23, 27, copper[1])

    return img


def draw_turnip_lantern():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cream = PAL["cream"]
    foliage = PAL["foliage"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    white = PAL["white"]
    ink = PAL["ink"]

    # 1) Contact shadow around the blunt turnip root
    for x in range(10, 22):
        set_px(px, w, h, x, 29, ink[0])
    for x in range(11, 21):
        set_px(px, w, h, x, 28, ink[1])
    for x in range(12, 20):
        set_px(px, w, h, x, 30, ink[0])

    # 2) Giant cream-colored turnip body resting on its blunt root
    hw_table = {
        7: 5.5,
        8: 7.5,
        9: 9.0,
        10: 10.0,
        11: 10.8,
        12: 11.4,
        13: 11.8,
        14: 12.0,
        15: 12.0,
        16: 12.0,
        17: 11.8,
        18: 11.2,
        19: 10.5,
        20: 9.6,
        21: 8.6,
        22: 7.5,
        23: 6.3,
        24: 5.1,
        25: 4.1,
        26: 3.5,
        27: 3.3,
        28: 2.5,
    }

    body = {}
    for y, hw in hw_table.items():
        xl = int(math.ceil(15.5 - hw))
        xr = int(math.floor(15.5 + hw))
        for x in range(xl, xr + 1):
            nx = (x - 15.5) / max(1.0, hw)
            ny = (y - 15.5) / 11.5
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx * 0.75 + ny * ny * 0.65)))
            light = nx * (-0.58) + ny * (-0.50) + nz * 0.64

            if light > 0.72:
                col = cream[6]
            elif light > 0.48:
                col = cream[5]
            elif light > 0.18:
                col = cream[4]
            elif light > -0.10:
                col = cream[3]
            elif light > -0.36:
                col = cream[2]
            else:
                col = cream[1]

            # Subtle organic turnip root striations
            if (y == 16 and x in (6, 7)) or (y == 19 and x in (23, 24)) or (y == 25 and 13 <= x <= 15):
                col = cream[2] if nx > 0 else cream[3]
            if (y == 13 and x in (6, 7)) or (y == 26 and 14 <= x <= 16):
                col = cream[3] if y == 26 else cream[5]

            body[(x, y)] = col

    composite_outlined_layer(px, w, h, body, cream[0])

    # Tiny blunt-root side whiskers
    set_px(px, w, h, 11, 26, cream[0])
    set_px(px, w, h, 20, 25, cream[0])

    # Cast shadow on upper turnip dome just beneath front leaves
    for x in range(8, 24):
        for y in (11, 12):
            if (x, y) in body and px[x, y] != cream[0]:
                px[x, y] = cream[2] if x < 17 else cream[1]

    # 3) Broad rectangular lantern opening glowing through the cream-colored side (x=9..22)
    for x in range(9, 23):
        bow = 1 if 11 <= x <= 20 else 0
        yt = 14 + bow
        yb = 21 + bow

        # Warm bounce rim light just above and below the rectangular cut
        if (x, yt - 1) in body and px[x, yt - 1] != cream[0]:
            px[x, yt - 1] = cream[5] if x < 18 else cream[4]
        if (x, yb + 1) in body and px[x, yb + 1] != cream[0]:
            px[x, yb + 1] = cream[2]

        for y in range(yt, yb + 1):
            if x == 9 or x == 22:
                # Crisp vertical sides of the broad rectangular opening
                if y == yt or y == yb:
                    px[x, y] = cream[0]
                else:
                    px[x, y] = cream[1] if x == 9 else orange[1]
            elif y == yt:
                # Top cut lintel + deep warm upper interior shadow
                px[x, y] = orange[0] if x in (10, 21) else orange[1]
            elif y == yb:
                # Front edge of thick carved bottom sill
                px[x, y] = cream[5] if 12 <= x <= 19 else cream[4]
            elif y == yb - 1:
                # Inner horizontal floor/sill of hollowed rind lit brightly from inside
                if 13 <= x <= 18:
                    px[x, y] = yellow[5]
                elif 11 <= x <= 20:
                    px[x, y] = cream[6]
                else:
                    px[x, y] = yellow[4]
            else:
                # Hollow glowing interior cavity with bright candle flame core
                dx_f = x - 15.5
                dy_f = (y - (yb - 2.2)) * 1.15
                dist = math.hypot(dx_f, dy_f)

                if x in (15, 16) and y == yb - 2:
                    col = white[6]
                elif (x in (15, 16) and y == yb - 3) or (x == 15 and y == yb - 4):
                    col = yellow[5]
                elif dist < 2.6:
                    col = yellow[5]
                elif dist < 4.0:
                    col = yellow[4]
                elif dist < 5.3:
                    col = orange[4] if y < yt + 3 else yellow[3]
                elif dist < 6.5:
                    col = orange[3]
                else:
                    col = orange[2]
                px[x, y] = col

    # Warm glow catching the outer cream cheeks adjacent to the vertical cut sides
    for y in range(15, 21):
        set_px(px, w, h, 8, y, cream[5])
        set_px(px, w, h, 23, y, cream[4])

    # 4) Lush leafy green crown radiating in 3/4 view across the top plane
    leaves_spec = [
        # (cx0, cy0, cx1, cy1, half_width, bright_bias)
        (15.5, 6.5, 15.5, 1.5, 2.7, 0),   # Back-center leaf
        (14.5, 6.5, 8.0, 2.5, 2.7, 1),    # Back-left leaf
        (16.5, 6.5, 23.0, 2.5, 2.7, -1),  # Back-right leaf
        (14.0, 7.0, 5.5, 7.5, 2.9, 1),    # Mid-left broad leaf
        (17.0, 7.0, 25.5, 7.5, 2.9, -1),  # Mid-right broad leaf
        (14.5, 7.2, 10.5, 11.2, 2.8, 1),  # Front-left drooping leaf
        (16.5, 7.2, 20.5, 11.2, 2.8, 0),  # Front-right drooping leaf
    ]

    for x0, y0, x1, y1, rad, bias in leaves_spec:
        leaf = {}
        vx, vy = x1 - x0, y1 - y0
        vlen = math.hypot(vx, vy)
        ux, uy = vx / vlen, vy / vlen
        px_n, py_n = -uy, ux

        for y in range(1, 14):
            for x in range(4, 28):
                rx, ry = x - x0, y - y0
                along = rx * ux + ry * uy
                perp = rx * px_n + ry * py_n
                if -1.2 <= along <= vlen + 1.1:
                    t = max(0.0, min(1.0, along / vlen))
                    # Broad obovate turnip leaf taper (narrow stem, wide ruffled blade)
                    w_here = rad * (0.42 + 0.78 * math.sin(math.pi * (t ** 0.75)))
                    if abs(perp) <= w_here:
                        if abs(perp) <= 0.62 and 0.15 < t < 0.88:
                            idx = 6 if bias >= 0 else 5
                        else:
                            # Top-left directional leaf blade shading
                            side_lit = (-ux * 0.4 - uy * 0.5) + (-1 if perp < 0 else 1) * (0.25 if uy > 0 else -0.25)
                            idx = 4 + bias + (1 if (x < 16 and y < 7) else 0)
                            if side_lit < -0.2 or perp > 0.9:
                                idx -= 1
                            if y > 9 and perp > 0.5:
                                idx -= 1
                            idx = max(2, min(5, idx))
                        leaf[(x, y)] = foliage[idx]

        composite_outlined_layer(px, w, h, leaf, foliage[0])

    # Unify central crown sprout hub so stems join organically
    for (hx, hy, col) in (
        (15, 6, foliage[5]),
        (16, 6, foliage[4]),
        (14, 7, foliage[4]),
        (15, 7, foliage[6]),
        (16, 7, foliage[5]),
        (17, 7, foliage[3]),
        (15, 8, foliage[3]),
        (16, 8, foliage[2]),
    ):
        set_px(px, w, h, hx, hy, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tavern-spice-cake-ring", (32, 16), draw_spice_cake_ring()),
        ("fa-keg-stave-cradle-rack", (32, 32), draw_keg_stave_cradle_rack()),
        ("fa-tavern-turnip-lantern", (32, 32), draw_turnip_lantern()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()