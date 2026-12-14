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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    w, h = img.size
    ix, iy = int(round(x)), int(round(y))
    if 0 <= ix < w and 0 <= iy < h:
        img.putpixel((ix, iy), col)


def get_a(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))[3]
    return 0


def draw_line(img, x0, y0, x1, y1, col):
    x0, y0 = int(round(x0)), int(round(y0))
    x1, y1 = int(round(x1)), int(round(y1))
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            put(img, x, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    x_min = max(0, int(math.floor(cx - rx - 1)))
    x_max = min(img.size[0] - 1, int(math.ceil(cx + rx + 1)))
    y_min = max(0, int(math.floor(cy - ry - 1)))
    y_max = min(img.size[1] - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / max(0.001, rx)
            dy = (y - cy) / max(0.001, ry)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def draw_contact_shadow(img, cx, cy, rx, ry):
    fill_ellipse(img, cx, cy, rx, ry, PAL["pavement"][0])
    if rx > 1.5 and ry > 1.0:
        fill_ellipse(img, cx, cy, rx - 1.2, max(0.8, ry - 0.8), PAL["soil"][0])


def apply_inner_silhouette_outline(layer, outline_col):
    w, h = layer.size
    to_outline = []
    for y in range(h):
        for x in range(w):
            if layer.getpixel((x, y))[3] == 255:
                if (
                    get_a(layer, x - 1, y) == 0
                    or get_a(layer, x + 1, y) == 0
                    or get_a(layer, x, y - 1) == 0
                    or get_a(layer, x, y + 1) == 0
                ):
                    to_outline.append((x, y))
    for x, y in to_outline:
        layer.putpixel((x, y), outline_col)


def composite_over(dst, src):
    w, h = dst.size
    for y in range(h):
        for x in range(w):
            px = src.getpixel((x, y))
            if px[3] == 255:
                dst.putpixel((x, y), px)


def build_sand_sunk_parasol():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Crooked soft contact shadow where the overturned canopy and scalloped rim settle into sand
    draw_contact_shadow(img, 16.0, 27.2, 12.2, 2.5)
    draw_contact_shadow(img, 22.0, 26.2, 6.8, 2.2)

    # 3D parametric model of an 8-gore overturned saffron parasol resting crookedly on its scalloped rim
    roll = math.radians(24.0)
    pitch_tilt = math.radians(7.0)
    cam_pitch = math.radians(42.0)

    cr, sr = math.cos(roll), math.sin(roll)
    cp, sp = math.cos(pitch_tilt), math.sin(pitch_tilt)
    sy_y = math.sin(cam_pitch)
    sy_z = math.cos(cam_pitch)

    cx, cy = 14.8, 17.6
    num_gores = 8
    theta_off = 0.24

    def canopy_3d(t, theta):
        gore_w = 2.0 * math.pi / num_gores
        rel = (theta - theta_off) % (2.0 * math.pi)
        gore_idx = int(rel // gore_w) % num_gores
        frac = (rel - gore_idx * gore_w) / gore_w
        scallop = math.sin(math.pi * frac)
        r_max = 11.3 + 2.0 * scallop
        r = t * r_max
        u = r * math.cos(theta)
        v = r * math.sin(theta)
        w = -5.7 * (1.0 - t * t) + 0.75 * (t ** 3) * scallop - 0.18 * t * (1.0 - scallop)
        return u, v, w, gore_idx, frac

    def xform(u, v, w):
        # Roll right (right rim drops toward ground, left rim rises)
        u1 = u * cr + w * sr
        v1 = v
        w1 = -u * sr + w * cr
        # Slight forward pitch toward viewer
        u2 = u1
        v2 = v1 * cp - w1 * sp
        w2 = v1 * sp + w1 * cp
        sx = cx + u2
        sy = cy + v2 * sy_y - w2 * sy_z
        # Flatten bottom slightly at ground plane y=28 to give sand-sunk resting weight
        if sy > 28.0:
            sy = 28.0
        depth = v2 * math.cos(cam_pitch) + w2 * math.sin(cam_pitch)
        return sx, sy, depth, u2, v2, w2

    saffron_shades = [
        PAL["orange"][1],  # deep shaded saffron-rust
        PAL["orange"][2],  # rich shaded saffron
        PAL["orange"][3],  # core saffron
        PAL["yellow"][3],  # warm golden saffron
        PAL["orange"][4],  # bright sunlit saffron
        PAL["orange"][5],  # pale saffron highlight
    ]

    canopy_layer = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(canopy_layer)

    n_t = 18
    n_th = 96
    quads = []
    for i in range(n_t):
        t0 = i / n_t
        t1 = (i + 1) / n_t
        tm = 0.5 * (t0 + t1)
        for j in range(n_th):
            th0 = 2.0 * math.pi * j / n_th
            th1 = 2.0 * math.pi * (j + 1) / n_th
            thm = 0.5 * (th0 + th1)

            p00 = xform(*canopy_3d(t0, th0)[:3])
            p10 = xform(*canopy_3d(t1, th0)[:3])
            p11 = xform(*canopy_3d(t1, th1)[:3])
            p01 = xform(*canopy_3d(t0, th1)[:3])

            # Screen cross product tells whether interior concave bowl or exterior dome faces camera
            ax, ay = p10[0] - p00[0], p10[1] - p00[1]
            bx, by = p01[0] - p00[0], p01[1] - p00[1]
            cross = ax * by - ay * bx
            is_interior = cross < 0

            _, _, _, g_idx, frac = canopy_3d(tm, thm)
            avg_depth = 0.25 * (p00[2] + p10[2] + p11[2] + p01[2])
            mx = 0.25 * (p00[0] + p10[0] + p11[0] + p01[0])
            my = 0.25 * (p00[1] + p10[1] + p11[1] + p01[1])

            if is_interior:
                # Inside concave bowl: bottom-right of bowl catches top-left light, upper-left lip is self-shaded
                lit = 0.48 + 0.24 * ((mx - 15.0) / 11.0) + 0.16 * ((my - 15.0) / 9.0)
                if g_idx % 2 == 0:
                    lit += 0.08
                else:
                    lit -= 0.06
                if tm > 0.86:
                    lit += 0.10
            else:
                # Front-left convex exterior wall: top-left lit, bottom-right shaded
                lit = 0.62 - 0.34 * ((mx - 8.0) / 14.0) - 0.26 * ((my - 18.0) / 10.0)
                if g_idx % 2 == 0:
                    lit += 0.10
                if frac < 0.09 or frac > 0.91:
                    lit -= 0.18

            idx = max(0, min(len(saffron_shades) - 1, int(round(lit * (len(saffron_shades) - 1)))))
            col = saffron_shades[idx]
            pts = [
                (int(round(p00[0])), int(round(p00[1]))),
                (int(round(p10[0])), int(round(p10[1]))),
                (int(round(p11[0])), int(round(p11[1]))),
                (int(round(p01[0])), int(round(p01[1]))),
            ]
            quads.append((avg_depth, is_interior, pts, col))

    quads.sort(key=lambda q: q[0])
    for _, _, pts, col in quads:
        cdraw.polygon(pts, fill=col)

    # Material-matched dark saffron outline around outer canopy silhouette
    apply_inner_silhouette_outline(canopy_layer, PAL["orange"][0])

    # Crisp scalloped rim border loop separating upturned interior from curved front exterior face
    rim_pts = []
    for j in range(120):
        th = 2.0 * math.pi * j / 120.0
        u, v, w, _, frac = canopy_3d(1.0, th)
        sx, sy, _, _, v2, _ = xform(u, v, w)
        rim_pts.append((sx, sy, v2, frac))

    for j in range(len(rim_pts)):
        sx, sy, v2, frac = rim_pts[j]
        ix, iy = int(round(sx)), int(round(sy))
        if v2 > 1.2:
            # Front overhanging scalloped edge: dark saffron outline below + bright saffron lip above
            put(canopy_layer, ix, min(28, iy + 1), PAL["orange"][0])
            if 0.2 < frac < 0.8 and sx < 20:
                put(canopy_layer, ix, iy, PAL["orange"][5])
            else:
                put(canopy_layer, ix, iy, PAL["orange"][4])
        else:
            # Back scalloped rim silhouette
            put(canopy_layer, ix, iy, PAL["orange"][0])
            if 0.25 < frac < 0.75 and iy + 1 < 28:
                put(canopy_layer, ix, iy + 1, PAL["orange"][4] if sx < 17 else PAL["orange"][3])

    composite_over(img, canopy_layer)

    # Dark wooden ribs radiating inside the upturned bowl + stretcher struts converging beneath short hooked handle
    hub_pt = xform(0.0, 0.0, -5.3)
    collar_pt = xform(0.0, 0.0, -1.6)
    hx, hy = int(round(hub_pt[0])), int(round(hub_pt[1]))
    rx_c, ry_c = int(round(collar_pt[0])), int(round(collar_pt[1]))

    rib_tips = []
    rib_mids = []
    for k in range(num_gores):
        th = theta_off + k * (2.0 * math.pi / num_gores)
        ut, vt, wt, _, _ = canopy_3d(0.96, th)
        um, vm, wm, _, _ = canopy_3d(0.48, th)
        pt_tip = xform(ut, vt, wt)
        pt_mid = xform(um, vm, wm)
        rib_tips.append(pt_tip)
        rib_mids.append(pt_mid)

    # Draw main canopy ribs along the concave saffron surface
    for k in range(num_gores):
        tx, ty, _, _, v2, _ = rib_tips[k]
        mx, my = rib_mids[k][0], rib_mids[k][1]
        rib_col = PAL["darkwood"][2] if v2 < 0 else PAL["darkwood"][1]
        hi_col = PAL["darkwood"][4] if tx < 16 else PAL["darkwood"][3]
        draw_line(img, hx, hy, mx, my, rib_col)
        draw_line(img, mx, my, tx, ty, hi_col)
        put(img, tx, ty, PAL["darkwood"][0])

    # Draw stretcher struts converging from mid-ribs up to the runner collar on the shaft
    for k in range(num_gores):
        mx, my, md = rib_mids[k][0], rib_mids[k][1], rib_mids[k][4]
        strut_col = PAL["darkwood"][3] if md >= 0 else PAL["darkwood"][1]
        draw_line(img, mx, my, rx_c, ry_c, strut_col)

    # Central hub and runner collar
    fill_rect(img, hx - 1, hy - 1, hx + 1, hy + 1, PAL["darkwood"][1])
    put(img, hx, hy, PAL["darkwood"][4])

    # Short crooked wooden shaft rising from hub through runner collar up to hooked J-handle
    top_pt = xform(0.0, 0.0, 9.6)
    sx0, sy0 = hx, hy
    sx1, sy1 = int(round(top_pt[0])), int(round(top_pt[1]))

    # Shaft outline + lit core
    draw_line(img, sx0 - 1, sy0, sx1 - 1, sy1, PAL["darkwood"][0])
    draw_line(img, sx0 + 1, sy0, sx1 + 1, sy1, PAL["darkwood"][0])
    draw_line(img, sx0, sy0, sx1, sy1, PAL["darkwood"][4])
    # Runner collar ring where ribs converge beneath the handle
    fill_rect(img, rx_c - 1, ry_c - 1, rx_c + 1, ry_c + 1, PAL["darkwood"][0])
    put(img, rx_c - 1, ry_c, PAL["darkwood"][4])
    put(img, rx_c, ry_c, PAL["wood"][5])

    # Short hooked wooden J-handle curving crookedly at the top of the shaft
    hook_layer = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    # Arch up and right from (sx1, sy1) -> apex -> downward hook tip
    hook_spine = [
        (sx1, sy1),
        (sx1 + 1, sy1 - 2),
        (sx1 + 2, sy1 - 3),
        (sx1 + 4, sy1 - 3),
        (sx1 + 5, sy1 - 2),
        (sx1 + 5, sy1),
        (sx1 + 4, sy1 + 1),
    ]
    for px, py in hook_spine:
        for oy in (-1, 0, 1):
            for ox in (-1, 0, 1):
                put(hook_layer, px + ox, py + oy, PAL["darkwood"][3])
    apply_inner_silhouette_outline(hook_layer, PAL["darkwood"][0])
    for idx_h, (px, py) in enumerate(hook_spine):
        col = PAL["wood"][5] if idx_h in (1, 2, 3) else PAL["darkwood"][5]
        put(hook_layer, px, py, col)
    # Rounded wooden finial tip on the hook end
    tx_h, ty_h = hook_spine[-1]
    put(hook_layer, tx_h, ty_h, PAL["wood"][6])

    composite_over(img, hook_layer)
    return img


def draw_ochre_leaf_divider(dst, cx, tip_y, base_y, half_w, lean=0):
    layer = Image.new("RGBA", dst.size, (0, 0, 0, 0))
    height = max(1, base_y - tip_y)

    for y in range(tip_y, base_y + 1):
        t = (y - tip_y) / float(height)
        # Pointed palm-frond leaf profile: sharp tip at top, wide ribbed fan belly in middle, tapered stem at rack slot
        if t < 0.62:
            s = t / 0.62
            w_f = half_w * math.sin(s * math.pi * 0.5) ** 0.85
        else:
            s = (t - 0.62) / 0.38
            w_f = half_w * (1.0 - 0.52 * (s ** 1.2))

        # Subtle palm-frond serration notches on the wide leaf fan edges
        if 0.25 < t < 0.72 and (y - tip_y) % 3 == 1:
            w_f = max(0.6, w_f - 0.45)

        row_cx = cx + lean * (1.0 - t)
        x0 = int(round(row_cx - w_f))
        x1 = int(round(row_cx + w_f))
        mid_x = int(round(row_cx))

        for x in range(x0, x1 + 1):
            dx = x - mid_x
            if dx < 0:
                # Top-left lit half of ochre palm leaf with diagonal frond rib highlights
                diag = (y + dx - tip_y) % 3
                if diag == 0 and t > 0.18:
                    col = PAL["yellow"][5]
                elif diag == 1:
                    col = PAL["yellow"][4]
                else:
                    col = PAL["yellow"][3]
            elif dx == 0:
                # Central leaf midrib
                col = PAL["yellow"][4] if t < 0.75 else PAL["yellow"][3]
            else:
                # Right shaded half of ochre leaf with frond rib grooves
                diag = (y - dx - tip_y) % 3
                if diag == 0 and t > 0.2:
                    col = PAL["yellow"][3]
                elif diag == 1:
                    col = PAL["yellow"][2]
                else:
                    col = PAL["yellow"][1]
            put(layer, x, y, col)

    apply_inner_silhouette_outline(layer, PAL["yellow"][0])
    # Re-sharpen crisp 1px pointed ochre apex & midrib gleam
    tip_x = int(round(cx + lean))
    put(layer, tip_x, tip_y, PAL["yellow"][0])
    if tip_y + 1 <= base_y:
        put(layer, tip_x, tip_y + 1, PAL["yellow"][5])
    if tip_y + 2 <= base_y:
        put(layer, tip_x, tip_y + 2, PAL["yellow"][4])

    composite_over(dst, layer)


def draw_turquoise_plate(dst, cx, top_y, bot_y, rx):
    layer = Image.new("RGBA", dst.size, (0, 0, 0, 0))
    cy = 0.5 * (top_y + bot_y)
    ry = 0.5 * (bot_y - top_y)

    # Standing edgewise at ~40 degrees in 3/4 view:
    # Back/right 2px ceramic rim thickness + front-left concave glazed turquoise dish face
    rim_shift = 1.8
    for y in range(int(top_y) - 1, int(bot_y) + 2):
        for x in range(int(cx - rx - 2), int(cx + rx + 4)):
            dx_f = (x - cx) / rx
            dy_f = (y - cy) / ry
            d_face = dx_f * dx_f + dy_f * dy_f

            dx_b = (x - (cx + rim_shift)) / rx
            dy_b = (y - (cy - 0.3)) / ry
            d_back = dx_b * dx_b + dy_b * dy_b

            if d_face <= 1.0:
                # Concave turquoise plate face
                r_norm = math.sqrt(d_face)
                if r_norm > 0.72:
                    # Raised outer plate rim lip (top-left bright, bottom-right shaded)
                    light = -0.65 * dx_f - 0.75 * dy_f
                    if light > 0.48:
                        col = PAL["teal"][5]
                    elif light > 0.05:
                        col = PAL["teal"][4]
                    elif light > -0.4:
                        col = PAL["teal"][3]
                    else:
                        col = PAL["teal"][2]
                elif r_norm > 0.56:
                    # Concave step ring dropping into the plate's central well
                    inner_lit = 0.65 * dx_f + 0.75 * dy_f
                    if inner_lit < -0.15:
                        col = PAL["teal"][1]  # cast shadow under upper-left inner rim
                    elif inner_lit > 0.35:
                        col = PAL["teal"][5]  # catch-light on opposite inner lip
                    else:
                        col = PAL["teal"][2]
                else:
                    # Smooth glazed central well
                    light = -0.55 * dx_f - 0.65 * dy_f
                    if light > 0.22:
                        col = PAL["teal"][4]
                    elif light > -0.22:
                        col = PAL["teal"][3]
                    else:
                        col = PAL["teal"][2]
                put(layer, x, y, col)
            elif d_back <= 1.0:
                # Exposed 2px edgewise ceramic thickness along top arch and right edge
                if dy_f < -0.35:
                    col = PAL["teal"][5]
                elif dy_f < 0.25:
                    col = PAL["teal"][3]
                else:
                    col = PAL["teal"][1]
                put(layer, x, y, col)

    apply_inner_silhouette_outline(layer, PAL["teal"][0])

    # Crisp interior ridge separating the plate face from its thick standing edge + ceramic glaze gleam
    for y in range(int(top_y) + 1, int(bot_y)):
        dy_f = (y - cy) / ry
        if abs(dy_f) < 0.92:
            x_edge = int(round(cx + rx * math.sqrt(max(0.0, 1.0 - dy_f * dy_f))))
            if get_a(layer, x_edge + 1, y) == 255 and get_a(layer, x_edge, y) == 255:
                put(layer, x_edge, y, PAL["teal"][2] if dy_f < 0 else PAL["teal"][1])

    # Specular ceramic highlight on upper-left curved rim
    put(layer, int(round(cx - rx * 0.45)), int(round(top_y + 2)), PAL["glass"][6])
    put(layer, int(round(cx - rx * 0.30)), int(round(top_y + 2)), PAL["teal"][5])
    put(layer, int(round(cx - rx * 0.55)), int(round(top_y + 3)), PAL["teal"][5])

    composite_over(dst, layer)


def build_palm_frond_fan_rack():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # Grounded soft contact shadow beneath low palmwood rack
    fill_rect(img, 3, 29, 44, 30, PAL["pavement"][0])
    fill_rect(img, 4, 28, 43, 29, PAL["soil"][0])
    put(img, 2, 29, PAL["pavement"][0])
    put(img, 45, 29, PAL["pavement"][0])

    # Back & 3/4 top plane of low palmwood rack (drawn before plates & leaf dividers)
    fill_rect(img, 2, 15, 45, 22, PAL["wood"][0])
    # Top surface of back rail
    for x in range(3, 45):
        top_c = PAL["cedar"][5] if (x < 24 and x % 5 != 0) else PAL["cedar"][4]
        if x > 36:
            top_c = PAL["wood"][6]
        put(img, x, 16, top_c)
        put(img, x, 17, PAL["wood"][3] if x < 34 else PAL["wood"][2])

    # Side end-blocks in 3/4 perspective
    for y in range(16, 22):
        put(img, 3, y, PAL["cedar"][5])
        put(img, 4, y, PAL["cedar"][4])
        put(img, 5, y, PAL["wood"][4])
        put(img, 42, y, PAL["wood"][4])
        put(img, 43, y, PAL["wood"][5])
        put(img, 44, y, PAL["wood"][3])

    # Dark recessed interior slot bed of the rack
    fill_rect(img, 6, 18, 41, 21, PAL["wood"][0])
    for x in range(7, 41):
        if x % 7 == 0:
            draw_line(img, x - 1, 18, x + 1, 21, PAL["wood"][3])
        else:
            put(img, x, 18, PAL["wood"][1])

    # Interleaved 3/4 slot order from back-right to front-left:
    # Outer right pointed ochre leaf -> Plate 3 -> Pointed Ochre Leaf 2 -> Plate 2 -> Pointed Ochre Leaf 1 -> Plate 1 -> Outer left leaf
    draw_ochre_leaf_divider(img, cx=43.0, tip_y=7, base_y=20, half_w=2.6, lean=1.2)
    draw_turquoise_plate(img, cx=36.5, top_y=3, bot_y=20, rx=5.2)
    draw_ochre_leaf_divider(img, cx=30.0, tip_y=4, base_y=20, half_w=3.8, lean=0.0)
    draw_turquoise_plate(img, cx=23.0, top_y=3, bot_y=20, rx=5.2)
    draw_ochre_leaf_divider(img, cx=16.0, tip_y=4, base_y=20, half_w=3.8, lean=0.0)
    draw_turquoise_plate(img, cx=9.5, top_y=3, bot_y=20, rx=5.2)
    draw_ochre_leaf_divider(img, cx=4.0, tip_y=7, base_y=20, half_w=2.6, lean=-1.2)

    # Front rail top plane & fibrous palmwood front apron enclosing the lower edges of the plates & dividers
    for x in range(6, 42):
        put(img, x, 20, PAL["wood"][0])

    # Lit top plane of the front rack rail (y = 21)
    put(img, 2, 21, PAL["wood"][0])
    put(img, 45, 21, PAL["wood"][0])
    for x in range(3, 45):
        if x < 18:
            c = PAL["cedar"][6] if x % 6 == 2 else PAL["cedar"][5]
        elif x < 34:
            c = PAL["cedar"][5] if x % 5 != 0 else PAL["cedar"][4]
        else:
            c = PAL["cedar"][4] if x % 4 != 0 else PAL["wood"][5]
        put(img, x, 21, c)

    # Front vertical face of low palmwood rack (y = 22..26)
    fill_rect(img, 2, 22, 45, 26, PAL["wood"][0])
    for y in range(22, 26):
        for x in range(3, 45):
            shade_r = 1 if x > 33 else 0
            if y == 22:
                base = PAL["cedar"][4] if shade_r == 0 else PAL["wood"][5]
                if (x + y) % 7 == 0:
                    base = PAL["cedar"][5]
            elif y == 23:
                base = PAL["wood"][5] if shade_r == 0 else PAL["wood"][4]
                if (x * 3) % 8 == 1:
                    base = PAL["cedar"][4]
            elif y == 24:
                base = PAL["wood"][4] if shade_r == 0 else PAL["wood"][3]
                if (x + 2) % 6 == 0:
                    base = PAL["wood"][3]
            else:
                base = PAL["wood"][3] if shade_r == 0 else PAL["wood"][2]
            put(img, x, y, base)

    # Joinery tenon posts & darkwood pegs aligned with the inner leaf dividers
    for px in (5, 16, 30, 42):
        put(img, px - 1, 22, PAL["wood"][3])
        put(img, px, 22, PAL["cedar"][4])
        put(img, px, 23, PAL["darkwood"][1])
        put(img, px, 24, PAL["wood"][2])

    # Three sturdy low palmwood feet under the rack
    for fx0, fx1 in ((3, 8), (21, 26), (39, 44)):
        fill_rect(img, fx0, 26, fx1, 28, PAL["wood"][0])
        for fx in range(fx0 + 1, fx1):
            lit_f = fx < 30
            put(img, fx, 26, PAL["wood"][4] if lit_f else PAL["wood"][3])
            put(img, fx, 27, PAL["wood"][3] if lit_f else PAL["wood"][2])

    return img


def draw_spoked_wheel(dst, cx, cy, rx, ry, is_far=False):
    layer = Image.new("RGBA", dst.size, (0, 0, 0, 0))

    # Solid wheel disk + 1px darkwood tire depth offset to bottom-right
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = math.sqrt(dx * dx + dy * dy)

            dx_t = (x - (cx + 0.9)) / rx
            dy_t = (y - (cy + 0.6)) / ry
            d_t = math.sqrt(dx_t * dx_t + dy_t * dy_t)

            if d <= 1.0:
                if d >= 0.68:
                    # Wooden wheel felloe rim
                    lit = -0.7 * dx - 0.7 * dy
                    if is_far:
                        col = PAL["wood"][5] if lit > 0.1 else PAL["wood"][3]
                    else:
                        if lit > 0.35:
                            col = PAL["cedar"][5]
                        elif lit > -0.1:
                            col = PAL["wood"][5]
                        else:
                            col = PAL["wood"][3]
                else:
                    # Dark recessed spoke window background
                    col = PAL["darkwood"][0] if is_far else PAL["wood"][0]
                put(layer, x, y, col)
            elif d_t <= 1.0:
                put(layer, x, y, PAL["darkwood"][2])

    apply_inner_silhouette_outline(layer, PAL["darkwood"][0])

    # 8 wooden spokes radiating from central hub
    spoke_col = PAL["wood"][4] if is_far else PAL["cedar"][4]
    spoke_sh = PAL["wood"][3] if is_far else PAL["wood"][4]
    for k in range(8):
        ang = k * (math.pi / 4.0)
        sx1 = cx + (rx * 0.72) * math.cos(ang)
        sy1 = cy + (ry * 0.72) * math.sin(ang)
        c = spoke_col if math.cos(ang) + math.sin(ang) < 0.2 else spoke_sh
        draw_line(layer, cx, cy, sx1, sy1, c)

    # Central palmwood axle hub
    icx, icy = int(round(cx)), int(round(cy))
    fill_rect(layer, icx - 1, icy - 1, icx + 1, icy + 1, PAL["wood"][3])
    put(layer, icx - 1, icy - 1, PAL["cedar"][5] if not is_far else PAL["wood"][5])
    put(layer, icx, icy - 1, PAL["wood"][5])
    put(layer, icx - 1, icy, PAL["wood"][5])
    put(layer, icx, icy, PAL["darkwood"][1])

    composite_over(dst, layer)


def build_desert_lentil_skip_cart():
    rng = random.Random(20261213)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # Soft contact shadows beneath near wheel, tipped front chute support, and spilled lentil mound
    draw_contact_shadow(img, 15.0, 28.0, 6.5, 2.0)
    draw_contact_shadow(img, 24.5, 26.2, 5.5, 2.0)
    draw_contact_shadow(img, 35.0, 27.6, 10.8, 2.5)

    # 1. Far palmwood wheel peeking above/behind the far side of the axle in 3/4 view
    draw_spoked_wheel(img, cx=23.0, cy=8.0, rx=5.0, ry=4.8, is_far=True)

    # 2. Two raised rear palmwood push-handles & crossbar (angled up because the cart tips forward)
    handles = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    # Far handle shaft
    for t_i in range(20):
        t = t_i / 19.0
        hx = 5.0 + t * 9.0
        hy = 3.5 + t * 4.5
        put(handles, hx, hy, PAL["cedar"][4])
        put(handles, hx, hy + 1, PAL["wood"][3])
        put(handles, hx, hy - 1, PAL["wood"][0])
        put(handles, hx, hy + 2, PAL["wood"][0])
    # Connecting handle crossbar in 3/4 depth
    draw_line(handles, 6, 4, 3, 9, PAL["cedar"][4])
    draw_line(handles, 7, 4, 4, 9, PAL["wood"][4])
    # Near handle shaft
    for t_i in range(22):
        t = t_i / 21.0
        hx = 2.5 + t * 9.5
        hy = 9.0 + t * 5.5
        put(handles, hx, hy, PAL["cedar"][5])
        put(handles, hx, hy + 1, PAL["wood"][5])
        put(handles, hx, hy + 2, PAL["wood"][2])
    apply_inner_silhouette_outline(handles, PAL["wood"][0])
    put(handles, 3, 9, PAL["cedar"][5])
    put(handles, 5, 4, PAL["cedar"][4])
    composite_over(img, handles)

    # 3. Tipped deep triangular palmwood skip bin (3/4 open top mouth + deep triangular near side wall)
    bin_back_layer = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(bin_back_layer)

    # 3/4 open top plane corners of the forward-tipped bin
    p_bn = (9, 11)   # back-near
    p_bf = (15, 5)   # back-far
    p_ff = (35, 10)  # front-far pouring corner
    p_fn = (31, 16)  # front-near pouring corner
    p_bot = (20, 25) # deep triangular bottom apex near axle

    # Open top mouth interior walls
    bdraw.polygon([p_bn, p_bf, p_ff, p_fn], fill=PAL["wood"][2])
    # Shaded back interior wall slope vs slightly lighter far interior plank wall
    bdraw.polygon([p_bn, p_bf, (20, 12), (16, 15)], fill=PAL["wood"][1])
    bdraw.polygon([p_bf, p_ff, (32, 14), (19, 10)], fill=PAL["wood"][3])
    draw_line(bin_back_layer, 15, 7, 34, 12, PAL["wood"][2])
    draw_line(bin_back_layer, 15, 9, 32, 13, PAL["wood"][1])

    # Remaining rust-orange lentils sliding forward inside the open bin mouth toward the pouring lip
    bdraw.polygon([(20, 13), (23, 9), (34, 10), (31, 16)], fill=PAL["orange"][2])
    bdraw.polygon([(23, 11), (26, 9), (34, 10), (32, 14)], fill=PAL["orange"][3])
    put(bin_back_layer, 27, 10, PAL["orange"][4])
    put(bin_back_layer, 30, 11, PAL["rooftile"][4])
    put(bin_back_layer, 25, 12, PAL["orange"][1])

    # Far & back top wooden rim planks
    draw_line(bin_back_layer, p_bn[0], p_bn[1], p_bf[0], p_bf[1], PAL["cedar"][5])
    draw_line(bin_back_layer, p_bn[0] + 1, p_bn[1], p_bf[0] + 1, p_bf[1], PAL["wood"][5])
    draw_line(bin_back_layer, p_bf[0], p_bf[1], p_ff[0], p_ff[1], PAL["cedar"][5])
    draw_line(bin_back_layer, p_bf[0], p_bf[1] + 1, p_ff[0], p_ff[1] + 1, PAL["cedar"][4])

    # Far front chute cheek below p_ff
    bdraw.polygon([p_ff, (34, 16), p_fn], fill=PAL["wood"][2])
    apply_inner_silhouette_outline(bin_back_layer, PAL["wood"][0])
    # Restore bright inner top bevel along far & back rim inside 1px outline
    draw_line(bin_back_layer, p_bf[0], p_bf[1] + 1, p_ff[0] - 1, p_ff[1] + 1, PAL["cedar"][5])
    draw_line(bin_back_layer, p_bn[0] + 1, p_bn[1], p_bf[0], p_bf[1] + 1, PAL["cedar"][5])
    composite_over(img, bin_back_layer)

    # 4. Spilling cascade & SINGLE rust-orange mound of lentils on the sand
    mound_layer = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    mdraw = ImageDraw.Draw(mound_layer)

    # Pouring lentil stream spilling out of the tipped chute (31,16)-(34,11) onto mound peak (35,17)
    mdraw.polygon([(29, 19), (30, 14), (34, 11), (36, 15), (38, 19)], fill=PAL["orange"][3])

    # Single cohesive conical/rounded mound of lentils (x = 25..45, y = 16..28)
    cx_m = 35.2
    hw_m = 10.2
    for x in range(25, 46):
        u = (x - cx_m) / hw_m
        if abs(u) <= 1.0:
            y_top = 16.3 + 9.6 * (u * u) * (0.82 + 0.18 * abs(u))
            y_bot = 28.4 - 2.3 * (u * u)
            for y in range(int(round(y_top)), int(round(y_bot)) + 1):
                put(mound_layer, x, y, PAL["orange"][2])

    # Shade & stipple the pouring cascade + single mound with rust-orange lentil grain volume
    rust_ramp = [
        PAL["brick"][2],     # 0: deep base occlusion
        PAL["orange"][1],    # 1: dark rust shadow
        PAL["rooftile"][3],  # 2: warm rust shadow-mid
        PAL["orange"][2],    # 3: rich rust-orange midtone
        PAL["red"][3],       # 4: warm reddish lentil midtone
        PAL["rooftile"][4],  # 5: lit rust-orange
        PAL["orange"][3],    # 6: bright rust-orange slope
        PAL["red"][4],       # 7: warm coral-rust highlight
        PAL["orange"][4],    # 8: sunlit lentil highlight
        PAL["rooftile"][5],  # 9: crisp top-left grain glint
    ]

    for y in range(10, 30):
        for x in range(25, 46):
            if get_a(mound_layer, x, y) == 255:
                if y < 17 and x < 36:
                    # Falling cascade shading
                    lit = 0.72 - 0.08 * (x - 31) - 0.03 * (y - 12)
                else:
                    nx = (x - 34.5) / 10.0
                    ny = (y - 21.5) / 7.5
                    lit = 0.54 - 0.36 * nx - 0.28 * ny

                # Structured granular lentil stipple
                grain = ((x * 5 + y * 3) % 7) - 3
                jitter = (rng.random() - 0.5) * 0.10
                val = lit + 0.045 * grain + jitter
                idx = max(0, min(len(rust_ramp) - 1, int(round(val * (len(rust_ramp) - 1)))))
                put(mound_layer, x, y, rust_ramp[idx])

    apply_inner_silhouette_outline(mound_layer, PAL["orange"][0])
    # Remove top-left outline right inside the pouring mouth so lentils flow seamlessly out of the bin
    for y in range(11, 16):
        for x in range(30, 34):
            if get_a(mound_layer, x, y) == 255:
                put(mound_layer, x, y, PAL["orange"][3] if (x + y) % 2 == 0 else PAL["orange"][4])

    composite_over(img, mound_layer)

    # 5. Deep triangular near side wall of the palmwood skip bin (overlaps near edge of pouring stream)
    near_wall = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ndraw = ImageDraw.Draw(near_wall)
    ndraw.polygon([p_bn, p_fn, p_bot], fill=PAL["wood"][4])

    # Plank seams & top-left directional lighting across the deep triangular palmwood side face
    for y in range(11, 26):
        for x in range(9, 32):
            if get_a(near_wall, x, y) == 255:
                # Distance below tilted top rim line: y_rim(x) = 11 + (x - 9) * (5 / 22)
                y_rim = 11.0 + (x - 9.0) * (5.0 / 22.0)
                d_rim = y - y_rim
                plank_pos = d_rim % 3.4
                lit_bias = (22 - x) * 0.025 + (19 - y) * 0.03

                if d_rim < 1.3:
                    col = PAL["cedar"][5] if x < 23 else PAL["cedar"][4]
                elif plank_pos < 0.75:
                    col = PAL["wood"][2]
                elif plank_pos < 1.55:
                    col = PAL["cedar"][4] if lit_bias > 0.05 else PAL["wood"][5]
                else:
                    if lit_bias > 0.12:
                        col = PAL["wood"][5]
                    elif lit_bias > -0.15:
                        col = PAL["wood"][4]
                    else:
                        col = PAL["wood"][3]
                put(near_wall, x, y, col)

    # Darkwood corner reinforcement cleats along the deep V-bottom & pouring tip
    for cx_b, cy_b in ((11, 13), (20, 23), (28, 16)):
        put(near_wall, cx_b, cy_b, PAL["darkwood"][2])
        put(near_wall, cx_b + 1, cy_b, PAL["cedar"][5])

    apply_inner_silhouette_outline(near_wall, PAL["wood"][0])
    # Keep bright 1px top-left lit wooden rim along the near top edge just inside the outline
    for x in range(10, 31):
        yr = int(round(11.0 + (x - 9.0) * (5.0 / 22.0))) + 1
        if get_a(near_wall, x, yr) == 255:
            put(near_wall, x, yr, PAL["cedar"][5] if x < 23 else PAL["cedar"][4])

    composite_over(img, near_wall)

    # 6. Near spoked palmwood wheel & axle cheek in foreground
    draw_spoked_wheel(img, cx=15.0, cy=23.0, rx=5.8, ry=5.5, is_far=False)

    return img


def validate_sprite(img, expected_size, sprite_id):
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
                        f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sand-sunk-parasol", (32, 32), build_sand_sunk_parasol()),
        ("fa-palm-frond-fan-rack", (48, 32), build_palm_frond_fan_rack()),
        ("fa-desert-lentil-skip-cart", (48, 32), build_desert_lentil_skip_cart()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()