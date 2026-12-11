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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def pset(img, x, y, col):
    w, h = img.size
    ix, iy = int(round(x)), int(round(y))
    if 0 <= ix < w and 0 <= iy < h:
        img.putpixel((ix, iy), col)


def pget(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def draw_line_px(img, x0, y0, x1, y1, col):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        pset(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def apply_material_outline(layer, outline_col, bottom_outline_col=None):
    w, h = layer.size
    out = layer.copy()
    for y in range(h):
        for x in range(w):
            if pget(layer, x, y)[3] == 0:
                continue
            is_edge = False
            is_bottom_right = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if pget(layer, nx, ny)[3] == 0:
                    is_edge = True
                    if nx > x or ny > y:
                        is_bottom_right = True
            if is_edge:
                if bottom_outline_col is not None and is_bottom_right:
                    pset(out, x, y, bottom_outline_col)
                else:
                    pset(out, x, y, outline_col)
    return out


def composite_over(dst, src):
    w, h = dst.size
    for y in range(h):
        for x in range(w):
            c = pget(src, x, y)
            if c[3] == 255:
                pset(dst, x, y, c)


def draw_twig_segment(layer, x0, y0, x1, y1, radius, ramp, shade_shift=0):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 3) + 1
    for i in range(steps + 1):
        t = i / steps
        cx = x0 + (x1 - x0) * t
        cy = y0 + (y1 - y0) * t
        r_int = int(math.ceil(radius + 1))
        for dy in range(-r_int, r_int + 1):
            for dx in range(-r_int, r_int + 1):
                if dx * dx + dy * dy <= radius * radius:
                    px, py = int(round(cx + dx)), int(round(cy + dy))
                    light = (-dx * 0.7 - dy * 0.7) / max(0.8, radius)
                    idx = int(round(2.6 + light * 1.6 + shade_shift))
                    idx = max(1, min(len(ramp) - 1, idx))
                    pset(layer, px, py, ramp[idx])


def draw_moss_bed(img, blobs, y_min_clamp=0, center_dip=None):
    w, h = img.size
    mask = [[False] * w for _ in range(h)]
    for cx, cy, rx, ry in blobs:
        for y in range(max(y_min_clamp, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    if center_dip is not None:
                        dx_c = abs(x - center_dip[0])
                        if dx_c <= center_dip[1] and y < center_dip[2]:
                            continue
                    mask[y][x] = True

    rng = random.Random(101)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    y_vals = [y for y in range(h) for x in range(w) if mask[y][x]]
    if not y_vals:
        return
    min_y, max_y = min(y_vals), max(y_vals)
    span_y = max(1, max_y - min_y)

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            vy = (y - min_y) / span_y
            vx = (x - w * 0.35) / max(1, w)
            tuft = ((x * 7 + y * 13) % 5 == 0) or (rng.random() < 0.16)
            if vy > 0.72:
                idx = 1 if vx > 0.1 else 2
            elif vy > 0.45:
                idx = 2 if vx > 0.15 else 3
                if tuft:
                    idx += 1
            else:
                idx = 3 if vx > 0.2 else 4
                if tuft and vx < 0.15:
                    idx = 5
            idx = max(1, min(5, idx))
            pset(layer, x, y, PAL["moss"][idx])

    layer = apply_material_outline(layer, PAL["moss"][0], PAL["foliage"][0])
    composite_over(img, layer)


def draw_maple_seed_seat(img, cx, cy, wing_dir):
    w, h = img.size
    wing = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # Winged samara blade flaring upward and outward from one side of the cupped nutlet
    wx0 = cx + wing_dir * 2.5
    wy0 = cy - 0.5
    wx1 = cx + wing_dir * 8.2
    wy1 = cy - 5.0
    vx = wx1 - wx0
    vy = wy1 - wy0
    vlen = math.hypot(vx, vy)
    ux, uy = vx / vlen, vy / vlen
    nx, ny = -uy, ux

    for y in range(max(0, int(cy - 8)), min(h, int(cy + 3))):
        for x in range(max(0, int(cx - 11)), min(w, int(cx + 12))):
            rx = x - wx0
            ry = y - wy0
            along = (rx * ux + ry * uy) / vlen
            across = rx * nx + ry * ny
            if -0.05 <= along <= 1.05:
                half_w = 2.3 * math.sin(max(0.0, min(1.0, (along + 0.08) / 1.13)) * math.pi) ** 0.65
                curve_shift = -0.6 * math.sin(max(0.0, min(1.0, along)) * math.pi)
                if abs(across - curve_shift) <= half_w:
                    is_top_rib = (wing_dir == 1 and (across - curve_shift) < -half_w * 0.35) or (
                        wing_dir == -1 and (across - curve_shift) > half_w * 0.35
                    )
                    if is_top_rib:
                        col = PAL["straw"][5] if along < 0.65 else PAL["straw"][4]
                    elif along > 0.72:
                        col = PAL["maple"][4]
                    elif along > 0.48:
                        col = PAL["rooftile"][5]
                    elif abs(across - curve_shift) < 0.45:
                        col = PAL["straw"][2]
                    else:
                        col = PAL["straw"][4] if along < 0.35 else PAL["straw"][3]
                    pset(wing, x, y, col)

    wing = apply_material_outline(wing, PAL["straw"][0], PAL["maple"][0])
    composite_over(img, wing)

    # Cupped seed nutlet gondola in 3/4 view (open hollow top plane + rounded ribbed belly)
    cup = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rx_cup, ry_cup = 4.4, 3.2
    for y in range(int(cy - 4), int(cy + 5)):
        for x in range(int(cx - 5), int(cx + 6)):
            nx_c = (x - cx) / rx_cup
            ny_c = (y - (cy + 0.2)) / ry_cup
            if nx_c * nx_c + ny_c * ny_c <= 1.0:
                if y <= cy - 1:
                    col = PAL["straw"][4] if x <= cx else PAL["cedar"][4]
                else:
                    rib = (x - int(cx)) % 2 == 0
                    if x < cx - 1 and y <= cy + 1:
                        col = PAL["cedar"][5] if rib else PAL["rooftile"][5]
                    elif x <= cx + 1 and y <= cy + 1:
                        col = PAL["rooftile"][5] if rib else PAL["rooftile"][4]
                    else:
                        col = PAL["cedar"][2] if rib else PAL["maple"][2]
                pset(cup, x, y, col)

    cup = apply_material_outline(cup, PAL["wood"][0], PAL["maple"][0])

    # Carve open 3/4 hollow cup top plane and bright rim
    for dx in range(-3, 4):
        pset(cup, cx + dx, cy - 2, PAL["straw"][4] if dx <= 1 else PAL["cedar"][3])
    for dx in range(-3, 4):
        if abs(dx) == 3:
            pset(cup, cx + dx, cy - 1, PAL["straw"][5] if dx < 0 else PAL["cedar"][3])
        else:
            pset(cup, cx + dx, cy - 1, PAL["wood"][1] if dx <= 0 else PAL["maple"][1])
    for dx in range(-2, 3):
        pset(cup, cx + dx, cy, PAL["straw"][5] if dx <= 0 else PAL["cedar"][5])

    composite_over(img, cup)


def build_ferris_wheel():
    w, h = 48, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Lush 3/4 moss bed with slight dip under the lowest seat so it hovers 1px above
    moss_blobs = [
        (24.0, 43.2, 18.5, 3.2),
        (12.5, 42.0, 8.0, 3.4),
        (35.5, 42.2, 8.2, 3.4),
        (24.0, 43.8, 12.0, 2.6),
    ]
    draw_moss_bed(img, moss_blobs, y_min_clamp=38, center_dip=(23, 5, 41))

    # Contact shadows on moss under twigs and lowest seat
    for x in range(19, 28):
        if pget(img, x, 41)[3] == 255:
            pset(img, x, 41, PAL["foliage"][0])
        if pget(img, x, 42)[3] == 255 and 20 <= x <= 26:
            pset(img, x, 42, PAL["moss"][0])
    for x in range(10, 15):
        if pget(img, x, 40)[3] == 255:
            pset(img, x, 40, PAL["foliage"][0])
    for x in range(34, 39):
        if pget(img, x, 43)[3] == 255:
            pset(img, x, 43, PAL["foliage"][0])

    # 2. Back Y-forked twig support (planted back-left, forking behind wheel axle)
    back_twig = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_twig_segment(back_twig, 12, 40, 15, 32, 1.7, PAL["darkwood"], shade_shift=0)
    draw_twig_segment(back_twig, 15, 32, 18, 24, 1.6, PAL["darkwood"], shade_shift=0)
    # Upper-left fork prong
    draw_twig_segment(back_twig, 18, 24, 16, 17, 1.2, PAL["darkwood"], shade_shift=0)
    draw_twig_segment(back_twig, 16, 17, 15, 12, 0.9, PAL["darkwood"], shade_shift=1)
    # Right fork prong cradling back axle (22, 18)
    draw_twig_segment(back_twig, 18, 24, 22, 19, 1.3, PAL["darkwood"], shade_shift=0)
    draw_twig_segment(back_twig, 22, 19, 24, 16, 0.9, PAL["darkwood"], shade_shift=1)
    back_twig = apply_material_outline(back_twig, PAL["darkwood"][0])
    # Tiny sprout leaf on back twig tip
    pset(back_twig, 14, 11, PAL["foliage"][0])
    pset(back_twig, 13, 11, PAL["foliage"][0])
    pset(back_twig, 14, 12, PAL["moss"][3])
    pset(back_twig, 13, 12, PAL["moss"][4])
    composite_over(img, back_twig)

    # 3. Broad 3/4 wooden wheel (back spokes + 3D cylindrical rim wall + front spokes + front rim)
    bx, by = 22.0, 18.5
    fx, fy = 25.0, 20.5
    r_out = 12.6
    r_in = 9.7

    # Back spokes
    back_wheel = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for k in range(8):
        ang = k * (math.pi / 4.0) + 0.2
        ex = bx + math.cos(ang) * (r_in + 0.5)
        ey = by + math.sin(ang) * (r_in + 0.5)
        draw_line_px(back_wheel, bx, by, ex, ey, PAL["wood"][2])
        draw_line_px(back_wheel, bx, by - 1, ex, ey - 1, PAL["wood"][3])
    back_wheel = apply_material_outline(back_wheel, PAL["wood"][0])
    composite_over(img, back_wheel)

    # Broad 3D rim swept from back center (bx, by) to front center (fx, fy)
    rim_3d = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sweep_steps = 10
    for s in range(sweep_steps):
        t = s / (sweep_steps - 1)
        cx = bx + (fx - bx) * t
        cy = by + (fy - by) * t
        for y in range(int(cy - r_out - 2), int(cy + r_out + 3)):
            for x in range(int(cx - r_out - 2), int(cx + r_out + 3)):
                d = math.hypot(x - cx, y - cy)
                if r_in <= d <= r_out:
                    ang = math.atan2(y - cy, x - cx)
                    # Top plane of upper arch and inner top floor of lower rim are lit from top-left
                    if s < sweep_steps - 2:
                        if y < cy - 3:
                            col = PAL["cedar"][5] if x < cx + 2 else PAL["cedar"][4]
                        elif y > cy + 4 and d < r_in + 1.8:
                            col = PAL["wood"][5] if x < cx + 2 else PAL["wood"][4]
                        elif x < cx:
                            col = PAL["wood"][3]
                        else:
                            col = PAL["wood"][1] if y > cy else PAL["wood"][2]
                    else:
                        # Front face of wooden wheel rim
                        light = -math.cos(ang) * 0.65 - math.sin(ang) * 0.75
                        grain = ((x + y * 2) % 5 == 0)
                        if light > 0.45:
                            col = PAL["cedar"][5] if not grain else PAL["wood"][6]
                        elif light > 0.0:
                            col = PAL["wood"][5] if not grain else PAL["wood"][4]
                        elif light > -0.45:
                            col = PAL["wood"][4] if not grain else PAL["wood"][3]
                        else:
                            col = PAL["wood"][2] if not grain else PAL["wood"][1]
                    pset(rim_3d, x, y, col)

    # Crossbar rungs connecting back rim and front rim
    for k in range(8):
        ang = k * (math.pi / 4.0)
        x_b = bx + math.cos(ang) * 11.2
        y_b = by + math.sin(ang) * 11.2
        x_f = fx + math.cos(ang) * 11.2
        y_f = fy + math.sin(ang) * 11.2
        draw_line_px(rim_3d, x_b, y_b, x_f, y_f, PAL["cedar"][5])

    rim_3d = apply_material_outline(rim_3d, PAL["wood"][0])

    # Crisp inner edge highlight on top-plane transition of front rim
    for y in range(int(fy - r_out), int(fy - 3)):
        for x in range(int(fx - r_out), int(fx + r_out)):
            d = math.hypot(x - fx, y - fy)
            if abs(d - (r_out - 1.0)) < 0.55 and pget(rim_3d, x, y) != PAL["wood"][0]:
                pset(rim_3d, x, y, PAL["cedar"][6] if x < fx else PAL["cedar"][5])

    # Front wheel spokes and 3D wooden axle hub
    front_spokes = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for k in range(8):
        ang = k * (math.pi / 4.0) + 0.2
        ex = fx + math.cos(ang) * (r_in + 0.3)
        ey = fy + math.sin(ang) * (r_in + 0.3)
        col_main = PAL["wood"][5] if (math.cos(ang) + math.sin(ang)) < 0 else PAL["wood"][3]
        draw_line_px(front_spokes, fx, fy, ex, ey, col_main)
    front_spokes = apply_material_outline(front_spokes, PAL["wood"][0])
    composite_over(img, front_spokes)
    composite_over(img, rim_3d)

    # Central 3D wooden axle cylinder spanning between back fork and front fork
    axle = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_twig_segment(axle, 21, 18, 26, 21, 2.2, PAL["cedar"], shade_shift=1)
    axle = apply_material_outline(axle, PAL["wood"][0])
    pset(axle, 25, 20, PAL["cedar"][6])
    pset(axle, 24, 19, PAL["cedar"][6])
    composite_over(img, axle)

    # 4. Hanger brackets + 4 cupped maple-seed seats around the rim
    # Seat 1: Top (12 o'clock)
    draw_line_px(img, 21, 7, 21, 8, PAL["wood"][0])
    draw_line_px(img, 26, 7, 26, 8, PAL["wood"][0])
    draw_maple_seed_seat(img, 23, 5, wing_dir=1)

    # Seat 2: Left (9 o'clock)
    draw_line_px(img, 11, 18, 12, 19, PAL["wood"][0])
    draw_maple_seed_seat(img, 8, 20, wing_dir=-1)

    # Seat 3: Right (3 o'clock)
    draw_line_px(img, 36, 19, 37, 19, PAL["wood"][0])
    draw_maple_seed_seat(img, 39, 21, wing_dir=1)

    # Seat 4: Lowest seat (6 o'clock, hovering just above the moss at y=41)
    draw_line_px(img, 21, 32, 21, 34, PAL["wood"][0])
    draw_line_px(img, 22, 32, 22, 34, PAL["wood"][4])
    draw_line_px(img, 25, 32, 25, 34, PAL["wood"][4])
    draw_line_px(img, 26, 32, 26, 34, PAL["wood"][0])
    draw_maple_seed_seat(img, 23, 36, wing_dir=-1)

    # 5. Front Y-forked twig support (planted front-right in moss, cradling front axle cleanly)
    front_twig = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_twig_segment(front_twig, 36, 43, 32, 34, 1.8, PAL["wood"], shade_shift=1)
    draw_twig_segment(front_twig, 32, 34, 28, 26, 1.7, PAL["wood"], shade_shift=1)
    # Left fork prong cradling under front axle (25, 21)
    draw_twig_segment(front_twig, 28, 26, 25, 23, 1.4, PAL["wood"], shade_shift=1)
    draw_twig_segment(front_twig, 25, 23, 23, 21, 1.1, PAL["wood"], shade_shift=2)
    # Right fork prong jutting upward
    draw_twig_segment(front_twig, 28, 26, 29, 20, 1.3, PAL["wood"], shade_shift=1)
    draw_twig_segment(front_twig, 29, 20, 30, 16, 1.0, PAL["wood"], shade_shift=2)
    front_twig = apply_material_outline(front_twig, PAL["darkwood"][0])
    # Small green leaf bud on front twig fork tip
    pset(front_twig, 31, 15, PAL["foliage"][0])
    pset(front_twig, 32, 15, PAL["foliage"][0])
    pset(front_twig, 31, 16, PAL["lawn"][4])
    pset(front_twig, 32, 16, PAL["foliage"][6])
    pset(front_twig, 31, 17, PAL["foliage"][0])
    composite_over(img, front_twig)

    # Moss blades overlapping front twig base so it sits planted in the moss
    pset(img, 35, 44, PAL["moss"][3])
    pset(img, 36, 44, PAL["moss"][4])
    pset(img, 37, 44, PAL["moss"][2])

    return img


def build_poppy_pod_marble_run():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Ground contact shadows under twig stand legs, chute base, and blue marble
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow_ellipses = [
        (5.0, 26.5, 2.4, 1.1, PAL["soil"][0]),
        (15.5, 24.5, 2.2, 1.0, PAL["soil"][0]),
        (8.5, 28.5, 2.6, 1.1, PAL["soil"][0]),
        (18.5, 26.2, 3.2, 1.2, PAL["moss"][0]),
        (25.5, 27.8, 3.8, 1.4, PAL["ink"][0]),
    ]
    for cx, cy, rx, ry, col in shadow_ellipses:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    pset(shadow, x, y, col)
    # Tiny moss/earth flecks connecting the stand contact shadow
    for px, py, c in (
        (6, 26, PAL["moss"][1]),
        (9, 28, PAL["soil"][1]),
        (18, 26, PAL["moss"][1]),
        (24, 28, PAL["blue"][0]),
        (26, 28, PAL["blue"][0]),
    ):
        pset(shadow, px, py, c)
    composite_over(img, shadow)

    # 2. Rustic twig stand (back legs & cross-braces first)
    stand_back = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_twig_segment(stand_back, 13, 14, 16, 24, 1.2, PAL["darkwood"], shade_shift=1)
    draw_twig_segment(stand_back, 5, 21, 15, 20, 1.1, PAL["darkwood"], shade_shift=1)
    # Prop twig supporting the curled leaf chute
    draw_twig_segment(stand_back, 14, 20, 18, 25, 1.1, PAL["darkwood"], shade_shift=1)
    stand_back = apply_material_outline(stand_back, PAL["darkwood"][0])
    composite_over(img, stand_back)

    stand_front = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # Left leg, front leg, and upper twig cradle ring holding the poppy pod
    draw_twig_segment(stand_front, 6, 14, 4, 26, 1.3, PAL["wood"], shade_shift=1)
    draw_twig_segment(stand_front, 10, 15, 8, 28, 1.35, PAL["wood"], shade_shift=2)
    draw_twig_segment(stand_front, 6, 14, 13, 14, 1.3, PAL["wood"], shade_shift=2)
    stand_front = apply_material_outline(stand_front, PAL["darkwood"][0])
    composite_over(img, stand_front)

    # 3. Split green poppy pod hopper (glaucous sage-green midori ramp, 3/4 top crown + ribbed body)
    pod = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pcx, pcy = 9.2, 9.6
    rx_p, ry_p = 5.8, 4.6
    # Basal collar torus resting on twig cradle
    for y in range(13, 16):
        for x in range(6, 13):
            if ((x - 9.2) / 3.2) ** 2 + ((y - 14.0) / 1.3) ** 2 <= 1.0:
                pset(pod, x, y, PAL["midori"][4] if x < 9 else PAL["midori"][2])

    # Bulbous ribbed poppy capsule
    for y in range(5, 15):
        for x in range(3, 16):
            nx = (x - pcx) / rx_p
            ny = (y - pcy) / ry_p
            if nx * nx + ny * ny <= 1.0:
                rib = int(round((x - 3) * 0.9)) % 2 == 0
                light = -nx * 0.65 - ny * 0.55
                idx = int(round(3.7 + light * 2.3 + (0.6 if rib else -0.4)))
                idx = max(1, min(6, idx))
                pset(pod, x, y, PAL["midori"][idx])

    # Narrow neck below crown
    for x in range(6, 13):
        pset(pod, x, 5, PAL["midori"][3] if x < 9 else PAL["midori"][1])

    # Flat scalloped 3/4 top crown (stigma disk)
    ccx, ccy = 9.2, 3.6
    crx, cry = 5.3, 1.95
    for y in range(1, 6):
        for x in range(3, 16):
            dx = (x - ccx) / crx
            dy = (y - ccy) / cry
            d2 = dx * dx + dy * dy
            ang = math.atan2(dy, dx)
            scallop = 1.0 + 0.08 * math.cos(ang * 8.0)
            if d2 <= scallop:
                ray = abs(math.sin(ang * 4.0)) < 0.28 and d2 > 0.12
                if ray:
                    col = PAL["midori"][3] if x > ccx else PAL["midori"][4]
                else:
                    col = PAL["midori"][7] if (x < ccx and y <= ccy) else (
                        PAL["midori"][6] if y <= ccy else PAL["midori"][5]
                    )
                pset(pod, x, y, col)

    pod = apply_material_outline(pod, PAL["midori"][0])

    # Carve the V-shaped split hopper opening on the front-right feeding into the chute
    for y in range(7, 14):
        half_split = max(1, int(round(2.4 - abs(y - 10.0) * 0.45)))
        cx_split = 12 if y < 11 else 12
        for x in range(cx_split - half_split, cx_split + half_split + 2):
            if pget(pod, x, y)[3] == 255:
                if x == cx_split - half_split:
                    # Cut wall thickness edge of split poppy pod
                    pset(pod, x, y, PAL["midori"][6] if y < 12 else PAL["midori"][5])
                elif x >= cx_split + half_split + 1:
                    pset(pod, x, y, PAL["midori"][0])
                else:
                    pset(pod, x, y, PAL["ink"][0] if x > cx_split else PAL["midori"][0])

    # Small peek of a blue marble inside the dark split hopper cavity
    pset(pod, 12, 9, PAL["blue"][4])
    pset(pod, 12, 10, PAL["blue"][2])
    pset(pod, 11, 10, PAL["blue"][3])

    composite_over(img, pod)

    # 4. Curled leaf chute (3/4 open half-pipe trough curving from split hopper down to ground)
    chute = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    samples = 45
    trough_pts = []
    for i in range(samples + 1):
        t = i / samples
        cx = 12.4 + 2.8 * t + 5.3 * (t ** 1.6)
        cy = 12.2 + 15.2 * t - 3.0 * (t ** 2)
        trough_pts.append((cx, cy, t))

    # Paint outer front leaf wall, upper back curled lip, and dark concave inner channel
    for cx, cy, t in trough_pts:
        # Back/upper curled rim
        pset(chute, cx + 1.4, cy - 1.5, PAL["foliage"][5])
        pset(chute, cx + 0.7, cy - 1.2, PAL["foliage"][6] if t < 0.75 else PAL["foliage"][5])
        # Front/lower curled leaf belly
        for s in (1.1, 1.9, 2.6):
            if s > 2.2 and (t < 0.15 or t > 0.88):
                continue
            px = cx - s * 0.75
            py = cy + s * 0.78
            vein = int(round(t * 12)) % 3 == 0 and s > 1.5
            if s < 1.5:
                col = PAL["foliage"][6] if t < 0.7 else PAL["foliage"][5]
            elif vein:
                col = PAL["foliage"][3]
            else:
                col = PAL["lawn"][5] if s < 2.1 else PAL["foliage"][4]
            pset(chute, px, py, col)

    # Second pass: carve open concave inner chute channel so marbles clearly roll down it
    for cx, cy, t in trough_pts:
        pset(chute, cx + 0.2, cy - 0.3, PAL["foliage"][1])
        pset(chute, cx - 0.3, cy + 0.2, PAL["green"][2] if 0.2 < t < 0.85 else PAL["foliage"][2])

    # Pointed curled leaf tip at the lower chute exit (x=20..21, y=25..26)
    pset(chute, 20, 25, PAL["foliage"][5])
    pset(chute, 21, 25, PAL["foliage"][6])
    pset(chute, 21, 26, PAL["foliage"][4])

    chute = apply_material_outline(chute, PAL["foliage"][0])
    # Re-open crisp top-left highlight along front curled lip and exit mouth
    for cx, cy, t in trough_pts:
        if 0.12 <= t <= 0.92:
            pset(chute, cx - 0.8, cy + 0.9, PAL["foliage"][6] if t < 0.65 else PAL["foliage"][5])
            pset(chute, cx + 0.1, cy - 0.2, PAL["foliage"][1])
    pset(chute, 21, 24, PAL["foliage"][2])
    pset(chute, 20, 24, PAL["green"][2])

    composite_over(img, chute)

    # 5. One large glossy blue marble on the ground beside the chute exit
    marble = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mcx, mcy, mr = 25.5, 23.5, 3.85
    for y in range(19, 29):
        for x in range(21, 31):
            dx = x - mcx
            dy = y - mcy
            d = math.hypot(dx, dy)
            if d <= mr:
                nx = dx / mr
                ny = dy / mr
                if d >= mr - 0.95:
                    col = PAL["blue"][1] if (nx + ny) < -0.2 else PAL["blue"][0]
                else:
                    light = -nx * 0.7 - ny * 0.7
                    # Bottom-right internal glass bounce caustic
                    if nx > 0.15 and ny > 0.15 and d < mr - 1.1:
                        col = PAL["glass"][4] if (nx + ny) > 0.65 else PAL["blue"][3]
                    elif light > 0.55:
                        col = PAL["blue"][5]
                    elif light > 0.15:
                        col = PAL["blue"][4]
                    elif light > -0.25:
                        col = PAL["blue"][3]
                    else:
                        col = PAL["blue"][2] if light > -0.6 else PAL["blue"][1]
                pset(marble, x, y, col)

    # Crisp specular highlight on top-left of blue marble
    pset(marble, 24, 21, PAL["coolwhite"][5])
    pset(marble, 25, 21, PAL["blue"][5])
    pset(marble, 24, 22, PAL["blue"][5])
    pset(marble, 26, 23, PAL["glass"][5])
    composite_over(img, marble)

    return img


def build_walnut_fairy_canoe():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Lush 3/4 moss cushion underneath the walnut half
    moss_blobs = [
        (15.5, 26.5, 13.8, 3.6),
        (7.5, 25.8, 6.2, 3.3),
        (23.5, 26.0, 6.4, 3.3),
        (15.5, 27.5, 10.5, 2.8),
    ]
    draw_moss_bed(img, moss_blobs, y_min_clamp=22)

    # Deep contact shadow on moss directly beneath walnut keel
    for y in range(25, 29):
        for x in range(6, 26):
            if ((x - 15.5) / 10.2) ** 2 + ((y - 26.6) / 1.9) ** 2 <= 1.0:
                if pget(img, x, y)[3] == 255:
                    pset(img, x, y, PAL["foliage"][0] if y <= 27 else PAL["moss"][0])

    # 2. Ridged walnut half canoe (hull exterior + 3/4 open top rim & hollow cavity)
    hull = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # Outer walnut hull silhouette (rounded left stern x=2, pointed right walnut apex x=29)
    for y in range(15, 28):
        for x in range(2, 30):
            # Normalized horizontal coordinate u in [-1, 1] with right pointed taper
            u = (x - 15.2) / 13.5
            if abs(u) > 1.03:
                continue
            taper = (1.0 - max(0.0, u) * 0.35)
            top_y = 18.2 - 3.0 * math.sqrt(max(0.0, 1.0 - u * u)) * taper
            bot_y = 19.2 + 7.6 * (max(0.0, 1.0 - u * u) ** 0.62) * (1.0 - max(0.0, u) * 0.22)
            if top_y <= y <= bot_y:
                # Ridged brain-like walnut shell texture on front lower face
                vy = (y - 19.5) / max(1.0, bot_y - 19.5)
                ridge_wave = math.sin(x * 1.45 + math.sin(y * 1.3) * 1.2)
                pit = ((x * 5 + y * 3) % 7 == 0) and y >= 21
                light = -u * 0.45 - vy * 0.65
                if y <= 20.4:
                    # Raised upper walnut suture flange
                    col = PAL["cha"][6] if u < 0.2 else PAL["cha"][5]
                elif pit:
                    col = PAL["cha"][1]
                else:
                    idx = int(round(4.1 + light * 1.9 + ridge_wave * 1.15))
                    idx = max(1, min(6, idx))
                    col = PAL["cha"][idx]
                pset(hull, x, y, col)

    hull = apply_material_outline(hull, PAL["cha"][0])

    # 3/4 open top plane of the walnut shell: flat pale-tan split rim + deep hollow bowl cavity
    for y in range(15, 22):
        for x in range(3, 29):
            u = (x - 15.2) / 12.6
            if abs(u) > 1.02:
                continue
            pinch = 1.0 - max(0.0, u - 0.35) * 0.55
            ry_rim = 2.9 * max(0.25, pinch)
            dy = (y - 18.2) / ry_rim
            d2 = u * u + dy * dy
            if d2 <= 1.05:
                if d2 >= 0.56:
                    # Flat woody split walnut rim flange
                    if y <= 18:
                        col = PAL["cedar"][6] if x < 16 else PAL["cedar"][5]
                    else:
                        col = PAL["cedar"][5] if x < 18 else PAL["cedar"][4]
                    pset(hull, x, y, col)
                else:
                    # Deep hollow interior of walnut canoe
                    col = PAL["wood"][0] if y >= 19 else (PAL["wood"][1] if x < 16 else PAL["wood"][2])
                    pset(hull, x, y, col)

    # Re-enforce crisp top back outer outline of walnut half
    for x in range(3, 29):
        for y in range(14, 21):
            if pget(hull, x, y)[3] == 255 and pget(hull, x, y - 1)[3] == 0:
                pset(hull, x, y, PAL["cha"][0])
                break

    # 3. Pale cross-seat inside the walnut cavity (spanning front-to-back at x=16..20, y=16..20)
    for y in range(16, 21):
        shift = 0 if y <= 18 else -1
        x_left = 17 + shift
        x_right = 20 + shift
        for x in range(x_left, x_right + 1):
            if x == x_right:
                pset(hull, x, y, PAL["cream"][2])
            elif y == 16:
                pset(hull, x, y, PAL["cream"][3])
            elif x == x_left:
                pset(hull, x, y, PAL["cream"][6] if y <= 18 else PAL["cream"][5])
            else:
                pset(hull, x, y, PAL["cream"][5] if y <= 18 else PAL["cream"][4])
        # Subtle shadow cast inside hull cavity just right of cross-seat
        if pget(hull, x_right + 1, y) in (PAL["wood"][1], PAL["wood"][2]):
            pset(hull, x_right + 1, y, PAL["wood"][0])

    composite_over(img, hull)

    # 4. Single upright twig mast rising from inside the left-forward hull cavity
    mast = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(2, 20):
        pset(mast, 9, y, PAL["darkwood"][0])
        pset(mast, 10, y, PAL["wood"][5] if y < 17 else PAL["wood"][4])
        pset(mast, 11, y, PAL["darkwood"][3] if y < 17 else PAL["darkwood"][2])
        pset(mast, 12, y, PAL["darkwood"][0])
    # Organic twig top tip and tiny side knot
    pset(mast, 10, 1, PAL["darkwood"][0])
    pset(mast, 11, 1, PAL["darkwood"][0])
    pset(mast, 9, 2, PAL["wood"][5])
    pset(mast, 8, 2, PAL["darkwood"][0])
    pset(mast, 9, 9, PAL["wood"][4])
    pset(mast, 8, 9, PAL["darkwood"][0])
    composite_over(img, mast)

    # Restore front walnut rim flange in front of mast base and cross-seat front edge
    for x in range(8, 21):
        pset(img, x, 20, PAL["cedar"][6] if x < 15 else PAL["cedar"][5])
        pset(img, x, 21, PAL["cha"][5] if x % 2 == 0 else PAL["cha"][6])

    # 5. Broad triangular violet petal sail billowing right of the mast in 3/4 view
    sail = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # Triangular petal vertices: head (11, 3), tack (11, 15), broad outer clew (28, 10)
    for y in range(2, 17):
        for x in range(11, 30):
            t_x = (x - 11.0) / 17.0
            if t_x < -0.04 or t_x > 1.02:
                continue
            # Wind-filled arched upper & gently scalloped lower petal edges converging to triangle point
            arch_top = 3.0 + 7.0 * t_x - 1.9 * math.sin(max(0.0, min(1.0, t_x)) * math.pi)
            arch_bot = 15.2 - 5.2 * (max(0.0, t_x) ** 1.25) + 0.9 * math.sin(max(0.0, min(1.0, t_x)) * math.pi)
            luff_x = 11.0 - 0.6 * math.sin(max(0.0, min(1.0, (y - 3.0) / 12.0)) * math.pi)
            if x >= luff_x and arch_top <= y <= arch_bot:
                # Subtle botanical petal lobe notch near outer margin
                mid_y = 0.5 * (arch_top + arch_bot)
                if t_x > 0.94 and abs(y - mid_y) < 0.7:
                    continue

                # Radiating petal veins from mast center (11, 9)
                dx_v = x - 11.0
                dy_v = y - 9.0
                ang_v = math.atan2(dy_v, max(0.5, dx_v))
                dist_v = math.hypot(dx_v, dy_v)
                is_vein = (
                    dist_v > 2.2
                    and dist_v < 13.5
                    and (
                        abs(ang_v - (-0.34)) < 0.065
                        or abs(ang_v - 0.02) < 0.06
                        or abs(ang_v - 0.36) < 0.065
                    )
                )

                # 3/4 billowing dome lighting from top-left
                dome_nx = (t_x - 0.32) * 1.3
                dome_ny = ((y - arch_top) / max(1.0, arch_bot - arch_top) - 0.34) * 1.4
                light = -dome_nx * 0.55 - dome_ny * 0.75 + 0.25 * (1.0 - dome_nx * dome_nx)

                if is_vein:
                    col = PAL["rooftile"][1] if dist_v < 8.0 else PAL["ink"][2]
                elif light > 0.42:
                    col = PAL["white"][2] if (14 <= x <= 18 and 5 <= y <= 7) else PAL["navy"][5]
                elif light > 0.14:
                    col = PAL["navy"][4]
                elif light > -0.15:
                    col = PAL["navy"][3] if (x + y) % 2 == 0 else PAL["concrete"][1]
                elif light > -0.42:
                    col = PAL["navy"][2]
                else:
                    col = PAL["ink"][1]
                pset(sail, x, y, col)

    sail = apply_material_outline(sail, PAL["ink"][0])
    # Soft silky petal specular accent on upper-left billowing curve
    pset(sail, 15, 5, PAL["white"][3])
    pset(sail, 16, 5, PAL["white"][2])
    pset(sail, 17, 6, PAL["white"][2])
    composite_over(img, sail)

    # Pale straw lashings tying the petal sail corners cleanly around the upright twig mast
    for ly in (3, 4, 14, 15):
        pset(img, 10, ly, PAL["straw"][5])
        pset(img, 11, ly, PAL["straw"][4])

    # Tiny front moss blades overlapping bottom hull edge so canoe nestles in the moss
    for mx, my, mc in (
        (8, 26, PAL["moss"][4]),
        (9, 27, PAL["moss"][3]),
        (15, 27, PAL["moss"][3]),
        (21, 26, PAL["moss"][3]),
        (22, 27, PAL["moss"][2]),
    ):
        pset(img, mx, my, mc)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(2026)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sycamore-seed-ferris-wheel", (48, 48), build_ferris_wheel()),
        ("fa-poppy-pod-marble-run", (32, 32), build_poppy_pod_marble_run()),
        ("fa-walnut-fairy-canoe", (32, 32), build_walnut_fairy_canoe()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()