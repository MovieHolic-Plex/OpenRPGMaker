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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, col)


def clean_mask(mask, w=32, h=32):
    cleaned = [row[:] for row in mask]
    for y in range(h):
        for x in range(w):
            if not cleaned[y][x]:
                continue
            n4 = 0
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and cleaned[ny][nx]:
                    n4 += 1
            if n4 == 0:
                cleaned[y][x] = False
    return cleaned


def is_outline(mask, x, y, w=32, h=32):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode or size {img.mode} {img.size}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x},{y})")


def draw_puck_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    B = RAMPS["blue"]
    K = RAMPS["kuro"]
    T = RAMPS["tile"]

    # Soft opaque contact shadow on skating pond surface
    hline(img, 4, 29, 28, T[1])
    hline(img, 6, 28, 28, T[0])
    hline(img, 6, 27, 29, T[1])
    vline(img, 30, 18, 26, T[1])
    vline(img, 30, 23, 26, T[0])

    # Outer blue equipment box silhouette (3/4 perspective slight taper at top-back)
    hline(img, 5, 26, 4, B[0])
    for y in range(5, 8):
        hline(img, 3, 28, y, B[3])
        put(img, 3, y, B[0])
        put(img, 28, y, B[0])
    for y in range(8, 27):
        hline(img, 2, 29, y, B[3])
        put(img, 2, y, B[0])
        put(img, 29, y, B[0])
    hline(img, 3, 28, 27, B[0])
    put(img, 3, 26, B[0])
    put(img, 28, 26, B[0])
    put(img, 4, 5, B[0])
    put(img, 27, 5, B[0])

    # Top plane of box rim (y=5..13): clearly visible 3/4 wall thickness
    # Back rim top surface
    hline(img, 5, 22, 5, B[5])
    hline(img, 23, 26, 5, B[4])
    hline(img, 4, 23, 6, B[4])
    hline(img, 24, 27, 6, B[3])

    # Side wall top surfaces (left wall x=3..5, right wall x=26..28)
    for y in range(7, 14):
        x_left = 4 if y == 7 else 3
        put(img, x_left, y, B[5] if y < 12 else B[4])
        for x in range(x_left + 1, 6):
            put(img, x, y, B[4])
        x_right = 27 if y == 7 else 28
        for x in range(26, x_right + 1):
            put(img, x, y, B[3] if x == 26 else B[2])

    # Front rim top shoulders flanking the central U-cutout (y=12..13)
    for y in (12, 13):
        hline(img, 3, 7, y, B[4])
        put(img, 3, y, B[5])
        hline(img, 24, 28, y, B[3])
    # Crisp front-top bevel edge at y=14 on left and right pillars
    hline(img, 3, 7, 14, B[5])
    hline(img, 24, 28, 14, B[4])

    # Deep interior cavity of the equipment box (x=6..25, y=7..23)
    hline(img, 6, 25, 7, B[0])
    for y in range(8, 12):
        vline(img, 6, 8, 13, B[0])
        vline(img, 25, 8, 13, B[0])
        for x in range(7, 25):
            # Top-left light casts shadow from left/back inner rim
            if x <= 10 or y == 8:
                put(img, x, y, B[1])
            else:
                put(img, x, y, B[2])
    # Inner floor crease & dark interior floor
    hline(img, 7, 24, 12, B[0])
    for y in range(13, 24):
        for x in range(9, 23):
            put(img, x, y, B[1] if 10 < x < 21 else B[0])

    # Front face of box (y=15..26) around the deep U-shaped cutout
    for y in range(15, 27):
        # Left front pillar (x=3..7)
        for x in range(3, 8):
            col = B[4] if x == 3 else B[3]
            if y == 26:
                col = B[1]
            put(img, x, y, col)
        # Right front pillar (x=24..28)
        for x in range(24, 29):
            col = B[3] if x == 24 else B[2]
            if x == 28 or y == 26:
                col = B[1]
            put(img, x, y, col)

    # Molded recessed details & corner rivets on left and right front pillars
    draw.rectangle([4, 17, 6, 23], fill=B[2])
    vline(img, 4, 17, 22, B[1])
    hline(img, 4, 6, 17, B[1])
    hline(img, 5, 6, 23, B[4])
    put(img, 4, 15, B[5])

    draw.rectangle([25, 17, 27, 23], fill=B[1])
    hline(img, 25, 27, 23, B[3])
    put(img, 27, 15, B[3])

    # Shape and outline the deep U-shaped front cutout (x=9..22, curving at y=21..24)
    vline(img, 8, 12, 21, B[0])
    vline(img, 23, 12, 21, B[0])
    # Rounded U bottom corners & solid lower front apron (y=22..26)
    put(img, 9, 22, B[0])
    put(img, 8, 22, B[3])
    put(img, 22, 22, B[0])
    put(img, 23, 22, B[2])

    put(img, 10, 23, B[0])
    hline(img, 8, 9, 23, B[3])
    put(img, 21, 23, B[0])
    hline(img, 22, 23, 23, B[2])

    # Cutout bottom outline at y=24 & upward-facing sill highlight at y=25
    hline(img, 11, 20, 24, B[0])
    hline(img, 8, 10, 24, B[3])
    hline(img, 21, 23, 24, B[2])

    hline(img, 11, 18, 25, B[4])
    hline(img, 19, 20, 25, B[3])
    hline(img, 8, 10, 25, B[3])
    hline(img, 21, 23, 25, B[2])
    hline(img, 4, 27, 26, B[1])
    hline(img, 4, 14, 26, B[2])

    # Helper to draw one thick black vulcanized hockey puck
    def draw_puck_side(xc_left, xc_right, y_top, y_bot, has_top_face=False):
        # Front cylindrical rubber side
        for y in range(y_top, y_bot + 1):
            put(img, xc_left, y, K[0])
            put(img, xc_right, y, K[0])
            for x in range(xc_left + 1, xc_right):
                dx = x - xc_left
                if dx == 1:
                    col = K[2]
                elif dx in (2, 3):
                    col = K[4]
                elif dx == 4:
                    col = K[3]
                elif dx in (5, 6, 7):
                    col = K[2]
                else:
                    col = K[1]
                put(img, x, y, col)
        # Curved bottom seam/outline
        hline(img, xc_left + 1, xc_right - 1, y_bot + 1, K[0])

        if not has_top_face:
            # Subtle exposed upper rim sheen along the stacked seam
            hline(img, xc_left + 1, xc_right - 1, y_top - 1, K[0])
            put(img, xc_left + 2, y_top, K[5])
            put(img, xc_left + 3, y_top, K[4])

    # Puck 1 (bottom flat puck, x=10..20, thick edge y=20..22, curved bottom y=23)
    draw_puck_side(10, 20, 20, 22, has_top_face=False)
    put(img, 10, 19, K[3])  # Tiny left shoulder peeking under staggered middle puck

    # Puck 2 (middle flat puck, staggered 1px right x=11..21, thick edge y=16..18, bottom y=19)
    draw_puck_side(11, 21, 16, 18, has_top_face=False)
    put(img, 20, 15, K[3])  # Right shoulder peeking out from under top puck
    put(img, 21, 15, K[0])

    # Puck 3 (top flat puck, x=10..20, thick edge y=12..14, plus full 3/4 elliptical top plane y=8..11)
    draw_puck_side(10, 20, 12, 14, has_top_face=True)

    # Top puck 3/4 elliptical flat surface (y=8..11)
    hline(img, 12, 18, 8, K[0])
    put(img, 11, 9, K[0])
    put(img, 19, 9, K[0])
    hline(img, 12, 15, 9, K[4])
    hline(img, 16, 18, 9, K[3])
    put(img, 13, 9, K[5])

    put(img, 10, 10, K[0])
    put(img, 20, 10, K[0])
    hline(img, 11, 14, 10, K[4])
    hline(img, 15, 19, 10, K[3])
    # Vulcanized rubber top stamp texture & top-left specular gleam
    put(img, 11, 10, K[5])
    put(img, 15, 10, K[2])
    put(img, 16, 10, K[4])

    put(img, 10, 11, K[0])
    put(img, 20, 11, K[0])
    hline(img, 11, 14, 11, K[5])
    put(img, 12, 11, K[6])
    hline(img, 15, 17, 11, K[4])
    hline(img, 18, 19, 11, K[3])

    # Crisp specular rubber edge glint on top puck front side
    put(img, 12, 12, K[5])

    return img


def draw_frosted_pear_bell():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    G = RAMPS["glass"]
    CW = RAMPS["coolwhite"]
    W = RAMPS["white"]
    B = RAMPS["blue"]
    Y = RAMPS["yellow"]
    T = RAMPS["tile"]

    # 1. Ground contact shadow under snowbank
    hline(img, 5, 27, 29, T[1])
    hline(img, 8, 25, 29, T[0])
    hline(img, 9, 24, 30, T[1])

    # 2. Pillowy snowbank base (3/4 top-down bed of snow)
    snow_mask = [[False] * 32 for _ in range(32)]
    snow_blobs = [
        (8.0, 23.5, 6.2, 4.3),
        (16.0, 24.5, 8.5, 4.5),
        (23.5, 24.0, 5.8, 4.0),
    ]
    for y in range(32):
        for x in range(32):
            for cx, cy, rx, ry in snow_blobs:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    snow_mask[y][x] = True
                    break
    snow_mask = clean_mask(snow_mask)

    for y in range(32):
        for x in range(32):
            if not snow_mask[y][x]:
                continue
            if is_outline(snow_mask, x, y):
                put(img, x, y, CW[0])
            else:
                if y <= 21:
                    col = W[6] if x < 18 else CW[5]
                elif y <= 23:
                    col = CW[5] if x < 15 else CW[4]
                elif y <= 25:
                    col = CW[4] if x < 12 else CW[3]
                elif y == 26:
                    col = CW[2]
                else:
                    col = CW[1]
                # Deep contact shadow pocket in the snow under the tipped bell
                if ((x - 16.5) / 7.2) ** 2 + ((y - 24.2) / 2.8) ** 2 <= 1.0:
                    col = CW[0] if y >= 24 else CW[1]
                put(img, x, y, col)

    # 3. Bent bronze stem handle arching from the narrow pear apex (x=10..21, y=3..9)
    stem_pts = [
        (10.5, 8.5, 1.5),
        (10.5, 7.0, 1.45),
        (10.8, 5.5, 1.45),
        (11.6, 4.3, 1.45),
        (13.0, 3.8, 1.45),
        (14.6, 3.8, 1.4),
        (16.2, 4.1, 1.4),
        (17.8, 4.6, 1.45),
        (19.4, 5.3, 1.65),
    ]
    stem_mask = [[False] * 32 for _ in range(32)]
    for y in range(32):
        for x in range(32):
            for sx, sy, sr in stem_pts:
                if (x - sx) ** 2 + (y - sy) ** 2 <= sr ** 2:
                    stem_mask[y][x] = True
                    break
    stem_mask = clean_mask(stem_mask)

    for y in range(32):
        for x in range(32):
            if not stem_mask[y][x]:
                continue
            if is_outline(stem_mask, x, y):
                put(img, x, y, Y[0])
            else:
                # Top-left metallic bronze highlight along upper arch
                if not stem_mask[y - 1][x] or is_outline(stem_mask, x, y - 1):
                    col = Y[4] if x < 17 else Y[3]
                else:
                    col = Y[2] if x < 17 else Y[1]
                put(img, x, y, col)
    # Crisp bronze specular glints on the bend and flared stem knob
    put(img, 12, 4, Y[5])
    put(img, 13, 4, Y[4])
    put(img, 19, 5, Y[4])

    # 4. Pear-shaped frosted ice bell body tipped on its wide rim
    # Axis from narrow pear crown (11.2, 9.2) to wide flared mouth center (17.6, 19.6)
    ax0, ay0 = 11.2, 9.2
    ax1, ay1 = 17.6, 19.6
    adx, ady = ax1 - ax0, ay1 - ay0
    alen = math.hypot(adx, ady)
    ux, uy = adx / alen, ady / alen
    vx, vy = -uy, ux  # Perpendicular pointing upper-right

    def pear_radius(t):
        # Classic pear-bell S-curve: rounded narrow crown -> waist -> plump belly -> flared rim
        if t < 0.0:
            return 0.0
        if t <= 0.25:
            # Rounded spherical crown cap
            u = t / 0.25
            return 3.4 * math.sqrt(max(0.0, 1.0 - (1.0 - u) ** 2 * 0.75))
        if t <= 0.48:
            # Concave pear neck waist expanding toward belly
            u = (t - 0.25) / 0.23
            return 3.4 + 1.5 * (u ** 1.4)
        if t <= 0.85:
            # Plump pear belly
            u = (t - 0.48) / 0.37
            return 4.9 + 2.7 * math.sin(u * math.pi * 0.5)
        # Flared wide bell skirt at t=0.85..1.0
        u = (t - 0.85) / 0.15
        return 7.6 + 1.2 * (u ** 1.2)

    bell_mask = [[False] * 32 for _ in range(32)]
    rim_outer_Maj, rim_outer_Min = 8.8, 4.6
    for y in range(32):
        for x in range(32):
            # Project onto bell axis
            px, py = x - ax0, y - ay0
            t = (px * ux + py * uy) / alen
            d_perp = px * vx + py * vy
            in_body = False
            if -0.12 <= t <= 1.0:
                tc = max(0.0, min(1.0, t))
                r_here = pear_radius(tc)
                if t < 0.0:
                    if (t * alen) ** 2 + d_perp ** 2 <= (2.4) ** 2:
                        in_body = True
                elif abs(d_perp) <= r_here:
                    in_body = True
            # Flared 3D elliptical mouth rim at (ax1, ay1)
            rx_m = (x - ax1) * vx + (y - ay1) * vy
            ry_m = (x - ax1) * ux + (y - ay1) * uy
            in_rim = (rx_m / rim_outer_Maj) ** 2 + (ry_m / rim_outer_Min) ** 2 <= 1.0
            if in_body or in_rim:
                bell_mask[y][x] = True

    bell_mask = clean_mask(bell_mask)

    # Inner hollow mouth ellipse (shifted slightly down-right inside the flared rim)
    hx, hy = ax1 + 0.35, ay1 + 0.35
    hollow_Maj, hollow_Min = 6.7, 3.1

    for y in range(32):
        for x in range(32):
            if not bell_mask[y][x]:
                continue
            if is_outline(bell_mask, x, y):
                put(img, x, y, G[0])
                continue

            rx_m = (x - ax1) * vx + (y - ay1) * vy
            ry_m = (x - ax1) * ux + (y - ay1) * uy
            d_rim_outer = (rx_m / rim_outer_Maj) ** 2 + (ry_m / rim_outer_Min) ** 2

            rx_h = (x - hx) * vx + (y - hy) * vy
            ry_h = (x - hx) * ux + (y - hy) * uy
            d_hollow = (rx_h / hollow_Maj) ** 2 + (ry_h / hollow_Min) ** 2

            if d_hollow <= 1.0:
                # Inside the open bell cavity: deep icy blue shadow with inner rim outline
                if d_hollow >= 0.74:
                    col = G[0]
                elif rx_h < -1.0 or ry_h < -0.5:
                    col = G[0]
                elif rx_h < 2.2:
                    col = G[1]
                else:
                    col = G[2]
                put(img, x, y, col)
            elif d_rim_outer <= 1.0 and ry_m >= -rim_outer_Min * 0.85 and (
                (x - ax0) * ux + (y - ay0) * uy
            ) / alen >= 0.72:
                # Thick frosted flared bell rim ring
                if ry_m < 0.0 and rx_m < 2.5:
                    col = W[6] if rx_m < -1.0 else G[6]
                elif rx_m < 3.5:
                    col = G[5]
                else:
                    col = G[4] if ry_m < 1.5 else G[3]
                put(img, x, y, col)
            else:
                # 3/4 top-down curved pear-shaped ice dome shaded from top-left
                px, py = x - ax0, y - ay0
                t = max(0.01, min(1.0, (px * ux + py * uy) / alen))
                d_perp = px * vx + py * vy
                rn = d_perp / max(1.0, pear_radius(t))  # -1 lower-left, +1 upper-right

                # Top-left light hits the upper plane & upper-left dome surface
                light = -0.35 * rn + (1.0 - abs(rn) ** 1.6) * 0.65 + (0.5 - t) * 0.35
                if light > 0.62:
                    col = G[6]
                elif light > 0.40:
                    col = G[5]
                elif light > 0.18:
                    col = G[4]
                elif light > -0.05:
                    col = G[3]
                else:
                    # Subtle translucent ice internal bounce near lower/right edge
                    col = G[3] if abs(rn) > 0.82 else G[2]
                put(img, x, y, col)

    # Hand-placed crisp frost crystals & specular ice highlights on top plane of pear dome
    for fx, fy in ((10, 9), (11, 9), (11, 10), (12, 11), (13, 12), (14, 13), (12, 14)):
        if bell_mask[fy][fx] and not is_outline(bell_mask, fx, fy):
            put(img, fx, fy, W[6])
    for fx, fy in ((14, 10), (15, 12), (17, 13), (11, 16), (13, 15)):
        if bell_mask[fy][fx] and not is_outline(bell_mask, fx, fy):
            put(img, fx, fy, CW[5])

    # 5. Blue clapper (short rod + glossy round blue clapper sphere inside the open mouth)
    # Short clapper rod emerging from inner throat
    put(img, 15, 18, B[0])
    put(img, 16, 18, B[3])
    put(img, 16, 19, B[2])
    put(img, 15, 19, B[0])

    clapper_mask = [[False] * 32 for _ in range(32)]
    ccx, ccy, cr = 18.6, 20.4, 2.75
    for y in range(32):
        for x in range(32):
            if (x - ccx) ** 2 + (y - ccy) ** 2 <= cr ** 2:
                clapper_mask[y][x] = True
    clapper_mask = clean_mask(clapper_mask)

    for y in range(32):
        for x in range(32):
            if not clapper_mask[y][x]:
                continue
            if is_outline(clapper_mask, x, y):
                put(img, x, y, B[0])
            else:
                dx, dy = x - ccx, y - ccy
                if dx <= -0.3 and dy <= -0.3:
                    col = B[5]
                elif dx + dy < 0.4:
                    col = B[4]
                elif dx + dy < 1.6:
                    col = B[3]
                else:
                    col = B[2] if dy < 1.2 else B[1]
                put(img, x, y, col)

    # 6. Small foreground snow drift lip overlapping the buried lower-left rim edge
    fg_snow = [[False] * 32 for _ in range(32)]
    for y in range(22, 28):
        for x in range(6, 17):
            if ((x - 11.2) / 4.6) ** 2 + ((y - 25.0) / 2.2) ** 2 <= 1.0:
                fg_snow[y][x] = True
    fg_snow = clean_mask(fg_snow)
    for y in range(22, 28):
        for x in range(6, 17):
            if not fg_snow[y][x]:
                continue
            if y == 27 or x == 6 or (is_outline(fg_snow, x, y) and y >= 25):
                put(img, x, y, CW[0])
            elif not fg_snow[y - 1][x]:
                put(img, x, y, W[6] if x < 13 else CW[5])
            elif y <= 24:
                put(img, x, y, CW[5])
            elif y == 25:
                put(img, x, y, CW[4])
            else:
                put(img, x, y, CW[2])

    return img


def draw_snowbound_cradle_spinner():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    R = RAMPS["red"]
    CR = RAMPS["cream"]
    B = RAMPS["blue"]
    CW = RAMPS["coolwhite"]
    W = RAMPS["white"]
    T = RAMPS["tile"]

    # 1. Soft opaque ground contact shadow under snowbank
    hline(img, 5, 27, 29, T[1])
    hline(img, 8, 25, 29, T[0])
    hline(img, 9, 23, 30, T[1])

    # 2. Snowbank cradling the leaning spinning top
    snow_mask = [[False] * 32 for _ in range(32)]
    snow_blobs = [
        (7.8, 23.5, 5.8, 4.4),
        (15.2, 24.8, 8.6, 4.2),
        (23.2, 24.3, 6.0, 3.9),
    ]
    for y in range(32):
        for x in range(32):
            for cx, cy, rx, ry in snow_blobs:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    snow_mask[y][x] = True
                    break
    snow_mask = clean_mask(snow_mask)

    for y in range(32):
        for x in range(32):
            if not snow_mask[y][x]:
                continue
            if is_outline(snow_mask, x, y):
                put(img, x, y, CW[0])
            else:
                if y <= 21:
                    col = W[6] if x < 16 else CW[5]
                elif y <= 23:
                    col = CW[5] if x < 14 else CW[4]
                elif y <= 25:
                    col = CW[4] if x < 11 else CW[3]
                elif y == 26:
                    col = CW[2]
                else:
                    col = CW[1]
                # Cast & contact shadow on the snow under the right-leaning wooden belly
                if ((x - 17.5) / 6.8) ** 2 + ((y - 24.3) / 2.5) ** 2 <= 1.0:
                    col = CW[0] if (y <= 25 and x <= 21) else CW[1]
                put(img, x, y, col)

    # 3. Large red wooden spinning top leaning ~16 deg right on its buried point
    ang = math.radians(16.0)
    ax, ay = math.sin(ang), -math.cos(ang)  # Up-right leaning spin axis
    px_v, py_v = math.cos(ang), math.sin(ang)  # Right-down shoulder major axis

    # Broad shoulder center & radii (3/4 tilted top plane)
    scx, scy = 15.8, 12.8
    sh_Maj, sh_Min = 10.5, 5.4
    # Buried point coordinate inside snow along -axis (distance 13.0 px below shoulder)
    cone_len = 13.0

    top_mask = [[False] * 32 for _ in range(32)]
    shoulder_mask = [[False] * 32 for _ in range(32)]

    for y in range(32):
        for x in range(32):
            dx, dy = x - scx, y - scy
            u_maj = dx * px_v + dy * py_v
            u_min = -dx * ax - dy * ay  # Positive toward front/down along viewing tilt
            if (u_maj / sh_Maj) ** 2 + (u_min / sh_Min) ** 2 <= 1.0:
                top_mask[y][x] = True
                shoulder_mask[y][x] = True

            # Bulbous-conical turned wooden body below shoulder down to buried point
            s_down = -dx * ax - dy * ay  # Distance below shoulder center along axis
            if 0.0 <= s_down <= cone_len - 1.2:
                frac = s_down / cone_len  # 0 at shoulder equator, 1 at buried tip
                # Turned cradle-spinner profile: full curved belly tapering to point
                r_cone = sh_Maj * ((1.0 - frac) ** 0.68)
                # Account for 3/4 elliptical cross-section depth at each slice
                slice_min = r_cone * (sh_Min / sh_Maj)
                # Center of slice at depth s_down
                sl_x = scx - ax * s_down
                sl_y = scy - ay * s_down
                sdx, sdy = x - sl_x, y - sl_y
                smaj = sdx * px_v + sdy * py_v
                smin = -sdx * ax - sdy * ay
                if (smaj / max(0.5, r_cone)) ** 2 + (smin / max(0.5, slice_min)) ** 2 <= 1.0:
                    top_mask[y][x] = True

    top_mask = clean_mask(top_mask)

    for y in range(32):
        for x in range(32):
            if not top_mask[y][x]:
                continue
            if is_outline(top_mask, x, y):
                put(img, x, y, R[0])
                continue

            dx, dy = x - scx, y - scy
            u_maj = dx * px_v + dy * py_v
            u_min = -dx * ax - dy * ay
            d_sh = (u_maj / sh_Maj) ** 2 + (u_min / sh_Min) ** 2

            if shoulder_mask[y][x]:
                # Broad 3/4 shoulder plane (slightly domed, top-left lit)
                if d_sh >= 0.78 and u_min > 0.5:
                    # Crisp equator rim highlight separating top shoulder from front cone
                    if u_maj < -1.5:
                        col = R[5]
                    elif u_maj < 4.5:
                        col = R[4]
                    else:
                        col = R[3]
                else:
                    dome_light = -0.55 * (u_maj / sh_Maj) - 0.45 * (u_min / sh_Min)
                    if dome_light > 0.36:
                        col = R[5]
                    elif dome_light > -0.12:
                        col = R[4]
                    elif dome_light > -0.48:
                        col = R[3]
                    else:
                        col = R[2]
                put(img, x, y, col)
            else:
                # Front conical turned-wood belly below the broad shoulder
                s_down = max(0.1, -dx * ax - dy * ay)
                frac = min(0.99, s_down / cone_len)
                r_cone = max(1.0, sh_Maj * ((1.0 - frac) ** 0.68))
                rn = u_maj / r_cone  # -1 left lit side, +1 right shaded side

                if rn < -0.55:
                    idx = 3
                elif rn < -0.10:
                    idx = 4
                elif rn < 0.35:
                    idx = 3
                elif rn < 0.70:
                    idx = 2
                else:
                    idx = 1

                # Turned wood lathe groove rings curving along elliptical cross-section
                groove_coord = s_down - 0.22 * math.sqrt(max(0.0, r_cone ** 2 - u_maj ** 2))
                if abs(groove_coord - 5.2) < 0.48 or abs(groove_coord - 8.3) < 0.45:
                    idx = max(1, idx - 1)

                put(img, x, y, R[idx])

    # 4. Cream spiral painted across the broad shoulder (1.2 turns around peg base)
    # Pre-sample smooth spiral points on the tilted shoulder disk
    spiral_pts = []
    steps = 220
    theta_start = -0.15 * math.pi
    theta_span = 2.30 * math.pi  # 1.15 full turns
    for i in range(steps + 1):
        u = i / steps
        th = theta_start + u * theta_span
        # Start cleanly at peg collar (r=0.25) and expand to outer shoulder (r=0.84)
        rad = 0.24 + 0.60 * u
        # Local coordinates on shoulder (ccw from back-right -> top -> left -> front -> right)
        lmaj = rad * (sh_Maj - 0.6) * math.cos(th)
        lmin = -rad * (sh_Min - 0.4) * math.sin(th)
        sx = scx + lmaj * px_v - lmin * ax
        sy = scy + lmaj * py_v - lmin * ay
        # Smooth brush taper at outer tip
        hw = 0.98 if u < 0.88 else 0.98 * (1.0 - 0.55 * ((u - 0.88) / 0.12))
        spiral_pts.append((sx, sy, hw))

    for y in range(32):
        for x in range(32):
            if not shoulder_mask[y][x] or is_outline(top_mask, x, y):
                continue
            dx, dy = x - scx, y - scy
            u_maj = dx * px_v + dy * py_v
            u_min = -dx * ax - dy * ay
            # Keep 1px red wooden rim border intact around the outer shoulder edge
            if (u_maj / (sh_Maj - 0.9)) ** 2 + (u_min / (sh_Min - 0.7)) ** 2 > 1.0:
                continue

            hit = False
            for sx, sy, hw in spiral_pts:
                if (x - sx) ** 2 + (y - sy) ** 2 <= hw ** 2:
                    hit = True
                    break
            if hit:
                # Shade cream paint consistent with the top-left lit wooden shoulder dome
                dome_light = -0.55 * (u_maj / sh_Maj) - 0.45 * (u_min / sh_Min)
                if dome_light > 0.30:
                    col = CR[6]
                elif dome_light > -0.05:
                    col = CR[5]
                elif dome_light > -0.38:
                    col = CR[4]
                else:
                    col = CR[3]
                put(img, x, y, col)

    # 5. Stout blue peg protruding along leaning axis from dome center
    peg_base_x, peg_base_y = scx + 0.35 * ax, scy + 0.35 * ay - 0.6
    peg_len = 6.6
    peg_top_x = peg_base_x + ax * peg_len
    peg_top_y = peg_base_y + ay * peg_len
    peg_rad = 2.85
    peg_cap_min = 1.45

    peg_mask = [[False] * 32 for _ in range(32)]
    cap_mask = [[False] * 32 for _ in range(32)]

    for y in range(32):
        for x in range(32):
            # Top 3/4 elliptical cap of peg
            tdx, tdy = x - peg_top_x, y - peg_top_y
            tmaj = tdx * px_v + tdy * py_v
            tmin = -tdx * ax - tdy * ay
            if (tmaj / peg_rad) ** 2 + (tmin / peg_cap_min) ** 2 <= 1.0:
                peg_mask[y][x] = True
                cap_mask[y][x] = True

            # Cylindrical peg shaft + curved seating base ellipse
            bdx, bdy = x - peg_base_x, y - peg_base_y
            s_up = bdx * ax + bdy * ay
            pmaj = bdx * px_v + bdy * py_v
            if 0.0 <= s_up <= peg_len and abs(pmaj) <= peg_rad:
                peg_mask[y][x] = True
            if (pmaj / peg_rad) ** 2 + ((-s_up) / peg_cap_min) ** 2 <= 1.0:
                peg_mask[y][x] = True

    peg_mask = clean_mask(peg_mask)

    for y in range(32):
        for x in range(32):
            if not peg_mask[y][x]:
                continue
            if is_outline(peg_mask, x, y):
                put(img, x, y, B[0])
                continue
            tdx, tdy = x - peg_top_x, y - peg_top_y
            tmaj = tdx * px_v + tdy * py_v
            if cap_mask[y][x]:
                col = B[5] if tmaj < 0.2 else B[4]
                put(img, x, y, col)
            else:
                rn = tmaj / peg_rad
                if rn < -0.35:
                    col = B[4]
                elif rn < 0.05:
                    col = B[5]
                elif rn < 0.45:
                    col = B[3]
                else:
                    col = B[2] if rn < 0.75 else B[1]
                put(img, x, y, col)

    # 6. Foreground snow collar wrapping over the spinner's buried point
    fg_snow = [[False] * 32 for _ in range(32)]
    for y in range(22, 28):
        for x in range(8, 19):
            if ((x - 13.0) / 4.8) ** 2 + ((y - 25.2) / 2.2) ** 2 <= 1.0:
                fg_snow[y][x] = True
    fg_snow = clean_mask(fg_snow)

    for y in range(22, 28):
        for x in range(8, 19):
            if not fg_snow[y][x]:
                continue
            if y == 27 or (is_outline(fg_snow, x, y) and y >= 26):
                put(img, x, y, CW[1])
            elif not fg_snow[y - 1][x]:
                # Pushed-up snow crest hugging the buried red wooden cone
                put(img, x, y, W[6] if x < 14 else CW[5])
            elif y <= 24:
                put(img, x, y, CW[5] if x < 14 else CW[4])
            elif y == 25:
                put(img, x, y, CW[4] if x < 13 else CW[3])
            else:
                put(img, x, y, CW[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Expected output directory in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-skating-pond-puck-bin": draw_puck_bin(),
        "fa-frosted-pear-bell": draw_frosted_pear_bell(),
        "fa-snowbound-cradle-spinner": draw_snowbound_cradle_spinner(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()