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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


def put_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def draw_contact_shadow(img, cx, cy, rx, ry):
    w, h = img.size
    soil = PAL["soil"]
    ink = PAL["ink"]
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 <= 0.42:
                    put_px(img, x, y, ink[0])
                elif dx < -0.15 and dy < 0.0 and d2 < 0.78:
                    put_px(img, x, y, soil[1])
                else:
                    put_px(img, x, y, soil[0])


def stamp_core_with_outline(img, core_pixels, outline_map):
    """Paint 4-connected material outlines around core_pixels, then paint core_pixels."""
    w, h = img.size
    for (x, y), _ in core_pixels.items():
        out_col = outline_map[(x, y)] if isinstance(outline_map, dict) else outline_map
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in core_pixels:
                img.putpixel((nx, ny), out_col)
    for (x, y), col in core_pixels.items():
        if 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), col)


def quad_bezier(p0, p1, p2, t):
    u = 1.0 - t
    x = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
    y = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
    return x, y


def quad_bezier_tangent(p0, p1, p2, t):
    tx = 2.0 * (1.0 - t) * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
    ty = 2.0 * (1.0 - t) * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
    mag = math.hypot(tx, ty) or 1.0
    return tx / mag, ty / mag


def draw_strap_leaf(img, p0, p1, p2, hw_base, hw_mid, ramp, bright_shift=0, flat_fold=False):
    """Draw a curved 3/4 strap-shaped leaf with 4-connected centerline, volume shading, and ramp[0] outline."""
    w, h = img.size
    core = {}
    steps = 140
    prev_ix, prev_iy = None, None
    max_idx = len(ramp) - 1

    for i in range(steps + 1):
        t = i / steps
        cx, cy = quad_bezier(p0, p1, p2, t)
        tx, ty = quad_bezier_tangent(p0, p1, p2, t)
        # Normal pointing toward top-left / upper surface of arching blade
        nx, ny = -ty, tx
        if nx + ny > 0:
            nx, ny = -nx, -ny

        if t < 0.45:
            u = t / 0.45
            hw = hw_base + (hw_mid - hw_base) * math.sin(u * math.pi * 0.5)
        else:
            u = (t - 0.45) / 0.55
            hw = hw_mid * (1.0 - 0.82 * (u ** 1.25))

        # Top-plane arch lighting: crest of curve catches top-left sun, drooping tip darkens
        arch_light = 0.0
        if 0.15 <= t <= 0.65:
            arch_light = 0.85 * math.sin(((t - 0.15) / 0.50) * math.pi)
        elif t > 0.72:
            arch_light = -0.65 * ((t - 0.72) / 0.28)

        ix, iy = int(round(cx)), int(round(cy))
        center_shade = int(round(2.4 + arch_light + bright_shift))
        center_shade = max(1, min(max_idx, center_shade))

        if 0 <= ix < w and 0 <= iy < h:
            core[(ix, iy)] = ramp[center_shade]
            if prev_ix is not None and ix != prev_ix and iy != prev_iy:
                bridge = (ix, prev_iy)
                if 0 <= bridge[0] < w and 0 <= bridge[1] < h and bridge not in core:
                    core[bridge] = ramp[center_shade]
        prev_ix, prev_iy = ix, iy

        r_scan = int(math.ceil(hw)) + 1
        for py in range(iy - r_scan, iy + r_scan + 1):
            for px in range(ix - r_scan, ix + r_scan + 1):
                if not (0 <= px < w and 0 <= py < h):
                    continue
                dx, dy = px - cx, py - cy
                dist = math.hypot(dx, dy)
                if dist <= hw:
                    # Signed offset toward top-left normal
                    side = (dx * nx + dy * ny) / max(0.35, hw)
                    shade_f = 2.3 + arch_light + bright_shift + 1.15 * side
                    if flat_fold and abs(side) < 0.28 and 0.18 < t < 0.72:
                        # Subtle central V-channel fold characteristic of flat leek blades
                        shade_f -= 0.75
                    s_idx = max(1, min(max_idx, int(round(shade_f))))
                    core[(px, py)] = ramp[s_idx]

    stamp_core_with_outline(img, core, ramp[0])


def catmull_rom_point(p0, p1, p2, p3, t):
    t2 = t * t
    t3 = t2 * t
    x = 0.5 * (
        (2.0 * p1[0])
        + (-p0[0] + p2[0]) * t
        + (2.0 * p0[0] - 5.0 * p1[0] + 4.0 * p2[0] - p3[0]) * t2
        + (-p0[0] + 3.0 * p1[0] - 3.0 * p2[0] + p3[0]) * t3
    )
    y = 0.5 * (
        (2.0 * p1[1])
        + (-p0[1] + p2[1]) * t
        + (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * t2
        + (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * t3
    )
    return x, y


def sample_spline(pts, steps_per_seg=32):
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(len(pts) - 1):
        for s in range(steps_per_seg):
            t = s / steps_per_seg
            out.append(catmull_rom_point(ext[i], ext[i + 1], ext[i + 2], ext[i + 3], t))
    out.append(pts[-1])
    return out


def shade_tube_pixel(px, py, cx, cy, radius, ramp, top_loop_y):
    dx = px - cx
    dy = py - cy
    # Top-left directional light (-0.7, -0.7)
    light = (-0.72 * dx - 0.72 * dy) / max(0.45, radius)
    crest_bonus = 0.55 if cy <= top_loop_y + 1.4 else 0.0
    val = 3.6 + 1.55 * light + crest_bonus
    idx = max(2, min(len(ramp) - 1, int(round(val))))
    return ramp[idx]


def draw_corkscrew_scape(img, pts, cross_seg_range, radius, ramp):
    """Draw a looped garlic scape with an open hole and explicit 3D front-over-back crossing."""
    w, h = img.size
    samples = sample_spline(pts, steps_per_seg=36)
    top_loop_y = min(p[1] for p in samples)
    core = {}
    prev_ix, prev_iy = None, None

    for cx, cy in samples:
        ix, iy = int(round(cx)), int(round(cy))
        if 0 <= ix < w and 0 <= iy < h:
            col = shade_tube_pixel(ix, iy, cx, cy, radius, ramp, top_loop_y)
            core[(ix, iy)] = col
            if prev_ix is not None and ix != prev_ix and iy != prev_iy:
                bx, by = ix, prev_iy
                if 0 <= bx < w and 0 <= by < h and (bx, by) not in core:
                    core[(bx, by)] = col
        prev_ix, prev_iy = ix, iy

        r_scan = int(math.ceil(radius)) + 1
        for py in range(iy - r_scan, iy + r_scan + 1):
            for px in range(ix - r_scan, ix + r_scan + 1):
                if 0 <= px < w and 0 <= py < h:
                    if math.hypot(px - cx, py - cy) <= radius:
                        core[(px, py)] = shade_tube_pixel(px, py, cx, cy, radius, ramp, top_loop_y)

    stamp_core_with_outline(img, core, ramp[0])

    # Re-stamp the front crossing strand so its lateral outline cleanly crosses over the rising back stem
    i0 = int(cross_seg_range[0] * (len(samples) - 1))
    i1 = int(cross_seg_range[1] * (len(samples) - 1))
    front_core = {}
    for idx in range(i0, i1 + 1):
        cx, cy = samples[idx]
        ix, iy = int(round(cx)), int(round(cy))
        r_scan = int(math.ceil(radius)) + 1
        for py in range(iy - r_scan, iy + r_scan + 1):
            for px in range(ix - r_scan, ix + r_scan + 1):
                if 0 <= px < w and 0 <= py < h and math.hypot(px - cx, py - cy) <= radius:
                    front_core[(px, py)] = shade_tube_pixel(px, py, cx, cy, radius, ramp, top_loop_y)

    # Lateral-only outline along the middle of the crossing bridge (no end caps across the tube)
    mid_start = i0 + (i1 - i0) // 4
    mid_end = i1 - (i1 - i0) // 4
    mid_centers = samples[mid_start : mid_end + 1]
    for (x, y) in front_core:
        near_mid = any(math.hypot(x - mx, y - my) <= radius + 0.45 for mx, my in mid_centers)
        if not near_mid:
            continue
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in front_core:
                if (nx, ny) in core:
                    img.putpixel((nx, ny), ramp[0])

    for (x, y), col in front_core.items():
        img.putpixel((x, y), col)


def draw_scape_bud(img, base_x, base_y, tip_dir):
    """Draw a swollen pale pointed garlic-scape spathe bud ending in a sharp beak."""
    cream = PAL["cream"]
    midori = PAL["midori"]
    foliage = PAL["foliage"]
    bx = base_x
    by = base_y

    core = {
        # Swollen fusiform spathe body
        (bx, by): midori[6],
        (bx + 1, by): cream[3],
        (bx, by - 1): cream[5],
        (bx + 1, by - 1): cream[3],
        (bx, by - 2): cream[6],
        (bx + 1, by - 2): cream[4],
        # Tapering pointed beak
        (bx + (0 if tip_dir <= 0 else 1), by - 3): cream[6],
        (bx + (0 if tip_dir <= 0 else 1), by - 4): cream[5],
    }
    stamp_core_with_outline(img, core, cream[0])
    # Smooth green collar transition from scape neck into bud base
    put_px(img, bx, by + 1, foliage[5])
    put_px(img, bx + 1, by + 1, foliage[3])


def build_corkscrew_leek():
    """fa-garden-corkscrew-leek: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    teal = PAL["teal"]
    foliage = PAL["foliage"]
    midori = PAL["midori"]
    cream = PAL["cream"]

    # 1. Ground contact shadow
    draw_contact_shadow(img, 15.5, 28.4, 8.2, 2.0)

    # 2. Back-plane fan of flat blue-green leaves (3/4 upper rosette plane)
    draw_strap_leaf(img, (14.5, 24.0), (8.0, 18.8), (1.8, 16.5), 1.35, 1.55, teal, bright_shift=0.35, flat_fold=True)
    draw_strap_leaf(img, (16.5, 24.0), (23.0, 18.8), (29.2, 16.5), 1.35, 1.55, teal, bright_shift=-0.2, flat_fold=True)
    draw_strap_leaf(img, (15.0, 23.5), (11.5, 18.5), (7.5, 15.5), 1.25, 1.45, teal, bright_shift=0.5, flat_fold=True)
    draw_strap_leaf(img, (16.0, 23.5), (19.5, 18.5), (23.5, 15.5), 1.25, 1.45, teal, bright_shift=-0.1, flat_fold=True)

    # 3. Two thick green garlic scapes curling into open loops above the leaf fan
    left_pts = [
        (13.8, 22.5),
        (11.6, 17.0),
        (10.0, 11.5),
        (9.5, 6.6),
        (7.4, 3.8),
        (4.2, 3.8),
        (2.3, 6.5),
        (2.3, 9.8),
        (4.5, 12.5),
        (7.8, 12.5),
        (10.3, 10.8),
        (12.2, 8.4),
        (12.4, 6.6),
    ]
    right_pts = [
        (17.2, 22.8),
        (19.4, 17.5),
        (21.0, 12.5),
        (21.5, 7.6),
        (23.6, 4.8),
        (26.8, 4.8),
        (28.7, 7.5),
        (28.7, 10.8),
        (26.5, 13.5),
        (23.2, 13.5),
        (20.7, 11.8),
        (18.8, 9.4),
        (18.5, 7.6),
    ]
    draw_corkscrew_scape(img, left_pts, (0.72, 0.94), 0.76, foliage)
    draw_corkscrew_scape(img, right_pts, (0.72, 0.94), 0.76, foliage)

    # Pale pointed buds at scape tips
    draw_scape_bud(img, 12, 6, tip_dir=1)
    draw_scape_bud(img, 18, 7, tip_dir=0)

    # 4. Short clasping pale-green leek pseudostem sheath at center of fan
    sheath_core = {}
    for y in range(23, 28):
        for x in range(14, 18):
            if x == 14:
                sheath_core[(x, y)] = cream[5] if y >= 25 else midori[6]
            elif x == 15:
                sheath_core[(x, y)] = midori[6] if y >= 25 else midori[5]
            elif x == 16:
                sheath_core[(x, y)] = midori[5] if y >= 25 else midori[4]
            else:
                sheath_core[(x, y)] = midori[3]
    stamp_core_with_outline(img, sheath_core, teal[0])

    # 5. Front-arching flat blue-green leaves folding forward and downward in 3/4 view
    draw_strap_leaf(img, (14.2, 24.2), (6.8, 20.5), (1.2, 25.0), 1.35, 1.65, teal, bright_shift=0.45, flat_fold=True)
    draw_strap_leaf(img, (16.8, 24.2), (24.2, 20.5), (29.8, 25.0), 1.35, 1.65, teal, bright_shift=-0.25, flat_fold=True)
    draw_strap_leaf(img, (14.8, 24.8), (10.2, 22.2), (5.8, 29.0), 1.25, 1.55, teal, bright_shift=0.35, flat_fold=True)
    draw_strap_leaf(img, (16.2, 24.8), (20.8, 22.2), (25.2, 29.0), 1.25, 1.55, teal, bright_shift=-0.2, flat_fold=True)
    draw_strap_leaf(img, (15.5, 25.0), (15.2, 23.6), (14.8, 29.2), 1.15, 1.35, teal, bright_shift=0.2, flat_fold=False)

    return img


def draw_striped_gooseberry(img, x0, y0, shaded_twin=False):
    """Draw a 5x7 plump pale-green gooseberry with longitudinal pale stripes and dark calyx tip."""
    moss = PAL["moss"]
    midori = PAL["midori"]
    foliage = PAL["foliage"]
    cream = PAL["cream"]
    wood = PAL["wood"]

    if not shaded_twin:
        rows = [
            # dy = 0: rounded top outline
            [(1, moss[0]), (2, moss[0]), (3, moss[0])],
            # dy = 1..5: [outline, pale stripe 1, green flesh band, pale stripe 2, outline]
            [(0, moss[0]), (1, cream[5]), (2, foliage[5]), (3, midori[6]), (4, moss[0])],
            [(0, moss[0]), (1, cream[6]), (2, foliage[5]), (3, midori[7]), (4, moss[0])],
            [(0, moss[0]), (1, midori[7]), (2, moss[4]), (3, moss[5]), (4, moss[0])],
            [(0, moss[0]), (1, midori[6]), (2, moss[3]), (3, midori[5]), (4, moss[0])],
            [(0, moss[0]), (1, midori[5]), (2, moss[2]), (3, moss[3]), (4, moss[0])],
            # dy = 6: bottom outline + dried brown calyx remnant
            [(1, moss[0]), (2, wood[1]), (3, moss[0])],
        ]
    else:
        rows = [
            [(1, moss[0]), (2, moss[0]), (3, moss[0])],
            [(0, moss[0]), (1, midori[7]), (2, moss[4]), (3, midori[5]), (4, moss[0])],
            [(0, moss[0]), (1, cream[5]), (2, moss[4]), (3, moss[5]), (4, moss[0])],
            [(0, moss[0]), (1, midori[6]), (2, moss[3]), (3, midori[5]), (4, moss[0])],
            [(0, moss[0]), (1, midori[5]), (2, moss[2]), (3, moss[3]), (4, moss[0])],
            [(0, moss[0]), (1, moss[3]), (2, moss[1]), (3, moss[2]), (4, moss[0])],
            [(1, moss[0]), (2, wood[0]), (3, moss[0])],
        ]

    for dy, cols in enumerate(rows):
        for dx, col in cols:
            put_px(img, x0 + dx, y0 + dy, col)


def build_gooseberry_standard():
    """fa-garden-gooseberry-standard: 32x48 px."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wood = PAL["wood"]
    foliage = PAL["foliage"]
    moss = PAL["moss"]

    # 1. Ground contact shadow
    draw_contact_shadow(img, 15.5, 44.3, 7.6, 2.0)

    # 2. Recessed dark canopy underside behind upper fork tips
    underside_core = {}
    for y in range(20, 25):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.8
            dy = (y - 21.8) / 2.6
            if dx * dx + dy * dy <= 1.0:
                underside_core[(x, y)] = foliage[1]
    stamp_core_with_outline(img, underside_core, foliage[0])

    # 3. Short bare wooden trunk forking clearly beneath the flat crown
    trunk_core = {}
    # Root flare & upright trunk (y = 34..44)
    for y in range(34, 45):
        x_left = 13 if y >= 43 else 14
        x_right = 18 if y >= 43 else 17
        for x in range(x_left, x_right + 1):
            rel = (x - x_left) / max(1, (x_right - x_left))
            if rel < 0.28:
                col = wood[6] if (37 <= y <= 40 and x == 14) else wood[5]
            elif rel < 0.55:
                col = wood[3] if y == 39 else wood[4]
            elif rel < 0.80:
                col = wood[3] if y < 42 else wood[2]
            else:
                col = wood[1]
            trunk_core[(x, y)] = col

    # Y-fork branches spreading out beneath the crown (y = 25..34), leaving open V-gap in center
    steps = 40
    for i in range(steps + 1):
        t = i / steps
        # Left fork limb: (14.4, 34.2) -> (8.2, 25.0)
        lx = 14.4 + (8.2 - 14.4) * t
        ly = 34.2 + (25.0 - 34.2) * t
        for py in range(int(ly) - 2, int(ly) + 3):
            for px in range(int(lx) - 2, int(lx) + 3):
                if math.hypot(px - lx, py - ly) <= 1.05:
                    under_shade = -1 if py <= 27 else 0
                    if px <= lx:
                        s = max(2, 4 + under_shade)
                    else:
                        s = max(1, 2 + under_shade)
                    trunk_core[(px, py)] = wood[s]

        # Right fork limb: (16.6, 34.2) -> (22.8, 25.0)
        rx = 16.6 + (22.8 - 16.6) * t
        ry = 34.2 + (25.0 - 34.2) * t
        for py in range(int(ry) - 2, int(ry) + 3):
            for px in range(int(rx) - 2, int(rx) + 3):
                if math.hypot(px - rx, py - ry) <= 1.05:
                    under_shade = -1 if py <= 27 else 0
                    if px <= rx:
                        s = max(2, 3 + under_shade)
                    else:
                        s = max(1, 1 + under_shade)
                    trunk_core[(px, py)] = wood[s]

    stamp_core_with_outline(img, trunk_core, wood[0])

    # 4. Flat crown of leaves in 3/4 top-down perspective (broad sunlit top plane + scalloped front rim)
    crown_core = {}
    perimeter_lobes = [
        (4.2, 12.0, 2.4), (3.4, 15.0, 2.3), (6.2, 17.0, 2.5), (10.5, 18.0, 2.5),
        (15.5, 18.4, 2.6), (20.5, 18.0, 2.5), (24.8, 17.0, 2.5), (27.6, 15.0, 2.3),
        (26.8, 12.0, 2.4), (25.0, 8.4, 2.4), (21.0, 6.2, 2.5), (15.5, 5.4, 2.6),
        (10.0, 6.2, 2.5), (6.0, 8.4, 2.4),
    ]

    for y in range(3, 21):
        for x in range(1, 31):
            in_top = ((x - 15.5) / 12.8) ** 2 + ((y - 10.4) / 5.8) ** 2 <= 1.0
            in_front = ((x - 15.5) / 13.4) ** 2 + ((y - 13.8) / 5.6) ** 2 <= 1.0
            in_lobe = any(math.hypot(x - lx, y - ly) <= lr for lx, ly, lr in perimeter_lobes)
            if not (in_top or in_front or in_lobe):
                continue

            # Curved 3/4 boundary between flat top plane (y=3..16) and vertical front rim (y=16..20)
            rim_split_y = 14.6 + 2.3 * max(0.0, 1.0 - ((x - 15.5) / 13.5) ** 2)
            if y >= rim_split_y:
                # Front face of crown showing foliage thickness and depth
                if x < 10:
                    col = foliage[3] if (x + y) % 3 == 0 else foliage[2]
                elif x < 21:
                    col = foliage[2] if (x + y) % 2 == 0 else foliage[1]
                else:
                    col = foliage[1]
                if y >= rim_split_y + 2.2:
                    col = foliage[1]
            else:
                # Broad sunlit flat top plane of crown
                bias = (-0.65 * (x - 15.5) / 13.0) + (-0.55 * (y - 10.0) / 6.0)
                if bias > 0.32:
                    col = foliage[5]
                elif bias > -0.15:
                    col = foliage[4]
                else:
                    col = foliage[3]
            crown_core[(x, y)] = col

    # Add sculpted leaf-cluster tufts & highlights across the flat top plane and front scallops
    top_tufts = [
        (7, 7, True), (12, 6, True), (17, 6, True), (22, 8, False),
        (5, 11, True), (10, 10, True), (15, 9, True), (20, 11, False), (25, 11, False),
        (8, 14, True), (14, 13, True), (19, 14, False), (24, 14, False),
    ]
    for tx, ty, bright in top_tufts:
        hi = foliage[6] if bright else foliage[5]
        mid = foliage[5] if bright else foliage[4]
        sh = foliage[3] if bright else foliage[2]
        for dx, dy, c in (
            (-1, 0, hi), (0, -1, hi), (0, 0, mid), (1, 0, mid),
            (-1, 1, mid), (0, 1, sh), (1, 1, sh),
        ):
            if (tx + dx, ty + dy) in crown_core:
                crown_core[(tx + dx, ty + dy)] = c

    # Front rim leaf lobes & dark tuck notches
    for notch_x in (6, 11, 16, 21, 25):
        ny = int(round(16.2 + 2.0 * max(0.0, 1.0 - ((notch_x - 15.5) / 13.5) ** 2)))
        if (notch_x, ny) in crown_core:
            crown_core[(notch_x, ny)] = foliage[1]
        if (notch_x - 2, ny - 1) in crown_core:
            crown_core[(notch_x - 2, ny - 1)] = foliage[3]

    stamp_core_with_outline(img, crown_core, foliage[0])

    # 5. Three large pairs of pale green striped gooseberries hanging along the lower edge
    # Left pair (x = 1..9, y = 19..26)
    put_px(img, 4, 18, moss[3])
    put_px(img, 6, 19, moss[2])
    draw_striped_gooseberry(img, 5, 20, shaded_twin=True)
    draw_striped_gooseberry(img, 1, 19, shaded_twin=False)

    # Center-front pair (x = 12..20, y = 21..27) hanging right above the open V-fork
    put_px(img, 15, 20, moss[3])
    put_px(img, 17, 20, moss[2])
    draw_striped_gooseberry(img, 16, 21, shaded_twin=True)
    draw_striped_gooseberry(img, 12, 21, shaded_twin=False)

    # Right pair (x = 22..30, y = 19..26)
    put_px(img, 25, 18, moss[3])
    put_px(img, 27, 19, moss[2])
    draw_striped_gooseberry(img, 26, 20, shaded_twin=True)
    draw_striped_gooseberry(img, 22, 19, shaded_twin=False)

    # Small overhanging leaf tips kissing the upper berry stems along the crown's lower rim
    for lx, ly, c in (
        (4, 18, foliage[3]), (5, 18, foliage[2]), (5, 19, foliage[0]),
        (15, 19, foliage[3]), (16, 19, foliage[2]), (16, 20, foliage[0]),
        (25, 18, foliage[2]), (26, 18, foliage[1]), (26, 19, foliage[0]),
    ):
        put_px(img, lx, ly, c)

    return img


def draw_poker_spike(img, cx, y_top, max_core_w, height):
    """Draw a thick Red Hot Poker flower spike tapering from an orange tip to a yellow base."""
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    red = PAL["red"]

    core = {}
    outlines = {}

    for dy in range(1, height - 1):
        # Club/torch profile: pointed conical orange tip, thick upper-mid flare, tapering down to yellow base
        if dy == 1:
            cw = 1 if max_core_w <= 5 else 2
        elif dy == 2:
            cw = 3 if max_core_w <= 5 else 4
        elif 3 <= dy <= 6:
            cw = max_core_w
        elif dy == 7:
            cw = max_core_w
        elif dy in (8, 9):
            cw = max(3, max_core_w - 1)
        elif dy in (10, 11):
            cw = max(3, max_core_w - 2)
        else:
            cw = 2

        x_start = int(round(cx - cw / 2.0))
        y = y_top + dy

        for i in range(cw):
            x = x_start + i
            rel_x = (i / max(1, cw - 1)) if cw > 1 else 0.3
            # 3/4 downward-curved ring offset across the cylinder front
            center_dist = abs(rel_x - 0.5) * 2.0
            eff_dy = dy - (0.85 if center_dist < 0.55 else 0.0)
            floret_bump = (x + dy) % 2

            if eff_dy < 5.6 or (eff_dy < 6.6 and floret_bump == 0):
                # Orange upper tip & body
                outlines[(x, y)] = orange[0]
                if dy <= 2 and rel_x < 0.55:
                    col = orange[5]
                elif rel_x < 0.25:
                    col = orange[5] if (dy <= 4 or floret_bump == 0) else orange[4]
                elif rel_x < 0.52:
                    if dy in (2, 3) and floret_bump == 1:
                        col = red[4]
                    else:
                        col = orange[4] if floret_bump == 0 else orange[3]
                elif rel_x < 0.78:
                    col = orange[3] if floret_bump == 0 else orange[2]
                else:
                    col = orange[2] if dy <= 3 else orange[1]
            else:
                # Yellow lower base
                outlines[(x, y)] = yellow[0]
                if rel_x < 0.25:
                    col = yellow[5] if floret_bump == 0 else yellow[4]
                elif rel_x < 0.55:
                    col = yellow[4] if floret_bump == 0 else yellow[3]
                elif rel_x < 0.80:
                    col = yellow[3] if floret_bump == 0 else yellow[2]
                else:
                    col = yellow[1] if dy >= 10 else yellow[2]

            core[(x, y)] = col

    stamp_core_with_outline(img, core, outlines)


def draw_stalk(img, x0, y0, x1, y1):
    foliage = PAL["foliage"]
    core = {}
    steps = 24
    for i in range(steps + 1):
        t = i / steps
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        ix, iy = int(round(x)), int(round(y))
        core[(ix, iy)] = foliage[4]
        core[(ix + 1, iy)] = foliage[2]
    stamp_core_with_outline(img, core, foliage[0])


def build_red_hot_poker():
    """fa-garden-red-hot-poker: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    green = PAL["green"]

    # 1. Ground contact shadow
    draw_contact_shadow(img, 15.5, 28.5, 9.2, 1.9)

    # 2. Back/top plane of low dark strap-shaped leaf fountain (3/4 upper rosette bowl)
    draw_strap_leaf(img, (14.5, 23.5), (9.0, 17.8), (3.5, 17.5), 1.15, 1.30, green, bright_shift=0.1)
    draw_strap_leaf(img, (16.5, 23.5), (22.0, 17.8), (27.5, 17.5), 1.15, 1.30, green, bright_shift=-0.35)
    draw_strap_leaf(img, (15.0, 23.0), (11.8, 17.2), (8.8, 15.8), 1.10, 1.25, green, bright_shift=0.2)
    draw_strap_leaf(img, (16.0, 23.0), (19.2, 17.2), (22.2, 15.8), 1.10, 1.25, green, bright_shift=-0.25)

    # 3. Upright flower stalks rising from a 3/4 triangle inside the leaf fountain
    draw_stalk(img, 15.0, 21.5, 15.0, 13.0)
    draw_stalk(img, 9.5, 22.5, 5.8, 15.0)
    draw_stalk(img, 20.5, 22.5, 24.5, 16.0)

    # 4. Mid & front arching dark strap-shaped leaves forming a low drooping fountain
    draw_strap_leaf(img, (14.2, 23.8), (6.5, 18.6), (1.2, 24.8), 1.20, 1.40, green, bright_shift=0.25)
    draw_strap_leaf(img, (16.8, 23.8), (24.5, 18.6), (29.8, 24.8), 1.20, 1.40, green, bright_shift=-0.35)
    draw_strap_leaf(img, (14.5, 24.2), (7.2, 20.8), (2.2, 28.2), 1.20, 1.45, green, bright_shift=0.15)
    draw_strap_leaf(img, (16.5, 24.2), (23.8, 20.8), (28.8, 28.2), 1.20, 1.45, green, bright_shift=-0.4)
    draw_strap_leaf(img, (15.0, 24.5), (10.2, 21.8), (6.2, 29.5), 1.15, 1.40, green, bright_shift=0.25)
    draw_strap_leaf(img, (16.0, 24.5), (20.8, 21.8), (24.8, 29.5), 1.15, 1.40, green, bright_shift=-0.3)
    draw_strap_leaf(img, (15.3, 24.8), (13.0, 22.6), (11.2, 29.5), 1.10, 1.30, green, bright_shift=0.2)
    draw_strap_leaf(img, (15.8, 24.8), (18.2, 22.8), (19.8, 29.5), 1.10, 1.30, green, bright_shift=-0.2)

    # 5. Three thick flower spikes tapering from orange tips to yellow bases
    draw_poker_spike(img, cx=15.5, y_top=1, max_core_w=6, height=14)
    draw_poker_spike(img, cx=6.0, y_top=3, max_core_w=5, height=14)
    draw_poker_spike(img, cx=25.0, y_top=4, max_core_w=5, height=14)

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGBS:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) not in palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-corkscrew-leek", (32, 32), build_corkscrew_leek),
        ("fa-garden-gooseberry-standard", (32, 48), build_gooseberry_standard),
        ("fa-garden-red-hot-poker", (32, 32), build_red_hot_poker),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, sprite_id, expected_size)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()