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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(img, x, y, rgba):
    w, h = img.size
    ix, iy = int(x), int(y)
    if 0 <= ix < w and 0 <= iy < h:
        img.putpixel((ix, iy), rgba)


def is_4_boundary(mask, x, y, w, h):
    if x <= 0 or x >= w - 1 or y <= 0 or y >= h - 1:
        return True
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def draw_contact_shadow(img, cx, cy, rx, ry, inner_col, outer_col):
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 0.52:
                set_px(img, x, y, inner_col)
            elif d2 <= 1.0:
                set_px(img, x, y, outer_col)


def sample_quad_bezier(p0, p1, p2, steps=56):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
        tx = 2.0 * mt * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
        ty = 2.0 * mt * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
        tlen = math.hypot(tx, ty) or 1.0
        utx, uty = tx / tlen, ty / tlen
        n1 = (-uty, utx)
        n2 = (uty, -utx)
        n_up = n1 if (0.65 * n1[0] + n1[1]) <= (0.65 * n2[0] + n2[1]) else n2
        pts.append((bx, by, n_up[0], n_up[1], t))
    return pts


def draw_folded_blade(img, p0, p1, p2, max_half_w, ramp, base_ratio=0.45, sharp_power=0.85, cupped=False):
    """
    Draws a 3/4-perspective folded or cupped botanical blade/husk along a quadratic Bezier.
    ramp: [outline, deep_shadow, mid_shadow, mid, lit, bright, specular]
    """
    w, h = img.size
    samples = sample_quad_bezier(p0, p1, p2, steps=60)
    xs = [s[0] for s in samples]
    ys = [s[1] for s in samples]
    pad = int(math.ceil(max_half_w)) + 2
    x0 = max(0, int(min(xs)) - pad)
    x1 = min(w - 1, int(max(xs)) + pad)
    y0 = max(0, int(min(ys)) - pad)
    y1 = min(h - 1, int(max(ys)) + pad)

    mask = {}
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            best_d2 = 1e9
            best_s = None
            for s in samples:
                dx = x - s[0]
                dy = y - s[1]
                d2 = dx * dx + dy * dy
                if d2 < best_d2:
                    best_d2 = d2
                    best_s = s
            bx, by, nx, ny, t = best_s
            dist = math.sqrt(best_d2)
            # Spear / bract width profile: sturdy base, broad belly, sharp pointed tip
            if t < 0.25:
                u = t / 0.25
                hw = max_half_w * (base_ratio + (1.0 - base_ratio) * math.sin(u * math.pi * 0.5))
            else:
                u = (t - 0.25) / 0.75
                hw = max_half_w * ((1.0 - u) ** sharp_power)
            hw = max(0.48, hw)
            if dist <= hw:
                signed_up = (x - bx) * nx + (y - by) * ny
                rel = signed_up / max(0.6, hw)  # +1 on top/left lit edge, -1 on bottom/right edge
                mask[(x, y)] = (t, rel, dist, hw)

    for (x, y), (t, rel, dist, hw) in mask.items():
        if is_4_boundary(mask, x, y, w, h):
            set_px(img, x, y, ramp[0])
            continue

        if cupped:
            # Pale cupped inner face (for peeled corn husks)
            if rel > 0.25:
                col = ramp[5] if t < 0.72 else ramp[4]
            elif rel > -0.25:
                col = ramp[6] if (0.15 < t < 0.65) else ramp[5]
            elif rel > -0.65:
                col = ramp[3]
            else:
                col = ramp[2] if t < 0.7 else ramp[1]
        else:
            # Folded spear/strap leaf: bright upper plane + specular fold crease + shaded lower flank
            if -0.15 <= rel <= 0.28 and 0.18 < t < 0.78:
                col = ramp[6] if (0.28 < t < 0.62) else ramp[5]
            elif rel > 0.28:
                col = ramp[5] if t < 0.68 else ramp[4]
            elif rel > -0.35:
                col = ramp[3] if t < 0.75 else ramp[4]
            elif rel > -0.72:
                col = ramp[2]
            else:
                col = ramp[1]

        if t < 0.12:
            # Subtle ambient occlusion near clump base
            col = ramp[2] if rel >= 0 else ramp[1]
        set_px(img, x, y, col)


def draw_stout_stalk(img, p0, p1, p2, half_w, ramp, top_shadow_y=None):
    """
    Draws a cylindrical 3px-wide stout stalk shaded left-to-right with dark right outline.
    ramp: [outline, shadow, mid, lit, bright]
    """
    w, h = img.size
    samples = sample_quad_bezier(p0, p1, p2, steps=64)
    mask = {}
    for y in range(h):
        for x in range(w):
            best_d2 = 1e9
            best_s = None
            for s in samples:
                dx = x - s[0]
                dy = y - s[1]
                d2 = dx * dx + dy * dy
                if d2 < best_d2:
                    best_d2 = d2
                    best_s = s
            dist = math.sqrt(best_d2)
            if dist <= half_w:
                bx = best_s[0]
                mask[(x, y)] = x - bx

    for (x, y), dx in mask.items():
        in_cast_shadow = top_shadow_y is not None and y <= top_shadow_y
        if (x + 1, y) not in mask:
            col = ramp[0]
        elif (x - 1, y) not in mask:
            col = ramp[1] if in_cast_shadow else ramp[3]
        else:
            if in_cast_shadow:
                col = ramp[1]
            elif dx < -0.15:
                col = ramp[4]
            else:
                col = ramp[2]
        set_px(img, x, y, col)


def stamp_template(img, ox, oy, rows, legend):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                set_px(img, ox + dx, oy + dy, legend[ch])


def build_split_tulips():
    """
    fa-garden-split-tulips (32x32):
    Three broad tulip cups stand at uneven heights above folded spear leaves,
    with cream outer petals opening around crimson centers.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque contact shadow + small earthy base anchor
    draw_contact_shadow(img, 15.5, 28.5, 9.8, 2.3, PAL["soil"][0], PAL["soil"][1])
    draw.rectangle([12, 27, 18, 28], fill=PAL["soil"][0])
    set_px(img, 9, 28, PAL["soil"][2])
    set_px(img, 21, 28, PAL["soil"][2])

    leaf_ramp = [
        PAL["foliage"][0],  # outline
        PAL["foliage"][1],  # deep fold shadow
        PAL["foliage"][2],  # mid shadow
        PAL["foliage"][3],  # mid green
        PAL["foliage"][4],  # lit blade
        PAL["foliage"][5],  # bright top plane
        PAL["foliage"][6],  # specular fold ridge
    ]
    cool_leaf_ramp = [
        PAL["foliage"][0],
        PAL["green"][1],
        PAL["foliage"][2],
        PAL["green"][2],
        PAL["foliage"][4],
        PAL["foliage"][5],
        PAL["foliage"][6],
    ]

    # Back tier of folded spear leaves
    draw_folded_blade(img, (14.5, 27.0), (15.0, 19.5), (16.5, 13.0), 2.3, cool_leaf_ramp)
    draw_folded_blade(img, (13.5, 27.0), (8.5, 20.5), (3.0, 16.5), 2.5, cool_leaf_ramp)
    draw_folded_blade(img, (17.5, 27.0), (23.0, 21.0), (29.0, 17.5), 2.6, cool_leaf_ramp)

    # Three stout stems rising to uneven heights
    stem_ramp = [
        PAL["foliage"][0],
        PAL["foliage"][2],
        PAL["foliage"][3],
        PAL["foliage"][4],
        PAL["foliage"][5],
    ]
    draw_stout_stalk(img, (13.5, 11.0), (14.0, 19.0), (14.8, 27.0), 1.35, stem_ramp, top_shadow_y=13)
    draw_stout_stalk(img, (25.0, 15.0), (22.5, 21.5), (17.0, 27.0), 1.35, stem_ramp, top_shadow_y=17)
    draw_stout_stalk(img, (8.0, 20.5), (10.5, 24.5), (13.8, 27.5), 1.35, stem_ramp, top_shadow_y=22)

    # Foreground broad folded spear leaves overlapping lower stems in 3/4 view
    draw_folded_blade(img, (14.0, 28.0), (8.0, 24.0), (2.0, 24.5), 2.8, leaf_ramp)
    draw_folded_blade(img, (16.8, 28.0), (22.8, 24.0), (29.0, 25.0), 2.8, leaf_ramp)
    draw_folded_blade(img, (15.2, 28.5), (18.0, 22.5), (20.5, 19.0), 2.3, leaf_ramp)
    draw_folded_blade(img, (15.0, 28.5), (13.5, 27.0), (11.0, 29.0), 2.1, leaf_ramp)

    # Legend for broad split tulip cups (cream outer petals opening around crimson centers)
    tulip_legend = {
        "C": PAL["cream"][0],    # dark cream outline
        "d": PAL["cream"][1],    # deep cream base shadow
        "s": PAL["cream"][2],    # right/crease shadow cream
        "m": PAL["cream"][3],    # mid-warm cream
        "l": PAL["cream"][4],    # light cream
        "h": PAL["cream"][5],    # bright sunlit cream
        "W": PAL["cream"][6],    # top-left petal highlight
        "K": PAL["maple"][0],    # darkest crimson rim/throat outline
        "M": PAL["maple"][1],    # deep crimson throat
        "r": PAL["red"][1],      # inner crimson shadow
        "R": PAL["red"][2],      # rich crimson mid
        "B": PAL["red"][3],      # bright crimson inner bowl
        "P": PAL["red"][4],      # sunlit inner crimson rim
        "p": PAL["pink"][3],     # soft crimson-cream blush at petal split
        "Y": PAL["yellow"][4],   # golden anther pinpoint in throat
        "G": PAL["foliage"][0],  # dark calyx outline
        "g": PAL["foliage"][3],  # calyx mid green
        "L": PAL["foliage"][5],  # calyx lit green
    }

    # Cup 1: Tallest (upper-center-left, x=8..19, y=1..11)
    cup_tall = [
        ".CC..KK..CC.",
        "CWhCKRBKChmC",
        "CWhKrRBPKhmC",
        "CWhrKYRBrlmC",
        "CWhhKMpKhlsC",
        "CWWhlCshhlsC",
        ".CWhhlshlssC",
        ".ChhlldlmsdC",
        "..ChlmdmsdC.",
        "...CCdddCC..",
        "....GLggG...",
    ]

    # Cup 2: Medium height (right, x=20..30, y=6..15)
    cup_mid = [
        ".CC.KKK.CC.",
        "CWhKrRBKhmC",
        "CWhrKYPrlmC",
        "CWhKMRpKlsC",
        "CWhhCshlmsC",
        "CWhllshlsdC",
        ".ChlmdmsdC.",
        "..ClmdsdC..",
        "...CCdCC...",
        "....GLgG...",
    ]

    # Cup 3: Lowest / foreground-left (x=2..13, y=12..21)
    cup_low = [
        ".CC.KKKK.CC.",
        "CWhKrRBPKhmC",
        "CWhrRYBPrlmC",
        "CWhKMKRpKlsC",
        "CWWhlCshhlsC",
        ".CWhhlshlsdC",
        ".ChhlmdmsdC.",
        "..ClmmdsdC..",
        "...CCdddCC..",
        "....GLggG...",
    ]

    stamp_template(img, 8, 1, cup_tall, tulip_legend)
    stamp_template(img, 20, 6, cup_mid, tulip_legend)
    stamp_template(img, 2, 12, cup_low, tulip_legend)

    return img


def draw_allium_globe(img, cx, cy, radius, seed_val):
    """
    Draws a spherical violet allium flower head composed of dense starry florets
    lit from the top-left in 3/4 view.
    """
    w, h = img.size
    rng = random.Random(seed_val)
    r_pad = int(math.ceil(radius)) + 2
    x0 = max(0, int(cx - r_pad))
    x1 = min(w - 1, int(cx + r_pad))
    y0 = max(0, int(cy - r_pad))
    y1 = min(h - 1, int(cy + r_pad))

    mask = {}
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = x - cx
            dy = y - cy
            ang = math.atan2(dy, dx)
            # Subtle floret-cluster scalloping along spherical silhouette
            bump = 0.34 * math.cos(9.0 * ang + seed_val) + 0.18 * math.sin(14.0 * ang)
            eff_r = radius + bump
            dist = math.hypot(dx, dy)
            if dist <= eff_r:
                nx = dx / max(1.0, radius)
                ny = dy / max(1.0, radius)
                n2 = nx * nx + ny * ny
                nz = math.sqrt(max(0.04, 1.0 - min(0.96, n2)))
                # Top-left-front light vector
                lit = (-0.52 * nx) + (-0.58 * ny) + (0.63 * nz)
                mask[(x, y)] = (nx, ny, lit)

    # Cool + warm violet floret ramps for rich botanical purple-violet umbels
    cool_violet = [
        PAL["ink"][1],       # 0 deep violet recess
        PAL["ink"][2],       # 1 dark muted violet
        PAL["navy"][3],      # 2 indigo-violet shadow
        PAL["navy"][4],      # 3 mid periwinkle-violet
        PAL["navy"][5],      # 4 light lavender-violet
        PAL["white"][2],     # 5 pale lilac petal
        PAL["white"][3],     # 6 bright lilac tip
    ]
    warm_violet = [
        PAL["ink"][1],       # 0 deep violet recess
        PAL["rooftile"][1],  # 1 deep plum-violet
        PAL["pink"][1],      # 2 dark red-violet
        PAL["white"][0],     # 3 dusty violet
        PAL["pink"][2],      # 4 orchid violet
        PAL["pink"][3],      # 5 bright orchid-lavender
        PAL["white"][3],     # 6 bright lilac tip
    ]

    for (x, y), (nx, ny, lit) in mask.items():
        if is_4_boundary(mask, x, y, w, h):
            # Material-specific dark violet outline, darker on bottom-right
            if nx + ny > 0.25:
                set_px(img, x, y, PAL["ink"][0])
            elif nx + ny < -0.35:
                set_px(img, x, y, PAL["ink"][2])
            else:
                set_px(img, x, y, PAL["ink"][1])
            continue

        # Base shade index from 3D sphere lighting (1..5)
        base_idx = int(round((lit + 0.35) / 1.35 * 4.4)) + 1
        base_idx = max(1, min(5, base_idx))

        # Discrete starry floret lattice across the sphere
        gx = (x + (y & 1)) % 3
        gy = y % 3
        is_star_center = (gx == 1 and gy == 1)
        is_star_petal = (gx == 1 and gy == 0) or (gx == 0 and gy == 1)
        is_crevice = (gx == 2 and gy == 2)

        if is_star_center:
            idx = min(6, base_idx + 1)
        elif is_star_petal:
            idx = base_idx
        elif is_crevice:
            idx = max(0, base_idx - 2)
        else:
            idx = max(1, base_idx - 1 + (1 if rng.random() < 0.25 else 0))

        # Subtle green pedicel hint deep near umbel core
        if abs(nx) < 0.22 and abs(ny) < 0.22 and is_crevice:
            set_px(img, x, y, PAL["midori"][2])
        else:
            ramp = warm_violet if ((x * 3 + y * 5 + seed_val) % 3 == 0) else cool_violet
            set_px(img, x, y, ramp[idx])


def build_globe_alliums():
    """
    fa-garden-globe-alliums (32x48):
    Two violet flower globes on stout stalks rise a head apart above a low fan
    of blue-green onion leaves.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque contact shadow under the low onion-leaf rosette
    draw_contact_shadow(img, 15.5, 43.8, 11.2, 2.5, PAL["soil"][0], PAL["soil"][1])
    draw.rectangle([12, 42, 19, 44], fill=PAL["soil"][0])
    set_px(img, 10, 44, PAL["soil"][2])
    set_px(img, 21, 44, PAL["soil"][2])

    # Glaucous blue-green onion leaf ramps
    bg_leaf_back = [
        PAL["midori"][0],  # dark blue-green outline
        PAL["teal"][1],    # deep blue-green shadow
        PAL["midori"][2],  # mid shadow
        PAL["teal"][2],    # cool blue-green mid
        PAL["midori"][4],  # lit glaucous green
        PAL["teal"][4],    # bright blue-green
        PAL["midori"][6],  # pale waxy highlight
    ]
    bg_leaf_front = [
        PAL["midori"][0],
        PAL["midori"][1],
        PAL["teal"][2],
        PAL["midori"][3],
        PAL["teal"][3],
        PAL["teal"][4],
        PAL["midori"][6],
    ]

    # Low back fan of blue-green onion leaves
    draw_folded_blade(img, (14.5, 40.5), (9.0, 34.0), (3.0, 35.0), 2.3, bg_leaf_back)
    draw_folded_blade(img, (15.0, 40.0), (11.5, 33.5), (7.5, 31.5), 2.1, bg_leaf_back)
    draw_folded_blade(img, (16.0, 40.0), (16.0, 35.0), (15.5, 32.0), 1.9, bg_leaf_back)
    draw_folded_blade(img, (17.0, 40.0), (20.5, 33.5), (24.5, 31.5), 2.1, bg_leaf_back)
    draw_folded_blade(img, (17.5, 40.5), (23.0, 34.5), (29.0, 35.5), 2.3, bg_leaf_back)

    # Two stout green stalks rising to globes spaced a full head apart
    stalk_ramp = [
        PAL["midori"][0],
        PAL["midori"][2],
        PAL["foliage"][3],
        PAL["midori"][4],
        PAL["foliage"][5],
    ]
    # Left taller stalk (up to y=15)
    draw_stout_stalk(img, (9.0, 15.0), (10.5, 28.0), (14.2, 41.0), 1.45, stalk_ramp, top_shadow_y=18)
    # Right lower stalk (up to y=24, a head lower than left globe)
    draw_stout_stalk(img, (23.0, 24.5), (21.2, 33.5), (17.5, 41.0), 1.45, stalk_ramp, top_shadow_y=27)

    # Low front fan of fleshy blue-green onion leaves arching outward & downward
    draw_folded_blade(img, (14.2, 41.2), (7.5, 38.5), (2.0, 42.0), 2.5, bg_leaf_front)
    draw_folded_blade(img, (17.8, 41.2), (24.5, 38.5), (29.5, 42.0), 2.5, bg_leaf_front)
    draw_folded_blade(img, (14.8, 41.5), (10.2, 42.8), (5.5, 45.2), 2.4, bg_leaf_front)
    draw_folded_blade(img, (17.2, 41.5), (21.8, 42.8), (26.0, 45.2), 2.4, bg_leaf_front)
    draw_folded_blade(img, (16.0, 41.5), (16.0, 43.8), (15.5, 46.0), 2.5, bg_leaf_front)

    # Small pale green spathe bracts right beneath each flower globe
    for sx, sy in ((9, 16), (23, 25)):
        set_px(img, sx - 1, sy, PAL["midori"][5])
        set_px(img, sx, sy, PAL["midori"][3])
        set_px(img, sx + 1, sy, PAL["midori"][0])

    # Two violet flower globes rising a head apart:
    # Globe 1 (taller, upper-left): center (9.0, 9.0), radius 6.7 -> y=2..16
    draw_allium_globe(img, 9.0, 9.0, 6.65, seed_val=7)
    # Globe 2 (lower by a head, mid-right): center (23.0, 19.0), radius 6.2 -> y=13..25
    draw_allium_globe(img, 23.0, 19.0, 6.2, seed_val=19)

    return img


def draw_soil_bed(img):
    """
    Draws an organic 3/4 garden soil mound on the lower two-thirds of a 32x32 tile.
    """
    w, h = img.size
    rng = random.Random(101)
    ellipses = [
        (15.5, 21.8, 13.0, 7.8),
        (7.5, 21.2, 5.5, 5.2),
        (23.5, 21.5, 5.5, 5.2),
        (15.5, 24.8, 10.5, 5.0),
        (15.5, 17.5, 9.5, 4.8),
    ]
    mask = set()
    for y in range(10, 31):
        for x in range(2, 30):
            for cx, cy, rx, ry in ellipses:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    mask.add((x, y))
                    break

    for (x, y) in mask:
        if is_4_boundary(mask, x, y, w, h):
            set_px(img, x, y, PAL["soil"][0])
            continue

        # Top-left lit crumbly earth grading down to shaded front/right soil edge
        nx = (x - 15.5) / 13.5
        ny = (y - 21.0) / 8.5
        shade = (-0.45 * nx) + (-0.75 * ny) + (rng.uniform(-0.18, 0.18))
        if shade > 0.36:
            col = PAL["soil"][4]
        elif shade > 0.05:
            col = PAL["soil"][3]
        elif shade > -0.32:
            col = PAL["soil"][2]
        else:
            col = PAL["soil"][1]
        set_px(img, x, y, col)

    # Extra clod highlights on exposed upper-left/upper-right earth
    for px, py, c in (
        (5, 18, PAL["soil"][4]), (6, 18, PAL["soil"][3]),
        (25, 18, PAL["soil"][3]), (4, 21, PAL["soil"][3]),
        (11, 28, PAL["soil"][2]), (20, 28, PAL["soil"][1]),
    ):
        if (px, py) in mask:
            set_px(img, px, py, c)


def draw_corn_ear(img, x0, y0, x1, y1, max_r):
    """
    Draws a plump golden ear of corn from base (x0, y0) to rounded tip (x1, y1)
    with 3/4 cylindrical top-left lighting and crisp staggered kernel rows.
    """
    w, h = img.size
    ax = x1 - x0
    ay = y1 - y0
    length = math.hypot(ax, ay) or 1.0
    ux, uy = ax / length, ay / length
    # Perpendicular across cob width
    px_v, py_v = -uy, ux

    # Cast soft opaque contact shadow onto the soil just below/right of the ear
    for y in range(h):
        for x in range(w):
            sx, sy = x - 1.2, y - 1.4
            proj = (sx - x0) * ux + (sy - y0) * uy
            t = proj / length
            if -0.05 <= t <= 1.02:
                lat = (sx - x0) * px_v + (sy - y0) * py_v
                if t < 0.5:
                    rt = max_r * (0.82 + 0.18 * math.sin(max(0.0, t) / 0.5 * math.pi * 0.5))
                else:
                    u = min(1.0, (t - 0.5) / 0.53)
                    rt = max_r * math.sqrt(max(0.0, 1.0 - u * u))
                if abs(lat) <= rt + 0.4:
                    r0, g0, b0, a0 = img.getpixel((x, y))
                    if a0 == 255:
                        set_px(img, x, y, PAL["soil"][0] if abs(lat) <= rt * 0.7 else PAL["soil"][1])

    mask = {}
    for y in range(h):
        for x in range(w):
            proj = (x - x0) * ux + (y - y0) * uy
            t = proj / length
            if -0.02 <= t <= 1.02:
                lat = (x - x0) * px_v + (y - y0) * py_v
                if t < 0.45:
                    u = max(0.0, t) / 0.45
                    rt = max_r * (0.80 + 0.20 * math.sin(u * math.pi * 0.5))
                else:
                    u = min(1.0, (t - 0.45) / 0.57)
                    rt = max_r * math.sqrt(max(0.0, 1.0 - (u ** 1.85)))
                if abs(lat) <= rt and rt >= 0.45:
                    mask[(x, y)] = (t, proj, lat, rt)

    # Golden kernel ramp (dark outline -> warm amber shadow -> rich gold -> sunlit kernel crown)
    cob_outline = PAL["yellow"][0]
    kernel_ramp = [
        PAL["yellow"][1],   # 0 deep shadow flank
        PAL["orange"][3],   # 1 warm amber groove / lower curve
        PAL["yellow"][2],   # 2 dark golden kernel
        PAL["orange"][4],   # 3 rich warm golden kernel
        PAL["yellow"][3],   # 4 bright golden mid
        PAL["yellow"][4],   # 5 sunlit yellow-gold kernel
        PAL["yellow"][5],   # 6 plump top-left kernel crown highlight
    ]

    for (x, y), (t, proj, lat, rt) in mask.items():
        if is_4_boundary(mask, x, y, w, h):
            set_px(img, x, y, cob_outline)
            continue

        # 3D cylinder normal in screen space
        phi = max(-0.96, min(0.96, lat / max(1.0, rt)))
        nz = math.sqrt(max(0.05, 1.0 - phi * phi))
        tip_pull = max(0.0, (t - 0.72) / 0.28) * 0.45
        nx = phi * px_v + tip_pull * ux
        ny = phi * py_v + tip_pull * uy
        lit = (-0.58 * nx) + (-0.60 * ny) + (0.55 * nz)

        base_idx = int(round((lit + 0.35) / 1.30 * 4.5)) + 1
        base_idx = max(1, min(5, base_idx))

        # Staggered plump kernel grid along cob local (proj, lat) coordinates
        row_num = int(round(lat / 1.65))
        lat_dist = abs(lat / 1.65 - row_num)
        ring_mod = (proj + 0.85 * (row_num & 1)) % 2.1

        if ring_mod < 0.52 or lat_dist > 0.39:
            # Warm groove between plump kernels
            idx = max(0, base_idx - 2 if base_idx >= 3 else base_idx - 1)
        elif 0.85 <= ring_mod <= 1.65 and lat_dist <= 0.26:
            # Plump rounded kernel crown
            idx = min(6, base_idx + 1)
        else:
            idx = base_idx

        set_px(img, x, y, kernel_ramp[idx])

    # Tiny tuft of pale corn silk peeking out of the ear tip
    sx1 = round(x1 + ux * 0.9)
    sy1 = round(y1 + uy * 0.9)
    set_px(img, sx1, sy1, PAL["straw"][3])
    set_px(img, round(x1 + ux * 0.4 - uy * 0.6), round(y1 + uy * 0.4 + ux * 0.6), PAL["straw"][4])


def build_corn_husks():
    """
    fa-garden-corn-husks (32x32):
    Three plump golden ears rest in a fan on the soil, with pale green husks
    peeled back in broad points around their bases.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Grounded 3/4 garden soil mound
    draw_soil_bed(img)

    # Pale green husk ramp (moss + pale midori/straw highlights)
    husk_ramp = [
        PAL["moss"][0],    # 0 dark husk outline
        PAL["moss"][1],    # 1 deep husk shadow
        PAL["moss"][2],    # 2 shaded outer husk green
        PAL["moss"][3],    # 3 mid olive-pale green
        PAL["moss"][4],    # 4 pale green blade
        PAL["moss"][5],    # 5 bright pale green inner husk
        PAL["midori"][7],  # 6 palest inner husk sheen
    ]

    # 2. Back & side peeled-back pale green husks fanning out in broad points on the soil
    draw_folded_blade(img, (11.5, 19.5), (6.5, 17.0), (2.5, 15.5), 2.3, husk_ramp, base_ratio=0.55, cupped=True)
    draw_folded_blade(img, (19.5, 19.5), (24.5, 17.0), (28.5, 15.5), 2.3, husk_ramp, base_ratio=0.55, cupped=True)
    # Inner pale husk sheaths cradling between the fanned ears
    draw_folded_blade(img, (13.5, 19.0), (11.8, 14.0), (10.5, 10.5), 1.9, husk_ramp, base_ratio=0.5, cupped=True)
    draw_folded_blade(img, (17.5, 19.0), (19.2, 14.0), (20.5, 10.5), 1.9, husk_ramp, base_ratio=0.5, cupped=True)
    # Broad lower-left and lower-right side husk points
    draw_folded_blade(img, (11.5, 21.0), (6.5, 22.0), (2.5, 23.0), 2.6, husk_ramp, base_ratio=0.6, sharp_power=0.78, cupped=True)
    draw_folded_blade(img, (19.5, 21.0), (24.5, 22.0), (28.5, 23.0), 2.6, husk_ramp, base_ratio=0.6, sharp_power=0.78, cupped=True)

    # 3. Three plump golden ears resting in a fan on the soil
    draw_corn_ear(img, 11.8, 20.2, 5.5, 6.5, max_r=3.35)
    draw_corn_ear(img, 19.2, 20.2, 25.5, 6.5, max_r=3.35)
    draw_corn_ear(img, 15.5, 20.5, 15.5, 3.0, max_r=3.65)

    # 4. Foreground peeled-back pale green husks wrapping bases in broad points
    draw_folded_blade(img, (11.2, 19.8), (8.5, 24.0), (6.0, 27.5), 2.6, husk_ramp, base_ratio=0.65, sharp_power=0.75, cupped=True)
    draw_folded_blade(img, (19.8, 19.8), (22.5, 24.0), (25.0, 27.5), 2.6, husk_ramp, base_ratio=0.65, sharp_power=0.75, cupped=True)
    draw_folded_blade(img, (15.5, 19.8), (15.5, 24.5), (15.5, 29.0), 3.1, husk_ramp, base_ratio=0.70, sharp_power=0.72, cupped=True)

    # Pale inner husk collars hugging each cob's base transition
    for bx, by in ((9, 19), (10, 19), (14, 19), (15, 19), (16, 19), (20, 19), (21, 19)):
        set_px(img, bx, by, PAL["straw"][5])
        set_px(img, bx, by + 1, PAL["moss"][5])

    return img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")

    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-garden-split-tulips", 32, 32, build_split_tulips),
        ("fa-garden-globe-alliums", 32, 48, build_globe_alliums),
        ("fa-garden-corn-husks", 32, 32, build_corn_husks),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()