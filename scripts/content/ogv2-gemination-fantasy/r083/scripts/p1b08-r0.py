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
ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def inner_outline_coords(mask_set):
    out = set()
    for (x, y) in mask_set:
        if (
            (x - 1, y) not in mask_set
            or (x + 1, y) not in mask_set
            or (x, y - 1) not in mask_set
            or (x, y + 1) not in mask_set
        ):
            out.add((x, y))
    return out


def polygon_mask_set(size, pts):
    m = Image.new("1", size, 0)
    d = ImageDraw.Draw(m)
    d.polygon([(int(px), int(py)) for px, py in pts], fill=1)
    w, h = size
    coords = set()
    for y in range(h):
        for x in range(w):
            if m.getpixel((x, y)):
                coords.add((x, y))
    return coords


def bezier2(p0, p1, p2, t):
    u = 1.0 - t
    x = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
    y = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
    return (x, y)


def bezier2_tangent(p0, p1, p2, t):
    dx = 2.0 * (1.0 - t) * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
    dy = 2.0 * (1.0 - t) * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
    length = math.hypot(dx, dy)
    if length < 1e-6:
        return (1.0, 0.0)
    return (dx / length, dy / length)


def sample_bezier(p0, p1, p2, steps=72):
    samples = []
    for i in range(steps + 1):
        t = i / steps
        bx, by = bezier2(p0, p1, p2, t)
        tx, ty = bezier2_tangent(p0, p1, p2, t)
        # Choose normal pointing toward top-left light (-0.707, -0.707) as negative s
        n1 = (-ty, tx)
        n2 = (ty, -tx)
        if (n1[0] * -0.707 + n1[1] * -0.707) >= (n2[0] * -0.707 + n2[1] * -0.707):
            nx, ny = n1  # lit normal direction; offset along this gives negative s
        else:
            nx, ny = n2
        samples.append((t, bx, by, nx, ny))
    return samples


def closest_on_samples(px, py, samples):
    best_d2 = 1e9
    best_t = 0.0
    best_s = 0.0
    for (t, bx, by, nx, ny) in samples:
        vx = px - bx
        vy = py - by
        d2 = vx * vx + vy * vy
        if d2 < best_d2:
            best_d2 = d2
            best_t = t
            # negative s = facing top-left light, positive s = facing bottom-right shadow
            best_s = -(vx * nx + vy * ny)
    return (math.sqrt(best_d2), best_t, best_s)


def draw_pointed_leaf(img, p0, p1, p2, max_half_w, ramp, light_boost=0):
    w, h = img.size
    samples = sample_bezier(p0, p1, p2, steps=80)
    xs = [s[1] for s in samples]
    ys = [s[2] for s in samples]
    pad = int(math.ceil(max_half_w)) + 2
    x_min = max(0, int(math.floor(min(xs))) - pad)
    x_max = min(w - 1, int(math.ceil(max(xs))) + pad)
    y_min = max(0, int(math.floor(min(ys))) - pad)
    y_max = min(h - 1, int(math.ceil(max(ys))) + pad)

    info = {}
    mask = set()
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            d, t, s = closest_on_samples(x + 0.5, y + 0.5, samples)
            hw = max_half_w * math.sin(math.pi * (t ** 0.72))
            if t < 0.08:
                hw = max(hw, 0.9)
            if d <= hw:
                mask.add((x, y))
                info[(x, y)] = (t, s, max(0.5, hw))

    tip = (int(round(p2[0])), int(round(p2[1])))
    if 0 <= tip[0] < w and 0 <= tip[1] < h:
        mask.add(tip)
        info.setdefault(tip, (1.0, 0.0, 0.5))

    outline = inner_outline_coords(mask)
    for (x, y) in mask:
        if (x, y) in outline:
            put_px(img, x, y, ramp[0])
        else:
            t, s, hw = info[(x, y)]
            norm_s = s / hw
            if abs(s) < 0.48 and 0.12 < t < 0.86:
                idx = min(len(ramp) - 1, 5 + light_boost)
            elif norm_s < -0.15:
                idx = min(len(ramp) - 1, (5 if t < 0.65 else 4) + light_boost)
            elif norm_s < 0.35:
                idx = min(len(ramp) - 1, 4 + max(0, light_boost - 1))
            else:
                idx = max(1, 2 + max(0, light_boost - 1))
            put_px(img, x, y, ramp[idx])


def draw_card_deck_topiary():
    """
    fa-card-deck-topiary: 32x32 px.
    A boxwood shrub clipped into one broad diamond stands on a short exposed trunk,
    with a flat sunlit upper plane and a sharp lower point.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fol = PAL["foliage"]
    wood = PAL["wood"]
    soil = PAL["soil"]

    cx = 16

    # 1. Opaque ground contact shadow under trunk & overhanging broad diamond
    for y in range(28, 31):
        for x in range(9, 24):
            nx = (x - cx) / 6.8
            ny = (y - 29.2) / 1.35
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 < 0.48:
                    put_px(img, x, y, wood[0])
                else:
                    put_px(img, x, y, soil[0])

    # 2. Short exposed woody trunk with root flare (y=21..29)
    trunk_mask = set()
    for y in range(21, 30):
        if y <= 26:
            x0, x1 = 14, 18
        elif y == 27:
            x0, x1 = 13, 19
        elif y == 28:
            x0, x1 = 12, 20
        else:
            x0, x1 = 13, 19
        for x in range(x0, x1 + 1):
            if y == 29 and x in (15, 16, 17):
                trunk_mask.add((x, y))
            elif y == 29 and x in (13, 19):
                trunk_mask.add((x, y))
            elif y < 29:
                trunk_mask.add((x, y))

    trunk_outline = inner_outline_coords(trunk_mask)
    for (x, y) in trunk_mask:
        if (x, y) in trunk_outline and y >= 23:
            put_px(img, x, y, wood[0])
        else:
            # Cast shadow right under the diamond's lower overhang, lit on left bark
            under_overhang = (y <= 24) or (y == 25 and 15 <= x <= 17)
            if under_overhang:
                col = wood[2] if x <= 15 else wood[1]
            else:
                if x <= 13:
                    col = wood[5]
                elif x == 14:
                    col = wood[5] if y < 28 else wood[6]
                elif x == 15:
                    col = wood[4]
                elif x == 16:
                    col = wood[2] if (y % 2 == 0) else wood[3]
                elif x == 17:
                    col = wood[2]
                else:
                    col = wood[1]
            put_px(img, x, y, col)

    # Ensure crisp bark outline on trunk sides below shrub
    for y in range(22, 28):
        put_px(img, 13 if y == 27 else 14, y, wood[0])
        put_px(img, 19 if y == 27 else 18, y, wood[0])
    for x in (13, 14, 15, 16, 17, 18, 19):
        if (x, 29) in trunk_mask:
            put_px(img, x, 29, wood[0])
    put_px(img, 12, 28, wood[0])
    put_px(img, 20, 28, wood[0])
    # Re-paint interior trunk bark columns 15..17 cleanly
    for y in range(23, 29):
        put_px(img, 15, y, wood[4] if y <= 25 else wood[5])
        put_px(img, 16, y, wood[2] if y <= 25 else wood[3])
        put_px(img, 17, y, wood[1] if y <= 25 else wood[2])
    put_px(img, 14, 28, wood[5])
    put_px(img, 18, 28, wood[1])

    # 3. Clipped broad diamond boxwood shrub (x=2..30, y=3..24)
    # Exact pixel-clean staircases fordx = 0..14:
    # Flat sunlit diamond upper plane spans y=3..14 (~41% of total object height 3..30)
    y_top_lut = [3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10]
    y_rim_lut = [14, 13, 13, 13, 12, 12, 12, 11, 11, 11, 10, 10, 10, 10, 10]
    # Razor-sharp 45-degree lower taper down to sharp lower point at (16, 24)
    y_bot_lut = [24 - dx for dx in range(15)]

    shrub_mask = set()
    for dx in range(15):
        yt = y_top_lut[dx]
        yb = y_bot_lut[dx]
        for sx in (-1, 1):
            x = cx + sx * dx
            for y in range(yt, yb + 1):
                shrub_mask.add((x, y))

    shrub_outline = inner_outline_coords(shrub_mask)

    rng = random.Random(101)
    leaf_noise = {}
    for y in range(32):
        for x in range(32):
            leaf_noise[(x, y)] = rng.randint(0, 9)

    for (x, y) in shrub_mask:
        dx = abs(x - cx)
        yr = y_rim_lut[dx]
        if (x, y) in shrub_outline:
            put_px(img, x, y, fol[0])
            continue

        n = leaf_noise[(x, y)]
        if y < yr:
            # Flat sunlit upper diamond plane
            light_score = (cx - x) * 0.45 + (9 - y) * 0.8
            if light_score > 3.2:
                col = fol[6] if n < 6 else fol[5]
            elif light_score > -1.5:
                col = fol[5] if n < 7 else (fol[6] if n == 7 else fol[4])
            else:
                col = fol[5] if n < 4 else fol[4]
            put_px(img, x, y, col)
        elif y == yr:
            # Crisp sunlit clipped upper rim edge separating top plane from front faces
            if x <= cx:
                put_px(img, x, y, fol[6] if dx <= 10 else fol[5])
            else:
                put_px(img, x, y, fol[5] if dx <= 8 else fol[4])
        else:
            # Front diamond faces tapering down to the sharp lower point (16, 24)
            depth_t = (y - yr) / max(1.0, (y_bot_lut[dx] - yr))
            if x < cx:
                # Front-left facet (lit at an angle)
                if depth_t < 0.35:
                    col = fol[4] if n < 6 else fol[3]
                elif depth_t < 0.72:
                    col = fol[3] if n < 6 else (fol[4] if n < 8 else fol[2])
                else:
                    col = fol[3] if n < 3 else fol[2]
            elif x == cx:
                # Subtle central ridge from front corner (16,14) down to sharp point (16,24)
                col = fol[4] if y <= 18 else (fol[3] if y <= 21 else fol[2])
            else:
                # Front-right facet (shaded away from top-left light)
                if depth_t < 0.35:
                    col = fol[2] if n < 7 else fol[3]
                elif depth_t < 0.72:
                    col = fol[2] if n < 5 else fol[1]
                else:
                    col = fol[1]
            put_px(img, x, y, col)

    # Hand-placed clipped boxwood leaf-cluster highlights for crisp 1x readability
    top_tufts = [
        (14, 5), (15, 5), (11, 7), (12, 7), (9, 8), (10, 8),
        (13, 9), (14, 9), (7, 9), (17, 6), (16, 8), (12, 11),
    ]
    for (tx, ty) in top_tufts:
        if (tx, ty) in shrub_mask and (tx, ty) not in shrub_outline:
            put_px(img, tx, ty, fol[6])
    top_dimples = [(18, 7), (21, 8), (15, 10), (20, 10), (24, 9), (11, 10)]
    for (tx, ty) in top_dimples:
        if (tx, ty) in shrub_mask and (tx, ty) not in shrub_outline:
            put_px(img, tx, ty, fol[4])

    # Crisp front-left leaf cluster accents & front-right deep leaf shadows
    for (lx, ly) in [(10, 13), (11, 13), (13, 15), (14, 15), (12, 17), (15, 19)]:
        if (lx, ly) in shrub_mask and (lx, ly) not in shrub_outline:
            put_px(img, lx, ly, fol[4])
    for (rx, ry) in [(19, 15), (20, 15), (18, 18), (22, 14), (17, 20), (21, 16)]:
        if (rx, ry) in shrub_mask and (rx, ry) not in shrub_outline:
            put_px(img, rx, ry, fol[1])

    # Guarantee sharp lower point at (16, 24) with crisp green tip just above (16, 23)
    put_px(img, 16, 23, fol[2])
    put_px(img, 15, 22, fol[3])
    put_px(img, 17, 22, fol[1])
    put_px(img, 16, 24, fol[0])

    return img


def draw_corn_ear(img, p_base, p_tip, cob_radius):
    """Draw a plump 3/4 golden corn cob with cob-aligned plump kernel rows."""
    yel = PAL["yellow"]
    ora = PAL["orange"]
    w, h = img.size

    dx = p_tip[0] - p_base[0]
    dy = p_tip[1] - p_base[1]
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    # Choose perpendicular unit vector pointing toward bottom-right shadow as +v
    n1 = (-uy, ux)
    n2 = (uy, -ux)
    if (n1[0] * 0.707 + n1[1] * 0.707) >= (n2[0] * 0.707 + n2[1] * 0.707):
        vx_dir, vy_dir = n1
    else:
        vx_dir, vy_dir = n2

    mask = set()
    uv_map = {}
    for y in range(h):
        for x in range(w):
            px = (x + 0.5) - p_base[0]
            py = (y + 0.5) - p_base[1]
            u = px * ux + py * uy
            v = px * vx_dir + py * vy_dir
            t = u / length
            if -0.06 <= t <= 1.04:
                tc = max(0.0, min(1.0, t))
                if tc <= 0.72:
                    hw = cob_radius * (0.90 + 0.12 * math.sin(math.pi * (tc / 0.72)))
                else:
                    q = (tc - 0.72) / 0.28
                    hw = cob_radius * 0.94 * math.sqrt(max(0.0, 1.0 - q * q))
                if t < 0.0:
                    q0 = (-t) / 0.06
                    hw *= math.sqrt(max(0.0, 1.0 - q0 * q0))
                if abs(v) <= hw:
                    mask.add((x, y))
                    uv_map[(x, y)] = (u, v, max(0.6, hw))

    outline = inner_outline_coords(mask)
    for (x, y) in mask:
        if (x, y) in outline:
            put_px(img, x, y, yel[0])
            continue
        u, v, hw = uv_map[(x, y)]
        nv = v / hw  # -1 = top-left sunlit top plane, +1 = bottom-right shaded curve

        # Cob-aligned kernel grid (~4 longitudinal rows across cob, ~2px per kernel)
        row_f = (v + cob_radius) / 1.85
        row_idx = int(math.floor(row_f))
        col_f = (u + (0.45 if (row_idx % 2 == 1) else 0.0)) / 1.95
        fu = col_f - math.floor(col_f)
        fv = row_f - math.floor(row_f)

        is_crevice = (fu < 0.23) or (fv < 0.23)
        is_crown = (0.28 <= fu <= 0.72) and (0.28 <= fv <= 0.72)

        if nv < -0.35:
            # Top-left sunlit upper cylinder plane of the cob
            if is_crevice:
                col = yel[3]
            elif is_crown:
                col = yel[5]
            else:
                col = yel[4]
        elif nv < 0.28:
            # Plump golden mid-rows
            if is_crevice:
                col = yel[2]
            elif is_crown:
                col = yel[4]
            else:
                col = ora[4] if ((row_idx + int(math.floor(col_f))) % 2 == 0) else yel[3]
        else:
            # Shaded lower-right rows
            if is_crevice:
                col = yel[1]
            elif is_crown:
                col = yel[3]
            else:
                col = ora[2] if nv > 0.62 else yel[2]
        put_px(img, x, y, col)


def draw_husk_triangle(img, p_left, p_right, p_tip, inner_back=False):
    """Draw a folded-down pale corn husk broad triangle beneath the kernels."""
    crm = PAL["cream"]
    stw = PAL["straw"]
    mask = polygon_mask_set(img.size, [p_left, p_right, p_tip])
    # Ensure crisp bottom triangle point
    tip_pt = (int(round(p_tip[0])), int(round(p_tip[1])))
    mask.add(tip_pt)
    outline = inner_outline_coords(mask)

    x0, y0 = p_left
    x1, y1 = p_right
    dx_top = max(1.0, float(x1 - x0))

    for (x, y) in mask:
        if (x, y) in outline:
            put_px(img, x, y, stw[0])
            continue

        t_x = max(0.0, min(1.0, (x - x0) / dx_top))
        y_fold = y0 + t_x * (y1 - y0)
        dy_from_fold = y - y_fold

        if inner_back:
            col = stw[3] if t_x < 0.5 else stw[2]
            put_px(img, x, y, col)
            continue

        # Top rolled fold lip right beneath the kernels + crease + shaded broad triangle
        if dy_from_fold <= 1.25:
            col = crm[6] if t_x < 0.62 else crm[5]
        elif dy_from_fold <= 2.25:
            col = crm[3] if t_x < 0.65 else stw[3]
        else:
            # Converging husk fiber striations toward tip
            vx = x - p_tip[0]
            vy = max(1.0, float(p_tip[1] - y))
            angle_band = int(round((vx / vy) * 4.0))
            striation = (angle_band % 2 == 0)
            if t_x < 0.36:
                col = crm[5] if not striation else crm[4]
            elif t_x < 0.68:
                col = crm[4] if not striation else crm[3]
            else:
                col = stw[4] if not striation else stw[3]
        put_px(img, x, y, col)


def draw_half_peeled_corn_plant():
    """
    fa-half-peeled-corn-plant: 32x48 px.
    Two plump golden ears jut from opposite sides of one rooted corn stalk,
    with pale husks folded down in broad triangles beneath the kernels.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    fol = PAL["foliage"]
    mos = PAL["moss"]
    stw = PAL["straw"]
    yel = PAL["yellow"]
    soil = PAL["soil"]

    # 1. Rooted soil mound & opaque contact shadow (y=42..46, x=7..24)
    for y in range(42, 47):
        for x in range(7, 25):
            nx = (x - 15.5) / 8.8
            ny = (y - 44.3) / 2.2
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.72 or y == 46:
                    col = soil[0]
                elif x < 15 and y <= 44:
                    col = soil[3] if ((x + y) % 3 == 0) else soil[2]
                else:
                    col = soil[1] if x > 18 else soil[2]
                put_px(img, x, y, col)

    # 2. Small basal leaf sheaths near root node (kept low y=37..42 so husk triangles stay crisp)
    draw_pointed_leaf(img, (14, 39), (11, 38), (9, 41), 1.7, fol, light_boost=0)
    draw_pointed_leaf(img, (17, 39), (20, 38), (22, 41), 1.7, fol, light_boost=-1)

    # 3. Back upper crown leaves (3/4 top-down rosette back plane, y=4..12)
    draw_pointed_leaf(img, (14, 10), (9, 5), (3, 7), 2.7, fol, light_boost=0)
    draw_pointed_leaf(img, (17, 10), (22, 5), (28, 7), 2.7, fol, light_boost=-1)

    # 4. Central jointed corn stalk (x=13..18, y=9..42)
    for y in range(9, 43):
        is_node = y in (17, 27, 36)
        x0 = 12 if is_node else 13
        x1 = 19 if is_node else 18
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                put_px(img, x, y, fol[0])
            elif is_node:
                if x <= 14:
                    put_px(img, x, y, mos[5])
                elif x <= 16:
                    put_px(img, x, y, fol[5])
                else:
                    put_px(img, x, y, fol[3])
            else:
                if y in (18, 28, 37):
                    # Subtle shadow ring just under each stalk joint
                    cols = {14: fol[4], 15: fol[3], 16: fol[2], 17: fol[1]}
                    put_px(img, x, y, cols.get(x, fol[2]))
                else:
                    cols = {14: fol[5], 15: fol[4], 16: fol[3], 17: fol[2]}
                    put_px(img, x, y, cols.get(x, fol[3]))

    # 5. Exposed corn prop/brace roots splaying from lower stalk node (y=39..45)
    root_paths = [
        [(14, 40), (13, 41), (11, 43), (10, 44)],
        [(14, 41), (13, 42), (13, 44), (12, 45)],
        [(15, 41), (15, 43), (15, 45)],
        [(17, 41), (18, 42), (18, 44), (19, 45)],
        [(17, 40), (19, 41), (20, 43), (21, 44)],
    ]
    for i, path in enumerate(root_paths):
        lit = i <= 2
        for (rx, ry) in path:
            put_px(img, rx - 1, ry, stw[0])
            put_px(img, rx + 1, ry, stw[0])
        for (rx, ry) in path:
            put_px(img, rx, ry, stw[4] if lit else stw[2])

    # 6. Golden-straw corn tassel branching at top crown (y=1..9, x=11..20)
    tassel_branches = [
        [(15, 9), (15, 7), (15, 5), (15, 3), (15, 1)],
        [(16, 9), (16, 7), (16, 5), (16, 3), (16, 2)],
        [(14, 8), (13, 6), (12, 4), (11, 3)],
        [(17, 8), (18, 6), (19, 4), (20, 3)],
    ]
    for b_idx, branch in enumerate(tassel_branches):
        for (tx, ty) in branch:
            for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                if img.getpixel((tx + ox, ty + oy))[3] == 0:
                    put_px(img, tx + ox, ty + oy, stw[0])
    for b_idx, branch in enumerate(tassel_branches):
        for step_i, (tx, ty) in enumerate(branch):
            if b_idx in (0, 2):
                put_px(img, tx, ty, yel[4] if (step_i % 2 == 0) else stw[5])
            else:
                put_px(img, tx, ty, stw[4] if (step_i % 2 == 0) else stw[3])

    # 7. Broad arching 3/4 top-plane crown leaves (y=7..14, clearly visible top plane)
    draw_pointed_leaf(img, (14, 11), (7, 8), (1, 13), 3.1, fol, light_boost=1)
    draw_pointed_leaf(img, (17, 11), (24, 8), (30, 13), 3.1, fol, light_boost=0)
    # Center whorl cup leaf curving toward viewer
    draw_pointed_leaf(img, (15, 10), (15, 12), (16, 15), 2.3, fol, light_boost=1)

    # 8. Green ear shanks attaching both ears to opposite sides of the stalk
    for y in range(25, 29):
        for x in range(11, 14):
            put_px(img, x, y, fol[0] if y in (25, 28) else fol[3])
    for y in range(26, 30):
        for x in range(18, 21):
            put_px(img, x, y, fol[0] if y in (26, 29) else fol[2])

    # 9. Two plump golden corn ears jutting from opposite sides of the stalk
    draw_corn_ear(img, (11.2, 25.2), (4.2, 16.8), cob_radius=4.1)
    draw_corn_ear(img, (19.8, 26.2), (26.8, 17.8), cob_radius=4.1)

    # 10. Pale husks folded down in broad triangles beneath the kernels
    # Left ear: secondary inner husk flap + broad front pale husk triangle
    draw_husk_triangle(img, (8, 25), (13, 27), (10, 35), inner_back=True)
    draw_husk_triangle(img, (2, 22), (12, 26), (5, 36), inner_back=False)

    # Right ear: secondary inner husk flap + broad front pale husk triangle
    draw_husk_triangle(img, (18, 28), (23, 26), (21, 36), inner_back=True)
    draw_husk_triangle(img, (19, 27), (29, 23), (26, 37), inner_back=False)

    return img


def draw_purple_pod(img, p0, p1, p2, radius, sack_interior=None, cedar_ramp=None):
    """Draw a thick curving purple bean pod with 3 plump seed swells and green calyx."""
    ink = PAL["ink"]
    pnk = PAL["pink"]
    rtf = PAL["rooftile"]
    fol = PAL["foliage"]
    w, h = img.size

    samples = sample_bezier(p0, p1, p2, steps=80)
    xs = [s[1] for s in samples]
    ys = [s[2] for s in samples]
    pad = int(math.ceil(radius)) + 3
    x_min = max(0, int(math.floor(min(xs))) - pad)
    x_max = min(w - 1, int(math.ceil(max(xs))) + pad)
    y_min = max(0, int(math.floor(min(ys))) - pad)
    y_max = min(h - 1, int(math.ceil(max(ys))) + pad)

    mask = set()
    info = {}
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            d, t, s = closest_on_samples(x + 0.5, y + 0.5, samples)
            swell = 0.22 * (math.sin(t * 3.0 * math.pi) ** 2)
            if t < 0.80:
                envelope = 0.78 + 0.24 * math.sin(math.pi * (t / 0.80))
            else:
                q = (t - 0.80) / 0.20
                envelope = max(0.32, 0.78 * (1.0 - 0.72 * q))
            hw = radius * envelope + swell
            if d <= hw:
                mask.add((x, y))
                info[(x, y)] = (t, s, max(0.6, hw))

    tip = (int(round(p2[0])), int(round(p2[1])))
    if 0 <= tip[0] < w and 0 <= tip[1] < h:
        mask.add(tip)
        info.setdefault(tip, (1.0, 0.0, 0.6))

    # Optional subtle cast shadow onto the burlap sack behind the pod
    if sack_interior is not None and cedar_ramp is not None:
        for (x, y) in mask:
            sx, sy = x + 1, y + 1
            if (sx, sy) in sack_interior and (sx, sy) not in mask:
                put_px(img, sx, sy, cedar_ramp[1])

    outline = inner_outline_coords(mask)
    for (x, y) in mask:
        t, s, hw = info[(x, y)]
        if t < 0.13:
            # Small green calyx cap at top of pod
            if (x, y) in outline:
                put_px(img, x, y, fol[0])
            else:
                put_px(img, x, y, fol[4] if s <= 0 else fol[2])
            continue

        if (x, y) in outline:
            put_px(img, x, y, ink[0])
            continue

        norm_s = s / hw
        # Three rounded bean-seed swell zones along t
        near_seed = (
            abs(t - 0.28) < 0.085
            or abs(t - 0.53) < 0.085
            or abs(t - 0.76) < 0.08
        )
        peak_seed = (abs(t - 0.28) < 0.04 or abs(t - 0.53) < 0.04)

        if norm_s < -0.18:
            if peak_seed and norm_s > -0.65:
                col = pnk[3]
            elif near_seed:
                col = pnk[2]
            else:
                col = pnk[1]
        elif norm_s < 0.30:
            col = pnk[1] if near_seed else rtf[1]
        else:
            col = ink[1] if norm_s > 0.58 else ink[2]
        put_px(img, x, y, col)


def draw_purple_bean_sack_planter():
    """
    fa-purple-bean-sack-planter: 32x32 px.
    A low bean plant grows from a rolled burlap sack, with three thick purple pods
    curving below a canopy of pointed green leaves.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fol = PAL["foliage"]
    ced = PAL["cedar"]
    soil = PAL["soil"]

    # 1. Opaque ground contact shadow under the burlap sack (y=28..30, x=5..26)
    for y in range(28, 31):
        for x in range(5, 27):
            nx = (x - 15.5) / 10.8
            ny = (y - 29.2) / 1.5
            if nx * nx + ny * ny <= 1.0:
                put_px(img, x, y, soil[0])

    # 2. Plump lower burlap sack body (y=17..29, x=5..26)
    sack_mask = set()
    for y in range(17, 30):
        if y <= 19:
            x0, x1 = 6, 25
        elif y <= 26:
            x0, x1 = 5, 26
        elif y == 27:
            x0, x1 = 5, 26
        elif y == 28:
            # Classic gathered burlap sack corner ears at bottom-left & bottom-right
            x0, x1 = 5, 26
        else:
            x0, x1 = 7, 24
        for x in range(x0, x1 + 1):
            if y == 28 and x in (6, 25):
                sack_mask.add((x, y))
            elif y == 28 and x in (5, 26):
                continue
            else:
                sack_mask.add((x, y))
    # Tiny burlap bottom-corner ears poking out 1px
    sack_mask.update({(5, 28), (26, 28)})

    sack_outline = inner_outline_coords(sack_mask)
    sack_interior = sack_mask - sack_outline

    for (x, y) in sack_mask:
        if (x, y) in sack_outline:
            put_px(img, x, y, ced[0])
            continue
        # Cylindrical 3/4 shading + woven burlap cross-hatch texture
        weave_hi = ((x + y) % 4 == 0) and ((x - y) % 2 == 0)
        weave_lo = ((x + 2 * y) % 5 == 0)
        if y <= 20:
            # Under-cuff shadow crease
            col = ced[2] if x < 15 else ced[1]
        else:
            if x <= 10:
                base = 5 if y < 27 else 4
            elif x <= 16:
                base = 4 if y < 27 else 3
            elif x <= 21:
                base = 3 if y < 27 else 2
            else:
                base = 2 if y < 27 else 1
            if weave_hi:
                base = min(5, base + 1)
            elif weave_lo:
                base = max(1, base - 1)
            col = ced[base]
        put_px(img, x, y, col)

    # 3. Rolled burlap top cuff collar & dark potting soil opening in 3/4 view (y=11..19, x=4..27)
    cuff_mask = set()
    soil_mask = set()
    for y in range(11, 20):
        for x in range(4, 28):
            nx_outer = (x - 15.5) / 11.8
            ny_outer = (y - 15.3) / 4.2
            if nx_outer * nx_outer + ny_outer * ny_outer <= 1.0:
                cuff_mask.add((x, y))
            nx_soil = (x - 15.5) / 8.8
            ny_soil = (y - 14.5) / 2.2
            if nx_soil * nx_soil + ny_soil * ny_soil <= 1.0:
                soil_mask.add((x, y))

    cuff_outline = inner_outline_coords(cuff_mask)
    cuff_interior = cuff_mask - cuff_outline
    all_burlap_interior = sack_interior | (cuff_interior - soil_mask)

    for (x, y) in cuff_mask:
        if (x, y) in cuff_outline:
            put_px(img, x, y, ced[0])
        elif (x, y) in soil_mask:
            # Dark rich potting soil visible inside rolled sack rim
            if y <= 13 or x > 19:
                put_px(img, x, y, soil[0])
            elif (x + y) % 3 == 0:
                put_px(img, x, y, soil[2])
            else:
                put_px(img, x, y, soil[1])
        else:
            # Puffy rolled burlap collar with diagonal roll-fold creases
            fold_crease = ((x + y) in (25, 31, 37)) and y >= 15
            if fold_crease:
                col = ced[2] if x < 17 else ced[1]
            elif y <= 16 and x <= 14:
                col = ced[6] if (y == 16 and 7 <= x <= 12) else ced[5]
            elif x <= 17:
                col = ced[4] if y <= 17 else ced[3]
            elif x <= 22:
                col = ced[3] if y <= 17 else ced[2]
            else:
                col = ced[2] if y <= 16 else ced[1]
            put_px(img, x, y, col)

    # 4. Back & upper canopy of pointed green bean leaves (y=1..13, x=2..29)
    # 3/4 top-down canopy occupying ~42% of sprite height
    draw_pointed_leaf(img, (14, 8), (11, 3), (8, 1), 2.7, fol, light_boost=1)
    draw_pointed_leaf(img, (17, 8), (20, 3), (23, 1), 2.7, fol, light_boost=0)
    draw_pointed_leaf(img, (13, 9), (7, 5), (2, 5), 2.9, fol, light_boost=1)
    draw_pointed_leaf(img, (18, 9), (24, 5), (29, 5), 2.9, fol, light_boost=0)
    draw_pointed_leaf(img, (12, 10), (6, 9), (2, 11), 2.9, fol, light_boost=1)
    draw_pointed_leaf(img, (19, 10), (25, 9), (29, 11), 2.9, fol, light_boost=-1)
    draw_pointed_leaf(img, (16, 10), (15, 6), (15, 2), 2.8, fol, light_boost=1)

    # 5. THREE thick purple pods curving clearly below the canopy over the burlap sack
    # Left pod (x=4..9, y=12..22), Center pod (x=13..18, y=12..24), Right pod (x=22..27, y=12..22)
    draw_purple_pod(
        img, (8.0, 11.8), (4.2, 17.0), (8.2, 22.2),
        radius=2.35, sack_interior=all_burlap_interior, cedar_ramp=ced,
    )
    draw_purple_pod(
        img, (15.2, 12.2), (13.2, 18.2), (17.2, 24.2),
        radius=2.35, sack_interior=all_burlap_interior, cedar_ramp=ced,
    )
    draw_purple_pod(
        img, (23.0, 11.8), (26.8, 17.0), (22.8, 22.2),
        radius=2.35, sack_interior=all_burlap_interior, cedar_ramp=ced,
    )

    # 6. Front pointed green canopy leaves overlapping pod stems without hiding pod bodies
    draw_pointed_leaf(img, (14, 8), (12, 10), (10, 13), 2.4, fol, light_boost=1)
    draw_pointed_leaf(img, (17, 8), (19, 10), (21, 13), 2.4, fol, light_boost=0)
    draw_pointed_leaf(img, (15, 7), (15, 9), (16, 11), 2.2, fol, light_boost=1)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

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
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-card-deck-topiary", (32, 32), draw_card_deck_topiary()),
        ("fa-half-peeled-corn-plant", (32, 48), draw_half_peeled_corn_plant()),
        ("fa-purple-bean-sack-planter", (32, 32), draw_purple_bean_sack_planter()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()