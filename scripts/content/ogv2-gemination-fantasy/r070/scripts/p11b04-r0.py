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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def box2(dx, dy):
    ox = max(dx, 0.0)
    oy = max(dy, 0.0)
    return math.hypot(ox, oy) + min(max(dx, dy), 0.0)


def clamp(val, lo, hi):
    return lo if val < lo else (hi if val > hi else val)


def tub_radius(v):
    return 8.95 + 0.095 * max(0.0, v - 1.8)


def rim_height_deg(adeg):
    if adeg <= 74.0:
        t = adeg / 74.0
        c = max(0.0, math.cos(0.5 * math.pi * t))
        return 10.55 + 6.95 * (c ** 1.42)
    if adeg <= 128.0:
        t = (adeg - 74.0) / 54.0
        return 10.55 - 0.70 * t
    if adeg <= 143.0:
        t = (adeg - 128.0) / 15.0
        s = t * t * (3.0 - 2.0 * t)
        return 9.85 - 5.10 * s
    return 4.75


# Precompute 3D curve samples for the top braided backrest + armrest rail
RIM_CURVE = []
for deg_i in range(-130, 131, 3):
    ar = math.radians(deg_i)
    vh = rim_height_deg(abs(deg_i))
    rr = tub_radius(vh) + 0.14
    RIM_CURVE.append((rr * math.sin(ar), vh, -rr * math.cos(ar)))

LEG_ANGLES = [math.radians(-52.0), math.radians(-131.0), math.radians(131.0), math.radians(52.0)]
ARM_POST_ANGLES = [math.radians(-131.0), math.radians(131.0)]

# Bagel torus parameters in chair-local coordinates (u, v, w)
BAGEL_U = 0.05
BAGEL_V = 7.05
BAGEL_W = 1.38
BAGEL_RM = 5.32
BAGEL_RH = 3.22
BAGEL_RV = 2.52


def sdf_bagel_only(u, v, w):
    du = u - BAGEL_U
    dw = w - BAGEL_W
    dv = v - BAGEL_V
    rho = math.hypot(du, dw)
    qx = (rho - BAGEL_RM) / BAGEL_RH
    qy = dv / BAGEL_RV
    return (math.hypot(qx, qy) - 1.0) * 2.25


def eval_scene(u, v, w):
    rho0 = math.hypot(u, w)
    alpha = math.atan2(u, -w)
    adeg = abs(math.degrees(alpha))

    # 1. Wicker tub wall
    rm = tub_radius(v)
    hr = rim_height_deg(adeg)
    d_rw = abs(rho0 - rm) - 0.96
    d_vw = max(1.8 - v, v - hr)
    d_wall = box2(d_rw, d_vw)

    best_d = d_wall
    best_part = "wall"

    # 2. Solid lower seat deck inside tub (forms dark central hollow under bagel hole)
    d_rdeck = rho0 - rm
    d_vdeck = max(1.8 - v, v - 4.78)
    d_deck = box2(d_rdeck, d_vdeck)
    if d_deck < best_d:
        best_d = d_deck
        rho_b = math.hypot(u - BAGEL_U, w - BAGEL_W)
        best_part = "hollow" if (rho_b < 3.4 and v > 4.2) else "wall"

    # 3. Top braided rim along curved back and both armrests
    if v > 7.8 and rho0 > 5.5:
        idx_est = int(round((math.degrees(alpha) + 130.0) / 3.0))
        idx_est = int(clamp(idx_est, 0, len(RIM_CURVE) - 1))
        lo_i = max(0, idx_est - 4)
        hi_i = min(len(RIM_CURVE) - 1, idx_est + 4)
        min_sq = 1e9
        for i in range(lo_i, hi_i + 1):
            cx, cy, cz = RIM_CURVE[i]
            dsq = (u - cx) ** 2 + (v - cy) ** 2 + (w - cz) ** 2
            if dsq < min_sq:
                min_sq = dsq
        d_top_rim = math.sqrt(min_sq) - 1.22
        if d_top_rim < best_d:
            best_d = d_top_rim
            best_part = "rim"

    # 4. Rolled front armrest scrolls & front vertical braided arm posts
    for ap in ARM_POST_ANGLES:
        sa = math.sin(ap)
        ca = -math.cos(ap)
        # Rolled front scroll knuckle
        r_sc = tub_radius(8.9) + 0.48
        su = r_sc * sa
        sw = r_sc * ca
        sv = 8.95
        d_scroll = math.sqrt(((u - su) * 0.92) ** 2 + (v - sv) ** 2 + ((w - sw) * 0.92) ** 2) - 1.56
        if d_scroll < best_d:
            best_d = d_scroll
            best_part = "scroll"

        # Vertical braided arm post down to base
        r_po = tub_radius(clamp(v, 2.0, 8.8)) + 0.18
        pu = r_po * sa
        pw = r_po * ca
        d_rad_p = math.hypot(u - pu, w - pw) - 1.04
        d_ver_p = max(2.0 - v, v - 8.9)
        d_post = box2(d_rad_p, d_ver_p)
        if d_post < best_d:
            best_d = d_post
            best_part = "post"

    # 5. Front seat lip braid & bottom skirt trim braid
    if adeg >= 129.0:
        r_fa = tub_radius(4.75) + 0.14
        d_fa = math.hypot(rho0 - r_fa, v - 4.75) - 0.72
        if d_fa < best_d:
            best_d = d_fa
            best_part = "rim"

    r_bot = tub_radius(2.05) + 0.16
    d_bot = math.hypot(rho0 - r_bot, v - 2.05) - 0.76
    if d_bot < best_d:
        best_d = d_bot
        best_part = "rim"

    # 6. Short sturdy wicker/wood feet
    if v < 3.0:
        r_leg_pos = tub_radius(2.0) - 0.08
        for la in LEG_ANGLES:
            lu = r_leg_pos * math.sin(la)
            lw = -r_leg_pos * math.cos(la)
            rad_l = 1.12 + 0.12 * clamp(v, 0.0, 2.3)
            d_rl = math.hypot(u - lu, w - lw) - rad_l
            d_vl = max(0.0 - v, v - 2.35)
            d_leg = box2(d_rl, d_vl)
            if d_leg < best_d:
                best_d = d_leg
                best_part = "leg"

    # 7. Thick golden bagel seat cushion
    d_bagel = sdf_bagel_only(u, v, w)
    if d_bagel < best_d:
        best_d = d_bagel
        best_part = "bagel"

    return best_d, best_part


def scene_sdf(u, v, w):
    return eval_scene(u, v, w)[0]


def draw_bagel_basket_chair():
    random.seed(42)
    w_img, h_img = 32, 32
    img = Image.new("RGBA", (w_img, h_img), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Orthographic 3/4 top-down camera angled ~24 deg so armchair faces front-right
    yaw = math.radians(24.0)
    pitch = math.radians(36.0)
    cyaw, syaw = math.cos(yaw), math.sin(yaw)
    cpit, spit = math.cos(pitch), math.sin(pitch)

    cx_scr = 15.45
    cy_scr = 22.85

    def ray_to_local(px, py, t):
        x_w = px - cx_scr
        s_w = py - cy_scr
        y_w = -s_w * cpit + t * spit
        z_w = s_w * spit + t * cpit
        u = x_w * cyaw - z_w * syaw
        w = x_w * syaw + z_w * cyaw
        v = y_w
        return u, v, w, x_w, y_w, z_w

    def local_normal_to_world(nu, nv, nw):
        nx = nu * cyaw + nw * syaw
        nz = -nu * syaw + nw * cyaw
        ny = nv
        ln = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
        return nx / ln, ny / ln, nz / ln

    # Top-left-front directional light
    lx, ly, lz = -0.62, 0.65, 0.44
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ll, ly / ll, lz / ll

    part_grid = [["none"] * w_img for _ in range(h_img)]
    mat_grid = [["none"] * w_img for _ in range(h_img)]
    depth_grid = [[-999.0] * w_img for _ in range(h_img)]
    pos_grid = [[None] * w_img for _ in range(h_img)]
    color_grid = [[(0, 0, 0, 0)] * w_img for _ in range(h_img)]

    wood_ramp = PAL["wood"]
    cedar_ramp = PAL["cedar"]
    orange_ramp = PAL["orange"]
    cream_ramp = PAL["cream"]
    asphalt_ramp = PAL["asphalt"]

    for py in range(h_img):
        for px in range(w_img):
            t = 26.0
            t_prev = t
            hit = False
            while t >= -20.0:
                u, v, w, _, _, _ = ray_to_local(px, py, t)
                if -15.0 <= u <= 15.0 and -1.0 <= v <= 21.0 and -15.0 <= w <= 15.0:
                    d = scene_sdf(u, v, w)
                    if d <= 0.0:
                        # Refine intersection with bisection
                        a_t, b_t = t, t_prev
                        for _ in range(8):
                            m_t = 0.5 * (a_t + b_t)
                            mu, mv, mw, _, _, _ = ray_to_local(px, py, m_t)
                            if scene_sdf(mu, mv, mw) <= 0.0:
                                a_t = m_t
                            else:
                                b_t = m_t
                        t_hit = 0.5 * (a_t + b_t)
                        hit = True
                        break
                    step = max(0.16, min(0.65, d * 0.65))
                else:
                    step = 0.45
                t_prev = t
                t -= step

            if not hit:
                continue

            u, v, w, _, _, _ = ray_to_local(px, py, t_hit)
            _, part = eval_scene(u, v, w)

            # Central-difference 3D surface normal
            eps = 0.08
            if part == "bagel":
                nu = sdf_bagel_only(u + eps, v, w) - sdf_bagel_only(u - eps, v, w)
                nv = sdf_bagel_only(u, v + eps, w) - sdf_bagel_only(u, v - eps, w)
                nw = sdf_bagel_only(u, v, w + eps) - sdf_bagel_only(u, v, w - eps)
            else:
                nu = scene_sdf(u + eps, v, w) - scene_sdf(u - eps, v, w)
                nv = scene_sdf(u, v + eps, w) - scene_sdf(u, v - eps, w)
                nw = scene_sdf(u, v, w + eps) - scene_sdf(u, v, w - eps)
            nx, ny, nz = local_normal_to_world(nu, nv, nw)
            ndotl = nx * lx + ny * ly + nz * lz

            part_grid[py][px] = part
            depth_grid[py][px] = t_hit
            pos_grid[py][px] = (u, v, w)

            if part == "bagel":
                mat_grid[py][px] = "bagel"
                du = u - BAGEL_U
                dw = w - BAGEL_W
                rho_b = math.hypot(du, dw)

                # Inner ring slopes shade deeper toward the central hollow
                hole_ao = 0.0
                if rho_b < BAGEL_RM - 0.4:
                    hole_ao = clamp((BAGEL_RM - 0.4 - rho_b) / 2.6, 0.0, 1.0) * 0.42

                shade_val = 0.50 + 0.54 * ndotl - hole_ao
                # Glossy baked highlight on top-left dough crest
                if ndotl > 0.72 and rho_b > BAGEL_RM - 1.2 and v > BAGEL_V + 0.8:
                    rgb = orange_ramp[5]
                elif shade_val > 0.72:
                    rgb = orange_ramp[4]
                elif shade_val > 0.48:
                    rgb = orange_ramp[3]
                elif shade_val > 0.27:
                    rgb = orange_ramp[2]
                else:
                    rgb = orange_ramp[1]
                color_grid[py][px] = (rgb[0], rgb[1], rgb[2], 255)

            elif part == "hollow":
                mat_grid[py][px] = "hollow"
                rho_b = math.hypot(u - BAGEL_U, w - BAGEL_W)
                rgb = wood_ramp[0] if rho_b < 1.55 else wood_ramp[1]
                color_grid[py][px] = (rgb[0], rgb[1], rgb[2], 255)

            else:
                mat_grid[py][px] = "wicker"
                rho0 = math.hypot(u, w)
                alpha = math.atan2(u, -w)
                rm = tub_radius(v)

                # Ambient occlusion inside seat pocket near bagel and under front bagel lip
                d_to_bagel = sdf_bagel_only(u, v, w)
                ao = 0.0
                if rho0 < rm and v < 10.6:
                    ao += 0.22
                if d_to_bagel < 1.65:
                    ao += (1.65 - d_to_bagel) * 0.24
                if abs(math.degrees(alpha)) > 132.0 and v < 4.9 and w > 6.5:
                    ao += 0.16

                base_idx = 3.1 + 2.55 * ndotl - ao * 2.8

                # Structured rattan basket weave vs braided rim wrap texture
                if part in ("rim", "scroll", "post"):
                    arc = alpha * 10.5 + v * 1.35
                    braid = math.sin(arc * 2.3)
                    idx_f = base_idx + 0.65 * braid
                elif part == "leg":
                    idx_f = base_idx - 0.6 + 0.35 * math.sin(v * 3.8)
                else:
                    row = int(math.floor(v * 0.88))
                    v_frac = (v * 0.88) - row
                    stagger = 1.57 if (row % 2 != 0) else 0.0
                    weave_c = math.sin(alpha * 16.0 + stagger)
                    if v_frac < 0.26:
                        idx_f = base_idx - 0.95
                    elif weave_c > 0.15:
                        idx_f = base_idx + 0.60
                    elif weave_c < -0.25:
                        idx_f = base_idx - 0.70
                    else:
                        idx_f = base_idx

                if part in ("rim", "scroll") and idx_f >= 6.25 and ndotl > 0.66:
                    rgb = cedar_ramp[5]
                else:
                    w_idx = int(round(clamp(idx_f, 1.0, 6.0)))
                    rgb = wood_ramp[w_idx]
                color_grid[py][px] = (rgb[0], rgb[1], rgb[2], 255)

    # Clean single-pixel silhouette spurs (<= 1 orthogonal opaque neighbor)
    for py in range(h_img):
        for px in range(w_img):
            if mat_grid[py][px] == "none":
                continue
            nbrs = 0
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = px + dx, py + dy
                if 0 <= nx < w_img and 0 <= ny < h_img and mat_grid[ny][nx] != "none":
                    nbrs += 1
            if nbrs <= 1:
                mat_grid[py][px] = "none"
                part_grid[py][px] = "none"
                color_grid[py][px] = (0, 0, 0, 0)

    # Apply material-matched dark outlines:
    # 1) Outer 4-connected silhouette outline in each material's [0] darkest shade
    # 2) Foreground wicker armrest overlapping bagel in wood[0]
    # 3) Overhanging front bottom edge of bagel over wicker apron in orange[0]
    outline_overrides = {}
    for py in range(h_img):
        for px in range(w_img):
            mat = mat_grid[py][px]
            if mat == "none":
                continue
            part = part_grid[py][px]
            is_outer = False
            overlaps_bagel = False
            overhangs_apron = False

            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = px + dx, py + dy
                if not (0 <= nx < w_img and 0 <= ny < h_img) or mat_grid[ny][nx] == "none":
                    is_outer = True
                else:
                    nmat = mat_grid[ny][nx]
                    if mat == "wicker" and part in ("rim", "scroll", "post") and nmat == "bagel":
                        if depth_grid[py][px] > depth_grid[ny][nx] + 1.1:
                            overlaps_bagel = True

            if mat == "bagel" and py + 1 < h_img and mat_grid[py + 1][px] == "wicker":
                if depth_grid[py][px] > depth_grid[py + 1][px] + 0.7:
                    overhangs_apron = True

            if is_outer:
                rgb = orange_ramp[0] if mat == "bagel" else wood_ramp[0]
                outline_overrides[(px, py)] = (rgb[0], rgb[1], rgb[2], 255)
            elif overlaps_bagel:
                rgb = wood_ramp[0]
                outline_overrides[(px, py)] = (rgb[0], rgb[1], rgb[2], 255)
            elif overhangs_apron:
                rgb = orange_ramp[0]
                outline_overrides[(px, py)] = (rgb[0], rgb[1], rgb[2], 255)

    for (px, py), rgba in outline_overrides.items():
        color_grid[py][px] = rgba

    # Ensure the foreshortened central bagel hollow has crisp horizontal dough-pinch corners
    # (wide shallow crescent, never round like an eyeball)
    hollow_pts = [
        (px, py)
        for py in range(h_img)
        for px in range(w_img)
        if mat_grid[py][px] == "hollow"
    ]
    if hollow_pts:
        min_hx = min(p[0] for p in hollow_pts)
        max_hx = max(p[0] for p in hollow_pts)
        mid_hy = max(p[1] for p in hollow_pts)
        for pinch_x in (min_hx - 1, max_hx + 1):
            if 0 <= pinch_x < w_img and mat_grid[mid_hy][pinch_x] == "bagel":
                if (pinch_x, mid_hy) not in outline_overrides:
                    rgb = orange_ramp[0]
                    color_grid[mid_hy][pinch_x] = (rgb[0], rgb[1], rgb[2], 255)

    # Hand-curated toasted sesame seeds on the outer golden bagel ring
    # Kept strictly away from outlines and >= 2.6px away from the central hollow
    seed_candidates = [
        (-4.2, -3.5),
        (1.6, -4.6),
        (4.8, -2.2),
        (-5.8, 0.8),
        (-2.8, 4.6),
        (1.2, 5.3),
        (4.9, 3.2),
    ]
    placed_seeds = []
    for su, sw in seed_candidates:
        best_px = None
        best_dist = 999.0
        for py in range(h_img):
            for px in range(w_img):
                if mat_grid[py][px] != "bagel" or (px, py) in outline_overrides:
                    continue
                # Keep interior margin away from bagel silhouette/overlaps
                ok_interior = True
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = px + dx, py + dy
                    if not (0 <= nx < w_img and 0 <= ny < h_img) or mat_grid[ny][nx] != "bagel":
                        ok_interior = False
                        break
                if not ok_interior:
                    continue
                # Keep well clear of central hollow
                near_hollow = False
                for hx, hy in hollow_pts:
                    if math.hypot(px - hx, py - hy) < 2.6:
                        near_hollow = True
                        break
                if near_hollow:
                    continue
                u, v, w = pos_grid[py][px]
                if v < BAGEL_V + 0.3:
                    continue
                d_cand = math.hypot((u - BAGEL_U) - su, (w - BAGEL_W) - sw)
                if d_cand < best_dist:
                    best_dist = d_cand
                    best_px = (px, py)
        if best_px is not None and best_dist < 2.2:
            if all(abs(best_px[0] - sx) + abs(best_px[1] - sy) >= 3 for sx, sy in placed_seeds):
                placed_seeds.append(best_px)
                cur_rgb = color_grid[best_px[1]][best_px[0]][:3]
                seed_rgb = cream_ramp[5] if cur_rgb in (orange_ramp[4], orange_ramp[5]) else cream_ramp[4]
                color_grid[best_px[1]][best_px[0]] = (seed_rgb[0], seed_rgb[1], seed_rgb[2], 255)

    # Render opaque ground contact shadow under chair footprint (v = 0 plane)
    for py in range(h_img):
        for px in range(w_img):
            if mat_grid[py][px] != "none":
                continue
            # Intersect ray with floor plane Y = 0 -> -s_w * cpit + t * spit = 0
            s_w = py - (cy_scr + 0.45)
            t_floor = (s_w * cpit) / spit
            x_w = px - (cx_scr + 0.55)
            z_w = s_w * spit + t_floor * cpit
            u_f = x_w * cyaw - z_w * syaw
            w_f = x_w * syaw + z_w * cyaw
            r_norm = math.hypot(u_f / 10.3, (w_f - 0.35) / 10.1)
            if r_norm < 0.84:
                rgb = asphalt_ramp[0]
                draw.point((px, py), fill=(rgb[0], rgb[1], rgb[2], 255))
            elif r_norm < 1.00:
                rgb = asphalt_ramp[1]
                draw.point((px, py), fill=(rgb[0], rgb[1], rgb[2], 255))

    # Commit chair and bagel cushion pixels
    for py in range(h_img):
        for px in range(w_img):
            if mat_grid[py][px] != "none":
                draw.point((px, py), fill=color_grid[py][px])

    return img


def verify_sprite(img, expected_size):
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
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_bagel_basket_chair()
    verify_sprite(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-bagel-basket-chair.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()