import sys
import os
import math
import random
import pathlib
from PIL import Image, ImageDraw

PALETTE_RAW = {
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
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGBS = {c[:3] for cols in PAL.values() for c in cols}

def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col

def fill_ellipse(px, w, h, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if rx > 0 and ry > 0:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    put(px, w, h, x, y, col)

def apply_material_outline(img, mask_set, outline_col):
    w, h = img.size
    px = img.load()
    for (x, y) in list(mask_set):
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask_set:
                is_edge = True
                break
        if is_edge:
            px[x, y] = outline_col

def validate_image(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: color {(r,g,b)} not in palette at ({x},{y})")

def draw_stone_balanced_on_root():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    fw = PAL["floorwood"]  # ochre root ramp
    soil = PAL["soil"]
    kw = PAL["kawara"]     # blue-gray river stone ramp
    tile = PAL["tile"]
    moss = PAL["moss"]

    # 1. Ground contact shadow (opaque dark soil/ink tones)
    fill_ellipse(px, w, h, 16, 26, 13, 4.2, soil[0])
    fill_ellipse(px, w, h, 12, 28, 7, 2.5, soil[0])
    fill_ellipse(px, w, h, 21, 28, 7, 2.5, soil[0])
    fill_ellipse(px, w, h, 16, 20, 11, 4.5, soil[1])

    # Helper to draw thick cylindrical root tubes with 3/4 top-left lighting
    def draw_tube(points, radii, mask):
        for i in range(len(points) - 1):
            x0, y0 = points[i]
            x1, y1 = points[i + 1]
            r0, r1 = radii[i], radii[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 3
            for s in range(steps + 1):
                t = s / steps
                cx = x0 + (x1 - x0) * t
                cy = y0 + (y1 - y0) * t
                rad = r0 + (r1 - r0) * t
                ir = int(math.ceil(rad)) + 1
                for dy in range(-ir, ir + 1):
                    for dx in range(-ir, ir + 1):
                        dist = math.hypot(dx, dy)
                        if dist <= rad:
                            xx, yy = int(round(cx + dx)), int(round(cy + dy))
                            if 0 <= xx < w and 0 <= yy < h:
                                mask.add((xx, yy))
                                # Normal lighting from top-left (-0.5, -0.8)
                                light = (-dx * 0.45 - dy * 0.85) / max(rad, 1.0)
                                if light > 0.45:
                                    col = fw[5]
                                elif light > 0.12:
                                    col = fw[4]
                                elif light > -0.25:
                                    col = fw[3]
                                elif light > -0.60:
                                    col = fw[2]
                                else:
                                    col = fw[1]
                                px[xx, yy] = col

    back_root_mask = set()
    # Main root emerging from top-left earth into the fork knot
    stem_pts = [(3, 9), (6, 11), (10, 14), (14, 16)]
    stem_rad = [2.4, 3.3, 4.2, 4.6]
    draw_tube(stem_pts, stem_rad, back_root_mask)

    # Small side anchor rootlet at back-left
    rootlet_pts = [(7, 12), (4, 15), (2, 17)]
    rootlet_rad = [2.2, 1.7, 1.2]
    draw_tube(rootlet_pts, rootlet_rad, back_root_mask)

    apply_material_outline(img, back_root_mask, fw[0])

    # 2. Smooth blue-gray river stone sitting tightly in the fork
    stone_mask = set()
    scx, scy = 16.5, 14.8
    srx, sry = 9.6, 8.0
    for y in range(4, 25):
        for x in range(5, 28):
            # Organic asymmetrical river cobble shape
            nx = (x - scx) / srx
            ny = (y - scy) / sry
            # Slightly flatter top plane, fuller bottom belly, tapered left-top
            if ny < 0:
                ny *= 1.08
            else:
                ny *= 0.94
            nx += 0.08 * ny
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                stone_mask.add((x, y))
                # 3/4 top-down lighting: top plane clearly visible (y: 7..13), front face (y: 14..22)
                # Light vector from top-left
                lx = (x - 13.5) / srx
                ly = (y - 11.2) / sry
                ld = math.hypot(lx * 0.85, ly * 1.1)

                if y <= 13 and ld < 0.36:
                    col = kw[6]  # bright smooth top plane
                elif ld < 0.62:
                    col = kw[5]  # upper mid blue-gray
                elif ld < 0.88:
                    col = kw[4]  # main river stone body
                elif ld < 1.15:
                    col = kw[3]  # lower front face
                elif ld < 1.38:
                    col = kw[2]  # shaded underside
                else:
                    col = kw[1]  # deep shadow rim
                px[x, y] = col

    # Add subtle water-worn mineral veins and top specular sheen on river stone
    for x, y in [(12, 9), (13, 9), (14, 9), (13, 10), (15, 10)]:
        if (x, y) in stone_mask:
            px[x, y] = kw[7]
    # Cool blue-slate wet river banding
    for x, y in [(11, 13), (12, 13), (13, 14), (14, 14), (15, 14), (16, 15), (17, 15), (18, 14)]:
        if (x, y) in stone_mask:
            px[x, y] = tile[4]
    for x, y in [(14, 17), (15, 17), (16, 18), (17, 18), (18, 18), (19, 17), (20, 17)]:
        if (x, y) in stone_mask:
            px[x, y] = tile[2]

    apply_material_outline(img, stone_mask, kw[0])

    # 3. Two thick ochre wooden prongs curling around the stone's near side
    front_root_mask = set()

    # Left/lower-front thick prong: sweeps down-left from fork, then curls right around near front base
    left_prong_pts = [(10, 15), (7, 18), (6, 22), (8, 25), (12, 27), (15, 27)]
    left_prong_rad = [3.3, 3.6, 3.7, 3.4, 2.8, 2.0]
    draw_tube(left_prong_pts, left_prong_rad, front_root_mask)

    # Right/upper-front thick prong: branches right/back of stone, wraps around right flank & curls inward near front
    right_prong_pts = [(16, 12), (22, 13), (26, 16), (27, 20), (24, 24), (20, 26), (18, 27)]
    right_prong_rad = [2.8, 3.2, 3.6, 3.6, 3.3, 2.6, 1.9]
    draw_tube(right_prong_pts, right_prong_rad, front_root_mask)

    # Re-blend connection to back stem so outline doesn't bisect wood unnecessarily
    all_front_wood = front_root_mask.copy()
    apply_material_outline(img, all_front_wood, fw[0])

    # Erase internal seam where front prongs join back stem at (9..12, 14..16)
    for x, y in [(9, 14), (10, 14), (10, 15), (9, 15), (11, 14)]:
        if (x, y) in back_root_mask and (x, y) in all_front_wood:
            px[x, y] = fw[4] if y <= 14 else fw[3]

    # Wood grain ridges, ochre highlights, and root bark creases on prongs
    wood_highlights = [
        # Back stem top ridge
        (4, 8), (5, 9), (6, 10), (7, 10), (8, 11), (9, 12),
        # Left curling prong top plane
        (6, 17), (6, 18), (5, 20), (6, 21), (7, 23), (8, 24), (10, 25), (11, 25), (13, 26),
        # Right curling prong top plane
        (23, 13), (24, 14), (25, 15), (26, 17), (26, 18), (25, 21), (23, 23), (21, 25),
    ]
    for x, y in wood_highlights:
        if px[x, y] != fw[0] and px[x, y][3] == 255:
            px[x, y] = fw[5]

    # Bark grain dark striations following the root curl
    wood_creases = [
        (7, 20), (7, 21), (9, 25), (10, 26), (12, 27),
        (26, 19), (25, 20), (24, 23), (22, 25),
        (6, 12), (8, 13),
    ]
    for x, y in wood_creases:
        if px[x, y] != fw[0] and px[x, y][3] == 255:
            px[x, y] = fw[1]

    # Tight occlusion shadow where stone presses deep into the wooden fork
    occlusion_pts = [
        (8, 18), (8, 19), (9, 20), (10, 21), (11, 22), (12, 23), (14, 23),
        (24, 17), (24, 18), (23, 20), (22, 21), (20, 22), (18, 23)
    ]
    for x, y in occlusion_pts:
        if (x, y) in stone_mask:
            px[x, y] = kw[0]

    # Small touch of damp forest moss tucked in root-to-ground crevices
    for x, y, c in [(5, 24, moss[2]), (6, 25, moss[1]), (26, 23, moss[2]), (25, 24, moss[1])]:
        put(px, w, h, x, y, c)

    return img


def draw_yellow_birch_snag():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cr = PAL["cream"]      # buff yellow-birch outer bark
    cd = PAL["cedar"]      # warm inner heartwood / exposed wood
    wd = PAL["wood"]       # dark inner bark & deep shadow
    dw = PAL["darkwood"]   # deep woodpecker cavity interior
    yw = PAL["yellow"]     # golden buff birch papery sheen
    ms = PAL["moss"]       # damp base moss accents

    # 1. Ground contact shadow under flared snag roots
    fill_ellipse(px, w, h, 16, 42, 13.5, 4.2, wd[0])
    fill_ellipse(px, w, h, 17, 43, 12.0, 3.2, dw[1])

    # Trunk geometry helper: left & right X boundaries per Y row (y from 4 to 44)
    trunk_mask = set()
    inner_wood_mask = set()

    def trunk_bounds(y):
        if y < 4 or y > 44:
            return None
        # Slight organic lean and flared root buttress at bottom (y > 33)
        left = 8.0 + 0.5 * math.sin(y * 0.18)
        right = 23.0 + 0.4 * math.cos(y * 0.15)
        if y > 32:
            flare = (y - 32) / 12.0
            left -= 4.8 * (flare ** 1.35)
            right += 4.5 * (flare ** 1.35)
        return int(round(left)), int(round(right))

    # Top single sloping break plane in 3/4 view:
    # Slopes downward from high back-left peak (x~9, y~4) to lower front-right break (x~23, y~18)
    # Visible 3/4 oblique elliptical cross-section spans ~14px tall (~33% of snag height)
    for y in range(4, 45):
        b = trunk_bounds(y)
        if not b:
            continue
        lx, rx = b
        for x in range(lx, rx + 1):
            # Back rim of the sloping break: arches from (8, 8) up to (11, 4) then slopes down to (23, 14)
            t = (x - lx) / max(1, (rx - lx))
            back_rim_y = 5.0 + 9.0 * (t ** 1.15) - 2.2 * math.sin(t * math.pi)
            # Splintered jagged silhouette along the sloping break
            jag = ((x * 7) % 3 - 1) * 0.7 if 0.1 < t < 0.9 else 0.0
            top_limit = back_rim_y + jag

            # Bottom root silhouette with organic root toes in front
            bot_limit = 42.5 + 1.6 * math.sin((x - 6) * 0.48)
            if x < 7 or x > 25:
                bot_limit -= 1.5

            if top_limit <= y <= bot_limit:
                trunk_mask.add((x, y))

    # Separate the 3/4 sloping broken wood top plane from the buff birch bark front cylinder
    for (x, y) in trunk_mask:
        lx, rx = trunk_bounds(y)
        t = (x - lx) / max(1, (rx - lx))
        # Front lip of the sloping break dips down in 3/4 perspective
        front_lip_y = 9.5 + 9.5 * (t ** 1.05) + 2.8 * math.sin(t * math.pi)
        jag_front = ((x * 11 + 3) % 3 - 1) * 0.8
        if y <= front_lip_y + jag_front:
            inner_wood_mask.add((x, y))

    # Paint exposed sloping break plane (heartwood & sapwood rings in 3/4 perspective)
    for (x, y) in inner_wood_mask:
        lx, rx = trunk_bounds(y)
        t = (x - lx) / max(1, (rx - lx))
        # Center of sloping oval cross-section
        cx, cy = 15.5, 12.2
        ring_d = math.hypot((x - cx) * 0.9, (y - cy - (x - 15) * 0.55) * 1.35)
        if ring_d < 1.8:
            col = cd[2]  # darker pith center
        elif int(ring_d * 1.4) % 2 == 0:
            col = cd[5] if t < 0.65 else cd[4]
        else:
            col = cd[4] if t < 0.55 else cd[3]
        # Top-left bright splinter rim
        if y <= 7 + int(t * 7):
            col = cd[6]
        px[x, y] = col

    # Paint buff yellow-birch bark cylinder (front & sides shaded left-lit to right-dark)
    bark_mask = trunk_mask - inner_wood_mask
    for (x, y) in bark_mask:
        lx, rx = trunk_bounds(y)
        t = (x - lx) / max(1, (rx - lx))
        # Cylindrical shading with top-left light source
        if t < 0.16:
            col = cr[4]
        elif t < 0.42:
            col = cr[5]  # bright buff highlight zone
        elif t < 0.66:
            col = cr[4]  # mid buff birch
        elif t < 0.84:
            col = cr[3]  # warm shaded buff
        else:
            col = cr[2]  # right shadow edge

        # Golden-yellow papery birch tint patches
        if ((y // 3 + x // 5) % 4 == 0) and 0.18 < t < 0.55:
            col = yw[4] if t < 0.36 else yw[3]

        # Root base dirt/damp darkening near ground
        if y > 39:
            if col in (cr[5], yw[4]):
                col = cr[3]
            elif col in (cr[4], yw[3]):
                col = cr[2]
            else:
                col = cr[1]

        px[x, y] = col

    # Horizontal birch lenticels (characteristic dark/tan dashes across buff bark)
    random.seed(42)
    for ly in range(13, 39, 2):
        lx, rx = trunk_bounds(ly)
        num_marks = 2 if ly % 4 == 0 else 1
        for _ in range(num_marks):
            mx = random.randint(lx + 2, rx - 4)
            mlen = random.randint(2, 4)
            for dx in range(mlen):
                pt = (mx + dx, ly)
                if pt in bark_mask:
                    t = (mx + dx - lx) / max(1, rx - lx)
                    px[pt[0], pt[1]] = cr[2] if t < 0.5 else cr[1]

    # Small curling papery birch bark wisps along left & right edges
    peel_wisps = [
        (7, 17, cr[6]), (6, 18, cr[5]),
        (7, 27, cr[6]), (6, 27, cr[4]),
        (24, 22, cr[3]), (25, 23, cr[2]),
    ]
    for x, y, c in peel_wisps:
        trunk_mask.add((x, y))
        px[x, y] = c

    # Apply dark wood/cream material outline around the snag before carving foreground details
    apply_material_outline(img, trunk_mask, wd[0])

    # Crisp rim separation between sloping break wood top plane and front buff bark
    for (x, y) in inner_wood_mask:
        if (x, y + 1) in bark_mask:
            px[x, y + 1] = cr[6] if x < 16 else cr[4]
            px[x, y] = cd[2]

    # 2. Wedge of bark lifting at the base (y: 31..42, x: 9..18)
    # Dark exposed inner cambium cavity behind the lifted triangular bark flap
    for y in range(32, 43):
        span = (y - 31) // 2 + 1
        cx_w = 13
        for x in range(cx_w - 1, cx_w + span + 2):
            if (x, y) in bark_mask and y < 42:
                # Inner dark reddish-brown exposed wood under lifted wedge
                if x <= cx_w + 1 or y <= 34:
                    px[x, y] = dw[1]  # deep shadow under flap
                elif x <= cx_w + 3:
                    px[x, y] = wd[2]
                else:
                    px[x, y] = cd[2]

    # Lifted curling triangular wedge flap peeling outward toward bottom-left
    flap_pixels = [
        (12, 31, cr[5]),
        (11, 32, cr[5]), (12, 32, cr[4]),
        (10, 33, cr[6]), (11, 33, cr[5]), (12, 33, cr[3]),
        (9, 34, cr[6]),  (10, 34, cr[5]), (11, 34, cr[4]),
        (8, 35, cr[6]),  (9, 35, cr[5]),  (10, 35, yw[4]), (11, 35, cd[3]),
        (7, 36, cr[6]),  (8, 36, cr[5]),  (9, 36, yw[4]),  (10, 36, cd[3]),
        (6, 37, cr[5]),  (7, 37, cr[6]),  (8, 37, cr[4]),  (9, 37, cd[2]),
        (6, 38, cr[4]),  (7, 38, cr[5]),  (8, 38, cd[3]),
        (5, 39, wd[0]),  (6, 39, cr[5]),  (7, 39, cd[2]),
        (6, 40, wd[0]),  (7, 40, wd[0]),
    ]
    for x, y, c in flap_pixels:
        put(px, w, h, x, y, c)
    # Outline outer left edge of lifted bark wedge
    for x, y in [(11, 31), (10, 32), (9, 33), (8, 34), (7, 35), (6, 36), (5, 37), (5, 38)]:
        put(px, w, h, x, y, wd[0])

    # 3. Three large dark woodpecker holes descending its near face
    # Rectangular-oval pileated woodpecker excavations showing bevelled inner wood rim + deep dark cavity
    holes = [
        (15, 18, 2.3, 2.7),  # Upper hole
        (17, 25, 2.4, 2.8),  # Middle hole (slightly offset right)
        (15, 32, 2.3, 2.6),  # Lower hole (above/beside lifted wedge)
    ]
    for hcx, hcy, hrx, hry in holes:
        for y in range(int(hcy - hry - 2), int(hcy + hry + 3)):
            for x in range(int(hcx - hrx - 2), int(hcx + hrx + 3)):
                dx = (x - hcx) / hrx
                dy = (y - hcy) / hry
                d = dx * dx + dy * dy
                if d <= 0.72:
                    # Deep dark hollow interior (darkest top-left overhang, faint depth bottom-right)
                    px[x, y] = dw[0] if (dy < 0.2 or dx < 0.2) else dw[1]
                elif d <= 1.28:
                    # Chiseled inner wood bevel rim: top/left rim in shadow, bottom/right rim catches top-left light
                    if dy < -0.35 or dx < -0.45:
                        px[x, y] = wd[1]
                    elif dy > 0.35 or dx > 0.35:
                        px[x, y] = cd[5]
                    else:
                        px[x, y] = cd[3]

    # Small moss patch on damp root flare right & left
    moss_pts = [
        (5, 41, ms[2]), (6, 41, ms[3]), (6, 42, ms[1]), (7, 42, ms[2]),
        (24, 41, ms[2]), (25, 41, ms[1]), (23, 42, ms[1]),
    ]
    for x, y, c in moss_pts:
        put(px, w, h, x, y, c)

    return img


def draw_low_wild_strawberry():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    fol = PAL["foliage"]
    grn = PAL["green"]
    red = PAL["red"]
    yw = PAL["yellow"]
    soil = PAL["soil"]

    # 1. Ground contact shadow beneath leaves and resting berry
    fill_ellipse(px, w, h, 16, 13, 13.0, 2.2, soil[0])
    fill_ellipse(px, w, h, 16, 14, 9.0, 1.5, fol[0])

    # 2. Low crown of three wide saw-edged leaves spreading left, back-top, and right
    leaf_mask = set()

    def draw_serrated_leaf(cx, cy, angle_deg, length, width, shade_bias=0):
        ang = math.radians(angle_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        for y in range(0, h):
            for x in range(0, w):
                # Transform into leaf-local coordinates (u along midrib, v across blade)
                dx, dy = x - cx, (y - cy) * 1.45  # 3/4 foreshortening
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca
                if -1.5 <= u <= length:
                    t = max(0.0, u / length)
                    # Broad obovate leaflet shape with saw-toothed margin
                    base_half_w = width * math.sin(math.pi * (t ** 0.72))
                    # Saw-edged teeth along outer 75% of leaf
                    tooth = 0.95 * abs(((t * 5.0) % 1.0) - 0.5) * 2.0 if 0.15 < t < 0.95 else 0.0
                    max_w = base_half_w + tooth * 0.85
                    if abs(v) <= max_w and max_w > 0.4:
                        leaf_mask.add((x, y))
                        # 3/4 top-plane leaf shading + central midrib vein
                        if abs(v) < 0.65 and 0.1 < t < 0.85:
                            idx = min(6, 5 + shade_bias)  # bright midrib
                        elif v < -0.25:
                            idx = max(1, min(6, 5 + shade_bias))  # top-left lit half of blade
                        elif v < 0.35:
                            idx = max(1, min(6, 4 + shade_bias))
                        else:
                            idx = max(1, min(6, 3 + shade_bias))  # lower/right shaded half
                        # Diagonal lateral vein texture
                        if int(abs(u - abs(v) * 0.8)) % 3 == 0 and abs(v) > 0.8:
                            idx = max(1, idx - 1)
                        px[x, y] = fol[idx]

    # Back-center / upper-left crown leaf
    draw_serrated_leaf(15, 5, -105, 7.5, 5.2, shade_bias=0)
    # Left spreading saw-edged leaf (catches strong top-left light)
    draw_serrated_leaf(13, 7, 172, 11.5, 4.8, shade_bias=1)
    # Right spreading saw-edged leaf (slightly more shaded on right)
    draw_serrated_leaf(19, 7, 10, 11.5, 4.8, shade_bias=0)

    # Extra crisp saw-tooth tips on left and right leaves so serrations read unmistakably at 1x
    saw_tips = [
        # Left leaf saw teeth
        (3, 6, fol[5]), (5, 4, fol[5]), (8, 3, fol[6]), (11, 3, fol[6]),
        (4, 9, fol[4]), (6, 10, fol[3]), (9, 11, fol[3]),
        # Right leaf saw teeth
        (21, 3, fol[5]), (24, 4, fol[5]), (27, 5, fol[4]), (29, 7, fol[4]),
        (28, 9, fol[3]), (25, 11, fol[2]), (22, 11, fol[2]),
        # Top crown saw teeth
        (13, 1, fol[6]), (16, 1, fol[5]), (19, 2, fol[5]),
    ]
    for x, y, c in saw_tips:
        if 0 <= x < w and 0 <= y < h:
            leaf_mask.add((x, y))
            px[x, y] = c

    apply_material_outline(img, leaf_mask, fol[0])

    # Short curving stem arching from crown center to berry cap
    for x, y, c in [(15, 3, fol[4]), (16, 3, fol[5]), (16, 4, fol[4])]:
        put(px, w, h, x, y, c)

    # 3. Oversized heart-shaped red strawberry resting on ground, tilted toward viewer
    # Top/cap sits around y=5..7, plump heart shoulders at x=10..22, tapering to rounded tip at (17, 14)
    berry_mask = set()
    for y in range(5, 16):
        for x in range(9, 24):
            # Heart-conical coordinates tilted slightly down-right toward viewer
            ty = (y - 5.0) / 9.5  # 0 at top shoulders, 1 at bottom apex
            if 0.0 <= ty <= 1.02:
                # Width is widest near upper shoulders (ty ~ 0.25), tapering to plump heart tip at bottom
                cx_b = 16.0 + 0.6 * ty
                if ty < 0.30:
                    half_w = 5.2 + 2.2 * math.sin((ty / 0.30) * (math.pi / 2))
                else:
                    rem = max(0.0, 1.0 - (ty - 0.30) / 0.72)
                    half_w = 7.4 * (rem ** 0.68)

                dx = x - cx_b
                # Slight top cleft indentation under cap
                cleft = 1.1 * max(0.0, 1.0 - abs(dx) / 2.5) if ty < 0.18 else 0.0
                if abs(dx) <= half_w and (y >= 5 + cleft):
                    berry_mask.add((x, y))
                    # 3/4 top-left spherical/heart volume shading
                    nx = (dx - (-2.2)) / 7.2
                    ny = (y - 7.5) / 6.5
                    dist = math.hypot(nx * 0.85, ny)
                    if dist < 0.28:
                        col = red[5]  # glossy top-left highlight
                    elif dist < 0.56:
                        col = red[4]  # bright ripe scarlet
                    elif dist < 0.86:
                        col = red[3]  # rich red body
                    elif dist < 1.15:
                        col = red[2]  # shaded lower-right curve
                    else:
                        col = red[1]  # deep underside shadow
                    px[x, y] = col

    apply_material_outline(img, berry_mask, red[0])

    # Gloss highlight & recessed yellow-cream achenes (strawberry seeds) with tiny red dimple shadows
    put(px, w, h, 13, 8, red[5])
    put(px, w, h, 14, 8, red[5])
    seeds = [
        (12, 9), (15, 9), (18, 9), (20, 10),
        (13, 11), (16, 11), (19, 12),
        (15, 13), (17, 13),
    ]
    for sx, sy in seeds:
        if (sx, sy) in berry_mask and px[sx, sy] != red[0]:
            px[sx, sy] = yw[5] if sx < 16 else yw[3]
            # Tiny top-left dimple shadow above seed if inside berry interior
            if (sx, sy - 1) in berry_mask and px[sx, sy - 1] not in (red[0], red[5]):
                px[sx, sy - 1] = red[2]

    # 4. Green calyx (cap) folded forward toward the viewer over the berry's upper shoulders
    cap_mask = set()
    # Center calyx button + 4 pointed sepals draping down onto the near face of the strawberry
    sepals = [
        # (start_x, start_y, end_x, end_y, base_w)
        (15.5, 5.2, 11.0, 7.8, 1.5),  # Far-left sepal folding over left shoulder
        (15.8, 5.4, 14.0, 9.2, 1.6),  # Front-left sepal folded toward viewer
        (16.2, 5.4, 17.8, 9.2, 1.6),  # Front-right sepal folded toward viewer
        (16.5, 5.2, 20.8, 7.8, 1.5),  # Far-right sepal folding over right shoulder
    ]
    for x0, y0, x1, y1, bw in sepals:
        steps = 16
        for s in range(steps + 1):
            t = s / steps
            cx_s = x0 + (x1 - x0) * t
            cy_s = y0 + (y1 - y0) * t
            rad = bw * (1.0 - 0.72 * (t ** 1.2))
            for yy in range(int(cy_s - 2), int(cy_s + 3)):
                for xx in range(int(cx_s - 2), int(cx_s + 3)):
                    if math.hypot(xx - cx_s, yy - cy_s) <= rad:
                        if 0 <= xx < w and 0 <= yy < h:
                            cap_mask.add((xx, yy))
                            # Lighter bright green than background leaves so cap pops clearly
                            if yy <= 6 and xx <= 16:
                                px[xx, yy] = fol[6]
                            elif xx <= 17:
                                px[xx, yy] = grn[4]
                            else:
                                px[xx, yy] = grn[3]

    # Outline only the outer boundary of the cap selectively so thin sepal tips stay sharp and readable
    for (x, y) in list(cap_mask):
        # Dark outline along upper edge against background leaves, and cast shadow under sepal tips on berry
        if (x, y - 1) not in cap_mask and y <= 5:
            px[x, y] = grn[0]
        elif (x, y + 1) not in cap_mask and (x, y + 1) in berry_mask:
            # Cast dark red occlusion shadow directly under folded green sepals onto red berry
            if px[x, y + 1] != red[0]:
                px[x, y + 1] = red[1]
        if ((x - 1, y) not in cap_mask and x <= 11) or ((x + 1, y) not in cap_mask and x >= 20):
            px[x, y] = grn[1]

    # Bright stem stub centered on folded cap crown
    put(px, w, h, 15, 5, fol[6])
    put(px, w, h, 16, 5, grn[4])
    put(px, w, h, 16, 4, fol[3])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-stone-balanced-on-root": (draw_stone_balanced_on_root(), (32, 32)),
        "fa-yellow-birch-snag": (draw_yellow_birch_snag(), (32, 48)),
        "fa-low-wild-strawberry": (draw_low_wild_strawberry(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")

if __name__ == "__main__":
    main()