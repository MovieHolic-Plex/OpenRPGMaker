import math
import os
import sys
from PIL import Image

PALETTE = {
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


RAMPS = {name: [hex_to_rgb(h) + (255,) for h in shades] for name, shades in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def col(ramp, idx):
    return RAMPS[ramp][idx]


def set_px(px, w, h, x, y, rgba):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = rgba


def bresenham_points(x0, y0, x1, y1):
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


def dist_point_to_seg(px_x, px_y, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px_x - ax, px_y - ay
    seg_len2 = vx * vx + vy * vy
    if seg_len2 <= 1e-9:
        return math.hypot(wx, wy), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / seg_len2))
    proj_x = ax + t * vx
    proj_y = ay + t * vy
    return math.hypot(px_x - proj_x, px_y - proj_y), t


def pear_half_width(s):
    s_peak = 0.67
    w_neck = 2.0
    w_max = 7.35
    if s <= s_peak:
        phase = ((max(0.0, s) / s_peak) ** 1.20) * (math.pi * 0.5)
        return w_neck + (w_max - w_neck) * math.sin(phase)
    t = min(1.0, (s - s_peak) / (1.0 - s_peak))
    return w_max * math.sqrt(max(0.0, 1.0 - t * t))


def draw_desert_oud():
    W, H = 32, 48
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()

    # ------------------------------------------------------------------
    # 1. Soft opaque contact shadows on the floor (under cushion & oud)
    # ------------------------------------------------------------------
    for y in range(34, 47):
        for x in range(4, 31):
            # Shadow beneath low floor cushion
            dc_out = ((x - 18.2) / 12.2) ** 2 + ((y - 36.2) / 3.4) ** 2
            dc_in = ((x - 18.0) / 10.8) ** 2 + ((y - 35.8) / 2.5) ** 2

            # Shadow beneath foreground oud base touching floor
            do_out = ((x - 13.8) / 6.6) ** 2 + ((y - 43.2) / 2.3) ** 2
            do_in = ((x - 13.4) / 5.0) ** 2 + ((y - 43.0) / 1.6) ** 2
            do_core = ((x - 13.0) / 3.2) ** 2 + ((y - 42.7) / 1.0) ** 2

            # Connecting cast shadow under overhanging rounded wooden bowl
            db_out = ((x - 17.5) / 5.0) ** 2 + ((y - 40.2) / 2.6) ** 2
            db_in = ((x - 17.2) / 3.6) ** 2 + ((y - 40.0) / 1.8) ** 2

            if do_core <= 1.0:
                set_px(px, W, H, x, y, col("ink", 0))
            elif dc_in <= 1.0 or do_in <= 1.0 or db_in <= 1.0:
                set_px(px, W, H, x, y, col("ink", 1))
            elif (dc_out <= 1.0 and y >= 36) or do_out <= 1.0 or db_out <= 1.0:
                set_px(px, W, H, x, y, col("ink", 2))

    # ------------------------------------------------------------------
    # 2. Low 3/4-view floor cushion (pouf) behind the leaning oud
    #    Clear top plane (y ~ 22..30) above plump front bolster (y ~ 30..37)
    # ------------------------------------------------------------------
    cushion_mask = set()
    cushion_bounds = {}
    cx_c, hw_c = 17.5, 12.0
    for x in range(6, 30):
        dx = abs(x - cx_c) / hw_c
        if dx >= 1.0:
            continue
        curve_top = (1.0 - dx * dx) ** 0.55
        curve_bot = (1.0 - dx * dx) ** 0.52
        y_top = int(round(26.5 - 4.5 * curve_top))
        y_seam = int(round(26.5 + 3.8 * curve_top))
        y_bot = int(round(32.2 + 4.8 * curve_bot))
        cushion_bounds[x] = (y_top, y_seam, y_bot)
        for y in range(y_top, y_bot + 1):
            cushion_mask.add((x, y))

    for (x, y) in cushion_mask:
        y_top, y_seam, y_bot = cushion_bounds[x]
        is_outline = (
            (x - 1, y) not in cushion_mask
            or (x + 1, y) not in cushion_mask
            or (x, y - 1) not in cushion_mask
            or (x, y + 1) not in cushion_mask
        )
        if is_outline:
            set_px(px, W, H, x, y, col("teal", 0))
            continue

        if y < y_seam:
            # Cushion top plane (lit from top-left)
            c = col("teal", 3)
            if (x <= 16 and y <= y_top + 2) or (x <= 23 and y == y_top + 1):
                c = col("teal", 4)
            elif x >= 26 or y == y_seam - 1 and x >= 23:
                c = col("teal", 2)
            # Contact depression shadow where the oud leans into the pillow
            if 15 <= x <= 22 and 24 <= y <= 30:
                c = col("teal", 1) if x <= 20 else col("teal", 2)
            set_px(px, W, H, x, y, c)
        elif y == y_seam:
            # Braided gold piping cord separating top plane from front bolster
            if x <= 14:
                c = col("yellow", 4) if (x % 2 == 0) else col("yellow", 3)
            elif x <= 24:
                c = col("yellow", 3) if (x % 2 == 0) else col("yellow", 2)
            else:
                c = col("yellow", 2) if (x % 2 == 0) else col("yellow", 1)
            set_px(px, W, H, x, y, c)
        else:
            # Plump front/side bolster wall showing depth and vertical gathers
            dy_front = y - y_seam
            if dy_front <= 2:
                if x <= 14:
                    c = col("teal", 3)
                elif x <= 25:
                    c = col("teal", 2)
                else:
                    c = col("teal", 1)
            else:
                c = col("teal", 2) if x <= 12 else col("teal", 1)

            # Vertical gather pleats on visible right bolster
            if x in (23, 26) and y < y_bot - 1:
                c = col("teal", 1)
            elif x == 24 and dy_front in (1, 2):
                c = col("teal", 3)

            # Oud cast shadow on cushion front
            if 16 <= x <= 22:
                c = col("teal", 1) if x == 22 else col("teal", 0) if x <= 19 else col("teal", 1)
            set_px(px, W, H, x, y, c)

    # Tufted gold button & subtle pillow dimples on visible right top plane
    set_px(px, W, H, 24, 26, col("yellow", 4))
    set_px(px, W, H, 25, 26, col("yellow", 2))
    for dx_d, dy_d in ((-1, 0), (0, 1), (2, 0), (1, -1)):
        if (24 + dx_d, 26 + dy_d) in cushion_mask:
            set_px(px, W, H, 24 + dx_d, 26 + dy_d, col("teal", 2))

    # Left-upper golden corner tassel peeking behind oud waist
    tassel_left = [
        (5, 26, col("yellow", 0)),
        (4, 27, col("yellow", 0)),
        (5, 27, col("yellow", 4)),
        (4, 28, col("yellow", 1)),
        (5, 28, col("yellow", 3)),
        (5, 29, col("yellow", 0)),
    ]
    for tx, ty, tc in tassel_left:
        set_px(px, W, H, tx, ty, tc)

    # Right-front golden corner tassel resting near floor
    tassel_right = [
        (29, 32, col("yellow", 3)),
        (30, 32, col("yellow", 0)),
        (29, 33, col("yellow", 4)),
        (30, 33, col("yellow", 2)),
        (28, 34, col("yellow", 0)),
        (29, 34, col("yellow", 3)),
        (30, 34, col("yellow", 1)),
        (29, 35, col("yellow", 2)),
        (30, 35, col("yellow", 0)),
        (29, 36, col("yellow", 0)),
    ]
    for tx, ty, tc in tassel_right:
        set_px(px, W, H, tx, ty, tc)

    # ------------------------------------------------------------------
    # 3. Oud Geometry: 3D Gourd Wooden Back + Pear Soundboard + Short Neck + Bent Pegbox
    # ------------------------------------------------------------------
    p_top_x, p_top_y = 14.8, 17.0
    p_bot_x, p_bot_y = 9.8, 40.4
    vx_b = p_bot_x - p_top_x
    vy_b = p_bot_y - p_top_y
    body_len = math.hypot(vx_b, vy_b)
    ev_x, ev_y = vx_b / body_len, vy_b / body_len
    eu_x, eu_y = ev_y, -ev_x  # (+0.978, +0.209) right-across vector
    ez_x, ez_y = 0.74, 0.58   # 3D bowl depth projection down-right

    # Forward-splat the 3D hemispherical ribbed gourd bowl back
    bowl_mask = set()
    bowl_shell = {}
    bowl_best_cam = {}

    n_s = 220
    n_th = 160
    for i_s in range(n_s + 1):
        s = i_s / n_s
        hw = pear_half_width(s)
        rz = 1.28 * hw
        bx_c = p_top_x + s * vx_b
        by_c = p_top_y + s * vy_b
        for i_th in range(n_th + 1):
            theta = -0.35 * math.pi + (0.85 * math.pi) * (i_th / n_th)
            sin_t = math.sin(theta)
            cos_t = math.cos(theta)
            u_off = sin_t * hw * (0.94 if sin_t < 0 else 0.62)
            sb_x = bx_c + u_off * eu_x
            sb_y = by_c + u_off * eu_y
            sh_x = sb_x + (rz * cos_t) * ez_x
            sh_y = sb_y + (rz * cos_t) * ez_y

            # Fill interior thickness between soundboard plane and outer bowl shell
            steps_r = 7
            for ir in range(steps_r + 1):
                rf = ir / steps_r
                ix = int(round(sb_x + rf * (sh_x - sb_x)))
                iy = int(round(sb_y + rf * (sh_y - sb_y)))
                if 0 <= ix < W and 0 <= iy < H:
                    bowl_mask.add((ix, iy))

            # Record outer visible shell parameters (s, theta)
            ix_s = int(round(sh_x))
            iy_s = int(round(sh_y))
            if 0 <= ix_s < W and 0 <= iy_s < H:
                cam_score = 0.45 * sin_t + 0.89 * cos_t
                if cam_score > bowl_best_cam.get((ix_s, iy_s), -999.0):
                    bowl_best_cam[(ix_s, iy_s)] = cam_score
                    bowl_shell[(ix_s, iy_s)] = (s, theta)

    # Fill any 4-connected interior pinhole if present
    for y in range(15, 45):
        for x in range(3, 25):
            if (x, y) not in bowl_mask:
                if (
                    (x - 1, y) in bowl_mask
                    and (x + 1, y) in bowl_mask
                    and (x, y - 1) in bowl_mask
                    and (x, y + 1) in bowl_mask
                ):
                    bowl_mask.add((x, y))

    # Build flat tilted pear-shaped amber soundboard mask
    soundboard_mask = set()
    sb_coords = {}
    for y in range(15, 44):
        for x in range(2, 23):
            dx = x - p_top_x
            dy = y - p_top_y
            s = (dx * ev_x + dy * ev_y) / body_len
            u = dx * eu_x + dy * eu_y
            if -0.01 <= s <= 1.0:
                hw = pear_half_width(max(0.0, s))
                u_left = -hw * 0.94
                u_right = hw * 0.62
                if u_left <= u <= u_right:
                    soundboard_mask.add((x, y))
                    sb_coords[(x, y)] = (s, u, u_left, u_right)

    # Build short neck mask (from upper pear shoulder up to nut)
    p_nut_x = p_top_x - 9.6 * ev_x  # ~16.81
    p_nut_y = p_top_y - 9.6 * ev_y  # ~7.61
    neck_mask = set()
    neck_coords = {}
    for y in range(6, 20):
        for x in range(12, 21):
            dx = x - p_top_x
            dy = y - p_top_y
            # t_n = 0 at body joint, 1 at nut
            t_n = -(dx * ev_x + dy * ev_y) / 9.6
            u = dx * eu_x + dy * eu_y
            if -0.10 <= t_n <= 1.03:
                tn_c = max(0.0, min(1.0, t_n))
                u_min = -1.85 + 0.30 * tn_c
                u_max = 2.45 - 0.35 * tn_c
                if u_min <= u <= u_max:
                    neck_mask.add((x, y))
                    neck_coords[(x, y)] = (t_n, u, u_min, u_max)

    # Build sharply bent pegbox mask (bends backward down-right at ~72 deg)
    peg_ax, peg_ay = p_nut_x + 0.4, p_nut_y - 0.3  # ~(17.2, 7.3)
    peg_bx, peg_by = 25.8, 12.1
    pdx, pdy = peg_bx - peg_ax, peg_by - peg_ay
    plen = math.hypot(pdx, pdy)
    pn_x, pn_y = pdy / plen, -pdx / plen  # upward-right normal to pegbox

    pegbox_mask = set()
    pegbox_coords = {}
    for y in range(5, 16):
        for x in range(16, 29):
            d, t_p = dist_point_to_seg(x, y, peg_ax, peg_ay, peg_bx, peg_by)
            half_th = 1.80 - 0.42 * t_p
            if d <= half_th:
                # Signed perpendicular offset (+ = upper-right lit side, - = lower-left side)
                proj_x = peg_ax + t_p * pdx
                proj_y = peg_ay + t_p * pdy
                signed_n = (x - proj_x) * pn_x + (y - proj_y) * pn_y
                pegbox_mask.add((x, y))
                pegbox_coords[(x, y)] = (t_p, signed_n, half_th)

    oud_mask = bowl_mask | soundboard_mask | neck_mask | pegbox_mask

    # ------------------------------------------------------------------
    # 4. Shade Oud Interior Regions
    # ------------------------------------------------------------------
    # 4a. Round ribbed wooden bowl back (chestnut / mahogany staves)
    for (x, y) in bowl_mask:
        if (x, y) in bowl_shell:
            s, theta = bowl_shell[(x, y)]
        else:
            dx = x - p_top_x
            dy = y - p_top_y
            s = max(0.0, min(1.0, (dx * ev_x + dy * ev_y) / body_len))
            theta = 0.25 * math.pi

        # 9 curved longitudinal wooden ribs converging toward heel and bottom clasp
        rib_pos = (theta + 0.35 * math.pi) / (0.85 * math.pi) * 8.0
        rib_idx = int(math.floor(rib_pos))
        rib_frac = rib_pos - rib_idx

        # Lighting across the 3D gourd back (darker toward lower-right & outer keel)
        shade_val = 0.68 - 0.38 * s - 0.22 * math.cos(theta - 0.35)
        if s > 0.91:
            # Decorative dark/warm wooden bottom end-clasp where ribs meet
            c = col("wood", 2) if s < 0.96 else col("wood", 1)
        elif rib_frac < 0.16:
            # Fine dark seam line between curved wooden staves
            c = col("wood", 2) if shade_val > 0.38 else col("wood", 1)
        else:
            warm_rib = (rib_idx % 2 == 0)
            if shade_val > 0.46:
                c = col("floorwood", 3) if warm_rib else col("wood", 4)
            elif shade_val > 0.31:
                c = col("wood", 3) if warm_rib else col("floorwood", 1)
            elif shade_val > 0.18:
                c = col("wood", 2)
            else:
                c = col("wood", 1)
        set_px(px, W, H, x, y, c)

    # 4b. Pear-shaped amber soundboard (spruce/amber top-front plane)
    sh_cx, sh_cy = 11.7, 27.1  # Broad round sound hole center
    sh_rx, sh_ry = 2.45, 2.65

    for (x, y) in soundboard_mask:
        s, u, u_left, u_right = sb_coords[(x, y)]
        u_norm = (u - u_left) / max(1e-5, (u_right - u_left))  # 0 left, 1 right

        # Internal binding seam where soundboard meets the rounded wooden bowl
        is_right_Or_bot_rim = (
            (x + 1, y) in bowl_mask and (x + 1, y) not in soundboard_mask
        ) or (
            (x, y + 1) in bowl_mask and (x, y + 1) not in soundboard_mask
        )

        if is_right_Or_bot_rim:
            set_px(px, W, H, x, y, col("floorwood", 0))
            continue

        # Top-left light gradient across the amber pear soundboard
        light_score = (1.0 - 0.62 * u_norm) * (1.0 - 0.45 * s)
        if u_norm < 0.16 and 0.18 <= s <= 0.76:
            c = col("orange", 5)  # Warm top-left rim gleam
        elif light_score > 0.66:
            c = col("orange", 4)
        elif light_score > 0.46:
            # Subtle spruce wood grain streak along body axis
            grain = int(round(u * 1.5)) % 3 == 0
            c = col("orange", 3) if not grain else col("floorwood", 4)
        elif light_score > 0.32:
            c = col("orange", 2)
        else:
            c = col("floorwood", 2)

        # Broad round sound hole + carved cream/gold rosette ring
        d_hole = math.sqrt(((x - sh_cx) / sh_rx) ** 2 + ((y - sh_cy) / sh_ry) ** 2)
        if d_hole <= 0.98:
            # Deep interior bowl cavity visible through round sound hole
            if x >= sh_cx + 0.6 and y >= sh_cy + 0.6:
                c = col("darkwood", 1)
            else:
                c = col("darkwood", 0)
        elif d_hole <= 1.38:
            # Inlaid rosette filigree ring
            if (x + y) % 2 == 0:
                c = col("cream", 4) if (x <= sh_cx) else col("yellow", 3)
            else:
                c = col("yellow", 3) if (y <= sh_cy) else col("floorwood", 3)

        # Dark ebony bridge across the lower belly (around s = 0.77)
        if 0.74 <= s <= 0.81 and -3.6 <= u <= 2.7:
            if s <= 0.775 and -3.1 <= u <= 2.3:
                c = col("darkwood", 3) if u < 0 else col("darkwood", 2)
            else:
                c = col("darkwood", 1)
        elif 0.81 < s <= 0.845 and -3.2 <= u <= 2.8:
            # Crisp 1px contact shadow under bridge
            c = col("orange", 1)

        set_px(px, W, H, x, y, c)

    # 4c. Short neck (dark fretless fingerboard plane + warm wooden neck side)
    for (x, y) in neck_mask:
        t_n, u, u_min, u_max = neck_coords[(x, y)]
        u_split = 0.85 - 0.15 * max(0.0, min(1.0, t_n))
        if t_n >= 0.88 and u <= u_split + 0.4:
            # Bone / ivory nut at the sharp bend
            c = col("cream", 5) if u < 0.2 else col("cream", 3)
        elif u <= u_split:
            # Fretless ebony fingerboard (top-left plane)
            c = col("darkwood", 3) if u < -0.5 else col("darkwood", 1)
        else:
            # Rounded wooden neck back/side (right depth plane)
            c = col("floorwood", 3) if t_n > 0.35 else col("wood", 3)
        set_px(px, W, H, x, y, c)

    # 4d. Sharply bent pegbox (slotted wooden headstock angling backward)
    for (x, y) in pegbox_mask:
        if (x, y) in neck_mask and neck_coords[(x, y)][0] >= 0.85:
            continue  # Keep ivory nut crisp at the joint
        t_p, signed_n, half_th = pegbox_coords[(x, y)]
        if abs(signed_n) <= 0.38 and 0.15 <= t_p <= 0.82:
            # Hollow dark pegbox slot trough
            c = col("darkwood", 1)
        elif signed_n > 0.15:
            # Lit upper edge of bent pegbox
            c = col("floorwood", 4) if t_p < 0.6 else col("floorwood", 3)
        else:
            # Shaded lower side of bent pegbox
            c = col("wood", 3) if t_p < 0.5 else col("wood", 2)
        set_px(px, W, H, x, y, c)

    # 4e. Crisp string courses from nut over dark sound hole down to bridge
    str1 = bresenham_points(16, 8, 9, 34)
    str2 = bresenham_points(17, 8, 12, 35)

    for sx, sy in str1:
        if (sx, sy) in oud_mask:
            d_hole = math.sqrt(((sx - sh_cx) / sh_rx) ** 2 + ((sy - sh_cy) / sh_ry) ** 2)
            if d_hole <= 0.98:
                set_px(px, W, H, sx, sy, col("straw", 2))
            elif sy <= 17:
                set_px(px, W, H, sx, sy, col("cream", 5))
            else:
                set_px(px, W, H, sx, sy, col("cream", 4))

    for sx, sy in str2:
        if (sx, sy) in oud_mask:
            d_hole = math.sqrt(((sx - sh_cx) / sh_rx) ** 2 + ((sy - sh_cy) / sh_ry) ** 2)
            if d_hole <= 0.98:
                set_px(px, W, H, sx, sy, col("wood", 4))
            elif sy <= 17:
                set_px(px, W, H, sx, sy, col("cream", 3))
            else:
                set_px(px, W, H, sx, sy, col("straw", 3))

    # 4f. Unified 1px material-darkest outer outline around entire oud silhouette
    for (x, y) in oud_mask:
        is_border = (
            (x - 1, y) not in oud_mask
            or (x + 1, y) not in oud_mask
            or (x, y - 1) not in oud_mask
            or (x, y + 1) not in oud_mask
        )
        if is_border:
            if (x, y) in neck_mask and neck_coords[(x, y)][1] < 0:
                set_px(px, W, H, x, y, col("darkwood", 0))
            else:
                set_px(px, W, H, x, y, col("wood", 0))

    # 4g. Four wooden tuning pegs protruding cleanly from the bent pegbox
    # Upper two pegs (x = 21 and x = 25, separated cleanly)
    upper_pegs = [
        # Peg 1
        ((21, 6), col("cedar", 2)),
        ((21, 5), col("cedar", 5)),
        ((20, 5), col("wood", 0)),
        ((21, 4), col("wood", 0)),
        ((22, 5), col("wood", 0)),
        ((22, 6), col("wood", 0)),
        # Peg 2
        ((25, 8), col("cedar", 2)),
        ((25, 7), col("cedar", 5)),
        ((24, 7), col("wood", 0)),
        ((25, 6), col("wood", 0)),
        ((26, 7), col("wood", 0)),
        ((26, 8), col("wood", 0)),
    ]
    # Lower two pegs (x = 21 and x = 25, clear of neck)
    lower_pegs = [
        # Peg 3
        ((21, 11), col("cedar", 3)),
        ((20, 11), col("wood", 0)),
        ((21, 12), col("wood", 0)),
        ((22, 11), col("wood", 0)),
        # Peg 4
        ((25, 13), col("cedar", 3)),
        ((24, 13), col("wood", 0)),
        ((25, 14), col("wood", 0)),
        ((26, 13), col("wood", 0)),
    ]
    for (qx, qy), qc in upper_pegs + lower_pegs:
        if (qx, qy) not in oud_mask:
            set_px(px, W, H, qx, qy, qc)
        elif qc != col("wood", 0):
            set_px(px, W, H, qx, qy, qc)

    return img


def validate_sprite(img, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"Expected size {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_desert_oud()
    validate_sprite(sprite, 32, 48)
    sprite.save(os.path.join(out_dir, "fa-desert-oud.png"))


if __name__ == "__main__":
    main()