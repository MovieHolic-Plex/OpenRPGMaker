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
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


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


def cubic_bezier(p0, p1, p2, p3, t):
    u = 1.0 - t
    x = (
        u * u * u * p0[0]
        + 3 * u * u * t * p1[0]
        + 3 * u * t * t * p2[0]
        + t * t * t * p3[0]
    )
    y = (
        u * u * u * p0[1]
        + 3 * u * u * t * p1[1]
        + 3 * u * t * t * p2[1]
        + t * t * t * p3[1]
    )
    return (x, y)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_desert_oil_lamp_seat():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    br = PAL["yellow"]   # 0..5 brass ramp
    tl = PAL["teal"]     # 0..5 turquoise/teal cushion ramp
    sh = PAL["soil"]     # 0..1 contact shadow
    ink = PAL["ink"]     # 0 dark spout bore

    # 1. Soft opaque contact shadow under base, handle overhang, and spout overhang
    for y in range(25, 31):
        for x in range(5, 43):
            cx_p, cy_p = x + 0.5, y + 0.5
            d_main = ((cx_p - 23.5) / 13.0) ** 2 + ((cy_p - 28.2) / 2.3) ** 2
            d_left = ((cx_p - 9.0) / 4.2) ** 2 + ((cy_p - 27.5) / 1.3) ** 2
            d_right = ((cx_p - 37.5) / 4.5) ** 2 + ((cy_p - 27.5) / 1.3) ** 2
            if d_main <= 0.58:
                put(px, w, h, x, y, sh[0])
            elif d_main <= 1.0 or d_left <= 1.0 or d_right <= 1.0:
                put(px, w, h, x, y, sh[1])

    # 2. Molded oval brass pedestal base (x=15..32, y=23..29)
    ped_mask = set()
    for y in range(23, 30):
        for x in range(14, 34):
            cx_p, cy_p = x + 0.5, y + 0.5
            in_neck = 23 <= y <= 25 and abs(cx_p - 23.5) <= 5.5
            in_foot = ((cx_p - 23.5) / 8.6) ** 2 + ((cy_p - 26.8) / 2.4) ** 2 <= 1.0
            if in_neck or in_foot:
                ped_mask.add((x, y))

    for (x, y) in ped_mask:
        is_edge = any((x + dx, y + dy) not in ped_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(px, w, h, x, y, br[0])
        else:
            if y <= 25:
                col = br[2] if x < 21 else br[1]
            elif y == 26:
                if x <= 18:
                    col = br[5]
                elif x <= 22:
                    col = br[4]
                elif x <= 26:
                    col = br[3]
                elif x <= 29:
                    col = br[2]
                else:
                    col = br[1]
            else:
                if x <= 19:
                    col = br[4]
                elif x <= 24:
                    col = br[3]
                elif x <= 28:
                    col = br[2]
                else:
                    col = br[1]
            put(px, w, h, x, y, col)

    # 3. Unified Brass Lamp Body: Belly + Rolled Collar + High Loop Handle + Long Raised Spout
    # Pre-sample handle Bezier segments
    handle_samples = []
    hp0, hp1, hp2, hp3 = (12.8, 11.2), (10.5, 3.8), (3.0, 3.8), (3.4, 11.2)
    hq0, hq1, hq2, hq3 = (3.4, 11.2), (3.7, 18.2), (8.2, 21.0), (12.8, 19.6)
    steps = 80
    for i in range(steps + 1):
        t = i / steps
        pt = cubic_bezier(hp0, hp1, hp2, hp3, t)
        rad = 1.92 if 0.25 <= t <= 0.65 else 1.82
        handle_samples.append((pt[0], pt[1], rad))
    for i in range(steps + 1):
        t = i / steps
        pt = cubic_bezier(hq0, hq1, hq2, hq3, t)
        handle_samples.append((pt[0], pt[1], 1.80))

    # Pre-sample long raised spout Bezier curve
    spout_samples = []
    sp0, sp1, sp2, sp3 = (31.0, 18.4), (38.8, 19.6), (40.8, 11.6), (44.0, 6.2)
    for i in range(101):
        t = i / 100.0
        pt = cubic_bezier(sp0, sp1, sp2, sp3, t)
        base_r = 4.25 * ((1.0 - t) ** 1.45) + 2.02 * (1.0 - (1.0 - t) ** 1.45)
        if 0.47 <= t <= 0.56:
            base_r += 0.55  # ornamental brass ring mid-spout
        elif t >= 0.88:
            base_r += (t - 0.88) * 3.8  # flared nozzle lip
        spout_samples.append((pt[0], pt[1], base_r, t))

    belly_mask = set()
    handle_mask = set()
    spout_mask = set()

    # Belly & open collar geometry
    for y in range(3, 26):
        for x in range(1, 47):
            cx_p, cy_p = x + 0.5, y + 0.5

            # Belly + top rim oval + subtle raised left rear shoulder
            in_rim = ((cx_p - 23.0) / 12.4) ** 2 + ((cy_p - 13.3) / 5.2) ** 2 <= 1.0
            in_shoulder = ((cx_p - 15.8) / 5.0) ** 2 + ((cy_p - 11.4) / 3.8) ** 2 <= 1.0
            in_bowl = False
            if 13.0 <= cy_p <= 24.8:
                u = (cy_p - 13.0) / 11.8  # 0 at rim equator, 1 at bottom neck
                if u < 0.30:
                    rx_b = 12.4 + 0.85 * math.sin((u / 0.30) * (math.pi / 2.0))
                else:
                    v = (u - 0.30) / 0.70
                    rx_b = 13.25 * (1.0 - (v ** 1.65) * 0.58)
                center_x = 23.0 + 0.5 * u
                if abs(cx_p - center_x) <= rx_b:
                    in_bowl = True

            if in_rim or in_shoulder or in_bowl:
                belly_mask.add((x, y))

            # Handle check
            for hx, hy, hr in handle_samples:
                if (cx_p - hx) ** 2 + (cy_p - hy) ** 2 <= hr * hr:
                    handle_mask.add((x, y))
                    break

            # Spout check
            for sx_c, sy_c, sr, _ in spout_samples:
                if (cx_p - sx_c) ** 2 + (cy_p - sy_c) ** 2 <= sr * sr:
                    spout_mask.add((x, y))
                    break

    # Decorative thumb-scroll knop at top-left crest of loop handle
    for (kx, ky) in ((6, 4), (7, 4), (6, 5), (7, 5)):
        handle_mask.add((kx, ky))

    # Explicit flared nozzle tip mask around (44, 6)
    nozzle_pts = {
        (43, 4), (44, 4), (45, 4),
        (42, 5), (43, 5), (44, 5), (45, 5), (46, 5),
        (42, 6), (43, 6), (44, 6), (45, 6), (46, 6),
        (42, 7), (43, 7), (44, 7), (45, 7), (46, 7),
        (43, 8), (44, 8), (45, 8),
    }
    spout_mask |= nozzle_pts

    brass_all = belly_mask | handle_mask | spout_mask

    # Shade Handle & Spout first, then Belly on top for clean attachment creases
    for (x, y) in (handle_mask | spout_mask):
        is_outer = any((x + dx, y + dy) not in brass_all for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            put(px, w, h, x, y, br[0])
            continue

        cx_p, cy_p = x + 0.5, y + 0.5
        if (x, y) in handle_mask and (x, y) not in belly_mask:
            # Find closest handle sample
            best_d2 = 999.0
            best_pt = (cx_p, cy_p)
            for hx, hy, _ in handle_samples:
                d2 = (cx_p - hx) ** 2 + (cy_p - hy) ** 2
                if d2 < best_d2:
                    best_d2 = d2
                    best_pt = (hx, hy)
            off = -0.68 * (cx_p - best_pt[0]) - 0.73 * (cy_p - best_pt[1])
            if off > 0.55 and y <= 13:
                col = br[5] if y <= 8 else br[4]
            elif off > 0.08:
                col = br[4]
            elif off > -0.45:
                col = br[3]
            elif off > -0.95:
                col = br[2]
            else:
                col = br[1]
            put(px, w, h, x, y, col)

        elif (x, y) in spout_mask and (x, y) not in belly_mask:
            best_d2 = 999.0
            best_s = (cx_p, cy_p, 2.5, 0.5)
            for s in spout_samples:
                d2 = (cx_p - s[0]) ** 2 + (cy_p - s[1]) ** 2
                if d2 < best_d2:
                    best_d2 = d2
                    best_s = s
            sx_c, sy_c, sr, st = best_s
            off = (-0.65 * (cx_p - sx_c) - 0.76 * (cy_p - sy_c)) / max(1.0, sr)
            is_ring = 0.47 <= st <= 0.56
            if off > 0.36:
                col = br[5] if (is_ring or st > 0.25) else br[4]
            elif off > 0.02:
                col = br[4]
            elif off > -0.32:
                col = br[3]
            elif off > -0.65:
                col = br[2]
            else:
                col = br[1]
            put(px, w, h, x, y, col)

    # Crisp nozzle opening details at top-right spout tip
    put(px, w, h, 43, 5, br[5])
    put(px, w, h, 44, 5, br[4])
    put(px, w, h, 43, 6, br[4])
    put(px, w, h, 45, 5, ink[0])
    put(px, w, h, 44, 6, ink[0])
    put(px, w, h, 45, 6, ink[0])
    put(px, w, h, 44, 7, br[2])
    put(px, w, h, 45, 7, br[1])

    # Shade Hammered Brass Belly & Open Collar
    for (x, y) in belly_mask:
        is_outer = any((x + dx, y + dy) not in brass_all for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer and not ((x, y + 1) in ped_mask and 18 <= x <= 28):
            put(px, w, h, x, y, br[0])
            continue
        if y == 24 and (x, y + 1) in ped_mask:
            put(px, w, h, x, y, br[0])
            continue

        cx_p, cy_p = x + 0.5, y + 0.5
        nx = (cx_p - 23.2) / 13.2
        ny = (cy_p - 17.0) / 8.0
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx * 0.75 + ny * ny * 0.65)))
        light = -0.60 * nx - 0.48 * ny + 0.64 * nz

        # Hammered brass facets on the lower front belly (y >= 18)
        facet_shift = 0.0
        if 18 <= y <= 23 and 12 <= x <= 33:
            fx = (x + (y // 2) * 2) % 3
            fy = y % 2
            if fx == 0 and fy == 0:
                facet_shift = 0.11
            elif fx == 2 and fy == 1:
                facet_shift = -0.11

        val = light + facet_shift
        if val > 0.78:
            col = br[5]
        elif val > 0.52:
            col = br[4]
        elif val > 0.24:
            col = br[3]
        elif val > -0.06:
            col = br[2]
        else:
            col = br[1]

        # Subtle seam crease where spout and lower handle join the belly
        if (x in (33, 34) and 17 <= y <= 22) or (x == 12 and 18 <= y <= 20):
            if col in (br[3], br[4]):
                col = br[2]

        put(px, w, h, x, y, col)

    # 4. Plain Teal Seat Cushion set into the open top belly (NO dots, NO buttons, NO marks)
    cushion_mask = set()
    for y in range(7, 17):
        for x in range(13, 34):
            cx_p, cy_p = x + 0.5, y + 0.5
            d = ((cx_p - 23.0) / 10.0) ** 2 + ((cy_p - 12.1) / 4.55) ** 2
            if d <= 1.0:
                cushion_mask.add((x, y))

    cushion_interior = set()
    for (x, y) in cushion_mask:
        is_c_edge = any((x + dx, y + dy) not in cushion_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_c_edge:
            put(px, w, h, x, y, tl[0])
        else:
            cushion_interior.add((x, y))
            cx_p, cy_p = x + 0.5, y + 0.5
            nx = (cx_p - 23.0) / 10.0
            ny = (cy_p - 12.1) / 4.55
            # Pure smooth monotonic diagonal shading across cushion top (guarantees no center spots/dots)
            s = -0.44 * nx - 0.74 * ny
            if s > 0.44:
                col = tl[5]
            elif s > 0.16:
                col = tl[4]
            elif s > -0.18:
                col = tl[3]
            elif s > -0.48:
                col = tl[2]
            else:
                col = tl[1]
            put(px, w, h, x, y, col)

    # Anti-speck smoothing pass on cushion interior to mathematically guarantee zero isolated pixels/marks
    for _ in range(2):
        updates = {}
        for (x, y) in cushion_interior:
            cur = px[x, y]
            same_ortho = sum(
                1
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                if (x + dx, y + dy) in cushion_interior and px[x + dx, y + dy] == cur
            )
            if same_ortho < 2:
                counts = {}
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if (dx != 0 or dy != 0) and (x + dx, y + dy) in cushion_interior:
                            nc = px[x + dx, y + dy]
                            counts[nc] = counts.get(nc, 0) + 1
                if counts:
                    updates[(x, y)] = max(counts.items(), key=lambda kv: kv[1])[0]
        for pos, new_col in updates.items():
            px[pos[0], pos[1]] = new_col

    # 5. Rolled Brass Front Collar Lip wrapping around front of the recessed teal cushion
    for x in range(13, 34):
        cx_p = x + 0.5
        dx_norm = (cx_p - 23.0) / 11.2
        if abs(dx_norm) <= 1.0:
            rim_y = int(round(13.3 + 4.3 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))
            # Dark teal seam right where cushion tucks behind the front brass rim
            if (x, rim_y - 1) in cushion_mask:
                put(px, w, h, x, rim_y - 1, tl[0])
            # Gleaming rolled brass lip
            if x <= 17:
                lip_col = br[5]
            elif x <= 23:
                lip_col = br[4]
            elif x <= 28:
                lip_col = br[3]
            else:
                lip_col = br[2]
            put(px, w, h, x, rim_y, lip_col)
            # Shadow groove directly beneath rolled collar molding
            if rim_y + 1 <= 22:
                groove_col = br[2] if x <= 19 else br[1]
                put(px, w, h, x, rim_y + 1, groove_col)

    return img


def interp_scallop(pts, x_q, arch_sign, arch_amp):
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        if x0 <= x_q <= x1:
            if x1 == x0:
                return float(y0)
            u = (x_q - x0) / float(x1 - x0)
            base_y = y0 + u * (y1 - y0)
            return base_y + arch_sign * arch_amp * math.sin(math.pi * u)
    return None


def draw_sand_sunk_parasol():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    or_r = PAL["orange"]    # 0..5 saffron/orange parasol cloth
    sd = PAL["cream"]       # 0..6 desert sand mound & inner piled sand
    wd = PAL["wood"]        # 0..6 warm wood core & highlights
    dw = PAL["darkwood"]    # 0..5 dark wooden outlines & ribs
    sh = PAL["soil"]        # 0..1 contact shadow

    # 1. Ground contact shadow under the small sand mound
    for x in range(3, 29):
        if 5 <= x <= 26:
            put(px, w, h, x, 30, sh[0])
        else:
            put(px, w, h, x, 29, sh[1])

    # 2. Small sculpted desert sand mound (x=1..30, y=19..29)
    def mound_top(x):
        if x < 9:
            return 26.2 - 0.58 * (x - 1)
        elif x < 15:
            return 21.5 + 0.15 * (x - 9)
        elif x <= 25:
            u = (x - 15) / 10.0
            return 22.4 - 3.6 * math.sin(u * (math.pi / 2.0))
        else:
            return 18.8 + 1.45 * (x - 25)

    def mound_bot(x):
        dx = abs(x - 15.5)
        if dx <= 9.5:
            return 29.2
        elif dx <= 12.5:
            return 28.3
        else:
            return 27.1

    mound_mask = set()
    for x in range(1, 31):
        yt = int(round(mound_top(x)))
        yb = int(round(mound_bot(x)))
        for y in range(yt, yb + 1):
            if 0 <= y < h:
                mound_mask.add((x, y))

    for (x, y) in mound_mask:
        is_edge = any((x + dx, y + dy) not in mound_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(px, w, h, x, y, sd[0])
        else:
            yt = mound_top(x)
            depth = y - yt
            # Cast shadow pocket under the crooked parasol hull
            in_cast_shadow = 4 <= x <= 21 and y <= 26 and (x - 12.5) ** 2 / 75.0 + (y - 23.8) ** 2 / 7.5 <= 1.0
            if in_cast_shadow:
                col = sd[1] if y <= 25 else sd[2]
            else:
                l_val = -0.35 * ((x - 15.0) / 14.0) - 0.55 * (depth / 7.0) + 0.35
                if l_val > 0.44:
                    col = sd[6]
                elif l_val > 0.25:
                    col = sd[5]
                elif l_val > 0.06:
                    col = sd[4]
                elif l_val > -0.14:
                    col = sd[3]
                else:
                    col = sd[2]
            put(px, w, h, x, y, col)

    # 3. Crooked Upside-Down Open Saffron Parasol Canopy (tilted ~11 deg down-right into the sand)
    back_cusps = [(3, 14), (9, 10), (17, 9), (24, 12), (28, 17)]
    front_cusps = [(3, 14), (6, 18), (13, 21), (21, 21), (28, 17)]
    hull_bot_pts = [(3, 14), (6, 22), (13, 25), (21, 24), (28, 17)]

    # 3A. Exterior upturned front/left face of canopy (between front scalloped rim and sand-sunk bottom)
    ext_mask = set()
    for x in range(3, 29):
        yf = interp_scallop(front_cusps, x, arch_sign=-1.0, arch_amp=1.05)
        yb = interp_scallop(hull_bot_pts, x, arch_sign=1.0, arch_amp=0.45)
        if yf is not None and yb is not None:
            y_start = int(round(yf))
            y_end = int(round(yb))
            for y in range(y_start, y_end + 1):
                ext_mask.add((x, y))

    for (x, y) in ext_mask:
        is_bot_or_side = (
            (x - 1, y) not in ext_mask
            or (x + 1, y) not in ext_mask
            or (x, y + 1) not in ext_mask
        )
        if is_bot_or_side and y > int(round(interp_scallop(front_cusps, x, -1.0, 1.05))):
            put(px, w, h, x, y, or_r[0])
        else:
            if x <= 6:
                col = or_r[4]
            elif x <= 13:
                col = or_r[4] if (x <= 9 and y <= 20) else (or_r[3] if y <= 23 else or_r[2])
            elif x <= 21:
                col = or_r[3] if (x <= 16 and y <= 22) else (or_r[2] if y <= 23 else or_r[1])
            else:
                col = or_r[1]
            put(px, w, h, x, y, col)

    # Exterior rib panel seams on front upturned face
    for sx, sy in bresenham(6, 18, 8, 22):
        if (sx, sy) in ext_mask:
            put(px, w, h, sx, sy, or_r[1] if sy < 22 else or_r[0])
    for sx, sy in bresenham(13, 21, 14, 24):
        if (sx, sy) in ext_mask:
            put(px, w, h, sx, sy, or_r[1] if sy < 24 else or_r[0])
    for sx, sy in bresenham(21, 21, 20, 23):
        if (sx, sy) in ext_mask:
            put(px, w, h, sx, sy, or_r[0])

    # 3B. Open Concave Canopy Interior (between back scalloped rim and front scalloped rim)
    int_mask = set()
    for x in range(3, 29):
        ybk = interp_scallop(back_cusps, x, arch_sign=1.0, arch_amp=0.85)
        yfr = interp_scallop(front_cusps, x, arch_sign=-1.0, arch_amp=1.05)
        if ybk is not None and yfr is not None:
            y0 = int(round(ybk))
            y1 = int(round(yfr))
            for y in range(y0, y1 + 1):
                int_mask.add((x, y))

    for (x, y) in int_mask:
        ybk_i = int(round(interp_scallop(back_cusps, x, 1.0, 0.85)))
        if y == ybk_i or x in (3, 28):
            put(px, w, h, x, y, or_r[0])
        else:
            # Concave bowl lighting from top-left: inner right/back wall catches bright light, inner left shaded
            if x <= 9:
                col = or_r[1] if x <= 6 else or_r[2]
            elif x <= 16:
                col = or_r[2] if (x <= 12 or y >= 17) else or_r[3]
            elif x <= 23:
                col = or_r[4] if y <= 14 else or_r[3]
            else:
                col = or_r[5] if y <= 15 else or_r[4]
            put(px, w, h, x, y, col)

    # 4. Dark Wooden Ribs radiating from inner hub (15, 18) to scalloped rim cusps
    hub_x, hub_y = 15, 18
    rib_targets = [
        ((3, 14), True),
        ((9, 10), True),
        ((17, 9), False),
        ((24, 12), True),
        ((28, 17), False),
        ((6, 18), False),
        ((13, 21), False),
        ((21, 21), False),
    ]
    for (tx, ty), add_hi in rib_targets:
        pts = bresenham(hub_x, hub_y, tx, ty)
        for idx, (rx, ry) in enumerate(pts):
            if (rx, ry) in int_mask:
                col = dw[0] if idx % 3 != 1 else wd[1]
                put(px, w, h, rx, ry, col)
                if add_hi and 2 <= idx <= len(pts) - 3 and (rx, ry - 1) in int_mask:
                    ybk_r = int(round(interp_scallop(back_cusps, rx, 1.0, 0.85)))
                    if ry - 1 > ybk_r:
                        put(px, w, h, rx, ry - 1, wd[3])

    # 5. Sand Piled Inside the Open Canopy Hollow (lower-right tilted pocket, burying lower right ribs)
    inner_sand_mask = set()
    for x in range(15, 27):
        yfr = int(round(interp_scallop(front_cusps, x, -1.0, 1.05)))
        # Gentle dome of sand pooled inside the lower-right side of the bowl
        u = (x - 20.5) / 6.2
        y_pile_top = int(round(15.2 + 2.3 * (u * u)))
        for y in range(y_pile_top, yfr):
            if (x, y) in int_mask:
                inner_sand_mask.add((x, y))

    for (x, y) in inner_sand_mask:
        u = (x - 20.5) / 6.2
        y_pile_top = int(round(15.2 + 2.3 * (u * u)))
        if (x - 1, y) not in inner_sand_mask and x <= 16:
            col = sd[2]
        elif y == y_pile_top:
            col = sd[6] if x <= 21 else sd[5]
        elif y == y_pile_top + 1:
            col = sd[5] if x <= 22 else sd[4]
        elif y <= 18:
            col = sd[4] if x <= 23 else sd[3]
        else:
            col = sd[2]
        put(px, w, h, x, y, col)

    # 6. Crisp Front Scalloped Rim Lip overlapping in front of inner ribs & inner sand pile
    for x in range(3, 29):
        yfr = int(round(interp_scallop(front_cusps, x, -1.0, 1.05)))
        if x in (3, 28):
            put(px, w, h, x, yfr, or_r[0])
        else:
            if x <= 11:
                rim_col = or_r[5]
            elif x <= 20:
                rim_col = or_r[4]
            else:
                rim_col = or_r[3]
            put(px, w, h, x, yfr, rim_col)
            # Subtle dark crease just under/above lip where needed for crisp 1x separation
            if (x, yfr - 1) in inner_sand_mask:
                put(px, w, h, x, yfr - 1, sd[1])

    # Dark wood rib ferrule tips at the scallop cusps
    for cx_t, cy_t in [(3, 14), (9, 10), (17, 9), (24, 12), (28, 17), (6, 18), (13, 21), (21, 21)]:
        put(px, w, h, cx_t, cy_t, dw[0])

    # Foreground sand drift crest lapping over the sunk lower-right rim of the parasol
    sunk_overlap = [
        (24, 21, sd[1]), (25, 20, sd[1]), (26, 19, sd[1]), (27, 18, sd[0]), (28, 18, sd[0]),
        (23, 22, sd[1]), (24, 22, sd[5]), (25, 21, sd[5]), (26, 20, sd[5]), (27, 19, sd[4]), (28, 19, sd[3]),
        (22, 23, sd[2]), (23, 23, sd[4]), (24, 23, sd[4]), (25, 22, sd[4]), (26, 21, sd[4]), (27, 20, sd[3]),
        (23, 24, sd[3]), (24, 24, sd[3]), (25, 23, sd[3]), (26, 22, sd[3]),
    ]
    for sx, sy, scol in sunk_overlap:
        put(px, w, h, sx, sy, scol)

    # 7. Converging Dark Wooden Stretcher Struts + Central Shaft + Short Curved Hooked Handle
    # Left & right V-struts converging onto shaft runner at (15..17, 13)
    left_strut = [(10, 15), (11, 15), (12, 14), (13, 14), (14, 13)]
    for sx, sy in left_strut:
        put(px, w, h, sx, sy, wd[4])
        put(px, w, h, sx, sy + 1, dw[0])

    right_strut = [(21, 15), (20, 15), (19, 14), (18, 14), (17, 13)]
    for sx, sy in right_strut:
        put(px, w, h, sx, sy, wd[3])
        put(px, w, h, sx, sy + 1, dw[0])

    # Lower shaft inside bowl (y=12..18) tilting slightly up-right
    put(px, w, h, 15, 18, dw[0])
    for sy in range(14, 18):
        put(px, w, h, 14, sy, dw[0])
        put(px, w, h, 15, sy, wd[4])
        put(px, w, h, 16, sy, dw[0])

    # Runner collar at y=13 where struts converge beneath handle
    put(px, w, h, 14, 13, dw[0])
    put(px, w, h, 15, 13, wd[5])
    put(px, w, h, 16, 13, wd[3])
    put(px, w, h, 17, 13, dw[0])

    # Mid-upper shaft rising cleanly above back rim (y=7..12)
    for sy in (11, 12):
        put(px, w, h, 15, sy, dw[0])
        put(px, w, h, 16, sy, wd[4])
        put(px, w, h, 17, sy, dw[0])
    for sy in range(7, 11):
        put(px, w, h, 16, sy, dw[0])
        put(px, w, h, 17, sy, wd[4] if sy >= 9 else wd[5])
        put(px, w, h, 18, sy, dw[0])

    # Short Curved Wooden J-Hook Handle sticking up clearly into open space (y=1..6, x=16..24)
    # Maintains an explicit 2x3 transparent opening at x=20..21, y=4..6 so the hook reads at 1x
    hook_pixels = [
        # y=6 (handle base & hook tip bottom)
        (16, 6, dw[0]), (17, 6, wd[5]), (18, 6, wd[2]), (19, 6, dw[0]),
        (22, 6, dw[0]), (23, 6, dw[0]),
        # y=5
        (16, 5, dw[0]), (17, 5, wd[5]), (18, 5, wd[3]), (19, 5, dw[0]),
        (22, 5, dw[0]), (23, 5, wd[4]), (24, 5, dw[0]),
        # y=4
        (16, 4, dw[0]), (17, 4, wd[5]), (18, 4, wd[3]), (19, 4, dw[0]),
        (22, 4, dw[0]), (23, 4, wd[4]), (24, 4, dw[0]),
        # y=3
        (17, 3, dw[0]), (18, 3, wd[6]), (19, 3, wd[4]), (20, 3, dw[0]),
        (21, 3, dw[0]), (22, 3, wd[5]), (23, 3, wd[3]), (24, 3, dw[0]),
        # y=2 (top wooden arch)
        (18, 2, dw[0]), (19, 2, wd[6]), (20, 2, wd[5]), (21, 2, wd[5]), (22, 2, wd[4]), (23, 2, dw[0]),
        # y=1 (top darkwood outline)
        (19, 1, dw[0]), (20, 1, dw[0]), (21, 1, dw[0]), (22, 1, dw[0]),
    ]
    for hx, hy, hcol in hook_pixels:
        put(px, w, h, hx, hy, hcol)

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-desert-oil-lamp-seat", (48, 32), draw_desert_oil_lamp_seat()),
        ("fa-sand-sunk-parasol", (32, 32), draw_sand_sunk_parasol()),
    ]

    for sprite_id, (ew, eh), img in sprites:
        validate_sprite(img, ew, eh, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()