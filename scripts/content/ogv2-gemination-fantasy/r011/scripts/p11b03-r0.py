import math
import os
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


RAMP = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {rgb for shades in RAMP.values() for rgb in shades}


def c_rgba(ramp_name, idx):
    r, g, b = RAMP[ramp_name][idx]
    return (r, g, b, 255)


def put(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def bresenham(x0, y0, x1, y1):
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    return pts


def polyline_pts(waypoints):
    pts = []
    for i in range(len(waypoints) - 1):
        seg = bresenham(
            waypoints[i][0], waypoints[i][1], waypoints[i + 1][0], waypoints[i + 1][1]
        )
        if i > 0 and seg:
            seg = seg[1:]
        pts.extend(seg)
    return pts


def apply_cardinal_outline(img, target_coords, outline_rgba, predicate=None):
    w, h = img.size
    to_paint = []
    for x, y in target_coords:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                if predicate is None:
                    if img.getpixel((nx, ny))[3] == 0:
                        to_paint.append((nx, ny))
                else:
                    if predicate(nx, ny, img.getpixel((nx, ny))):
                        to_paint.append((nx, ny))
    for nx, ny in to_paint:
        img.putpixel((nx, ny), outline_rgba)


def composite_over(dst, src):
    for y in range(dst.height):
        for x in range(dst.width):
            px = src.getpixel((x, y))
            if px[3] == 255:
                dst.putpixel((x, y), px)


def draw_fa_antler_shed():
    """
    32x16 px: Single broad branched moose antler lying on its side in grass.
    Asymmetric scooped diagonal palm with radiating blunt ivory tines, brow fork,
    and knobbly brown base burr facing forward-left.
    """
    w, h = 32, 16
    grass_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    g_draw = ImageDraw.Draw(grass_img)

    # Organic grass bed & contact shadow patches underneath resting points
    g_draw.polygon([(2, 13), (11, 12), (24, 11), (29, 12), (27, 14), (14, 14), (4, 14)], fill=c_rgba("foliage", 2))
    g_draw.polygon([(3, 13), (22, 12), (26, 12), (24, 13), (5, 14)], fill=c_rgba("foliage", 1))

    # Individual grass tufts around base and under lifted right palm
    grass_blades = [
        # Left tuft behind burr
        (1, 11, "foliage", 3), (2, 11, "lawn", 3), (2, 12, "foliage", 2), (1, 12, "foliage", 1),
        (3, 10, "lawn", 4), (3, 11, "foliage", 3),
        # Mid-left grass wisps
        (9, 13, "lawn", 3), (10, 14, "foliage", 2), (12, 14, "lawn", 2),
        # Right grass tuft under lifted curved paddle
        (24, 11, "lawn", 3), (25, 11, "foliage", 4), (27, 11, "lawn", 4), (28, 10, "foliage", 5),
        (28, 11, "lawn", 3), (29, 11, "foliage", 3), (26, 12, "lawn", 2), (27, 12, "foliage", 2),
        (22, 13, "lawn", 3), (23, 13, "foliage", 3), (25, 13, "foliage", 2),
    ]
    for gx, gy, r_name, idx in grass_blades:
        put(grass_img, gx, gy, c_rgba(r_name, idx))

    # Deep opaque contact shadow right beneath burr, beam, and palm belly
    for sx in range(4, 25):
        sy = 13 if sx < 18 else 12
        put(grass_img, sx, sy, c_rgba("foliage", 0))
    for sx in range(5, 19):
        if sx % 3 != 0:
            put(grass_img, sx, 14, c_rgba("foliage", 1))

    grass_opaque = {
        (x, y) for y in range(h) for x in range(w) if grass_img.getpixel((x, y))[3] == 255
    }
    apply_cardinal_outline(grass_img, grass_opaque, c_rgba("foliage", 0))
    # Restore a couple crisp blade tips on upper-left/right grass tufts
    put(grass_img, 1, 10, c_rgba("foliage", 3))
    put(grass_img, 28, 10, c_rgba("foliage", 4))
    put(grass_img, 30, 11, c_rgba("foliage", 2))

    # Build antler layer separately for exact material-specific outlines
    antler_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ivory_coords = set()

    # Main beam + broad diagonal scooped palm interior
    palm_spans = {
        7: (10, 11),
        8: (10, 11),
        9: (9, 11),
        10: (9, 11),
        11: (8, 11),
        12: (8, 11),
        13: (8, 11),
        14: (7, 11),
        15: (7, 11),
        16: (7, 11),
        17: (7, 11),
        18: (7, 10),
        19: (6, 10),
        20: (6, 10),
        21: (6, 10),
        22: (6, 9),
        23: (6, 9),
        24: (6, 9),
        25: (8, 9),
    }
    for x, (y0, y1) in palm_spans.items():
        for y in range(y0, y1 + 1):
            ivory_coords.add((x, y))

    # Asymmetric radiating tines: Brow fork + 5 palm tines at varied angles/heights
    brow_tine = [(7, 9), (6, 8), (5, 8), (4, 7), (3, 6), (2, 6)]
    tine_a = [(11, 7), (10, 6), (10, 5), (9, 4), (9, 3)]
    tine_b = [(15, 6), (15, 5), (14, 4), (15, 4), (14, 3), (14, 2)]
    tine_c = [(19, 5), (20, 5), (20, 4), (20, 3), (21, 3), (21, 2)]
    tine_d = [(24, 5), (25, 5), (26, 4), (27, 4), (28, 3), (29, 3)]
    tine_e = [(25, 8), (26, 8), (26, 9), (27, 8), (28, 8), (29, 8)]

    for t_pts in (brow_tine, tine_a, tine_b, tine_c, tine_d, tine_e):
        ivory_coords.update(t_pts)

    # Base fill of ivory palm & tines
    for x, y in ivory_coords:
        put(antler_img, x, y, c_rgba("cream", 4))

    # 3/4 Top-down volume on broad palm:
    # 1) Concave scooped palm hollow in center of top surface
    for x, y in [(13, 9), (14, 9), (15, 9), (16, 9), (17, 9), (14, 8), (15, 8), (18, 8), (19, 8), (18, 7), (19, 7), (20, 7), (21, 7), (22, 7)]:
        put(antler_img, x, y, c_rgba("cream", 3))
    for x, y in [(16, 8), (17, 8), (19, 7)]:
        put(antler_img, x, y, c_rgba("kinari", 3))
    put(antler_img, 16, 8, c_rgba("cream", 2))

    # 2) Shaded 3/4 front/lower bone thickness wall along front curve
    front_wall_mid = [(8, 11), (9, 11), (10, 11), (11, 11), (12, 11), (13, 11), (18, 10), (22, 9), (23, 9), (24, 9), (26, 9)]
    front_wall_dark = [(14, 11), (15, 11), (16, 11), (17, 11), (19, 10), (20, 10), (21, 10), (25, 9)]
    for x, y in front_wall_mid:
        put(antler_img, x, y, c_rgba("cream", 2))
    for x, y in front_wall_dark:
        put(antler_img, x, y, c_rgba("cream", 1))

    # 3) Lit top-front ridge above the front bone rim
    lit_lip = [(10, 10), (11, 10), (12, 10), (13, 10), (14, 10), (15, 10), (16, 10), (18, 9), (19, 9), (20, 9), (21, 9), (22, 8), (23, 8), (24, 8)]
    for x, y in lit_lip:
        put(antler_img, x, y, c_rgba("cream", 5))
    for x, y in [(11, 10), (12, 10), (13, 10), (20, 9)]:
        put(antler_img, x, y, c_rgba("cream", 6))

    # 4) Tine cylindrical shading & blunt ivory tip highlights (top-left light)
    tine_highlights = [
        (2, 6, "cream", 6), (3, 6, "cream", 6), (4, 7, "cream", 5), (6, 8, "cream", 3),
        (9, 3, "cream", 6), (9, 4, "cream", 5), (10, 5, "cream", 5), (11, 7, "cream", 3),
        (14, 2, "cream", 6), (14, 3, "cream", 6), (14, 4, "cream", 5), (15, 4, "cream", 3), (15, 5, "cream", 5),
        (21, 2, "cream", 6), (20, 3, "cream", 5), (20, 4, "cream", 5), (21, 3, "cream", 3), (20, 5, "cream", 3), (19, 5, "cream", 5),
        (29, 3, "cream", 6), (28, 3, "cream", 5), (26, 4, "cream", 5), (24, 5, "cream", 5), (27, 4, "cream", 3), (25, 5, "cream", 3),
        (29, 8, "cream", 5), (28, 8, "cream", 5), (27, 8, "cream", 4),
    ]
    for x, y, r_name, idx in tine_highlights:
        put(antler_img, x, y, c_rgba(r_name, idx))

    # 5) Natural brown weathering stain where beam meets burr
    beam_stain = [
        (7, 9, "cha", 6), (7, 10, "cha", 5), (7, 11, "cha", 4),
        (8, 10, "cha", 6), (8, 11, "cha", 5), (9, 10, "cha", 7),
    ]
    for x, y, r_name, idx in beam_stain:
        put(antler_img, x, y, c_rgba(r_name, idx))

    # Outline ivory antler in darkest cream shade
    apply_cardinal_outline(antler_img, ivory_coords, c_rgba("cream", 0))
    # Darker stained underside outline near base beam
    for x, y in [(7, 12), (8, 12), (9, 12)]:
        put(antler_img, x, y, c_rgba("cha", 1))

    # Knobbly brown root / base burr facing forward-left
    burr_pixels = [
        (4, 10, "cedar", 4), (5, 10, "wood", 5), (6, 10, "wood", 4),
        (4, 11, "cedar", 3), (5, 11, "cedar", 5), (6, 11, "wood", 3),
        (4, 12, "wood", 3), (5, 12, "wood", 2), (6, 12, "wood", 1),
        (6, 13, "wood", 2),
    ]
    burr_coords = set()
    for x, y, r_name, idx in burr_pixels:
        put(antler_img, x, y, c_rgba(r_name, idx))
        burr_coords.add((x, y))

    # Outline knobbly burr with wood[0] without overwriting ivory interior
    apply_cardinal_outline(
        antler_img,
        burr_coords,
        c_rgba("wood", 0),
        predicate=lambda nx, ny, px: (nx, ny) not in burr_coords and (nx, ny) not in ivory_coords,
    )

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    composite_over(out, grass_img)
    composite_over(out, antler_img)

    # Small foreground grass blades overlapping bottom edge by 1-2px so antler sits nestled in grass
    fg_blades = [
        (11, 13, "foliage", 3), (12, 12, "lawn", 4),
        (17, 13, "foliage", 2), (17, 12, "foliage", 4), (16, 11, "lawn", 5),
        (23, 12, "foliage", 3), (24, 11, "lawn", 4),
    ]
    for gx, gy, r_name, idx in fg_blades:
        put(out, gx, gy, c_rgba(r_name, idx))

    return out


def draw_thick_segment(coords_map, x0, y0, r0, x1, y1, r1):
    min_x = max(1, int(math.floor(min(x0, x1) - max(r0, r1) - 1)))
    max_x = min(46, int(math.ceil(max(x0, x1) + max(r0, r1) + 1)))
    min_y = max(1, int(math.floor(min(y0, y1) - max(r0, r1) - 1)))
    max_y = min(30, int(math.ceil(max(y0, y1) + max(r0, r1) + 1)))
    vx, vy = x1 - x0, y1 - y0
    seg_len2 = vx * vx + vy * vy
    seg_len = math.sqrt(seg_len2) if seg_len2 > 0 else 1.0
    # Perpendicular unit vector pointing down-right (shaded side)
    nx, ny = -vy / seg_len, vx / seg_len
    if ny < 0:
        nx, ny = -nx, -ny

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            px, py = x - x0, y - y0
            t = (px * vx + py * vy) / seg_len2 if seg_len2 > 0 else 0.0
            t_clamped = max(0.0, min(1.0, t))
            cx = x0 + t_clamped * vx
            cy = y0 + t_clamped * vy
            rad = r0 + t_clamped * (r1 - r0)
            dist = math.hypot(x - cx, y - cy)
            if dist <= rad:
                v_off = ((x - cx) * nx + (y - cy) * ny) / max(0.5, rad)
                coords_map[(x, y)] = (t_clamped, v_off, rad)


def draw_fa_windthrown_rootball():
    """
    48x32 px: Windthrown uprooted tree rootball in 3/4 top-down view.
    - Upright round ragged disc of tangled roots & dark dirt clods facing viewer (NO green cap).
    - Fallen bark-furrowed trunk with snapped branches & splintered forked end extending back-right.
    - Deep dark torn-earth crater/hole in the ground directly in front of the rootball.
    """
    w, h = 48, 32
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Ground contact shadow under the fallen trunk (back-right)
    shadow_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow_img)
    s_draw.polygon(
        [(23, 17), (41, 10), (45, 10), (44, 12), (40, 14), (27, 19)],
        fill=c_rgba("soil", 0),
    )
    s_draw.polygon(
        [(24, 16), (41, 9), (43, 10), (26, 17)],
        fill=c_rgba("darkwood", 0),
    )
    composite_over(canvas, shadow_img)

    # 2. Fallen tree trunk extending diagonally back-right behind the upright rootball
    trunk_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    trunk_map = {}
    # Main cylindrical log
    draw_thick_segment(trunk_map, 22.0, 14.2, 3.3, 40.0, 7.2, 2.3)
    # Forked / shattered limbs at back-right end so silhouette unmistakably reads as a fallen tree
    upper_fork = {}
    draw_thick_segment(upper_fork, 39.0, 6.5, 1.5, 44.5, 3.5, 0.7)
    lower_fork = {}
    draw_thick_segment(lower_fork, 39.5, 8.0, 1.6, 45.0, 8.2, 0.7)
    # Snapped dead side branch stubs along trunk
    branch_up = {}
    draw_thick_segment(branch_up, 32.0, 8.8, 1.2, 29.5, 3.5, 0.6)
    branch_dn = {}
    draw_thick_segment(branch_dn, 35.0, 10.2, 1.1, 39.5, 13.0, 0.6)

    all_trunk_coords = set()
    for (x, y), (t, v, _rad) in trunk_map.items():
        all_trunk_coords.add((x, y))
        furrow = ((x * 3 + y * 5) % 7 == 0)
        if v < -0.42:
            col = c_rgba("wood", 6) if ((x + y) % 4 == 0) else c_rgba("wood", 5)
        elif v < 0.08:
            col = c_rgba("wood", 2) if furrow else c_rgba("wood", 4)
        elif v < 0.55:
            col = c_rgba("wood", 2) if furrow else c_rgba("wood", 3)
        else:
            col = c_rgba("wood", 1)
        if x >= 39 and abs(v) < 0.5:
            col = c_rgba("cedar", 5)
        put(trunk_img, x, y, col)

    for sub_map, is_splinter in ((upper_fork, True), (lower_fork, True), (branch_up, False), (branch_dn, False)):
        for (x, y), (t, v, _rad) in sub_map.items():
            all_trunk_coords.add((x, y))
            if is_splinter and t > 0.45:
                col = c_rgba("cedar", 6) if v < 0 else c_rgba("cedar", 4)
            else:
                col = c_rgba("wood", 5) if v < -0.2 else (c_rgba("wood", 3) if v < 0.35 else c_rgba("wood", 1))
            put(trunk_img, x, y, col)

    # Extra jagged splinter points at broken far end & branch tips
    splinters = [
        (45, 3, "cedar", 6), (45, 4, "cedar", 4),
        (45, 8, "cedar", 6), (46, 8, "cedar", 5), (44, 9, "cedar", 4),
        (29, 3, "cedar", 5), (40, 13, "cedar", 4),
    ]
    for sx, sy, r_name, idx in splinters:
        put(trunk_img, sx, sy, c_rgba(r_name, idx))
        all_trunk_coords.add((sx, sy))

    apply_cardinal_outline(trunk_img, all_trunk_coords, c_rgba("wood", 0))
    composite_over(canvas, trunk_img)

    # 3. Dark hole / torn crater in the ground directly in front of the upright rootball
    pit_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pit_coords = set()
    for y in range(20, 31):
        for x in range(3, 30):
            ang = math.atan2(y - 25.2, x - 16.0)
            wobble = 0.55 * math.sin(4 * ang + 0.7) + 0.35 * math.cos(7 * ang)
            d_outer = math.hypot((x - 16.0) / (11.8 + wobble), (y - 25.3) / (4.5 + 0.3 * wobble))
            d_inner = math.hypot((x - 15.8) / (9.6 + 0.7 * wobble), (y - 24.5) / (3.2 + 0.2 * wobble))

            if d_inner <= 1.0:
                pit_coords.add((x, y))
                # Reversed crater lighting: deep dark void under rootball overhang,
                # steep raw-earth inner wall catching top-left light on front-right slope
                if y <= 24 or (x < 12 and y <= 25):
                    col = c_rgba("darkwood", 0) if y <= 23 else c_rgba("ink", 0)
                elif y == 25:
                    col = c_rgba("soil", 0) if x < 15 else c_rgba("soil", 1)
                elif y == 26:
                    col = c_rgba("soil", 1) if x < 13 else c_rgba("soil", 2)
                else:
                    col = c_rgba("soil", 3)
                put(pit_img, x, y, col)
            elif d_outer <= 1.0 and y >= 22:
                pit_coords.add((x, y))
                # Crumbly torn earth rim around the front and sides of the pit
                if y <= 27 and x >= 13:
                    col = c_rgba("soil", 4) if (x + y) % 2 == 0 else c_rgba("earth", 4)
                elif y == 28 and 10 <= x <= 25:
                    col = c_rgba("soil", 4) if x >= 15 else c_rgba("soil", 3)
                elif x <= 8 and y <= 26:
                    col = c_rgba("soil", 3)
                else:
                    col = c_rgba("soil", 2) if y < 29 else c_rgba("soil", 1)
                put(pit_img, x, y, col)

    # Small broken rootlet stubs visible inside front dirt wall of pit
    put(pit_img, 12, 26, c_rgba("cedar", 3))
    put(pit_img, 20, 26, c_rgba("cedar", 4))
    put(pit_img, 18, 27, c_rgba("soil", 5))
    put(pit_img, 21, 27, c_rgba("soil", 5))

    # Scattered loose dirt clods tumbled outside crater rim
    loose_clods = [
        (3, 27, "soil", 3), (4, 27, "soil", 2),
        (28, 24, "soil", 3), (29, 24, "soil", 2), (29, 25, "soil", 1),
    ]
    for lx, ly, r_name, idx in loose_clods:
        put(pit_img, lx, ly, c_rgba(r_name, idx))
        pit_coords.add((lx, ly))

    apply_cardinal_outline(pit_img, pit_coords, c_rgba("soil", 0))
    composite_over(canvas, pit_img)

    # 4. Upright round ragged disc of dirt clods (NO green cap on top)
    disc_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    disc_coords = set()
    front_face_coords = set()

    # Clod centers for dark chunky clod pockets on the vertical front face
    clod_seeds = [
        (11, 7), (15, 6), (20, 7), (9, 11), (14, 11), (21, 11),
        (10, 15), (15, 16), (21, 16), (12, 19), (18, 20), (23, 13),
    ]

    for y in range(2, 24):
        for x in range(5, 29):
            ang_f = math.atan2(y - 12.8, x - 15.8)
            lumpy_f = 0.75 * math.sin(5 * ang_f + 0.4) + 0.55 * math.cos(8 * ang_f - 1.1)
            df = math.hypot((x - 15.8) / (9.4 + lumpy_f), (y - 12.8) / (9.2 + lumpy_f))

            ang_b = math.atan2(y - 11.3, x - 17.8)
            lumpy_b = 0.7 * math.sin(5 * ang_b + 0.9) + 0.5 * math.cos(7 * ang_b)
            db = math.hypot((x - 17.8) / (9.3 + lumpy_b), (y - 11.3) / (9.0 + lumpy_b))

            in_front = df <= 1.0
            in_back = db <= 1.0
            if not (in_front or in_back):
                continue

            disc_coords.add((x, y))
            if in_front:
                front_face_coords.add((x, y))
                # Dark soil clods caught between forward-facing roots
                nearest_d = 99.0
                nearest_seed = clod_seeds[0]
                for sx, sy in clod_seeds:
                    cd = math.hypot(x - sx, y - sy)
                    if cd < nearest_d:
                        nearest_d = cd
                        nearest_seed = (sx, sy)

                if y >= 20:
                    col = c_rgba("darkwood", 1) if (x + y) % 2 == 0 else c_rgba("soil", 0)
                elif nearest_d > 2.45:
                    # Deep crevice between dirt clods
                    col = c_rgba("darkwood", 1) if (x + y) % 2 == 0 else c_rgba("soil", 0)
                elif x <= nearest_seed[0] and y <= nearest_seed[1] and y < 17:
                    col = c_rgba("soil", 2) if nearest_d > 1.2 else c_rgba("soil", 3)
                else:
                    col = c_rgba("soil", 1) if (x * 2 + y) % 3 != 0 else c_rgba("soil", 2)
                put(disc_img, x, y, col)
            else:
                # 3/4 Top & right-back slab thickness of the upright dirt disc (bare earth only, NO green)
                if y <= 8:
                    col = c_rgba("soil", 4) if (x + y) % 2 == 0 else c_rgba("earth", 3)
                elif y <= 14:
                    col = c_rgba("soil", 3) if y < 11 else c_rgba("soil", 2)
                else:
                    col = c_rgba("soil", 1)
                put(disc_img, x, y, col)

    # Embedded small grey-brown stones wedged inside dirt clods
    stones = [
        [(10, 9, "stone", 4), (11, 9, "stone", 3), (10, 10, "stone", 2), (11, 10, "stone", 0)],
        [(21, 15, "stone", 4), (22, 15, "stone", 2), (21, 16, "stone", 1), (22, 16, "stone", 0)],
        [(13, 18, "stone", 3), (14, 18, "stone", 1)],
    ]
    for st in stones:
        for sx, sy, r_name, idx in st:
            put(disc_img, sx, sy, c_rgba(r_name, idx))
            disc_coords.add((sx, sy))

    apply_cardinal_outline(disc_img, disc_coords, c_rgba("soil", 0))
    composite_over(canvas, disc_img)

    # 5. Tangled forward-facing woody root fan radiating across disc & breaking silhouette
    roots_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    root_paths = [
        # Radiating primary roots breaking outer silhouette with well-spaced spiky tips
        [(15, 12), (14, 9), (12, 6), (12, 3), (11, 2)],
        [(16, 11), (16, 8), (17, 5), (17, 2)],
        [(18, 11), (19, 8), (21, 5), (22, 3), (23, 2)],
        [(19, 12), (22, 10), (25, 7), (27, 5), (28, 4)],
        [(19, 13), (23, 12), (26, 11), (29, 11)],
        [(18, 14), (22, 15), (25, 16), (28, 17)],
        [(14, 11), (11, 9), (8, 6), (6, 4)],
        [(14, 12), (10, 11), (7, 10), (4, 9), (3, 9)],
        [(14, 14), (10, 14), (6, 15), (3, 15)],
        [(15, 15), (11, 17), (7, 19), (5, 20)],
        # Dangling roots hanging down over the dark hole in front
        [(14, 15), (12, 18), (10, 21), (9, 24)],
        [(16, 15), (15, 19), (14, 22), (14, 24)],
        [(17, 15), (18, 19), (19, 22), (19, 24)],
        [(19, 15), (21, 18), (22, 21), (23, 23)],
        # Tangled cross-roots weaving around dark dirt clods on the front face
        [(9, 12), (12, 14), (16, 16), (20, 15), (24, 13)],
        [(11, 7), (15, 9), (19, 9), (23, 8)],
        [(9, 16), (13, 19), (17, 18), (21, 19)],
        [(12, 10), (12, 14), (11, 18)],
        [(20, 9), (20, 13), (22, 17)],
    ]

    # Central gnarled root-crown hub on front of disc
    hub_lit = [(15, 12), (16, 12), (17, 12), (15, 13), (16, 13)]
    hub_dark = [(17, 13), (18, 13), (16, 14), (17, 14), (18, 14)]

    root_lit_coords = set(hub_lit)
    root_mid_coords = set()
    root_dark_coords = set(hub_dark)

    for idx_p, path in enumerate(root_paths):
        pts = polyline_pts(path)
        n_pts = len(pts)
        is_primary = idx_p < 14
        for i, (rx, ry) in enumerate(pts):
            frac = i / max(1, n_pts - 1)
            dist_hub = math.hypot(rx - 16.2, ry - 13.0)
            if dist_hub < 4.5 or (is_primary and frac < 0.38):
                root_lit_coords.add((rx, ry))
                # Thicken primary root bases by 1px on shaded lower-right side
                if ry + 1 < 23:
                    root_dark_coords.add((rx, ry + 1))
            elif frac < 0.78:
                root_mid_coords.add((rx, ry))
            else:
                root_dark_coords.add((rx, ry))

    all_root_coords = root_lit_coords | root_mid_coords | root_dark_coords

    # Cast 1px crevice shadow from roots onto underlying dirt clods for high-contrast 3D tangle
    for rx, ry in all_root_coords:
        for sx, sy in ((rx, ry + 1), (rx + 1, ry + 1)):
            if (sx, sy) in disc_coords and (sx, sy) not in all_root_coords:
                put(canvas, sx, sy, c_rgba("darkwood", 1))

    for rx, ry in root_dark_coords:
        col = c_rgba("wood", 2) if ry > 18 else c_rgba("wood", 3)
        put(roots_img, rx, ry, col)
    for rx, ry in root_mid_coords:
        col = c_rgba("cedar", 4) if (rx < 17 and ry < 14) else c_rgba("wood", 4)
        put(roots_img, rx, ry, col)
    for rx, ry in root_lit_coords:
        col = c_rgba("cedar", 5) if (rx <= 16 and ry <= 12) else c_rgba("wood", 5)
        put(roots_img, rx, ry, col)

    # Pinpoint top-left highlights on upper-left central gnarled root knots
    for hx, hy in [(15, 12), (16, 11), (13, 8), (10, 11)]:
        put(roots_img, hx, hy, c_rgba("cedar", 6))

    # Outline protruding roots outside the dirt disc with wood[0]
    protruding_roots = {pt for pt in all_root_coords if pt not in disc_coords}
    apply_cardinal_outline(
        roots_img,
        protruding_roots,
        c_rgba("wood", 0),
        predicate=lambda nx, ny, _px: (nx, ny) not in all_root_coords and (nx, ny) not in disc_coords,
    )

    composite_over(canvas, roots_img)
    return canvas


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) is not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python draw_sprites.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-antler-shed", (32, 16), draw_fa_antler_shed()),
        ("fa-windthrown-rootball", (48, 32), draw_fa_windthrown_rootball()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()