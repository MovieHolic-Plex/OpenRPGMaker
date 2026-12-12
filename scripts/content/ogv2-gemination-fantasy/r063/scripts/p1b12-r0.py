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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def put_px_if_empty(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        if img.getpixel((x, y))[3] == 0:
            img.putpixel((x, y), color)


def catmull_rom_spline(points, samples_per_seg=40):
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for j in range(samples_per_seg):
            t = j / float(samples_per_seg)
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
            out.append((x, y))
    out.append(points[-1])
    arcs = [0.0]
    for i in range(1, len(out)):
        dx = out[i][0] - out[i - 1][0]
        dy = out[i][1] - out[i - 1][1]
        arcs.append(arcs[-1] + math.hypot(dx, dy))
    return out, arcs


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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def build_ribbed_diving_hose():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    brass = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # S-curve centerline with two loose bends leading forward to the coupling
    waypoints = [
        (25.8, 5.8),
        (19.0, 4.8),
        (11.0, 5.4),
        (6.4, 8.2),
        (6.4, 11.8),
        (10.6, 14.3),
        (17.8, 15.0),
        (23.8, 16.5),
        (26.2, 19.6),
        (24.8, 22.8),
        (19.2, 23.6),
        (14.0, 22.8),
        (12.0, 22.2),
    ]
    curve, arcs = catmull_rom_spline(waypoints, samples_per_seg=35)
    max_s = arcs[-1]
    rib_period = 2.95

    mask = [[False] * w for _ in range(h)]
    meta = [[None] * w for _ in range(h)]

    for y in range(h):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            best_d = 999.0
            best_idx = 0
            for idx, (cx, cy) in enumerate(curve):
                d = math.hypot(px - cx, py - cy)
                if d < best_d:
                    best_d = d
                    best_idx = idx
            cx, cy = curve[best_idx]
            s = arcs[best_idx]
            dx = px - cx
            dy = py - cy

            ph = (s % rib_period) / rib_period
            in_rib_zone = 2.0 <= s <= (max_s - 1.5)
            is_groove = in_rib_zone and (ph < 0.28)

            # Raised ribs bulge slightly along the top/outer silhouette
            base_r = 3.18
            if in_rib_zone and not is_groove:
                bump = 0.36 if dy < 0.8 else 0.16
                r_lim = base_r + bump
            elif is_groove:
                r_lim = base_r - 0.12
            else:
                r_lim = base_r

            if best_d <= r_lim:
                mask[y][x] = True
                meta[y][x] = (dx, dy, best_d, r_lim, s, ph, is_groove, in_rib_zone)

    # Soft grounded contact shadow underneath the hose and coupling
    for y in range(h):
        for x in range(w):
            if mask[y][x]:
                put_px_if_empty(img, x, y + 1, ink[0])
                if y + 2 < h:
                    put_px_if_empty(img, x + 1, y + 2, pave[0])
    for sx in range(8, 17):
        put_px_if_empty(img, sx, 29, ink[0])
        if 9 <= sx <= 15:
            put_px_if_empty(img, sx, 30, pave[0])

    # Render black leather hose with 1px kuro[0] outline and raised transverse ribs
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or not mask[ny][nx]:
                    is_border = True
                    break
            if is_border:
                put_px(img, x, y, kuro[0])
                continue

            dx, dy, d, r_lim, s, ph, is_groove, in_rib_zone = meta[y][x]
            # 3/4 top-down cylindrical light from top-left: top plane (-dy) bright, lower front (+dy) shaded
            light = (-0.42 * dx - 0.90 * dy) / max(1.0, r_lim)

            if is_groove:
                if light > 0.25:
                    col = kuro[2]
                elif light > -0.22:
                    col = kuro[1]
                else:
                    col = kuro[0]
            elif in_rib_zone:
                if light > 0.66 and 0.42 <= ph <= 0.68:
                    col = kuro[6]
                elif light > 0.36 and ph < 0.78:
                    col = kuro[5]
                elif light > 0.14:
                    col = kuro[4] if ph < 0.78 else kuro[3]
                elif light > -0.22:
                    col = kuro[3] if ph < 0.72 else kuro[2]
                elif light > -0.55:
                    col = kuro[2]
                else:
                    col = kuro[1]
            else:
                if light > 0.35:
                    col = kuro[4]
                elif light > 0.0:
                    col = kuro[3]
                elif light > -0.4:
                    col = kuro[2]
                else:
                    col = kuro[1]

            put_px(img, x, y, col)

    # Small brass tail ferrule at top-right end (x=25..28, y=3..8)
    for ty in range(3, 9):
        for tx in range(25, 29):
            if (tx == 28 and ty in (3, 8)) or (tx == 25 and ty in (3, 8)):
                continue
            if ty in (3, 8) or tx == 25 or (tx == 28 and ty in (4, 7)):
                put_px(img, tx, ty, brass[0])
            elif tx == 28 and ty in (5, 6):
                put_px(img, tx, ty, kuro[0])
            elif ty == 4:
                put_px(img, tx, ty, brass[4] if tx == 26 else brass[3])
            elif ty == 5:
                put_px(img, tx, ty, brass[5] if tx == 26 else brass[3])
            elif ty == 6:
                put_px(img, tx, ty, brass[3] if tx == 26 else brass[2])
            else:
                put_px(img, tx, ty, brass[1])

    # Flared brass coupling at the front (x=7..17, y=20..29) pointed toward the viewer
    # Tier 1: Rear clamping brass collar (x=9..15, y=20..22)
    for cy in range(20, 23):
        for cx in range(9, 16):
            if cy == 20 and cx in (9, 15):
                continue
            if cy == 20 or cx in (9, 15):
                put_px(img, cx, cy, brass[0])
            elif cy == 21:
                if cx <= 11:
                    put_px(img, cx, cy, brass[5])
                elif cx <= 13:
                    put_px(img, cx, cy, brass[4])
                else:
                    put_px(img, cx, cy, brass[2])
            else:
                if cx <= 11:
                    put_px(img, cx, cy, brass[4])
                elif cx <= 13:
                    put_px(img, cx, cy, brass[3])
                else:
                    put_px(img, cx, cy, brass[1])

    # Tier 2: Stepped spanner lug ring (x=8..16, y=22..25)
    for cy in range(22, 25):
        for cx in range(8, 17):
            if cy == 22 and cx in (8, 16):
                continue
            if cx in (8, 16) or (cy == 22 and cx in (9, 15)):
                put_px(img, cx, cy, brass[0])
            elif cy == 22:
                put_px(img, cx, cy, brass[5] if cx <= 12 else brass[4])
            elif cy == 23:
                if cx in (11, 14):
                    put_px(img, cx, cy, brass[2])
                elif cx < 11:
                    put_px(img, cx, cy, brass[4])
                elif cx < 14:
                    put_px(img, cx, cy, brass[3])
                else:
                    put_px(img, cx, cy, brass[1])
            else:
                put_px(img, cx, cy, brass[1] if cx >= 13 else brass[2])

    # Tier 3: Wide flared front bell mouth facing the viewer (x=7..17, y=24..29)
    bell_mask = set()
    for cy in range(24, 30):
        for cx in range(7, 18):
            if cy == 24 and cx in (7, 8, 16, 17):
                continue
            if cy == 25 and cx in (7, 17):
                continue
            if cy == 29 and cx in (7, 8, 16, 17):
                continue
            if cy == 28 and cx in (7, 17):
                continue
            bell_mask.add((cx, cy))

    for cx, cy in bell_mask:
        is_edge = any(
            (nx, ny) not in bell_mask
            for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1))
        )
        if is_edge:
            put_px(img, cx, cy, brass[0])
            continue

        # Top bevel and flared flange shading
        if cy == 25:
            if cx <= 11:
                put_px(img, cx, cy, brass[5])
            elif cx <= 13:
                put_px(img, cx, cy, brass[4])
            else:
                put_px(img, cx, cy, brass[3])
        elif cy in (26, 27, 28):
            if cx <= 9:
                put_px(img, cx, cy, brass[4] if cy == 26 else brass[3])
            elif cx >= 15:
                put_px(img, cx, cy, brass[2] if cy == 26 else brass[1])
            else:
                put_px(img, cx, cy, brass[3] if cx <= 12 else brass[2])

    # Recessed dark circular bore pointed at the viewer with inner conical throat glint
    for bx in range(10, 15):
        put_px(img, bx, 26, brass[1] if bx in (10, 14) else kuro[0])
    put_px(img, 10, 27, brass[1])
    put_px(img, 11, 27, kuro[0])
    put_px(img, 12, 27, kuro[0])
    put_px(img, 13, 27, kuro[1])
    put_px(img, 14, 27, brass[2])
    put_px(img, 11, 28, brass[2])
    put_px(img, 12, 28, brass[3])
    put_px(img, 13, 28, brass[3])

    return img


def draw_single_cork_sandal(img, x0, y0, seed_offset=0):
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    navy = PAL["navy"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 15px long (dx=0..14: heel at left -> broad forefoot & toe at right), 3/4 top-down
    # Profile per dx: (top_y, rim_y, bot_y)
    profile = [
        (3, 7, 10),  # 0: rounded heel back
        (2, 7, 11),  # 1: heel cup
        (1, 7, 11),  # 2: broad heel
        (1, 7, 11),  # 3: broad heel
        (1, 7, 11),  # 4: heel-arch
        (2, 7, 11),  # 5: arch waist
        (2, 7, 11),  # 6: arch waist
        (1, 8, 12),  # 7: mid-forefoot
        (1, 8, 12),  # 8: broad forefoot
        (1, 8, 12),  # 9: broad forefoot
        (1, 8, 12),  # 10: broad forefoot
        (1, 8, 12),  # 11: broad toe bed
        (1, 8, 12),  # 12: broad toe bed
        (2, 8, 12),  # 13: rounded toe front
        (3, 8, 11),  # 14: front toe tip
    ]

    # Contact shadow right below the thick sole
    for dx in range(1, 14):
        _, _, bot = profile[dx]
        sx = x0 + dx
        sy = y0 + bot + 1
        put_px_if_empty(img, sx, sy, pave[0] if dx in (1, 13) else ink[0])

    # Cork footbed (top plane) + thick honeycomb front sole (front face)
    for dx, (top, rim, bot) in enumerate(profile):
        px = x0 + dx
        for dy in range(top, bot + 1):
            py = y0 + dy
            # Outer cork silhouette outline
            if dy == top or dy == bot or dx == 0 or dx == 14:
                put_px(img, px, py, cedar[0])
                continue
            prev_top, _, prev_bot = profile[dx - 1]
            next_top, _, next_bot = profile[dx + 1]
            if dy < prev_top or dy > prev_bot or dy < next_top or dy > next_bot:
                put_px(img, px, py, cedar[0])
                continue

            # Top plane: tide-worn molded cork footbed (dy from top+1 to rim-1)
            if dy < rim:
                if dy == top + 1:
                    # Lit upper-back cork rim with subtle salt-bleached grain
                    if (dx + seed_offset) in (3, 11):
                        col = cream[5]
                    elif dx <= 11:
                        col = cedar[6]
                    else:
                        col = cedar[5]
                elif dy == rim - 1:
                    # Front raised cork footbed lip above the honeycomb sole
                    if dx <= 4:
                        col = cedar[5]
                    elif dx <= 11:
                        col = cedar[6] if dx % 3 != 0 else cedar[5]
                    else:
                        col = cedar[4]
                else:
                    # Molded recessed heel cup & forefoot contour
                    if 2 <= dx <= 4:
                        col = cedar[2] if dx == 2 else cedar[3]
                    elif 10 <= dx <= 12:
                        col = cedar[5] if dx == 12 else cedar[4]
                    else:
                        col = cedar[4] if (dx + dy + seed_offset) % 3 != 0 else cedar[3]
                put_px(img, px, py, col)
            else:
                # Front face (dy from rim to bot-1): thick exposed honeycomb sole!
                sy_sole = dy - rim
                is_cell = ((dx + (sy_sole % 2) + seed_offset) % 2) == 1
                if is_cell and 1 <= dx <= 13:
                    # Dark recessed honeycomb cell pocket
                    col = cedar[0] if (sy_sole == 1 or dx >= 11) else cedar[1]
                else:
                    # Raised honeycomb cell walls shaded from top-left to right toe curve
                    if sy_sole == 0:
                        col = cedar[5] if dx <= 10 else cedar[4]
                    elif dx <= 4:
                        col = cedar[4]
                    elif dx <= 11:
                        col = cedar[5] if (dx + sy_sole) % 2 == 0 else cedar[4]
                    else:
                        col = cedar[3]
                put_px(img, px, py, col)

    # Cast shadow from the arched strap onto the cork footbed
    put_px(img, x0 + 5, y0 + 3, cedar[2])
    put_px(img, x0 + 5, y0 + 4, cedar[2])
    put_px(img, x0 + 11, y0 + 3, cedar[2])
    put_px(img, x0 + 11, y0 + 4, cedar[2])
    put_px(img, x0 + 11, y0 + 5, cedar[2])

    # Broad navy canvas strap arching across the top plane (dx=6..10 at back -> dx=6..11 at front)
    for dy in range(0, 8):
        py = y0 + dy
        if dy == 0:
            # Top bridge arch rising 1px above the cork back rim
            for dx in range(6, 11):
                put_px(img, x0 + dx, py, navy[0])
        elif dy == 1:
            put_px(img, x0 + 5, py, navy[0])
            put_px(img, x0 + 6, py, navy[5])
            put_px(img, x0 + 7, py, navy[4])
            put_px(img, x0 + 8, py, navy[4])
            put_px(img, x0 + 9, py, navy[5])
            put_px(img, x0 + 10, py, navy[0])
        elif 2 <= dy <= 4:
            put_px(img, x0 + 5, py, navy[0])
            put_px(img, x0 + 6, py, navy[4] if dy == 2 else navy[5])
            put_px(img, x0 + 7, py, navy[4] if dy <= 3 else navy[3])
            put_px(img, x0 + 8, py, navy[3])
            put_px(img, x0 + 9, py, navy[3] if dy == 2 else navy[2])
            put_px(img, x0 + 10, py, navy[4] if dy == 3 else navy[2])
            put_px(img, x0 + 11, py, navy[0])
        elif dy in (5, 6):
            # Front curve of canvas strap tucking into the cork side above the sole
            put_px(img, x0 + 6, py, navy[0])
            put_px(img, x0 + 7, py, navy[3] if dy == 5 else navy[2])
            put_px(img, x0 + 8, py, navy[2])
            put_px(img, x0 + 9, py, navy[2] if dy == 5 else navy[1])
            put_px(img, x0 + 10, py, navy[1])
            put_px(img, x0 + 11, py, navy[0])
        elif dy == 7:
            for dx in range(7, 11):
                put_px(img, x0 + dx, py, navy[0])


def build_tide_worn_cork_sandals():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Two broad cork sandals lying heel to toe across the 32x16 canvas
    draw_single_cork_sandal(img, x0=1, y0=1, seed_offset=0)
    draw_single_cork_sandal(img, x0=16, y0=2, seed_offset=1)

    return img


def draw_pointed_lemon(img, cx, cy, rx, ry, tip_side, tilt_deg, calyx_pos=None):
    w, h = img.size
    yel = PAL["yellow"]
    moss = PAL["moss"]
    ang = math.radians(tilt_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    mask = [[False] * w for _ in range(h)]
    uv_store = [[None] * w for _ in range(h)]

    for y in range(h):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            dx = px - cx
            dy = py - cy
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            ut = u * tip_side

            if -1.04 <= ut <= 1.32:
                if ut <= 0.52:
                    un = ut / 1.04 if ut < 0 else ut
                    half_h = math.sqrt(max(0.0, 1.0 - un * un))
                else:
                    # Pinched conical lemon mammilla (pointed citrus tip)
                    t = (ut - 0.52) / (1.32 - 0.52)
                    h0 = math.sqrt(1.0 - 0.52 * 0.52)
                    half_h = h0 * ((1.0 - t) ** 1.32) + 0.14 * math.sin(
                        math.pi * (1.0 - t)
                    ) * (1.0 - t)
                if abs(v) <= half_h and half_h > 0.04:
                    mask[y][x] = True
                    uv_store[y][x] = (ut, v, half_h)

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or not mask[ny][nx]:
                    is_border = True
                    break
            if is_border:
                put_px(img, x, y, yel[0])
                continue

            ut, v, half_h = uv_store[y][x]
            vn = v / max(0.22, half_h)
            un_s = (ut * tip_side) / 1.15
            sx = un_s * ca - vn * sa
            sy = un_s * sa + vn * ca
            sz = math.sqrt(max(0.06, 1.0 - min(0.94, 0.62 * sx * sx + 0.75 * sy * sy)))
            dot = -0.46 * sx - 0.65 * sy + 0.60 * sz

            # Subtle citrus peel dimple pore
            dimple = ((x * 7 + y * 13) % 11 == 0) and (dot < 0.76)

            if dot > 0.78:
                col = yel[5]
            elif dot > 0.40:
                col = yel[3] if dimple else yel[4]
            elif dot > 0.02:
                col = yel[2] if dimple else yel[3]
            elif dot > -0.34:
                col = yel[2]
            else:
                col = yel[1]
            put_px(img, x, y, col)

    if calyx_pos is not None:
        gx, gy = calyx_pos
        put_px(img, gx, gy, moss[1])
        put_px(img, gx, gy - 1, moss[3])


def build_harbor_citrus_sling():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    straw = PAL["straw"]
    cream = PAL["cream"]
    blue = PAL["blue"]
    yel = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Grounded contact shadow beneath the canvas sling
    for y in range(25, 31):
        for x in range(3, 29):
            nx = (x - 15.5) / 12.2
            ny = (y - 27.2) / 3.0
            d = nx * nx + ny * ny
            if d <= 1.0:
                put_px(img, x, y, ink[0] if d < 0.76 else pave[0])

    # 2. Folded canvas lifting loop on top (x=11..21, y=1..11)
    loop_mask = set()
    for y in range(1, 12):
        for x in range(10, 22):
            if y == 1 and 13 <= x <= 18:
                loop_mask.add((x, y))
            elif y == 2 and 12 <= x <= 19:
                loop_mask.add((x, y))
            elif y in (3, 4, 5) and 11 <= x <= 20:
                # Open eye inside the folded lifting loop
                if y == 4 and x in (15, 16):
                    continue
                loop_mask.add((x, y))
            elif y in (6, 7) and 11 <= x <= 20:
                loop_mask.add((x, y))
            elif 8 <= y <= 11 and 10 <= x <= 21:
                loop_mask.add((x, y))

    for x, y in loop_mask:
        is_edge = any(
            (nx, ny) not in loop_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put_px(img, x, y, straw[0])
            continue
        if y == 2:
            put_px(img, x, y, cream[5] if x <= 16 else straw[4])
        elif y == 3:
            # Diagonal fold crease showing the loop folded over at top
            if x == 17:
                put_px(img, x, y, straw[1])
            elif x < 17:
                put_px(img, x, y, straw[5] if x <= 14 else straw[4])
            else:
                put_px(img, x, y, straw[3])
        elif y in (4, 5):
            if x == 17 and y == 4:
                put_px(img, x, y, straw[1])
            elif x == 18 and y == 4:
                put_px(img, x, y, straw[1])
            elif x <= 13:
                put_px(img, x, y, straw[4])
            elif x >= 18:
                put_px(img, x, y, straw[2])
            else:
                put_px(img, x, y, straw[2] if y == 5 else straw[3])
        elif y in (6, 7):
            if x in (14, 17):
                put_px(img, x, y, straw[1])
            elif x < 14:
                put_px(img, x, y, straw[4] if x == 12 else straw[3])
            elif x > 17:
                put_px(img, x, y, straw[2])
            else:
                put_px(img, x, y, straw[3])
        else:
            put_px(img, x, y, straw[2] if x <= 15 else straw[1])

    # 3. Grounded canvas sling base and gathered side wings cradling the fruit
    sling_mask = set()
    for y in range(13, 30):
        for x in range(2, 30):
            nx = (x - 15.5) / 13.5
            ny = (y - 21.0) / 8.2
            # Broad grounded bag footprint with ruffled bottom corners
            corner_bulge = 0.08 * math.cos(nx * 4.5) if y >= 21 else 0.0
            if nx * nx + ny * ny <= 1.0 + corner_bulge and y <= 28:
                sling_mask.add((x, y))

    for x, y in sling_mask:
        is_edge = any(
            (nx, ny) not in sling_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put_px(img, x, y, straw[0])
            continue
        # Top-left lit fabric folds on grounded canvas skirt
        fold = (x + y * 2) % 6
        if x < 9:
            if y < 20:
                col = straw[5] if fold in (0, 1) else straw[4]
            elif fold == 0:
                col = straw[1]
            elif fold in (1, 2):
                col = straw[4]
            else:
                col = straw[3]
        elif x > 22:
            if y < 19:
                col = straw[3]
            elif fold == 0:
                col = straw[1]
            else:
                col = straw[2]
        else:
            if y >= 26:
                col = straw[3] if (x < 14 and fold != 0) else straw[2]
                if x >= 19 or fold == 0:
                    col = straw[1]
            else:
                col = straw[2]
        put_px(img, x, y, col)

    # 4. Three enormous pointed yellow lemons arranged in 3/4 triangular cluster
    # Back-left lemon (pointed tip projecting left)
    draw_pointed_lemon(
        img, cx=10.2, cy=13.6, rx=5.8, ry=4.7, tip_side=-1, tilt_deg=8.0
    )
    # Back-right lemon (pointed tip projecting right)
    draw_pointed_lemon(
        img, cx=21.0, cy=13.8, rx=5.8, ry=4.7, tip_side=1, tilt_deg=-8.0
    )
    # Front-center enormous lemon resting forward in the sling pocket
    draw_pointed_lemon(
        img,
        cx=15.8,
        cy=19.4,
        rx=6.6,
        ry=5.2,
        tip_side=-1,
        tilt_deg=-10.0,
        calyx_pos=(22, 18),
    )

    # 5. Gathered canvas side flaps overlapping outer flanks so fruit sits inside sling
    left_flap = [
        (3, 17), (4, 17), (3, 18), (4, 18), (5, 18),
        (3, 19), (4, 19), (5, 19), (6, 19),
        (3, 20), (4, 20), (5, 20), (6, 20),
        (4, 21), (5, 21), (6, 21),
    ]
    for fx, fy in left_flap:
        if fx == 3 or (fx == 6) or fy == 17:
            put_px(img, fx, fy, straw[0])
        elif fy == 18:
            put_px(img, fx, fy, cream[5])
        else:
            put_px(img, fx, fy, straw[4] if fx == 4 else straw[3])

    right_flap = [
        (27, 17), (28, 17), (26, 18), (27, 18), (28, 18),
        (25, 19), (26, 19), (27, 19), (28, 19),
        (25, 20), (26, 20), (27, 20), (28, 20),
        (25, 21), (26, 21), (27, 21),
    ]
    for fx, fy in right_flap:
        if fx == 28 or (fx == 25) or fy == 17:
            put_px(img, fx, fy, straw[0])
        elif fy == 18:
            put_px(img, fx, fy, straw[3])
        else:
            put_px(img, fx, fy, straw[2] if fx == 26 else straw[1])

    # 6. Broad blue strap cupping the lower front belly of the front fruit (x=5..26)
    strap_cols = {}
    for x in range(5, 27):
        u = (x - 15.5) / 10.6
        yc = 20.6 + 3.6 * (1.0 - u * u)
        y_top = int(round(yc - 2.0))
        y_bot = int(round(yc + 2.2))
        strap_cols[x] = (y_top, y_bot)

    # Subtle contact shadow from the taut strap onto the lemon above and canvas below
    for x in range(8, 24):
        y_top, y_bot = strap_cols[x]
        if img.getpixel((x, y_top - 1))[:3] in {c[:3] for c in yel}:
            put_px(img, x, y_top - 1, yel[1] if x < 19 else yel[0])
        if y_bot + 1 < 28 and img.getpixel((x, y_bot + 1))[:3] in {c[:3] for c in straw}:
            put_px(img, x, y_bot + 1, straw[1])

    strap_mask = {
        (x, y)
        for x, (y_top, y_bot) in strap_cols.items()
        for y in range(y_top, y_bot + 1)
    }

    for x, (y_top, y_bot) in strap_cols.items():
        for y in range(y_top, y_bot + 1):
            is_edge = any(
                (nx, ny) not in strap_mask
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            if is_edge:
                put_px(img, x, y, blue[0])
                continue

            dy = y - y_top
            # Webbing box-stitch detail near left and right anchor points
            if x in (8, 23) and dy in (1, 2):
                put_px(img, x, y, blue[5] if x == 8 else blue[3])
                continue

            if dy == 1:
                # Visible top thickness edge of the cupping blue strap
                if x <= 13:
                    col = blue[5]
                elif x <= 19:
                    col = blue[4]
                else:
                    col = blue[3]
            elif dy == 2:
                if x <= 11:
                    col = blue[4]
                elif x <= 18:
                    col = blue[3]
                else:
                    col = blue[2]
            else:
                if x <= 11:
                    col = blue[3]
                elif x <= 18:
                    col = blue[2]
                else:
                    col = blue[1]
            put_px(img, x, y, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    # Touch ImageDraw to confirm standard Pillow availability per contract
    _ = ImageDraw

    sprites = [
        ("fa-ribbed-diving-hose", (32, 32), build_ribbed_diving_hose()),
        ("fa-tide-worn-cork-sandals", (32, 16), build_tide_worn_cork_sandals()),
        ("fa-harbor-citrus-sling", (32, 32), build_harbor_citrus_sling()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()