import math
import os
import pathlib
import random
import sys
from PIL import Image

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
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def get_px(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_mullein_leaf(img, p0, p1, p2, max_w, light_bias=0.0, curl_front=False):
    w, h = img.size
    midori = PAL["midori"]
    steps = 48
    samples = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        samples.append((bx, by, t))

    interior = {}
    min_x = max(0, int(min(p0[0], p1[0], p2[0]) - max_w - 2))
    max_x = min(w - 1, int(max(p0[0], p1[0], p2[0]) + max_w + 2))
    min_y = max(0, int(min(p0[1], p1[1], p2[1]) - max_w - 2))
    max_y = min(h - 1, int(max(p0[1], p1[1], p2[1]) + max_w + 2))

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            best_d2 = 1e9
            best_s = None
            for bx, by, t in samples:
                d2 = (x - bx) ** 2 + (y - by) ** 2
                if d2 < best_d2:
                    best_d2 = d2
                    best_s = (bx, by, t)
            dist = math.sqrt(best_d2)
            bx, by, t = best_s
            hw = max_w * math.sin(math.pi * (t ** 0.68)) + 0.45 * (1.0 - t)
            if dist <= hw:
                interior[(x, y)] = (bx, by, t, dist, hw)

    # 4-connected outline per leaf
    for (x, y), (bx, by, t, _, _) in interior.items():
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in interior:
                existing = get_px(img, nx, ny)
                is_shadow_edge = (ny >= by) or (nx >= bx + 0.5)
                if existing[3] == 0 or existing in PAL["soil"] or is_shadow_edge:
                    set_px(img, nx, ny, midori[0])
                else:
                    set_px(img, nx, ny, midori[1])

    # Fuzzy grey-green shaded blade interior
    for (x, y), (bx, by, t, dist, _) in interior.items():
        g_light = ((15.5 - x) / 14.0) * 0.45 + ((35.5 - y) / 11.0) * 0.30
        c_light = (bx - x) * 0.22 + (by - y) * 0.28

        if t < 0.26:
            arch = -0.85 * (1.0 - t / 0.26)
        elif t <= 0.72:
            arch = 0.80 * math.sin(math.pi * (t - 0.26) / 0.46)
        else:
            if curl_front:
                arch = -1.55 * ((t - 0.72) / 0.28)
            else:
                arch = -0.45 * ((t - 0.72) / 0.28)

        vein = 0.55 if (dist < 0.62 and 0.18 < t < 0.80) else 0.0
        hval = (x * 7 + y * 13) % 7
        fuzz = 0.34 if hval in (0, 3) else (-0.28 if hval in (2, 5) else 0.0)

        val = 4.45 + light_bias + g_light + c_light + arch + vein + fuzz
        idx = max(2, min(7, int(round(val))))
        set_px(img, x, y, midori[idx])


def make_mullein_rosette():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    soil = PAL["soil"]
    midori = PAL["midori"]
    moss = PAL["moss"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]

    # 1. Ground soil patch and contact shadow under curled front/side leaves
    for y in range(34, 47):
        for x in range(1, 31):
            nx = (x - 15.5) / 14.2
            ny = (y - 40.3) / 5.6
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                if r2 < 0.66:
                    set_px(img, x, y, soil[0])
                elif r2 < 0.86:
                    c = soil[1] if ((x + y) % 2 == 0 or y > 42) else soil[0]
                    set_px(img, x, y, c)
                else:
                    if (x * 3 + y * 5) % 4 != 0:
                        c = soil[2] if (x < 16 and y > 41 and (x + y) % 3 == 0) else soil[1]
                        set_px(img, x, y, c)

    # Small visible soil crumbs under overhanging front curled leaves
    for sx, sy, si in (
        (4, 43, 2), (5, 44, 1), (10, 45, 2), (11, 45, 3),
        (19, 45, 2), (20, 45, 1), (26, 43, 2), (27, 42, 1),
    ):
        set_px(img, sx, sy, soil[si])

    # 2. Broad low overlapping rosette of fuzzy grey-green leaves (back-to-front)
    outer_back_leaves = [
        ((15.0, 34.5), (12.0, 29.5), (9.5, 27.5), 2.1, 0.25, False),
        ((16.0, 34.5), (19.0, 29.5), (21.5, 27.5), 2.1, -0.20, False),
        ((14.5, 34.8), (8.0, 30.2), (4.0, 29.5), 2.3, 0.35, False),
        ((16.5, 34.8), (23.0, 30.2), (27.0, 29.5), 2.3, -0.35, False),
        ((14.2, 35.3), (6.5, 32.8), (1.8, 34.8), 2.6, 0.45, True),
        ((16.8, 35.3), (24.5, 32.8), (29.2, 34.8), 2.6, -0.35, True),
    ]
    for p0, p1, p2, mw, lb, cf in outer_back_leaves:
        draw_mullein_leaf(img, p0, p1, p2, mw, lb, cf)

    inner_back_leaves = [
        ((15.0, 34.8), (11.5, 31.5), (8.5, 31.2), 1.8, 0.35, False),
        ((16.0, 34.8), (19.5, 31.5), (22.5, 31.2), 1.8, -0.25, False),
        ((14.8, 35.5), (9.8, 34.5), (6.5, 36.2), 2.0, 0.40, True),
        ((16.2, 35.5), (21.2, 34.5), (24.5, 36.2), 2.0, -0.30, True),
    ]
    for p0, p1, p2, mw, lb, cf in inner_back_leaves:
        draw_mullein_leaf(img, p0, p1, p2, mw, lb, cf)

    # Outer front leaves curling outward and downward over the soil
    outer_front_leaves = [
        ((14.4, 36.0), (6.5, 36.8), (2.5, 40.5), 2.6, 0.30, True),
        ((16.6, 36.0), (24.5, 36.8), (28.5, 40.5), 2.6, -0.40, True),
        ((14.8, 36.3), (9.5, 39.2), (6.5, 43.8), 2.6, 0.25, True),
        ((16.2, 36.3), (21.5, 39.2), (24.5, 43.8), 2.6, -0.35, True),
        ((15.5, 36.5), (15.5, 40.2), (15.5, 44.5), 2.7, 0.05, True),
    ]
    for p0, p1, p2, mw, lb, cf in outer_front_leaves:
        draw_mullein_leaf(img, p0, p1, p2, mw, lb, cf)

    # 3. Tall thin flower stalk rising from rosette center (y=3..35)
    # Lower bare green stalk + upper slender spine so it never reads as a solid cob
    for y in range(3, 36):
        if y >= 13:
            # 2px core (x=15..16) + 1px dark outline
            set_px(img, 14, y, midori[1] if y > 26 else midori[0])
            set_px(img, 15, y, midori[5] if y % 3 != 0 else midori[6])
            set_px(img, 16, y, midori[3] if y % 2 == 0 else midori[4])
            set_px(img, 17, y, midori[0])
        else:
            # Tapered 1px core near the top apex (x=15)
            set_px(img, 14, y, midori[0])
            set_px(img, 15, y, midori[5] if y > 5 else moss[4])
            set_px(img, 16, y, midori[0])

    # Apex tip at y=2
    set_px(img, 15, 2, midori[0])

    # Small ascending clasping stem leaves (bracts) on lower stalk (y=26..34)
    bract_pixels = [
        # Left lower bract (y=31..33)
        (12, 31, midori[0]), (13, 31, midori[1]),
        (11, 32, midori[0]), (12, 32, midori[6]), (13, 32, midori[5]), (14, 32, midori[4]),
        (12, 33, midori[1]), (13, 33, midori[3]), (14, 33, midori[3]),
        # Right lower bract (y=30..32)
        (18, 30, midori[1]), (19, 30, midori[0]),
        (17, 31, midori[4]), (18, 31, midori[5]), (19, 31, midori[3]), (20, 31, midori[0]),
        (17, 32, midori[2]), (18, 32, midori[1]), (19, 32, midori[0]),
        # Left small bract (y=27..28)
        (12, 27, midori[0]), (13, 27, midori[6]), (14, 27, midori[4]),
        (13, 28, midori[1]), (14, 28, midori[3]),
        # Right small bract (y=25..26)
        (17, 25, midori[4]), (18, 25, midori[5]), (19, 25, midori[0]),
        (17, 26, midori[2]), (18, 26, midori[0]),
    ]
    for bx, by, bc in bract_pixels:
        set_px(img, bx, by, bc)

    # Small green unopened flower buds dotted along upper tip & gaps
    green_buds = [
        (14, 4, moss[4]), (16, 5, moss[3]), (14, 7, moss[4]),
        (17, 8, moss[3]), (14, 10, moss[4]), (17, 13, moss[3]),
        (14, 15, moss[4]), (17, 18, moss[3]), (16, 20, moss[3]),
        (14, 22, moss[4]),
    ]
    for gx, gy, gc in green_buds:
        set_px(img, gx, gy, gc)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if get_px(img, gx + dx, gy + dy)[3] == 0:
                set_px(img, gx + dx, gy + dy, midori[0])

    # 4. Individual small yellow blossoms dotted irregularly along the thin green stalk
    # Each bloom is a small cluster leaving green stalk clearly visible between flowers
    flower_clusters = [
        # Tiny yellow bud peek near top
        [(16, 4, yellow[4])],
        # Bloom 1 (right, y=6..7)
        [(16, 6, yellow[5]), (17, 6, yellow[4]), (16, 7, yellow[3])],
        # Bloom 2 (left, y=8..9)
        [(13, 8, yellow[5]), (14, 8, yellow[4]), (14, 9, yellow[3])],
        # Bloom 3 (right, y=10..11)
        [(16, 10, yellow[5]), (17, 10, yellow[4]), (16, 11, orange[3]), (17, 11, yellow[3])],
        # Bloom 4 (left, y=12..13)
        [(13, 12, yellow[5]), (14, 12, yellow[4]), (14, 13, orange[3]), (13, 13, yellow[3])],
        # Bloom 5 (right, y=14..15)
        [(16, 14, yellow[5]), (17, 14, yellow[4]), (17, 15, yellow[3]), (16, 15, yellow[3])],
        # Bloom 6 (front-center, y=16..17, with bare green stem visible below at y=18)
        [(15, 16, yellow[5]), (14, 17, yellow[4]), (15, 17, orange[3]), (16, 17, yellow[3])],
        # Bloom 7 (left, y=19..20)
        [(13, 19, yellow[5]), (14, 19, yellow[4]), (13, 20, yellow[3]), (14, 20, yellow[2])],
        # Bloom 8 (right, y=21..22)
        [(16, 21, yellow[5]), (17, 21, yellow[4]), (16, 22, orange[3]), (17, 22, yellow[3])],
        # Bloom 9 (lower left, y=23..24)
        [(14, 23, yellow[5]), (15, 23, yellow[4]), (14, 24, yellow[3])],
    ]
    all_yellow_coords = {(fx, fy) for cl in flower_clusters for fx, fy, _ in cl}
    for cl in flower_clusters:
        for fx, fy, fc in cl:
            set_px(img, fx, fy, fc)
    for fx, fy in all_yellow_coords:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = fx + dx, fy + dy
            if get_px(img, nx, ny)[3] == 0:
                set_px(img, nx, ny, yellow[0])

    # 5. Inner front rosette leaves cupping the very base of the stalk (y=36..41)
    inner_front_leaves = [
        ((15.0, 36.0), (12.2, 38.2), (10.5, 40.5), 1.9, 0.20, True),
        ((16.0, 36.0), (18.8, 38.2), (20.5, 40.5), 1.9, -0.25, True),
    ]
    for p0, p1, p2, mw, lb, cf in inner_front_leaves:
        draw_mullein_leaf(img, p0, p1, p2, mw, lb, cf)

    return img


def draw_oval_leaflet(img, cx, cy, rx, ry, angle_deg, bright_bias=0.0):
    w, h = img.size
    fol = PAL["foliage"]
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    interior = {}
    for y in range(max(0, int(cy - max(rx, ry) - 2)), min(h, int(cy + max(rx, ry) + 3))):
        for x in range(max(0, int(cx - max(rx, ry) - 2)), min(w, int(cx + max(rx, ry) + 3))):
            dx = x - cx
            dy = y - cy
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            r2 = u * u + v * v
            if r2 <= 1.0:
                interior[(x, y)] = (u, v, r2)

    # Dark foliage[0] outline around each individual oval leaflet
    for x, y in interior:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + ox, y + oy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in interior:
                set_px(img, nx, ny, fol[0])

    for (x, y), (u, v, r2) in interior.items():
        # Top-left directional lighting + slight central midrib highlight
        tl = ((cx - x) * 0.36 + (cy - y) * 0.44)
        dome = 0.55 * (1.0 - r2)
        vein = 0.45 if (abs(v) < 0.24 and abs(u) < 0.72) else 0.0
        val = 3.55 + bright_bias + tl + dome + vein
        idx = max(1, min(6, int(round(val))))
        set_px(img, x, y, fol[idx])


def sample_bezier(p0, p1, p2, steps=32):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = int(round(mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]))
        y = int(round(mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]))
        if not pts or pts[-1] != (x, y):
            pts.append((x, y))
    return pts


def stamp_pod_template(img, ox, oy, template):
    cedar = PAL["cedar"]
    for dy, row in enumerate(template):
        for dx, ch in enumerate(row):
            if ch != ".":
                set_px(img, ox + dx, oy + dy, cedar[int(ch)])


def make_peanut_lift():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    soil = PAL["soil"]
    fol = PAL["foliage"]
    moss = PAL["moss"]
    wood = PAL["wood"]

    # 1. Ground soil patch / contact shadow under both lying leaves and hanging pods
    for y in range(18, 30):
        for x in range(2, 31):
            # Left leaf contact shadow
            d_left = ((x - 7.8) / 6.2) ** 2 + ((y - 23.0) / 3.4) ** 2
            # Collar bridge shadow
            d_mid = ((x - 14.2) / 3.4) ** 2 + ((y - 20.8) / 2.6) ** 2
            # Right root & pod bed shadow on soil
            d_right = ((x - 22.5) / 7.8) ** 2 + ((y - 24.5) / 4.4) ** 2
            d = min(d_left, d_mid, d_right)
            if d <= 1.0:
                if d < 0.68:
                    set_px(img, x, y, soil[0])
                else:
                    c = soil[1] if (x + y) % 2 == 0 else soil[0]
                    set_px(img, x, y, c)

    # Small loose soil crumbs around lifted roots
    for sx, sy, si in (
        (14, 26, 2), (15, 27, 1), (21, 28, 2), (22, 29, 1),
        (28, 28, 2), (29, 27, 3), (17, 25, 2),
    ):
        set_px(img, sx, sy, soil[si])

    # 2. Back green stems & back oval leaflets on the left side
    back_stems = [
        ((14, 13), (11, 9), (7, 6)),
        ((14, 15), (11, 19), (9, 23)),
    ]
    stem_pts = []
    for p0, p1, p2 in back_stems:
        stem_pts.extend(sample_bezier(p0, p1, p2, 20))
    for sx, sy in stem_pts:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if get_px(img, sx + dx, sy + dy)[3] == 0:
                set_px(img, sx + dx, sy + dy, fol[0])
    for sx, sy in stem_pts:
        set_px(img, sx, sy, fol[3])

    back_leaflets = [
        (11.2, 7.2, 2.5, 1.9, -25, -0.35),
        (6.0, 6.5, 2.7, 1.9, 15, -0.10),
        (10.5, 11.8, 2.5, 1.9, -5, -0.30),
        (10.8, 22.4, 2.6, 1.9, 25, -0.45),
    ]
    for cx, cy, rx, ry, ang, bb in back_leaflets:
        draw_oval_leaflet(img, cx, cy, rx, ry, ang, bb)

    # 3. Exposed tangle of branching brown roots on the right side (x=14..30, y=4..28)
    main_roots = [
        ((14, 14), (17, 8), (21, 5)),
        ((15, 13), (22, 6), (28, 6)),
        ((15, 14), (22, 11), (29, 11)),
        ((15, 15), (22, 17), (29, 21)),
        ((15, 15), (18, 22), (22, 28)),
        ((14, 16), (14, 21), (13, 25)),
        ((19, 8), (23, 9), (26, 4)),
    ]
    root_core = []
    for p0, p1, p2 in main_roots:
        pts = sample_bezier(p0, p1, p2, 28)
        for i, (rx, ry) in enumerate(pts):
            t = i / max(1, len(pts) - 1)
            root_core.append((rx, ry, t))

    # Outline root strands in wood[0] / wood[1]
    core_set = {(rx, ry) for rx, ry, _ in root_core}
    for rx, ry, t in root_core:
        if t < 0.85:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = rx + dx, ry + dy
                if (nx, ny) not in core_set:
                    existing = get_px(img, nx, ny)
                    if existing[3] == 0 or existing in soil:
                        set_px(img, nx, ny, wood[0])
    # Fill root core strands with shaded brown wood tones
    for rx, ry, t in root_core:
        if t > 0.88:
            set_px(img, rx, ry, wood[1])
        elif t > 0.65:
            set_px(img, rx, ry, wood[2] if (rx + ry) % 2 == 0 else wood[3])
        else:
            set_px(img, rx, ry, wood[4] if ry < 14 else wood[3])

    # Fine 1px fibrous root tips poking out around the perimeter
    fine_tips = [
        (20, 4, wood[0]), (26, 3, wood[0]), (29, 6, wood[0]), (30, 11, wood[0]),
        (30, 13, wood[1]), (29, 13, wood[2]), (30, 22, wood[0]), (23, 28, wood[0]),
    ]
    for fx, fy, fc in fine_tips:
        set_px(img, fx, fy, fc)

    # 4. Central stem-to-root collar (x=12..16, y=12..16)
    collar_pixels = [
        (13, 12, fol[0]), (14, 12, wood[0]), (15, 12, wood[0]),
        (12, 13, moss[3]), (13, 13, moss[4]), (14, 13, wood[4]), (15, 13, wood[4]),
        (12, 14, fol[4]), (13, 14, moss[3]), (14, 14, wood[3]), (15, 14, wood[3]),
        (12, 15, fol[2]), (13, 15, moss[2]), (14, 15, wood[2]), (15, 15, wood[2]),
        (13, 16, fol[0]), (14, 16, wood[0]), (15, 16, wood[0]),
    ]
    for cx, cy, cc in collar_pixels:
        set_px(img, cx, cy, cc)

    # 5. Front green stems & hero oval green leaflets on the left side
    front_stems = [
        ((13, 14), (8, 13), (4, 12)),
        ((13, 15), (9, 17), (5, 19)),
    ]
    f_pts = []
    for p0, p1, p2 in front_stems:
        f_pts.extend(sample_bezier(p0, p1, p2, 18))
    for sx, sy in f_pts:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if get_px(img, sx + dx, sy + dy)[3] == 0:
                set_px(img, sx + dx, sy + dy, fol[0])
    for sx, sy in f_pts:
        set_px(img, sx, sy, fol[4])

    front_leaflets = [
        (4.6, 11.0, 2.9, 2.0, 12, 0.35),
        (8.6, 15.2, 2.9, 2.1, -6, 0.25),
        (3.8, 16.8, 2.8, 2.0, -15, 0.20),
        (6.5, 21.3, 2.9, 2.1, -20, 0.05),
    ]
    for cx, cy, rx, ry, ang, bb in front_leaflets:
        draw_oval_leaflet(img, cx, cy, rx, ry, ang, bb)

    # 6. Many waisted buff/tan peanut shells hanging from the root tangle (back-to-front)
    vert_pod = [
        ".000.",
        "06530",
        "05420",
        ".030.",
        "06530",
        "04320",
        ".000.",
    ]
    hero_vert_pod = [
        ".000.",
        "06530",
        "05420",
        ".030.",
        "06530",
        "05420",
        "03210",
        ".000.",
    ]
    tilt_r_pod = [
        ".000..",
        "06530.",
        "05420.",
        ".0430.",
        ".06530",
        ".04320",
        "..000.",
    ]
    tilt_l_pod = [
        "..000.",
        ".06530",
        ".05420",
        ".0430.",
        "06530.",
        "04320.",
        ".000..",
    ]
    horiz_pod = [
        ".00.00.",
        "0650650",
        "0543540",
        "0320320",
        ".00.00.",
    ]
    hero_horiz_pod = [
        ".000.00.",
        "06650650",
        "05443540",
        "03220320",
        ".000.00.",
    ]

    pods = [
        (17, 7, vert_pod, (19, 6)),
        (23, 7, tilt_r_pod, (25, 6)),
        (14, 13, tilt_l_pod, (16, 12)),
        (25, 14, tilt_r_pod, (27, 13)),
        (20, 13, hero_vert_pod, (22, 12)),
        (14, 20, vert_pod, (16, 19)),
        (24, 24, horiz_pod, (25, 23)),
        (18, 22, hero_horiz_pod, (20, 21)),
    ]

    for ox, oy, tmpl, peg in pods:
        # Short root peg connecting pod to root branch
        px, py = peg
        set_px(img, px, py, wood[3])
        if get_px(img, px - 1, py)[3] == 0:
            set_px(img, px - 1, py, wood[0])
        if get_px(img, px + 1, py)[3] == 0:
            set_px(img, px + 1, py, wood[0])
        stamp_pod_template(img, ox, oy, tmpl)

    # Thin foreground root strand draping lightly across upper root junction (leaving waists clear)
    fg_root = [(16, 13, wood[3]), (17, 12, wood[3]), (18, 12, wood[2]), (19, 13, wood[2]), (20, 13, wood[1])]
    for rx, ry, rc in fg_root:
        set_px(img, rx, ry, rc)
        if get_px(img, rx, ry + 1)[3] == 0:
            set_px(img, rx, ry + 1, wood[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-mullein-rosette", (32, 48), make_mullein_rosette()),
        ("fa-garden-peanut-lift", (32, 32), make_peanut_lift()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()