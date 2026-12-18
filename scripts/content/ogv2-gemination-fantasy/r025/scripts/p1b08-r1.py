import math
import os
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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str[1:] if hex_str[0] == "#" else hex_str
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def draw_oval_shadow(img, cx, cy, rx, ry, inner_col, outer_col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if 0 <= x < img.width and 0 <= y < img.height:
                nx = (x + 0.5 - cx) / rx
                ny = (y + 0.5 - cy) / ry
                d2 = nx * nx + ny * ny
                if d2 <= 0.52:
                    img.putpixel((x, y), inner_col)
                elif d2 <= 1.0:
                    if img.getpixel((x, y))[3] == 0:
                        img.putpixel((x, y), outer_col)


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def dist_point_to_segment(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    projx = ax + t * vx
    projy = ay + t * vy
    return math.hypot(px - projx, py - projy)


def build_moon_slice_rocker():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    cw = PAL["coolwhite"]
    navy = PAL["navy"]
    blue = PAL["blue"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    draw_oval_shadow(img, 15.5, 21.2, 7.8, 1.5, ink[0], pave[0])
    draw_oval_shadow(img, 15.5, 28.6, 9.8, 1.9, ink[0], pave[0])

    def in_crescent_slice(xf, yf, dy_shift):
        yl = yf - dy_shift
        out_d = ((xf - 15.5) / 13.2) ** 2 + ((yl - 16.0) / 12.0) ** 2
        if out_d > 1.0:
            return False
        in_d = ((xf - 15.5) / 9.6) ** 2 + ((yl - 12.1) / 9.2) ** 2
        if in_d <= 1.0:
            return False
        horn_cut = 9.3 + 0.085 * (xf - 4.0)
        return yl >= horn_cut

    def inner_curve_y(xf):
        t = max(-0.999, min(0.999, (xf - 15.5) / 9.6))
        return 12.1 + 9.2 * math.sqrt(max(0.0, 1.0 - t * t))

    back_mask = {}
    for y in range(32):
        for x in range(32):
            xf, yf = x + 0.5, y + 0.5
            in_front_face = in_crescent_slice(xf, yf, -7.0)
            in_top_bevel = (
                in_crescent_slice(xf, yf, -8.6)
                or in_crescent_slice(xf, yf, -7.8)
            )
            if in_front_face or in_top_bevel:
                back_mask[(x, y)] = "face" if in_front_face else "top"

    for (x, y), plane in back_mask.items():
        is_edge = any((x + dx, y + dy) not in back_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            col = steel[0]
        elif plane == "top":
            col = cw[5] if x < 13 else (steel[6] if x < 21 else cw[3])
        else:
            col = steel[4] if x < 12 else (steel[3] if x < 20 else steel[2])
        put_px(img, x, y, col)

    seat_mask = {}
    for x in range(5, 26):
        xf = x + 0.5
        yb = inner_curve_y(xf)
        if x <= 6:
            yb = min(yb, 10.2 + (x - 5) * 1.3)
        elif x >= 24:
            yb = min(yb, 11.8 + (25 - x) * 1.2)
        y_top = int(math.floor(yb - 7.3))
        y_bot = int(math.ceil(yb - 0.5))
        for y in range(max(2, y_top), min(30, y_bot + 1)):
            seat_mask[(x, y)] = (y - y_top, max(1, y_bot - y_top))

    for (x, y), (dy_rel, span) in seat_mask.items():
        is_top_seam = (x, y - 1) not in seat_mask
        is_side_seam = x in (5, 25)
        frac = dy_rel / float(span)
        rib_pos = (x - 5) % 4
        if is_top_seam or is_side_seam:
            col = navy[0]
        elif rib_pos == 0:
            col = navy[2] if frac < 0.45 else navy[1]
        else:
            if x < 11:
                if frac < 0.30 and rib_pos == 1:
                    col = blue[4]
                elif frac < 0.55:
                    col = navy[5] if rib_pos == 1 else navy[4]
                else:
                    col = navy[3]
            elif x < 19:
                if frac < 0.28 and rib_pos == 1:
                    col = navy[4]
                elif frac < 0.65:
                    col = navy[3]
                else:
                    col = navy[2]
            else:
                if frac < 0.35 and rib_pos == 1:
                    col = blue[3]
                elif frac < 0.68:
                    col = navy[3] if rib_pos == 1 else navy[2]
                else:
                    col = navy[1]
        put_px(img, x, y, col)

    for bx in (8, 12, 16, 20):
        yb = int(round(inner_curve_y(bx + 0.5) - 4.0))
        if (bx, yb) in seat_mask:
            put_px(img, bx, yb, navy[0])
            if (bx - 1, yb - 1) in seat_mask:
                put_px(img, bx - 1, yb - 1, blue[4])

    for y in range(3, 10):
        put_px(img, 4, y, steel[0])
        put_px(img, 5, y, cw[4] if y < 6 else steel[4])
        put_px(img, 6, y, steel[1])
    for y in range(5, 12):
        put_px(img, 25, y, steel[1])
        put_px(img, 26, y, steel[4] if y < 8 else steel[3])
        put_px(img, 27, y, steel[0])

    front_mask = {}
    for y in range(32):
        for x in range(32):
            xf, yf = x + 0.5, y + 0.5
            in_face = in_crescent_slice(xf, yf, 0.0)
            in_top = (
                in_crescent_slice(xf, yf, -1.9)
                or in_crescent_slice(xf, yf, -1.0)
            )
            if in_face or in_top:
                if in_top and not in_crescent_slice(xf, yf + 1.4, 0.0) and yf < 23.0:
                    front_mask[(x, y)] = "top"
                elif not in_face:
                    front_mask[(x, y)] = "top"
                else:
                    front_mask[(x, y)] = "face"

    for (x, y), plane in front_mask.items():
        is_edge = any((x + dx, y + dy) not in front_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            col = steel[0]
        elif plane == "top":
            if x < 11:
                col = cw[5]
            elif x < 20:
                col = steel[6]
            else:
                col = cw[4]
        else:
            in_top_ridge = (x, y - 1) in front_mask and front_mask[(x, y - 1)] == "top"
            in_bot_near = (x, y + 2) not in front_mask
            light_val = (15.5 - x) * 0.045 + (22.0 - y) * 0.075
            if in_top_ridge:
                col = steel[6] if x < 19 else steel[5]
            elif in_bot_near and x > 12:
                col = steel[1]
            elif light_val > 0.38:
                col = steel[5]
            elif light_val > 0.05:
                col = steel[4]
            elif light_val > -0.28:
                col = steel[3]
            else:
                col = steel[2]
        put_px(img, x, y, col)

    for rx, ry in ((7, 17), (12, 23), (16, 25), (21, 23), (25, 17)):
        if front_mask.get((rx, ry)) == "face" and front_mask.get((rx + 1, ry + 1)) == "face":
            put_px(img, rx, ry, cw[5])
            put_px(img, rx + 1, ry + 1, steel[1])

    return img


def build_giant_spell_top():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    red = PAL["red"]
    maple = PAL["maple"]
    pink = PAL["pink"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    draw_oval_shadow(img, 14.2, 26.2, 6.2, 2.2, ink[0], pave[0])
    draw_oval_shadow(img, 24.8, 25.8, 4.2, 1.8, ink[0], pave[0])
    draw_oval_shadow(img, 19.8, 26.2, 4.5, 1.4, pave[0], pave[0])

    alpha = math.radians(38.0)
    sin_a, cos_a = math.sin(alpha), math.cos(alpha)

    beta = math.radians(34.0)
    phi = math.radians(-16.0)
    ax = math.cos(beta) * math.cos(phi)
    ay = math.cos(beta) * math.sin(phi)
    az = -math.sin(beta)

    ux, uy, uz = -math.sin(phi), math.cos(phi), 0.0
    wx = ay * uz - az * uy
    wy = az * ux - ax * uz
    wz = ax * uy - ay * ux

    ox, oy, oz = 0.0, 0.0, 8.5
    cx_scr, cy_scr = 15.2, 23.0

    lx, ly, lz = -0.56, -0.38, 0.735
    ln = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ln, ly / ln, lz / ln
    vx, vy, vz = 0.0, -cos_a, sin_a
    hx, hy, hz = lx + vx, ly + vy, lz + vz
    hn = math.sqrt(hx * hx + hy * hy + hz * hz)
    hx, hy, hz = hx / hn, hy / hn, hz / hn

    def top_profile(t):
        if t < -12.8 or t > 13.3:
            return -1.0
        if t < -7.5:
            if t < -11.0:
                u = (t + 11.9) / 0.9
                return 3.35 * math.sqrt(max(0.0, 1.0 - 0.35 * u * u))
            base_r = 2.85
            g1 = math.exp(-((t + 10.1) / 0.32) ** 2) * 0.45
            g2 = math.exp(-((t + 8.8) / 0.32) ** 2) * 0.45
            return base_r - g1 - g2
        if t < -6.6:
            return 3.55
        if t < -1.55:
            u = (t + 1.55) / 5.05
            return 3.6 + 5.75 * math.sqrt(max(0.0, 1.0 - (u * 0.92) ** 2))
        if t <= 1.65:
            u = (t - 0.05) / 1.60
            return 10.35 - 0.75 * (u * u)
        if t <= 8.5:
            u = (t - 1.65) / 6.85
            return 3.15 + 6.15 * ((1.0 - u * u) ** 0.72)
        if t <= 9.45:
            return 3.25
        u = (t - 9.45) / 3.85
        return 2.95 * math.sqrt(max(0.0, 1.0 - (u ** 1.75)))

    def field_f(px, py, pz):
        dx, dy, dz = px - ox, py - oy, pz - oz
        t = dx * ax + dy * ay + dz * az
        r_prof = top_profile(t)
        if r_prof < 0.0:
            return 10.0, t
        rx = dx - t * ax
        ry = dy - t * ay
        rz = dz - t * az
        r = math.sqrt(rx * rx + ry * ry + rz * rz)
        return r - r_prof, t

    hits = {}
    for py_scr in range(32):
        for px_scr in range(32):
            sx = px_scr + 0.5
            sy = py_scr + 0.5
            p0x = sx - cx_scr
            p0y = (cy_scr - sy) * sin_a
            p0z = (cy_scr - sy) * cos_a

            s_cur = 18.0
            step = 0.14
            hit_s = None
            while s_cur >= -18.0:
                wx_p = p0x
                wy_p = p0y - s_cur * cos_a
                wz_p = p0z + s_cur * sin_a
                f_val, _ = field_f(wx_p, wy_p, wz_p)
                if f_val <= 0.0:
                    lo, hi = s_cur, s_cur + step
                    for _ in range(7):
                        mid = 0.5 * (lo + hi)
                        fm, _ = field_f(p0x, p0y - mid * cos_a, p0z + mid * sin_a)
                        if fm <= 0.0:
                            lo = mid
                        else:
                            hi = mid
                    hit_s = lo
                    break
                s_cur -= step

            if hit_s is not None:
                hx_p = p0x
                hy_p = p0y - hit_s * cos_a
                hz_p = p0z + hit_s * sin_a
                _, t_hit = field_f(hx_p, hy_p, hz_p)

                eps = 0.06
                fx1, _ = field_f(hx_p + eps, hy_p, hz_p)
                fx0, _ = field_f(hx_p - eps, hy_p, hz_p)
                fy1, _ = field_f(hx_p, hy_p + eps, hz_p)
                fy0, _ = field_f(hx_p, hy_p - eps, hz_p)
                fz1, _ = field_f(hx_p, hy_p, hz_p + eps)
                fz0, _ = field_f(hx_p, hy_p, hz_p - eps)
                nx, ny, nz = fx1 - fx0, fy1 - fy0, fz1 - fz0
                nn = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
                nx, ny, nz = nx / nn, ny / nn, nz / nn

                dx, dy, dz = hx_p - ox, hy_p - oy, hz_p - oz
                cu = dx * ux + dy * uy + dz * uz
                cw_c = dx * wx + dy * wy + dz * wz
                ang = math.atan2(cw_c, cu)

                if t_hit < -7.5:
                    mat = "wood"
                elif t_hit < -6.6:
                    mat = "gold"
                elif t_hit < -1.55:
                    mat = "lacquer"
                elif t_hit <= 1.65:
                    mat = "gold"
                elif t_hit <= 8.5:
                    mat = "lacquer"
                elif t_hit <= 9.45:
                    mat = "gold"
                else:
                    mat = "ivory"

                hits[(px_scr, py_scr)] = (mat, t_hit, hit_s, nx, ny, nz, ang)

    for (x, y), (mat, t_hit, hit_s, nx, ny, nz, ang) in hits.items():
        ndotl = nx * lx + ny * ly + nz * lz
        ndoth = max(0.0, nx * hx + ny * hy + nz * hz)

        is_silhouette = any((x + dx, y + dy) not in hits for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        is_rim_crease = False
        if mat == "gold" and -1.55 <= t_hit <= 1.65:
            for dx, dy in ((1, 0), (0, 1)):
                nb = hits.get((x + dx, y + dy))
                if nb is not None and nb[0] != "gold" and (hit_s - nb[2]) > 0.55:
                    is_rim_crease = True

        if mat == "wood":
            if is_silhouette:
                col = wood[0]
            else:
                in_groove = abs(t_hit + 10.1) < 0.34 or abs(t_hit + 8.8) < 0.34
                if in_groove:
                    col = wood[2] if ndotl > 0.25 else wood[1]
                elif ndotl > 0.62:
                    col = wood[6]
                elif ndotl > 0.32:
                    col = wood[5]
                elif ndotl > 0.0:
                    col = wood[4]
                elif ndotl > -0.32:
                    col = wood[3]
                else:
                    col = wood[1]

        elif mat == "gold":
            if is_silhouette or is_rim_crease:
                col = yellow[0]
            elif ndoth > 0.93 and ndotl > 0.45:
                col = cream[6]
            elif ndotl > 0.58:
                col = yellow[5]
            elif ndotl > 0.26:
                col = yellow[4]
            elif ndotl > -0.06:
                col = yellow[3]
            elif ndotl > -0.36:
                col = yellow[2]
            else:
                col = yellow[1]

        elif mat == "ivory":
            if is_silhouette:
                col = cream[0]
            elif ndotl > 0.58:
                col = cream[6]
            elif ndotl > 0.25:
                col = cream[5]
            elif ndotl > -0.05:
                col = cream[4]
            elif ndotl > -0.35:
                col = cream[2]
            else:
                col = cream[1]

        else:
            if is_silhouette:
                col = maple[0]
            else:
                spoke = abs(math.sin(3.0 * ang))
                is_rune = (
                    (-4.6 <= t_hit <= -3.7 and spoke > 0.72)
                    or (-5.2 <= t_hit <= -3.1 and abs(t_hit + 4.15) < 0.28)
                    or (4.3 <= t_hit <= 5.0 and spoke > 0.62)
                )
                if ndoth > 0.945 and ndotl > 0.5:
                    col = cream[6]
                elif ndoth > 0.89 and ndotl > 0.4:
                    col = pink[5]
                elif is_rune:
                    col = yellow[5] if ndotl > 0.45 else (yellow[4] if ndotl > 0.05 else yellow[2])
                elif ndotl > 0.56:
                    col = red[4]
                elif ndotl > 0.22:
                    col = red[3]
                elif ndotl > -0.10:
                    col = maple[3]
                elif ndotl > -0.38:
                    col = maple[2]
                else:
                    col = maple[1]

        put_px(img, x, y, col)

    return img


def build_lightning_bolt_lamp():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    yellow = PAL["yellow"]
    white = PAL["white"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    draw_oval_shadow(img, 13.5, 28.5, 9.5, 2.2, ink[0], pave[0])

    foot_mask = {}
    for y in range(20, 30):
        for x in range(4, 24):
            xf, yf = x + 0.5, y + 0.5
            in_top_plate = ((xf - 13.5) / 7.6) ** 2 + ((yf - 23.6) / 2.6) ** 2 <= 1.0
            in_front_wall = (
                abs(xf - 13.5) <= 7.6
                and yf >= 23.6
                and ((xf - 13.5) / 7.8) ** 2 + ((yf - 26.2) / 2.8) ** 2 <= 1.0
            )
            in_collar = ((xf - 13.2) / 4.6) ** 2 + ((yf - 22.6) / 1.9) ** 2 <= 1.0
            if in_collar:
                foot_mask[(x, y)] = "collar"
            elif in_top_plate:
                foot_mask[(x, y)] = "top"
            elif in_front_wall:
                foot_mask[(x, y)] = "wall"

    for (x, y), part in foot_mask.items():
        is_edge = any((x + dx, y + dy) not in foot_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            col = kuro[0]
        elif part == "collar":
            if y <= 21:
                col = kuro[5] if x < 14 else kuro[4]
            else:
                col = kuro[1]
        elif part == "top":
            if y <= 22 and x < 14:
                col = kuro[5]
            elif x < 15:
                col = kuro[4]
            else:
                col = kuro[3]
        else:
            if (x, y - 1) in foot_mask and foot_mask[(x, y - 1)] in ("top", "collar"):
                col = kuro[4] if x < 14 else kuro[3]
            elif x < 10:
                col = kuro[3]
            elif x < 16:
                col = kuro[2]
            else:
                col = kuro[1]
        put_px(img, x, y, col)

    for rx in (8, 13, 18):
        if foot_mask.get((rx, 26)) == "wall":
            put_px(img, rx, 26, kuro[5] if rx < 15 else kuro[4])
            if foot_mask.get((rx, 27)) == "wall":
                put_px(img, rx, 27, kuro[0])

    front_poly = [
        (19.0, 5.0),
        (27.5, 5.0),
        (18.5, 14.0),
        (25.0, 14.0),
        (16.2, 23.4),
        (10.0, 23.4),
        (13.8, 16.0),
        (6.0, 16.0),
    ]
    back_poly = [(px, py - 4.0) for (px, py) in front_poly]

    n_v = len(front_poly)
    side_quads = [
        [back_poly[i], back_poly[(i + 1) % n_v], front_poly[(i + 1) % n_v], front_poly[i]]
        for i in range(n_v)
    ]

    glass_mask = {}
    for y in range(0, 25):
        for x in range(4, 30):
            xf, yf = x + 0.5, y + 0.5
            in_f = point_in_poly(xf, yf, front_poly)
            in_q0 = point_in_poly(xf, yf, side_quads[0])
            in_q2 = point_in_poly(xf, yf, side_quads[2])
            in_q5 = point_in_poly(xf, yf, side_quads[5])
            in_q7 = point_in_poly(xf, yf, side_quads[7])
            in_b = point_in_poly(xf, yf, back_poly)
            in_any_q = any(point_in_poly(xf, yf, q) for q in side_quads)

            if in_f or in_b or in_any_q:
                if in_q7 and not in_f:
                    glass_mask[(x, y)] = "bevel_ul_upper"
                elif in_q0 and not in_f:
                    glass_mask[(x, y)] = "top_crown"
                elif in_q2 and not in_f:
                    glass_mask[(x, y)] = "top_step"
                elif in_q5 and not in_f and yf > 15.8:
                    glass_mask[(x, y)] = "bevel_ul_lower"
                elif in_f:
                    glass_mask[(x, y)] = "front"
                else:
                    glass_mask[(x, y)] = "top_crown"

    for (x, y), region in glass_mask.items():
        xf, yf = x + 0.5, y + 0.5
        is_edge = any((x + dx, y + dy) not in glass_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        is_socket_bottom = y >= 23 and (x, y + 1) not in glass_mask

        if is_socket_bottom:
            col = kuro[0]
        elif is_edge:
            col = yellow[0]
        elif region == "bevel_ul_upper":
            d_outer = dist_point_to_segment(xf, yf, 6.0, 12.0, 19.0, 1.0)
            if d_outer < 2.2:
                col = white[6]
            elif d_outer < 3.2:
                col = white[5]
            else:
                col = yellow[5]
        elif region == "bevel_ul_lower":
            if y <= 17:
                col = yellow[4]
            else:
                d_low = dist_point_to_segment(xf, yf, 10.0, 19.4, 13.8, 12.0)
                col = white[6] if d_low < 1.9 else white[5]
        elif region == "top_crown":
            if x <= 21 and y <= 3:
                col = white[6]
            elif y >= 4:
                col = yellow[5]
            else:
                col = yellow[4]
        elif region == "top_step":
            if y >= 13:
                col = yellow[5]
            else:
                col = yellow[4]
        else:
            d_ul_ridge = dist_point_to_segment(xf, yf, 6.0, 16.0, 19.0, 5.0)
            d_low_ridge = dist_point_to_segment(xf, yf, 10.0, 23.4, 13.8, 16.0)
            d_ur_edge = dist_point_to_segment(xf, yf, 27.5, 5.0, 18.5, 14.0)
            d_lr_edge = dist_point_to_segment(xf, yf, 25.0, 14.0, 16.2, 23.4)
            d_overhang = dist_point_to_segment(xf, yf, 6.0, 16.0, 13.8, 16.0)

            streak_val = x + y * 0.85
            is_gleam = (25.2 <= streak_val <= 26.8) or (31.5 <= streak_val <= 32.7)

            if d_ul_ridge < 1.15:
                col = white[5] if x < 17 else white[6]
            elif d_ul_ridge < 2.15 or (y == 5 and 19 <= x <= 26):
                col = yellow[5]
            elif d_low_ridge < 1.15 and y >= 18:
                col = white[5]
            elif d_overhang < 1.2 and x < 14:
                col = yellow[1]
            elif d_ur_edge < 1.35 or d_lr_edge < 1.35:
                col = yellow[1] if y > 13 else yellow[2]
            elif d_ur_edge < 2.5 or d_lr_edge < 2.5 or y >= 22:
                col = yellow[2]
            elif is_gleam:
                col = white[6] if (y <= 8 and x >= 20) else yellow[5]
            elif (x - y) < 4:
                col = yellow[4]
            else:
                col = yellow[3]

        put_px(img, x, y, col)

    for x in range(9, 18):
        yf_lip = 23 if (10 <= x <= 16) else 22
        put_px(img, x, yf_lip, kuro[0])
        put_px(img, x, yf_lip + 1, kuro[4] if x < 14 else kuro[3])

    return img


def validate_sprite(sprite_id, img):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected (32, 32), got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-moon-slice-rocker": build_moon_slice_rocker(),
        "fa-giant-spell-top": build_giant_spell_top(),
        "fa-lightning-bolt-lamp": build_lightning_bolt_lamp(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()