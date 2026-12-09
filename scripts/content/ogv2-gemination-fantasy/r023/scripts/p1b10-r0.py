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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE = {k: [hex_to_rgb(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {rgb for ramp in PALETTE.values() for rgb in ramp}


def rgba(ramp_name, idx):
    ramp = PALETTE[ramp_name]
    idx = max(0, min(len(ramp) - 1, idx))
    r, g, b = ramp[idx]
    return (r, g, b, 255)


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def is_boundary(mask_set, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask_set:
            return True
    return False


def draw_contact_shadow(img, cx, cy, rx, ry, extra_blobs=()):
    draw = ImageDraw.Draw(img)
    outer = [
        int(round(cx - rx)),
        int(round(cy - ry)),
        int(round(cx + rx)),
        int(round(cy + ry)),
    ]
    inner = [
        int(round(cx - rx * 0.68)),
        int(round(cy - ry * 0.68)),
        int(round(cx + rx * 0.68)),
        int(round(cy + ry * 0.68)),
    ]
    draw.ellipse(outer, fill=rgba("soil", 0))
    for bx0, by0, bx1, by1 in extra_blobs:
        draw.ellipse([bx0, by0, bx1, by1], fill=rgba("soil", 0))
    draw.ellipse(inner, fill=rgba("ink", 0))


def sample_quad_bezier(p0, p1, p2, steps=90):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        tlen = math.hypot(tx, ty) or 1.0
        pts.append((t, bx, by, tx / tlen, ty / tlen))
    return pts


def draw_bezier_leaf(
    img,
    p0,
    p1,
    p2,
    w_base,
    w_mid,
    ramp_colors,
    light_shift=0.0,
    vein_highlight=True,
):
    """
    Draws a curved 3/4 leaf with material self-outline (ramp_colors[0])
    and top-left lighting across ramp_colors[1..N-1].
    """
    samples = sample_quad_bezier(p0, p1, p2, steps=96)
    mask = {}
    sun_x, sun_y = -0.58, -0.81

    for y in range(img.height):
        for x in range(img.width):
            px, py = x + 0.5, y + 0.5
            best_d = 999.0
            best_info = None
            for t, bx, by, ux, uy in samples:
                d = math.hypot(px - bx, py - by)
                if d < best_d:
                    best_d = d
                    best_info = (t, bx, by, ux, uy)
            t, bx, by, ux, uy = best_info
            # Smooth leaf blade profile tapering sharply to tip
            arch = math.sin(math.pi * min(1.0, 0.14 + 0.86 * t)) ** 0.72
            hw = (1.0 - t) * w_base * 0.45 + arch * w_mid * (1.0 - 0.55 * (t ** 1.6))
            if t > 0.88:
                hw = max(0.42, hw * (1.0 - (t - 0.88) / 0.14))
            if best_d <= hw:
                # Pick normal pointing toward top-left sun
                n1x, n1y = -uy, ux
                if n1x * sun_x + n1y * sun_y < 0:
                    n1x, n1y = uy, -ux
                lit_side = ((px - bx) * n1x + (py - by) * n1y) / max(hw, 0.5)
                mask[(x, y)] = (t, best_d / max(hw, 0.5), lit_side)

    # Guarantee sharp connected tip pixel via explicit line pixels near tip
    tip_layer = Image.new("L", (img.width, img.height), 0)
    tdraw = ImageDraw.Draw(tip_layer)
    _, qx, qy, _, _ = samples[int(len(samples) * 0.82)]
    tdraw.line(
        [(int(round(qx)), int(round(qy))), (int(round(p2[0])), int(round(p2[1])))]
        ,
        fill=255,
    )
    for y in range(img.height):
        for x in range(img.width):
            if tip_layer.getpixel((x, y)) > 0 and (x, y) not in mask:
                mask[(x, y)] = (0.96, 0.0, 0.2)

    mask_coords = set(mask.keys())
    n_shades = len(ramp_colors) - 1  # shades 1..n_shades

    for (x, y), (t, rel_d, lit_side) in mask.items():
        if is_boundary(mask_coords, x, y):
            put_px(img, x, y, ramp_colors[0])
            continue
        global_l = (15.5 - x) * 0.025 + (15.5 - y) * 0.025
        val = 0.50 + 0.34 * lit_side + global_l + light_shift - 0.08 * t
        if vein_highlight and rel_d < 0.24 and 0.15 < t < 0.82:
            val += 0.22
        idx = 1 + int(round(val * (n_shades - 1)))
        idx = max(1, min(n_shades, idx))
        put_px(img, x, y, ramp_colors[idx])


def make_pineapple_rosette():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Opaque contact shadow under wide rosette
    draw_contact_shadow(
        img,
        cx=15.5,
        cy=26.8,
        rx=11.5,
        ry=3.2,
        extra_blobs=[(2, 23, 7, 26), (24, 23, 29, 26)],
    )

    foliage_ramp = [rgba("foliage", i) for i in range(7)]
    cool_leaf_ramp = [
        rgba("green", 0),
        rgba("green", 1),
        rgba("green", 2),
        rgba("foliage", 3),
        rgba("foliage", 4),
        rgba("foliage", 5),
    ]

    # 2. Back & side leaves of the wide green rosette
    back_leaves = [
        ((12.5, 20.5), (7.0, 14.0), (2.0, 12.0), 1.8, 2.2, cool_leaf_ramp, 0.06),
        ((18.5, 20.5), (24.0, 14.0), (29.0, 12.0), 1.8, 2.2, cool_leaf_ramp, -0.14),
        ((11.5, 21.5), (5.5, 16.5), (1.0, 17.0), 2.0, 2.5, foliage_ramp, 0.10),
        ((19.5, 21.5), (25.5, 16.5), (30.0, 17.0), 2.0, 2.5, foliage_ramp, -0.14),
        ((11.5, 22.8), (5.5, 20.2), (1.0, 23.0), 2.2, 2.7, foliage_ramp, 0.08),
        ((19.5, 22.8), (25.5, 20.2), (30.0, 23.0), 2.2, 2.7, foliage_ramp, -0.16),
    ]
    for p0, p1, p2, wb, wm, rmp, ls in back_leaves:
        draw_bezier_leaf(img, p0, p1, p2, wb, wm, rmp, light_shift=ls)

    # 3. Golden diamond-scaled pineapple body (3/4 cylinder-barrel)
    body_mask = set()
    cx, cy = 15.5, 17.0
    rx, ry = 6.5, 7.2
    for y in range(9, 25):
        for x in range(8, 24):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            # Slightly squarer barrel shoulder for lush 3/4 top volume
            dist = (dx * dx) ** 1.05 + (dy * dy) ** 1.10
            if dist <= 1.0:
                body_mask.add((x, y))

    for (x, y) in body_mask:
        if is_boundary(body_mask, x, y):
            if (x - cx) + (y - cy) < 0.5:
                put_px(img, x, y, rgba("yellow", 0))
            else:
                put_px(img, x, y, rgba("orange", 0))
            continue

        illum = (15.2 - x) * 0.11 + (16.2 - y) * 0.08
        # Top plane curve near crown base catches extra overhead light
        if y <= 12:
            illum += 0.22

        u = x - 9
        v = y - 10
        a = (u + v) % 4
        b = (u - v + 32) % 4

        if a == 0 or b == 0:
            # Diagonal scale crevices
            if illum > 0.32:
                col = rgba("yellow", 2)
            elif illum > -0.32:
                col = rgba("orange", 2)
            else:
                col = rgba("orange", 1)
        elif a == 1:
            # Upper-left lit facet of each diamond scale
            if illum > 0.20:
                col = rgba("yellow", 5)
            elif illum > -0.35:
                col = rgba("yellow", 4)
            else:
                col = rgba("orange", 4)
        elif a == 2 and b == 2:
            # Raised central bract eye of each diamond scale
            if illum > 0.25:
                col = rgba("orange", 4)
            elif illum > -0.30:
                col = rgba("yellow", 3)
            else:
                col = rgba("orange", 3)
        else:
            # Lower-right bevel of each diamond scale
            if illum > 0.22:
                col = rgba("yellow", 4)
            elif illum > -0.35:
                col = rgba("orange", 3)
            else:
                col = rgba("orange", 2)
        put_px(img, x, y, col)

    # 4. Front leaves of wide rosette cradling bottom of pineapple in 3/4 view
    front_leaves = [
        ((12.5, 23.0), (7.5, 24.5), (3.0, 28.0), 2.0, 2.5, foliage_ramp, 0.06),
        ((18.5, 23.0), (23.5, 24.5), (28.0, 28.0), 2.0, 2.5, foliage_ramp, -0.14),
        ((14.2, 23.2), (11.8, 26.2), (9.0, 30.0), 1.9, 2.3, cool_leaf_ramp, 0.04),
        ((16.8, 23.2), (19.2, 26.2), (22.0, 30.0), 1.9, 2.3, cool_leaf_ramp, -0.10),
        ((15.5, 22.8), (15.5, 26.0), (15.5, 30.0), 1.8, 2.2, foliage_ramp, 0.02),
    ]
    for p0, p1, p2, wb, wm, rmp, ls in front_leaves:
        draw_bezier_leaf(img, p0, p1, p2, wb, wm, rmp, light_shift=ls)

    # 5. Smaller pointed crown above golden pineapple body (3/4 top whorl visible)
    crown_leaves = [
        ((14.5, 9.2), (12.5, 4.8), (11.0, 2.0), 1.6, 1.9, foliage_ramp, 0.12),
        ((16.5, 9.2), (18.5, 4.8), (20.0, 2.0), 1.6, 1.9, foliage_ramp, -0.08),
        ((15.5, 9.0), (15.3, 4.5), (15.0, 1.0), 1.7, 2.0, foliage_ramp, 0.14),
        ((14.0, 9.8), (11.2, 6.8), (9.0, 6.0), 1.6, 1.9, foliage_ramp, 0.10),
        ((17.0, 9.8), (19.8, 6.8), (22.0, 6.0), 1.6, 1.9, foliage_ramp, -0.10),
        ((14.2, 10.3), (11.8, 10.2), (10.0, 11.0), 1.5, 1.8, foliage_ramp, 0.08),
        ((16.8, 10.3), (19.2, 10.2), (21.0, 11.0), 1.5, 1.8, foliage_ramp, -0.10),
        ((15.5, 10.2), (15.5, 11.6), (15.5, 13.0), 1.5, 1.7, foliage_ramp, 0.04),
    ]
    for p0, p1, p2, wb, wm, rmp, ls in crown_leaves:
        draw_bezier_leaf(
            img, p0, p1, p2, wb, wm, rmp, light_shift=ls, vein_highlight=False
        )

    # Accent inner 3/4 rosette whorl of crown
    put_px(img, 15, 8, rgba("foliage", 2))
    put_px(img, 16, 8, rgba("foliage", 1))
    put_px(img, 14, 7, rgba("foliage", 5))
    put_px(img, 15, 4, rgba("foliage", 6))

    return img


def draw_okra_pod(img, bx, by, tx, ty, half_w, light_bias=0.0):
    """Draws a chunky pentagonal ridged green okra pod pointing upward."""
    ax, ay = tx - bx, ty - by
    alen = math.hypot(ax, ay)
    ux, uy = ax / alen, ay / alen
    # Perpendicular right-pointing normal
    nx, ny = -uy, ux
    if nx < 0:
        nx, ny = -nx, -ny

    pod_mask = {}
    for y in range(img.height):
        for x in range(img.width):
            px, py = x + 0.5 - bx, y + 0.5 - by
            proj = (px * ux + py * uy) / alen
            if -0.04 <= proj <= 1.02:
                t = max(0.0, min(1.0, proj))
                if t < 0.12:
                    rw = half_w * (0.82 + 0.18 * (t / 0.12))
                elif t < 0.68:
                    rw = half_w * (1.0 - 0.10 * ((t - 0.12) / 0.56))
                else:
                    k = (t - 0.68) / 0.32
                    rw = half_w * 0.90 * (1.0 - 0.84 * (k ** 1.25))
                perp = px * nx + py * ny
                if abs(perp) <= rw:
                    pod_mask[(x, y)] = (t, perp / max(rw, 0.45))

    coords = set(pod_mask.keys())
    for (x, y), (t, s) in pod_mask.items():
        if is_boundary(coords, x, y):
            put_px(img, x, y, rgba("foliage", 0))
            continue

        # Base calyx collar
        if t <= 0.13:
            if s < -0.2:
                put_px(img, x, y, rgba("moss", 4))
            elif s < 0.3:
                put_px(img, x, y, rgba("moss", 3))
            else:
                put_px(img, x, y, rgba("moss", 2))
            continue

        # Tapered 3/4 pyramidal tip catching overhead-left light
        if t >= 0.78:
            if s < -0.15:
                put_px(img, x, y, rgba("foliage", 6))
            elif s < 0.30:
                put_px(img, x, y, rgba("foliage", 4))
            else:
                put_px(img, x, y, rgba("foliage", 2))
            continue

        # Chunky 3-ribbed body with 2 longitudinal grooves & seed highlights
        rib_bump = ((int(round(t * alen))) % 3 == 1)
        if s < -0.38:
            idx = 6 if (t > 0.35 and light_bias >= -0.05) else 5
            col = rgba("foliage", idx)
        elif s < -0.18:
            col = rgba("foliage", 2 if light_bias < 0 else 3)
        elif s <= 0.20:
            if s <= 0.0 and rib_bump:
                col = rgba("moss", 5) if light_bias >= 0 else rgba("foliage", 5)
            elif s <= 0.02:
                col = rgba("foliage", 5 if light_bias >= -0.05 else 4)
            else:
                col = rgba("foliage", 4 if light_bias >= 0 else 3)
        elif s <= 0.44:
            col = rgba("foliage", 2 if light_bias >= 0 else 1)
        else:
            col = rgba("foliage", 1 if s > 0.7 else 2)
        put_px(img, x, y, col)


def draw_okra_flower(img, cx, cy):
    """Draws a 3/4 top-down 5-petaled pale yellow okra blossom with dark throat."""
    flower_mask = {}
    petal_angles = [-2.20, -0.94, 3.00, 0.14, 1.57]

    for y in range(9, 22):
        for x in range(8, 24):
            dx = (x + 0.5 - cx) / 6.3
            dy = (y + 0.5 - cy) / 4.9
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # 5 broad overlapping rounded petals
            lobe = max(math.cos(ang - a) for a in petal_angles)
            max_r = 0.64 + 0.38 * (max(0.0, lobe) ** 0.65)
            if r <= max_r:
                flower_mask[(x, y)] = (dx, dy, r / max_r, ang)

    coords = set(flower_mask.keys())
    for (x, y), (dx, dy, nr, ang) in flower_mask.items():
        if is_boundary(coords, x, y):
            if dx + dy < 0.1:
                put_px(img, x, y, rgba("yellow", 0))
            else:
                put_px(img, x, y, rgba("cream", 0))
            continue

        # Deep burgundy okra flower center eye
        throat_r = math.hypot(x + 0.5 - cx, (y + 0.5 - (cy + 0.2)) * 1.15)
        if throat_r <= 2.15:
            if x == 15 and y == 14:
                put_px(img, x, y, rgba("yellow", 5))
            elif x == 16 and y == 14:
                put_px(img, x, y, rgba("yellow", 4))
            elif x == 15 and y == 15:
                put_px(img, x, y, rgba("yellow", 3))
            elif dx + dy < 0:
                put_px(img, x, y, rgba("maple", 2))
            else:
                put_px(img, x, y, rgba("maple", 1))
            continue

        # Pale yellow & cream cupped petals shaded from top-left
        light = -dx * 0.55 - dy * 0.50
        # Subtle petal crease lines between the 5 lobes
        petal_sep = min(abs(((ang - a + math.pi) % (2 * math.pi)) - math.pi) for a in petal_angles)
        if petal_sep > 0.52 and nr > 0.48:
            put_px(img, x, y, rgba("cream", 3) if light > 0 else rgba("yellow", 3))
        elif dy > 0.58 and nr > 0.78:
            # Outer front cup underside depth in 3/4 view
            put_px(img, x, y, rgba("yellow", 3))
        elif light > 0.32:
            put_px(img, x, y, rgba("cream", 6))
        elif light > 0.05:
            put_px(img, x, y, rgba("yellow", 5))
        elif light > -0.25:
            put_px(img, x, y, rgba("cream", 5))
        else:
            put_px(img, x, y, rgba("yellow", 4) if nr < 0.72 else rgba("cream", 3))


def draw_broad_lobed_front_leaf(img):
    """Draws one broad 5-lobed palmate okra leaf spreading low across the front."""
    mask_img = Image.new("L", (32, 32), 0)
    mdraw = ImageDraw.Draw(mask_img)

    # Central palmate web disc
    mdraw.ellipse([9, 20, 22, 26], fill=255)
    # 5 distinct spreading palmate lobes with notched V-sinuses between them
    lobes = [
        [(14, 20), (8, 20), (2, 22), (3, 24), (9, 24), (13, 23)],   # Far-left lobe
        [(14, 21), (10, 23), (5, 27), (8, 29), (12, 26), (15, 24)],  # Front-left lobe
        [(13, 22), (12, 26), (15, 30), (16, 30), (19, 26), (18, 22)],# Broad center lobe
        [(17, 21), (16, 24), (19, 26), (23, 29), (26, 27), (21, 23)],# Front-right lobe
        [(17, 20), (18, 23), (22, 24), (28, 24), (29, 22), (23, 20)],# Far-right lobe
    ]
    for poly in lobes:
        mdraw.polygon(poly, fill=255)

    leaf_coords = {
        (x, y)
        for y in range(18, 31)
        for x in range(1, 31)
        if mask_img.getpixel((x, y)) > 0
    }

    # Radiating palmate veins
    vein_img = Image.new("L", (32, 32), 0)
    vdraw = ImageDraw.Draw(vein_img)
    vein_targets = [(4, 22), (8, 27), (15, 28), (23, 27), (27, 22)]
    for vx, vy in vein_targets:
        vdraw.line([(15, 21), (vx, vy)], fill=255)

    for (x, y) in leaf_coords:
        if is_boundary(leaf_coords, x, y):
            put_px(img, x, y, rgba("green", 0))
            continue

        # Lower front edge thickness rim for 3/4 leaf depth
        if (x, y + 1) in leaf_coords and is_boundary(leaf_coords, x, y + 1) and y >= 24:
            put_px(img, x, y, rgba("green", 1))
            continue

        if vein_img.getpixel((x, y)) > 0:
            put_px(img, x, y, rgba("green", 5) if x <= 18 else rgba("green", 4))
            continue

        illum = (15.5 - x) * 0.06 + (23.5 - y) * 0.08
        if illum > 0.30:
            col = rgba("green", 4)
        elif illum > -0.28:
            col = rgba("green", 3)
        else:
            col = rgba("green", 2)
        put_px(img, x, y, col)


def make_okra_pods():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Contact shadow under broad front leaf and plant base
    draw_contact_shadow(
        img,
        cx=15.5,
        cy=27.6,
        rx=11.8,
        ry=2.8,
        extra_blobs=[(3, 23, 8, 26), (23, 23, 28, 26)],
    )

    # 2. Sturdy inner green stem connecting pods, flower, and front leaf
    sdraw = ImageDraw.Draw(img)
    sdraw.rectangle([13, 16, 18, 23], fill=rgba("foliage", 0))
    sdraw.rectangle([14, 16, 15, 22], fill=rgba("foliage", 4))
    sdraw.rectangle([16, 16, 17, 22], fill=rgba("foliage", 2))

    # 3. Three chunky ridged green pods pointing upward like fingers around flower
    draw_okra_pod(img, bx=15.5, by=15.5, tx=15.5, ty=1.2, half_w=3.8, light_bias=0.04)
    draw_okra_pod(img, bx=9.5, by=19.5, tx=5.0, ty=3.2, half_w=3.8, light_bias=0.10)
    draw_okra_pod(img, bx=21.5, by=19.5, tx=26.0, ty=4.2, half_w=3.8, light_bias=-0.08)

    # 4. Pale yellow 5-petaled flower nestled among the three upright pods
    draw_okra_flower(img, cx=15.5, cy=15.0)

    # 5. One broad lobed leaf spreading low across the front
    draw_broad_lobed_front_leaf(img)

    return img


def dist_to_polyline(px, py, pts):
    best_d = 999.0
    best_pt = pts[0]
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        vx, vy = x1 - x0, y1 - y0
        v2 = vx * vx + vy * vy
        if v2 == 0:
            t = 0.0
        else:
            t = max(0.0, min(1.0, ((px - x0) * vx + (py - y0) * vy) / v2))
        qx, qy = x0 + t * vx, y0 + t * vy
        d = math.hypot(px - qx, py - qy)
        if d < best_d:
            best_d = d
            best_pt = (qx, qy)
    return best_d, best_pt


def make_cockscomb():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under stalk and spreading burgundy leaves
    draw_contact_shadow(
        img,
        cx=15.5,
        cy=27.6,
        rx=10.5,
        ry=2.6,
        extra_blobs=[(2, 25, 7, 28), (24, 25, 29, 28)],
    )

    # 2. Two pointed burgundy leaves spreading beneath the narrow base
    burgundy_ramp = [
        rgba("maple", 0),     # outline (#2c1024)
        rgba("brick", 1),     # deep burgundy shadow (#4a2236)
        rgba("rooftile", 1),  # dark wine plum (#562945)
        rgba("maple", 2),     # rich burgundy (#701c2c)
        rgba("pink", 1),      # lit burgundy blade (#6a3050)
        rgba("pink", 2),      # top-left bevel & vein highlight (#984c6a)
    ]
    draw_bezier_leaf(
        img,
        p0=(14.2, 23.0),
        p1=(8.0, 20.2),
        p2=(2.0, 26.0),
        w_base=2.0,
        w_mid=3.3,
        ramp_colors=burgundy_ramp,
        light_shift=0.12,
        vein_highlight=True,
    )
    draw_bezier_leaf(
        img,
        p0=(16.8, 23.0),
        p1=(23.0, 20.2),
        p2=(29.0, 26.0),
        w_base=2.0,
        w_mid=3.3,
        ramp_colors=burgundy_ramp,
        light_shift=-0.10,
        vein_highlight=True,
    )
    # Extra glint on lit upper-left burgundy leaf rib
    put_px(img, 8, 21, rgba("pink", 3))
    put_px(img, 9, 21, rgba("pink", 3))

    # 3. Short ribbed stalk flaring slightly at top into narrow crest base
    stalk_mask = Image.new("L", (32, 32), 0)
    sdraw = ImageDraw.Draw(stalk_mask)
    sdraw.polygon(
        [(10, 17), (21, 17), (18, 22), (18, 27), (13, 27), (13, 22)],
        fill=255,
    )
    stalk_coords = {
        (x, y)
        for y in range(16, 29)
        for x in range(9, 23)
        if stalk_mask.getpixel((x, y)) > 0
    }
    for (x, y) in stalk_coords:
        if is_boundary(stalk_coords, x, y):
            put_px(img, x, y, rgba("maple", 0))
            continue
        if x <= 14:
            col = rgba("pink", 2) if y >= 21 else rgba("maple", 4)
        elif x == 15:
            col = rgba("maple", 2)
        elif x == 16:
            col = rgba("pink", 1) if y >= 21 else rgba("maple", 3)
        else:
            col = rgba("maple", 1)
        put_px(img, x, y, col)

    # 4. Broad crimson flower crest rippling across the top (Celosia cristata)
    crest_mask_img = Image.new("L", (32, 32), 0)
    cdraw = ImageDraw.Draw(crest_mask_img)
    billows = [
        [2, 4, 11, 15],
        [6, 2, 16, 13],
        [10, 2, 21, 13],
        [15, 2, 25, 13],
        [20, 4, 29, 15],
        [5, 10, 15, 17],
        [10, 10, 21, 18],
        [16, 10, 26, 17],
    ]
    for box in billows:
        cdraw.ellipse(box, fill=255)
    cdraw.polygon([(4, 13), (27, 13), (21, 18), (10, 18)], fill=255)

    crest_coords = {
        (x, y)
        for y in range(1, 20)
        for x in range(1, 31)
        if crest_mask_img.getpixel((x, y)) > 0
    }

    # Sinuous rippling velvet ribbons across the 3/4 top plane
    front_rim = [
        (3.5 + i * 0.8, 11.6 + 1.25 * math.sin(i * 0.68))
        for i in range(31)
    ]
    back_crown = [
        (4.0, 9.5),
        (6.0, 5.4),
        (8.8, 4.6),
        (11.0, 3.2),
        (13.5, 5.2),
        (15.8, 3.1),
        (18.2, 5.0),
        (20.8, 3.3),
        (24.2, 5.2),
        (27.0, 9.4),
    ]
    left_curl = [(5.5, 9.6), (8.2, 7.0), (11.0, 8.8), (12.6, 6.8)]
    center_curl = [(14.0, 9.5), (15.8, 6.7), (18.0, 8.8)]
    right_curl = [(19.6, 6.8), (21.4, 9.2), (24.0, 7.4), (25.6, 9.8)]
    ribbons = [front_rim, back_crown, left_curl, center_curl, right_curl]

    for (x, y) in crest_coords:
        if is_boundary(crest_coords, x, y):
            put_px(img, x, y, rgba("red", 0))
            continue

        px, py = x + 0.5, y + 0.5
        rim_y = 11.6 + 1.25 * math.sin(((px - 3.5) / 0.8) * 0.68)

        if py <= rim_y + 0.85:
            # 3/4 Ruffled top surface (~40% height) with serpentine crimson ridges
            best_d = 999.0
            near_x, near_y = px, py
            for rib in ribbons:
                d, (qx, qy) = dist_to_polyline(px, py, rib)
                if d < best_d:
                    best_d = d
                    near_x, near_y = qx, qy

            g = (15.5 - px) * 0.038 + (8.0 - py) * 0.045
            slope_lit = (px - near_x) + (py - near_y) <= 0.18

            if best_d <= 0.88:
                if slope_lit and g > 0.18:
                    col = rgba("red", 5)
                elif slope_lit or g > -0.28:
                    col = rgba("red", 4)
                else:
                    col = rgba("red", 3)
            elif best_d <= 1.55:
                if slope_lit and g > -0.25:
                    col = rgba("red", 3)
                else:
                    col = rgba("red", 2)
            else:
                if best_d > 2.15 or g < -0.32:
                    col = rgba("red", 0)
                else:
                    col = rgba("red", 1)
            put_px(img, x, y, col)
        else:
            # Vertically pleated velvet front face converging into narrow base
            pleat = math.sin((px - 15.5) * 1.05)
            right_shade = px > 19.5
            if pleat > 0.22:
                col = rgba("red", 2 if right_shade else 3)
            elif pleat >= -0.35:
                col = rgba("red", 1 if right_shade else 2)
            else:
                col = rgba("red", 0 if right_shade else 1)
            put_px(img, x, y, col)

    return img


def validate_sprite(sprite_id, img):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-garden-pineapple-rosette": make_pineapple_rosette(),
        "fa-garden-okra-pods": make_okra_pods(),
        "fa-garden-cockscomb": make_cockscomb(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()