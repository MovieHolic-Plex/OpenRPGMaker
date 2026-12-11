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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(draw, x1, x2, y, color):
    if x1 <= x2:
        draw.rectangle([x1, y, x2, y], fill=color)


def is_border_4(mask, x, y, w, h):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_crown_from_puffs(img, puffs, outline_col, ramp_shades, cutouts=()):
    w, h = img.size
    mask = [[False] * w for _ in range(h)]
    owner = [[-1] * w for _ in range(h)]
    local_coords = [[(0.0, 0.0)] * w for _ in range(h)]

    for idx, (cx, cy, rx, ry) in enumerate(puffs):
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                lx = (x - cx) / rx
                ly = (y - cy) / ry
                d2 = lx * lx + ly * ly
                if d2 <= 1.0:
                    mask[y][x] = True
                    # Earlier puffs in list sit higher/frontmost in canopy layering
                    if owner[y][x] == -1:
                        owner[y][x] = idx
                        local_coords[y][x] = (lx, ly)

    for cx, cy in cutouts:
        if 0 <= cx < w and 0 <= cy < h:
            mask[cy][cx] = False

    xs = [x for y in range(h) for x in range(w) if mask[y][x]]
    ys = [y for y in range(h) for x in range(w) if mask[y][x]]
    x_min, x_max = min(xs), max(xs)
    y_min, y_max = min(ys), max(ys)
    span_x = max(1.0, float(x_max - x_min))
    span_y = max(1.0, float(y_max - y_min))
    n_shades = len(ramp_shades)

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if not mask[y][x]:
                continue
            if is_border_4(mask, x, y, w, h):
                px(img, x, y, outline_col)
                continue

            gx = (x - x_min) / span_x
            gy = (y - y_min) / span_y
            lx, ly = local_coords[y][x]

            # Strong 3/4 top-down dome light: top ~35-40% plane catches bright sun
            g_light = (1.0 - gy) * 0.64 + (1.0 - gx) * 0.26
            p_light = -0.42 * lx - 0.62 * ly
            cluster_tex = (((x // 2) * 7 + (y // 2) * 13 + (x + y) % 2) % 5 - 2) * 0.048
            val = g_light + 0.30 * p_light + cluster_tex

            # Carve overlapping bough shadow beneath upper puff rims
            if y > 0 and mask[y - 1][x] and owner[y - 1][x] != owner[y][x]:
                if owner[y - 1][x] < owner[y][x]:
                    val -= 0.16

            # Map [0.08 .. 0.88] across ramp_shades
            norm = (val - 0.10) / 0.76
            s_idx = int(round(norm * (n_shades - 1)))
            s_idx = max(0, min(n_shades - 1, s_idx))
            px(img, x, y, ramp_shades[s_idx])


def draw_bent_aspen_pair():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fol = PAL["foliage"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    con = PAL["concrete"]
    wht = PAL["white"]
    sol = PAL["soil"]
    wod = PAL["wood"]

    # 1. Ground contact shadow (opaque dark ramp shades)
    for y in range(41, 47):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.6
            dy = (y - 44.0) / 2.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                px(img, x, y, fol[0] if d2 < 0.62 else sol[0])

    # 2. Back half of shared grassy foot mound
    for y in range(37, 44):
        for x in range(8, 24):
            dx = (x - 15.5) / 7.5
            dy = (y - 41.2) / 3.4
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, fol[1] if y > 39 else fol[2])
    back_tufts = [
        [(9, 40), (8, 37), (10, 39)],
        [(12, 39), (11, 36), (13, 39)],
        [(20, 39), (21, 36), (22, 40)],
        [(22, 41), (24, 38), (23, 41)],
    ]
    for poly in back_tufts:
        draw.polygon(poly, fill=fol[3])

    # 3. Two pale aspen trunks leaning apart from one shared base
    trunk_mask = [[False] * w for _ in range(h)]
    trunk_side = [[0.0] * w for _ in range(h)]  # -1 left lit edge .. +1 right shaded edge

    def stamp_bezier_trunk(p0, p1, p2, r0, r1):
        steps = 120
        for i in range(steps + 1):
            t = i / steps
            mt = 1.0 - t
            cx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            cy = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            rad = r0 + (r1 - r0) * t
            x0 = max(0, int(math.floor(cx - rad - 1)))
            x1 = min(w - 1, int(math.ceil(cx + rad + 1)))
            y0 = max(0, int(math.floor(cy - rad - 1)))
            y1 = min(h - 1, int(math.ceil(cy + rad + 1)))
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    dx = x - cx
                    dy = y - cy
                    if dx * dx + dy * dy <= rad * rad:
                        trunk_mask[y][x] = True
                        trunk_side[y][x] = max(-1.0, min(1.0, dx / max(0.8, rad)))

    # Left trunk leans left into gold crown; right trunk leans right into taller green crown
    stamp_bezier_trunk((14.5, 41.2), (10.2, 31.5), (7.6, 20.0), 2.15, 1.75)
    stamp_bezier_trunk((7.6, 20.5), (6.0, 19.0), (5.0, 17.5), 1.35, 1.05)
    stamp_bezier_trunk((8.0, 21.0), (9.8, 19.5), (10.8, 18.2), 1.25, 1.0)

    stamp_bezier_trunk((16.6, 41.2), (21.8, 29.5), (21.6, 14.8), 2.35, 1.85)
    stamp_bezier_trunk((21.4, 16.5), (19.5, 14.5), (18.2, 13.0), 1.35, 1.05)
    stamp_bezier_trunk((21.8, 16.5), (23.8, 14.8), (25.0, 13.5), 1.35, 1.05)

    for y in range(12, 43):
        row_xs = [x for x in range(w) if trunk_mask[y][x]]
        if not row_xs:
            continue
        for x in row_xs:
            # Outline horizontal sides and tips with dark concrete[0]
            left_edge = x == 0 or not trunk_mask[y][x - 1]
            right_edge = x == w - 1 or not trunk_mask[y][x + 1]
            top_edge = y == 0 or not trunk_mask[y - 1][x]
            bot_edge = y == h - 1 or not trunk_mask[y + 1][x]
            if left_edge or right_edge or top_edge or bot_edge:
                px(img, x, y, con[0])
                continue

            s = trunk_side[y][x]
            # Cast shadow directly beneath left gold crown (y 24..26) & right green crown (y 21..23)
            in_canopy_shadow = (x < 15 and 23 <= y <= 26) or (x >= 15 and 20 <= y <= 23)
            if in_canopy_shadow:
                col = con[3] if s < -0.15 else (con[2] if s < 0.35 else con[1])
            else:
                if s < -0.25:
                    col = wht[6] if (y % 5 != 0) else wht[5]
                elif s < 0.22:
                    col = wht[5] if s < 0.0 else con[6]
                else:
                    col = con[4] if s < 0.55 else con[2]
            px(img, x, y, col)

    # Characteristic dark aspen bark eyes/scars & rough shared base furrow
    bark_marks = [
        # Left trunk scars
        (9, 28, con[0]), (10, 28, con[2]),
        (10, 32, con[1]), (11, 32, con[0]),
        (12, 36, con[0]), (13, 36, con[2]),
        # Right trunk scars
        (21, 24, con[0]), (22, 24, con[2]),
        (20, 28, con[2]), (21, 28, con[0]),
        (20, 33, con[0]), (21, 33, con[1]),
        (18, 36, con[1]), (19, 36, con[0]),
        # Shared basal bark split
        (15, 38, wod[1]), (15, 39, con[0]), (16, 39, wod[1]), (15, 40, wod[0]),
    ]
    for bx, by, bcol in bark_marks:
        if trunk_mask[by][bx]:
            px(img, bx, by, bcol)

    # 4. Front grassy foot (3/4 top tufts + front blades overlapping trunk root collar)
    grass_mask = [[False] * w for _ in range(h)]
    for y in range(40, 46):
        for x in range(8, 24):
            dx = (x - 15.5) / 7.8
            dy = (y - 42.8) / 2.6
            if dx * dx + dy * dy <= 1.0:
                grass_mask[y][x] = True

    # Upward grass blade spikes emerging in front of trunks
    blade_columns = [
        (9, 39, 43), (10, 38, 44), (11, 40, 44), (12, 38, 45), (13, 39, 45),
        (14, 37, 45), (15, 39, 45), (16, 38, 45), (17, 37, 45), (18, 39, 45),
        (19, 38, 45), (20, 40, 44), (21, 38, 44), (22, 40, 43),
    ]
    for bx, y_top, y_bot in blade_columns:
        for by in range(y_top, y_bot + 1):
            grass_mask[by][bx] = True

    for y in range(36, 46):
        for x in range(7, 25):
            if not grass_mask[y][x]:
                continue
            if is_border_4(grass_mask, x, y, w, h) and y >= 40:
                px(img, x, y, fol[0])
            else:
                # Top-left lit grass blades
                if y <= 38:
                    px(img, x, y, fol[6] if x < 17 else fol[5])
                elif y <= 40:
                    px(img, x, y, fol[5] if (x + y) % 2 == 0 and x < 19 else fol[4])
                elif y <= 42:
                    px(img, x, y, fol[4] if x < 14 else (fol[3] if x < 20 else fol[2]))
                else:
                    px(img, x, y, fol[2] if x < 16 else fol[1])

    # Fallen gold aspen leaf accents nestled on left side of grassy foot
    px(img, 10, 42, yel[4])
    px(img, 11, 43, yel[3])
    px(img, 13, 42, yel[4])

    # 5. Right taller green crown (y=1..22, x=12..30)
    green_puffs = [
        (20.8, 5.5, 5.4, 4.4),   # Sunlit top dome peak
        (16.6, 8.8, 4.7, 4.1),   # Upper-left bough
        (25.2, 9.0, 4.8, 4.2),   # Upper-right bough
        (21.0, 12.6, 5.4, 4.5),  # Mid-front dome
        (15.5, 13.8, 4.0, 3.8),  # Mid-left cluster
        (26.0, 14.2, 4.5, 4.0),  # Mid-right cluster
        (17.8, 17.8, 4.2, 3.6),  # Lower-left cluster
        (24.4, 18.2, 4.8, 3.8),  # Lower-right cluster
    ]
    # Small cutout notch at lower center so pale forked trunk peeks into boughs
    green_cutouts = [(21, 19), (21, 20), (22, 20)]
    draw_crown_from_puffs(
        img,
        green_puffs,
        outline_col=fol[0],
        ramp_shades=[fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]],
        cutouts=green_cutouts,
    )

    # 6. Left small gold crown (y=12..25, x=1..15)
    gold_puffs = [
        (7.8, 15.6, 4.6, 3.6),   # Top golden dome
        (4.6, 18.8, 3.7, 3.5),   # Left golden puff
        (8.2, 19.4, 4.4, 3.6),   # Center-front puff
        (11.4, 18.8, 3.6, 3.4),  # Right golden puff
        (6.6, 22.0, 4.0, 2.8),   # Lower-left cluster
        (10.2, 21.8, 3.5, 2.7),  # Lower-right cluster
    ]
    gold_cutouts = [(8, 23), (8, 24)]
    draw_crown_from_puffs(
        img,
        gold_puffs,
        outline_col=yel[0],
        ramp_shades=[yel[1], org[2], yel[2], yel[3], yel[4], yel[5]],
        cutouts=gold_cutouts,
    )

    return img


def draw_leaf_34(img, p0, p1, p2, max_hw, lit_bias=0.0):
    w, h = img.size
    fol = PAL["foliage"]
    grn = PAL["green"]
    mos = PAL["moss"]

    mask = [[False] * w for _ in range(h)]
    side_map = [[0.0] * w for _ in range(h)]
    t_map = [[0.0] * w for _ in range(h)]

    steps = 80
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        cx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        cy = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        pts.append((t, cx, cy))

    for y in range(h):
        for x in range(w):
            best_d = 999.0
            best_t = 0.0
            best_dy = 0.0
            for t, cx, cy in pts:
                d = math.hypot(x - cx, y - cy)
                if d < best_d:
                    best_d = d
                    best_t = t
                    best_dy = y - cy
            hw = max_hw * math.sin(math.pi * (best_t ** 0.72))
            if hw > 0.35 and best_d <= hw:
                mask[y][x] = True
                side_map[y][x] = best_dy / max(0.5, hw)
                t_map[y][x] = best_t

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if is_border_4(mask, x, y, w, h):
                px(img, x, y, fol[0])
                continue
            dy_norm = side_map[y][x]
            bt = t_map[y][x]
            if abs(dy_norm) < 0.22 and 0.15 < bt < 0.82:
                px(img, x, y, mos[4] if lit_bias >= 0 else grn[3])
            else:
                score = -0.55 * dy_norm + 0.25 * (1.0 - bt) + lit_bias
                if score > 0.32:
                    px(img, x, y, grn[4])
                elif score > 0.02:
                    px(img, x, y, grn[3])
                elif score > -0.28:
                    px(img, x, y, grn[2])
                else:
                    px(img, x, y, grn[1])


def draw_milkweed_pods():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fol = PAL["foliage"]
    mos = PAL["moss"]
    grn = PAL["green"]
    wht = PAL["white"]
    wod = PAL["wood"]
    sol = PAL["soil"]

    # 1. Ground contact shadow under plant and pods
    for y in range(24, 31):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.8
            dy = (y - 27.3) / 2.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                px(img, x, y, fol[0] if d2 < 0.65 else sol[0])

    # 2. Back opposite leaves radiating from low stem
    draw_leaf_34(img, (15.0, 22.0), (9.0, 19.2), (2.5, 21.5), 2.5, lit_bias=0.12)
    draw_leaf_34(img, (16.5, 22.0), (22.5, 19.2), (29.0, 21.5), 2.5, lit_bias=-0.10)

    # 3. Low sturdy central stem + two curved pod stalks (pedicels)
    draw.rectangle([14, 17, 17, 28], fill=fol[0])
    draw.rectangle([15, 18, 15, 27], fill=fol[4])
    draw.rectangle([16, 18, 16, 27], fill=fol[2])
    # Pedicel left & right
    draw.line([(15, 18), (12, 17)], fill=fol[0], width=3)
    draw.line([(15, 18), (12, 17)], fill=fol[4], width=1)
    draw.line([(16, 18), (19, 17)], fill=fol[0], width=3)
    draw.line([(16, 18), (19, 17)], fill=fol[3], width=1)

    # 4. Left pod: plump intact green milkweed pod tipping up-left
    # Curved spine from base (13.2, 18.8) to pointed beak tip (2.0, 5.5)
    left_mask = [[False] * w for _ in range(h)]
    left_u = [[0.0] * w for _ in range(h)]
    left_s = [[0.0] * w for _ in range(h)]

    l_p0, l_p1, l_p2 = (13.2, 18.8), (7.2, 11.2), (2.0, 5.5)
    l_samples = []
    for i in range(101):
        u = i / 100.0
        mu = 1.0 - u
        cx = mu * mu * l_p0[0] + 2 * mu * u * l_p1[0] + u * u * l_p2[0]
        cy = mu * mu * l_p0[1] + 2 * mu * u * l_p1[1] + u * u * l_p2[1]
        # Tangent along pod from base toward tip
        tx = 2 * mu * (l_p1[0] - l_p0[0]) + 2 * u * (l_p2[0] - l_p1[0])
        ty = 2 * mu * (l_p1[1] - l_p0[1]) + 2 * u * (l_p2[1] - l_p1[1])
        tl = max(1e-5, math.hypot(tx, ty))
        tx, ty = tx / tl, ty / tl
        # Upper-top normal points up-right (+0.75, -0.66); lower-belly normal points down-left
        nx_bot, ny_bot = ty, -tx  # ty < 0, -tx > 0 -> (+, -) is top! Wait:
        # tx < 0, ty < 0 -> (-ty, tx) = (+, -) which is UP-RIGHT (top plane), (ty, -tx) = (-, +) which is DOWN-LEFT (front belly)
        nx_belly, ny_belly = ty, -tx
        if ny_belly < 0:
            nx_belly, ny_belly = -nx_belly, -ny_belly
        l_samples.append((u, cx, cy, nx_belly, ny_belly))

    for y in range(h):
        for x in range(w):
            best_d = 999.0
            best_info = None
            for u, cx, cy, nbx, nby in l_samples:
                dx, dy = x - cx, y - cy
                d = math.hypot(dx, dy)
                if d < best_d:
                    best_d = d
                    proj = dx * nbx + dy * nby  # < 0 is top plane, > 0 is lower plump belly
                    best_info = (u, d, proj)
            u, d, proj = best_info
            # Plump asymmetric milkweed pod profile: fat near u=0.35, tapered beak at u->1
            profile = math.sin(math.pi * (u ** 0.58)) ** 0.82
            rad = (4.9 if proj >= 0 else 4.0) * profile + (0.55 if u > 0.88 else 0.0)
            if rad > 0.45 and d <= rad:
                left_mask[y][x] = True
                left_u[y][x] = u
                left_s[y][x] = proj / max(0.5, rad)

    # Sharp upturned milkweed tip pixel
    left_mask[5][2] = True
    left_u[5][2] = 0.98
    left_s[5][2] = -0.2

    for y in range(h):
        for x in range(w):
            if not left_mask[y][x]:
                continue
            if is_border_4(left_mask, x, y, w, h):
                px(img, x, y, fol[0])
                continue
            u = left_u[y][x]
            s = left_s[y][x]  # -1 top ridge .. +1 bottom belly
            # Top plane (-0.85 .. +0.08) brightly lit from top-left
            light = -0.62 * s + 0.25 * u
            if -0.48 < s < -0.26 and 0.18 < u < 0.82 and (x + y) % 2 == 0:
                # Subtle closed dorsal suture ridge
                col = mos[4]
            elif light > 0.34:
                col = fol[6]
            elif light > 0.12:
                col = fol[5]
            elif light > -0.14:
                col = fol[4]
            elif light > -0.38:
                col = fol[3]
            else:
                col = fol[2] if s < 0.78 else fol[1]
            px(img, x, y, col)

    # Warty milkweed pod bumps on left pod (highlight + shadow pair)
    left_warts = [(7, 10), (9, 12), (6, 13), (11, 14), (9, 16)]
    for wx, wy in left_warts:
        if left_mask[wy][wx] and not is_border_4(left_mask, wx, wy, w, h):
            px(img, wx, wy, mos[5] if left_s[wy][wx] < 0.15 else fol[5])
            if left_mask[wy + 1][wx + 1] and not is_border_4(left_mask, wx + 1, wy + 1, w, h):
                px(img, wx + 1, wy + 1, fol[2])

    # 5. Right pod: plump green pod tipping up-right, split lengthwise around a thick wedge of white silk
    right_mask = [[False] * w for _ in range(h)]
    right_u = [[0.0] * w for _ in range(h)]
    right_s = [[0.0] * w for _ in range(h)]

    r_p0, r_p1, r_p2 = (17.8, 18.8), (24.0, 11.2), (29.5, 5.5)
    r_samples = []
    for i in range(101):
        u = i / 100.0
        mu = 1.0 - u
        cx = mu * mu * r_p0[0] + 2 * mu * u * r_p1[0] + u * u * r_p2[0]
        cy = mu * mu * r_p0[1] + 2 * mu * u * r_p1[1] + u * u * r_p2[1]
        tx = 2 * mu * (r_p1[0] - r_p0[0]) + 2 * u * (r_p2[0] - r_p1[0])
        ty = 2 * mu * (r_p1[1] - r_p0[1]) + 2 * u * (r_p2[1] - r_p1[1])
        tl = max(1e-5, math.hypot(tx, ty))
        tx, ty = tx / tl, ty / tl
        # Belly normal points down-right (+, +); top plane normal points up-left (-, -)
        nx_belly, ny_belly = -ty, tx
        if ny_belly < 0:
            nx_belly, ny_belly = -nx_belly, -ny_belly
        r_samples.append((u, cx, cy, nx_belly, ny_belly))

    for y in range(h):
        for x in range(w):
            best_d = 999.0
            best_info = None
            for u, cx, cy, nbx, nby in r_samples:
                dx, dy = x - cx, y - cy
                d = math.hypot(dx, dy)
                if d < best_d:
                    best_d = d
                    proj = dx * nbx + dy * nby  # < 0 is upper-left valve, > 0 is lower-right front valve
                    best_info = (u, d, proj)
            u, d, proj = best_info
            # Split pod spreads wider in the middle around the thick silk wedge
            profile = math.sin(math.pi * (u ** 0.58)) ** 0.80
            rad = (5.4 if proj >= 0 else 4.8) * profile + (0.55 if u > 0.88 else 0.0)
            if rad > 0.45 and d <= rad:
                right_mask[y][x] = True
                right_u[y][x] = u
                right_s[y][x] = proj / max(0.5, rad)

    right_mask[5][29] = True
    right_u[5][29] = 0.98
    right_s[5][29] = -0.2

    silk_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not right_mask[y][x]:
                continue
            u = right_u[y][x]
            s = right_s[y][x]
            # Wide lengthwise split opening from u=0.13..0.89 holding thick white silk wedge
            if 0.13 <= u <= 0.89:
                split_arch = math.sin(math.pi * ((u - 0.13) / 0.76)) ** 0.55
                s_top = -0.50 * split_arch
                s_bot = 0.36 * split_arch
                if s_top <= s <= s_bot and not is_border_4(right_mask, x, y, w, h):
                    silk_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not right_mask[y][x]:
                continue
            u = right_u[y][x]
            s = right_s[y][x]

            if silk_mask[y][x]:
                # Thick 3D wedge of white silk inside the lengthwise split
                # Top-left plane of silk wedge is bright snowy white; lower-right edge curves into pod wall
                fiber_ridge = ((x - y) % 3 == 0)
                if s < -0.14:
                    col = wht[6] if not fiber_ridge else wht[5]
                elif s < 0.08:
                    col = wht[6] if (u > 0.42 and not fiber_ridge) else wht[5]
                elif s < 0.22:
                    col = wht[4] if not fiber_ridge else wht[3]
                else:
                    col = wht[2]
                # Dark silk crevice right where lower edge tucks behind front green valve wall
                if y + 1 < h and right_mask[y + 1][x] and not silk_mask[y + 1][x]:
                    col = wht[1] if s < 0.26 else wht[0]
                px(img, x, y, col)
                continue

            if is_border_4(right_mask, x, y, w, h):
                px(img, x, y, fol[0])
                continue

            # Green pod shell valves framing the white silk wedge
            # Inner split rim lip highlight on lower valve, dark inner lip on upper valve
            adj_silk_above = y > 0 and silk_mask[y - 1][x]
            adj_silk_below = y + 1 < h and silk_mask[y + 1][x]
            if adj_silk_below:
                px(img, x, y, mos[1])
            elif adj_silk_above:
                px(img, x, y, fol[5])
            else:
                if s < 0.0:
                    px(img, x, y, fol[6] if s > -0.78 else fol[5])
                elif s < 0.56:
                    px(img, x, y, fol[4])
                elif s < 0.78:
                    px(img, x, y, fol[3])
                else:
                    px(img, x, y, fol[2] if u > 0.35 else fol[1])

    # Tiny dark-brown milkweed seed pips nestled near base of white silk wedge
    if silk_mask[15][20]:
        px(img, 20, 15, wod[1])
        px(img, 21, 14, wod[3])
    if silk_mask[13][22]:
        px(img, 22, 13, wod[2])

    # Warty bumps on front wall of right pod
    for wx, wy in [(22, 17), (25, 15), (27, 12)]:
        if right_mask[wy][wx] and not silk_mask[wy][wx] and not is_border_4(right_mask, wx, wy, w, h):
            px(img, wx, wy, fol[5])
            if right_mask[wy + 1][wx] and not is_border_4(right_mask, wx, wy + 1, w, h):
                px(img, wx, wy + 1, fol[1])

    # 6. Front low leaves overlapping stem base in 3/4 foreground
    draw_leaf_34(img, (15.2, 22.8), (10.5, 25.0), (5.5, 27.2), 2.7, lit_bias=0.22)
    draw_leaf_34(img, (16.2, 22.8), (21.0, 25.0), (26.0, 27.2), 2.7, lit_bias=0.04)

    return img


def draw_child_puffball():
    w, h = 16, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    c = PAL["cream"]
    y = PAL["yellow"]
    f = PAL["floorwood"]
    s = PAL["soil"]

    # Low earth nest & warm ochre shadow beneath the puffball's softly flattened base (y=10..14)
    # Row 14: outer front earth rim
    px(img, 4, 14, s[0])
    px(img, 5, 14, s[1])
    hspan(draw, 6, 8, 14, s[2])
    hspan(draw, 9, 10, 14, s[1])
    px(img, 11, 14, s[0])

    # Row 13: low earth cradling warm ochre glow
    px(img, 2, 13, s[0])
    px(img, 3, 13, s[2])
    px(img, 4, 13, s[3])
    hspan(draw, 5, 6, 13, f[3])
    hspan(draw, 7, 9, 13, y[1])
    hspan(draw, 10, 11, 13, s[2])
    px(img, 12, 13, s[1])
    px(img, 13, 13, s[0])

    # Row 12: warm ochre shadow cast beneath the round belly
    px(img, 1, 12, s[0])
    px(img, 2, 12, s[3])
    px(img, 3, 12, f[3])
    hspan(draw, 4, 6, 12, y[1])
    hspan(draw, 7, 10, 12, f[2])
    hspan(draw, 11, 12, 12, y[1])
    px(img, 13, 12, s[1])
    px(img, 14, 12, s[0])

    # Row 11: deep warm ochre contact shadow right under the softly flattened base
    px(img, 1, 11, s[0])
    px(img, 2, 11, s[2])
    px(img, 3, 11, y[1])
    hspan(draw, 4, 6, 11, y[0])
    hspan(draw, 7, 10, 11, f[1])
    px(img, 11, 11, y[1])
    px(img, 12, 11, f[2])
    px(img, 13, 11, s[2])
    px(img, 14, 11, s[0])

    # Puffball body (y=2..10): 3/4 top-down cream dome with softly flattened base
    # Row 10: softly flattened bottom belly edge catching warm ochre bounce light
    px(img, 2, 10, s[1])
    px(img, 3, 10, c[0])
    px(img, 4, 10, c[2])
    hspan(draw, 5, 7, 10, y[2])
    hspan(draw, 8, 10, 10, c[1])
    px(img, 11, 10, y[1])
    px(img, 12, 10, c[0])
    px(img, 13, 10, s[1])

    # Row 9: lower round belly curving inward
    px(img, 2, 9, c[0])
    hspan(draw, 3, 6, 9, c[3])
    hspan(draw, 7, 9, 9, c[2])
    hspan(draw, 10, 11, 9, y[2])
    px(img, 12, 9, c[1])
    px(img, 13, 9, c[0])

    # Row 8: lower-mid front belly
    px(img, 1, 8, c[0])
    px(img, 2, 8, c[3])
    hspan(draw, 3, 6, 8, c[4])
    hspan(draw, 7, 9, 8, c[3])
    hspan(draw, 10, 12, 8, c[2])
    px(img, 13, 8, c[1])
    px(img, 14, 8, c[0])

    # Row 7: widest round belly front face
    px(img, 1, 7, c[0])
    px(img, 2, 7, c[4])
    hspan(draw, 3, 4, 7, c[5])
    hspan(draw, 5, 8, 7, c[4])
    hspan(draw, 9, 10, 7, c[3])
    hspan(draw, 11, 13, 7, c[2])
    px(img, 14, 7, c[0])

    # Row 6: upper belly / top-plane transition with organic puffball dimple
    px(img, 1, 6, c[0])
    px(img, 2, 6, c[4])
    hspan(draw, 3, 4, 6, c[5])
    px(img, 5, 6, c[4])
    hspan(draw, 6, 8, 6, c[5])
    hspan(draw, 9, 10, 6, c[4])
    hspan(draw, 11, 12, 6, c[3])
    px(img, 13, 6, c[2])
    px(img, 14, 6, c[0])

    # Row 5: broad 3/4 top plane lit from top-left
    px(img, 2, 5, c[0])
    px(img, 3, 5, c[5])
    hspan(draw, 4, 5, 5, c[6])
    hspan(draw, 6, 8, 5, c[5])
    px(img, 9, 5, c[4])
    px(img, 10, 5, c[5])
    px(img, 11, 5, c[4])
    px(img, 12, 5, c[3])
    px(img, 13, 5, c[0])

    # Row 4: sunlit top cap with tiny pore speckle
    px(img, 2, 4, c[0])
    px(img, 3, 4, c[5])
    hspan(draw, 4, 7, 4, c[6])
    px(img, 8, 4, c[4])
    hspan(draw, 9, 10, 4, c[5])
    px(img, 11, 4, c[4])
    px(img, 12, 4, c[3])
    px(img, 13, 4, c[0])

    # Row 3: upper crown highlight
    hspan(draw, 3, 4, 3, c[0])
    hspan(draw, 5, 7, 3, c[6])
    hspan(draw, 8, 10, 3, c[5])
    hspan(draw, 11, 12, 3, c[0])

    # Row 2: top cream outline
    hspan(draw, 5, 10, 2, c[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wilds-bent-aspen-pair", (32, 48), draw_bent_aspen_pair()),
        ("fa-wilds-milkweed-pods", (32, 32), draw_milkweed_pods()),
        ("fa-wilds-child-puffball", (16, 16), draw_child_puffball()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()