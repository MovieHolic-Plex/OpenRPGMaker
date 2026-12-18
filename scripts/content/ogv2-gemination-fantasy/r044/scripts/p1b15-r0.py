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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for cols in PAL.values() for rgb in cols}


def rgba(ramp, idx, alpha=255):
    r, g, b = PAL[ramp][idx]
    return (r, g, b, alpha)


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def dist_to_seg(px_x, px_y, x0, y0, x1, y1):
    vx, vy = x1 - x0, y1 - y0
    wx, wy = px_x - x0, px_y - y0
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(px_x - x0, px_y - y0)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    proj_x = x0 + t * vx
    proj_y = y0 + t * vy
    return math.hypot(px_x - proj_x, px_y - proj_y)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: illegal RGB #{r:02x}{g:02x}{b:02x} at ({x},{y})"
                )


# ---------------------------------------------------------------------------
# Sprite 1: fa-solstice-braided-wreath-loaf (32x16)
# ---------------------------------------------------------------------------
def draw_wreath_loaf():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque contact shadow under dark pine board
    for x in range(4, 26):
        put(px, w, h, x, 15, rgba("kuro", 0))
    for x in range(25, 28):
        put(px, w, h, x, 14, rgba("kuro", 0))
    for x in range(27, 31):
        put(px, w, h, x, 11, rgba("kuro", 0))
    put(px, w, h, 30, 10, rgba("kuro", 0))

    # 2. Dark pine board top mask (bevelled rectangular board + short right paddle handle)
    board_top = set()
    for y in range(2, 13):
        for x in range(1, 27):
            # Chamfer corners of main pine plank
            dx_l = x - 1
            dx_r = 26 - x
            dy_t = y - 2
            dy_b = 12 - y
            if dx_l + dy_t < 2 or dx_r + dy_t < 2 or dx_l + dy_b < 2 or dx_r + dy_b < 2:
                continue
            board_top.add((x, y))

    # Paddle handle lug on right side
    for y in range(6, 10):
        for x in range(26, 31):
            if x == 30 and y in (6, 9):
                continue
            board_top.add((x, y))

    # Extrude 2px front thickness of pine board
    for x in range(1, 31):
        ys = [y for (bx, y) in board_top if bx == x]
        if not ys:
            continue
        ymax = max(ys)
        # Upper thickness pixel
        c_mid = rgba("darkwood", 2) if x < 15 else rgba("darkwood", 1)
        put(px, w, h, x, ymax + 1, c_mid)
        # Bottom edge outline
        if x <= 26:
            put(px, w, h, x, ymax + 2, rgba("darkwood", 0))
        else:
            put(px, w, h, x, ymax + 1, rgba("darkwood", 0))

    # Paint top surface of dark pine board with horizontal wood grain
    for (x, y) in board_top:
        is_outer = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in board_top:
                is_outer = True
                break
        if is_outer and (y <= 2 or x == 1 or x == 30 or (x >= 26 and y == 6)):
            col = rgba("darkwood", 0)
        elif (x <= 3 and y <= 8) or (y == 3 and x < 18):
            col = rgba("darkwood", 5)
        else:
            # Horizontal dark pine grain pattern
            grain = (y * 3 + (x // 4)) % 4
            if grain == 0:
                col = rgba("darkwood", 4)
            elif grain == 2:
                col = rgba("darkwood", 2)
            else:
                col = rgba("darkwood", 3)
            if x > 22:
                col = rgba("darkwood", 2 if grain != 0 else 3)

        # Cast shadow from wreath loaf on board top
        sdx = (x - 14.2) / 10.4
        sdy = (y - 6.8) / 5.3
        if sdx * sdx + sdy * sdy < 1.0:
            col = rgba("darkwood", 1)
        put(px, w, h, x, y, col)

    # Small peg hole in right handle lug
    put(px, w, h, 28, 7, rgba("darkwood", 0))
    put(px, w, h, 28, 8, rgba("kuro", 0))

    # 3. Golden braided ring loaf heightfield (14 interwoven diagonal braid lobes)
    cx, cy = 13.5, 5.7
    rx_ring, ry_ring = 6.5, 3.35
    num_lobes = 14
    lobes = []
    for k in range(num_lobes):
        phi = (2.0 * math.pi * k) / num_lobes
        weave = 0.34 if (k % 2 == 0) else -0.34
        bx = cx + (rx_ring + weave) * math.cos(phi)
        by = cy + (ry_ring + weave * 0.55) * math.sin(phi)
        # Tangent direction in screen space + alternating braid twist
        tx = -rx_ring * math.sin(phi)
        ty = ry_ring * math.cos(phi)
        t_ang = math.atan2(ty * 1.42, tx) + (0.48 if (k % 2 == 0) else -0.48)
        lobes.append((k, bx, by, math.cos(t_ang), math.sin(t_ang), phi))

    def eval_loaf_top(px_x, px_y):
        # Guaranteed open center hole so dark pine board shows clearly inside
        hdx = (px_x - cx) / 3.15
        hdy = (px_y - (cy + 0.75)) / 1.38
        if hdx * hdx + hdy * hdy < 1.0:
            return -1.0, -1, 0.0, 0.0

        best_z = -1.0
        best_k = -1
        best_u = 0.0
        best_v = 0.0
        for (k, bx, by, ca, sa, _phi) in lobes:
            dx = px_x - bx
            dy = (px_y - by) * 1.42
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            d2 = (u / 2.55) ** 2 + (v / 1.88) ** 2
            if d2 < 1.0:
                z = 2.4 * math.sqrt(1.0 - d2)
                if z > best_z:
                    best_z = z
                    best_k = k
                    best_u = u
                    best_v = v
        return best_z, best_k, best_u, best_v

    loaf_mask = {}
    for y in range(h):
        for x in range(w):
            px_x, px_y = x + 0.5, y + 0.5
            # Keep open center hole clear at x=11..16, y=6..7
            if 10.6 <= px_x <= 16.4 and 5.9 <= px_y <= 7.8:
                continue
            z0, k0, u0, v0 = eval_loaf_top(px_x, px_y)
            if z0 > 0.0:
                loaf_mask[(x, y)] = ("top", z0, k0, u0, v0, 0.0)
            else:
                # Check 3D vertical crust extrusion from up to 1.6px above
                z1, k1, u1, v1 = eval_loaf_top(px_x, px_y - 0.9)
                z2, k2, u2, v2 = eval_loaf_top(px_x, px_y - 1.65)
                if z1 > 0.25:
                    loaf_mask[(x, y)] = ("wall1", z1, k1, u1, v1, 0.9)
                elif z2 > 0.45:
                    loaf_mask[(x, y)] = ("wall2", z2, k2, u2, v2, 1.65)

    # Helper to test whether pixel falls in one of the three broad white icing bands
    band_angles = (-2.42, -0.72, math.pi * 0.5)  # ~10:30, ~1:30, and ~6:00 front

    def in_icing_band(x, y, part):
        px_x = x + 0.5
        # Use un-extruded torus angle so front drapes vertically down front wall
        y_ref = (y + 0.5) - (0.8 if part == "wall1" else (1.5 if part == "wall2" else 0.0))
        ang = math.atan2((y_ref - cy) / ry_ring, (px_x - cx) / rx_ring)
        for idx, b_ang in enumerate(band_angles):
            diff = (ang - b_ang + math.pi) % (2.0 * math.pi) - math.pi
            half_w = 0.35 if idx < 2 else 0.33
            if abs(diff) <= half_w:
                # Leave bottommost crust outline row under front drip so loaf sits solidly
                if part == "wall2" and abs(diff) > 0.22:
                    return False, 0.0
                if y >= 12:
                    return False, 0.0
                return True, diff / half_w
        return False, 0.0

    # 4. Shade loaf pixels (golden braid + 3 broad white icing bands)
    for (x, y), (part, z, k, u, v, _drop) in loaf_mask.items():
        # Check silhouette / hole boundary
        on_perim = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in loaf_mask:
                on_perim = True
                break

        iced, band_pos = in_icing_band(x, y, part)

        if on_perim:
            # Darkest shade of own material ramp for crisp silhouette & center hole outline
            if iced and y <= 10 and (x, y + 1) in loaf_mask and (x, y - 1) in loaf_mask:
                put(px, w, h, x, y, rgba("white", 1))
            elif iced and y <= 2:
                put(px, w, h, x, y, rgba("white", 0))
            else:
                put(px, w, h, x, y, rgba("floorwood", 0))
            continue

        # Detect braid groove between overlapping lobes
        is_crease = False
        for nx, ny in ((x - 1, y), (x, y - 1), (x + 1, y), (x, y + 1)):
            if (nx, ny) in loaf_mask:
                nk = loaf_mask[(nx, ny)][2]
                nz = loaf_mask[(nx, ny)][1]
                if nk != k and z < nz + 0.18 and (nx < x or ny < y):
                    is_crease = True
                    break

        # Compute local directional lighting from top-left
        _, bx, by, _ca, _sa, _phi = lobes[k]
        lnx = (x + 0.5 - bx) / 2.6
        lny = ((y + 0.5 - by) * 1.35) / 2.2
        global_bias = ((13.5 - x) * 0.035) + ((5.5 - y) * 0.055)
        light = -0.52 * lnx - 0.62 * lny + 0.42 * (z / 2.4) + global_bias

        if iced:
            if part in ("wall1", "wall2"):
                if band_pos < -0.35:
                    col = rgba("white", 5)
                elif band_pos > 0.45 or part == "wall2":
                    col = rgba("white", 3)
                else:
                    col = rgba("white", 4)
            else:
                if abs(band_pos) > 0.72:
                    col = rgba("white", 4 if band_pos < 0 else 3)
                elif is_crease:
                    col = rgba("white", 4)
                elif light > 0.52:
                    col = rgba("white", 6)
                elif light > 0.18:
                    col = rgba("white", 5)
                else:
                    col = rgba("white", 4)
            put(px, w, h, x, y, col)
        else:
            if part == "wall2":
                col = rgba("floorwood", 1) if x > 14 else rgba("orange", 1)
            elif part == "wall1":
                col = rgba("orange", 2 if light > 0.05 else 1)
            elif is_crease:
                col = rgba("floorwood", 1 if light < 0.15 else 2)
            else:
                if light > 0.62:
                    col = rgba("yellow", 5)
                elif light > 0.42:
                    col = rgba("orange", 5)
                elif light > 0.16:
                    col = rgba("orange", 4)
                elif light > -0.10:
                    col = rgba("orange", 3)
                else:
                    col = rgba("orange", 2)
            put(px, w, h, x, y, col)

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-frosted-camellia (32x32)
# ---------------------------------------------------------------------------
def draw_frosted_camellia():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque contact shadow under the low shrub
    for y in range(25, 31):
        for x in range(3, 29):
            dx = (x - 16.2) / 12.2
            dy = (y - 27.6) / 2.6
            if dx * dx + dy * dy <= 1.0:
                put(px, w, h, x, y, rgba("kuro", 0))

    # 2. Dark glossy evergreen low shrub canopy built from layered pointed leaves
    rng = random.Random(2026)
    shrub_blobs = [
        (15.5, 14.5, 11.2, 8.8),
        (10.0, 16.0, 6.8, 6.5),
        (21.5, 16.0, 6.8, 6.5),
        (15.5, 10.2, 8.8, 5.2),
        (9.5, 20.8, 5.8, 4.6),
        (21.5, 20.8, 5.8, 4.6),
        (15.5, 20.2, 6.4, 4.8),
    ]

    shrub_mask = set()
    for y in range(3, 27):
        for x in range(3, 29):
            # Slight indent at bottom-center so front camellia projects cleanly past shrub skirt
            if y >= 25 and 12 <= x <= 19:
                continue
            # Keep left/right outer columns open so side camellias project past outline
            if x <= 3 or x >= 28:
                continue
            for (bx, by, rx, ry) in shrub_blobs:
                if ((x + 0.5 - bx) / rx) ** 2 + ((y + 0.5 - by) / ry) ** 2 <= 1.0:
                    shrub_mask.add((x, y))
                    break

    # Add organic leaf-tip bumps around shrub silhouette
    leaf_clusters = [
        (6.5, 11.0, -0.5, 3.2, 1.9),
        (8.5, 8.0, -0.4, 3.4, 1.9),
        (12.5, 5.5, -0.15, 3.6, 1.8),
        (16.5, 5.2, 0.1, 3.6, 1.8),
        (20.5, 5.8, 0.25, 3.5, 1.8),
        (23.8, 8.5, 0.45, 3.4, 1.9),
        (25.2, 11.5, 0.55, 3.2, 1.9),
        (6.0, 21.0, -0.45, 3.4, 2.0),
        (8.5, 23.8, -0.25, 3.6, 2.0),
        (22.5, 23.8, 0.25, 3.6, 2.0),
        (25.2, 21.0, 0.45, 3.4, 2.0),
        # Interior overlapping glossy leaves (sorted top-to-bottom visually)
        (10.5, 10.5, -0.35, 3.5, 2.0),
        (15.0, 9.8, 0.05, 3.6, 2.0),
        (19.8, 10.5, 0.35, 3.5, 2.0),
        (12.5, 13.5, -0.25, 3.6, 2.1),
        (17.8, 13.2, 0.25, 3.6, 2.1),
        (15.2, 16.0, -0.05, 3.7, 2.1),
        (11.5, 18.2, -0.3, 3.5, 2.0),
        (19.5, 18.2, 0.3, 3.5, 2.0),
        (8.8, 22.0, -0.3, 3.3, 1.9),
        (22.2, 22.0, 0.3, 3.3, 1.9),
        (14.5, 12.0, 0.15, 3.2, 1.8),
        (16.5, 18.5, -0.15, 3.3, 1.9),
    ]

    # Expand mask by outer leaf tips
    for (lx, ly, ang, la, lb) in leaf_clusters:
        ca, sa = math.cos(ang), math.sin(ang)
        for y in range(max(2, int(ly - 4)), min(28, int(ly + 5))):
            for x in range(max(3, int(lx - 5)), min(28, int(lx + 6))):
                if y >= 26 and 12 <= x <= 19:
                    continue
                dx, dy = (x + 0.5) - lx, (y + 0.5) - ly
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca
                # Pointed camellia leaf shape
                taper = max(0.25, 1.0 - 0.35 * abs(u / la))
                if (u / la) ** 2 + (v / (lb * taper)) ** 2 <= 1.0:
                    shrub_mask.add((x, y))

    # Base fill for dark evergreen interior
    for (x, y) in shrub_mask:
        top_zone = y < 14
        left_bias = (16.0 - x) * 0.04 + (14.0 - y) * 0.05
        n = rng.random() * 0.18
        score = left_bias + n
        if top_zone and score > 0.28:
            col = rgba("green", 2)
        elif score > 0.08:
            col = rgba("foliage", 2)
        elif score > -0.22:
            col = rgba("midori", 1)
        else:
            col = rgba("foliage", 1)
        put(px, w, h, x, y, col)

    # Paint individual dark glossy camellia leaves with crisp wax sheen highlights
    for (lx, ly, ang, la, lb) in sorted(leaf_clusters, key=lambda item: item[1]):
        ca, sa = math.cos(ang), math.sin(ang)
        lit_leaf = (lx < 22.5 and ly < 21.5)
        for y in range(max(2, int(ly - 4)), min(27, int(ly + 5))):
            for x in range(max(3, int(lx - 5)), min(28, int(lx + 6))):
                if (x, y) not in shrub_mask:
                    continue
                dx, dy = (x + 0.5) - lx, (y + 0.5) - ly
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca
                taper = max(0.25, 1.0 - 0.35 * abs(u / la))
                d2 = (u / la) ** 2 + (v / (lb * taper)) ** 2
                if d2 <= 1.0:
                    if d2 > 0.72 and dy > 0.3:
                        col = rgba("foliage", 0)
                    elif lit_leaf and v < -0.25 and -0.45 * la < u < 0.35 * la and d2 < 0.52:
                        # High-contrast glossy leaf sheen
                        col = rgba("midori", 6 if (lx + ly) < 24 else 5)
                    elif v < 0.0 and ly < 19:
                        col = rgba("green", 2 if lx < 19 else 1)
                    elif ly < 15:
                        col = rgba("midori", 2)
                    else:
                        col = rgba("foliage", 1 if lx < 20 else 0)
                    put(px, w, h, x, y, col)

    # Enforce strict foliage[0] outline around shrub silhouette
    for (x, y) in shrub_mask:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in shrub_mask:
                put(px, w, h, x, y, rgba("foliage", 0))
                break

    # 3. Narrow shelf of snow caught on the upper leaves (y ~ 4..9, x ~ 6..25)
    snow_mask = set()
    for x in range(6, 25):
        # Gentle arch following upper leaf tier, narrow 3-4px shelf
        y_top = int(round(4.1 + 0.026 * ((x - 15.0) ** 2)))
        scallop = 1 if x in (8, 12, 13, 17, 21, 22) else 0
        thickness = 3 + scallop - (1 if x in (6, 19, 24) else 0)
        for y in range(y_top, y_top + thickness):
            snow_mask.add((x, y))

    # Small secondary snow flecks caught on adjacent upper leaf tips
    for sx, sy in ((5, 9), (6, 9), (24, 10), (25, 10)):
        snow_mask.add((sx, sy))

    # Cast dark leaf shadow immediately below the snow shelf
    for (x, y) in snow_mask:
        if (x, y + 1) not in snow_mask and (x, y + 1) in shrub_mask:
            put(px, w, h, x, y + 1, rgba("foliage", 0))

    # Shade the narrow snow shelf
    for (x, y) in snow_mask:
        sky_up = (x, y - 1) not in snow_mask and (x, y - 1) not in shrub_mask
        out_l = (x - 1, y) not in snow_mask and (x - 1, y) not in shrub_mask
        out_r = (x + 1, y) not in snow_mask and (x + 1, y) not in shrub_mask
        bot_edge = (x, y + 1) not in snow_mask

        if sky_up or out_l or out_r:
            col = rgba("coolwhite", 0 if (out_r or x > 19) else 1)
        elif bot_edge:
            col = rgba("coolwhite", 2 if x > 16 else 3)
        elif (x, y - 1) not in snow_mask or (x, y - 2) not in snow_mask:
            col = rgba("white", 6) if x < 17 else rgba("coolwhite", 5)
        else:
            col = rgba("coolwhite", 4)
        put(px, w, h, x, y, col)

    # Poke two small upper dark glossy leaf tips above/beside the snow shelf so snow sits caught among leaves
    for lx, ly, c_in in ((11, 3, rgba("green", 2)), (20, 3, rgba("midori", 2))):
        put(px, w, h, lx, ly, rgba("foliage", 0))
        put(px, w, h, lx + 1, ly, rgba("foliage", 0))
        put(px, w, h, lx, ly + 1, rgba("foliage", 0))
        put(px, w, h, lx + 1, ly + 1, c_in)

    # 4. Three large crimson camellias projecting from left, right, and lower-front outline
    def draw_camellia(cx, cy, rx, ry, rot_deg):
        bloom_pixels = {}
        rot = math.radians(rot_deg)

        # Tuck dark shadow onto shrub behind bloom
        for y in range(int(cy - ry - 2), int(cy + ry + 3)):
            for x in range(int(cx - rx - 2), int(cx + rx + 3)):
                if (x, y) in shrub_mask:
                    d = ((x + 0.5 - cx) / (rx + 1.0)) ** 2 + ((y + 0.5 - cy) / (ry + 1.0)) ** 2
                    if d <= 1.05:
                        put(px, w, h, x, y, rgba("foliage", 0))

        # Outer ring of 6 broad rounded crimson petals
        outer_petals = []
        for k in range(6):
            ang = rot + k * (math.pi / 3.0)
            px_c = cx + (rx * 0.52) * math.cos(ang)
            py_c = cy + (ry * 0.52) * math.sin(ang)
            outer_petals.append((k, px_c, py_c, ang))

        # Middle ring of 5 overlapping cupped crimson petals
        mid_petals = []
        for k in range(5):
            ang = rot + 0.48 + k * (2.0 * math.pi / 5.0)
            px_c = cx + (rx * 0.27) * math.cos(ang)
            py_c = cy + (ry * 0.27) * math.sin(ang)
            mid_petals.append((k, px_c, py_c, ang))

        pr_out_x, pr_out_y = rx * 0.52, ry * 0.52
        pr_mid_x, pr_mid_y = rx * 0.37, ry * 0.37

        for y in range(max(0, int(cy - ry - 2)), min(h, int(cy + ry + 3))):
            for x in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 3))):
                px_x, px_y = x + 0.5, y + 0.5

                # Check middle ring first, then outer ring
                in_mid = -1
                mid_d2 = 9.0
                for (k, mcx, mcy, _ang) in mid_petals:
                    d2 = ((px_x - mcx) / pr_mid_x) ** 2 + ((px_y - mcy) / pr_mid_y) ** 2
                    if d2 <= 1.0 and d2 < mid_d2:
                        mid_d2 = d2
                        in_mid = k

                in_out = -1
                out_d2 = 9.0
                for (k, ocx, ocy, _ang) in outer_petals:
                    d2 = ((px_x - ocx) / pr_out_x) ** 2 + ((px_y - ocy) / pr_out_y) ** 2
                    if d2 <= 1.0 and d2 < out_d2:
                        out_d2 = d2
                        in_out = k

                # Core fill inside rosette
                core_d2 = ((px_x - cx) / (rx * 0.62)) ** 2 + ((px_y - cy) / (ry * 0.62)) ** 2
                if in_mid < 0 and in_out < 0 and core_d2 > 1.0:
                    continue

                nx = (px_x - cx) / rx
                ny = (px_y - cy) / ry
                light = -0.55 * nx - 0.65 * ny

                # Central golden stamen & deep crimson cup
                center_dist = math.hypot(px_x - (cx - 0.2), (px_y - (cy - 0.1)) * 1.1)
                if center_dist < 1.05:
                    if px_x <= cx and px_y <= cy:
                        col = rgba("yellow", 4)
                    else:
                        col = rgba("orange", 3)
                elif center_dist < 1.85:
                    col = rgba("maple", 1)
                elif in_mid >= 0:
                    if mid_d2 > 0.68:
                        # Cupped inner petal rim catches top-left light, dark crease on bottom-right
                        if light > -0.05:
                            col = rgba("red", 4 if light > 0.25 else 3)
                        else:
                            col = rgba("maple", 1)
                    else:
                        col = rgba("red", 2) if light > 0.05 else rgba("maple", 2)
                else:
                    # Outer petals with dark separation crease right outside mid-petal ring
                    ring_r = math.hypot(nx, ny)
                    if ring_r < 0.63:
                        col = rgba("maple", 1)
                    elif light > 0.42:
                        col = rgba("red", 4 if out_d2 > 0.48 else 3)
                    elif light > 0.10:
                        col = rgba("red", 3)
                    elif light > -0.22:
                        col = rgba("maple", 3)
                    else:
                        col = rgba("maple", 2 if out_d2 < 0.55 else 1)

                bloom_pixels[(x, y)] = col

        # Outline every camellia bloom strictly in maple[0] (darkest crimson-plum)
        for (x, y), col in bloom_pixels.items():
            is_edge = False
            for nx_i, ny_i in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx_i, ny_i) not in bloom_pixels:
                    is_edge = True
                    break
            put(px, w, h, x, y, rgba("maple", 0) if is_edge else col)

    # Three large crimson camellias projecting clearly beyond the dark glossy shrub outline
    draw_camellia(6.0, 15.6, 5.0, 4.5, 12.0)    # Projects past left shrub outline (x=1..11)
    draw_camellia(25.5, 15.0, 5.0, 4.5, -18.0)  # Projects past right shrub outline (x=20..30)
    draw_camellia(15.5, 23.6, 5.2, 4.6, 28.0)   # Projects past lower-front shrub outline (y=19..28)

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-snowflake-ice-table (48x32)
# ---------------------------------------------------------------------------
def draw_snowflake_ice_table():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    cx = 23.5

    # 1. Opaque contact shadow under the flared blue pedestal
    for y in range(26, 31):
        for x in range(10, 39):
            dx = (x + 0.5 - 24.3) / 13.6
            dy = (y + 0.5 - 28.0) / 2.7
            if dx * dx + dy * dy <= 1.0:
                put(px, w, h, x, y, rgba("navy", 0))

    # 2. One flared blue pedestal (stacked 3/4 elliptical slices from bottom base up to neck)
    ped_pixels = {}
    num_slices = 28
    for s in range(num_slices):
        t = s / float(num_slices - 1)  # 0.0 = base bottom, 1.0 = top under tabletop
        cy_s = 26.8 - t * 12.5
        if t < 0.14:
            # Thick vertical foot plinth
            rx_s = 12.5
            zone = "plinth"
        elif t < 0.62:
            # Concave flared blue trumpet base sweeping inward to waist
            u = (0.62 - t) / 0.48
            rx_s = 4.6 + 7.9 * (u ** 1.75)
            zone = "flare"
        elif t < 0.73:
            # Decorative carved ice collar ring
            rx_s = 5.4
            zone = "collar"
        else:
            # Upper stem neck tucked under thick tabletop
            rx_s = 4.7
            zone = "neck"
        ry_s = max(1.0, rx_s * 0.22)

        for y in range(max(0, int(cy_s - ry_s - 1)), min(h, int(cy_s + ry_s + 2))):
            for x in range(max(0, int(cx - rx_s - 1)), min(w, int(cx + rx_s + 2))):
                # Mirror-symmetric geometry test around cx = 23.5
                dx_sym = abs((x + 0.5) - cx)
                dy = (y + 0.5) - cy_s
                if (dx_sym / rx_s) ** 2 + (dy / ry_s) ** 2 <= 1.0:
                    nx = ((x + 0.5) - cx) / rx_s
                    ped_pixels[(x, y)] = (nx, t, zone, dy / ry_s)

    for (x, y), (nx, t, zone, ny_local) in ped_pixels.items():
        # Outer silhouette outline of pedestal in blue[0]
        is_edge = False
        for nx_i, ny_i in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx_i, ny_i) not in ped_pixels:
                is_edge = True
                break
        if is_edge:
            put(px, w, h, x, y, rgba("blue", 0))
            continue

        # Under-tabletop cast shadow on upper pedestal stem
        if t > 0.78 or y <= 16:
            col = rgba("blue", 0 if nx > 0.15 else 1)
        elif zone == "collar":
            if nx < -0.25:
                col = rgba("glass", 6) if nx > -0.65 else rgba("blue", 5)
            elif nx < 0.25:
                col = rgba("blue", 4)
            else:
                col = rgba("blue", 2 if nx < 0.65 else 1)
        elif zone == "flare":
            # Faceted blue flare catching top-left sky reflection
            if -0.68 <= nx < -0.30:
                col = rgba("glass", 6) if t < 0.36 else rgba("blue", 5)
            elif nx < -0.68:
                col = rgba("blue", 4)
            elif nx < 0.08:
                col = rgba("blue", 4 if t < 0.35 else 3)
            elif nx < 0.45:
                col = rgba("blue", 3 if t < 0.25 else 2)
            else:
                col = rgba("blue", 1)
        else:
            # Foot plinth vertical rim
            if -0.60 <= nx < -0.20:
                col = rgba("blue", 5 if ny_local < 0.3 else 4)
            elif nx < -0.60:
                col = rgba("blue", 3)
            elif nx < 0.25:
                col = rgba("blue", 3)
            elif nx < 0.62:
                col = rgba("blue", 2)
            else:
                col = rgba("blue", 1)
        put(px, w, h, x, y, col)

    # 3. Thick six-pointed ice tabletop with broad points & deep V-shaped notches
    # Exact mirror-symmetric 24-vertex polygon (x mirrors across 23.5 -> 47.0 - x)
    poly_top = [
        (23.5, 5.2),   # 0: Top-center deep V-notch
        (28.2, 2.0),   # 1: NE broad point left shoulder
        (33.5, 1.0),   # 2: NE broad point apex
        (37.8, 2.6),   # 3: NE broad point right shoulder
        (31.2, 5.8),   # 4: Upper-right deep V-notch
        (40.8, 4.7),   # 5: Right broad point upper shoulder
        (45.2, 7.0),   # 6: Right broad point apex
        (40.8, 9.3),   # 7: Right broad point lower shoulder
        (31.2, 8.2),   # 8: Lower-right deep V-notch
        (37.8, 11.4),  # 9: SE broad point right shoulder
        (33.5, 13.0),  # 10: SE broad point apex
        (28.2, 12.0),  # 11: SE broad point left shoulder
        (23.5, 8.8),   # 12: Front-center deep V-notch
        (18.8, 12.0),  # 13: SW broad point right shoulder
        (13.5, 13.0),  # 14: SW broad point apex
        (9.2, 11.4),   # 15: SW broad point left shoulder
        (15.8, 8.2),   # 16: Lower-left deep V-notch
        (6.2, 9.3),    # 17: Left broad point lower shoulder
        (1.8, 7.0),    # 18: Left broad point apex
        (6.2, 4.7),    # 19: Left broad point upper shoulder
        (15.8, 5.8),   # 20: Upper-left deep V-notch
        (9.2, 2.6),    # 21: NW broad point left shoulder
        (13.5, 1.0),   # 22: NW broad point apex
        (18.8, 2.0),   # 23: NW broad point right shoulder
    ]

    thick = 5.0
    n_verts = len(poly_top)

    # Evaluate symmetric top-plane membership
    top_mask = set()
    for y in range(0, 20):
        for x in range(0, w):
            sx = 23.5 + abs((x + 0.5) - 23.5)
            if point_in_poly(sx, y + 0.5, poly_top):
                top_mask.add((x, y))

    # Build extruded vertical slab quads for thick tabletop (sorted back-to-front)
    quads = []
    for i in range(n_verts):
        x0, y0 = poly_top[i]
        x1, y1 = poly_top[(i + 1) % n_verts]
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        # Clockwise screen polygon outward normal is (dy, -dx)
        nx_u = dy / (length + 1e-9)
        ny_u = -dx / (length + 1e-9)
        y_avg = 0.5 * (y0 + y1)
        quad = [(x0, y0), (x1, y1), (x1, y1 + thick), (x0, y0 + thick)]
        quads.append((y_avg, i, nx_u, ny_u, x0, y0, x1, y1, quad))

    quads.sort(key=lambda item: item[0])

    slab_wall = {}
    for (_y_avg, idx_edge, nx_u, ny_u, x0, y0, x1, y1, quad) in quads:
        # Only front/side facing facets or silhouette thickness contribute
        xmin = max(0, int(min(x0, x1) - 1))
        xmax = min(w - 1, int(max(x0, x1) + 2))
        ymin = max(0, int(min(y0, y1) - 1))
        ymax = min(h - 1, int(max(y0, y1) + thick + 2))
        for y in range(ymin, ymax + 1):
            for x in range(xmin, xmax + 1):
                if point_in_poly(x + 0.5, y + 0.5, quad):
                    # Approximate vertical depth along 5px slab wall
                    t_x = 0.5
                    if abs(x1 - x0) > 0.5:
                        t_x = max(0.0, min(1.0, ((x + 0.5) - x0) / (x1 - x0)))
                    y_top_edge = y0 + t_x * (y1 - y0)
                    depth = (y + 0.5) - y_top_edge
                    slab_wall[(x, y)] = (nx_u, ny_u, depth, idx_edge)

    # Ensure exact mirror-symmetric tabletop silhouette by mirroring total tabletop mask
    tabletop_all = set(top_mask) | set(slab_wall.keys())
    sym_tabletop = set()
    for (x, y) in tabletop_all:
        mx = 47 - x
        if (x, y) in tabletop_all or (mx, y) in tabletop_all:
            sym_tabletop.add((x, y))
            sym_tabletop.add((mx, y))

    # Fill any 1px symmetric complement pixel in slab_wall from its mirror partner
    for (x, y) in list(sym_tabletop):
        if (x, y) not in top_mask and (x, y) not in slab_wall:
            mx = 47 - x
            if (mx, y) in slab_wall:
                nx_u, ny_u, depth, idx_e = slab_wall[(mx, y)]
                slab_wall[(x, y)] = (-nx_u, ny_u, depth, idx_e)

    # Shade vertical crystalline slab walls (5px thick ice facets & V-notches)
    convex_lit_x = {6, 13, 14, 28, 33, 34}
    notch_crease_x = {15, 16, 23, 24, 31, 32}

    for (x, y), (nx_u, _ny_u, depth, _idx_e) in slab_wall.items():
        if (x, y) in top_mask:
            continue
        if nx_u < -0.45:
            # Left-facing facet (including lit inner right wall of front V-notches)
            col = rgba("glass", 5 if depth < 2.4 else 4)
        elif nx_u < 0.0:
            col = rgba("glass", 4 if depth < 2.5 else 3)
        elif nx_u < 0.45:
            col = rgba("glass", 3 if depth < 2.2 else 2)
        else:
            # Right-facing / deep V-notch shadow wall
            col = rgba("glass", 2 if depth < 2.2 else 1)

        # Crisp vertical prism corner highlights & deep V-notch creases
        if x in notch_crease_x and (x in (23, 24) or y <= 13):
            col = rgba("glass", 1 if x == 24 else 0) if x in (23, 24) else rgba("glass", 1)
        elif x in convex_lit_x and depth < 3.6 and x < 35:
            if (x in (13, 14) and y >= 13) or (x == 6 and 9 <= y <= 13) or (x == 33 and y >= 13):
                col = rgba("glass", 6 if x < 24 else 5)

        put(px, w, h, x, y, col)

    # Shade top plane of six-pointed ice tabletop
    cy_top = 7.0
    arm_tips = [
        (45.0, 7.0),
        (33.5, 13.0),
        (13.5, 13.0),
        (2.0, 7.0),
        (13.5, 1.0),
        (33.5, 1.0),
    ]

    for (x, y) in top_mask:
        px_x, px_y = x + 0.5, y + 0.5
        # Smooth top-left to bottom-right ice frost gradient
        grad = ((23.5 - px_x) * 0.025) + ((7.0 - px_y) * 0.065)
        if grad > 0.32:
            col = rgba("coolwhite", 5)
        elif grad > -0.12:
            col = rgba("glass", 6)
        else:
            col = rgba("coolwhite", 4) if (x + y) % 3 != 0 else rgba("glass", 5)

        # Subtle engraved 6-ray snowflake crystal veins & inner hexagonal ring
        hex_r = math.hypot((px_x - 23.5) / 6.8, (px_y - cy_top) / 2.2)
        if 0.86 <= hex_r <= 1.08:
            col = rgba("white", 6) if grad > -0.05 else rgba("glass", 5)
        else:
            for (tx, ty) in arm_tips:
                d_ray = dist_to_seg(px_x, px_y, 23.5, cy_top, tx, ty)
                if d_ray < 0.58 and hex_r < 2.55:
                    col = rgba("white", 6)
                    break

        # Front crystalline bevel highlight along cliff edge above 5px vertical ice wall
        if (x, y + 1) not in top_mask and (x, y + 1) in sym_tabletop:
            if x < 24:
                col = rgba("white", 6)
            elif x < 37:
                col = rgba("glass", 6)
            else:
                col = rgba("glass", 5)

        put(px, w, h, x, y, col)

    # Strict glass[0] outer silhouette outline around the entire 3D ice tabletop
    for (x, y) in sym_tabletop:
        is_outer_sil = False
        for nx_i, ny_i in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx_i, ny_i) not in sym_tabletop:
                is_outer_sil = True
                break
        if is_outer_sil:
            put(px, w, h, x, y, rgba("glass", 0))

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-solstice-braided-wreath-loaf", (32, 16), draw_wreath_loaf()),
        ("fa-frosted-camellia", (32, 32), draw_frosted_camellia()),
        ("fa-snowflake-ice-table", (48, 32), draw_snowflake_ice_table()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()