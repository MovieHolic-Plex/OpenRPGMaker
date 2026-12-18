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
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put(img, x, y, col):
    w, h = img.size
    ix, iy = int(x), int(y)
    if 0 <= ix < w and 0 <= iy < h:
        img.putpixel((ix, iy), col)


def fill_ellipse_mask(w, h, cx, cy, rx, ry):
    pts = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def prune_isolated(mask):
    cleaned = set()
    for x, y in mask:
        if any((x + dx, y + dy) in mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            cleaned.add((x, y))
    return cleaned


def is_border_4(x, y, mask):
    return any((x + dx, y + dy) not in mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"Off-palette color {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


# ---------------------------------------------------------------------------
# Sprite 1: fa-lunaria-patch (32x32)
# ---------------------------------------------------------------------------
def draw_heart_leaf(img, cx, cy, tip_x, tip_y, width, bright=True):
    w, h = img.size
    vx, vy = tip_x - cx, tip_y - cy
    length = math.hypot(vx, vy)
    if length < 1e-5:
        return
    ux, uy = vx / length, vy / length
    nx, ny = -uy, ux

    raw_mask = set()
    meta = {}
    for py in range(h):
        for px in range(w):
            rx, ry = px - cx, py - cy
            f = rx * ux + ry * uy
            s = rx * nx + ry * ny
            t = f / length
            lat = abs(s) / width
            if lat <= 0.96:
                lobe_arch = -0.34 * math.sin(min(1.0, lat / 0.96) * math.pi)
                tip_taper = 1.0 - (lat ** 1.35)
                if lobe_arch <= t <= tip_taper:
                    raw_mask.add((px, py))
                    meta[(px, py)] = (t, s / width)

    mask = prune_isolated(raw_mask)
    for px, py in mask:
        t, signed_lat = meta[(px, py)]
        if is_border_4(px, py, mask) or ((px, py + 1) not in mask and py > cy + 1):
            put(img, px, py, PAL["foliage"][0])
        elif abs(signed_lat) < 0.14 and 0.08 < t < 0.80:
            put(img, px, py, PAL["foliage"][1])
        else:
            light_score = -(px - cx) * 0.55 - (py - cy) * 0.65
            if bright:
                if light_score > 1.6:
                    col = PAL["foliage"][4]
                elif light_score > -0.6:
                    col = PAL["foliage"][3]
                elif light_score > -2.6:
                    col = PAL["foliage"][2]
                else:
                    col = PAL["foliage"][1]
            else:
                if light_score > 0.8:
                    col = PAL["foliage"][3]
                elif light_score > -1.8:
                    col = PAL["foliage"][2]
                else:
                    col = PAL["foliage"][1]
            put(img, px, py, col)


def draw_plum_curve(img, p0, p1, p2, thick_bottom=True):
    steps = 40
    for i in range(steps + 1):
        u = i / steps
        v = 1.0 - u
        x = v * v * p0[0] + 2 * v * u * p1[0] + u * u * p2[0]
        y = v * v * p0[1] + 2 * v * u * p1[1] + u * u * p2[1]
        ix, iy = int(round(x)), int(round(y))
        if thick_bottom and u < 0.72:
            put(img, ix, iy, PAL["pink"][2] if u > 0.25 else PAL["pink"][1])
            put(img, ix + 1, iy, PAL["pink"][0] if iy % 2 == 0 else PAL["rooftile"][1])
        else:
            put(img, ix, iy, PAL["pink"][1])
            if u < 0.88:
                put(img, ix + 1, iy, PAL["pink"][0])


def draw_lunaria_disk(img, cx, cy, rx, ry, lavender_rim=False):
    w, h = img.size
    mask = prune_isolated(fill_ellipse_mask(w, h, cx, cy, rx, ry))
    outline = {p for p in mask if is_border_4(p[0], p[1], mask)}
    interior = mask - outline
    inner_rim = {
        p for p in interior
        if any((p[0] + dx, p[1] + dy) in outline for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    }
    core = interior - inner_rim

    for px, py in outline:
        lit = (px - cx) + (py - cy) <= 0.3
        if lavender_rim:
            col = PAL["white"][0] if lit else PAL["ink"][2]
            if (px, py + 1) not in mask and py > cy + 1:
                col = PAL["ink"][1]
        else:
            col = PAL["coolwhite"][1] if lit else PAL["coolwhite"][0]
            if (px, py + 1) not in mask and py > cy + 1:
                col = PAL["steel"][2]
        put(img, px, py, col)

    for px, py in inner_rim:
        lit = (px - cx) + (py - cy) <= 0.5
        if lavender_rim:
            if (px - cx) + (py - cy) <= -1.0:
                col = PAL["navy"][5]
            elif lit:
                col = PAL["white"][1]
            else:
                col = PAL["navy"][4]
        else:
            col = PAL["white"][5] if lit else PAL["coolwhite"][3]
        put(img, px, py, col)

    for px, py in core:
        d_light = ((px - cx) / rx) * 0.65 + ((py - cy) / ry) * 0.75
        if d_light < -0.35:
            col = PAL["white"][6]
        elif d_light < 0.05:
            col = PAL["white"][5]
        elif d_light < 0.42:
            col = PAL["white"][4]
        else:
            col = PAL["white"][3]
        # Subtle papery central septum & seed shadow inside the silvery pod
        if abs(px - round(cx)) == 0 and abs(py - cy) <= ry * 0.45:
            col = PAL["white"][3] if d_light < 0.1 else PAL["white"][2]
        put(img, px, py, col)

    # Tiny seed silhouettes inside papery disk
    s1 = (int(round(cx - 1)), int(round(cy)))
    s2 = (int(round(cx + 1)), int(round(cy + 1)))
    if s1 in core:
        put(img, s1[0], s1[1], PAL["white"][2])
    if s2 in core:
        put(img, s2[0], s2[1], PAL["white"][2])


def build_lunaria_patch():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ground contact shadow
    for px, py in fill_ellipse_mask(32, 32, 15.5, 28.2, 10.8, 2.2):
        put(img, px, py, PAL["pavement"][0])
    for px, py in fill_ellipse_mask(32, 32, 15.5, 28.0, 8.6, 1.6):
        put(img, px, py, PAL["ink"][0])

    # Back pair of dark heart-shaped leaves
    draw_heart_leaf(img, 12.0, 22.0, 3.0, 21.0, 4.1, bright=False)
    draw_heart_leaf(img, 19.5, 22.0, 28.5, 21.5, 4.1, bright=False)

    # Lower plum stem roots before front leaves
    draw_plum_curve(img, (12.0, 23.5), (10.5, 17.5), (9.0, 9.0), thick_bottom=True)
    draw_plum_curve(img, (15.5, 23.5), (15.5, 15.5), (15.5, 6.0), thick_bottom=True)
    draw_plum_curve(img, (19.0, 23.5), (21.0, 17.5), (22.5, 9.5), thick_bottom=True)

    # Front trio of dark heart-shaped leaves at base
    draw_heart_leaf(img, 12.0, 23.0, 4.5, 28.0, 4.5, bright=True)
    draw_heart_leaf(img, 19.5, 23.0, 27.0, 28.0, 4.5, bright=True)
    draw_heart_leaf(img, 15.8, 23.5, 15.8, 30.2, 4.6, bright=True)

    # Re-establish clean three short plum stems emerging from leaf rosette
    draw_plum_curve(img, (12.0, 22.8), (10.5, 17.5), (9.0, 9.0), thick_bottom=True)
    draw_plum_curve(img, (15.5, 22.8), (15.5, 15.5), (15.5, 6.0), thick_bottom=True)
    draw_plum_curve(img, (19.0, 22.8), (21.0, 17.5), (22.5, 9.5), thick_bottom=True)

    # Lower broad silvery seed disks (overlapping along stems)
    draw_lunaria_disk(img, 14.2, 14.2, 4.3, 3.6, lavender_rim=False)
    draw_lunaria_disk(img, 6.3, 15.0, 4.3, 3.6, lavender_rim=False)
    draw_lunaria_disk(img, 25.2, 15.4, 4.3, 3.6, lavender_rim=False)

    # Weave the 3 plum stems & short pedicels visibly between lower and upper disks
    draw_plum_curve(img, (11.5, 21.5), (10.5, 16.5), (9.2, 10.0), thick_bottom=False)
    put(img, 9, 15, PAL["pink"][1])
    put(img, 10, 15, PAL["pink"][0])

    draw_plum_curve(img, (15.8, 21.5), (16.2, 16.0), (16.0, 8.5), thick_bottom=False)
    put(img, 15, 16, PAL["pink"][1])

    draw_plum_curve(img, (19.5, 21.5), (21.0, 16.5), (22.4, 10.5), thick_bottom=False)
    put(img, 22, 15, PAL["pink"][1])
    put(img, 23, 15, PAL["pink"][0])

    # Upper broad silvery seed disks with distinct lavender rims
    draw_lunaria_disk(img, 8.8, 8.5, 4.6, 3.9, lavender_rim=True)
    draw_lunaria_disk(img, 23.0, 9.2, 4.6, 3.9, lavender_rim=True)
    draw_lunaria_disk(img, 15.8, 5.4, 4.9, 4.1, lavender_rim=True)

    # Small plum attachment nodes at base of upper disks
    for nx, ny in ((9, 12), (23, 13), (16, 9)):
        put(img, nx, ny, PAL["pink"][1])
        put(img, nx + 1, ny, PAL["pink"][0])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-fiddlehead-curls (32x32)
# ---------------------------------------------------------------------------
def draw_mossy_root_clump(img):
    # Contact shadow
    for px, py in fill_ellipse_mask(32, 32, 15.5, 28.5, 11.2, 2.0):
        put(img, px, py, PAL["soil"][0])
    for px, py in fill_ellipse_mask(32, 32, 15.5, 28.3, 9.0, 1.5):
        put(img, px, py, PAL["ink"][0])

    # Gnarled root clump base
    root_pts = fill_ellipse_mask(32, 32, 15.5, 26.4, 10.5, 2.8)
    for rx_toe in (6, 10, 15, 20, 24):
        root_pts |= fill_ellipse_mask(32, 32, rx_toe, 27.6, 1.6, 1.4)
    root_pts = prune_isolated(root_pts)
    for px, py in root_pts:
        if is_border_4(px, py, root_pts):
            put(img, px, py, PAL["soil"][0])
        else:
            lit = (16 - px) * 0.25 + (27 - py) * 0.8
            if lit > 1.2:
                put(img, px, py, PAL["soil"][3])
            elif lit > -0.3:
                put(img, px, py, PAL["soil"][2])
            else:
                put(img, px, py, PAL["soil"][1])

    # 3/4 mossy hummock cushions above roots
    moss_blobs = [
        (9.5, 24.8, 5.2, 2.7),
        (21.5, 24.8, 5.2, 2.7),
        (15.5, 23.6, 7.4, 2.9),
        (15.5, 25.2, 7.0, 2.4),
    ]
    moss_mask = set()
    for bx, by, brx, bry in moss_blobs:
        moss_mask |= fill_ellipse_mask(32, 32, bx, by, brx, bry)
    moss_mask = prune_isolated(moss_mask)

    for px, py in moss_mask:
        if is_border_4(px, py, moss_mask):
            put(img, px, py, PAL["moss"][0])
        else:
            # 3/4 top plane vs front face shading
            topness = (25.6 - py) * 1.1 + (15.5 - px) * 0.22
            tuft = ((px * 7 + py * 13) % 5 == 0)
            if topness > 2.4:
                col = PAL["moss"][5] if tuft or px < 15 else PAL["moss"][4]
            elif topness > 1.1:
                col = PAL["moss"][4] if tuft else PAL["moss"][3]
            elif topness > 0.0:
                col = PAL["moss"][2]
            else:
                col = PAL["moss"][1]
            put(img, px, py, col)


def draw_fiddlehead_shoot(img, p0, p1, cx, cy, r0, r1, theta0, dir_sign, turns):
    # Sample smooth C1 polyline: stalk Bezier + Archimedean spiral head
    pts = []
    n_stalk = 20
    p_join = (cx + r0 * math.cos(theta0), cy + r0 * math.sin(theta0))
    for i in range(n_stalk):
        u = i / n_stalk
        v = 1.0 - u
        x = v * v * p0[0] + 2 * v * u * p1[0] + u * u * p_join[0]
        y = v * v * p0[1] + 2 * v * u * p1[1] + u * u * p_join[1]
        r_tube = 2.05 - 0.15 * u
        pts.append((x, y, r_tube, -0.35 * (1.0 - u)))

    n_spiral = 56
    total_ang = turns * 2.0 * math.pi
    for i in range(n_spiral + 1):
        u = i / n_spiral
        ang = theta0 + dir_sign * u * total_ang
        rad = r0 + (r1 - r0) * (u ** 0.92)
        x = cx + rad * math.cos(ang)
        y = cy + rad * math.sin(ang)
        r_tube = 1.90 - 0.62 * u
        pts.append((x, y, r_tube, u * turns))

    # Precompute tangents, outward convex normals, and cumulative arc length
    arc = [0.0] * len(pts)
    normals = []
    for i in range(len(pts)):
        if i > 0:
            arc[i] = arc[i - 1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
        i0 = max(0, i - 1)
        i1 = min(len(pts) - 1, i + 1)
        tx = pts[i1][0] - pts[i0][0]
        ty = pts[i1][1] - pts[i0][1]
        tl = math.hypot(tx, ty) or 1.0
        tx, ty = tx / tl, ty / tl
        # Outward convex normal pointing toward the rose-pink outer scale spine
        normals.append((dir_sign * ty, -dir_sign * tx))

    w, h = img.size
    shoot_mask = set()
    best_seg = {}
    pixel_info = {}

    for py in range(h):
        for px in range(w):
            chosen_i = -1
            chosen_data = None
            for i, (sx, sy, rt, turn_pos) in enumerate(pts):
                dx, dy = px - sx, py - sy
                nx, ny = normals[i]
                # Project across tube toward outer scale spine
                raw_out = dx * nx + dy * ny
                # Overlapping sawtooth scale protrusion on outer spine
                scale_ext = 0.0
                if turn_pos < 0.88 and raw_out > 0.25:
                    phase = (arc[i] % 3.1) / 3.1
                    taper = 1.0 if turn_pos < 0.55 else max(0.0, (0.88 - turn_pos) / 0.33)
                    scale_ext = 0.72 * phase * taper
                eff_r = rt + scale_ext
                dist = math.hypot(dx, dy)
                if dist <= eff_r:
                    # Prefer inner coil turns when turns overlap, so spiral winds cleanly inward
                    if chosen_i == -1 or (i > chosen_i + 12) or (abs(i - chosen_i) <= 12 and dist < chosen_data[0]):
                        d_out = raw_out / max(0.8, eff_r)
                        chosen_i = i
                        chosen_data = (dist, eff_r, d_out, turn_pos, arc[i], dx / max(0.8, eff_r), dy / max(0.8, eff_r))

            if chosen_i != -1:
                shoot_mask.add((px, py))
                best_seg[(px, py)] = chosen_i
                pixel_info[(px, py)] = chosen_data

    shoot_mask = prune_isolated(shoot_mask)

    for px, py in shoot_mask:
        seg_i = best_seg[(px, py)]
        dist, eff_r, d_out, turn_pos, arc_len, ndx, ndy = pixel_info[(px, py)]

        # Determine if this pixel belongs to rose-pink outer scales vs lime-green inner coil
        if turn_pos < 0.0:
            scale_thresh = -0.05
        elif turn_pos < 0.65:
            scale_thresh = -0.05 + 0.42 * (turn_pos / 0.65)
        elif turn_pos < 0.92:
            scale_thresh = 0.37 + 0.55 * ((turn_pos - 0.65) / 0.27)
        else:
            scale_thresh = 99.0
        is_scale = d_out >= scale_thresh

        # 1px outer material-specific outline
        if is_border_4(px, py, shoot_mask):
            put(img, px, py, PAL["pink"][0] if is_scale else PAL["foliage"][0])
            continue

        # 1px crisp dark spiral crease where outer turn meets inner turn
        is_crease = any(
            (px + dx, py + dy) in best_seg and best_seg[(px + dx, py + dy)] > seg_i + 15
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        if is_crease:
            put(img, px, py, PAL["foliage"][0])
            continue

        # 3/4 top-left illumination across rounded tube + top plane bias
        light = -0.62 * ndx - 0.74 * ndy
        if is_scale:
            scale_phase = (arc_len % 3.1) / 3.1
            # Overlapping scale notch shadow
            if scale_phase < 0.24:
                col = PAL["pink"][1] if light < 0.25 else PAL["pink"][2]
            elif light > 0.48:
                col = PAL["pink"][5] if scale_phase > 0.65 else PAL["pink"][4]
            elif light > 0.12:
                col = PAL["pink"][4]
            elif light > -0.25:
                col = PAL["pink"][3]
            elif light > -0.55:
                col = PAL["pink"][2]
            else:
                col = PAL["pink"][1]
            put(img, px, py, col)
        else:
            # Vivid lime-green inner coil
            if light > 0.38 or (turn_pos > 1.35 and light > -0.05):
                col = PAL["foliage"][6]
            elif light > -0.05:
                col = PAL["foliage"][5]
            elif light > -0.40:
                col = PAL["foliage"][4]
            elif light > -0.70:
                col = PAL["foliage"][3]
            else:
                col = PAL["foliage"][2]
            put(img, px, py, col)


def build_fiddlehead_curls():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    draw_mossy_root_clump(img)

    # 1. Tall back-center shoot (top at y=2, clockwise curl)
    draw_fiddlehead_shoot(
        img,
        p0=(14.5, 23.2),
        p1=(11.0, 15.0),
        cx=15.5,
        cy=7.6,
        r0=4.4,
        r1=0.65,
        theta0=-math.pi,
        dir_sign=1.0,
        turns=1.82,
    )

    # 2. Medium right shoot (top at y=8, counter-clockwise inward curl)
    draw_fiddlehead_shoot(
        img,
        p0=(19.5, 23.8),
        p1=(26.8, 19.2),
        cx=23.0,
        cy=13.5,
        r0=4.0,
        r1=0.60,
        theta0=0.0,
        dir_sign=-1.0,
        turns=1.72,
    )

    # 3. Short front-left shoot (top at y=12, clockwise inward curl)
    draw_fiddlehead_shoot(
        img,
        p0=(11.2, 24.4),
        p1=(4.6, 21.2),
        cx=8.0,
        cy=16.8,
        r0=3.6,
        r1=0.58,
        theta0=-math.pi,
        dir_sign=1.0,
        turns=1.68,
    )

    # Small overlapping moss blades tucking the shoot bases into the mossy clump
    moss_tucks = [
        (10, 24, PAL["moss"][4]), (11, 25, PAL["moss"][3]), (12, 24, PAL["moss"][5]),
        (14, 23, PAL["moss"][4]), (15, 23, PAL["moss"][5]), (16, 23, PAL["moss"][3]),
        (19, 24, PAL["moss"][4]), (20, 24, PAL["moss"][3]), (21, 24, PAL["moss"][2]),
    ]
    for mx, my, mcol in moss_tucks:
        put(img, mx, my, mcol)

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-poppy-shower (32x48)
# ---------------------------------------------------------------------------
def draw_wooden_foot_tray(img):
    # Contact shadow under tray and left stalk root
    for x in range(7, 30):
        put(img, x, 45, PAL["ink"][0])
        if 8 <= x <= 28:
            put(img, x, 46, PAL["pavement"][0] if x in (8, 28) else PAL["ink"][0])
    for px, py in fill_ellipse_mask(32, 48, 4.8, 43.8, 3.2, 1.5):
        put(img, px, py, PAL["ink"][0])

    # Shallow wooden foot tray in strict 3/4 top-down orthographic RPG view
    # Top plane: x=7..29, y=33..40 (8px deep visible basin & rim)
    # Front wall + runner feet: y=41..45 (5px front elevation)
    for x in range(8, 29):
        put(img, x, 33, PAL["cedar"][1] if x < 19 else PAL["wood"][0])
        put(img, x, 44, PAL["wood"][0])

    for y in range(34, 44):
        put(img, 7, y, PAL["wood"][0])
        put(img, 29, y, PAL["wood"][0])

    # Runner feet at bottom corners (y=45)
    for fx in (8, 11, 25, 28):
        put(img, fx, 45, PAL["wood"][0])
    for fx in (9, 10):
        put(img, fx, 45, PAL["wood"][3])
        put(img, fx, 46, PAL["wood"][0])
    for fx in (26, 27):
        put(img, fx, 45, PAL["wood"][2])
        put(img, fx, 46, PAL["wood"][0])

    # Top plane wooden rim (back y=34, front y=40, left x=8, right x=28)
    for x in range(8, 29):
        if x <= 12:
            put(img, x, 34, PAL["cedar"][6] if x <= 10 else PAL["cedar"][5])
            put(img, x, 40, PAL["cedar"][5])
        elif x <= 23:
            put(img, x, 34, PAL["cedar"][4])
            put(img, x, 40, PAL["cedar"][4])
        else:
            put(img, x, 34, PAL["cedar"][3])
            put(img, x, 40, PAL["cedar"][3])

    for y in range(35, 40):
        put(img, 8, y, PAL["cedar"][5] if y <= 37 else PAL["cedar"][4])
        put(img, 28, y, PAL["cedar"][3] if y <= 36 else PAL["wood"][4])

    # Subtle plank seam ticks on rim
    put(img, 15, 34, PAL["cedar"][3])
    put(img, 22, 34, PAL["cedar"][2])
    put(img, 14, 40, PAL["cedar"][3])
    put(img, 21, 40, PAL["cedar"][2])

    # Recessed shallow basin walls (inner drop shadow on top/left from top-left light)
    for x in range(9, 28):
        put(img, x, 35, PAL["wood"][1] if x < 24 else PAL["wood"][2])
    for y in range(35, 40):
        put(img, 9, y, PAL["wood"][1])
        put(img, 27, y, PAL["wood"][3] if y >= 36 else PAL["wood"][2])

    # Slatted wooden foot-grate floor inside tray (x=10..26, y=36..39)
    groove_xs = {13, 17, 21, 25}
    for y in range(36, 40):
        for x in range(10, 27):
            if x in groove_xs:
                put(img, x, y, PAL["wood"][1])
            else:
                # Overhead soft shadow cast into center of tray by the poppy capsule above
                in_capsule_shadow = (14 <= x <= 22) and (37 <= y <= 39)
                if in_capsule_shadow:
                    col = PAL["wood"][2] if (16 <= x <= 20 and y == 38) else PAL["wood"][3]
                elif x <= 12:
                    col = PAL["cedar"][4] if y <= 37 else PAL["cedar"][3]
                elif x <= 20:
                    col = PAL["wood"][5]
                else:
                    col = PAL["wood"][4]
                put(img, x, y, col)

    # Front vertical plank face of tray (x=8..28, y=41..43)
    for x in range(8, 29):
        if x <= 15:
            put(img, x, 41, PAL["wood"][5])
            put(img, x, 42, PAL["wood"][4])
            put(img, x, 43, PAL["wood"][3])
        elif x <= 23:
            put(img, x, 41, PAL["wood"][4])
            put(img, x, 42, PAL["wood"][3])
            put(img, x, 43, PAL["wood"][2])
        else:
            put(img, x, 41, PAL["wood"][3])
            put(img, x, 42, PAL["wood"][2])
            put(img, x, 43, PAL["wood"][1])

    # Corner box-joint pegs & wood grain detail on front face
    for jx in (9, 27):
        put(img, jx, 41, PAL["wood"][1])
        put(img, jx, 43, PAL["wood"][1])
    for gx in range(13, 19):
        put(img, gx, 42, PAL["wood"][2])


def sample_catmull_rom(ctrl, samples_per_seg=18):
    pts = []
    ext = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for j in range(samples_per_seg):
            t = j / samples_per_seg
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (
                (2 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3
            )
            r = p1[2] + (p2[2] - p1[2]) * t
            pts.append((x, y, r))
    pts.append(ctrl[-1])
    return pts


def draw_clasping_leaf(img, poly_pts, bright=True):
    tmp = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(tmp)
    d.polygon(poly_pts, fill=255)
    mask = {(x, y) for y in range(img.height) for x in range(img.width) if tmp.getpixel((x, y)) > 0}
    mask = prune_isolated(mask)
    for px, py in mask:
        if is_border_4(px, py, mask):
            put(img, px, py, PAL["foliage"][0])
        else:
            lit = (6 - px) * 0.4 + (36 - py) * 0.35
            if bright:
                col = PAL["foliage"][4] if lit > 0.8 else (PAL["foliage"][3] if lit > -0.6 else PAL["foliage"][2])
            else:
                col = PAL["foliage"][3] if lit > 0.6 else (PAL["foliage"][2] if lit > -0.8 else PAL["foliage"][1])
            put(img, px, py, col)


def draw_bowed_stalk(img):
    ctrl = [
        (4.5, 42.5, 2.05),
        (4.2, 34.0, 1.85),
        (3.8, 23.0, 1.78),
        (4.4, 13.0, 1.72),
        (7.2, 6.2, 1.68),
        (12.2, 3.4, 1.65),
        (16.6, 4.4, 1.60),
        (18.0, 7.5, 1.55),
        (18.0, 10.4, 1.55),
    ]
    curve = sample_catmull_rom(ctrl, 20)
    w, h = img.size
    stalk_mask = set()
    stalk_light = {}

    for py in range(h):
        for px in range(w):
            best_d = 999.0
            best_l = 0.0
            for sx, sy, sr in curve:
                dx, dy = px - sx, py - sy
                d = math.hypot(dx, dy)
                if d <= sr and d < best_d:
                    best_d = d
                    best_l = (-0.65 * dx - 0.72 * dy) / max(0.7, sr)
            if best_d < 999.0:
                stalk_mask.add((px, py))
                stalk_light[(px, py)] = best_l

    stalk_mask = prune_isolated(stalk_mask)
    for px, py in stalk_mask:
        if is_border_4(px, py, stalk_mask):
            put(img, px, py, PAL["foliage"][0])
        else:
            lval = stalk_light[(px, py)]
            if lval > 0.45 and py < 16:
                col = PAL["foliage"][6]
            elif lval > 0.18:
                col = PAL["foliage"][5]
            elif lval > -0.18:
                col = PAL["foliage"][4]
            elif lval > -0.50:
                col = PAL["foliage"][3]
            else:
                col = PAL["foliage"][2]
            put(img, px, py, col)


def draw_poppy_capsule_and_crown(img):
    w, h = img.size
    # Broad globular poppy capsule centered at (18.0, 17.0) over the wooden tray
    cx, cy = 18.0, 17.0
    rx, ry = 7.7, 6.4

    cap_mask = set()
    for py in range(h):
        for px in range(w):
            dx = (px - cx) / rx
            dy = (py - cy) / ry
            # Slightly urn-shaped fullness with meridional poppy rib swell
            ang = math.atan2(dy, dx)
            rib_swell = 1.0 + 0.035 * math.cos((px - cx) * 1.65)
            if dx * dx + dy * dy <= rib_swell * rib_swell:
                cap_mask.add((px, py))

    cap_mask = prune_isolated(cap_mask)
    for px, py in cap_mask:
        if is_border_4(px, py, cap_mask):
            lit_edge = (px - cx) + (py - cy) < -1.0
            put(img, px, py, PAL["foliage"][0] if lit_edge else PAL["green"][0])
            continue

        nx = (px - cx) / rx
        ny = (py - cy) / ry
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))

        # Longitudinal ribs curving from top pole (18, 10.5) down toward front crown
        pole_t = max(0.35, 1.0 - max(0.0, (17.0 - py) * 0.07))
        meridian = (px - cx) / pole_t
        rib_wave = math.cos(meridian * 1.45)

        light = -0.55 * nx - 0.65 * ny + 0.52 * nz + 0.16 * rib_wave
        # Rib groove accent
        if rib_wave < -0.68 and ny > -0.65:
            col = PAL["green"][2] if light > 0.25 else PAL["green"][1]
        elif light > 0.72:
            col = PAL["midori"][6]
        elif light > 0.45:
            col = PAL["green"][4]
        elif light > 0.16:
            col = PAL["green"][3]
        elif light > -0.14:
            col = PAL["green"][2]
        elif light > -0.42:
            col = PAL["foliage"][2]
        else:
            col = PAL["green"][1]
        put(img, px, py, col)

    # Swollen green poppy torus/collar ring where bowed stalk holds top of capsule
    collar_mask = fill_ellipse_mask(w, h, 18.0, 10.2, 2.7, 1.4)
    for px, py in collar_mask:
        if is_border_4(px, py, collar_mask):
            put(img, px, py, PAL["foliage"][0])
        else:
            put(img, px, py, PAL["foliage"][5] if px <= 18 else PAL["foliage"][3])

    # Undercut cast shadow on lower capsule neck just behind flared violet crown
    for px, py in fill_ellipse_mask(w, h, 18.0, 22.4, 7.1, 3.8):
        if (px, py) in cap_mask and py <= 21:
            put(img, px, py, PAL["green"][0])

    # Perforated violet crown angled down toward the front (x=11..25, y=20..27)
    vcx, vcy = 18.0, 23.4
    vrx, vry = 6.8, 3.8
    crown_mask = set()
    for py in range(h):
        for px in range(w):
            dx = (px - vcx) / vrx
            dy = (py - vcy) / vry
            theta = math.atan2(dy, dx)
            # Subtle scalloped poppy stigmatic lobes around crown perimeter
            scallop = 1.0 + 0.055 * math.cos(theta * 8.0)
            if dx * dx + dy * dy <= scallop * scallop:
                crown_mask.add((px, py))

    crown_mask = prune_isolated(crown_mask)
    crown_outline = {p for p in crown_mask if is_border_4(p[0], p[1], crown_mask)}
    crown_interior = crown_mask - crown_outline
    crown_rim = {
        p for p in crown_interior
        if any((p[0] + dx, p[1] + dy) in crown_outline for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    }
    crown_plate = crown_interior - crown_rim

    # Crown outer outline (self-colored dark violet, showing 3D front-bottom lip)
    for px, py in crown_outline:
        if py >= 25 or px >= 23:
            put(img, px, py, PAL["ink"][0])
        elif py <= 21 and px <= 19:
            put(img, px, py, PAL["ink"][2])
        else:
            put(img, px, py, PAL["ink"][1])

    # Flared scalloped violet rim band
    for px, py in crown_rim:
        lit = (18.5 - px) * 0.5 + (23.5 - py) * 0.8
        if py >= 26:
            # 3D front-bottom rim thickness
            col = PAL["rooftile"][1] if px <= 19 else PAL["ink"][1]
        elif lit > 1.8:
            col = PAL["white"][2]
        elif lit > 0.4:
            col = PAL["navy"][5]
        elif lit > -1.2:
            col = PAL["navy"][4]
        else:
            col = PAL["ink"][2]
        put(img, px, py, col)

    # Angled downward-forward violet shower face with subtle stigmatic radial ridges
    for px, py in crown_plate:
        lit = (18.0 - px) * 0.35 + (23.4 - py) * 0.65
        ray = ((px + py) % 2 == 0)
        if lit > 0.9:
            col = PAL["navy"][5] if ray else PAL["white"][1]
        elif lit > -0.5:
            col = PAL["navy"][4] if ray else PAL["white"][0]
        else:
            col = PAL["concrete"][1]
        put(img, px, py, col)

    # Crisp isolated shower-head perforations across the angled violet crown face
    pores = [
        (14, 23),
        (16, 21),
        (18, 21),
        (20, 21),
        (22, 23),
        (20, 25),
        (18, 25),
        (16, 25),
        (18, 23),
    ]
    for hx, hy in pores:
        if (hx, hy) in crown_interior:
            put(img, hx, hy, PAL["ink"][0])
            # Crisp bottom-right pore lip highlight from top-left light
            if (hx + 1, hy) in crown_plate and (hx + 1, hy) not in pores:
                put(img, hx + 1, hy, PAL["navy"][5])


def build_poppy_shower():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # Back clasping poppy leaf behind stalk base
    draw_clasping_leaf(img, [(4, 35), (1, 30), (3, 27), (7, 30), (7, 35)], bright=False)

    # Shallow wooden foot tray on floor
    draw_wooden_foot_tray(img)

    # Bowed green stalk arching over the wooden foot tray
    draw_bowed_stalk(img)

    # Front clasping poppy leaf & root collar anchoring stalk beside tray
    draw_clasping_leaf(img, [(3, 43), (1, 38), (3, 35), (7, 38), (6, 43)], bright=True)
    put(img, 5, 43, PAL["foliage"][1])
    put(img, 4, 43, PAL["foliage"][2])

    # Broad poppy capsule & perforated violet crown angled down toward the front
    draw_poppy_capsule_and_crown(img)

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lunaria-patch", (32, 32), build_lunaria_patch),
        ("fa-fiddlehead-curls", (32, 32), build_fiddlehead_curls),
        ("fa-poppy-shower", (32, 48), build_poppy_shower),
    ]

    for sprite_id, expected_size, builder in sprites:
        sprite_img = builder()
        validate_sprite(sprite_img, expected_size)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()