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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def apply_layer(img, layer, outline_rgba, merge_mask=None):
    """Composite a material dict {(x,y): rgba} onto img, outlining its 4-boundary with outline_rgba."""
    w, h = img.size
    for (x, y), col in layer.items():
        if not (0 <= x < w and 0 <= y < h):
            continue
        is_border = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < w and 0 <= ny < h):
                is_border = True
                break
            if (nx, ny) not in layer:
                if merge_mask is not None and (nx, ny) in merge_mask:
                    continue
                is_border = True
                break
        img.putpixel((x, y), outline_rgba if is_border else col)


def dist_point_to_seg(px, py, x1, y1, x2, y2):
    vx, vy = x2 - x1, y2 - y1
    wx, wy = px - x1, py - y1
    l2 = vx * vx + vy * vy
    if l2 == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    projx, projy = x1 + t * vx, y1 + t * vy
    return math.hypot(px - projx, py - projy)


def draw_coopers_cask_cradle():
    """
    fa-coopers-cask-cradle (32x32):
    Honey-colored barrel staves stand in a single iron foot hoop, flaring like
    a tulip around the wide open top with a deep split down the front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fw = PAL["floorwood"]
    dw = PAL["darkwood"]
    yl = PAL["yellow"]
    st = PAL["steel"]
    asp = PAL["asphalt"]

    cx = 15.5

    # 1. Soft opaque contact shadow under the cradle base
    for y in range(25, 31):
        for x in range(6, 26):
            d = ((x - cx) / 8.8) ** 2 + ((y - 28.0) / 2.4) ** 2
            if d <= 0.72:
                put_px(img, x, y, asp[0])
            elif d <= 1.0:
                put_px(img, x, y, asp[1])

    def tulip_geom(t):
        # t=0.0 is stave foot bottom, t=1.0 is flared tulip top rim
        yc = 26.2 - 18.2 * t
        rx = 7.0 + 2.4 * t + 0.5 * math.sin(math.pi * t) + 4.0 * (t ** 2.8)
        ry = 0.38 * rx
        return yc, rx, ry

    # 2. Back half of staves & deep hollow interior (phi in [-pi, 0])
    back_layer = {}
    # Interior recessed floor / shadow cavity at base of staves
    yc0, rx0, ry0 = tulip_geom(0.20)
    for y in range(18, 27):
        for x in range(7, 25):
            d = ((x - cx) / (rx0 * 0.92)) ** 2 + ((y - yc0) / (ry0 * 0.95)) ** 2
            if d <= 1.0:
                back_layer[(x, y)] = dw[0] if d < 0.55 else dw[1]

    n_back_staves = 7
    steps_t = 220
    steps_s = 36
    for si in range(n_back_staves):
        phi0 = -math.pi + (si / n_back_staves) * math.pi
        phi1 = -math.pi + ((si + 1) / n_back_staves) * math.pi
        for is_step in range(steps_s + 1):
            s_loc = is_step / steps_s
            phi = phi0 + s_loc * (phi1 - phi0)
            t_top = 0.965 + 0.035 * math.sin(math.pi * s_loc)
            is_seam = (s_loc < 0.07 or s_loc > 0.93) and (0 < si < n_back_staves)
            for it in range(int(0.16 * steps_t), int(t_top * steps_t) + 1):
                t = it / steps_t
                yc, rx, ry = tulip_geom(t)
                # Inner face & top rim thickness
                for r_mul in (0.90, 0.95, 1.00):
                    px_x = int(round(cx + rx * r_mul * math.cos(phi)))
                    px_y = int(round(yc + ry * r_mul * math.sin(phi)))
                    if not (0 <= px_x < 32 and 0 <= px_y < 32):
                        continue
                    # Determine interior shading: top-left light enters open top and illuminates inner right wall
                    if t >= t_top - 0.055 and r_mul >= 0.94:
                        # Top rim thickness bevel of back staves
                        if is_seam:
                            col = fw[1]
                        elif phi < -1.9:
                            col = yl[4]
                        elif phi < -0.9:
                            col = fw[5]
                        else:
                            col = fw[4]
                    else:
                        if is_seam:
                            col = fw[0] if t > 0.38 else dw[0]
                        else:
                            # Inner curve shading
                            rightness = (phi + math.pi) / math.pi  # 0 on left, 1 on right
                            depth_lit = t * 0.72 + rightness * 0.42
                            if t < 0.30:
                                col = dw[0]
                            elif t < 0.42:
                                col = dw[1] if rightness < 0.55 else fw[0]
                            elif depth_lit < 0.62:
                                col = fw[1]
                            elif depth_lit < 0.84:
                                col = fw[2]
                            elif depth_lit < 1.02:
                                col = fw[3]
                            else:
                                col = fw[4]
                    back_layer[(px_x, px_y)] = col

    apply_layer(img, back_layer, fw[0])

    # 3. Front half of staves with deep split down the front center (phi around pi/2)
    # 3 staves on front-right [0 .. pi/2 - split], 3 staves on front-left [pi/2 + split .. pi]
    front_layer = {}
    rim_highlights = {}
    split_edge_lit = {}

    def split_half_angle(t):
        if t <= 0.17:
            return 0.025
        u = (t - 0.17) / 0.83
        return 0.035 + 0.245 * (u ** 0.88)

    for side in ("right", "left"):
        n_side = 3
        for si in range(n_side):
            for is_step in range(steps_s + 1):
                s_loc = is_step / steps_s
                t_top = 0.965 + 0.035 * math.sin(math.pi * s_loc)
                is_inner_seam = (s_loc < 0.08 and si > 0) or (s_loc > 0.92 and si < n_side - 1)
                is_bevel_next_to_seam = (0.08 <= s_loc < 0.17 and si > 0)
                for it in range(0, int(t_top * steps_t) + 1):
                    t = it / steps_t
                    yc, rx, ry = tulip_geom(t)
                    sh = split_half_angle(t)
                    if side == "right":
                        span_a = 0.0
                        span_b = (math.pi * 0.5) - sh
                        phi0 = span_a + (si / n_side) * (span_b - span_a)
                        phi1 = span_a + ((si + 1) / n_side) * (span_b - span_a)
                    else:
                        span_a = (math.pi * 0.5) + sh
                        span_b = math.pi
                        phi0 = span_a + (si / n_side) * (span_b - span_a)
                        phi1 = span_a + ((si + 1) / n_side) * (span_b - span_a)

                    phi = phi0 + s_loc * (phi1 - phi0)

                    # Add stave wall thickness on the right-side stave bordering the deep front split
                    if side == "right" and si == n_side - 1 and s_loc > 0.86 and t > 0.22:
                        tx = int(round(cx + (rx * 0.91) * math.cos(phi + 0.03)))
                        ty = int(round(yc + (ry * 0.91) * math.sin(phi + 0.03)))
                        front_layer[(tx, ty)] = fw[4] if t > 0.55 else fw[3]
                        split_edge_lit[(tx, ty)] = fw[4] if t > 0.6 else fw[3]

                    px_x = int(round(cx + rx * math.cos(phi)))
                    px_y = int(round(yc + ry * math.sin(phi)))
                    if not (0 <= px_x < 32 and 0 <= px_y < 32):
                        continue

                    # Below hoop seam at dead-front
                    if t <= 0.17 and abs(px_x - 15.5) < 0.6:
                        col = fw[0]
                    elif is_inner_seam:
                        col = fw[1] if phi > 1.7 else fw[0]
                    else:
                        # Cylindrical honey-wood lighting (top-left light favors phi around 2.25 rad)
                        angle_lit = math.cos(phi - 2.30)  # -1..1
                        lit = 0.54 + 0.36 * angle_lit + 0.16 * (t - 0.4)
                        if is_bevel_next_to_seam:
                            lit += 0.10
                        # Subtle vertical wood grain variation per stave
                        if ((si + (1 if side == "left" else 0)) % 2 == 0) and 0.42 < s_loc < 0.58:
                            lit += 0.05

                        if lit > 0.96 and t > 0.52:
                            col = yl[4]
                        elif lit > 0.78:
                            col = fw[5]
                        elif lit > 0.58:
                            col = fw[4]
                        elif lit > 0.36:
                            col = fw[3]
                        elif lit > 0.18:
                            col = fw[2]
                        else:
                            col = fw[1]

                    front_layer[(px_x, px_y)] = col
                    if t >= t_top - 0.045 and not is_inner_seam:
                        rim_highlights[(px_x, px_y + 1)] = yl[4] if phi > 1.85 else (fw[5] if phi > 0.9 else fw[4])

    # Ensure the deep front split stays cleanly carved open from rim down to the iron hoop
    for it in range(int(0.21 * steps_t), steps_t + 5):
        t = min(1.0, it / steps_t)
        yc, rx, ry = tulip_geom(t)
        sh = split_half_angle(t) * 0.68
        for k in range(-12, 13):
            phi_gap = math.pi * 0.5 + (k / 12.0) * sh
            gx = int(round(cx + rx * math.cos(phi_gap)))
            gy = int(round(yc + ry * math.sin(phi_gap)))
            front_layer.pop((gx, gy), None)

    apply_layer(img, front_layer, fw[0])

    # Restore crisp inner-rim honey bevel pixels just inside the top outline
    for (rx_p, ry_p), col in rim_highlights.items():
        if (rx_p, ry_p) in front_layer:
            has_all_neighbors = all(
                (rx_p + dx, ry_p + dy) in front_layer for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if has_all_neighbors:
                put_px(img, rx_p, ry_p, col)

    for (sx_p, sy_p), col in split_edge_lit.items():
        if (sx_p, sy_p) in front_layer:
            has_all_neighbors = all(
                (sx_p + dx, sy_p + dy) in front_layer for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if has_all_neighbors:
                put_px(img, sx_p, sy_p, col)

    # 4. Single iron foot hoop wrapping tightly around the lower staves (t in [0.09, 0.23])
    hoop_layer = {}
    for it in range(int(0.085 * steps_t), int(0.235 * steps_t) + 1):
        t = it / steps_t
        yc, rx, ry = tulip_geom(t)
        rx_h = rx + 0.85
        ry_h = ry + 0.35
        for ip in range(-18, 199):
            phi = (ip / 180.0) * math.pi  # wraps slightly around left & right edges
            if -0.18 <= phi <= math.pi + 0.18:
                hx = int(round(cx + rx_h * math.cos(phi)))
                hy = int(round(yc + ry_h * math.sin(phi)))
                angle_lit = math.cos(phi - 2.30)
                if angle_lit > 0.88:
                    col = st[5]
                elif angle_lit > 0.58:
                    col = st[4]
                elif angle_lit > 0.20:
                    col = st[3]
                elif angle_lit > -0.25:
                    col = st[2]
                else:
                    col = st[1]
                hoop_layer[(hx, hy)] = col

    apply_layer(img, hoop_layer, st[0])

    # Specular iron sheen on front-left of hoop and iron overlap rivets
    for hx, hy, col in (
        (10, 25, st[6]),
        (11, 25, st[6]),
        (12, 26, st[5]),
        (15, 26, st[5]),
        (16, 26, st[1]),
        (19, 26, st[4]),
        (20, 26, st[1]),
    ):
        if (hx, hy) in hoop_layer:
            has_neighbors = all(
                (hx + dx, hy + dy) in hoop_layer for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if has_neighbors:
                put_px(img, hx, hy, col)

    return img


def draw_sailcloth_bale():
    """
    fa-sailcloth-bale (32x32):
    A square bale of russet sailcloth sits under crossed cream lashings, with
    one padded corner jutting out and compressed cloth layers visible on the front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    br = PAL["brick"]
    cr = PAL["cream"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the square bale
    for y in range(27, 30):
        for x in range(5, 30):
            if y == 28 and 6 <= x <= 28:
                put_px(img, x, y, asp[0])
            elif (y == 28 and x in (5, 29)) or (y == 29 and 7 <= x <= 27):
                put_px(img, x, y, asp[1])
    # Small shadow hint under jutting left padded corner
    put_px(img, 3, 27, asp[1])
    put_px(img, 4, 28, asp[1])

    # 2. Main square bale body (3/4 top plane y=3..13 + front compressed-layer face y=14..27)
    bale = {}

    # Top plane: y=3..13 (11px tall ~42% of 25px bale height)
    for y in range(3, 14):
        # Gentle 3/4 foreshortening: slightly narrower at back y=3 than front y=13
        x_left = 7 if y <= 5 else 6
        x_right = 26 if y <= 4 else (27 if y <= 7 else 28)
        if y == 3:
            x_left, x_right = 8, 25
        for x in range(x_left, x_right + 1):
            #Rope cinch indents along back edge
            if y == 3 and x in (10, 11, 23, 24):
                continue
            if y == 13:
                # Front fold lip between top plane and front face
                if x < 15:
                    col = br[6]
                elif x < 22:
                    col = br[5]
                else:
                    col = br[4]
            else:
                # Top plane lighting (top-left bright russet canvas cushions)
                dx_norm = (x - 7) / 21.0
                dy_norm = (y - 3) / 10.0
                shade = 1.0 - 0.55 * dx_norm - 0.20 * dy_norm
                # Subtle cushion puff in the 4 quadrants around the center X-lashing
                d_diag1 = dist_point_to_seg(x, y, 10.5, 3.5, 24.0, 13.0)
                d_diag2 = dist_point_to_seg(x, y, 24.0, 3.5, 10.5, 13.0)
                d_rope = min(d_diag1, d_diag2)
                if d_rope < 2.5:
                    shade -= 0.24
                elif d_rope > 4.2:
                    shade += 0.12

                if shade > 0.88:
                    col = br[6]
                elif shade > 0.64:
                    col = br[5]
                elif shade > 0.42:
                    col = br[4]
                else:
                    col = br[3]
            bale[(x, y)] = col

    # Front face: y=14..27 — 5 compressed stacked cloth folds
    # Crease rows at y = 16, 19, 21, 24; lit upper-fold rows at y = 14, 17, 20, 22, 25
    crease_rows = {16: "odd", 19: "even", 21: "odd", 24: "even"}
    top_fold_rows = {14, 17, 20, 22, 25}

    for y in range(14, 28):
        # Pleated side silhouette: puffs out 1px on fold bellies, tucks in 1px on creases
        is_crease = y in crease_rows
        x_left = 6 if (is_crease or y == 27) else 5
        x_right = 28 if (is_crease or y == 27) else 29
        if y == 27:
            x_left, x_right = 7, 27

        for x in range(x_left, x_right + 1):
            near_strap = (8 <= x <= 12) or (22 <= x <= 26)
            dx_norm = (x - 6) / 22.0

            if is_crease:
                fold_kind = crease_rows[y]
                # Alternating accordion U-folds on left and right edges
                if fold_kind == "odd" and x >= x_right - 2:
                    col = br[3] if x == x_right - 2 else br[2]
                elif fold_kind == "even" and x <= x_left + 2:
                    col = br[5] if x == x_left + 1 else br[4]
                else:
                    if near_strap or dx_norm > 0.62:
                        col = br[0]
                    elif dx_norm > 0.25:
                        col = br[1]
                    else:
                        col = br[1] if (x + y) % 3 != 0 else br[2]
            elif y in top_fold_rows:
                # Rounded upper edge of each compressed sailcloth layer catching top-left light
                if near_strap:
                    col = br[4] if dx_norm < 0.5 else br[3]
                elif dx_norm < 0.28:
                    col = br[6] if (x + y) % 2 == 0 else br[5]
                elif dx_norm < 0.65:
                    col = br[5]
                elif dx_norm < 0.85:
                    col = br[4]
                else:
                    col = br[3]
            else:
                # Plump belly of each compressed cloth fold
                if near_strap:
                    col = br[3] if dx_norm < 0.5 else br[2]
                elif dx_norm < 0.32:
                    col = br[5] if x < 10 else br[4]
                elif dx_norm < 0.70:
                    col = br[4] if (x + y) % 4 == 0 else br[3]
                elif dx_norm < 0.88:
                    col = br[2]
                else:
                    col = br[1]

            bale[(x, y)] = col

    # Cast dark tuck shadow on front-left of bale directly beneath the jutting padded corner
    for sx, sy in ((5, 15), (6, 15), (7, 15), (8, 15), (6, 16), (7, 16), (8, 16), (9, 14), (9, 15)):
        if (sx, sy) in bale:
            bale[(sx, sy)] = br[0] if sy == 15 else br[1]

    apply_layer(img, bale, br[0])

    # 3. One padded corner jutting out prominently on the upper front-left (x=1..9, y=8..15)
    ear_rows = {
        8: (6, 9),
        9: (4, 9),
        10: (2, 9),
        11: (1, 9),
        12: (1, 8),
        13: (1, 8),
        14: (2, 7),
        15: (4, 6),
    }
    ear = {}
    ear_merge = set()
    for y, (xa, xb) in ear_rows.items():
        for x in range(xa, xb + 1):
            # Seamlessly merge right attachment into bale top/front corner
            if x == xb and 8 <= y <= 13:
                ear_merge.add((x + 1, y))
            if y <= 10:
                col = br[6] if 4 <= x <= 7 else br[5]
            elif y == 11:
                col = br[6] if 3 <= x <= 6 else br[5]
            elif y == 12:
                # Padded canvas fold ridge
                col = br[5] if x <= 4 else (br[4] if x <= 6 else br[3])
            elif y == 13:
                # Inner fold tuck line on the padded ear
                col = br[1] if 3 <= x <= 6 else br[3]
            else:
                col = br[2]
            ear[(x, y)] = col

    apply_layer(img, ear, br[0], merge_mask=ear_merge)

    # 4. Crossed cream lashings: bold X across top plane + central knot + front vertical cinch straps
    lashings = {}

    # Top X diagonals from (10.5, 3.5)->(24.0, 13.2) and (24.0, 3.5)->(10.5, 13.2)
    for y in range(3, 15):
        for x in range(8, 27):
            if (x, y) not in bale and y not in (3, 13, 14):
                continue
            d1 = dist_point_to_seg(x, y, 10.5, 3.3, 24.0, 13.2)
            d2 = dist_point_to_seg(x, y, 24.0, 3.3, 10.5, 13.2)
            d = min(d1, d2)
            if d <= 1.55:
                # Braided rope strand shading
                twist = (x + y) % 3
                if twist == 0:
                    col = cr[6] if x < 19 else cr[5]
                elif twist == 1:
                    col = cr[5] if x < 20 else cr[4]
                else:
                    col = cr[3] if x < 20 else cr[2]
                lashings[(x, y)] = col

    # Central raised seizing knot at intersection (17, 8)
    for y in range(6, 11):
        for x in range(15, 20):
            if abs(x - 17) + abs(y - 8) <= 3:
                if y <= 7 and x <= 17:
                    col = cr[6]
                elif (x + y) % 2 == 0:
                    col = cr[5]
                else:
                    col = cr[3]
                lashings[(x, y)] = col

    # Two vertical cinch straps continuing down the front face at x=9..11 and x=23..25
    for cx_strap in (10, 24):
        for y in range(12, 28):
            for dx in (-1, 0, 1):
                x = cx_strap + dx
                if y == 27 and dx != 0:
                    continue
                # Twisted cream rope core on dx in (-1, 0, 1) -> outer dx=-1, 1 become outline via apply_layer
                # Make strap 4px wide in mask (cx-1..cx+2) so inner 2px is bright braided cream!
                pass
        for y in range(12, 28):
            x0 = cx_strap - 1
            x1 = cx_strap + 2
            if y == 27:
                x0, x1 = cx_strap, cx_strap + 1
            for x in range(x0, x1 + 1):
                is_left_strand = (x <= cx_strap)
                twist = (y + (0 if is_left_strand else 1)) % 3
                if cx_strap == 10:
                    if twist == 0:
                        col = cr[6] if is_left_strand else cr[5]
                    elif twist == 1:
                        col = cr[5] if is_left_strand else cr[4]
                    else:
                        col = cr[3]
                else:
                    if twist == 0:
                        col = cr[5] if is_left_strand else cr[4]
                    elif twist == 1:
                        col = cr[4] if is_left_strand else cr[3]
                    else:
                        col = cr[2]
                lashings[(x, y)] = col

    apply_layer(img, lashings, cr[0])

    # Crisp cross-wrap detail inside the top center knot so one rope visibly crosses over the other
    put_px(img, 16, 7, cr[6])
    put_px(img, 17, 7, cr[6])
    put_px(img, 17, 8, cr[5])
    put_px(img, 18, 8, cr[4])
    put_px(img, 16, 8, cr[1])
    put_px(img, 17, 9, cr[1])
    put_px(img, 18, 7, cr[2])

    return img


def draw_dock_diving_helmet():
    """
    fa-dock-diving-helmet (32x32):
    A domed copper diving helmet rests on its broad brass shoulder flange, with
    a stubby side coupling and a single large blue front window behind crossed bars.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cu = PAL["orange"]   # Copper dome ramp
    brs = PAL["yellow"]  # Brass shoulder flange, collar, coupling, bezel & bars
    bl = PAL["blue"]     # Blue front window glass
    gl = PAL["glass"]    # Specular glass highlight
    asp = PAL["asphalt"] # Contact shadow & open coupling bore

    cx_d = 14.0

    # 1. Soft opaque contact shadow under the broad brass shoulder flange
    for y in range(23, 31):
        for x in range(2, 28):
            dx = (x - 14.3) / 12.4
            dy = (y - 25.5) / 4.8
            d = dx * dx + dy * dy
            if y >= 24 and d <= 0.78:
                put_px(img, x, y, asp[0])
            elif y >= 23 and d <= 1.0:
                put_px(img, x, y, asp[1])

    # 2. Broad brass shoulder flange (corselet) viewed from 3/4 above (x=2..26, y=18..29)
    flange = {}
    for y in range(18, 30):
        for x in range(2, 27):
            dx = (x - cx_d) / 12.2
            ry_cur = 4.4 if y <= 22 else 7.0
            dy = (y - 22.0) / ry_cur
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Top-left to bottom-right metallic brass lighting across broad saddle surface
                lit = 0.62 - 0.44 * dx - 0.22 * ((y - 22.0) / 7.0)
                # Rolled front lip bevel highlight just inside the outer flange rim
                if 0.70 <= d2 <= 0.88 and y >= 23:
                    lit += 0.16
                if lit > 0.86:
                    col = brs[5]
                elif lit > 0.66:
                    col = brs[4]
                elif lit > 0.44:
                    col = brs[3]
                elif lit > 0.24:
                    col = brs[2]
                else:
                    col = brs[1]
                flange[(x, y)] = col

    apply_layer(img, flange, brs[0])

    # Brass clamping bolts / wing-studs spaced around the broad shoulder flange
    stud_coords = [
        (4, 22),
        (7, 25),
        (11, 27),
        (17, 27),
        (21, 25),
        (24, 22),
    ]
    for sx, sy in stud_coords:
        put_px(img, sx, sy, brs[5] if sx < 16 else brs[4])
        put_px(img, sx + 1, sy, brs[1] if sx >= 14 else brs[2])

    # 3. Domed copper helmet (x=5..23, y=1..20) with wide visible 3/4 top crown above window
    dome = {}
    for y in range(1, 22):
        for x in range(5, 24):
            if y <= 12:
                # Spherical upper dome
                dx = (x - cx_d) / 9.1
                dy = (y - 12.0) / 10.8
                if dx * dx + dy * dy > 1.0:
                    continue
            else:
                # Slightly tapering copper lower cheek meeting the elliptical neck ring
                t_low = (y - 12.0) / 8.5
                rx_low = 9.1 - 0.6 * t_low
                dx = (x - cx_d) / rx_low
                if abs(dx) > 1.0:
                    continue
                # Elliptical bottom cutoff at neck joint
                if y > 18:
                    dy_neck = (y - 18.2) / 3.1
                    if dx * dx + dy_neck * dy_neck > 1.0:
                        continue

            # 3D spherical surface normal for polished copper dome lighting
            nx = (x - cx_d) / 9.2
            ny = (y - 11.5) / 10.5
            r2_n = nx * nx + ny * ny
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, r2_n)))
            # Top-left light vector (-0.56, -0.62, 0.55)
            lit = nx * (-0.56) + ny * (-0.62) + nz * 0.55

            if lit > 0.90:
                col = cu[5]
            elif lit > 0.71:
                col = cu[4]
            elif lit > 0.44:
                col = cu[3]
            elif lit > 0.14:
                col = cu[2]
            else:
                # Subtle reflected brass bounce light along shaded right cheek
                if 0.78 < nx < 0.92 and 8 <= y <= 17:
                    col = cu[2]
                else:
                    col = cu[1]
            dome[(x, y)] = col

    apply_layer(img, dome, cu[0])

    # Top crown seam / rivet cap accentuating 3/4 view over the top of the copper dome
    put_px(img, 13, 3, cu[5])
    put_px(img, 14, 3, cu[4])
    put_px(img, 15, 3, cu[2])
    put_px(img, 14, 4, cu[1])

    # 4. Brass neck locking collar ring joining copper dome to brass shoulder flange
    collar = {}
    for y in range(18, 24):
        for x in range(5, 24):
            dx = (x - cx_d) / 8.8
            dy = (y - 19.2) / 3.4
            d2 = dx * dx + dy * dy
            # Visible front half band of the elliptical neck ring
            if y >= 19 and 0.42 <= d2 <= 1.05:
                if dx < -0.45:
                    col = brs[5] if y == 20 else brs[4]
                elif dx < 0.15:
                    col = brs[4] if y <= 21 else brs[3]
                elif dx < 0.55:
                    col = brs[3] if y <= 21 else brs[2]
                else:
                    col = brs[1]
                collar[(x, y)] = col

    apply_layer(img, collar, brs[0])

    # 5. Stubby brass side coupling jutting out on the right cheek (x=22..29, y=11..17)
    coupling = {}
    # Hex mounting flange at x=22..24, y=11..17
    for y in range(11, 18):
        for x in range(22, 25):
            if x == 22 and y in (11, 17):
                continue
            if y <= 12:
                col = brs[4]
            elif y == 13:
                col = brs[5]
            elif y == 14:
                col = brs[3]
            elif y == 15:
                col = brs[2]
            else:
                col = brs[1]
            coupling[(x, y)] = col

    # Stubby threaded cylindrical barrel at x=25..29, y=12..16
    for y in range(12, 17):
        for x in range(25, 30):
            if x == 29 and y in (12, 16):
                continue
            thread_hi = (x % 2 == 1)
            if y == 13:
                col = brs[4] if thread_hi else brs[3]
            elif y == 14:
                col = brs[3] if thread_hi else brs[2]
            else:
                col = brs[1]
            coupling[(x, y)] = col

    apply_layer(img, coupling, brs[0])
    # Dark circular air-hose bore opening on the stubby end face
    put_px(img, 28, 14, asp[0])
    put_px(img, 27, 13, brs[4])
    put_px(img, 28, 13, brs[3])

    # 6. Single large blue front window behind crossed bars (centered at (14, 14))
    wcx, wcy = 14, 14
    bezel = {}
    for y in range(wcy - 6, wcy + 7):
        for x in range(wcx - 6, wcx + 7):
            dx = x - wcx
            dy = y - wcy
            r2 = dx * dx + dy * dy
            if r2 <= 40:
                diag = dx + dy
                if diag <= -4:
                    col = brs[5]
                elif diag <= -1:
                    col = brs[4]
                elif diag <= 3:
                    col = brs[3]
                elif diag <= 6:
                    col = brs[2]
                else:
                    col = brs[1]
                bezel[(x, y)] = col

    apply_layer(img, bezel, brs[0])

    # Large 9x9 circular blue glass pane (r2 <= 20)
    for y in range(wcy - 4, wcy + 5):
        for x in range(wcx - 4, wcx + 5):
            dx = x - wcx
            dy = y - wcy
            r2 = dx * dx + dy * dy
            if r2 <= 20:
                diag = dx + dy
                # Recessed inner rim shadow under top-left bezel lip
                if r2 >= 14 and (dx <= -3 or dy <= -3) and diag <= -3:
                    col = bl[1]
                elif diag <= -3:
                    col = bl[4]
                elif diag <= 0:
                    col = bl[3]
                elif diag <= 3:
                    col = bl[2]
                else:
                    col = bl[1]

                # Secondary lower-right aqua rim reflection inside thick glass
                if (dx, dy) in ((2, 2), (3, 1), (1, 3)):
                    col = bl[4]
                # Primary upper-left bright specular reflection on blue glass
                if (dx, dy) in ((-2, -2), (-3, -1), (-1, -3)):
                    col = bl[5]
                if (dx, dy) == (-2, -2):
                    col = gl[6]

                # 1px dark blue cast shadow directly down-right of the crossed bars
                if x == wcx + 1 or y == wcy + 1:
                    col = bl[0] if diag > 0 else bl[1]

                put_px(img, x, y, col)

    # Crossed protective brass bars over the blue front window, anchored into the bezel
    for d in range(-5, 6):
        # Horizontal bar (y = wcy)
        hx, hy = wcx + d, wcy
        if d < 0:
            hcol = brs[4]
        elif d == 0:
            hcol = brs[5]
        elif d <= 2:
            hcol = brs[3]
        else:
            hcol = brs[2]
        put_px(img, hx, hy, hcol)

        # Vertical bar (x = wcx)
        vx, vy = wcx, wcy + d
        if d < 0:
            vcol = brs[4]
        elif d == 0:
            vcol = brs[5]
        elif d <= 2:
            vcol = brs[3]
        else:
            vcol = brs[2]
        put_px(img, vx, vy, vcol)

    # Center cross intersection rivet gleam
    put_px(img, wcx, wcy, brs[5])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-coopers-cask-cradle", (32, 32), draw_coopers_cask_cradle()),
        ("fa-sailcloth-bale", (32, 32), draw_sailcloth_bale()),
        ("fa-dock-diving-helmet", (32, 32), draw_dock_diving_helmet()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()