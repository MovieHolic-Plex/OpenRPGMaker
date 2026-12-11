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


RAMPS = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for v in PALETTE.values() for c in v}


def pset(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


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


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def rasterize_poly(poly, w, h):
    mask = set()
    for y in range(h):
        for x in range(w):
            if point_in_poly(x + 0.5, y + 0.5, poly):
                mask.add((x, y))
    n = len(poly)
    for i in range(n):
        x0, y0 = int(round(poly[i][0])), int(round(poly[i][1]))
        x1, y1 = int(round(poly[(i + 1) % n][0])), int(round(poly[(i + 1) % n][1]))
        for px, py in bresenham(x0, y0, x1, y1):
            if 0 <= px < w and 0 <= py < h:
                mask.add((px, py))
    return mask


def is_border(x, y, mask, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def draw_twig_segment(mask_dict, x0, y0, x1, y1, radius, w, h):
    steps = int(math.ceil(max(abs(x1 - x0), abs(y1 - y0), 1.0) * 3))
    for s in range(steps + 1):
        t = s / steps
        cx = x0 + (x1 - x0) * t
        cy = y0 + (y1 - y0) * t
        for y in range(max(0, int(cy - radius - 2)), min(h, int(cy + radius + 3))):
            for x in range(max(0, int(cx - radius - 2)), min(w, int(cx + radius + 3))):
                d = math.hypot((x + 0.5) - cx, (y + 0.5) - cy)
                if d <= radius:
                    prev = mask_dict.get((x, y), 99.0)
                    rel_y = ((y + 0.5) - cy) / max(radius, 0.5)
                    if rel_y < prev:
                        mask_dict[(x, y)] = rel_y


def build_acorn_cap_trio():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = RAMPS["wood"]
    darkwood = RAMPS["darkwood"]
    soil = RAMPS["soil"]
    straw = RAMPS["straw"]
    nut = RAMPS["floorwood"]
    cream = RAMPS["cream"]

    # 1. Soft opaque contact shadows under twig ends and the three acorns
    shadow_cores = [
        (6.2, 12.2, 3.8, 1.7),
        (15.5, 13.7, 4.2, 1.7),
        (24.8, 12.2, 3.8, 1.7),
        (3.0, 8.2, 2.2, 1.1),
        (28.5, 8.2, 2.2, 1.1),
    ]
    for y in range(h):
        for x in range(w):
            best = 99.0
            for cx, cy, rx, ry in shadow_cores:
                d = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
                if d < best:
                    best = d
            if best <= 0.78:
                pset(img, x, y, darkwood[0])
            elif best <= 1.0:
                pset(img, x, y, soil[0])

    # 2. Forked twig lying across the back with forked side branches
    twig_pixels = {}
    draw_twig_segment(twig_pixels, 1.5, 4.0, 9.0, 2.8, 1.45, w, h)
    draw_twig_segment(twig_pixels, 9.0, 2.8, 15.5, 2.2, 1.5, w, h)
    draw_twig_segment(twig_pixels, 15.5, 2.2, 22.5, 2.8, 1.45, w, h)
    draw_twig_segment(twig_pixels, 22.5, 2.8, 30.0, 3.2, 1.25, w, h)
    # Fork branches fanning out
    draw_twig_segment(twig_pixels, 8.0, 3.0, 2.0, 7.3, 1.2, w, h)
    draw_twig_segment(twig_pixels, 22.5, 2.8, 29.3, 7.2, 1.2, w, h)
    # Short stems into acorn caps
    draw_twig_segment(twig_pixels, 10.0, 2.8, 9.2, 4.8, 1.1, w, h)
    draw_twig_segment(twig_pixels, 15.5, 2.2, 15.5, 4.2, 1.15, w, h)
    draw_twig_segment(twig_pixels, 21.0, 2.8, 21.8, 4.8, 1.1, w, h)

    twig_mask = set(twig_pixels.keys())
    for (x, y) in twig_mask:
        if is_border(x, y, twig_mask, w, h):
            pset(img, x, y, wood[0])
        else:
            ry = twig_pixels[(x, y)]
            if ry < -0.25 and x < 26:
                pset(img, x, y, wood[5])
            elif ry < 0.15:
                pset(img, x, y, wood[4])
            elif ry < 0.5:
                pset(img, x, y, wood[3])
            else:
                pset(img, x, y, wood[1])

    # Cut twig end-grain details on left/right branch tips
    pset(img, 1, 4, wood[5])
    pset(img, 2, 7, wood[4])
    pset(img, 29, 7, wood[4])

    # Helper to render one palm-sized 3/4 acorn (knobbly tan cap at back, glossy chestnut tip forward)
    def render_acorn(cx, cy, ux, uy, nut_len, nut_rad, cap_back, cap_rim, cap_rad, tip_pt, spec_pts):
        px_perp, py_perp = -uy, ux

        nut_mask = set()
        cap_mask = set()
        coords = {}

        for y in range(h):
            for x in range(w):
                dx = (x + 0.5) - cx
                dy = (y + 0.5) - cy
                t = dx * ux + dy * uy
                v = dx * px_perp + dy * py_perp
                coords[(x, y)] = (t, v)

                # Cap dome at back (3/4 view curves rim forward in center)
                rim_t = cap_rim + 0.55 * max(0.0, 1.0 - (v / cap_rad) ** 2)
                if cap_back <= t <= rim_t:
                    mid_c = 0.5 * (cap_back + rim_t)
                    half_c = 0.5 * (rim_t - cap_back)
                    dt = (t - mid_c) / max(half_c, 0.5)
                    dv = v / cap_rad
                    if dt * dt + dv * dv <= 1.04:
                        cap_mask.add((x, y))

                # Plump chestnut body tapering toward front tip
                if -0.8 <= t <= nut_len:
                    nt = t / nut_len
                    if nt <= 0.45:
                        local_r = nut_rad * math.sqrt(max(0.0, 1.0 - ((nt - 0.35) / 0.95) ** 2))
                    else:
                        u_tail = (nt - 0.45) / 0.55
                        local_r = nut_rad * (0.99 * (1.0 - u_tail ** 1.45)) + 0.45 * (1.0 - u_tail)
                    if abs(v) <= local_r:
                        nut_mask.add((x, y))

        # Ensure sharp chestnut apex nib
        tx, ty = tip_pt
        nut_mask.add((tx, ty))

        # Draw nut first, then overhanging knobbly cap on top/back
        for (x, y) in nut_mask:
            if (x, y) in cap_mask:
                continue
            if is_border(x, y, nut_mask | cap_mask, w, h) or (x, y) == tip_pt:
                pset(img, x, y, nut[0])
                continue

            # Check if immediately beneath cap rim for subtle contact shadow
            near_cap = any((nx, ny) in cap_mask for nx, ny in ((x, y - 1), (x - 1, y - 1), (x + 1, y - 1), (x + 1, y), (x - 1, y)))
            t, v = coords[(x, y)]
            # 3D normal estimate on rounded nut surface, lit from top-left (-0.65, -0.65, 0.4)
            nx_w = ((x + 0.5) - cx) / (nut_rad + 1.0)
            ny_w = ((y + 0.5) - cy) / (nut_rad + 1.0)
            light = -0.62 * nx_w - 0.68 * ny_w + 0.42
            if near_cap:
                light -= 0.28

            if light > 0.48:
                col = nut[4]
            elif light > 0.22:
                col = nut[3]
            elif light > -0.05:
                col = nut[2]
            else:
                col = nut[1]
            pset(img, x, y, col)

        # Glossy specular highlight on chestnut tip
        for sx, sy, scol in spec_pts:
            if (sx, sy) in nut_mask and (sx, sy) not in cap_mask:
                pset(img, sx, sy, scol)

        # Draw knobbly tan cap
        for (x, y) in cap_mask:
            if is_border(x, y, cap_mask, w, h):
                pset(img, x, y, straw[0])
                continue
            nx_w = ((x + 0.5) - (cx - ux * 1.4)) / (cap_rad + 0.5)
            ny_w = ((y + 0.5) - (cy - uy * 1.4)) / (cap_rad + 0.5)
            light = -0.6 * nx_w - 0.65 * ny_w + 0.45
            knob = 0.20 if ((x + y) % 2 == 0) else -0.18
            val = light + knob
            if val > 0.68:
                col = straw[5]
            elif val > 0.40:
                col = straw[4]
            elif val > 0.14:
                col = straw[3]
            elif val > -0.12:
                col = straw[2]
            else:
                col = straw[1]
            pset(img, x, y, col)

    # Left acorn fanning down-left
    d_l = math.hypot(-4.2, 4.0)
    render_acorn(
        cx=8.2, cy=7.4,
        ux=-4.2 / d_l, uy=4.0 / d_l,
        nut_len=5.8, nut_rad=3.35,
        cap_back=-3.9, cap_rim=-0.15, cap_rad=3.85,
        tip_pt=(3, 12),
        spec_pts=[(6, 8, cream[5]), (7, 8, nut[5]), (5, 9, nut[5])],
    )

    # Right acorn fanning down-right
    d_r = math.hypot(4.2, 4.0)
    render_acorn(
        cx=22.8, cy=7.4,
        ux=4.2 / d_r, uy=4.0 / d_r,
        nut_len=5.8, nut_rad=3.35,
        cap_back=-3.9, cap_rim=-0.15, cap_rad=3.85,
        tip_pt=(28, 12),
        spec_pts=[(23, 8, cream[5]), (24, 8, nut[5]), (24, 9, nut[5])],
    )

    # Center acorn in foreground fanning straight toward viewer
    render_acorn(
        cx=15.5, cy=7.4,
        ux=0.0, uy=1.0,
        nut_len=6.8, nut_rad=3.75,
        cap_back=-4.5, cap_rim=-0.5, cap_rad=4.15,
        tip_pt=(15, 14),
        spec_pts=[(14, 8, cream[5]), (14, 9, nut[5]), (15, 8, nut[5])],
    )
    pset(img, 16, 14, nut[0])

    return img


def build_butterfly_shelf_stump():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    darkwood = RAMPS["darkwood"]
    wood = RAMPS["wood"]
    cedar = RAMPS["cedar"]
    cream = RAMPS["cream"]
    orange = RAMPS["orange"]
    soil = RAMPS["soil"]
    moss = RAMPS["moss"]

    # 1. Soft opaque contact shadow beneath stump roots and wide mushroom overhangs
    shadow_ellipses = [
        (15.5, 26.8, 9.8, 3.0),
        (7.5, 25.2, 4.8, 2.2),
        (23.5, 25.8, 4.8, 2.2),
    ]
    for y in range(21, 31):
        for x in range(2, 30):
            best = min(math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry) for cx, cy, rx, ry in shadow_ellipses)
            if best <= 0.80:
                pset(img, x, y, darkwood[0])
            elif best <= 1.0:
                pset(img, x, y, soil[0])

    # 2. Short dark stump body & flared gnarled roots
    jagged_back = {
        9: 2, 10: 1, 11: -1, 12: 0, 13: 1, 14: 0, 15: -1, 16: -1, 17: 1, 18: 0, 19: -1, 20: 0, 21: 1, 22: 2
    }
    jagged_front = {
        9: -1, 10: 0, 11: 1, 12: 0, 13: 1, 14: 1, 15: 0, 16: 1, 17: 1, 18: 0, 19: 1, 20: 0, 21: 0, 22: -1
    }

    stump_mask = set()
    for y in range(4, 29):
        for x in range(5, 27):
            # Trunk profile widening into roots below y=20
            if y < 20:
                half_w = 6.6
            else:
                t_root = (y - 19) / 8.0
                flare = 3.2 * (t_root ** 1.3)
                half_w = 6.6 + flare
            dx = (x + 0.5) - 15.5
            if abs(dx) > half_w:
                continue

            # Root cutouts at bottom edge to form 3 distinct gnarled root toes
            if y >= 25:
                root_wave = math.cos((dx / 3.1) * math.pi)
                max_y = 26.8 + 1.5 * root_wave
                if y + 0.5 > max_y:
                    continue

            # Top jagged broken contour
            xi = max(9, min(22, x))
            top_lim = 5.4 + 3.2 * ((dx / 6.8) ** 2) + 0.65 * jagged_back.get(xi, 0)
            if y + 0.5 >= top_lim:
                stump_mask.add((x, y))

    # Bark front face shading with vertical fissures and top-left light
    fissure_cols = {12, 16, 19}
    for (x, y) in stump_mask:
        if is_border(x, y, stump_mask, w, h):
            pset(img, x, y, darkwood[0])
            continue
        nx = ((x + 0.5) - 15.5) / 7.5
        ny = ((y + 0.5) - 16.0) / 12.0
        light = -0.65 * nx - 0.22 * ny + 0.25
        if x in fissure_cols and (y % 4 != 0):
            light -= 0.35
        elif (x in (10, 11, 13, 14)) and y < 24:
            light += 0.18

        if light > 0.58:
            col = darkwood[5]
        elif light > 0.34:
            col = darkwood[4]
        elif light > 0.10:
            col = darkwood[3]
        elif light > -0.15:
            col = darkwood[2]
        else:
            col = darkwood[1]
        pset(img, x, y, col)

    # Small moss accents tucked into root crevices
    for mx, my, mcol in [
        (9, 25, moss[2]), (10, 25, moss[3]), (10, 26, moss[1]), (11, 26, moss[2]),
        (20, 26, moss[1]), (21, 26, moss[2]),
    ]:
        if (mx, my) in stump_mask:
            pset(img, mx, my, mcol)

    # 3. Pale broken top plane clearly visible between the two opposite shelf mushrooms (x=10..21, y=5..13)
    pale_top_mask = set()
    for y in range(4, 15):
        for x in range(10, 22):
            dx = (x + 0.5) - 15.5
            dy = (y + 0.5) - 9.2
            ed = math.hypot(dx / 5.7, dy / 3.9)
            jb = 0.12 * jagged_back.get(x, 0) if dy < 0 else 0.10 * jagged_front.get(x, 0)
            if ed + jb <= 1.02 and (x, y) in stump_mask:
                pale_top_mask.add((x, y))

    for (x, y) in pale_top_mask:
        # Bark collar transition around broken wood
        if is_border(x, y, pale_top_mask, w, h) and y >= 11:
            pset(img, x, y, cedar[1] if x < 16 else darkwood[1])
            continue
        dx = (x + 0.5) - 15.5
        dy = (y + 0.5) - 9.0
        r = math.hypot(dx / 5.4, dy / 3.6)
        # Jagged radial crack across heartwood
        if (y == 9 and x in (15, 16, 17)) or (y == 10 and x in (18, 19)):
            pset(img, x, y, wood[2])
        elif abs(r - 0.58) < 0.11:
            pset(img, x, y, cream[2] if dx > 0 else cream[3])
        else:
            light = -0.5 * (dx / 5.5) - 0.5 * (dy / 3.8) + 0.45
            if light > 0.55:
                pset(img, x, y, cream[5])
            elif light > 0.25:
                pset(img, x, y, cream[4])
            else:
                pset(img, x, y, cream[3])

    # Extra bright jagged wood splinter peaks along top-left broken rim
    for sx, sy in [(11, 5), (15, 5), (12, 6)]:
        if (sx, sy) in stump_mask:
            pset(img, sx, sy, cream[5])

    # Cast shadows from shelf mushrooms onto stump bark flanks
    for y in range(14, 24):
        for x in (9, 10, 11):
            if (x, y) in stump_mask and (x, y) not in pale_top_mask:
                pset(img, x, y, darkwood[1])
        for x in (20, 21, 22):
            if (x, y) in stump_mask and (x, y) not in pale_top_mask:
                pset(img, x, y, darkwood[0])

    # 4. Two broad orange shelf mushrooms ("butterfly" scalloped brackets) on opposite sides
    def render_shelf_lobe(side, attach_x, attach_y, rx, ry, tilt_y, thickness, clip_inner_fn):
        # side: -1 for left mushroom, +1 for right mushroom
        top_mask = set()
        rim_mask = set()
        for y in range(2, h - 2):
            for x in range(1, w - 1):
                if not clip_inner_fn(x, y):
                    continue
                dx = ((x + 0.5) - attach_x) * side
                if dx < -0.8:
                    continue
                # Slight upward/outward fan tilt
                dy_top = (y + 0.5) - (attach_y + tilt_y * (max(0.0, dx) / rx))
                d_top = math.hypot(dx / rx, dy_top / ry)
                # Subtle wavy outer margin
                ang = math.atan2(dy_top, max(0.2, dx))
                wave = 0.04 * math.cos(ang * 3.0)
                if d_top <= 1.0 + wave:
                    top_mask.add((x, y))

                dy_rim = (y + 0.5 - thickness) - (attach_y + tilt_y * (max(0.0, dx) / rx))
                d_rim = math.hypot(dx / rx, dy_rim / ry)
                if d_rim <= 1.0 + wave and y + 0.5 > attach_y - 0.5:
                    rim_mask.add((x, y))

        full_mask = top_mask | rim_mask

        # Draw front pore-surface thickness first
        for (x, y) in rim_mask - top_mask:
            if is_border(x, y, full_mask, w, h):
                pset(img, x, y, orange[0])
            else:
                # Top-left lit underside/pore rim
                lit = (side == -1 and x < 6) or (side == 1 and x < 25 and y < attach_y + 3)
                if lit:
                    pset(img, x, y, cedar[4] if side == -1 else cedar[3])
                else:
                    pset(img, x, y, orange[1] if y % 2 == 0 else cedar[2])

        # Draw broad concentric-banded orange top plane
        for (x, y) in top_mask:
            # Outer outline or crisp bottom lip above thick pore rim
            if is_border(x, y, top_mask, w, h):
                # Where top plane meets front thickness below, use dark orange ridge or bright lip
                if (x, y + 1) in (rim_mask - top_mask) and not is_border(x, y, full_mask, w, h):
                    pset(img, x, y, orange[4] if side == -1 else orange[3])
                else:
                    pset(img, x, y, orange[0])
                continue

            dx = ((x + 0.5) - attach_x) * side
            dy = (y + 0.5) - (attach_y + tilt_y * (max(0.0, dx) / rx))
            r = math.hypot(dx / rx, dy / ry)
            # Top-left lighting bias
            tl_bias = -0.10 * ((x - 15.5) / 14.0) - 0.12 * ((y - attach_y) / ry)

            # Concentric shelf growth rings from dark attachment to bright golden-orange margin
            if r > 0.78:
                col = orange[5] if (tl_bias > -0.04) else orange[4]
            elif r > 0.60:
                col = orange[3] if (tl_bias > -0.08) else orange[2]
            elif r > 0.46:
                col = orange[2]
            elif r > 0.26:
                col = orange[4] if (tl_bias > 0.0) else orange[3]
            else:
                col = orange[1] if r < 0.16 else orange[2]
            pset(img, x, y, col)

    # Left shelf mushroom: lower scalloped lobe then broad upper butterfly-wing lobe
    # Clip keeps pale broken top (x>=10, y<=13) completely unobstructed
    left_clip_low = lambda x, y: (x <= 9) if y <= 13 else (x <= 11)
    left_clip_high = lambda x, y: (x <= 9) if y <= 13 else (x <= 10)
    render_shelf_lobe(-1, attach_x=10.5, attach_y=18.2, rx=8.8, ry=4.0, tilt_y=0.6, thickness=2.1, clip_inner_fn=left_clip_low)
    render_shelf_lobe(-1, attach_x=9.8, attach_y=12.2, rx=9.1, ry=4.7, tilt_y=-1.1, thickness=2.0, clip_inner_fn=left_clip_high)

    # Right shelf mushroom: lower scalloped lobe then broad upper butterfly-wing lobe
    right_clip_low = lambda x, y: (x >= 22) if y <= 13 else (x >= 20)
    right_clip_high = lambda x, y: (x >= 22) if y <= 13 else (x >= 21)
    render_shelf_lobe(1, attach_x=20.5, attach_y=19.0, rx=8.8, ry=4.0, tilt_y=0.6, thickness=2.1, clip_inner_fn=right_clip_low)
    render_shelf_lobe(1, attach_x=21.2, attach_y=13.0, rx=9.1, ry=4.7, tilt_y=-1.1, thickness=2.0, clip_inner_fn=right_clip_high)

    return img


def build_marsh_arrowhead():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    foliage = RAMPS["foliage"]
    soil = RAMPS["soil"]
    darkwood = RAMPS["darkwood"]
    moss = RAMPS["moss"]
    cedar = RAMPS["cedar"]

    # 1. Contact shadow beneath muddy clump
    for y in range(26, 31):
        for x in range(5, 27):
            d = math.hypot((x + 0.5 - 15.5) / 10.2, (y + 0.5 - 28.5) / 2.2)
            if d <= 0.78:
                pset(img, x, y, darkwood[0])
            elif d <= 1.0:
                pset(img, x, y, soil[0])

    # 2. Muddy clump at base in 3/4 view (wet rounded top plane y=22..26, dark mud front face y=26..29)
    mud_blobs = [
        (15.5, 25.8, 8.2, 3.6),
        (9.5, 26.5, 4.2, 2.5),
        (21.5, 26.5, 4.2, 2.5),
        (13.0, 24.8, 4.5, 2.4),
        (18.2, 25.0, 4.3, 2.3),
    ]
    mud_mask = set()
    for y in range(21, 30):
        for x in range(5, 27):
            best = min(math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry) for cx, cy, rx, ry in mud_blobs)
            if best <= 1.0:
                mud_mask.add((x, y))

    for (x, y) in mud_mask:
        if is_border(x, y, mud_mask, w, h):
            pset(img, x, y, soil[0])
            continue
        nx = ((x + 0.5) - 15.5) / 9.5
        # Separate 3/4 wet top plane (y <= 25) from thicker front mud face (y >= 26)
        if y <= 25:
            light = -0.55 * nx - 0.35 * ((y - 24.0) / 2.5) + 0.38
            if (x, y) in ((11, 23), (12, 23), (17, 24)):
                col = soil[5]  # glossy wet mud glints
            elif light > 0.42:
                col = soil[4]
            elif light > 0.12:
                col = soil[3]
            else:
                col = soil[2]
        else:
            light = -0.50 * nx - 0.30 * ((y - 26.0) / 3.0) + 0.10
            if (x + y) % 5 == 0 and x < 18 and y == 27:
                col = cedar[3]  # tiny marsh rootlet strand
            elif light > 0.22:
                col = soil[3]
            elif light > -0.08:
                col = soil[2]
            else:
                col = soil[1]
        pset(img, x, y, col)

    # Tiny marsh moss flecks on muddy clump
    for mx, my, mcol in [(8, 25, moss[2]), (9, 25, moss[3]), (21, 25, moss[1]), (22, 26, moss[2])]:
        if (mx, my) in mud_mask:
            pset(img, mx, my, mcol)

    # Dark mud socket depression where the three stems emerge
    for sx, sy in [(13, 24), (14, 24), (15, 24), (16, 24), (17, 24), (18, 24)]:
        if (sx, sy) in mud_mask:
            pset(img, sx, sy, soil[1])

    # 3. Three rising stems arching from the muddy clump into each leaf's basal V-sinus
    def draw_stem(pts_center):
        core = []
        for i in range(len(pts_center) - 1):
            x0, y0 = pts_center[i]
            x1, y1 = pts_center[i + 1]
            for px, py in bresenham(x0, y0, x1, y1):
                if (px, py) not in core:
                    core.append((px, py))
        # Draw 3px wide stem: left dark outline, lit green ridge, right shaded outline
        for px, py in core:
            pset(img, px - 1, py, foliage[0])
            pset(img, px + 1, py, foliage[0])
        for px, py in core:
            pset(img, px, py, foliage[4] if px <= 16 else foliage[3])
            if py > 17:
                pset(img, px + 1, py, foliage[1])
                pset(img, px + 2 if px >= 16 else px - 1, py, foliage[0])

    # Center stem -> top leaf sinus (16, 7)
    draw_stem([(15, 24), (15, 18), (16, 12), (16, 7)])
    # Left stem -> left leaf sinus (7, 15)
    draw_stem([(13, 24), (11, 20), (9, 17), (7, 15)])
    # Right stem -> right leaf sinus (24, 15)
    draw_stem([(18, 24), (20, 20), (22, 17), (24, 15)])

    # 4. Three broad arrowhead leaves, each with pointed tip and two deep-cut basal lobes visible from above
    leaf_top_poly = [
        (16, 1), (13, 4), (10, 7), (9, 9), (9, 11), (11, 12),
        (14, 9), (16, 7),
        (18, 9), (21, 12), (23, 11), (23, 9), (22, 7), (19, 4),
    ]

    leaf_left_poly = [
        (1, 10), (5, 11), (9, 13), (12, 15), (13, 17), (11, 17),
        (9, 16), (7, 15),
        (8, 18), (9, 21), (8, 22), (6, 21), (4, 18), (2, 14),
    ]

    leaf_right_poly = [
        (30, 9), (26, 11), (23, 13), (19, 15), (18, 17), (20, 17),
        (22, 16), (24, 15),
        (23, 18), (22, 20), (23, 21), (25, 20), (27, 17), (29, 13),
    ]

    def render_arrowhead_leaf(poly, tip, sinus, lobe_a, lobe_b, global_shade):
        mask = rasterize_poly(poly, w, h)
        tx, ty = tip
        sx, sy = sinus
        ax, ay = sx - tx, sy - ty
        alen = max(1.0, math.hypot(ax, ay))
        ux, uy = ax / alen, ay / alen
        px_p, py_p = -uy, ux

        for (x, y) in mask:
            if is_border(x, y, mask, w, h):
                pset(img, x, y, foliage[0])
                continue

            # 3/4 underside thickness bevel on lower-facing interior pixels
            lower_bevel = (x, y + 1) not in mask or (is_border(x, y + 1, mask, w, h) and (x, y + 2) not in mask)

            # Top-left surface lighting + subtle 3D leaf blade cupping
            dx = (x + 0.5) - sx
            dy = (y + 0.5) - sy
            lateral = dx * px_p + dy * py_p
            tl = -0.055 * (x - 14.0) - 0.055 * (y - 11.0) + 0.25 + global_shade
            cup = 0.08 * (1.0 - min(1.0, abs(lateral) / 5.0))
            val = tl + cup - (0.26 if lower_bevel else 0.0)

            if val > 0.54:
                col = foliage[5]
            elif val > 0.26:
                col = foliage[4]
            elif val > 0.02:
                col = foliage[3]
            elif val > -0.22:
                col = foliage[2]
            else:
                col = foliage[1]
            pset(img, x, y, col)

        # Signature 3-way Sagittaria venation: main midrib to tip + 2 lateral veins into the basal lobes
        midrib = bresenham(sx, sy, tx, ty)
        for i, (vx, vy) in enumerate(midrib):
            if (vx, vy) in mask and not is_border(vx, vy, mask, w, h):
                pset(img, vx, vy, foliage[6] if (i < len(midrib) - 2 and global_shade >= -0.02) else foliage[5])

        for lx, ly in (lobe_a, lobe_b):
            lvein = bresenham(sx, sy, lx, ly)
            for vx, vy in lvein[1:-1]:
                if (vx, vy) in mask and not is_border(vx, vy, mask, w, h):
                    pset(img, vx, vy, foliage[5] if global_shade >= 0.0 else foliage[4])

    render_arrowhead_leaf(leaf_top_poly, tip=(16, 1), sinus=(16, 7), lobe_a=(11, 12), lobe_b=(21, 12), global_shade=0.04)
    render_arrowhead_leaf(leaf_left_poly, tip=(1, 10), sinus=(7, 15), lobe_a=(12, 16), lobe_b=(8, 21), global_shade=0.08)
    render_arrowhead_leaf(leaf_right_poly, tip=(30, 9), sinus=(24, 15), lobe_a=(19, 16), lobe_b=(23, 20), global_shade=-0.06)

    # Crisp specular highlight dots on top-left lit leaf swells
    for hx, hy in [(13, 5), (14, 4), (5, 12), (6, 12), (26, 12)]:
        r, g, b, a = img.getpixel((hx, hy))
        if a == 255 and (r, g, b) != foliage[0][:3]:
            pset(img, hx, hy, foliage[6])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-acorn-cap-trio", (32, 16), build_acorn_cap_trio()),
        ("fa-butterfly-shelf-stump", (32, 32), build_butterfly_shelf_stump()),
        ("fa-marsh-arrowhead", (32, 32), build_marsh_arrowhead()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()