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


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put_px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put_px(img, x, y, col)


def is_mask_edge(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def draw_catkin_bolster():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    steel = PAL["steel"]
    cool = PAL["coolwhite"]
    wood = PAL["wood"]
    asphalt = PAL["asphalt"]

    # Soft opaque contact shadow on the floor (y=12..14)
    hline(img, 3, 6, 12, asphalt[1])
    hline(img, 5, 29, 13, asphalt[1])
    hline(img, 7, 28, 13, asphalt[0])
    hline(img, 8, 13, 14, asphalt[0])
    hline(img, 16, 21, 14, asphalt[0])
    hline(img, 23, 27, 14, asphalt[0])
    put_px(img, 14, 14, asphalt[1])
    put_px(img, 15, 14, asphalt[1])
    put_px(img, 22, 14, asphalt[1])

    # Three plump catkin velvet lobes (x=6..30)
    # Column vertical spans: (y_top, y_bot)
    lobe_spans = {
        6: (3, 11),
        7: (2, 12),
        8: (1, 12),
        9: (1, 13),
        10: (1, 13),
        11: (1, 13),
        12: (1, 13),
        13: (1, 12),
        14: (2, 12),  # pinch 1
        15: (1, 12),
        16: (1, 13),
        17: (1, 13),
        18: (1, 13),
        19: (1, 13),
        20: (1, 13),
        21: (1, 12),
        22: (2, 12),  # pinch 2
        23: (1, 12),
        24: (1, 13),
        25: (1, 13),
        26: (1, 13),
        27: (2, 12),
        28: (2, 11),
        29: (3, 10),
        30: (5, 8),
    }

    velvet_mask = [[False] * w for _ in range(h)]
    for x, (yt, yb) in lobe_spans.items():
        for y in range(yt, yb + 1):
            velvet_mask[y][x] = True

    lobe_centers = [(10.3, 6.5), (18.2, 6.5), (25.8, 6.5)]

    for y in range(h):
        for x in range(w):
            if not velvet_mask[y][x]:
                continue
            if is_mask_edge(velvet_mask, x, y, w, h):
                put_px(img, x, y, steel[0])
                continue

            # Determine which lobe (0, 1, 2) this pixel belongs to (with curved 3D overlap)
            curve = 1 if 5 <= y <= 9 else 0
            if x <= 14 + curve:
                cx = lobe_centers[0][0]
            elif x <= 22 + curve:
                cx = lobe_centers[1][0]
            else:
                cx = lobe_centers[2][0]

            # 3/4 top-down cylindrical velvet shading:
            # Top plane occupies y=2..6 (~42% of bolster height), front face y=7..12
            dx = (x - cx) / 4.5
            if y <= 3:
                col = steel[6] if dx <= 0.35 else steel[5]
            elif y == 4:
                col = steel[6] if dx <= 0.15 else steel[5]
            elif y in (5, 6):
                # Subtle top-to-front roll ridge of plush velvet
                col = steel[5] if dx <= 0.25 else steel[4]
            elif y in (7, 8):
                col = steel[4] if dx <= 0.3 else steel[3]
            elif y in (9, 10):
                col = steel[3] if dx <= 0.2 else steel[2]
            else:
                col = steel[2] if dx <= -0.1 else steel[1]

            put_px(img, x, y, col)

    # Top-left velvet sheen highlights on the 3 plump domes (top plane)
    for hx, hy in (
        (9, 3), (10, 3), (11, 3), (9, 4),
        (17, 3), (18, 3), (19, 3), (17, 4),
        (24, 3), (25, 3), (26, 3), (25, 4),
    ):
        put_px(img, hx, hy, cool[4])

    # Curved 3D lobe overlap creases & cast shadows (Lobe 1 -> Lobe 2 -> Lobe 3)
    for seam_x in (14, 22):
        for y in range(3, 12):
            cx_s = seam_x + (1 if 5 <= y <= 9 else 0)
            if velvet_mask[y][cx_s] and not is_mask_edge(velvet_mask, cx_s, y, w, h):
                put_px(img, cx_s, y, steel[2] if y <= 5 else steel[1])
            # Soft shadow on adjacent lobe right of seam
            if velvet_mask[y][cx_s + 1] and not is_mask_edge(velvet_mask, cx_s + 1, y, w, h):
                put_px(img, cx_s + 1, y, steel[4] if y <= 5 else steel[2])
            # Plush pillow rim catchlight just left of seam
            if y in (4, 5, 6) and velvet_mask[y][cx_s - 1]:
                put_px(img, cx_s - 1, y, steel[5])

    # Subtle catkin scale / bract tuft chevrons across the silver-grey velvet
    for bx in (10, 18, 26):
        # Upper-front bract tuft
        put_px(img, bx, 6, steel[6])
        put_px(img, bx + 1, 7, steel[5])
        put_px(img, bx + 1, 8, steel[2])
        put_px(img, bx, 9, steel[2])
        # Secondary catkin tuft
        put_px(img, bx - 2, 7, steel[5])
        put_px(img, bx - 1, 8, steel[3])

    # Tapered brown stem cap at the left end (x=1..8), gripping Lobe 1 with scalloped bracts
    cap_pixels = set()
    cap_spans = {
        1: [(6, 7)],
        2: [(5, 8)],
        3: [(4, 9)],
        4: [(3, 10)],
        5: [(2, 11)],
        6: [(2, 12)],
        7: [(2, 4), (5, 9), (10, 12)],
        8: [(6, 8)],
    }
    for x, ranges in cap_spans.items():
        for yt, yb in ranges:
            for y in range(yt, yb + 1):
                cap_pixels.add((x, y))

    cap_mask = [[(x, y) in cap_pixels for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            if not cap_mask[y][x]:
                continue
            if is_mask_edge(cap_mask, x, y, w, h):
                put_px(img, x, y, wood[0])
                continue
            # 3/4 top-down wooden/bark stem cap shading
            if y <= 4:
                col = wood[6] if x in (5, 6) else wood[5]
            elif y <= 6:
                col = wood[5] if x <= 5 else wood[4]
            elif y <= 8:
                col = wood[4] if x <= 4 else wood[3]
            elif y <= 10:
                col = wood[2]
            else:
                col = wood[1]
            put_px(img, x, y, col)

    # Stem cap highlight & wood grain detail
    put_px(img, 5, 3, wood[6])
    put_px(img, 6, 3, wood[6])
    put_px(img, 4, 4, wood[6])
    put_px(img, 3, 5, wood[5])
    put_px(img, 2, 6, wood[4])

    return img


def draw_violet_spinning_wheel():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cream = PAL["cream"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]
    navy = PAL["navy"]
    pink = PAL["pink"]
    white = PAL["white"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Floor contact shadows (opaque dark ramp pixels)
    hline(img, 7, 10, 38, asphalt[1])
    hline(img, 21, 24, 38, asphalt[1])
    hline(img, 3, 7, 43, asphalt[0])
    hline(img, 24, 28, 43, asphalt[0])
    put_px(img, 3, 44, asphalt[1])
    put_px(img, 6, 44, asphalt[1])
    put_px(img, 25, 44, asphalt[1])
    put_px(img, 28, 44, asphalt[1])
    hline(img, 8, 23, 44, asphalt[0])
    hline(img, 9, 22, 45, asphalt[0])
    hline(img, 11, 20, 46, asphalt[1])

    # 2. Recessed 3/4 back birch legs (x=8..10 and x=21..23, y=30..38)
    # Leaves wide central open gap x=11..20 (10px wide) above the treadle!
    for lx in (8, 21):
        vline(img, lx, 30, 38, cream[0])
        vline(img, lx + 2, 30, 38, cream[0])
        vline(img, lx + 1, 30, 37, cream[3] if lx == 8 else cream[2])
        put_px(img, lx + 1, 38, cream[0])
        put_px(img, lx + 1, 34, cream[1])  # birch bark notch

    # Slender pitman drive rod on right side (x=22..23, y=15..37) connecting wheel crank to treadle
    vline(img, 21, 16, 26, cream[0])
    vline(img, 22, 16, 26, cream[3])
    vline(img, 23, 16, 26, cream[0])

    # 3. Five broad violet petals forming the spokes inside the wheel
    cx, cy = 15.5, 14.0
    rx_in, ry_in = 9.3, 8.9
    petal_angles = [-90.0, -18.0, 54.0, 126.0, 198.0]
    gap_angles = [-54.0, 18.0, 90.0, 162.0, -126.0]

    petal_owner = [[-1] * w for _ in range(h)]
    for y in range(2, 26):
        for x in range(4, 28):
            dx = x - cx
            dy = (y - cy) * (rx_in / ry_in)
            r = math.hypot(dx, dy)
            if r < 2.0 or r > 9.7:
                continue
            ang = math.degrees(math.atan2(dy, dx))

            # Perpendicular distance in pixels to nearest inter-petal gap ray
            min_gap_dist = 99.0
            for ga in gap_angles:
                diff = abs(((ang - ga + 180.0) % 360.0) - 180.0)
                if diff < 50.0:
                    d_perp = r * math.sin(math.radians(diff))
                    if d_perp < min_gap_dist:
                        min_gap_dist = d_perp

            # Require clear open gap channel between adjacent petals, while keeping petals broad
            req_gap = 1.08 + 0.06 * max(0.0, r - 4.0)
            if min_gap_dist < req_gap:
                continue

            # Nearest petal index & rounded botanical petal outer curve
            best_i = 0
            best_da = 999.0
            for i, pa in enumerate(petal_angles):
                da = abs(((ang - pa + 180.0) % 360.0) - 180.0)
                if da < best_da:
                    best_da = da
                    best_i = i

            # Slight rounded obovate petal tip tucking into the wooden rim
            max_r = 9.5 - 0.0012 * (best_da ** 2)
            if r <= max_r:
                petal_owner[y][x] = best_i

    for i, pa in enumerate(petal_angles):
        pmask = [[petal_owner[y][x] == i for x in range(w)] for y in range(h)]
        pa_rad = math.radians(pa)
        px_dir, py_dir = math.cos(pa_rad), math.sin(pa_rad)

        for y in range(2, 26):
            for x in range(4, 28):
                if not pmask[y][x]:
                    continue
                dx = x - cx
                dy = (y - cy) * (rx_in / ry_in)
                r = math.hypot(dx, dy)

                if r > 2.3 and is_mask_edge(pmask, x, y, w, h):
                    put_px(img, x, y, ink[0])
                    continue

                ang = math.degrees(math.atan2(dy, dx))
                da = ((ang - pa + 180.0) % 360.0) - 180.0

                # Top-left directional illumination + petal contour & deep violet throat vein
                light = (-0.65 * (dx / max(r, 1.0)) - 0.75 * (dy / max(r, 1.0)))
                cross = (-py_dir * dx + px_dir * dy)

                if r < 4.3 and abs(da) < 11.0:
                    col = pink[1] if light > -0.1 else ink[2]
                elif abs(da) < 4.5 and r < 6.8:
                    col = ink[2]
                else:
                    score = light * 0.65 - 0.08 * cross + 0.15 * ((r - 5.0) / 4.0)
                    if score > 0.42:
                        col = white[2] if (r > 6.2 and light > 0.55) else navy[5]
                    elif score > 0.05:
                        col = navy[4]
                    elif score > -0.32:
                        col = navy[3]
                    else:
                        col = ink[2]
                put_px(img, x, y, col)

    # 4. Pale birch wheel rim in 3/4 top-down view (top thickness plane + front ring)
    rim_front = [[False] * w for _ in range(h)]
    rim_top = [[False] * w for _ in range(h)]
    for y in range(1, 28):
        for x in range(2, 30):
            # Front face of wooden ring centered at (15.5, 14.4)
            d_f_out = math.hypot((x - 15.5) / 12.1, (y - 14.4) / 11.6)
            d_f_in = math.hypot((x - 15.5) / 9.1, (y - 14.4) / 8.7)
            if d_f_out <= 1.0 and d_f_in >= 1.0:
                rim_front[y][x] = True

            # Shifted upper plane centered at (15.5, 13.1) for 3/4 top-down rim depth
            d_t_out = math.hypot((x - 15.5) / 12.1, (y - 13.1) / 11.4)
            d_t_in = math.hypot((x - 15.5) / 9.1, (y - 13.1) / 8.5)
            if d_t_out <= 1.0 and d_t_in >= 1.0:
                rim_top[y][x] = True

    rim_union = [[rim_front[y][x] or rim_top[y][x] for x in range(w)] for y in range(h)]

    for y in range(1, 28):
        for x in range(2, 30):
            if not rim_union[y][x]:
                continue
            if is_mask_edge(rim_union, x, y, w, h):
                put_px(img, x, y, cream[0])
                continue

            nx = (x - 15.5) / 12.0
            ny = (y - 14.0) / 11.5
            # Visible top plane thickness (upper crest or lower inner rim shelf)
            is_top_shelf = rim_top[y][x] and (not rim_front[y][x] or y <= 4 or (y >= 21 and y <= 23 and abs(x - 15.5) <= 6))
            if is_top_shelf and ny < 0.85:
                col = cream[6] if nx < 0.25 else cream[5]
            else:
                light = -0.65 * nx - 0.65 * ny
                if light > 0.45:
                    col = cream[6]
                elif light > 0.12:
                    col = cream[5]
                elif light > -0.22:
                    col = cream[4]
                elif light > -0.55:
                    col = cream[3]
                else:
                    col = cream[2]
            put_px(img, x, y, col)

    # Pale birch bark horizontal lenticel flecks on the wheel rim
    for bx, by, bc in (
        (6, 7, cream[2]), (7, 7, cream[1]),
        (23, 7, cream[1]), (24, 7, cream[1]),
        (5, 16, cream[1]), (6, 16, cream[2]),
        (25, 15, cream[1]), (26, 15, cream[0]),
        (11, 24, cream[1]), (12, 24, cream[2]),
        (20, 24, cream[1]),
    ):
        if rim_union[by][bx] and not is_mask_edge(rim_union, bx, by, w, h):
            put_px(img, bx, by, bc)

    # 5. Central golden-yellow & birch floral axle hub
    hub_mask = [[False] * w for _ in range(h)]
    for y in range(11, 18):
        for x in range(12, 20):
            if math.hypot(x - 15.5, (y - 14.0) * 1.05) <= 2.5:
                hub_mask[y][x] = True

    for y in range(11, 18):
        for x in range(12, 20):
            if not hub_mask[y][x]:
                continue
            if is_mask_edge(hub_mask, x, y, w, h):
                put_px(img, x, y, yellow[0])
            else:
                if x <= 15 and y <= 13:
                    put_px(img, x, y, yellow[5])
                elif x <= 16 and y <= 14:
                    put_px(img, x, y, yellow[4])
                else:
                    put_px(img, x, y, yellow[3])

    # 6. Upright pale-birch side maidens (x=3..5 and x=26..28, y=11..27) & 3/4 bench frame (y=26..30)
    for ux in (3, 26):
        # Finial cap top plane at y=11..12
        hline(img, ux, ux + 2, 11, cream[0])
        put_px(img, ux, 12, cream[0])
        put_px(img, ux + 1, 12, cream[6] if ux == 3 else cream[5])
        put_px(img, ux + 2, 12, cream[0])
        # Post body y=13..27
        for y in range(13, 27):
            put_px(img, ux, y, cream[0])
            put_px(img, ux + 1, y, cream[5] if ux == 3 else cream[4])
            put_px(img, ux + 2, y, cream[0])
        # Birch bark flecks on upright posts
        put_px(img, ux + 1, 18, cream[2])
        put_px(img, ux + 1, 23, cream[1])

    # 3/4 horizontal pale-birch cradle bench (x=3..28, y=26..30)
    # y=26: back outline (dipping around wheel slot x=12..19)
    hline(img, 3, 12, 26, cream[0])
    hline(img, 19, 28, 26, cream[0])
    # y=27..28: visible 3/4 top plane of bench
    for y in (27, 28):
        put_px(img, 3, y, cream[0])
        hline(img, 4, 15, y, cream[6] if y == 27 else cream[5])
        hline(img, 16, 27, y, cream[5] if y == 27 else cream[4])
        put_px(img, 28, y, cream[0])
    # Wheel slot shadow in center of bench top plane
    hline(img, 13, 18, 27, cream[2])
    hline(img, 12, 19, 26, cream[0])
    # y=29: front vertical thickness of bench
    put_px(img, 3, 29, cream[0])
    hline(img, 4, 15, 29, cream[3])
    hline(img, 16, 27, 29, cream[2])
    put_px(img, 28, 29, cream[0])
    # y=30: bottom outline of bench
    hline(img, 3, 28, 30, cream[0])

    # Small spun white yarn bobbin perched neatly on left of bench top (x=7..10, y=24..27)
    draw.rectangle([7, 24, 10, 27], outline=white[0], fill=white[5])
    put_px(img, 8, 25, white[6])
    put_px(img, 9, 25, white[6])
    put_px(img, 8, 26, white[4])
    put_px(img, 9, 26, white[3])

    # 7. Front pale-birch legs (x=4..6 and x=25..27, y=30..43)
    # Leaves open gaps at x=7 (between front/back left legs), x=24 (right legs),
    # and wide open gap x=11..20, y=31..35 right above the treadle!
    for fx in (4, 25):
        for y in range(31, 43):
            put_px(img, fx, y, cream[0])
            put_px(img, fx + 1, y, cream[5] if fx == 4 else cream[3])
            put_px(img, fx + 2, y, cream[0])
        put_px(img, fx + 1, 35, cream[2])
        put_px(img, fx + 1, 40, cream[1])
        hline(img, fx, fx + 2, 43, cream[0])

    # Small lower pivot pins at y=40 connecting front legs to treadle sides
    put_px(img, 7, 40, cedar[0])
    put_px(img, 24, 40, cedar[0])
    # Pitman rod connection behind bench down to right side of treadle (x=21..22, y=31..36)
    vline(img, 21, 31, 36, cream[0])
    vline(img, 22, 31, 36, cream[3])
    vline(img, 23, 31, 36, cream[0])

    # 8. Wide wooden treadle at the front (x=7..24, y=36..44) in 3/4 top-down perspective
    # Top plane occupies y=36..41 (6px deep top surface), front edge thickness y=42..44
    treadle_top_spans = {
        36: (9, 22),
        37: (8, 23),
        38: (7, 24),
        39: (7, 24),
        40: (7, 24),
        41: (8, 23),
    }
    treadle_mask = [[False] * w for _ in range(h)]
    for y, (x1, x2) in treadle_top_spans.items():
        for x in range(x1, x2 + 1):
            treadle_mask[y][x] = True
    for x in range(8, 24):
        treadle_mask[42][x] = True
    for x in range(9, 23):
        treadle_mask[43][x] = True
        treadle_mask[44][x] = True

    for y in range(36, 45):
        for x in range(7, 25):
            if not treadle_mask[y][x]:
                continue
            if is_mask_edge(treadle_mask, x, y, w, h):
                put_px(img, x, y, cedar[0])
                continue

            if y <= 41:
                # Broad 3/4 top surface of the wooden foot treadle
                if x <= 12 and y <= 39:
                    col = cedar[6]
                elif x <= 18:
                    col = cedar[5]
                else:
                    col = cedar[4]
                # Carved foot-pedal slats / wood grooves on top plane
                if x in (11, 15, 19) and 38 <= y <= 40:
                    col = cedar[3]
                if y == 41:
                    col = cedar[5] if x <= 15 else cedar[4]
            elif y == 42:
                # Crease / upper bevel of front vertical face
                col = cedar[3] if x <= 14 else cedar[2]
            else:
                # Shaded front thickness face (y=43)
                col = cedar[2] if x <= 14 else cedar[1]
            put_px(img, x, y, col)

    return img


def draw_poppy_salt_cellar():
    random.seed(1337)
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    midori = PAL["midori"]
    green = PAL["green"]
    white = PAL["white"]
    cool = PAL["coolwhite"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    cx = 15.5

    # 1. Soft opaque contact shadow on floor (y=28..31)
    for y in range(28, 32):
        for x in range(5, 27):
            d = math.hypot((x - cx) / 10.2, (y - 29.6) / 1.8)
            if d <= 0.78:
                put_px(img, x, y, asphalt[0])
            elif d <= 1.0:
                put_px(img, x, y, asphalt[1])

    # 2. Scalloped poppy-crown lid tipped back behind the broad opening (y=1..10, x=7..24)
    lid_cx, lid_cy = 15.5, 6.6
    lid_front = [[False] * w for _ in range(h)]
    lid_back = [[False] * w for _ in range(h)]

    for y in range(1, 12):
        for x in range(6, 26):
            # Front/inner face of tipped crown disc
            dx = (x - lid_cx) / 8.2
            dy = (y - lid_cy) / 5.0
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # 9-lobe radial poppy crown modulation (~5-6 prominent scallops across visible upper arc)
            scallop = 1.0 + 0.13 * math.cos(9.0 * ang)
            if r <= scallop and y <= 10:
                lid_front[y][x] = True

            # Upper-back ceramic thickness shifted 1px up
            dy_b = (y - (lid_cy - 1.0)) / 5.0
            r_b = math.hypot(dx, dy_b)
            ang_b = math.atan2(dy_b, dx)
            scallop_b = 1.0 + 0.13 * math.cos(9.0 * ang_b)
            if r_b <= scallop_b and y <= 10:
                lid_back[y][x] = True

    lid_mask = [[lid_front[y][x] or lid_back[y][x] for x in range(w)] for y in range(h)]

    for y in range(1, 11):
        for x in range(6, 26):
            if not lid_mask[y][x]:
                continue
            if is_mask_edge(lid_mask, x, y, w, h):
                put_px(img, x, y, midori[0])
                continue

            dx = x - lid_cx
            dy = (y - lid_cy) * (8.2 / 5.0)
            r_px = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)

            # Upper scalloped crown thickness rim catches top-left light
            if lid_back[y][x] and not lid_front[y][x]:
                put_px(img, x, y, midori[7] if dx < 0 else midori[5])
                continue

            # Radial stigmatic crown rays on the tipped poppy lid face
            ray_val = math.cos(9.0 * ang)
            if r_px < 1.8:
                col = midori[6] if dx <= 0 else midori[4]
            elif ray_val > 0.55:
                # Raised radial crown ridges
                col = midori[6] if dx < -1 else (midori[5] if dx < 3 else midori[4])
            elif ray_val < -0.45:
                # Recessed grooves between scallops
                col = midori[2] if dx > 0 else midori[3]
            else:
                col = green[3] if dx < -1 else (midori[4] if dx < 3 else green[2])
            put_px(img, x, y, col)

    # 3. Flared ceramic pedestal foot (y=24..30, x=7..24)
    foot_mask = [[False] * w for _ in range(h)]
    for y in range(24, 31):
        if y == 24:
            hw = 5.5
        elif y == 25:
            hw = 6.2
        elif y == 26:
            hw = 7.6
        elif y == 27:
            hw = 8.6
        else:
            # Elliptical 3/4 bottom curve centered at y=27.6, ry=2.6
            rem = 1.0 - ((y - 27.6) / 2.6) ** 2
            hw = 8.7 * math.sqrt(rem) if rem > 0 else -1.0
        if hw > 0:
            for x in range(w):
                if abs(x - cx) <= hw:
                    foot_mask[y][x] = True

    for y in range(24, 31):
        for x in range(6, 26):
            if not foot_mask[y][x]:
                continue
            if is_mask_edge(foot_mask, x, y, w, h):
                put_px(img, x, y, midori[0])
                continue

            u = (x - cx) / 8.5
            if y <= 27:
                # Flared upper 3/4 slope of the pedestal foot
                if u < -0.45:
                    col = midori[7] if y == 27 else midori[6]
                elif u < -0.05:
                    col = midori[6]
                elif u < 0.35:
                    col = midori[4]
                else:
                    col = green[2]
            else:
                # Lower vertical rim of the flared foot
                if u < -0.35:
                    col = midori[5]
                elif u < 0.1:
                    col = green[2]
                elif u < 0.5:
                    col = midori[2]
                else:
                    col = midori[1]
            put_px(img, x, y, col)

    # 4. Melon-sized green ceramic poppy capsule body (y=8..26, x=3..28)
    body_hw_table = {
        12: 10.2,
        13: 11.1,
        14: 11.9,
        15: 12.4,
        16: 12.6,
        17: 12.6,
        18: 12.5,
        19: 12.2,
        20: 11.7,
        21: 10.9,
        22: 9.8,
        23: 8.4,
        24: 6.8,
    }

    body_mask = [[False] * w for _ in range(h)]
    # Top mouth ellipse centered at (15.5, 12.0), rx=10.2, ry=4.2
    for y in range(7, 17):
        for x in range(3, 29):
            if math.hypot((x - cx) / 10.2, (y - 12.0) / 4.2) <= 1.0:
                body_mask[y][x] = True

    # Plump melon body with curved 3/4 lower waist seam (y=12..26)
    for y in range(12, 27):
        for x in range(3, 29):
            if y <= 24:
                if abs(x - cx) <= body_hw_table[y]:
                    body_mask[y][x] = True
            else:
                # Curved lower waist collar wrapping around top of flared foot
                if math.hypot((x - cx) / 6.3, (y - 24.3) / 1.9) <= 1.0:
                    body_mask[y][x] = True

    for y in range(7, 27):
        for x in range(2, 30):
            if not body_mask[y][x]:
                continue
            if is_mask_edge(body_mask, x, y, w, h):
                put_px(img, x, y, midori[0])
                continue

            # Front capsule wall shading with 5 meridional poppy-pod lobes/ribs
            hw = body_hw_table.get(y, 10.0 if y < 12 else 6.3)
            u = max(-0.98, min(0.98, (x - cx) / max(hw, 1.0)))
            v = (y - 17.5) / 8.2

            # 5 plump vertical ribs across front hemisphere (grooves at u = +-0.21, +-0.63)
            rib_phase = math.cos(u * math.pi * 2.4)
            is_groove = abs(abs(u) - 0.21) < 0.045 or abs(abs(u) - 0.63) < 0.045

            # Surface normal tilted by spherical form + gentle carpel rib curvature
            nx = u + 0.14 * math.sin(u * math.pi * 2.4)
            ny = v
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx * 0.65 + ny * ny * 0.65)))
            n_len = math.sqrt(nx * nx + ny * ny + nz * nz)
            nx, ny, nz = nx / n_len, ny / n_len, nz / n_len

            # Top-left directional light (-0.55, -0.55, 0.63)
            intensity = -0.55 * nx - 0.55 * ny + 0.63 * nz
            if is_groove and y >= 15:
                intensity -= 0.14
            elif rib_phase > 0.5:
                intensity += 0.04

            if intensity > 0.80:
                col = midori[7]
            elif intensity > 0.66:
                col = midori[6]
            elif intensity > 0.50:
                col = midori[5]
            elif intensity > 0.34:
                col = green[3] if rib_phase > 0 else midori[4]
            elif intensity > 0.18:
                col = green[2]
            elif intensity > 0.02:
                col = midori[2]
            else:
                col = midori[1]

            put_px(img, x, y, col)

    # Ceramic specular highlights on upper-left swell of the left two poppy lobes
    for sx, sy in ((7, 16), (7, 17), (8, 16), (12, 17)):
        put_px(img, sx, sy, cool[5])
    for sx, sy in ((6, 17), (8, 17), (7, 18), (11, 17), (12, 18)):
        put_px(img, sx, sy, midori[7])

    # Botanical poppy sub-rim pore dimples tucked under the front glazed lip
    for px_pore, py_pore in ((6, 15), (10, 16), (15, 17), (21, 16), (25, 15)):
        put_px(img, px_pore, py_pore, midori[1])
        put_px(img, px_pore, py_pore + 1, midori[5] if px_pore < 18 else midori[3])

    # 5. Glazed ceramic mouth lip & broad opening full of white salt (y=8..16, x=6..25)
    for y in range(8, 17):
        for x in range(5, 27):
            d_out = math.hypot((x - cx) / 9.6, (y - 12.0) / 3.9)
            d_in = math.hypot((x - cx) / 8.2, (y - 11.9) / 3.1)
            if d_in < 1.0 <= 99.0:
                pass
            if d_out <= 1.0 and d_in >= 1.0:
                # Top-facing glazed ceramic rim lip
                if x < 14 and y >= 11:
                    put_px(img, x, y, midori[7])
                elif x < 18:
                    put_px(img, x, y, midori[6])
                elif x < 22:
                    put_px(img, x, y, midori[5])
                else:
                    put_px(img, x, y, midori[4])

    # Small brass/gold hinge at back center (x=15..16, y=7..8) joining tipped crown lid to rim
    put_px(img, 15, 7, yellow[0])
    put_px(img, 16, 7, yellow[0])
    put_px(img, 15, 8, yellow[4])
    put_px(img, 16, 8, yellow[2])

    # Broad heaped mound of sparkling white salt crystals filling the opening
    salt_mask = [[False] * w for _ in range(h)]
    for y in range(8, 16):
        for x in range(7, 25):
            # Lower half bounded by inner ceramic lip; upper half mounds gently above rear rim
            ry_s = 3.5 if y < 11.6 else 2.9
            if math.hypot((x - cx) / 8.1, (y - 11.6) / ry_s) <= 1.0:
                salt_mask[y][x] = True

    for y in range(8, 16):
        for x in range(7, 25):
            if not salt_mask[y][x]:
                continue
            sx = (x - cx) / 8.1
            sy = (y - 11.3) / 3.3
            # Dome illumination from top-left
            s_light = -0.55 * sx - 0.55 * sy + 0.5 * (1.0 - min(1.0, sx * sx + sy * sy))
            grain = ((x * 7 + y * 13) % 5) - 2  # deterministic crystalline facet variation

            if s_light > 0.42:
                col = white[6] if grain >= -1 else cool[5]
            elif s_light > 0.16:
                col = white[6] if grain == 2 else (white[5] if grain >= 0 else cool[4])
            elif s_light > -0.10:
                col = white[5] if grain == 2 else (white[4] if grain >= 0 else cool[3])
            else:
                col = cool[3] if grain >= 1 else (white[3] if grain >= -1 else white[2])

            # Crisp inner-rim contact shading at very bottom/right edge of salt
            if not salt_mask[y + 1][x] and y >= 13:
                col = white[4] if x <= 14 else (cool[3] if x <= 19 else white[2])
            put_px(img, x, y, col)

    # Extra bright crystal glints on salt crest
    for gx, gy in ((11, 10), (13, 9), (15, 10), (12, 12), (17, 11)):
        if salt_mask[gy][gx]:
            put_px(img, gx, gy, white[6])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-catkin-bolster", (32, 16), draw_catkin_bolster),
        ("fa-elven-violet-spinning-wheel", (32, 48), draw_violet_spinning_wheel),
        ("fa-elven-poppy-salt-cellar", (32, 32), draw_poppy_salt_cellar),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()