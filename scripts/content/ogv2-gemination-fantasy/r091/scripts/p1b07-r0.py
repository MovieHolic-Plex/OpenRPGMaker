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


C = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def dist_to_seg(px, py, x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    l2 = dx * dx + dy * dy
    if l2 == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
    proj_x = x1 + t * dx
    proj_y = y1 + t * dy
    return math.hypot(px - proj_x, py - proj_y)


def in_rot_ellipse(px, py, cx, cy, a, b, deg):
    rad = math.radians(deg)
    ca, sa = math.cos(rad), math.sin(rad)
    dx, dy = px - cx, py - cy
    rx = dx * ca + dy * sa
    ry = -dx * sa + dy * ca
    return (rx / a) ** 2 + (ry / b) ** 2 <= 1.0


def rot_ellipse_val(px, py, cx, cy, a, b, deg):
    rad = math.radians(deg)
    ca, sa = math.cos(rad), math.sin(rad)
    dx, dy = px - cx, py - cy
    rx = dx * ca + dy * sa
    ry = -dx * sa + dy * ca
    return (rx / a) ** 2 + (ry / b) ** 2


def draw_shears():
    """fa-giants-tailor-shears: 48x32 px."""
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    kuro = C["kuro"]
    steel = C["steel"]
    cw = C["coolwhite"]
    white = C["white"]
    yellow = C["yellow"]
    ink = C["ink"]
    pave = C["pavement"]

    # Build top-plane material grids for Half B (lower piece: long oval grip -> upper silver blade)
    # and Half A (upper overlapping piece: round grip -> lower silver blade).
    # Values: None, "iron", "steel"
    half_b = [[None] * w for _ in range(h)]
    half_a = [[None] * w for _ in range(h)]

    # Half B geometry: Long oval grip + black iron shank + upper broad silver blade
    oval_cx, oval_cy, oval_deg = 9.2, 15.0, 14.0
    for y in range(h):
        for x in range(w):
            in_oval_out = in_rot_ellipse(x, y, oval_cx, oval_cy, 7.6, 4.5, oval_deg)
            in_oval_hole = in_rot_ellipse(x, y, oval_cx, oval_cy, 4.7, 2.25, oval_deg)
            in_shank_b = dist_to_seg(x, y, 15.0, 15.2, 23.2, 14.2) <= 2.35
            in_spur_b = dist_to_seg(x, y, 16.5, 16.2, 18.2, 18.0) <= 1.25

            # Upper broad silver blade: x from 22.5 to 45, tip at (45, 18)
            in_blade_b = False
            if 22 <= x <= 45:
                t = max(0.0, min(1.0, (x - 22.5) / 22.5))
                y_top = 11.0 + 1.8 * t + 5.2 * (t ** 2.15)
                y_bot = 16.5 + 1.5 * t
                if x == 45 and y == 18:
                    in_blade_b = True
                elif y_top - 0.15 <= y <= y_bot + 0.25:
                    in_blade_b = True

            if (in_oval_out or in_shank_b or in_spur_b) and not in_oval_hole:
                # Transition seam from black iron handle to polished silver steel near pivot
                if x + 0.35 * y < 26.2 and not in_blade_b:
                    half_b[y][x] = "iron"
                else:
                    half_b[y][x] = "steel"
            elif in_blade_b and not in_oval_hole:
                half_b[y][x] = "steel"

    # Half A geometry: Round thumb grip + black iron shank + lower broad silver blade
    rnd_cx, rnd_cy = 18.0, 6.2
    p0x, p0y = 22.8, 15.5
    p1x, p1y = 40.0, 27.0
    bdx, bdy = p1x - p0x, p1y - p0y
    blen = math.hypot(bdx, bdy)
    ux, uy = bdx / blen, bdy / blen
    nx, ny = -uy, ux  # points down-left toward broad belly

    for y in range(h):
        for x in range(w):
            in_rnd_out = in_rot_ellipse(x, y, rnd_cx, rnd_cy, 5.3, 4.6, 5.0)
            in_rnd_hole = in_rot_ellipse(x, y, rnd_cx, rnd_cy, 2.45, 2.25, 5.0)
            in_shank_a = dist_to_seg(x, y, 19.8, 9.5, 23.2, 15.2) <= 2.35

            in_blade_a = False
            s_proj = ((x - p0x) * ux + (y - p0y) * uy) / blen
            d_perp = (x - p0x) * nx + (y - p0y) * ny
            if -0.10 <= s_proj <= 1.02:
                t = max(0.0, min(1.0, s_proj))
                d_min = -0.35 if s_proj >= 0 else -0.35 + 3.0 * s_proj
                belly = 5.6 * (1.0 - (t ** 2.05))
                if x == 40 and y == 27:
                    in_blade_a = True
                elif s_proj <= 1.0 and d_min <= d_perp <= belly + 0.15:
                    in_blade_a = True

            if (in_rnd_out or in_shank_a) and not in_rnd_hole:
                if y + 0.45 * x < 23.0:
                    half_a[y][x] = "iron"
                else:
                    half_a[y][x] = "steel"
            elif in_blade_a and not in_rnd_hole:
                half_a[y][x] = "steel"

    def is_hole_interior(x, y):
        return (
            in_rot_ellipse(x, y, oval_cx, oval_cy, 4.3, 1.9, oval_deg)
            or in_rot_ellipse(x, y, rnd_cx, rnd_cy, 2.1, 1.9, 5.0)
        )

    # 1. Ground contact shadow (opaque dark ramp shades only, skipping finger hole centers)
    union_top = [[(half_a[y][x] is not None or half_b[y][x] is not None) for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            if is_hole_interior(x, y - 1):
                continue
            c_inner = (y - 3 >= 0 and union_top[y - 3][x]) or (y - 2 >= 0 and x - 1 >= 0 and union_top[y - 2][x - 1])
            c_outer = (y - 3 >= 0 and x - 1 >= 0 and union_top[y - 3][x - 1])
            if c_inner:
                put_px(img, x, y, ink[0])
            elif c_outer:
                put_px(img, x, y, pave[0])

    def has_neighbor_empty(grid, x, y):
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx_, ny_ = x + ox, y + oy
            if not (0 <= nx_ < w and 0 <= ny_ < h) or grid[ny_][nx_] is None:
                return True
        return False

    # 2. Render Half B 3/4 vertical side wall (+1, +2 in Y)
    for dy, shade_iron, shade_steel in ((2, kuro[0], steel[0]), (1, kuro[1], steel[2])):
        for y in range(dy, h):
            for x in range(w):
                mat = half_b[y - dy][x]
                if mat is not None:
                    if dy == 1 and has_neighbor_empty(half_b, x, y - 1):
                        # Keep side edges crisp
                        col = kuro[1] if mat == "iron" else steel[1]
                    else:
                        col = shade_iron if mat == "iron" else shade_steel
                    put_px(img, x, y, col)

    # 3. Render Half B top plane
    for y in range(h):
        for x in range(w):
            mat = half_b[y][x]
            if mat is None:
                continue
            border = has_neighbor_empty(half_b, x, y)
            if mat == "iron":
                if border:
                    # Top-left outer edge slightly softer dark iron, bottom/right deepest kuro[0]
                    top_open = (y == 0 or half_b[y - 1][x] is None)
                    left_open = (x == 0 or half_b[y][x - 1] is None)
                    bot_open = (y == h - 1 or half_b[y + 1][x] is None)
                    if (top_open or left_open) and not bot_open and x < 17 and y < 14:
                        col = kuro[1]
                    else:
                        col = kuro[0]
                else:
                    ev = rot_ellipse_val(x, y, oval_cx - 0.8, oval_cy - 0.8, 6.5, 3.6, oval_deg)
                    if y < 13 and x < 13:
                        col = kuro[5] if ev > 0.55 else kuro[4]
                    elif y < 15:
                        col = kuro[3]
                    else:
                        col = kuro[2]
                put_px(img, x, y, col)
            else:
                # Upper broad silver blade
                t = max(0.0, min(1.0, (x - 22.5) / 22.5))
                y_top = 11.0 + 1.8 * t + 5.2 * (t ** 2.15)
                y_bot = 16.5 + 1.5 * t
                if border:
                    if x == 45 and y == 18:
                        col = steel[1]
                    elif y <= y_top + 0.9 and x < 43:
                        col = steel[1]
                    else:
                        col = steel[0]
                else:
                    dist_cut = y_bot - y
                    if dist_cut <= 1.25:
                        # Honed cutting bevel along bottom inner edge of upper blade
                        col = cw[5] if x % 5 != 0 else white[6]
                    elif dist_cut <= 2.2:
                        col = steel[4]
                    elif y <= y_top + 1.8:
                        col = cw[4] if x < 36 else steel[6]
                    else:
                        col = steel[5]
                put_px(img, x, y, col)

    # Extra crisp specular dots on oval grip top-left arch
    for sx, sy in ((5, 11), (6, 11), (7, 11), (4, 12)):
        if half_b[sy][sx] == "iron":
            put_px(img, sx, sy, kuro[5])

    # 4. Overlap cast shadow from Half A onto Half B near pivot
    for y in range(h):
        for x in range(w):
            if half_b[y][x] is not None:
                if (y - 2 >= 0 and half_a[y - 2][x] is not None) or (
                    y - 1 >= 0 and x - 1 >= 0 and half_a[y - 1][x - 1] is not None
                ):
                    put_px(img, x, y, kuro[0] if half_b[y][x] == "iron" else steel[1])

    # 5. Render Half A 3/4 vertical side wall (+1, +2 in Y)
    for dy, shade_iron, shade_steel in ((2, kuro[0], steel[0]), (1, kuro[1], steel[2])):
        for y in range(dy, h):
            for x in range(w):
                mat = half_a[y - dy][x]
                if mat is not None:
                    if dy == 1 and has_neighbor_empty(half_a, x, y - 1):
                        col = kuro[1] if mat == "iron" else steel[1]
                    else:
                        col = shade_iron if mat == "iron" else shade_steel
                    put_px(img, x, y, col)

    # 6. Render Half A top plane
    for y in range(h):
        for x in range(w):
            mat = half_a[y][x]
            if mat is None:
                continue
            border = has_neighbor_empty(half_a, x, y)
            if mat == "iron":
                if border:
                    top_open = (y == 0 or half_a[y - 1][x] is None)
                    left_open = (x == 0 or half_a[y][x - 1] is None)
                    bot_open = (y == h - 1 or half_a[y + 1][x] is None)
                    if (top_open or left_open) and not bot_open and y < 7:
                        col = kuro[1]
                    else:
                        col = kuro[0]
                else:
                    if y <= 4 and x <= 19:
                        col = kuro[5]
                    elif y <= 6 and x <= 20:
                        col = kuro[4]
                    elif y <= 9:
                        col = kuro[3]
                    else:
                        col = kuro[2]
                put_px(img, x, y, col)
            else:
                # Lower broad silver blade
                d_perp = (x - p0x) * nx + (y - p0y) * ny
                if border:
                    if x == 40 and y == 27:
                        col = steel[1]
                    elif d_perp <= 0.7 and x > 25:
                        # Upper inner cutting edge outline
                        col = steel[1]
                    else:
                        col = steel[0]
                else:
                    if d_perp <= 1.35 and x >= 25:
                        # Razor cutting bevel facing up-right toward upper blade
                        col = white[6] if (x + y) % 4 == 0 else cw[5]
                    elif d_perp <= 2.3 and x >= 24:
                        col = steel[3]
                    elif d_perp <= 3.6:
                        col = steel[6] if x < 33 else steel[5]
                    else:
                        col = steel[4]
                put_px(img, x, y, col)

    # Round grip top-left highlight glint
    for sx, sy in ((15, 3), (16, 3), (17, 3), (14, 4)):
        if half_a[sy][sx] == "iron":
            put_px(img, sx, sy, kuro[5])
    put_px(img, 16, 3, kuro[6])

    # 7. Brass pivot bolt at (22..24, 14..16)
    bolt_outline = [(22, 13), (23, 13), (21, 14), (24, 14), (21, 15), (24, 15), (22, 16), (23, 16)]
    for bx, by in bolt_outline:
        put_px(img, bx, by, yellow[0])
    put_px(img, 22, 14, yellow[5])
    put_px(img, 23, 14, yellow[3])
    put_px(img, 22, 15, yellow[2])
    put_px(img, 23, 15, yellow[4])

    return img


def draw_tap_barrel():
    """fa-brass-tap-barrel: 32x32 px."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kuro = C["kuro"]
    steel = C["steel"]
    yellow = C["yellow"]
    orange = C["orange"]
    ink = C["ink"]
    pave = C["pavement"]

    # 1. Ground contact shadow under the square iron bin
    draw.rectangle([6, 28, 25, 29], fill=ink[0])
    draw.rectangle([7, 30, 24, 30], fill=pave[0])
    put_px(img, 5, 28, pave[0])
    put_px(img, 5, 29, pave[0])
    put_px(img, 26, 28, pave[0])
    put_px(img, 26, 29, pave[0])

    # 2. Square iron bin: 3/4 top-down open top plane (y=5..16) + front face (y=17..28)
    # Outer silhouette of bin (x=6..25, y=5..28)
    draw.rectangle([6, 5, 25, 28], fill=kuro[0])

    # Front vertical face (y=17..27)
    draw.rectangle([7, 17, 24, 27], fill=kuro[2])
    # Under-rim cast shadow at y=17
    draw.rectangle([7, 17, 24, 17], fill=kuro[1])
    # Left lit vertical corner post (x=7..8) & right shaded corner post (x=23..24)
    draw.rectangle([7, 18, 7, 27], fill=kuro[4])
    draw.rectangle([8, 18, 8, 27], fill=kuro[3])
    draw.rectangle([23, 18, 23, 27], fill=kuro[2])
    draw.rectangle([24, 18, 24, 27], fill=kuro[1])

    # Recessed front iron panel (x=9..22, y=18..26)
    draw.rectangle([9, 18, 22, 25], fill=kuro[1])
    for py in range(19, 26):
        for px in range(10, 22):
            if px + py < 33:
                put_px(img, px, py, kuro[3])
            elif px + py < 39:
                put_px(img, px, py, kuro[2])
            else:
                put_px(img, px, py, kuro[1])
    # Horizontal reinforcement strap across front face
    draw.rectangle([9, 22, 22, 22], fill=kuro[3])
    draw.rectangle([9, 23, 22, 23], fill=kuro[1])
    # Base flange at y=27
    draw.rectangle([7, 27, 15, 27], fill=kuro[3])
    draw.rectangle([16, 27, 24, 27], fill=kuro[1])

    # Rivets on front corner posts & panel strap
    for ry in (19, 22, 25):
        put_px(img, 7, ry, kuro[5])
        put_px(img, 24, ry, kuro[3])
    for rx in (11, 20):
        put_px(img, rx, 22, kuro[5])

    # Open square top plane (y=5..16, x=6..25)
    # Rolled iron rim top surface
    draw.rectangle([7, 6, 24, 6], fill=kuro[4])
    draw.rectangle([7, 6, 15, 6], fill=kuro[5])
    draw.rectangle([7, 6, 7, 15], fill=kuro[5])
    draw.rectangle([24, 6, 24, 15], fill=kuro[3])
    draw.rectangle([7, 15, 16, 15], fill=kuro[5])
    draw.rectangle([17, 15, 24, 15], fill=kuro[4])
    # Rim bevel at y=16
    draw.rectangle([7, 16, 24, 16], fill=kuro[1])

    # Corner iron brackets on top rim
    for cx, cy in ((6, 5), (23, 5), (6, 14), (23, 14)):
        put_px(img, cx + 1, cy + 1, steel[5] if cx < 15 else kuro[4])

    # Open hollow interior of the square iron bin (x=8..23, y=7..14)
    draw.rectangle([8, 7, 23, 14], fill=kuro[0])
    # Visible interior back iron wall (y=7..10) & inner right wall catching top-left light
    for py in range(7, 11):
        for px in range(9, 23):
            if px <= 10:
                put_px(img, px, py, kuro[1])
            elif py == 7:
                put_px(img, px, py, kuro[1])
            elif px >= 18:
                put_px(img, px, py, kuro[2])
            else:
                put_px(img, px, py, kuro[1])
    # Interior back-wall rivets & seam
    draw.rectangle([9, 10, 22, 10], fill=kuro[0])
    for rx in (12, 16, 19):
        put_px(img, rx, 8, kuro[3])
    # Deep dark interior floor cavity (y=11..14)
    draw.rectangle([9, 11, 22, 14], fill=ink[0])
    draw.rectangle([8, 7, 8, 14], fill=kuro[0])

    # 3. Three chunky brass barrel taps protruding from the open bin over 3 different edges

    # --- TAP 1: Left Brass Tap (pointing left over the left edge x=6..7) ---
    # Cast shadow on left rim exterior
    put_px(img, 6, 12, kuro[0])
    put_px(img, 7, 12, kuro[1])
    put_px(img, 6, 13, kuro[0])

    # Base rising out of left interior cavity (x=8..10, y=8..12)
    draw.rectangle([8, 8, 11, 12], fill=yellow[0])
    draw.rectangle([9, 9, 10, 11], fill=yellow[2])
    put_px(img, 9, 9, yellow[3])

    # T-handle valve key above left tap (x=5..10, y=2..7)
    draw.rectangle([5, 2, 10, 4], fill=yellow[0])
    draw.rectangle([6, 3, 9, 3], fill=yellow[4])
    put_px(img, 6, 3, yellow[5])
    draw.rectangle([7, 4, 8, 7], fill=yellow[3])
    put_px(img, 6, 5, yellow[0])
    put_px(img, 6, 6, yellow[0])
    put_px(img, 9, 5, yellow[0])
    put_px(img, 9, 6, yellow[0])
    put_px(img, 7, 5, yellow[4])

    # Chunky horizontal tap barrel crossing over left edge & downward-bent spout (x=1..10, y=7..16)
    draw.rectangle([2, 7, 10, 11], fill=yellow[0])
    draw.rectangle([1, 9, 4, 15], fill=yellow[0])
    put_px(img, 1, 8, yellow[0])
    # Flared nozzle collar at bottom of left spout
    draw.rectangle([1, 13, 4, 15], fill=yellow[0])
    put_px(img, 2, 16, yellow[0])
    put_px(img, 3, 16, yellow[0])

    # Brass shading on Left Tap barrel & bent spout
    draw.rectangle([3, 8, 9, 8], fill=yellow[4])
    put_px(img, 4, 8, yellow[5])
    put_px(img, 5, 8, yellow[5])
    draw.rectangle([2, 9, 9, 9], fill=yellow[3])
    put_px(img, 2, 9, yellow[4])
    put_px(img, 8, 9, yellow[4])  # collar ring highlight
    draw.rectangle([2, 10, 9, 10], fill=yellow[2])
    put_px(img, 8, 10, yellow[3])
    put_px(img, 9, 10, orange[2])
    # Downward bent spout core (x=2..3, y=10..15)
    for sy in range(10, 16):
        put_px(img, 2, sy, yellow[4] if sy in (10, 14) else yellow[3])
        put_px(img, 3, sy, yellow[3] if sy == 14 else yellow[1])
    put_px(img, 2, 15, orange[2])
    put_px(img, 3, 15, yellow[1])

    # --- TAP 2: Right Brass Tap (pointing right over the right edge x=24..25) ---
    # Base rising out of right interior cavity (x=20..23, y=8..12)
    draw.rectangle([20, 8, 23, 12], fill=yellow[0])
    draw.rectangle([21, 9, 22, 11], fill=yellow[2])

    # T-handle valve key above right tap (x=21..26, y=2..7)
    draw.rectangle([21, 2, 26, 4], fill=yellow[0])
    draw.rectangle([22, 3, 25, 3], fill=yellow[4])
    put_px(img, 22, 3, yellow[5])
    put_px(img, 25, 3, yellow[3])
    draw.rectangle([23, 4, 24, 7], fill=yellow[3])
    put_px(img, 22, 5, yellow[0])
    put_px(img, 22, 6, yellow[0])
    put_px(img, 25, 5, yellow[0])
    put_px(img, 25, 6, yellow[0])
    put_px(img, 24, 5, yellow[2])
    put_px(img, 24, 6, yellow[2])

    # Chunky horizontal tap barrel crossing over right edge & downward-bent spout (x=21..30, y=7..16)
    draw.rectangle([21, 7, 29, 11], fill=yellow[0])
    draw.rectangle([27, 9, 30, 15], fill=yellow[0])
    put_px(img, 30, 8, yellow[0])
    put_px(img, 28, 16, yellow[0])
    put_px(img, 29, 16, yellow[0])

    # Brass shading on Right Tap barrel & bent spout
    draw.rectangle([22, 8, 28, 8], fill=yellow[4])
    put_px(img, 23, 8, yellow[5])
    draw.rectangle([22, 9, 29, 9], fill=yellow[3])
    put_px(img, 23, 9, yellow[4])  # collar ring
    draw.rectangle([22, 10, 27, 10], fill=yellow[1])
    put_px(img, 22, 10, orange[2])
    for sy in range(10, 16):
        put_px(img, 28, sy, yellow[4] if sy == 14 else yellow[3])
        put_px(img, 29, sy, yellow[2] if sy == 14 else yellow[1])
    put_px(img, 28, 15, orange[2])
    put_px(img, 29, 15, yellow[1])

    # --- TAP 3: Front-Center Brass Tap (pointing forward over the front edge y=15..16) ---
    # Cast shadow on front iron panel below & right of front spout
    draw.rectangle([14, 23, 19, 25], fill=kuro[0])
    put_px(img, 19, 18, kuro[0])
    put_px(img, 19, 19, kuro[0])
    put_px(img, 19, 20, kuro[0])
    put_px(img, 19, 21, kuro[0])
    put_px(img, 19, 22, kuro[0])

    # T-handle valve key rising from center-front of open bin (x=12..19, y=8..13)
    draw.rectangle([12, 8, 19, 10], fill=yellow[0])
    draw.rectangle([13, 9, 18, 9], fill=yellow[4])
    put_px(img, 13, 9, yellow[5])
    put_px(img, 14, 9, yellow[5])
    put_px(img, 18, 9, yellow[3])
    # Stem & base emerging from open bin interior
    draw.rectangle([14, 10, 17, 13], fill=yellow[0])
    draw.rectangle([15, 10, 16, 13], fill=yellow[3])
    put_px(img, 15, 11, yellow[4])
    put_px(img, 16, 12, yellow[2])

    # Chunky forward barrel crossing front rim & 90-deg bent vertical front spout (x=13..18, y=13..23)
    draw.rectangle([13, 13, 18, 22], fill=yellow[0])
    draw.rectangle([14, 23, 17, 23], fill=yellow[0])
    # Flared nozzle collar at y=20..21
    put_px(img, 12, 20, yellow[0])
    put_px(img, 19, 20, yellow[0])
    put_px(img, 12, 21, yellow[0])
    put_px(img, 19, 21, yellow[0])

    # Brass shading on Front Tap forward bend (y=14..17) & vertical drop spout (y=18..22)
    # Top plane of forward bend catching bright top-left light
    for px, col in ((14, yellow[5]), (15, yellow[5]), (16, yellow[4]), (17, yellow[3])):
        put_px(img, px, 14, col)
    for px, col in ((14, yellow[5]), (15, yellow[4]), (16, yellow[4]), (17, yellow[3])):
        put_px(img, px, 15, col)
    for px, col in ((14, yellow[4]), (15, yellow[4]), (16, yellow[3]), (17, yellow[2])):
        put_px(img, px, 16, col)
    # Vertical cylindrical shading down the bent front spout (y=17..21)
    for sy in range(17, 22):
        put_px(img, 14, sy, yellow[4])
        put_px(img, 15, sy, yellow[3])
        put_px(img, 16, sy, yellow[2])
        put_px(img, 17, sy, yellow[1])
    # Flared nozzle ring accent at y=20..21
    put_px(img, 13, 20, yellow[4])
    put_px(img, 14, 20, yellow[5])
    put_px(img, 15, 20, yellow[4])
    put_px(img, 16, 20, yellow[3])
    put_px(img, 17, 20, yellow[2])
    put_px(img, 18, 20, yellow[1])
    put_px(img, 13, 21, yellow[2])
    put_px(img, 18, 21, yellow[1])
    # Dark nozzle opening underside at y=22
    put_px(img, 14, 22, orange[2])
    put_px(img, 15, 22, yellow[1])
    put_px(img, 16, 22, yellow[1])
    put_px(img, 17, 22, yellow[0])

    return img


def draw_scoop_seat():
    """fa-riveted-scoop-seat: 32x32 px."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kuro = C["kuro"]
    steel = C["steel"]
    orange = C["orange"]
    aka = C["aka"]
    ink = C["ink"]
    pave = C["pavement"]

    # 1. Ground contact shadows beneath the two bowed runners
    for sx1, sx2 in ((4, 11), (20, 27)):
        draw.rectangle([sx1 + 1, 29, sx2 - 1, 29], fill=ink[0])
        put_px(img, sx1, 29, pave[0])
        put_px(img, sx2, 29, pave[0])
        draw.rectangle([sx1 + 1, 30, sx2 - 1, 30], fill=pave[0])

    # 2. Two bowed iron runners beneath the scoop (y=19..29)
    # Left runner curves from upturned rear tail (2,20) down to belly (6..8, 28) and bows up to front scroll (10,25)
    left_runner_core = [
        (2, 20), (3, 21), (3, 22), (4, 23), (4, 24), (5, 25),
        (5, 26), (6, 27), (7, 27), (7, 28), (8, 28), (9, 27),
        (10, 26), (10, 25),
    ]
    right_runner_core = [(31 - x, y) for (x, y) in left_runner_core]

    # Mounting struts connecting scoop underside down to each curved runner
    left_struts = [
        (5, 21), (5, 22), (5, 23), (5, 24),
        (8, 22), (8, 23), (8, 24), (8, 25), (8, 26),
    ]
    right_struts = [(31 - x, y) for (x, y) in left_struts]

    # Horizontal iron tie-rod under scoop base connecting left and right frames
    tie_rod = [(x, 23) for x in range(9, 23)]

    runner_pixels = set(left_runner_core + right_runner_core + left_struts + right_struts + tie_rod)
    # Thicken the runner blade slightly so it reads chunky and solid
    for x, y in list(left_runner_core):
        if 22 <= y <= 27:
            runner_pixels.add((x + 1 if y < 27 else x, y))
    for x, y in list(right_runner_core):
        if 22 <= y <= 27:
            runner_pixels.add((x - 1 if y < 27 else x, y))

    # Outline all runner & strut metal in kuro[0]
    for rx, ry in runner_pixels:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            put_px(img, rx + ox, ry + oy, kuro[0])

    # Shade runners, struts, and tie-rod with top-left light
    for rx, ry in sorted(runner_pixels):
        if (rx, ry) in tie_rod:
            put_px(img, rx, ry, kuro[1] if rx > 16 else kuro[2])
        elif rx < 16:
            # Left bowed runner (lit on upper/inner curves)
            if (rx, ry) in ((2, 20), (10, 25), (6, 27), (7, 27), (9, 27)):
                put_px(img, rx, ry, kuro[5])
            elif ry <= 25:
                put_px(img, rx, ry, kuro[4])
            else:
                put_px(img, rx, ry, kuro[3])
        else:
            # Right bowed runner (slightly more shaded on right outer side)
            if (rx, ry) in ((21, 25), (22, 27), (24, 27)):
                put_px(img, rx, ry, kuro[4])
            elif ry <= 25:
                put_px(img, rx, ry, kuro[3])
            else:
                put_px(img, rx, ry, kuro[2])

    # 3. Broad iron coal scoop chair body + open copper-colored seat (y=1..22)
    cx = 15.5
    scoop_mask = [[False] * w for _ in range(h)]

    for y in range(1, 23):
        for x in range(2, 30):
            dx = abs(x - cx)
            # Top arched back curve of the scoop
            y_top_arch = 1.15 + 0.048 * ((x - cx) ** 2)
            # Flared outer side walls from tall back (half-width 10 at y=5) to broad front mouth (half-width 12.6 at y=19)
            max_hw = 9.8 + 0.21 * max(0.0, y - 5.0)
            # Bottom curve under the front scoop apron
            y_bot_apron = 22.3 - 0.024 * ((x - cx) ** 2)

            if y >= y_top_arch and dx <= max_hw and y <= y_bot_apron:
                scoop_mask[y][x] = True

    def scoop_border(x, y):
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx_, ny_ = x + ox, y + oy
            if not (0 <= nx_ < w and 0 <= ny_ < h) or not scoop_mask[ny_][nx_]:
                return True
        return False

    for y in range(1, 23):
        for x in range(2, 30):
            if not scoop_mask[y][x]:
                continue

            dx = x - cx
            adx = abs(dx)
            y_top_arch = 1.15 + 0.048 * (dx * dx)
            y_hood_lip = 4.9 + 0.036 * (dx * dx)
            inner_hw = 7.4 + 0.19 * max(0.0, y - 6.0)
            y_seat_back = 13.3 - 0.032 * (dx * dx)
            y_seat_front = 20.2 - 0.025 * (dx * dx)

            in_copper_region = (adx <= inner_hw + 0.2) and (y >= y_seat_back - 0.3) and (y <= y_seat_front + 1.1)

            if scoop_border(x, y):
                if in_copper_region and y <= y_seat_front + 0.9:
                    put_px(img, x, y, orange[0])
                else:
                    put_px(img, x, y, kuro[0])
                continue

            # Zone A: Top plane of the tall curved iron hood (3/4 top-down top surface)
            if y <= y_hood_lip and adx <= inner_hw + 1.5:
                if y >= y_hood_lip - 0.85:
                    col = kuro[0]  # crisp front rim outline of top hood arch
                elif dx < -2.0:
                    col = kuro[5]
                elif dx < 4.5:
                    col = kuro[4]
                else:
                    col = kuro[3]
                put_px(img, x, y, col)

            # Zone B: Flared iron side wings / scoop armrests (left and right walls)
            elif adx > inner_hw:
                if dx < 0:
                    # Left iron wing: bright rolled top rim & lit outer side
                    if adx > inner_hw + 1.4:
                        col = kuro[3] if y > 13 else kuro[4]
                    elif abs(adx - inner_hw) < 0.75:
                        col = kuro[1]
                    else:
                        col = kuro[5] if y < 15 else kuro[4]
                else:
                    # Right iron wing: inner flange catches light, outer face shaded
                    if abs(adx - inner_hw) < 0.75:
                        col = kuro[0]
                    elif adx < inner_hw + 1.7:
                        col = kuro[4] if y < 14 else kuro[3]
                    else:
                        col = kuro[1]
                put_px(img, x, y, col)

            # Zone C: Concave tall curved iron backrest interior
            elif y < y_seat_back - 0.3:
                # Concave scoop shading: left inner curve in shadow, right inner curve catches top-left light
                if y <= y_hood_lip + 1.1:
                    col = kuro[1]  # overhang shadow under curved hood
                elif int(round(x)) in (11, 20):
                    col = kuro[1]  # vertical riveted panel seam lines
                elif dx < -3.5:
                    col = kuro[1]
                elif dx < 0.5:
                    col = kuro[2]
                elif dx < 4.8:
                    col = kuro[3]
                else:
                    col = kuro[4] if y < 10 else kuro[3]
                put_px(img, x, y, col)

            # Zone D: Open copper-colored seat pan (top plane + front scoop lip)
            elif y <= y_seat_front + 1.05:
                # Outline seam where copper seat meets the dark iron backrest & side wings
                if y <= y_seat_back + 0.65 or adx >= inner_hw - 0.65:
                    col = orange[0]
                elif y >= y_seat_front + 0.15:
                    # Front bevel thickness of open copper scoop lip
                    col = orange[1] if dx > 2 else orange[2]
                elif y >= y_seat_front - 0.85:
                    # Rolled open front copper lip catching bright specular highlight
                    if -6.0 <= dx <= 2.5:
                        col = orange[5]
                    elif dx < 6.5:
                        col = orange[4]
                    else:
                        col = orange[3]
                else:
                    # Broad scooped copper seat pan shading
                    seat_t = (y - y_seat_back) / max(1.0, (y_seat_front - y_seat_back))
                    if dx < -5.2 or seat_t < 0.22:
                        col = orange[1] if dx < -3.0 else orange[2]
                    elif dx < -2.2:
                        col = orange[2] if seat_t < 0.5 else orange[3]
                    elif -2.2 <= dx <= 3.8 and 0.35 <= seat_t <= 0.82:
                        col = aka[6] if (x + y) % 3 == 0 else orange[4]
                    elif dx <= 6.2:
                        col = aka[5] if (x + y) % 2 == 0 else orange[3]
                    else:
                        col = orange[2]
                put_px(img, x, y, col)

            # Zone E: Heavy riveted iron scoop under-apron below the copper lip
            else:
                col = kuro[2] if dx < 1.0 else kuro[1]
                put_px(img, x, y, col)

    # 4. Crisp rivets on the iron hood, side wings, backrest straps, copper flanges, and under-apron
    # Top hood rivets
    for rx, ry in ((9, 4), (13, 3), (18, 3), (22, 4)):
        put_px(img, rx, ry, steel[5] if rx < 19 else kuro[5])
    # Left and right iron side-wing rivets
    for rx, ry in ((6, 7), (5, 11), (4, 15), (4, 18)):
        put_px(img, rx, ry, steel[5])
    for rx, ry in ((25, 7), (26, 11), (27, 15), (27, 18)):
        put_px(img, rx, ry, kuro[5])
    # Concave backrest vertical strap rivets
    for ry in (8, 11):
        put_px(img, 12, ry, kuro[4])
        put_px(img, 21, ry, kuro[5])
    # Copper seat side-flange rivets
    for rx, ry in ((8, 15), (7, 18)):
        put_px(img, rx, ry, orange[4])
    for rx, ry in ((23, 15), (24, 18)):
        put_px(img, rx, ry, orange[5])
    # Front iron under-apron rivets
    for rx, ry in ((8, 20), (12, 21), (19, 21), (23, 20)):
        if scoop_mask[ry][rx]:
            put_px(img, rx, ry, kuro[5] if rx < 16 else kuro[4])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giants-tailor-shears", (48, 32), draw_shears()),
        ("fa-brass-tap-barrel", (32, 32), draw_tap_barrel()),
        ("fa-riveted-scoop-seat", (32, 32), draw_scoop_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()