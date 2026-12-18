import math
import os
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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


RAMP = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {rgb for cols in RAMP.values() for rgb in cols}


def put_px(img, x, y, rgb):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def new_mask(w, h):
    return [[False] * w for _ in range(h)]


def mask_ellipse(mask, cx, cy, rx, ry):
    h = len(mask)
    w = len(mask[0])
    if rx <= 0 or ry <= 0:
        return
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        dy = (y - cy) / ry
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            if dx * dx + dy * dy <= 1.0:
                mask[y][x] = True


def mask_polygon(mask, pts):
    h = len(mask)
    w = len(mask[0])
    tmp = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(tmp)
    draw.polygon(pts, fill=255)
    px = tmp.load()
    for y in range(h):
        for x in range(w):
            if px[x, y] > 0:
                mask[y][x] = True


def sample_quad_bezier(p0, p1, p2, hw_fn, steps=72):
    samples = []
    for i in range(steps + 1):
        t = i / float(steps)
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
        tx = 2.0 * mt * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
        ty = 2.0 * mt * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
        tlen = math.hypot(tx, ty)
        if tlen < 1e-6:
            nx, ny = 0.0, -1.0
        else:
            nx, ny = -ty / tlen, tx / tlen
            if ny > 0:
                nx, ny = -nx, -ny
        hw = max(0.45, hw_fn(t))
        samples.append((bx, by, t, hw, nx, ny))
    return samples


def mask_from_samples(mask, samples, ry_scale=1.0):
    for bx, by, _t, hw, _nx, _ny in samples:
        mask_ellipse(mask, bx, by, hw, hw * ry_scale)


def is_outline_px(mask, x, y):
    h = len(mask)
    w = len(mask[0])
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def closest_sample(x, y, samples):
    best = samples[0]
    best_d2 = 1e9
    for s in samples:
        dx = x - s[0]
        dy = y - s[1]
        d2 = dx * dx + dy * dy
        if d2 < best_d2:
            best_d2 = d2
            best = s
    return best


def draw_contact_shadow(img, ellipses):
    w, h = img.size
    m_outer = new_mask(w, h)
    m_inner = new_mask(w, h)
    for cx, cy, rx, ry in ellipses:
        mask_ellipse(m_outer, cx, cy, rx, ry)
        mask_ellipse(m_inner, cx, cy, max(1.0, rx - 1.6), max(0.7, ry - 0.7))
    ink = RAMP["ink"]
    for y in range(h):
        for x in range(w):
            if m_inner[y][x]:
                put_px(img, x, y, ink[0])
            elif m_outer[y][x]:
                put_px(img, x, y, ink[1])


# ==============================================================================
# SPRITE 1: fa-wilds-split-reed-plume (32x32)
# ==============================================================================
def draw_broad_blade(img, p0, p1, p2, max_hw, ramp, is_back=False, light_shift=0):
    w, h = img.size
    mask = new_mask(w, h)

    def hw_fn(t):
        if t < 0.35:
            return 1.2 + (max_hw - 1.2) * math.sin((t / 0.35) * (math.pi * 0.5))
        return max_hw * math.cos(((t - 0.35) / 0.65) * (math.pi * 0.48))

    samples = sample_quad_bezier(p0, p1, p2, hw_fn, steps=64)
    mask_from_samples(mask, samples, ry_scale=0.95)

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if is_outline_px(mask, x, y):
                put_px(img, x, y, ramp[0])
                continue
            bx, by, t, hw, nx, ny = closest_sample(x, y, samples)
            dx = x - bx
            dy = y - by
            across = (dx * nx + dy * ny) / max(0.8, hw)
            arch_top = math.sin(min(1.0, max(0.0, t * 1.15)) * math.pi)
            front_droop = max(0.0, (t - 0.58) / 0.42)

            val = 2.6 + 1.1 * across + 0.9 * arch_top - 1.4 * front_droop + light_shift
            if x < 16:
                val += 0.35
            else:
                val -= 0.2

            if abs(across) < 0.24 and 0.15 < t < 0.85:
                val += 0.65 if arch_top > 0.45 else -0.55

            if is_back:
                val -= 0.9

            idx = int(round(val))
            max_idx = 4 if is_back else (len(ramp) - 1)
            idx = max(1, min(max_idx, idx))
            put_px(img, x, y, ramp[idx])


def draw_reed_stalk(img, p0, p1, p2):
    w, h = img.size
    straw = RAMP["straw"]
    mask = new_mask(w, h)
    samples = sample_quad_bezier(p0, p1, p2, lambda t: 1.55 - 0.25 * t, steps=48)
    mask_from_samples(mask, samples)
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if is_outline_px(mask, x, y):
                put_px(img, x, y, straw[0])
                continue
            bx, _by, t, _hw, _nx, _ny = closest_sample(x, y, samples)
            if abs(y - 17) == 0:
                put_px(img, x, y, straw[1] if x >= bx else straw[4])
            elif x <= bx - 0.2:
                put_px(img, x, y, straw[4] if t < 0.7 else straw[5])
            elif x <= bx + 0.45:
                put_px(img, x, y, straw[3])
            else:
                put_px(img, x, y, straw[1])


def draw_reed_plume(img, p0, p1, p2, is_left=True):
    w, h = img.size
    cream = RAMP["cream"]
    mask = new_mask(w, h)

    def hw_fn(t):
        if t < 0.22:
            return 1.5 + 2.2 * (t / 0.22)
        if t < 0.68:
            return 3.7 - 0.25 * ((t - 0.22) / 0.46)
        return 3.45 * (1.0 - 0.62 * ((t - 0.68) / 0.32))

    samples = sample_quad_bezier(p0, p1, p2, hw_fn, steps=80)
    mask_from_samples(mask, samples, ry_scale=0.96)

    # Add scalloped feathery tufts along upper crest and drooping belly
    tuft_ts = [0.16, 0.28, 0.40, 0.52, 0.64, 0.76, 0.88]
    for idx_t, target_t in enumerate(tuft_ts):
        s = samples[int(target_t * (len(samples) - 1))]
        bx, by, _t, hw, nx, ny = s
        # Upper puff
        ux = bx + nx * (hw * 0.62)
        uy = by + ny * (hw * 0.62)
        mask_ellipse(mask, ux, uy, 1.85, 1.65)
        # Lower drooping puff
        lx = bx - nx * (hw * 0.58)
        ly = by - ny * (hw * 0.58) + (0.45 if idx_t % 2 == 0 else 0.15)
        mask_ellipse(mask, lx, ly, 1.75, 1.85)

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if is_outline_px(mask, x, y):
                put_px(img, x, y, cream[0])
                continue

            bx, by, t, hw, _nx, _ny = closest_sample(x, y, samples)
            dx = (x - bx) / max(1.0, hw)
            dy = (y - by) / max(1.0, hw)

            # Top-left lighting across 3/4 thick curved plume
            light = -0.78 * dy - 0.36 * dx
            if is_left:
                light += 0.08 * (1.0 - t)
            else:
                light -= 0.06 * t

            # Deterministic feathery seed-cluster pattern
            cluster = 0.24 * math.sin(t * 21.0 + dy * 3.2) + 0.16 * math.cos(x * 1.6 - y * 1.4)
            score = light + cluster

            # Subtle central rachis stem trace near base of plume
            if t < 0.26 and abs(dy - 0.18) < 0.24:
                score -= 0.42

            if score > 0.50:
                c = cream[6]
            elif score > 0.22:
                c = cream[5]
            elif score > -0.05:
                c = cream[4]
            elif score > -0.32:
                c = cream[3]
            elif score > -0.58:
                c = cream[2]
            else:
                c = cream[1]
            put_px(img, x, y, c)


def build_split_reed_plume():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    teal = RAMP["teal"]

    # Ground contact shadow
    draw_contact_shadow(img, [(15.5, 28.8, 9.2, 1.9)])

    # Back compact fan of broad blue-green blades
    draw_broad_blade(img, (15.5, 25.0), (15.5, 18.8), (15.8, 13.5), 2.5, teal, is_back=True)
    draw_broad_blade(img, (14.0, 25.2), (9.0, 17.8), (3.5, 18.5), 2.4, teal, is_back=True)
    draw_broad_blade(img, (17.0, 25.2), (22.0, 17.8), (27.5, 18.5), 2.4, teal, is_back=True)

    # Two sturdy reed stalks splitting outward
    draw_reed_stalk(img, (14.8, 24.0), (13.6, 17.5), (12.2, 12.5))
    draw_reed_stalk(img, (16.5, 24.0), (17.7, 17.8), (19.0, 13.0))

    # Two heavy cream reed plumes bending in opposite directions
    draw_reed_plume(img, (12.8, 13.2), (8.0, -0.4), (2.2, 13.0), is_left=True)
    draw_reed_plume(img, (18.5, 13.6), (23.4, 0.3), (29.2, 13.8), is_left=False)

    # Front & side compact fan of broad 3/4 blue-green blades
    draw_broad_blade(img, (13.8, 25.6), (7.5, 19.6), (1.8, 23.8), 2.75, teal, light_shift=0.35)
    draw_broad_blade(img, (17.2, 25.6), (23.5, 19.6), (29.2, 23.8), 2.75, teal, light_shift=-0.1)
    draw_broad_blade(img, (14.5, 25.6), (10.0, 21.6), (6.0, 27.8), 2.85, teal, light_shift=0.25)
    draw_broad_blade(img, (16.5, 25.6), (21.0, 21.6), (25.0, 27.8), 2.85, teal, light_shift=-0.15)
    draw_broad_blade(img, (15.5, 24.8), (15.5, 21.4), (15.5, 29.2), 3.15, teal, light_shift=0.2)

    return img


# ==============================================================================
# SPRITE 2: fa-wilds-hazel-nut-cluster (32x16)
# ==============================================================================
def draw_hazelnut(img, cx, cy, rx, ry, tip_x, tip_y, light_bias=0.0):
    w, h = img.size
    cha = RAMP["cha"]
    cedar = RAMP["cedar"]
    mask = new_mask(w, h)

    # Plump nut shell dome smoothly tapering to round protruding front tip
    mask_ellipse(mask, cx, cy, rx, ry)
    for i in range(1, 9):
        t = i / 8.0
        px = cx + (tip_x - cx) * t
        py = cy + (tip_y - cy) * t
        rr_x = rx * (1.0 - 0.56 * t)
        rr_y = ry * (1.0 - 0.60 * t)
        mask_ellipse(mask, px, py, max(1.45, rr_x), max(1.35, rr_y))

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if is_outline_px(mask, x, y):
                put_px(img, x, y, cha[0])
                continue

            nx = (x - cx) / max(1.0, rx)
            ny = (y - cy) / max(1.0, ry)
            r2 = nx * nx + ny * ny
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, r2 * 0.72)))

            # Protruding round dusty-pale tip at the front apex
            dist_tip = math.hypot(x - tip_x, y - (tip_y - 0.35))
            if dist_tip <= 1.25:
                put_px(img, x, y, cha[6] if x <= tip_x else cha[5])
                continue
            if dist_tip <= 1.85 and y >= tip_y - 1.2:
                put_px(img, x, y, cha[5] if x <= tip_x else cha[4])
                continue

            # Subtle pale basal scar rim at top-back where nut sits in husk
            if y <= int(round(cy - ry + 1.35)) and abs(nx) < 0.58:
                put_px(img, x, y, cedar[5] if nx < 0.15 else cedar[3])
                continue

            # Top-left directional lighting + longitudinal shell grain
            dot = -0.48 * nx - 0.58 * ny + 0.66 * nz + light_bias
            grain = 0.08 * math.sin((x - cx) * 2.2)
            spec = (-0.52 - nx) ** 2 + (-0.48 - ny) ** 2

            if spec < 0.14:
                c = cha[7]
            elif spec < 0.34 or dot + grain > 0.86:
                c = cha[6]
            elif dot + grain > 0.64:
                c = cha[5]
            elif dot + grain > 0.40:
                c = cha[4]
            elif dot + grain > 0.18:
                c = cha[3]
            elif dot + grain > -0.04:
                c = cha[2]
            else:
                c = cha[1]
            put_px(img, x, y, c)


def build_hazel_nut_cluster():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    w, h = img.size
    foliage = RAMP["foliage"]
    moss = RAMP["moss"]

    # Ground contact shadow beneath the three protruding nuts & husk
    draw_contact_shadow(
        img,
        [
            (8.2, 13.3, 5.2, 1.4),
            (22.8, 13.3, 5.2, 1.4),
            (15.5, 14.0, 5.6, 1.4),
        ],
    )

    # Single ragged green husk wrapping around back, top plane, and flanks
    husk_mask = new_mask(w, h)
    mask_ellipse(husk_mask, 15.5, 6.6, 12.8, 4.7)
    ragged_lobes = [
        [(4, 5), (2, 2), (7, 3)],
        [(7, 4), (9, 1), (12, 3)],
        [(12, 3), (15, 1), (18, 3)],
        [(18, 3), (22, 1), (24, 4)],
        [(23, 3), (28, 2), (27, 5)],
        [(6, 4), (1, 5), (4, 8)],
        [(5, 7), (1, 10), (5, 11)],
        [(6, 10), (3, 13), (9, 12)],
        [(25, 4), (30, 5), (27, 8)],
        [(26, 7), (30, 10), (26, 11)],
        [(25, 10), (28, 13), (22, 12)],
    ]
    for poly in ragged_lobes:
        mask_polygon(husk_mask, poly)

    for y in range(h):
        for x in range(w):
            if not husk_mask[y][x]:
                continue
            if is_outline_px(husk_mask, x, y):
                put_px(img, x, y, foliage[0])
                continue
            # 3/4 top plane of husk (y <= 5) vs pleated side cups
            pleat = math.sin((x - 15.5) * 1.15 + y * 0.4)
            top_factor = max(0.0, (6.2 - y) / 4.5)
            left_light = (16.0 - x) / 16.0
            val = 3.1 + 1.35 * top_factor + 0.85 * left_light + 0.75 * pleat
            idx = max(1, min(6, int(round(val))))
            put_px(img, x, y, foliage[idx])

    # Small woody-green attachment stem stub at top-back center of husk
    put_px(img, 14, 1, moss[0])
    put_px(img, 15, 1, moss[4])
    put_px(img, 16, 1, moss[2])
    put_px(img, 17, 1, moss[0])
    put_px(img, 15, 2, moss[5])
    put_px(img, 16, 2, moss[3])

    # Three oversized brown hazelnuts: side pair first, then center-front nut
    draw_hazelnut(img, 8.4, 8.2, 4.4, 4.0, 7.3, 12.6, light_bias=0.06)
    draw_hazelnut(img, 22.6, 8.2, 4.4, 4.0, 23.7, 12.6, light_bias=-0.05)
    draw_hazelnut(img, 15.5, 8.6, 4.7, 4.3, 15.5, 13.5, light_bias=0.04)

    # Ragged green husk teeth overlapping the upper seams & clefts between nuts
    cleft_mask = new_mask(w, h)
    cleft_polys = [
        [(10, 3), (13, 3), (11, 8)],
        [(18, 3), (21, 3), (20, 8)],
        [(5, 3), (8, 3), (6, 5)],
        [(14, 3), (17, 3), (15, 5)],
        [(23, 3), (26, 3), (25, 5)],
    ]
    for poly in cleft_polys:
        mask_polygon(cleft_mask, poly)

    for y in range(h):
        for x in range(w):
            if not cleft_mask[y][x]:
                continue
            if is_outline_px(cleft_mask, x, y):
                put_px(img, x, y, foliage[0])
            else:
                c = foliage[5] if x < 16 and y <= 5 else (foliage[4] if y <= 6 else foliage[3])
                put_px(img, x, y, c)

    return img


# ==============================================================================
# SPRITE 3: fa-wilds-wild-carrot-head (32x32)
# ==============================================================================
def draw_carrot_frond(img, p0, p1, p2, is_back=False, light_shift=0.0):
    w, h = img.size
    foliage = RAMP["foliage"]
    mask = new_mask(w, h)

    samples = sample_quad_bezier(p0, p1, p2, lambda t: 1.45 + 0.75 * math.sin(t * math.pi), steps=48)
    mask_from_samples(mask, samples, ry_scale=0.88)

    # Pinnate / feathery side lobes characteristic of wild carrot leaves
    for lobe_t, lobe_r in ((0.32, 1.55), (0.58, 1.65), (0.82, 1.35)):
        bx, by, _t, hw, nx, ny = samples[int(lobe_t * (len(samples) - 1))]
        mask_ellipse(mask, bx + nx * (hw + 0.65), by + ny * (hw + 0.5), lobe_r, lobe_r * 0.85)
        mask_ellipse(mask, bx - nx * (hw + 0.65), by - ny * (hw + 0.5), lobe_r, lobe_r * 0.85)

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if is_outline_px(mask, x, y):
                put_px(img, x, y, foliage[0])
                continue
            bx, by, t, hw, nx, ny = closest_sample(x, y, samples)
            across = ((x - bx) * nx + (y - by) * ny) / max(0.8, hw)
            val = 3.4 + 0.9 * across - 1.1 * max(0.0, t - 0.5) + light_shift
            if x < 16:
                val += 0.45
            if is_back:
                val -= 1.1
            max_i = 4 if is_back else 6
            idx = max(1, min(max_i, int(round(val))))
            put_px(img, x, y, foliage[idx])


def draw_stout_carrot_stem(img):
    w, h = img.size
    moss = RAMP["moss"]
    mask = new_mask(w, h)

    # Unified stout stem trunk + two sturdy branches
    trunk_samples = sample_quad_bezier((15.5, 24.5), (15.5, 20.5), (15.5, 16.5), lambda t: 2.35, steps=32)
    left_branch = sample_quad_bezier((15.2, 17.5), (13.0, 14.2), (9.8, 10.8), lambda t: 2.0 - 0.25 * t, steps=36)
    right_branch = sample_quad_bezier((16.0, 17.8), (20.5, 16.2), (24.5, 13.8), lambda t: 1.95 - 0.25 * t, steps=36)

    all_samples = trunk_samples + left_branch + right_branch
    mask_from_samples(mask, all_samples)
    # Slightly swollen node sheath at the fork
    mask_ellipse(mask, 15.5, 17.8, 2.7, 1.7)

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if is_outline_px(mask, x, y):
                put_px(img, x, y, moss[0])
                continue
            bx, _by, _t, hw, _nx, _ny = closest_sample(x, y, all_samples)
            rel_x = (x - bx) / max(1.0, hw)
            # Ridged herbaceous stem shading lit from top-left
            if y == 18 and abs(x - 15.5) <= 2.0:
                c = moss[4] if rel_x < 0 else moss[2]
            elif rel_x < -0.25:
                c = moss[5]
            elif rel_x < 0.15:
                c = moss[4]
            elif rel_x < 0.50:
                c = moss[3]
            else:
                c = moss[2] if y < 20 else moss[1]
            put_px(img, x, y, c)


def draw_white_umbel_head(img):
    w, h = img.size
    foliage = RAMP["foliage"]
    white = RAMP["white"]
    rooftile = RAMP["rooftile"]
    kinari = RAMP["kinari"]

    # Small green involucral bracts peeking beneath the front rim of the white flower head
    bract_mask = new_mask(w, h)
    for pts in (
        [(9, 10), (3, 11), (7, 12)],
        [(9, 10), (7, 13), (10, 11)],
        [(10, 10), (11, 13), (13, 11)],
        [(10, 10), (16, 11), (12, 12)],
    ):
        mask_polygon(bract_mask, pts)
    for y in range(h):
        for x in range(w):
            if bract_mask[y][x]:
                if is_outline_px(bract_mask, x, y):
                    put_px(img, x, y, foliage[0])
                else:
                    put_px(img, x, y, foliage[4] if x < 10 else foliage[3])

    # Broad white compound umbel (x: 1..18, y: 1..11) built of scalloped umbellets
    umbel_mask = new_mask(w, h)
    cx, cy = 9.5, 6.2
    mask_ellipse(umbel_mask, cx, cy, 7.6, 4.1)

    umbellets = []
    for i in range(10):
        ang = (2.0 * math.pi * i) / 10.0
        ux = cx + 6.1 * math.cos(ang)
        uy = cy + 2.9 * math.sin(ang)
        mask_ellipse(umbel_mask, ux, uy, 2.45, 2.05)
        umbellets.append((ux, uy))
    for ux, uy in ((7.0, 5.2), (12.0, 5.2), (9.5, 4.5), (9.5, 7.3)):
        umbellets.append((ux, uy))

    for y in range(h):
        for x in range(w):
            if not umbel_mask[y][x]:
                continue
            if is_outline_px(umbel_mask, x, y):
                put_px(img, x, y, white[0])
                continue

            # Distance to nearest mini-umbellet puff center for clustered floret texture
            best_u = umbellets[0]
            best_d = 1e9
            for ux, uy in umbellets:
                d = math.hypot(x - ux, (y - uy) * 1.25)
                if d < best_d:
                    best_d = d
                    best_u = (ux, uy)

            nx = (x - cx) / 8.5
            ny = (y - cy) / 4.8
            puff_light = 0.25 * (1.4 - min(1.8, best_d)) - 0.12 * (x - best_u[0]) - 0.15 * (y - best_u[1])
            overall_light = -0.35 * nx - 0.72 * ny + puff_light

            # Front cushion edge (y >= 9) shows 3/4 thickness above bracts
            if y >= 9:
                c = white[2] if x < 11 else white[1]
            elif overall_light > 0.42:
                c = white[6]
            elif overall_light > 0.14:
                c = white[5]
            elif overall_light > -0.14:
                c = white[4]
            elif overall_light > -0.38:
                c = white[3]
            else:
                c = white[2]
            put_px(img, x, y, c)

    # Signature wild carrot tiny dark purplish-red sterile central floret on top plane
    put_px(img, 9, 6, rooftile[1])
    put_px(img, 10, 6, kinari[2])


def draw_curled_seed_head(img):
    w, h = img.size
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    mask = new_mask(w, h)

    # Compact cupped "bird's nest" brown seed head (x: 19..30, y: 5..15)
    cx, cy = 24.5, 10.4
    mask_ellipse(mask, cx, cy, 5.2, 4.1)
    mask_ellipse(mask, 24.5, 13.4, 3.2, 1.8)

    # Inward-curling dry ray claws around the upper nest rim
    claws = [
        (20.7, 7.2, 1.6, 1.8),
        (22.3, 6.3, 1.5, 1.6),
        (24.5, 6.1, 1.6, 1.5),
        (26.7, 6.3, 1.5, 1.6),
        (28.3, 7.2, 1.6, 1.8),
    ]
    for qx, qy, qrx, qry in claws:
        mask_ellipse(mask, qx, qy, qrx, qry)

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if is_outline_px(mask, x, y):
                put_px(img, x, y, wood[0])
                continue

            # 3/4 top-down recessed hollow nest cavity inside the curled rim
            cav_dx = (x - 24.5) / 2.7
            cav_dy = (y - 7.7) / 1.25
            if cav_dx * cav_dx + cav_dy * cav_dy <= 1.0:
                if (x == 23 and y == 8) or (x == 26 and y == 7):
                    put_px(img, x, y, wood[4])
                else:
                    put_px(img, x, y, wood[1] if y == 7 else wood[2])
                continue

            # Curled upper rim & front lip enclosing the dark hollow nest center
            if y <= 9:
                if y <= 7 and x <= 25:
                    c = cedar[5] if (x + y) % 2 == 0 else wood[6]
                elif y <= 7:
                    c = wood[5] if x <= 27 else wood[4]
                elif y == 9 and 21 <= x <= 28:
                    # Bright front rim crossing in front of the hollow nest cavity
                    c = wood[6] if x <= 24 else (wood[5] if x <= 26 else wood[4])
                else:
                    c = wood[5] if x <= 23 else wood[3]
                put_px(img, x, y, c)
                continue

            # Ribbed seed-basket front face converging toward stem receptacle (24.5, 14.5)
            taper = max(0.55, (15.5 - y) / 5.5)
            rib_phase = (x - 24.5) / taper
            is_groove = abs(abs(rib_phase) - 1.45) < 0.42 or abs(rib_phase) < 0.35

            if x <= 21:
                c = wood[6] if y <= 11 else wood[5]
            elif x <= 24:
                c = wood[3] if is_groove else (wood[5] if y <= 12 else wood[4])
            elif x <= 27:
                c = wood[2] if is_groove else (wood[4] if y <= 12 else wood[3])
            else:
                c = wood[1] if y >= 12 else wood[2]
            put_px(img, x, y, c)


def build_wild_carrot_head():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ground contact shadow
    draw_contact_shadow(img, [(15.5, 28.8, 10.4, 1.9)])

    # Back fronds of the low green leaf skirt
    draw_carrot_frond(img, (14.5, 23.2), (9.5, 19.8), (5.0, 20.5), is_back=True)
    draw_carrot_frond(img, (15.5, 22.8), (15.5, 20.0), (16.0, 18.8), is_back=True)
    draw_carrot_frond(img, (16.5, 23.2), (21.5, 19.8), (26.0, 20.5), is_back=True)

    # Stout forking wild carrot stem rising above the low leaf skirt
    draw_stout_carrot_stem(img)

    # Front & side feathery fronds of the low green leaf skirt
    draw_carrot_frond(img, (14.0, 23.8), (8.0, 22.0), (2.5, 24.0), light_shift=0.45)
    draw_carrot_frond(img, (17.0, 23.8), (23.0, 22.0), (28.5, 24.0), light_shift=-0.2)
    draw_carrot_frond(img, (14.5, 24.2), (10.5, 25.0), (6.5, 27.8), light_shift=0.25)
    draw_carrot_frond(img, (16.5, 24.2), (20.5, 25.0), (24.5, 27.8), light_shift=-0.25)
    draw_carrot_frond(img, (15.5, 24.2), (15.5, 26.2), (15.5, 28.8), light_shift=0.15)

    # One broad white flower head (upper-left) & one curled brown seed head (mid-right)
    draw_white_umbel_head(img)
    draw_curled_seed_head(img)

    return img


# ==============================================================================
# VALIDATION & CLI ENTRYPOINT
# ==============================================================================
def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wilds-split-reed-plume", (32, 32), build_split_reed_plume()),
        ("fa-wilds-hazel-nut-cluster", (32, 16), build_hazel_nut_cluster()),
        ("fa-wilds-wild-carrot-head", (32, 32), build_wild_carrot_head()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()