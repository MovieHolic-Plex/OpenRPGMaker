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
ALLOWED_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def put_bg(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h and img.getpixel((x, y))[3] == 0:
        img.putpixel((x, y), color)


def dist_to_segment(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    if l2 == 0.0:
        return math.hypot(px - ax, py - ay), 0.0
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    proj_x = ax + t * dx
    proj_y = ay + t * dy
    return math.hypot(px - proj_x, py - proj_y), t


def draw_beached_rudder():
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Per-column (y_top, y_split, y_bot) for strict 3/4 top-down rudder lying flat
    cols = {}
    for x in range(3, 16):
        cols[x] = (4, 7, 11)
    cols[16] = (3, 7, 12)
    cols[17] = (3, 7, 12)
    for x in range(18, 43):
        cols[x] = (2, 8, 13)
    cols[43] = (3, 8, 12)
    cols[44] = (4, 7, 11)

    # Left neck cap and right rounded paddle cap outlines
    for y in range(5, 11):
        put(img, 2, y, wood[0])
        put(img, 45, y, wood[0])

    # Render oak body columns
    for x, (yt, ys, yb) in cols.items():
        put(img, x, yt, wood[0])
        put(img, x, yb, wood[0])

        # Upper face (top plane)
        for y in range(yt + 1, ys):
            if y == yt + 1:
                c = wood[5] if x < 38 else wood[4]
            else:
                c = wood[4]
            # Plank join seam across the wide paddle blade
            if x >= 18 and y == 5:
                c = wood[2]
            elif x >= 18 and y == 6:
                c = wood[5] if x < 39 else wood[4]
            # Subtle wood grain streaks
            if (x in (8, 9, 10, 27, 28, 29, 38, 39)) and y == yt + 2 and y != 5:
                c = wood[3]
            if (x in (11, 12, 26, 27, 37)) and y == yt + 1:
                c = wood[6]
            put(img, x, y, c)

        # Front-top chamfer highlight separating top plane from front face
        chamfer = wood[6] if x < 28 else (wood[5] if x < 41 else wood[4])
        put(img, x, ys, chamfer)

        # Front vertical thickness face
        fh = yb - ys - 1
        for i, y in enumerate(range(ys + 1, yb)):
            if i == 0:
                c = wood[3] if x < 41 else wood[2]
            elif i < fh - 1:
                c = wood[2]
            else:
                c = wood[1]
            # Plank seam continuation & grain on front thickness
            if x >= 19 and y == 10 and x not in (26, 37):
                c = wood[1] if i == fh - 1 else wood[2]
            if x in (13, 28, 39) and i == 0:
                c = wood[2]
            if x >= 43:
                c = wood[1]
            put(img, x, y, c)

    # Tiller mortise slot cut into the oak rudder neck
    for x in range(5, 8):
        put(img, x, 5, wood[1])
        put(img, x, 6, wood[0] if x < 7 else wood[1])
    put(img, 8, 5, wood[6])
    put(img, 8, 6, wood[5])

    # Oak dowel pegs on the blade planks
    for px, py in ((28, 4), (28, 7), (39, 4), (39, 7)):
        put(img, px, py, wood[3])
        put(img, px + 1, py, wood[5])

    # Two broad black hinge straps across the upper face of the blade
    for xs in (21, 32):
        # Protruding iron pintle hinge barrel at back/upper hinge edge
        put(img, xs + 1, 1, kuro[0])
        put(img, xs + 2, 1, kuro[4])
        put(img, xs + 3, 1, kuro[2])
        put(img, xs + 4, 1, kuro[0])
        put(img, xs + 2, 2, kuro[5])
        put(img, xs + 3, 2, kuro[2])

        # Broad 5px strap running across the upper face
        for y in range(2, 8):
            put(img, xs, y, kuro[0])
            put(img, xs + 1, y, kuro[4] if y < 5 else kuro[3])
            put(img, xs + 2, y, kuro[3] if y < 6 else kuro[2])
            put(img, xs + 3, y, kuro[2] if y < 6 else kuro[1])
            put(img, xs + 4, y, kuro[0])
            # Cast shadow onto oak to the right of the strap
            if y >= 3:
                put(img, xs + 5, y, wood[2])

        # Iron rivet heads with dark relief pixel underneath
        for ry in (3, 6):
            put(img, xs + 2, ry, kuro[6])
            if ry + 1 < 8:
                put(img, xs + 2, ry + 1, kuro[1])

        # Rounded forged strap tongue termination at front chamfer edge
        for dx in (1, 2, 3):
            put(img, xs + dx, 8, kuro[0])

    # Opaque soft contact shadow underneath the beached rudder
    for x in range(4, 46):
        yb = cols[min(44, max(3, x))][2] if x < 45 else 10
        shade = asphalt[0] if x in (4, 5, 44, 45) else ink[0]
        put_bg(img, x, yb + 1, shade)
    for x in range(20, 42):
        put_bg(img, x, 15 if False else 14, ink[0])

    return img


def sample_polyline_dist(px, py, pts):
    best_d = 1e9
    best_s = 0.0
    acc = 0.0
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        seg_len = math.hypot(bx - ax, by - ay)
        d, t = dist_to_segment(px, py, ax, ay, bx, by)
        if d < best_d:
            best_d = d
            best_s = acc + t * seg_len
        acc += seg_len
    return best_d, best_s


def draw_u_rope_loop(img, pts, radius, extrude_y, is_right):
    cha = PAL["cha"]
    w, h = img.size
    top_mask = set()
    s_map = {}

    for y in range(h):
        for x in range(w):
            d, s = sample_polyline_dist(x + 0.5, y + 0.5, pts)
            if d <= radius:
                top_mask.add((x, y))
                s_map[(x, y)] = s

    front_mask = set()
    for (x, y) in top_mask:
        for dy in range(1, extrude_y + 1):
            if (x, y + dy) not in top_mask and 0 <= y + dy < h:
                front_mask.add((x, y + dy))
                if (x, y + dy) not in s_map:
                    s_map[(x, y + dy)] = s_map[(x, y)]

    full_mask = top_mask | front_mask

    for (x, y) in full_mask:
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in full_mask:
                is_outline = True
                break
        if is_outline:
            put(img, x, y, cha[0])
            continue

        twist = int(round(s_map.get((x, y), 0.0) * 1.15 + (x - y) * 0.35)) % 3
        if (x, y) in top_mask:
            # Top plane of U-loop: lit from top-left
            base = 4 if not is_right else 3
            if (x, y - 1) not in top_mask or (x - 1, y) not in top_mask:
                base += 1
            if twist == 0:
                idx = min(6, base + 1)
            elif twist == 1:
                idx = base
            else:
                idx = max(2, base - 1)
            put(img, x, y, cha[idx])
        else:
            # Extruded front thickness of rope loop
            idx = 2 if twist != 2 else 1
            if not is_right and twist == 0:
                idx = 3
            put(img, x, y, cha[idx])


def draw_boarding_ladder():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cream = PAL["cream"]
    cha = PAL["cha"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Contact shadow under squat stack & side loops
    for x in range(3, 30):
        put(img, x, 27, ink[0] if 6 <= x <= 26 else asphalt[0])
    for x in range(6, 27):
        put(img, x, 28, asphalt[0] if x in (6, 26) else ink[0])

    # Solid recessed stack core so no transparent holes appear between layers
    draw = ImageDraw.Draw(img)
    draw.rectangle([7, 7, 24, 25], fill=cha[0])
    draw.rectangle([8, 8, 23, 24], fill=cha[1])

    # Coiled rope bed & tucked lower rung at front face of squat stack (y=20..26)
    for x in range(8, 24):
        put(img, x, 26, cha[0])
        twist = (x + 1) % 3
        put(img, x, 24, cha[3] if twist == 0 else cha[2])
        put(img, x, 25, cha[2] if twist == 0 else cha[1])

    # Tucked lower rung edge peeking in deep shadow under front-top rung
    for x in range(9, 23):
        put(img, x, 20, cream[0])
        put(img, x, 21, cream[2] if x < 18 else cream[1])
        put(img, x, 22, cream[1])
        put(img, x, 23, cream[0])
    for rx in (9, 10, 21, 22):
        put(img, rx, 21, cha[2])
        put(img, rx, 22, cha[1])

    # Upper-left & upper-right bulging U-shaped rope loops
    ul_pts = [(9.0, 6.6), (4.8, 6.6), (3.3, 8.0), (3.3, 10.6), (4.8, 12.0), (9.0, 12.0)]
    ur_pts = [(32.0 - x, y) for (x, y) in ul_pts]
    draw_u_rope_loop(img, ul_pts, 1.65, 1, is_right=False)
    draw_u_rope_loop(img, ur_pts, 1.65, 1, is_right=True)

    # Carve/reinforce dark U-hollow inside upper loops so U-bights read unmistakably
    for x in range(5, 8):
        put(img, x, 9, cha[0] if x == 5 else cha[1])
    for x in range(24, 27):
        put(img, x, 9, cha[0] if x == 26 else cha[1])

    # Lower-left & lower-right wider bulging U-shaped rope loops
    ll_pts = [(9.0, 16.0), (4.2, 16.0), (2.4, 17.8), (2.4, 21.4), (4.2, 23.2), (9.0, 23.2)]
    lr_pts = [(32.0 - x, y) for (x, y) in ll_pts]
    draw_u_rope_loop(img, ll_pts, 1.78, 2, is_right=False)
    draw_u_rope_loop(img, lr_pts, 1.78, 2, is_right=True)

    # Reinforce dark U-hollow inside lower loops
    for y in (19, 20):
        for x in range(5, 8):
            put(img, x, y, cha[0] if (x == 5 or y == 19) else cha[1])
        for x in range(24, 27):
            put(img, x, y, cha[0] if (x == 26 or y == 19) else cha[1])

    # Three pale wooden rungs across the top plane of the stack
    # (y_start, top_rows, front_rows)
    rungs = [
        (5, 2, 1),   # Rung 1 (back-top): y=5..8
        (9, 2, 1),   # Rung 2 (mid-top):  y=9..13
        (14, 2, 2),  # Rung 3 (front-top): y=14..19
    ]

    for idx, (y0, top_h, front_h) in enumerate(rungs):
        x0, x1 = (8, 23)
        yb = y0 + 1 + top_h + front_h

        # Top & bottom dark pale-wood outlines
        for x in range(x0 + 1, x1):
            put(img, x, y0, cream[0])
            put(img, x, yb, cream[0])
        for y in range(y0 + 1, yb):
            put(img, x0, y, cream[0])
            put(img, x1, y, cream[0])

        # Lit top plane of pale wooden rung
        for ty in range(top_h):
            y = y0 + 1 + ty
            for x in range(x0 + 1, x1):
                if ty == 0:
                    c = cream[6] if x < 17 else cream[5]
                else:
                    c = cream[5] if x < 19 else cream[4]
                # Subtle wood grain flecks
                if (x + idx * 3) in (13, 18) and ty == 1:
                    c = cream[3]
                put(img, x, y, c)

        # Front vertical bevel/face of pale wooden rung
        for fy in range(front_h):
            y = y0 + 1 + top_h + fy
            for x in range(x0 + 1, x1):
                if fy == 0:
                    c = cream[3] if x < 19 else cream[2]
                else:
                    c = cream[2] if x < 18 else cream[1]
                put(img, x, y, c)

        # Rope knot/lashing collars near left and right ends of each rung
        for lx in (9, 22):
            put(img, lx, y0 + 1, cha[5] if lx == 9 else cha[4])
            put(img, lx, y0 + 2, cha[4] if lx == 9 else cha[3])
            for fy in range(front_h):
                put(img, lx, y0 + 1 + top_h + fy, cha[2])

    return img


def eval_quad_bezier(p0, p1, p2, t):
    u = 1.0 - t
    return (
        u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0],
        u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1],
    )


def eval_cubic_bezier(p0, p1, p2, p3, t):
    u = 1.0 - t
    return (
        (u ** 3) * p0[0] + 3 * (u ** 2) * t * p1[0] + 3 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0],
        (u ** 3) * p0[1] + 3 * (u ** 2) * t * p1[1] + 3 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1],
    )


def draw_palm_frond(img, p0, p1, p2, w_max, light_bias):
    foliage = PAL["foliage"]
    w, h = img.size
    steps = 90
    spine = [eval_quad_bezier(p0, p1, p2, i / steps) for i in range(steps + 1)]

    mask = {}
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            px, py = x + 0.5, y + 0.5
            best_d = 1e9
            best_t = 0.0
            best_side = 1.0
            for i in range(steps):
                ax, ay = spine[i]
                bx, by = spine[i + 1]
                d, seg_t = dist_to_segment(px, py, ax, ay, bx, by)
                if d < best_d:
                    best_d = d
                    best_t = (i + seg_t) / steps
                    tx, ty = bx - ax, by - ay
                    # Cross product determines which side of the spine the pixel lies on
                    cross = tx * (py - ay) - ty * (px - ax)
                    # Also check world-space upper-left vs lower-right relative to spine point
                    sx = ax + seg_t * tx
                    sy = ay + seg_t * ty
                    light_dot = (px - sx) * (-0.7) + (py - sy) * (-0.7)
                    best_side = 1.0 if (light_dot >= 0 or cross < 0) else -1.0
                    best_ldot = light_dot

            # Broad frond width envelope
            if best_t < 0.22:
                env = 1.5 + (w_max - 1.5) * (best_t / 0.22) ** 0.75
            elif best_t < 0.70:
                env = w_max * (1.0 - 0.08 * ((best_t - 0.22) / 0.48))
            else:
                env = w_max * 0.92 * max(0.0, (1.0 - (best_t - 0.70) / 0.30)) ** 0.85 + 0.55 * (1.0 - best_t)

            # Angled V-notches along outer edge so each frond reads as broad feathered palm pinnae
            t_pinna = best_t - 0.032 * best_d
            notch = 0.0
            for nt in (0.34, 0.56, 0.77):
                dt = abs(t_pinna - nt)
                if dt < 0.055:
                    notch = max(notch, (1.0 - dt / 0.055) * (0.42 * env))

            eff_w = max(0.9, env - notch)
            if best_d <= eff_w:
                mask[(x, y)] = (best_d, best_t, best_ldot, t_pinna)

    # Prune isolated 1-neighbor single-pixel spurs for crisp pixel clusters
    cleaned = set(mask.keys())
    for pt in list(cleaned):
        x, y = pt
        nbrs = sum(1 for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)) if (nx, ny) in cleaned)
        if nbrs <= 1:
            cleaned.remove(pt)

    for (x, y) in cleaned:
        is_outline = any((nx, ny) not in cleaned for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_outline:
            put(img, x, y, foliage[0])
            continue

        d, t, ldot, t_pinna = mask[(x, y)]
        # Central bright midrib / rachis
        if d <= 0.85 and t < 0.88:
            idx = 6 if (t < 0.55 and light_bias >= 0) else (5 if t < 0.78 else 4)
            put(img, x, y, foliage[idx])
            continue

        # Leaflet shading: top-left facing blade half is brighter than hanging lower-right half
        rib = int(round(t_pinna * 18.0)) % 2
        if ldot >= 0.0:
            idx = 5 if (t < 0.62 and light_bias >= 0) else 4
            if rib == 0 and t < 0.52 and light_bias > 0 and d < 2.6:
                idx = 6
            elif t > 0.78:
                idx = max(3, idx - 1)
        else:
            idx = 3 if light_bias >= 0 else 2
            if rib == 0 and d < 2.8:
                idx += 1
            if t > 0.72 or d > 3.6:
                idx = max(1, idx - 1)

        idx = max(1, min(6, idx))
        put(img, x, y, foliage[idx])


def draw_coconut(img, x0, y0, highlight_boost=0):
    yellow = PAL["yellow"]
    # 6x6 crisp pixel sphere (widths 4, 6, 6, 6, 6, 4)
    pattern = [
        " OOOO ",
        "OHLMSO",
        "OLHLMO",
        "OMLMSO",
        "OSMSSO",
        " OOOO ",
    ]
    cmap = {
        "O": yellow[0],
        "S": yellow[1],
        "M": yellow[2],
        "L": yellow[3],
        "H": yellow[min(5, 4 + highlight_boost)],
    }
    for dy, row in enumerate(pattern):
        for dx, ch in enumerate(row):
            if ch != " ":
                put(img, x0 + dx, y0 + dy, cmap[ch])


def draw_coconut_palm():
    w, h = 48, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    foliage = PAL["foliage"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Soft dark contact shadow under base of trunk
    for y in range(43, 47):
        for x in range(8, 24):
            dx = (x - 15.2) / 7.2
            dy = (y - 44.6) / 1.9
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put(img, x, y, ink[0] if d2 < 0.62 else asphalt[0])

    # Short ringed palm trunk bending sharply out of the sand up into the crown
    p0 = (14.0, 43.5)
    p1 = (29.8, 39.5)
    p2 = (32.5, 29.0)
    p3 = (24.5, 19.5)
    steps = 160
    trunk_pts = [eval_cubic_bezier(p0, p1, p2, p3, i / steps) for i in range(steps + 1)]

    trunk_mask = {}
    for y in range(18, 46):
        for x in range(6, 38):
            px, py = x + 0.5, y + 0.5
            best_d = 1e9
            best_t = 0.0
            best_sx, best_sy = 0.0, 0.0
            for i in range(steps):
                ax, ay = trunk_pts[i]
                bx, by = trunk_pts[i + 1]
                d, seg_t = dist_to_segment(px, py, ax, ay, bx, by)
                if d < best_d:
                    best_d = d
                    best_t = (i + seg_t) / steps
                    best_sx = ax + seg_t * (bx - ax)
                    best_sy = ay + seg_t * (by - ay)

            base_r = 4.35 * (1.0 - 0.36 * best_t)
            ring_pos = (best_t * 7.0) % 1.0
            bulge = 0.32 * math.sin(ring_pos * math.pi) - 0.12
            r_eff = base_r + bulge

            # Rounded sand-emerging base cap around y <= 44.6
            if best_d <= r_eff and py <= 44.8:
                ldot = ((px - best_sx) * (-0.72) + (py - best_sy) * (-0.69)) / max(0.5, r_eff)
                trunk_mask[(x, y)] = (best_t, ring_pos, ldot)

    for (x, y), (t, ring_pos, ldot) in trunk_mask.items():
        is_outline = any(
            (nx, ny) not in trunk_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outline:
            put(img, x, y, wood[0])
            continue

        # Base cylindrical illumination from top-left
        if ldot > 0.42:
            idx = 5
        elif ldot > 0.05:
            idx = 4
        elif ldot > -0.35:
            idx = 3
        else:
            idx = 2

        # Sharp horizontal growth rings along curved trunk
        if ring_pos < 0.19:
            idx = max(1, idx - 2)
        elif 0.22 <= ring_pos <= 0.44 and ldot > 0.1:
            idx = min(6, idx + 1)

        # Shade top of trunk tucked beneath crown shadow
        if t > 0.84:
            idx = max(1, idx - 2)
        elif t > 0.74:
            idx = max(1, idx - 1)

        color = cedar[5] if (idx == 6 and ldot > 0.52 and 0.24 <= ring_pos <= 0.40 and t < 0.70) else wood[idx]
        put(img, x, y, color)

    # Five broad green fronds radiating in 3/4 top-down crown arrangement
    # 1. Top-back frond
    draw_palm_frond(img, (24.0, 15.5), (23.0, 7.5), (21.0, 2.2), w_max=5.0, light_bias=1)
    # 2. Upper-right frond
    draw_palm_frond(img, (25.5, 16.0), (36.5, 7.2), (45.0, 11.2), w_max=5.1, light_bias=0)
    # 3. Upper-left frond
    draw_palm_frond(img, (22.5, 16.0), (11.5, 7.0), (2.5, 10.8), w_max=5.2, light_bias=1)

    # Dark foliage crown heart cushion behind front fronds & coconuts
    for y in range(14, 21):
        for x in range(19, 29):
            if ((x - 24.0) / 4.8) ** 2 + ((y - 17.2) / 3.2) ** 2 <= 1.0:
                put(img, x, y, foliage[1] if x > 23 or y > 17 else foliage[2])

    # 4. Front-right lower frond
    draw_palm_frond(img, (26.5, 17.5), (37.5, 19.5), (45.0, 28.2), w_max=5.2, light_bias=-1)
    # 5. Front-left lower frond
    draw_palm_frond(img, (21.5, 17.5), (10.5, 19.2), (2.8, 27.5), w_max=5.2, light_bias=0)

    # Three ocher coconuts clustered against the front of the crown
    draw_coconut(img, 18, 16, highlight_boost=1)
    draw_coconut(img, 24, 16, highlight_boost=0)
    draw_coconut(img, 21, 20, highlight_boost=1)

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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pirate-beached-rudder", (48, 16), draw_beached_rudder()),
        ("fa-pirate-boarding-ladder", (32, 32), draw_boarding_ladder()),
        ("fa-pirate-coconut-palm", (48, 48), draw_coconut_palm()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()