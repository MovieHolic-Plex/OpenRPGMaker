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


def put(img, x, y, col):
    w, h = img.size
    ix, iy = int(x), int(y)
    if 0 <= ix < w and 0 <= iy < h:
        img.putpixel((ix, iy), col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    w, h = img.size
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), col)


def is_border_4(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def seg_projection(px, py, x0, y0, x1, y1):
    vx, vy = x1 - x0, y1 - y0
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return 0.0, math.hypot(px - x0, py - y0), 0.0
    t = ((px - x0) * vx + (py - y0) * vy) / l2
    tc = max(0.0, min(1.0, t))
    cx = x0 + tc * vx
    cy = y0 + tc * vy
    dist = math.hypot(px - cx, py - cy)
    length = math.sqrt(l2)
    nx, ny = -vy / length, vx / length
    if nx * (-0.65) + ny * (-0.75) < 0:
        nx, ny = -nx, -ny
    signed_d = (px - cx) * (-nx) + (py - cy) * (-ny)
    return tc, dist, signed_d


def draw_pixel_line(img, x0, y0, x1, y1, col):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_angled_spyglass(img, top_xy, bot_xy, lens_center):
    w, h = img.size
    brass = PAL["yellow"]
    blue = PAL["blue"]
    cw = PAL["coolwhite"]

    x0, y0 = top_xy
    x3, y3 = bot_xy
    tiers = [
        (0.00, 0.36, 1.75),
        (0.32, 0.68, 2.55),
        (0.63, 1.00, 3.45),
    ]

    tier_masks = []
    full_mask = set()
    px_info = {}

    for ti, (ta, tb, rad) in enumerate(tiers):
        ax = x0 + (x3 - x0) * ta
        ay = y0 + (y3 - y0) * ta
        bx = x0 + (x3 - x0) * tb
        by = y0 + (y3 - y0) * tb
        tmask = set()
        for y in range(h):
            for x in range(w):
                tc, dist, sd = seg_projection(x, y, ax, ay, bx, by)
                if dist <= rad:
                    tmask.add((x, y))
                    full_mask.add((x, y))
                    px_info[(x, y)] = (ti, tc, sd / max(0.5, rad))
        tier_masks.append(tmask)

    lx, ly = lens_center
    for y in range(h):
        for x in range(w):
            if math.hypot(x - lx, y - ly) <= 3.55:
                full_mask.add((x, y))
                if (x, y) not in px_info:
                    sd = ((x - lx) * 0.65 + (y - ly) * 0.75) / 3.55
                    px_info[(x, y)] = (2, 0.9, sd)

    for (x, y) in full_mask:
        if is_border_4(full_mask, x, y, w, h):
            put(img, x, y, brass[0])
        else:
            ti, tc, nd = px_info[(x, y)]
            is_collar = tc < 0.24 and ti > 0
            if nd < -0.35:
                col = brass[5] if is_collar else brass[4]
            elif nd < 0.15:
                col = brass[4] if is_collar else brass[3]
            elif nd < 0.55:
                col = brass[3] if is_collar else brass[2]
            else:
                col = brass[1]
            put(img, x, y, col)

    for ti in (1, 2):
        prev_m = tier_masks[ti - 1]
        cur_m = tier_masks[ti]
        for (x, y) in cur_m:
            if (x, y - 1) in prev_m and (x, y - 1) not in cur_m:
                if not is_border_4(full_mask, x, y, w, h):
                    put(img, x, y, brass[1])

    lens_mask = set()
    for y in range(h):
        for x in range(w):
            if math.hypot(x - lx, y - ly) <= 2.35:
                lens_mask.add((x, y))

    for (x, y) in lens_mask:
        dx = x - lx
        dy = y - ly
        if dx <= -0.4 and dy <= -0.4 and abs(dx + 1.0) + abs(dy + 1.0) <= 1.4:
            put(img, x, y, cw[5])
        elif dx + dy < -1.1:
            put(img, x, y, blue[1])
        elif dx + dy > 1.3:
            put(img, x, y, blue[4])
        elif dx > 0.4 and dy > 0.2:
            put(img, x, y, blue[3])
        else:
            put(img, x, y, blue[2])

    put(img, round(lx - 0.8), round(ly - 0.8), cw[5])
    put(img, round(lx + 0.2), round(ly - 0.8), blue[5])
    for (x, y) in full_mask:
        if (x, y) not in lens_mask:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) in lens_mask and not is_border_4(full_mask, x, y, w, h):
                    if x + y < lx + ly:
                        put(img, x, y, brass[4])
                    else:
                        put(img, x, y, brass[1])


def build_spyglass_leg_stool(rng):
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pav = PAL["pavement"]
    asp = PAL["asphalt"]
    ink = PAL["ink"]
    wood = PAL["wood"]
    brass = PAL["yellow"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    cw = PAL["coolwhite"]

    # Ground contact shadow
    fill_ellipse(img, 15.5, 27.2, 12.5, 3.1, pav[0])
    fill_ellipse(img, 15.5, 27.3, 9.5, 2.1, asp[0])
    fill_ellipse(img, 5.2, 27.2, 3.5, 1.5, asp[0])
    fill_ellipse(img, 25.8, 27.2, 3.5, 1.5, asp[0])
    fill_ellipse(img, 15.5, 29.0, 4.6, 1.6, asp[0])
    put(img, 5, 27, ink[0])
    put(img, 26, 27, ink[0])
    put(img, 15, 29, ink[0])
    put(img, 16, 29, ink[0])

    # Left and right splayed stubby brass spyglass legs
    draw_angled_spyglass(img, (10.8, 15.0), (5.3, 25.0), (5.1, 25.0))
    draw_angled_spyglass(img, (20.2, 15.0), (25.7, 25.0), (25.9, 25.0))

    # Wooden under-seat collar apron
    apron_mask = set()
    for y in range(11, 18):
        for x in range(6, 26):
            if ((x - 15.5) / 8.8) ** 2 + ((y - 13.8) / 3.1) ** 2 <= 1.0:
                apron_mask.add((x, y))
    for (x, y) in apron_mask:
        if is_border_4(apron_mask, x, y, w, h):
            put(img, x, y, wood[0])
        else:
            if x < 11:
                put(img, x, y, wood[4])
            elif x < 16:
                put(img, x, y, wood[3])
            elif x < 20:
                put(img, x, y, wood[2])
            else:
                put(img, x, y, wood[1])

    # Center-front widening brass spyglass leg
    # Tier 1: upper narrow drawtube (x=13..18, y=15..18)
    draw.rectangle([13, 15, 18, 18], fill=brass[0])
    t1_cols = [brass[4], brass[3], brass[2], brass[1]]
    for ix, c in enumerate(t1_cols, start=14):
        for y in range(16, 19):
            put(img, ix, y, c)

    # Tier 2: middle widening barrel (x=12..19, y=18..22)
    draw.rectangle([12, 18, 19, 22], fill=brass[0])
    t2_collar = [brass[5], brass[4], brass[4], brass[3], brass[2], brass[1]]
    t2_body = [brass[4], brass[4], brass[3], brass[2], brass[2], brass[1]]
    for i in range(6):
        put(img, 13 + i, 19, t2_collar[i])
        for y in (20, 21):
            put(img, 13 + i, y, t2_body[i])

    # Tier 3: widest front objective hood & forward blue glass lens (x=11..20, y=21..29)
    bell_mask = set()
    for y in range(21, 30):
        for x in range(11, 21):
            in_upper = 21 <= y <= 25 and 11 <= x <= 20 and not (
                y == 21 and x in (11, 20)
            )
            in_lower = ((x - 15.5) / 4.8) ** 2 + ((y - 25.8) / 3.5) ** 2 <= 1.0
            if in_upper or in_lower:
                bell_mask.add((x, y))

    for (x, y) in bell_mask:
        if is_border_4(bell_mask, x, y, w, h):
            put(img, x, y, brass[0])
        else:
            if y == 22:
                col = brass[5] if x <= 14 else (brass[4] if x <= 16 else (brass[3] if x <= 18 else brass[2]))
            else:
                col = brass[4] if x <= 13 else (brass[3] if x <= 16 else (brass[2] if x <= 18 else brass[1]))
            put(img, x, y, col)

    # Center blue glass objective lens
    c_lens = set()
    for y in range(23, 29):
        for x in range(12, 20):
            if ((x - 15.5) / 3.1) ** 2 + ((y - 25.9) / 2.2) ** 2 <= 1.0:
                c_lens.add((x, y))

    for (x, y) in c_lens:
        if y == 24:
            put(img, x, y, blue[1])
        elif y == 27 and x >= 15:
            put(img, x, y, blue[4])
        elif x >= 16 and y == 26:
            put(img, x, y, blue[3])
        else:
            put(img, x, y, blue[2])
    put(img, 14, 25, cw[5])
    put(img, 15, 25, blue[5])
    put(img, 17, 27, blue[5])

    # Round navy cushioned stool seat (3/4 top plane + front bolster)
    seat_mask = set()
    top_mask = set()
    for y in range(2, 16):
        for x in range(4, 28):
            in_top = ((x - 15.5) / 11.4) ** 2 + ((y - 7.6) / 5.4) ** 2 <= 1.0
            in_bot = y >= 7 and ((x - 15.5) / 11.4) ** 2 + ((y - 9.8) / 5.3) ** 2 <= 1.0
            if in_top or in_bot:
                seat_mask.add((x, y))
            if ((x - 15.5) / 10.4) ** 2 + ((y - 7.3) / 4.4) ** 2 <= 1.0:
                top_mask.add((x, y))

    for (x, y) in seat_mask:
        if is_border_4(seat_mask, x, y, w, h):
            put(img, x, y, navy[0])
        elif (x, y) in top_mask:
            d_hi = ((x - 11.5) / 6.8) ** 2 + ((y - 5.6) / 2.8) ** 2
            d_spec = ((x - 10.2) / 3.6) ** 2 + ((y - 4.7) / 1.4) ** 2
            if d_spec <= 1.0:
                put(img, x, y, navy[5])
            elif d_hi <= 1.0:
                put(img, x, y, navy[4])
            elif x + 1.6 * y > 31.5:
                put(img, x, y, navy[2])
            else:
                put(img, x, y, navy[3])
        else:
            # Front cushion bolster
            if (x, y - 1) in top_mask:
                put(img, x, y, navy[4] if x < 16 else navy[2])
            else:
                if x < 10:
                    put(img, x, y, navy[3])
                elif x < 17:
                    put(img, x, y, navy[2])
                else:
                    put(img, x, y, navy[1])

    # Subtle fabric texture & central tufted dimple on navy top plane
    for _ in range(10):
        tx = rng.randint(7, 23)
        ty = rng.randint(4, 10)
        if (tx, ty) in top_mask and abs(tx - 15.5) > 2.5:
            cur = img.getpixel((tx, ty))
            if cur == navy[3]:
                put(img, tx, ty, navy[4] if tx < 15 else navy[2])

    put(img, 15, 7, navy[1])
    put(img, 16, 7, navy[1])
    put(img, 15, 8, navy[2])
    put(img, 16, 8, navy[4])
    put(img, 13, 7, navy[2])
    put(img, 18, 7, navy[2])
    put(img, 15, 6, navy[2])

    # Small brass upholstery tacks along lower seat trim
    for tx in (8, 12, 19, 23):
        for ty in range(12, 15):
            if (tx, ty) in seat_mask and not is_border_4(seat_mask, tx, ty, w, h):
                last_y = ty
        put(img, tx, last_y, brass[4] if tx < 16 else brass[3])

    return img


def draw_plantain_crescent(img, p0, p1, p2, r_mid, rng):
    w, h = img.size
    fol = PAL["foliage"]
    dw = PAL["darkwood"]

    steps = 160
    samples = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        tl = max(1e-6, math.hypot(tx, ty))
        nx, ny = -ty / tl, tx / tl
        if nx * (-0.65) + ny * (-0.75) < 0:
            nx, ny = -nx, -ny
        if t < 0.16:
            rad = r_mid * (0.52 + 0.48 * (t / 0.16))
        elif t > 0.78:
            rad = r_mid * (1.0 - 0.62 * ((t - 0.78) / 0.22))
        else:
            rad = r_mid * (0.95 + 0.08 * math.sin(math.pi * (t - 0.16) / 0.62))
        samples.append((t, bx, by, nx, ny, rad))

    xs = [s[1] for s in samples]
    ys = [s[2] for s in samples]
    pad = int(math.ceil(r_mid + 2))
    x0 = max(0, int(math.floor(min(xs))) - pad)
    x1 = min(w - 1, int(math.ceil(max(xs))) + pad)
    y0 = max(0, int(math.floor(min(ys))) - pad)
    y1 = min(h - 1, int(math.ceil(max(ys))) + pad)

    mask = set()
    p_data = {}
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            best_d2 = 1e9
            best_s = None
            for s in samples:
                dx = x - s[1]
                dy = y - s[2]
                d2 = dx * dx + dy * dy
                if d2 < best_d2:
                    best_d2 = d2
                    best_s = s
            t, bx, by, nx, ny, rad = best_s
            if best_d2 <= rad * rad:
                mask.add((x, y))
                # Negative nd = lit top-left flank, positive nd = shaded bottom-right belly
                nd = ((x - bx) * (-nx) + (y - by) * (-ny)) / max(0.45, rad)
                p_data[(x, y)] = (t, nd)

    for (x, y) in mask:
        t, nd = p_data[(x, y)]
        if t > 0.91:
            put(img, x, y, dw[0] if is_border_4(mask, x, y, w, h) else dw[2])
            continue
        if is_border_4(mask, x, y, w, h):
            put(img, x, y, fol[0])
        else:
            if -0.48 <= nd <= -0.05 and 0.14 < t < 0.84:
                col = fol[6] if t < 0.58 else fol[5]
            elif nd < -0.48:
                col = fol[5] if t < 0.45 else fol[4]
            elif nd <= 0.30:
                col = fol[4] if t < 0.35 else fol[3]
            elif nd <= 0.65:
                col = fol[2]
            else:
                col = fol[1]
            if rng.random() < 0.06 and col in (fol[3], fol[4]):
                col = fol[2]
            put(img, x, y, col)


def draw_red_timber_box(img, x0, y0, x1, y1, top_h, lit_left=True):
    red = PAL["red"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                put(img, x, y, red[0])
            elif y <= y0 + top_h:
                if y == y0 + 1 and (lit_left and x < (x0 + x1) // 2 + 2):
                    put(img, x, y, red[5])
                else:
                    put(img, x, y, red[4] if x <= (x0 + x1) // 2 + 2 else red[3])
            elif y == y0 + top_h + 1:
                put(img, x, y, red[2])
            else:
                put(img, x, y, red[3] if x < (x0 + x1) // 2 else (red[2] if x < x1 - 1 else red[1]))


def draw_fork_arm(img, p_bot, p_top, radius, is_left):
    w, h = img.size
    red = PAL["red"]
    mask = set()
    info = {}
    for y in range(h):
        for x in range(w):
            tc, dist, sd = seg_projection(x, y, p_bot[0], p_bot[1], p_top[0], p_top[1])
            if dist <= radius:
                mask.add((x, y))
                info[(x, y)] = (tc, sd / radius)

    min_y = min(y for (_, y) in mask)
    for (x, y) in mask:
        if is_border_4(mask, x, y, w, h):
            put(img, x, y, red[0])
        else:
            tc, nd = info[(x, y)]
            if y <= min_y + 2:
                put(img, x, y, red[5] if is_left else red[4])
            elif nd < -0.25:
                put(img, x, y, red[4])
            elif nd < 0.25:
                put(img, x, y, red[3])
            elif nd < 0.62:
                put(img, x, y, red[2])
            else:
                put(img, x, y, red[1])


def build_island_plantain_rack(rng):
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    pav = PAL["pavement"]
    asp = PAL["asphalt"]
    ink = PAL["ink"]
    red = PAL["red"]
    wood = PAL["wood"]
    straw = PAL["straw"]
    cedar = PAL["cedar"]

    # Ground contact shadow
    fill_ellipse(img, 15.5, 38.5, 13.0, 3.4, pav[0])
    fill_ellipse(img, 15.5, 38.5, 10.0, 2.2, asp[0])
    fill_ellipse(img, 18.0, 43.2, 10.2, 3.2, pav[0])
    fill_ellipse(img, 18.2, 43.4, 7.6, 2.1, asp[0])
    for sx in range(11, 17):
        put(img, sx, 42, ink[0])
    for sx in range(19, 26):
        put(img, sx, 45, pav[0])
    put(img, 20, 45, ink[0])
    put(img, 25, 44, ink[0])

    # Short red timber stand: wide rear cross-sill & side feet
    draw_red_timber_box(img, 3, 34, 28, 39, top_h=2, lit_left=True)
    # Left and right thick pad blocks
    draw_red_timber_box(img, 3, 35, 9, 40, top_h=2, lit_left=True)
    draw_red_timber_box(img, 22, 35, 28, 40, top_h=2, lit_left=False)

    # Central stout red timber stem
    for y in range(27, 38):
        for x in range(11, 20):
            if x in (11, 19) or y == 27:
                put(img, x, y, red[0])
            elif x <= 13:
                put(img, x, y, red[4])
            elif x <= 16:
                put(img, x, y, red[3])
            elif x == 17:
                put(img, x, y, red[2])
            else:
                put(img, x, y, red[1])

    # Prominent red timber FRONT FOOT projecting forward (x=10..18, y=35..42)
    draw_red_timber_box(img, 10, 35, 18, 42, top_h=3, lit_left=True)
    # Front end-grain bevel detail & joinery peg on front foot
    for x in range(11, 18):
        put(img, x, 39, red[3] if x < 15 else red[2])
        put(img, x, 40, red[2] if x < 15 else red[1])
        put(img, x, 41, red[1])
    put(img, 13, 37, cedar[5])
    put(img, 14, 37, cedar[3])

    # Inner V-crotch base before lower bunch
    draw_fork_arm(img, (13.5, 31.0), (5.0, 19.5), 2.7, is_left=True)
    draw_fork_arm(img, (17.5, 31.0), (26.0, 19.5), 2.7, is_left=False)

    # Thick woody stalk protruding at top-center (3/4 cut top plane)
    stalk_mask = set()
    for y in range(2, 11):
        for x in range(13, 20):
            if ((x - 16.0) / 2.8) ** 2 + ((y - 6.0) / 4.2) ** 2 <= 1.0:
                stalk_mask.add((x, y))
    for (x, y) in stalk_mask:
        if is_border_4(stalk_mask, x, y, w, h):
            put(img, x, y, wood[0])
        elif y <= 4:
            put(img, x, y, straw[5] if x <= 16 else straw[3])
        else:
            put(img, x, y, wood[4] if x <= 15 else (wood[3] if x <= 17 else wood[2]))

    # Upper & back tier of heavy green plantain bunch
    upper_hand = [
        ((14.5, 6.5), (6.5, 7.5), (3.5, 15.0), 2.5),
        ((17.5, 6.5), (25.0, 7.5), (28.0, 15.0), 2.5),
        ((15.0, 6.0), (9.0, 9.5), (6.5, 17.5), 2.7),
        ((17.0, 6.0), (22.5, 9.5), (25.0, 17.5), 2.7),
        ((16.0, 6.0), (15.0, 10.5), (15.2, 18.5), 2.9),
    ]
    for p0, p1, p2, rm in upper_hand:
        draw_plantain_crescent(img, p0, p1, p2, rm, rng)

    # Middle heavy tier bulging over the fork
    middle_hand = [
        ((13.0, 13.5), (4.5, 16.0), (4.0, 23.5), 2.7),
        ((18.5, 13.5), (27.0, 16.0), (27.5, 23.5), 2.7),
        ((14.0, 13.5), (8.5, 18.5), (9.0, 26.5), 2.9),
        ((17.5, 13.5), (23.0, 18.5), (22.5, 26.5), 2.9),
        ((15.2, 14.0), (13.0, 20.5), (13.5, 28.5), 3.0),
        ((16.8, 14.0), (19.0, 20.5), (18.5, 28.5), 3.0),
    ]
    for p0, p1, p2, rm in middle_hand:
        draw_plantain_crescent(img, p0, p1, p2, rm, rng)

    # Redraw outer upper fork tips cradling the sides of the heavy bunch in 3/4 view
    draw_fork_arm(img, (10.2, 26.8), (4.5, 19.0), 2.65, is_left=True)
    draw_fork_arm(img, (20.8, 26.8), (26.5, 19.0), 2.65, is_left=False)

    # Lower cluster nestled inside the fork crotch
    lower_crotch = [
        ((14.5, 21.5), (9.8, 25.5), (10.5, 32.8), 2.75),
        ((17.5, 21.5), (21.8, 25.5), (21.2, 32.8), 2.75),
        ((16.0, 22.0), (15.5, 26.8), (16.0, 33.5), 2.85),
    ]
    for p0, p1, p2, rm in lower_crotch:
        draw_plantain_crescent(img, p0, p1, p2, rm, rng)

    # Two thick crescents projecting boldly forward/downward past the front foot (to y=44..45)
    draw_plantain_crescent(img, (15.2, 29.5), (15.0, 38.5), (20.8, 44.8), 3.15, rng)
    draw_plantain_crescent(img, (18.8, 28.8), (20.2, 37.5), (26.8, 43.8), 3.15, rng)

    return img


def scallop_contains(px, py, cx, cy, ux, uy, vx, vy, ru, rv):
    dx = px - cx
    dy = py - cy
    u = dx * ux + dy * uy
    v = dx * vx + dy * vy
    nu = u / ru
    nv = v / rv
    r = math.hypot(nu, nv)
    theta = math.atan2(nv, -nu)
    abs_th = abs(theta)
    if abs_th < 2.35:
        lobe = 1.0 + 0.095 * math.cos(7.0 * theta)
    else:
        fade = max(0.0, 1.0 - (abs_th - 2.35) / (math.pi - 2.35))
        lobe = 0.94 + 0.06 * fade
    return r <= lobe, theta, r / max(0.1, lobe)


def build_shellback_mandolin(rng):
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pav = PAL["pavement"]
    asp = PAL["asphalt"]
    ink = PAL["ink"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dw = PAL["darkwood"]
    aka = PAL["aka"]
    red = PAL["red"]
    cream = PAL["cream"]
    brass = PAL["yellow"]

    # Ground contact shadow
    fill_ellipse(img, 16.8, 42.0, 12.2, 3.4, pav[0])
    fill_ellipse(img, 16.8, 42.2, 9.2, 2.2, asp[0])
    for sx in (8, 9, 10, 23, 24, 25):
        put(img, sx, 43, ink[0])

    # Low oak cradle: rear support rail & upper side cheeks (behind mandolin)
    # Rear crossbar
    for y in range(29, 34):
        for x in range(8, 27):
            if x in (8, 26) or y in (29, 33):
                put(img, x, y, wood[0])
            elif y == 30:
                put(img, x, y, wood[5] if x < 18 else wood[4])
            else:
                put(img, x, y, wood[3] if x < 18 else wood[2])

    # Left & right rear oak cheek posts
    for (x0, x1, lit) in ((6, 10, True), (24, 28, False)):
        for y in range(28, 39):
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y in (28, 38):
                    put(img, x, y, wood[0])
                elif y <= 30:
                    put(img, x, y, wood[6] if lit else wood[4])
                else:
                    if lit:
                        put(img, x, y, wood[5] if x == x0 + 1 else wood[3])
                    else:
                        put(img, x, y, wood[3] if x == x0 + 1 else wood[1])

    # Mandolin axis: short neck tilts up-left at ~42 deg
    ang = math.radians(-132.0)
    ux, uy = math.cos(ang), math.sin(ang)  # (-0.669, -0.743) toward neck
    vx, vy = -uy, ux  # (0.743, -0.669) up-right across body

    # Broad peach scallop body: 3/4 vaulted shellback dome + front soundboard
    c_front = (18.0, 27.6)
    c_back = (20.2, 24.4)
    ru, rv = 10.6, 9.8

    front_mask = set()
    front_info = {}
    back_mask = set()
    back_info = {}

    for y in range(10, 42):
        for x in range(6, 31):
            ok_f, th_f, nr_f = scallop_contains(x, y, c_front[0], c_front[1], ux, uy, vx, vy, ru, rv)
            if ok_f:
                front_mask.add((x, y))
                front_info[(x, y)] = (th_f, nr_f)
            ok_b, th_b, nr_b = scallop_contains(x, y, c_back[0], c_back[1], ux, uy, vx, vy, ru * 0.98, rv * 0.98)
            if ok_b:
                back_mask.add((x, y))
                back_info[(x, y)] = (th_b, nr_b)

    union_body = front_mask | back_mask

    # Render 3/4 vaulted ribbed peach shellback (top/upper-right visible thickness)
    for (x, y) in back_mask:
        if (x, y) in front_mask:
            continue
        if is_border_4(union_body, x, y, w, h):
            put(img, x, y, aka[0])
        else:
            th, _ = back_info[(x, y)]
            rib = math.cos(7.0 * th)
            top_lit = (x - 18.0) * 0.35 + (y - 22.0) * 0.85
            if top_lit < -2.0:
                col = aka[7] if rib > 0.1 else aka[6]
            elif top_lit < 3.0:
                col = aka[6] if rib > 0.1 else aka[5]
            else:
                col = aka[5] if rib > 0.1 else aka[3]
            put(img, x, y, col)

    # Render broad peach scallop front soundboard
    for (x, y) in front_mask:
        if is_border_4(union_body, x, y, w, h):
            put(img, x, y, aka[0])
        elif is_border_4(front_mask, x, y, w, h):
            # Rim binding separating front face from 3/4 vaulted shellback
            if (x - 18.0) * 0.5 + (y - 26.0) * 0.8 < 1.5:
                put(img, x, y, aka[7])
            else:
                put(img, x, y, aka[3])
        else:
            th, nr = front_info[(x, y)]
            flute = 0.45 * math.cos(7.0 * th) * (nr ** 1.4)
            light_val = ((x - 13.5) * 0.55 + (y - 20.5) * 0.75) / 5.2 - flute
            if light_val < 0.25:
                col = aka[7]
            elif light_val < 1.05:
                col = aka[6]
            elif light_val < 1.75:
                col = red[5]
            elif light_val < 2.45:
                col = aka[5]
            else:
                col = aka[4] if light_val < 3.05 else aka[3]
            if rng.random() < 0.04 and col == aka[6]:
                col = red[5]
            put(img, x, y, col)

    # Short neck tilting left + 3/4 top wood thickness + headstock
    n_start = (14.2, 21.4)
    n_nut = (7.2, 11.4)
    h_end = (3.6, 6.2)

    # 3/4 neck/headstock wooden back/top bevel (shifted up-right by +1.2, -1.2)
    neck_wood_mask = set()
    for y in range(3, 23):
        for x in range(1, 18):
            _, d1, _ = seg_projection(x, y, n_start[0] + 1.1, n_start[1] - 1.1, n_nut[0] + 1.1, n_nut[1] - 1.1)
            _, d2, _ = seg_projection(x, y, n_nut[0] + 1.1, n_nut[1] - 1.1, h_end[0] + 1.1, h_end[1] - 1.1)
            if d1 <= 2.15 or d2 <= 2.75:
                neck_wood_mask.add((x, y))

    fret_mask = set()
    head_mask = set()
    for y in range(3, 24):
        for x in range(1, 17):
            tc1, d1, _ = seg_projection(x, y, n_start[0], n_start[1], n_nut[0], n_nut[1])
            if d1 <= 2.05:
                fret_mask.add((x, y))
            tc2, d2, _ = seg_projection(x, y, n_nut[0], n_nut[1], h_end[0], h_end[1])
            if d2 <= 2.65:
                head_mask.add((x, y))

    full_neck = neck_wood_mask | fret_mask | head_mask

    # Brass tuning pegs sticking out from compact headstock
    pegs = [(5, 3), (7, 5), (2, 7), (4, 9)]
    for px, py in pegs:
        for dx, dy in ((0, 0), (1, 0), (0, 1)):
            put(img, px + dx, py + dy, brass[0])
        put(img, px, py, brass[5])
        put(img, px + 1, py, brass[3])

    for (x, y) in neck_wood_mask:
        if (x, y) in fret_mask or (x, y) in head_mask:
            continue
        if is_border_4(full_neck, x, y, w, h):
            put(img, x, y, wood[0])
        else:
            put(img, x, y, cedar[5] if y < 13 else cedar[4])

    for (x, y) in head_mask:
        if is_border_4(full_neck, x, y, w, h):
            put(img, x, y, dw[0])
        else:
            put(img, x, y, dw[3] if (x + y) < 13 else dw[2])
    # Headstock keyhole/scroll accent
    put(img, 5, 7, cedar[4])
    put(img, 4, 6, brass[4])

    for (x, y) in fret_mask:
        if (x, y) in head_mask:
            continue
        if is_border_4(fret_mask, x, y, w, h) and (x, y) not in front_mask:
            if (x, y) not in neck_wood_mask or is_border_4(full_neck, x, y, w, h):
                put(img, x, y, dw[0])
            else:
                put(img, x, y, dw[2])
        elif is_border_4(fret_mask, x, y, w, h) and (x, y) in front_mask:
            put(img, x, y, dw[0])
        else:
            put(img, x, y, dw[2])

    # Bone nut & fret markers across short fretboard
    draw_pixel_line(img, 6, 12, 8, 10, cream[5])
    for ft in (0.28, 0.54, 0.78):
        fx = n_nut[0] + (n_start[0] - n_nut[0]) * ft
        fy = n_nut[1] + (n_start[1] - n_nut[1]) * ft
        put(img, round(fx - 0.5), round(fy + 0.5), cream[3])
        put(img, round(fx + 0.5), round(fy - 0.5), cream[3])

    # Dark forward-facing sound hole & cream rosette inlay
    sh_x, sh_y = 17.5, 25.5
    for y in range(21, 31):
        for x in range(13, 23):
            d = math.hypot(x - sh_x, y - sh_y)
            if d <= 2.85:
                if d > 2.0 and (x < sh_x and y < sh_y):
                    put(img, x, y, aka[2])
                else:
                    put(img, x, y, dw[0] if (x + y) < 43 else ink[0])
            elif d <= 3.95:
                put(img, x, y, cream[4] if (x + y) < 43 else cream[2])

    # Floating dark wood bridge (perpendicular to string axis)
    b_p0 = (19.0, 32.5)
    b_p1 = (23.2, 28.8)
    bridge_mask = set()
    for y in range(27, 35):
        for x in range(17, 26):
            _, dist, _ = seg_projection(x, y, b_p0[0], b_p0[1], b_p1[0], b_p1[1])
            if dist <= 1.35:
                bridge_mask.add((x, y))
    for (x, y) in bridge_mask:
        if is_border_4(bridge_mask, x, y, w, h):
            put(img, x, y, dw[0])
        else:
            put(img, x, y, dw[4] if x + y < 52 else dw[2])

    # Brass tailpiece at bottom-right scallop rim
    for y in range(33, 37):
        for x in range(23, 27):
            if (x, y) in front_mask:
                if x in (23, 26) or y in (33, 36):
                    put(img, x, y, brass[0])
                else:
                    put(img, x, y, brass[5] if x + y < 59 else brass[3])

    # Crisp mandolin string courses crossing dark sound hole up to nut
    string_offsets = [(-0.9, 0.8), (0.0, 0.0), (0.9, -0.8)]
    for ox, oy in string_offsets:
        sx0, sy0 = 24.0 + ox * 0.7, 34.2 + oy * 0.7
        sx1, sy1 = 7.2 + ox * 0.8, 11.4 + oy * 0.8
        steps = 40
        for i in range(steps + 1):
            t = i / steps
            px = int(round(sx0 + (sx1 - sx0) * t))
            py = int(round(sy0 + (sy1 - sy0) * t))
            cur = img.getpixel((px, py))
            if cur in (dw[0], ink[0], dw[2], dw[3], aka[2]):
                put(img, px, py, cream[5])
            elif (px, py) in bridge_mask:
                put(img, px, py, cream[4])
            elif cur in (aka[6], aka[7], cream[4]):
                put(img, px, py, cream[2])
            else:
                put(img, px, py, cream[5])

    # Low oak cradle: front sleigh runners, retaining hooks & low dipped front stretcher
    # Front dipped oak stretcher rail (x=10..23, y=39..42)
    for y in range(39, 43):
        for x in range(10, 24):
            dip = 1 if 14 <= x <= 20 else 0
            if y < 39 + dip:
                continue
            if y == 42 or (y == 39 + dip and x in (10, 23)):
                put(img, x, y, wood[0])
            elif y == 39 + dip:
                put(img, x, y, wood[0])
            elif y == 40 + dip:
                put(img, x, y, wood[5] if x < 17 else wood[4])
            else:
                put(img, x, y, wood[3] if x < 17 else wood[2])
    for x in range(14, 21):
        put(img, x, 39, aka[0] if (x, 38) in front_mask else wood[0])

    # Left & right front oak runners and cradle retaining horns
    for (rx0, rx1, hx0, hx1, lit) in ((6, 11, 8, 12, True), (22, 27, 21, 25, False)):
        # Forward runner block (y=36..43)
        for y in range(36, 44):
            for x in range(rx0, rx1 + 1):
                if x in (rx0, rx1) or y in (36, 43):
                    put(img, x, y, wood[0])
                elif y <= 38:
                    put(img, x, y, wood[6] if (lit and x <= rx0 + 2) else (wood[5] if lit else wood[4]))
                elif y == 39:
                    put(img, x, y, wood[4] if lit else wood[3])
                else:
                    if lit:
                        put(img, x, y, wood[4] if x <= rx0 + 2 else wood[3])
                    else:
                        put(img, x, y, wood[3] if x <= rx0 + 2 else wood[1])

        # Upright curved retaining horn cradling lower scallop rim (y=34..39)
        for y in range(34, 40):
            for x in range(hx0, hx1 + 1):
                if x in (hx0, hx1) or y == 34:
                    put(img, x, y, wood[0])
                elif y == 35:
                    put(img, x, y, wood[6] if lit else wood[5])
                else:
                    put(img, x, y, wood[4] if lit else (wood[3] if x < hx1 - 1 else wood[2]))

    # Clean wood grain flecks on oak cradle
    put(img, 8, 41, wood[2])
    put(img, 9, 37, wood[5])
    put(img, 24, 41, wood[1])
    put(img, 15, 41, wood[4])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    rng = random.Random(20260412)

    sprites = [
        ("fa-spyglass-leg-stool", (32, 32), build_spyglass_leg_stool(rng)),
        ("fa-island-plantain-rack", (32, 48), build_island_plantain_rack(rng)),
        ("fa-shellback-mandolin", (32, 48), build_shellback_mandolin(rng)),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()