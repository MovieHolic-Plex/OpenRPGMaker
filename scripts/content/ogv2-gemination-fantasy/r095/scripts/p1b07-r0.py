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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def put(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def draw_line(px, w, h, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(px, w, h, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_ellipse(px, w, h, cx, cy, rx, ry, color):
    x_min = max(0, int(math.floor(cx - rx - 1)))
    x_max = min(w - 1, int(math.ceil(cx + rx + 1)))
    y_min = max(0, int(math.floor(cy - ry - 1)))
    y_max = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                px[x, y] = color


def point_in_poly(px_x, px_y, verts):
    inside = False
    n = len(verts)
    j = n - 1
    for i in range(n):
        xi, yi = verts[i]
        xj, yj = verts[j]
        if ((yi > px_y) != (yj > px_y)) and (
            px_x < (xj - xi) * (px_y - yi) / (yj - yi + 1e-12) + xi
        ):
            inside = not inside
        j = i
    return inside


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) == (0, 0, 0) or (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def draw_dripstone_bucket_stool():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()

    K = PAL["kuro"]
    C = PAL["cream"]
    B = PAL["brick"]
    SH_SOFT = PAL["pavement"][0]
    SH_DARK = PAL["ink"][0]

    # 1. Soft opaque contact shadow under the tripod stool
    fill_ellipse(px, w, h, 15.5, 27.2, 11.8, 2.9, SH_SOFT)
    fill_ellipse(px, w, h, 15.5, 27.2, 9.2, 2.0, SH_DARK)
    fill_ellipse(px, w, h, 6.5, 27.0, 3.3, 1.4, SH_DARK)
    fill_ellipse(px, w, h, 24.5, 27.0, 3.3, 1.4, SH_DARK)
    fill_ellipse(px, w, h, 15.5, 29.3, 3.6, 1.4, SH_DARK)

    # 2. Dark underside hollow of the inverted bucket mouth (between feet)
    fill_ellipse(px, w, h, 15.5, 20.5, 10.2, 3.3, K[0])
    fill_ellipse(px, w, h, 15.5, 21.0, 8.8, 2.5, K[1])

    # 3. Inverted black bucket body (frustum widening toward bottom mouth rim)
    # Stack horizontal cross-section ellipses from bottom mouth (cy=19.2) up to seat top (cy=6.5)
    rib_centers = [10.4, 14.2, 18.6]
    steps = 52
    for i in range(steps + 1):
        t = 1.0 - (i / steps)  # 1.0 at bottom rim -> 0.0 at top seat
        cy = 6.5 + t * 12.7
        rx = 8.4 + t * 2.1
        ry = 3.2 + t * 0.5

        is_rib = any(abs(cy - rc) < 0.55 for rc in rib_centers)
        is_under_rib = any(0.55 <= (cy - rc) < 1.15 for rc in rib_centers)
        if is_rib:
            rx += 0.75
            ry += 0.25

        x_min = max(0, int(math.floor(15.5 - rx - 1)))
        x_max = min(w - 1, int(math.ceil(15.5 + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(h - 1, int(math.ceil(cy + ry + 1)))

        for y in range(y_min, y_max + 1):
            # Only draw front-facing half for wall layers so silhouette stays clean
            if i < steps and y < cy - 0.5:
                continue
            for x in range(x_min, x_max + 1):
                nx = (x - 15.5) / rx
                ny = (y - cy) / ry
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    # Outline on left, right, and very bottom mouth rim
                    if abs(nx) > 0.89 or (i <= 2 and d2 > 0.82 and y >= cy):
                        col = K[0]
                    elif is_under_rib and y >= cy + 0.3:
                        col = K[0] if nx > 0.25 else K[1]
                    elif is_rib:
                        if nx < -0.55:
                            col = K[3]
                        elif nx < -0.05:
                            col = K[5] if cy < 15.0 else K[4]
                        elif nx < 0.38:
                            col = K[4] if cy < 15.0 else K[3]
                        elif nx < 0.72:
                            col = K[2]
                        else:
                            col = K[1]
                    else:
                        if nx < -0.62:
                            col = K[2]
                        elif nx < -0.10:
                            col = K[3]
                        elif nx < 0.38:
                            col = K[2]
                        else:
                            col = K[1]
                    px[x, y] = col

    # 4. Ribbed stool seat top plane (y = 3..10, ~31% of total height)
    cx_top, cy_top, rx_top, ry_top = 15.5, 6.5, 8.5, 3.4
    for y in range(2, 12):
        for x in range(6, 26):
            nx = (x - cx_top) / rx_top
            ny = (y - cy_top) / ry_top
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.78:
                    # Outer outline at back/sides, lit front chime bevel separating top & front
                    if y <= cy_top + 0.5 and d2 > 0.84:
                        px[x, y] = K[0]
                    elif y > cy_top + 0.5 and d2 > 0.87:
                        px[x, y] = K[0] if nx > 0.55 else (K[4] if nx < 0.1 else K[3])
                    else:
                        px[x, y] = K[5] if (nx < -0.1 and ny < 0.2) else (K[4] if nx < 0.35 else K[2])
                elif d2 > 0.56:
                    # Recessed chime groove inside top rim
                    px[x, y] = K[1] if (nx < 0.1 and ny < 0.1) else K[2]
                else:
                    # Inner seat disk with molded horizontal parallel seat ribs
                    if y in (5, 7):
                        px[x, y] = K[5] if nx < -0.15 else (K[4] if nx < 0.35 else K[3])
                    elif y == 6:
                        px[x, y] = K[2] if nx < 0.25 else K[1]
                    else:
                        px[x, y] = K[4] if (nx + ny < -0.15) else (K[3] if nx < 0.35 else K[2])

    # Crisp outer top contour of the bucket seat
    for x in range(7, 25):
        nx = (x - cx_top) / rx_top
        if abs(nx) <= 1.0:
            y_back = int(round(cy_top - ry_top * math.sqrt(max(0.0, 1.0 - nx * nx))))
            put(px, w, h, x, y_back, K[0])

    # 5. Three thick cream mineral (dripstone/calcite) feet supporting the bucket rim
    def draw_mineral_foot(fx0, fy_top, fy_bot, side_bias):
        # fx0 is left x of a 6px-wide chunky stalagmite/mineral foot (fx0 .. fx0+5)
        height = fy_bot - fy_top
        for dy in range(height + 1):
            y = fy_top + dy
            # Organic dripstone profile: narrower grip at top, bulbous mineral nodules below
            if dy == 0:
                xs = [1, 2, 3, 4]
            elif dy == height:
                xs = [1, 2, 3, 4]
            else:
                xs = [0, 1, 2, 3, 4, 5]

            for dx in xs:
                x = fx0 + dx
                is_border = (
                    dx == xs[0]
                    or dx == xs[-1]
                    or dy == 0
                    or dy == height
                    or (dy == 1 and dx in (0, 5))
                    or (dy == height - 1 and dx in (0, 5))
                )
                if is_border:
                    put(px, w, h, x, y, C[0])
                else:
                    # Layered mineral bulge shading (light from top-left)
                    nodule_band = (dy in (2, 5))
                    groove_band = (dy == 4)
                    if groove_band:
                        col = C[2] if dx <= 2 else C[1]
                    elif dx == 1:
                        col = C[6] if (nodule_band and side_bias <= 0) else C[5]
                    elif dx == 2:
                        col = C[5] if nodule_band else C[4]
                    elif dx == 3:
                        col = C[3] if side_bias <= 0 else C[2]
                    else:
                        col = C[2] if dy < height - 2 else C[1]
                    put(px, w, h, x, y, col)

        # Extra mineral dripstone tooth overlapping bucket rim
        put(px, w, h, fx0 + 2, fy_top - 1, C[0])
        put(px, w, h, fx0 + 3, fy_top - 1, C[0])
        put(px, w, h, fx0 + 2, fy_top, C[5] if side_bias <= 0 else C[4])
        put(px, w, h, fx0 + 3, fy_top, C[3])

    # Left-flank foot, right-flank foot, and front-center foot (true 120-deg tripod)
    draw_mineral_foot(4, 19, 27, -1)
    draw_mineral_foot(22, 19, 27, 1)
    draw_mineral_foot(13, 21, 29, 0)

    # 6. Rust-red bail handle folded across the front face of the bucket
    # Side mounting ears/lugs at (5..7, 12..14) and (24..26, 12..14)
    for lx, lit in ((5, True), (24, False)):
        for dy in range(3):
            for dx in range(3):
                if dx in (0, 2) or dy in (0, 2):
                    put(px, w, h, lx + dx, 12 + dy, B[0])
                else:
                    put(px, w, h, lx + dx, 12 + dy, B[5] if lit else B[3])

    # Cast 1px contact shadow of bail handle onto the black bucket wall
    for x in range(6, 26):
        t = (x - 15.5) / 9.8
        y_wire = int(round(13.2 + 4.3 * math.sqrt(max(0.0, 1.0 - t * t))))
        put(px, w, h, x, y_wire + 2, K[0])

    # Curved rust-red bail wire arcing across the front
    for x in range(6, 26):
        t = (x - 15.5) / 9.8
        y_wire = int(round(13.2 + 4.3 * math.sqrt(max(0.0, 1.0 - t * t))))
        put(px, w, h, x, y_wire - 1, B[0])
        put(px, w, h, x, y_wire + 1, B[0])
        if x < 12:
            wire_col = B[5] if x < 10 else B[4]
        elif x <= 19:
            wire_col = B[4]
        else:
            wire_col = B[3] if x < 23 else B[2]
        put(px, w, h, x, y_wire, wire_col)

    # Thick rust-red cylindrical bail grip centered on the front (x = 12..19, y = 16..19)
    for y in range(16, 20):
        for x in range(12, 20):
            if y in (16, 19) or x in (12, 19):
                put(px, w, h, x, y, B[0])
            elif y == 17:
                put(px, w, h, x, y, B[6] if x <= 15 else (B[5] if x <= 17 else B[4]))
            else:
                put(px, w, h, x, y, B[4] if x <= 15 else (B[3] if x <= 17 else B[2]))

    return img


def draw_spelunkers_hooded_cradle():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()

    W = PAL["straw"]
    CP = PAL["brick"]
    ST = PAL["steel"]
    OR = PAL["orange"]
    YL = PAL["yellow"]
    SH_SOFT = PAL["pavement"][0]
    SH_DARK = PAL["ink"][0]

    # 1. Soft opaque contact shadow under wicker cradle
    fill_ellipse(px, w, h, 15.5, 28.6, 11.8, 2.3, SH_SOFT)
    fill_ellipse(px, w, h, 15.5, 28.6, 9.2, 1.5, SH_DARK)

    # 2. Back rim and dark interior cavity of the level wicker carrying cradle
    for y in range(14, 28):
        for x in range(5, 27):
            if (x in (5, 26) and y in (14, 27)):
                continue
            if y == 14:
                put(px, w, h, x, y, W[0])
            elif y == 15:
                put(px, w, h, x, y, W[2] if x < 16 else W[1])
            else:
                put(px, w, h, x, y, SH_DARK)

    # 3. Broad wicker hoop handle arching high above the copper hood (y = 1..15)
    for y in range(1, 16):
        for x in range(4, 28):
            nx_o = (x - 15.5) / 11.6
            ny_o = (y - 14.5) / 13.6
            nx_i = (x - 15.5) / 8.5
            ny_i = (y - 14.5) / 9.4
            d_out = nx_o * nx_o + ny_o * ny_o
            d_in = nx_i * nx_i + ny_i * ny_i
            if d_out <= 1.0 and d_in >= 1.0:
                if d_out > 0.84 or d_in < 1.24:
                    put(px, w, h, x, y, W[0])
                else:
                    # Broad woven strap with top-left highlight and diagonal braid texture
                    braid = ((x + y) % 2 == 0)
                    if y <= 4:
                        if x < 15:
                            col = W[5] if braid else W[4]
                        elif x < 20:
                            col = W[4] if braid else W[3]
                        else:
                            col = W[3] if braid else W[2]
                    elif x < 10:
                        col = W[5] if (x == 5 and braid) else (W[4] if braid else W[3])
                    else:
                        col = W[3] if (x == 25 and braid) else (W[2] if braid else W[1])
                    put(px, w, h, x, y, col)

    # 4. Large square lantern Body sitting TILTED (~13 deg clockwise) inside the cradle
    # Left 3/4 side face of the square lantern
    left_body_quad = [(9.0, 11.5), (11.0, 14.0), (9.0, 25.5), (7.0, 23.0)]
    # Broad front square face of the lantern
    front_body_quad = [(11.0, 14.0), (22.0, 16.5), (20.0, 27.0), (9.0, 25.5)]

    for y in range(11, 28):
        for x in range(7, 23):
            if point_in_poly(x + 0.5, y + 0.5, left_body_quad):
                # Left iron frame + sliver of warm side amber glass
                if x <= 8 or y <= 13 or y >= 24:
                    put(px, w, h, x, y, ST[2] if x == 8 else ST[0])
                else:
                    put(px, w, h, x, y, OR[3] if (x + y) % 2 == 0 else OR[2])
            elif point_in_poly(x + 0.5, y + 0.5, front_body_quad):
                # Check distance to tilted square frame edges for steel border vs amber pane
                on_left_post = (x - (11.0 - 0.18 * (y - 14.0))) < 1.35
                on_right_post = ((22.0 - 0.18 * (y - 16.5)) - x) < 1.35
                y_top_edge = 14.0 + 0.227 * (x - 11.0)
                y_bot_edge = 25.5 + 0.136 * (x - 9.0)
                if on_left_post:
                    put(px, w, h, x, y, ST[3] if x >= 10 else ST[1])
                elif on_right_post:
                    put(px, w, h, x, y, ST[0] if x >= 21 else ST[1])
                elif y < y_top_edge + 1.1 or y > y_bot_edge - 1.1:
                    put(px, w, h, x, y, ST[1])
                else:
                    # Glowing amber glass pane with bright flame core
                    dx_f = (x - 15.3)
                    dy_f = (y - 21.2) * 0.85
                    dist = math.sqrt(dx_f * dx_f + dy_f * dy_f)
                    if (x == 13 and y in (16, 17)) or (x == 12 and y == 17):
                        # Top-left glass specular glint
                        col = YL[4]
                    elif dist < 1.55 or (x == 15 and y == 19):
                        col = YL[5]
                    elif dist < 2.8:
                        col = YL[4]
                    elif dist < 4.3:
                        col = OR[4]
                    elif dist < 5.7:
                        col = OR[3]
                    else:
                        col = OR[2] if x < 17 else OR[1]
                    put(px, w, h, x, y, col)

    # 5. Front structure of the level wicker carrying cradle (exposing amber pane between slats)
    # Left woven corner post (x = 5..7, y = 15..27)
    for y in range(15, 28):
        for x in range(5, 8):
            if x == 5 or (y == 15 and x < 7):
                put(px, w, h, x, y, W[0])
            elif x == 6:
                put(px, w, h, x, y, W[5] if y % 2 == 0 else W[4])
            else:
                put(px, w, h, x, y, W[3] if y % 2 == 0 else W[4])

    # Right woven corner post (x = 24..26, y = 15..27)
    for y in range(15, 28):
        for x in range(24, 27):
            if x == 26 or (y == 15 and x > 24):
                put(px, w, h, x, y, W[0])
            elif x == 24:
                put(px, w, h, x, y, W[3] if y % 2 == 0 else W[2])
            else:
                put(px, w, h, x, y, W[2] if y % 2 == 0 else W[1])

    # Level horizontal front upper wicker collar/rail (x = 6..25, y = 17..18)
    for x in range(6, 26):
        if x in (5, 26):
            continue
        # Top edge of front rail
        if x < 14:
            top_c = W[5] if x % 2 == 0 else W[4]
            bot_c = W[3] if x % 2 == 0 else W[2]
        elif x < 20:
            top_c = W[4] if x % 2 == 0 else W[3]
            bot_c = W[2] if x % 2 == 0 else W[1]
        else:
            top_c = W[3] if x % 2 == 0 else W[2]
            bot_c = W[1]
        put(px, w, h, x, 17, top_c)
        put(px, w, h, x, 18, bot_c)
    # Dark underside shadow under rail only over the slats/posts (keep amber glowing!)
    for sx in (6, 7, 11, 12, 19, 20, 24, 25):
        put(px, w, h, sx, 18, W[0] if sx > 18 else W[1])

    # Two vertical front wicker slats (x = 11..12 and x = 19..20, y = 19..25)
    # Leaving 3 glowing gaps: left (x=8..10), wide center amber pane (x=13..18), right (x=21..23)
    for y in range(19, 26):
        # Left front slat (x = 11..12): inner edge x=12 catches warm amber bounce light
        put(px, w, h, 11, y, W[3] if y % 2 == 1 else W[2])
        put(px, w, h, 12, y, W[4] if y % 2 == 0 else W[3])
        # Right front slat (x = 19..20): inner edge x=19 catches warm amber bounce light
        put(px, w, h, 19, y, W[4] if y % 2 == 1 else W[3])
        put(px, w, h, 20, y, W[1] if y % 2 == 0 else W[2])

    # Level woven wicker cradle base tray (x = 5..26, y = 26..28)
    for y in range(26, 29):
        for x in range(5, 27):
            if y == 28 and x in (5, 26):
                continue
            if y == 28 or x in (5, 26) or (y == 27 and x in (5, 26)):
                put(px, w, h, x, y, W[0])
            elif y == 26:
                if 13 <= x <= 18:
                    # Warm amber light reflecting onto the top lip of the wicker base
                    put(px, w, h, x, y, W[5] if x % 2 == 0 else W[4])
                elif x < 13:
                    put(px, w, h, x, y, W[4] if x % 2 == 0 else W[3])
                else:
                    put(px, w, h, x, y, W[3] if x % 2 == 0 else W[2])
            else:
                if x < 16:
                    put(px, w, h, x, y, W[3] if x % 2 == 1 else W[2])
                else:
                    put(px, w, h, x, y, W[2] if x % 2 == 1 else W[1])

    # 6. Tilted 3D Square Copper Hood (pyramidal 4-sided hood overhanging the lantern)
    left_hood_facet = [(13.5, 7.2), (14.5, 8.5), (10.0, 13.2), (8.2, 10.2)]
    front_hood_facet = [(14.5, 8.5), (18.8, 9.5), (22.6, 16.2), (10.0, 13.2)]
    right_hood_facet = [(18.8, 9.5), (18.0, 8.0), (22.8, 12.8), (22.6, 16.2)]

    for y in range(7, 17):
        for x in range(8, 24):
            cx_p, cy_p = x + 0.5, y + 0.5
            if point_in_poly(cx_p, cy_p, left_hood_facet):
                # Left sloped copper facet faces directly into top-left light
                put(px, w, h, x, y, CP[6] if x >= 11 else CP[5])
            elif point_in_poly(cx_p, cy_p, front_hood_facet):
                # Broad front sloped copper facet graded left-to-right
                t_u = (x - 10.0) / 12.5
                if t_u < 0.28:
                    col = CP[5]
                elif t_u < 0.58:
                    col = CP[4]
                elif t_u < 0.82:
                    col = CP[3]
                else:
                    col = CP[2]
                put(px, w, h, x, y, col)
            elif point_in_poly(cx_p, cy_p, right_hood_facet):
                put(px, w, h, x, y, CP[1] if x >= 21 else CP[2])

    # Crisp copper hood outlines, ridge highlight, and rolled eave rim
    draw_line(px, w, h, 13, 7, 8, 10, CP[0])
    draw_line(px, w, h, 8, 10, 10, 13, CP[0])
    draw_line(px, w, h, 10, 13, 22, 16, CP[0])
    draw_line(px, w, h, 10, 12, 21, 15, CP[5])  # Rolled copper eave highlight
    draw_line(px, w, h, 18, 8, 22, 12, CP[0])
    draw_line(px, w, h, 22, 12, 22, 16, CP[0])
    draw_line(px, w, h, 14, 9, 10, 12, CP[6])  # Specular front-left corner ridge

    # Tilted square copper vent cap at peak of hood (x = 13..19, y = 6..9)
    draw_line(px, w, h, 14, 6, 18, 7, CP[0])
    draw_line(px, w, h, 14, 7, 18, 8, CP[5])
    put(px, w, h, 14, 7, CP[6])
    put(px, w, h, 15, 7, CP[6])
    draw_line(px, w, h, 14, 8, 18, 9, CP[3])
    put(px, w, h, 13, 7, CP[0])
    put(px, w, h, 13, 8, CP[0])
    put(px, w, h, 19, 7, CP[0])
    put(px, w, h, 19, 8, CP[0])
    put(px, w, h, 19, 9, CP[0])

    return img


def draw_giants_walnut_whistle():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()

    WD = PAL["wood"]
    DW = PAL["darkwood"]
    SH_SOFT = PAL["pavement"][0]
    SH_DARK = PAL["ink"][0]

    # 1. Soft opaque contact shadow along the bottom of the horizontal whistle
    for x in range(3, 29):
        if x <= 8:
            put(px, w, h, x, 13, SH_DARK if 4 <= x <= 7 else SH_SOFT)
        elif x <= 23:
            put(px, w, h, x, 15, SH_DARK if 11 <= x <= 21 else SH_SOFT)
        else:
            y_sh = 14 if x <= 26 else 13
            put(px, w, h, x, y_sh, SH_SOFT)

    # 2. Short squared mouthpiece on the left (x = 1..8, y = 4..12)
    # Top plane: y = 4..8, Front vertical face: y = 9..12
    for x in range(1, 9):
        for y in range(4, 13):
            if x == 1:
                if 5 <= y <= 11:
                    put(px, w, h, x, y, WD[0])
            elif y == 4 or y == 12:
                put(px, w, h, x, y, WD[0])
            elif x == 2 and y in (8, 9):
                # Dark rectangular airway blow-slot on the squared mouthpiece tip
                put(px, w, h, x, y, DW[0])
            elif x == 3 and y == 8:
                put(px, w, h, x, y, DW[1])
            elif y == 5:
                put(px, w, h, x, y, WD[6] if 3 <= x <= 6 else WD[5])
            elif y == 6:
                put(px, w, h, x, y, WD[4] if x != 6 else WD[3])
            elif y == 7:
                put(px, w, h, x, y, WD[5] if x <= 5 else WD[4])
            elif y == 8:
                # Crisp 90-deg squared front-top bevel edge
                put(px, w, h, x, y, WD[6] if x <= 6 else WD[5])
            elif y == 9:
                put(px, w, h, x, y, WD[3])
            elif y == 10:
                put(px, w, h, x, y, WD[3] if x in (4, 5) else WD[2])
            elif y == 11:
                put(px, w, h, x, y, WD[1])

    # 3. Main flat-sided rounded walnut chamber + thick rounded loop end (x = 9..30)
    # Define clean top outline y_back(x), front bevel ridge y_ridge(x), and bottom outline y_bot(x)
    def body_bounds(x):
        if x == 9:
            return 2, 8, 13
        if x in (10, 11):
            # Transverse deep notch indents both the back silhouette and front bevel!
            return 2, 10, 14
        if x == 12:
            return 1, 9, 14
        if 13 <= x <= 21:
            return 1, 8, 14
        if x == 22:
            return 1, 8, 14
        if x in (23, 24, 25):
            return 2, 8, 13
        if x in (26, 27):
            return 2, 8, 13
        if x == 28:
            return 3, 8, 12
        if x == 29:
            return 4, 8, 11
        return 5, 7, 10  # x == 30 rounded tip

    for x in range(9, 31):
        y_top, y_bevel, y_bot = body_bounds(x)
        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot or x == 30:
                put(px, w, h, x, y, WD[0])
            elif x == 9 and y in (2, 3, 13):
                put(px, w, h, x, y, WD[0])
            elif y < y_bevel:
                # Flat top plane of the giant walnut whistle (~45% height)
                # Subtle organic walnut woodgrain streaks
                grain_hi = (y == 3 and 14 <= x <= 19) or (y == 5 and 15 <= x <= 18)
                grain_dk = (y == 4 and 16 <= x <= 21) or (y == 6 and 14 <= x <= 20 and x % 3 == 0)
                if grain_hi:
                    col = WD[6] if x <= 17 else WD[5]
                elif grain_dk:
                    col = WD[3]
                elif x <= 18 and y <= 5:
                    col = WD[5]
                elif x <= 24:
                    col = WD[4]
                else:
                    col = WD[4] if y <= 5 else WD[3]
                put(px, w, h, x, y, col)
            elif y == y_bevel:
                # Front-top edge separating flat top plane from vertical front side
                if x <= 18:
                    col = WD[6] if 13 <= x <= 16 else WD[5]
                elif x <= 25:
                    col = WD[5] if x <= 21 else WD[4]
                else:
                    col = WD[3]
                put(px, w, h, x, y, col)
            else:
                # Vertical front wall showing thick walnut depth and right/bottom shading
                rel_y = y - y_bevel
                bot_dist = y_bot - y
                if bot_dist == 1:
                    col = WD[1]
                elif x >= 27:
                    col = WD[1] if rel_y >= 2 else WD[2]
                elif x >= 21:
                    col = WD[2] if rel_y == 1 else WD[1]
                else:
                    if rel_y == 1:
                        col = WD[3]
                    elif rel_y == 2:
                        col = WD[3] if (14 <= x <= 17) else WD[2]
                    else:
                        col = WD[2] if x <= 15 else WD[1]
                put(px, w, h, x, y, col)

    # Shoulder outline step between mouthpiece (y=4..12) and wider body (y=2..14)
    put(px, w, h, 9, 2, WD[0])
    put(px, w, h, 9, 3, WD[0])
    put(px, w, h, 9, 13, WD[0])

    # 4. Deep transverse fipple notch cut across the top (x = 9..13, y = 2..10)
    # Left drop wall facing away from top-left light
    for y in range(3, 9):
        put(px, w, h, 9, y, WD[1] if y <= 5 else DW[1])
    # Pitch-dark deep sound aperture floor across the entire top width
    for x in (10, 11):
        put(px, w, h, x, 2, WD[0])
        put(px, w, h, x, 3, DW[1])
        for y in range(4, 10):
            put(px, w, h, x, y, DW[0])
        put(px, w, h, x, 10, WD[0])
    # Sloped fipple blade ramp (x = 12..13) catching bright top-left light!
    for y in range(2, 10):
        if y == 2:
            put(px, w, h, 12, y, WD[0])
            put(px, w, h, 13, y, WD[5])
        elif y <= 8:
            put(px, w, h, 12, y, WD[6])
            put(px, w, h, 13, y, WD[6] if y <= 5 else WD[5])
        else:
            put(px, w, h, 12, y, WD[5])

    # 5. Thick loop carved all the way through the rounded right end (hole at x = 24..27, y = 4..7)
    # Top/inner rim outline of the carved hole
    for x in range(24, 28):
        put(px, w, h, x, 4, WD[0])
    for y in range(5, 8):
        put(px, w, h, 23, y, WD[4] if y < 7 else WD[5])
        put(px, w, h, 24, y, DW[1] if y == 5 else WD[0])
        put(px, w, h, 27, y, WD[0])
    # 3D inner vertical back wall of the carved wood visible in upper part of hole (y = 5)
    put(px, w, h, 25, 5, WD[1])
    put(px, w, h, 26, 5, DW[1])
    # Genuine pass-through opening at bottom of hole (alpha = 0)
    put(px, w, h, 25, 6, TRANSPARENT)
    put(px, w, h, 26, 6, TRANSPARENT)
    put(px, w, h, 25, 7, TRANSPARENT)
    put(px, w, h, 26, 7, TRANSPARENT)
    # Front inner rim of loop catching top-left light along y = 8..9
    for x in range(24, 28):
        put(px, w, h, x, 8, WD[0] if x in (24, 27) else WD[0])
        put(px, w, h, x, 9, WD[5] if x <= 26 else WD[4])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dripstone-bucket-stool", (32, 32), draw_dripstone_bucket_stool()),
        ("fa-spelunkers-hooded-cradle", (32, 32), draw_spelunkers_hooded_cradle()),
        ("fa-giants-walnut-whistle", (32, 16), draw_giants_walnut_whistle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()