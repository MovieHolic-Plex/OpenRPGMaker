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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def is_mask_boundary(mask, x, y, w, h):
    if (x, y) not in mask:
        return False
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def draw_contact_shadow(img, cx, cy, rx, ry):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                col = PAL["asphalt"][0] if d2 < 0.58 else PAL["pavement"][0]
                put_px(img, x, y, col)


def draw_petal_pinwheel():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow beneath moss foot
    draw_contact_shadow(img, 16.0, 44.6, 10.5, 2.5)

    # 2. Squat moss-covered foot (3/4 top-down mound: top plane y=34..39, front face y=40..45)
    foot_mask = set()
    for y in range(33, 46):
        for x in range(6, 26):
            dx = (x + 0.5 - 16.0) / 9.2
            if y <= 39:
                dy = (y + 0.5 - 38.8) / 4.8
            else:
                dy = (y + 0.5 - 38.8) / 6.6
            bump = 0.05 * math.sin(x * 1.7 + y * 0.9)
            if dx * dx + dy * dy <= 1.0 + bump:
                foot_mask.add((x, y))

    for (x, y) in foot_mask:
        if is_mask_boundary(foot_mask, x, y, w, h):
            put_px(img, x, y, PAL["moss"][0])
            continue

        # 3/4 top plane vs front mossy face
        tuft_split = 39 + ((x * 5 + 1) % 2)
        if y < tuft_split:
            # Top plane of moss foot
            dist_post = math.hypot(x + 0.5 - 16.0, (y + 0.5 - 37.5) * 1.4)
            if dist_post < 2.9:
                col = PAL["moss"][1] if x < 16 else PAL["moss"][0]
            elif x <= 13 and y <= 37:
                col = PAL["moss"][5] if (x + y) % 3 == 0 else PAL["moss"][4]
            elif x <= 18:
                col = PAL["moss"][4] if (x * 3 + y) % 4 == 0 else PAL["moss"][3]
            else:
                col = PAL["foliage"][4] if (x + y) % 2 == 0 else PAL["moss"][2]
        elif y == tuft_split:
            # Tufted moss rim overhang
            if x <= 13:
                col = PAL["moss"][4] if x % 2 == 0 else PAL["moss"][3]
            elif x <= 19:
                col = PAL["moss"][3] if x % 2 == 0 else PAL["foliage"][3]
            else:
                col = PAL["moss"][2]
        else:
            # Shaded front face with small peeking stone/root detail on lower right
            if 19 <= x <= 22 and 42 <= y <= 43:
                col = PAL["stone"][2] if (x == 19 and y == 42) else PAL["stone"][1]
            elif x <= 11:
                col = PAL["moss"][2] if y <= 42 else PAL["moss"][1]
            elif x <= 18:
                col = PAL["moss"][1] if (x + y) % 2 == 0 else PAL["foliage"][2]
            else:
                col = PAL["foliage"][1] if y >= 42 else PAL["moss"][1]
        put_px(img, x, y, col)

    # 3. Straight twig axle post (planted at x=14..17, y=10..38, peeking top above hub)
    draw.rectangle([14, 11, 17, 37], fill=PAL["wood"][0])
    put_px(img, 15, 10, PAL["wood"][0])
    put_px(img, 16, 10, PAL["wood"][0])
    # Top cut end-grain of vertical post (3/4 view)
    put_px(img, 15, 11, PAL["cedar"][5])
    put_px(img, 16, 11, PAL["cedar"][4])

    for y in range(12, 38):
        in_shadow = 18 <= y <= 25
        if in_shadow:
            c_left = PAL["wood"][3] if y >= 23 else PAL["wood"][2]
            c_right = PAL["wood"][1]
        else:
            c_left = PAL["wood"][6] if y in (28, 29, 33) else PAL["wood"][5]
            c_right = PAL["wood"][3] if y % 4 != 0 else PAL["wood"][2]
            if y in (31, 35):
                c_left = PAL["wood"][4]
        put_px(img, 15, y, c_left)
        put_px(img, 16, y, c_right)

    # Planted collar in moss
    put_px(img, 14, 38, PAL["moss"][1])
    put_px(img, 15, 38, PAL["wood"][2])
    put_px(img, 16, 38, PAL["wood"][1])
    put_px(img, 17, 38, PAL["moss"][0])
    put_px(img, 15, 39, PAL["moss"][1])
    put_px(img, 16, 39, PAL["moss"][0])

    # Tiny pruned twig knots along the straight post
    for px_k, py_k, fill_c in ((13, 29, PAL["wood"][4]), (18, 33, PAL["wood"][2])):
        put_px(img, px_k, py_k, fill_c)
        put_px(img, px_k, py_k - 1, PAL["wood"][0])
        put_px(img, px_k, py_k + 1, PAL["wood"][0])
        put_px(img, px_k - 1 if px_k < 15 else px_k + 1, py_k, PAL["wood"][0])

    # 4. Four broad folded coral petals (slightly foreshortened 3/4 pinwheel around (16.0, 13.5))
    cx, cy = 16.0, 13.5
    y_scale = 0.88

    # Canonical folded petal in Top-Left quadrant (ux < 0, uy < 0)
    canon_outer = [
        (-0.3, -0.7),
        (-0.9, -4.4),
        (-2.5, -8.8),
        (-5.6, -11.9),
        (-9.4, -12.9),
        (-12.3, -11.3),
        (-13.2, -8.2),
        (-12.2, -4.9),
        (-9.1, -2.5),
        (-4.8, -1.1),
        (-0.7, -0.3),
    ]
    canon_flap = [
        (-0.7, -0.3),
        (-4.8, -1.1),
        (-9.1, -2.5),
        (-12.2, -4.9),
        (-12.9, -7.6),
        (-9.6, -8.1),
        (-6.2, -6.5),
        (-3.3, -4.1),
        (-1.1, -1.3),
    ]

    def rot_pt(u, v, k):
        for _ in range(k):
            u, v = -v, u
        return (u, v)

    petals_outer = []
    petals_flap = []
    all_petal_pixels = set()

    for k in range(4):
        p_out_poly = [rot_pt(u, v, k) for (u, v) in canon_outer]
        p_flp_poly = [rot_pt(u, v, k) for (u, v) in canon_flap]
        out_set = set()
        flp_set = set()
        for y in range(1, 28):
            for x in range(1, 31):
                ux = (x + 0.5) - cx
                uy = ((y + 0.5) - cy) / y_scale
                if point_in_poly(ux, uy, p_out_poly):
                    out_set.add((x, y))
                    all_petal_pixels.add((x, y))
                    if point_in_poly(ux, uy, p_flp_poly):
                        flp_set.add((x, y))
        petals_outer.append(out_set)
        petals_flap.append(flp_set)

    # 1px 3D bottom thickness rim under all 4 petals
    for (x, y) in list(all_petal_pixels):
        if (x, y + 1) not in all_petal_pixels and y + 1 < 28:
            put_px(img, x, y + 1, PAL["red"][0])

    # Render each petal with fold pocket shadow, bright folded flap, and top-left lighting
    coral = PAL["red"]  # 0..5 dark to light
    quad_bias = [1, 0, -1, 0]  # TL brightest, TR/BL mid, BR shaded

    for k in range(4):
        out_set = petals_outer[k]
        flp_set = petals_flap[k]
        scoop_set = out_set - flp_set
        bias = quad_bias[k]

        for (x, y) in out_set:
            if is_mask_boundary(out_set, x, y, w, h):
                put_px(img, x, y, coral[0])
                continue

            # Global top-left directional light factor
            light_tl = ((16.0 - x) * 0.045 + (13.5 - y) * 0.055)

            if (x, y) in flp_set:
                # Check if pixel sits on the curled inner fold lip adjacent to scoop_set
                on_fold_lip = any(
                    (x + dx, y + dy) in scoop_set
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if on_fold_lip:
                    idx = min(5, max(3, 4 + bias))
                    col = PAL["pink"][5] if (k == 0 and (x + y) % 2 == 0) else coral[idx]
                else:
                    # Rounded folded flap surface
                    val = 3.8 + bias * 0.5 + light_tl
                    idx = int(round(max(2, min(5, val))))
                    col = coral[idx]
            else:
                # Open petal blade scooping down into the fold pocket
                min_d = 99.0
                for (fx, fy) in flp_set:
                    d = math.hypot(x - fx, y - fy)
                    if d < min_d:
                        min_d = d
                if min_d <= 1.5:
                    idx = 1  # Deep fold curl shadow
                elif min_d <= 2.7:
                    idx = max(1, min(3, 2 + (1 if bias > 0 else 0)))
                else:
                    val = 3.4 + bias * 0.55 + light_tl
                    idx = int(round(max(2, min(5, val))))
                col = coral[idx]

            put_px(img, x, y, col)

    # 5. Yellow hub (3/4 rounded cap centered at (16.0, 13.5))
    # Subtle drop shadow from hub onto petal roots
    for y in range(10, 19):
        for x in range(12, 21):
            d = math.hypot((x + 0.5 - 16.5) / 3.8, (y + 0.5 - 14.2) / 3.5)
            if d <= 1.0 and (x, y) in all_petal_pixels:
                if not is_mask_boundary(all_petal_pixels, x, y, w, h):
                    put_px(img, x, y, coral[1])

    hub_mask = set()
    for y in range(9, 18):
        for x in range(12, 20):
            dx = (x + 0.5 - 16.0) / 3.6
            dy = (y + 0.5 - 13.4) / 3.3
            if dx * dx + dy * dy <= 1.0:
                hub_mask.add((x, y))

    yel = PAL["yellow"]
    for (x, y) in hub_mask:
        if is_mask_boundary(hub_mask, x, y, w, h):
            put_px(img, x, y, yel[0])
            continue
        lx = (x + 0.5 - 14.6) / 3.2
        ly = (y + 0.5 - 12.0) / 3.0
        ld = math.hypot(lx, ly)
        if ld < 0.75:
            col = yel[5]
        elif ld < 1.35:
            col = yel[4]
        elif ld < 1.95:
            col = yel[3]
        elif ld < 2.45:
            col = yel[2]
        else:
            col = yel[1]
        put_px(img, x, y, col)

    # Crisp central axle peg dimple on hub
    put_px(img, 15, 13, yel[5])
    put_px(img, 16, 13, yel[2])
    put_px(img, 16, 14, yel[1])

    return img


def draw_walnut_writing_desk():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft contact shadow on ground connecting tripod feet
    draw_contact_shadow(img, 15.8, 27.6, 10.8, 2.4)

    # Helper for tripod short twig feet
    def draw_twig_foot(poly, shade_bias=0):
        f_mask = set()
        for y in range(20, 31):
            for x in range(3, 29):
                if point_in_poly(x + 0.5, y + 0.5, poly):
                    f_mask.add((x, y))
        xs_by_y = {}
        for (x, y) in f_mask:
            xs_by_y.setdefault(y, []).append(x)
        for (x, y) in f_mask:
            if is_mask_boundary(f_mask, x, y, w, h):
                put_px(img, x, y, PAL["darkwood"][0])
            else:
                row_xs = sorted(xs_by_y[y])
                rel = (x - row_xs[0]) / max(1, len(row_xs) - 1)
                if y <= min(xs_by_y.keys()) + 1:
                    col = PAL["darkwood"][1]
                elif rel < 0.45:
                    idx = max(2, min(5, 5 + shade_bias))
                    col = PAL["wood"][idx]
                else:
                    col = PAL["wood"][2] if shade_bias >= 0 else PAL["darkwood"][2]
                put_px(img, x, y, col)

    # Back/flank left & right short twig feet (drawn before bowl so bowl rests atop them)
    left_foot = [(6.2, 21.0), (9.8, 21.5), (8.4, 28.4), (4.8, 28.2)]
    right_foot = [(21.8, 21.5), (25.4, 21.0), (26.8, 28.2), (23.2, 28.4)]
    draw_twig_foot(left_foot, shade_bias=0)
    draw_twig_foot(right_foot, shade_bias=-1)

    # 2. Ridged walnut half-shell (cut-side up: top plane y=3..15, front ridged bowl y=15..25)
    cy_top = 9.2
    cx_mid = 15.5
    half_span = 13.8

    def walnut_profile(px_x):
        u = (px_x - cx_mid) / half_span
        if abs(u) >= 1.0:
            return None
        s = math.sqrt(max(0.0, 1.0 - u * u))
        # Plump rounded walnut base on left (u < 0), gentle taper to pointed apex on right (u > 0)
        taper = 1.06 - 0.22 * u
        # Subtle walnut cleft indent at far-left pole
        cleft = 0.88 if u < -0.92 else 1.0
        ry_top = 5.65 * s * taper * cleft
        ry_bowl = 16.0 * s * (1.05 - 0.19 * u) * cleft
        return u, ry_top, ry_bowl

    walnut_mask = set()
    top_plane_mask = set()
    amber_mask = set()

    for y in range(2, 27):
        for x in range(1, 31):
            prof = walnut_profile(x + 0.5)
            if prof is None:
                continue
            u, ry_top, ry_bowl = prof
            py = y + 0.5
            y_top_edge = cy_top - ry_top
            y_front_rim = cy_top + ry_top
            y_bowl_bot = cy_top + max(ry_top, ry_bowl)

            if y_top_edge <= py <= y_bowl_bot:
                walnut_mask.add((x, y))
                if py <= y_front_rim:
                    top_plane_mask.add((x, y))
                    # Inner fitted amber region inside woody walnut rim
                    u_in = (x + 0.5 - 15.2) / 11.2
                    if abs(u_in) < 1.0:
                        s_in = math.sqrt(max(0.0, 1.0 - u_in * u_in))
                        ry_in = 3.95 * s_in * (1.06 - 0.20 * u_in)
                        if abs(py - cy_top) <= ry_in:
                            amber_mask.add((x, y))

    # Render walnut bowl and cut rim
    for (x, y) in walnut_mask:
        if is_mask_boundary(walnut_mask, x, y, w, h):
            put_px(img, x, y, PAL["wood"][0])
            continue

        prof = walnut_profile(x + 0.5)
        u, ry_top, ry_bowl = prof
        py = y + 0.5
        y_front_rim = cy_top + ry_top
        y_bowl_bot = cy_top + max(ry_top, ry_bowl)

        if (x, y) in amber_mask:
            # Flat amber writing surface fitted inside the rim
            is_top_left_bevel = ((x - 1, y) not in amber_mask) or ((x, y - 1) not in amber_mask)
            is_bot_right_bevel = ((x + 1, y) not in amber_mask) or ((x, y + 1) not in amber_mask)

            if is_top_left_bevel:
                # 1px recessed inner rim step shadow
                col = PAL["orange"][1] if y <= 8 else PAL["orange"][2]
            elif is_bot_right_bevel:
                col = PAL["orange"][3]
            else:
                # Polished glowing amber slab with diagonal glassy reflections
                diag = x + y * 2
                if diag in (21, 22, 37) and y <= 11:
                    col = PAL["yellow"][5] if diag == 21 else PAL["orange"][5]
                elif x + y <= 21:
                    col = PAL["orange"][5] if (x + y) % 3 == 0 else PAL["orange"][4]
                elif x + y <= 28:
                    col = PAL["orange"][4] if y <= 9 else PAL["orange"][3]
                else:
                    col = PAL["orange"][3] if x <= 21 else PAL["floorwood"][3]
            put_px(img, x, y, col)

        elif (x, y) in top_plane_mask:
            # Woody cut walnut shell rim
            # Tiny dark septum notches at left cleft and right walnut point
            if (x <= 4 and y == 9) or (x >= 27 and y == 9):
                col = PAL["wood"][2]
            elif x + y <= 19:
                col = PAL["cedar"][6] if y <= 6 else PAL["cedar"][5]
            elif x + y <= 28:
                col = PAL["cedar"][5] if y <= 8 else PAL["cedar"][4]
            else:
                col = PAL["cedar"][3] if x <= 24 else PAL["cedar"][2]
            put_px(img, x, y, col)

        else:
            # Front face: deeply ridged walnut shell half
            v = (py - y_front_rim) / max(1.0, y_bowl_bot - y_front_rim)
            # Base 3D hemisphere lighting from top-left
            nx = u * 0.85
            ny = (v - 0.25) * 0.9
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
            dot = -0.58 * nx - 0.52 * ny + 0.62 * nz  # in [-1, 1]
            base_shade = 3.2 + dot * 2.5

            # Crinkled longitudinal & radial walnut shell ridges + deep pits
            wave1 = math.sin(v * math.pi * 3.1 + 0.6 * math.sin(u * 6.5))
            wave2 = math.cos(u * 13.5 + v * 4.2)
            ridge = 0.65 * wave1 + 0.55 * wave2

            # Prominent longitudinal walnut keel rib around v ~ 0.55
            if 0.46 <= v <= 0.56:
                ridge += 0.75
            elif 0.57 <= v <= 0.66:
                ridge -= 0.75

            # Crisp overhang lip directly under the cut outer rim
            if py - y_front_rim < 1.15:
                shade_idx = 1 if u > 0.2 else 2
            else:
                shade_idx = int(round(base_shade + ridge * 1.15))
                shade_idx = max(1, min(6, shade_idx))

            if shade_idx == 1 and (u > 0.35 or v > 0.78):
                col = PAL["darkwood"][1]
            else:
                col = PAL["wood"][shade_idx]
            put_px(img, x, y, col)

    # 3. Third (front-center) short twig foot clasping lower walnut keel (y=24..30)
    center_foot = [(13.8, 23.8), (17.8, 23.8), (17.4, 30.2), (14.2, 30.2)]
    draw_twig_foot(center_foot, shade_bias=0)

    # 4. Sheet of pale birch bark resting at a slight angle on top of the amber surface
    birch_poly = [(10.8, 5.6), (20.8, 6.3), (19.8, 12.6), (9.8, 11.8)]
    birch_mask = set()
    for y in range(5, 14):
        for x in range(9, 22):
            if point_in_poly(x + 0.5, y + 0.5, birch_poly):
                birch_mask.add((x, y))

    # 1px cast shadow of birch sheet onto amber surface
    for (x, y) in birch_mask:
        for sx, sy in ((x, y + 1), (x + 1, y + 1)):
            if (sx, sy) not in birch_mask and (sx, sy) in amber_mask:
                put_px(img, sx, sy, PAL["orange"][1])

    for (x, y) in birch_mask:
        if is_mask_boundary(birch_mask, x, y, w, h):
            # Material-specific darkest ramp outline (cream[0])
            put_px(img, x, y, PAL["cream"][0])
            continue

        # Pale birch bark surface with curled corner & dark horizontal lenticel dashes
        if (x in (12, 13) and y == 8) or (x in (15, 16) and y == 10):
            col = PAL["cream"][1]
        elif x == 17 and y == 8:
            col = PAL["wood"][3]
        elif x >= 18 and y >= 10:
            col = PAL["cream"][4]  # Warm curled bark corner
        elif x + y <= 20:
            col = PAL["cream"][6]
        else:
            col = PAL["cream"][5]
        put_px(img, x, y, col)

    return img


def draw_spool_footstool():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Cylindrical perspective sag across x=4..27 (24px wide squat spool)
    def cyl_sag(x):
        if x <= 5 or x >= 26:
            return 0
        if x <= 8 or x >= 23:
            return 1
        return 2

    # 1. Soft opaque contact shadow hugging base (y=13..15)
    for x in range(3, 29):
        if x in (3, 4, 27, 28):
            put_px(img, x, 14, PAL["pavement"][0])
        elif x in (5, 6, 7, 24, 25, 26):
            put_px(img, x, 14, PAL["asphalt"][0])
            put_px(img, x, 15, PAL["pavement"][0])
        else:
            put_px(img, x, 15, PAL["asphalt"][0])

    # 2. Bottom wooden spool flange (x=4..27, flaring 2px wider than yarn middle on each side)
    # Visible top shoulder of bottom flange on left (x=4..6) and right (x=25..27)
    for x in (5, 6):
        put_px(img, x, 10, PAL["wood"][0])
        put_px(img, x, 11, PAL["cedar"][5])
    for x in (25, 26):
        put_px(img, x, 10, PAL["wood"][0])
        put_px(img, x, 11, PAL["cedar"][2])

    for x in range(4, 28):
        sag = cyl_sag(x)
        y_bot = 13 + sag
        y_rim1 = 11 + sag
        y_rim2 = 12 + sag

        if x in (4, 27):
            for yy in range(11, y_bot + 1):
                put_px(img, x, yy, PAL["wood"][0])
            continue

        # Turned wood shading across front rim of bottom flange
        if x <= 7:
            c_hi, c_lo = PAL["cedar"][4], PAL["cedar"][3]
        elif x <= 13:
            c_hi = PAL["cedar"][6] if x in (9, 10, 11) else PAL["cedar"][5]
            c_lo = PAL["cedar"][4] if x != 12 else PAL["cedar"][3]
        elif x <= 18:
            c_hi, c_lo = PAL["cedar"][4], PAL["cedar"][3]
        elif x <= 22:
            c_hi, c_lo = PAL["cedar"][3], PAL["cedar"][2]
        else:
            c_hi, c_lo = PAL["cedar"][2], PAL["cedar"][1]

        put_px(img, x, y_rim1, c_hi)
        put_px(img, x, y_rim2, c_lo)
        put_px(img, x, y_bot, PAL["wood"][0])

    # 3. Broad bands of lilac yarn around recessed middle drum (x=6..25)
    # True violet-lilac palette ramp from dark to light
    y_out = PAL["ink"][1]       # #2b203f darkest lilac outline
    y_shd = PAL["ink"][2]       # #3d2f52 deep violet groove/shadow
    y_dk = PAL["concrete"][1]   # #544c68 shaded lilac
    y_mid = PAL["white"][0]     # #6e6a84 mid dusty lilac
    y_ch1 = PAL["navy"][5]      # #8690c4 cool periwinkle-lilac chroma
    y_ch2 = PAL["white"][1]     # #9490a4 soft lilac
    y_lt = PAL["white"][2]      # #b4b0be bright lilac
    y_hi = PAL["white"][3]      # #d0ccd4 top-left yarn crest gleam

    for x in range(6, 26):
        sag = cyl_sag(x)
        y_start = 6 + sag  # 5px tall middle drum: two broad plump 2px bands + 1px band groove
        for r in range(5):
            yy = y_start + r
            if x in (6, 25):
                put_px(img, x, yy, y_out)
                continue

            # Horizontal cylinder lighting zone across x=7..24
            if r == 2:
                # Distinct groove separating the two broad bands of lilac yarn
                if x <= 12:
                    col = y_mid if x % 2 == 0 else y_dk
                elif x <= 19:
                    col = y_dk
                else:
                    col = y_shd
            else:
                is_band_crest = r in (0, 3)
                twist = ((x + (1 if r >= 3 else 0)) % 3 == 0)
                if x == 7:
                    col = y_ch2 if is_band_crest else y_mid
                elif x <= 12:
                    if is_band_crest:
                        col = y_hi if (x in (9, 10, 11) and not twist) else y_lt
                    else:
                        col = y_ch1 if not twist else y_ch2
                elif x <= 17:
                    if is_band_crest:
                        col = y_lt if (x <= 14 and not twist) else y_ch1
                    else:
                        col = y_ch2 if not twist else y_mid
                elif x <= 21:
                    col = y_mid if is_band_crest else y_dk
                else:
                    col = y_dk if (is_band_crest and x == 22) else y_shd
            put_px(img, x, yy, col)

    # 4. Top wooden spool flange (x=4..27, visible around moss cushion + curved front bevel)
    top_flange_mask = set()
    for y in range(2, 8):
        for x in range(4, 28):
            dx = (x + 0.5 - 16.0) / 12.0
            dy = (y + 0.5 - 4.3) / 2.3
            sag = cyl_sag(x)
            if dx * dx + dy * dy <= 1.0 or (4 <= x <= 27 and 4 <= y <= 5 + sag and abs(dx) <= 0.99):
                if y <= 5 + sag:
                    top_flange_mask.add((x, y))

    for (x, y) in top_flange_mask:
        sag = cyl_sag(x)
        if is_mask_boundary(top_flange_mask, x, y, w, h) or y == 5 + sag:
            if y == 5 + sag and 7 <= x <= 24:
                # Crisp dark wood underside lip above the lilac yarn
                put_px(img, x, y, PAL["wood"][0] if x >= 17 else PAL["cedar"][0])
            else:
                put_px(img, x, y, PAL["wood"][0])
            continue

        # Top surface shoulders & front turned bevel of upper wooden flange
        if y == 4 + sag:
            if x <= 7:
                col = PAL["cedar"][4]
            elif x <= 14:
                col = PAL["cedar"][6] if x in (9, 10, 11) else PAL["cedar"][5]
            elif x <= 19:
                col = PAL["cedar"][4]
            elif x <= 23:
                col = PAL["cedar"][3]
            else:
                col = PAL["cedar"][2]
        else:
            col = PAL["cedar"][5] if x < 16 else PAL["cedar"][2]
        put_px(img, x, y, col)

    # 5. Round moss cushion on top (x=6..25, y=0..5 — 40% top-plane visibility)
    cushion_mask = set()
    for y in range(0, 6):
        for x in range(6, 26):
            dx = (x + 0.5 - 16.0) / 9.8
            dy = (y + 0.5 - 2.8) / 2.75
            if dx * dx + dy * dy <= 1.0:
                cushion_mask.add((x, y))

    # 1px cushion contact shadow on right wooden flange shoulder
    put_px(img, 25, 4, PAL["cedar"][1])
    put_px(img, 24, 5, PAL["cedar"][1])

    for (x, y) in cushion_mask:
        if is_mask_boundary(cushion_mask, x, y, w, h):
            # Organic tufted moss outline along front cushion seam
            if y >= 4 and 9 <= x <= 21 and x % 3 == 0:
                put_px(img, x, y, PAL["moss"][1])
            else:
                put_px(img, x, y, PAL["moss"][0])
            continue

        # Lush tufted moss dome shading (top-left light)
        if y == 1 and 9 <= x <= 16:
            col = PAL["moss"][5] if x <= 13 else PAL["moss"][4]
        elif y == 2 and 8 <= x <= 15:
            col = PAL["moss"][5] if x in (9, 10, 12) else PAL["moss"][4]
        elif y <= 3 and x <= 19:
            if (x * 3 + y * 2) % 5 == 0:
                col = PAL["moss"][4]
            elif (x + y) % 3 == 0:
                col = PAL["foliage"][4]
            else:
                col = PAL["moss"][3]
        elif x <= 14:
            col = PAL["moss"][3] if x % 2 == 0 else PAL["moss"][2]
        else:
            col = PAL["moss"][2] if (y <= 3 and x <= 22) else PAL["moss"][1]
        put_px(img, x, y, col)

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGBS:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-petal-pinwheel", (32, 48), draw_petal_pinwheel()),
        ("fa-walnut-writing-desk", (32, 32), draw_walnut_writing_desk()),
        ("fa-spool-footstool", (32, 16), draw_spool_footstool()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()