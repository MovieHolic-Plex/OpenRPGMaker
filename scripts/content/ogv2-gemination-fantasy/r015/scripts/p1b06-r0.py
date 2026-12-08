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
ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put_px(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def ell_dist(x, y, cx, cy, rx, ry):
    return math.hypot((x - cx) / rx, (y - cy) / ry)


def is_boundary(mask, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def closest_on_polyline(px_x, px_y, pts):
    best_d2 = 1e18
    best_t = 0.0
    best_nx = 0.0
    best_ny = -1.0
    best_s = 0.0
    total_len = 0.0
    seg_lens = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        sl = math.hypot(x1 - x0, y1 - y0)
        seg_lens.append(sl)
        total_len += sl

    acc = 0.0
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        vx, vy = x1 - x0, y1 - y0
        sl = seg_lens[i]
        if sl < 1e-9:
            continue
        u = ((px_x - x0) * vx + (px_y - y0) * vy) / (sl * sl)
        u_clamped = max(0.0, min(1.0, u))
        cx = x0 + u_clamped * vx
        cy = y0 + u_clamped * vy
        dx = px_x - cx
        dy = px_y - cy
        d2 = dx * dx + dy * dy
        if d2 < best_d2:
            best_d2 = d2
            best_s = acc + u_clamped * sl
            best_t = best_s / max(1e-9, total_len)
            tx, ty = vx / sl, vy / sl
            best_nx, best_ny = -ty, tx
            if best_ny > 0:
                best_nx, best_ny = -best_nx, -best_ny
        acc += sl
    return math.sqrt(best_d2), best_t, best_s, best_nx, best_ny


def sample_cubic_bezier(p0, p1, p2, p3, steps=40):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (
            mt * mt * mt * p0[0]
            + 3 * mt * mt * t * p1[0]
            + 3 * mt * t * t * p2[0]
            + t * t * t * p3[0]
        )
        y = (
            mt * mt * mt * p0[1]
            + 3 * mt * mt * t * p1[1]
            + 3 * mt * t * t * p2[1]
            + t * t * t * p3[1]
        )
        pts.append((x, y))
    return pts


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_survey_reel(rng):
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    yel = PAL["yellow"]
    red = PAL["red"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    cx, cy = 14.5, 10.5
    rx_out, ry_out = 12.6, 7.5
    rx_in, ry_in = 5.7, 3.5
    drop = 5.5
    cy_bot = cy + drop

    # 1. Ground contact shadow under coil and foreground rope/toggle
    for y in range(h):
        for x in range(w):
            d_sh = ell_dist(x, y, cx + 0.8, cy_bot + 1.2, rx_out + 0.4, ry_out + 0.4)
            if d_sh <= 1.0:
                put_px(px, w, h, x, y, asp[0] if d_sh < 0.90 else pav[0])

    rope_in_pts = sample_cubic_bezier(
        (5.5, 20.5), (7.5, 26.2), (13.0, 27.2), (18.8, 26.2), steps=32
    )
    rope_out_pts = sample_cubic_bezier(
        (20.2, 26.0), (23.2, 26.8), (25.5, 28.6), (28.5, 27.0), steps=24
    )

    for pts in (rope_in_pts, rope_out_pts):
        for y in range(19, 31):
            for x in range(2, 31):
                d, _, _, _, _ = closest_on_polyline(x, y - 1.2, pts)
                if d <= 1.9:
                    if px[x, y][3] == 0:
                        put_px(px, w, h, x, y, pav[0] if d > 1.2 else asp[0])

    # Shadow under red wooden toggle
    tog_a = (21.2, 22.3)
    tog_b = (17.8, 29.3)
    for y in range(21, 32):
        for x in range(15, 25):
            d, _, _, _, _ = closest_on_polyline(x - 0.6, y - 1.0, [tog_a, tog_b])
            if d <= 2.3 and px[x, y][3] == 0:
                put_px(px, w, h, x, y, asp[0] if d < 1.6 else pav[0])

    # 2. Build coil & center hole masks
    hole_mask = set()
    coil_mask = set()
    top_ring_mask = set()

    for y in range(h):
        for x in range(w):
            d_in_t = ell_dist(x, y, cx, cy, rx_in, ry_in)
            d_out_t = ell_dist(x, y, cx, cy, rx_out, ry_out)
            d_out_b = ell_dist(x, y, cx, cy_bot, rx_out, ry_out)
            in_extrusion = (
                d_out_t <= 1.0
                or d_out_b <= 1.0
                or (abs(x - cx) <= rx_out and cy <= y <= cy_bot)
            )
            if d_in_t <= 1.0:
                hole_mask.add((x, y))
            elif in_extrusion:
                coil_mask.add((x, y))
                if d_out_t <= 1.0:
                    top_ring_mask.add((x, y))

    # 3. Fill wide dark center hole (recessed inner coil wall + dark void floor)
    for (x, y) in hole_mask:
        d_in_b = ell_dist(x, y, cx, cy_bot, rx_in, ry_in)
        if d_in_b <= 1.05 or y >= 12:
            # Deep dark ground void inside the wide center hole
            if x >= 15 and y >= 13 and d_in_b < 0.7:
                put_px(px, w, h, x, y, ink[1])
            else:
                put_px(px, w, h, x, y, ink[0])
        else:
            # Upper curved inner back wall of the coil inside the hole
            if y <= 8 or (y == 10):
                put_px(px, w, h, x, y, yel[0])
            elif x < 14:
                put_px(px, w, h, x, y, ink[0] if x < 12 else yel[0])
            else:
                put_px(px, w, h, x, y, yel[2] if (x >= 17 and y == 9) else yel[1])

    # 4. Shade fat yellow rope coil (top plane concentric windings + front stacked strands)
    full_disc_mask = coil_mask | hole_mask
    for (x, y) in coil_mask:
        outer_edge = is_boundary(full_disc_mask, x, y)
        inner_edge = any(
            (x + dx, y + dy) in hole_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if outer_edge or inner_edge:
            put_px(px, w, h, x, y, yel[0])
            continue

        nx = (x - cx) / rx_out
        if (x, y) in top_ring_mask:
            ny = (y - cy) / ry_out
            d_out_t = ell_dist(x, y, cx, cy, rx_out, ry_out)
            u = max(0.0, min(1.0, (d_out_t - 0.45) / 0.55))

            # 3 concentric rope turns on top plane
            groove = abs(u - 0.33) < 0.055 or abs(u - 0.67) < 0.055
            winding_idx = 0 if u < 0.33 else (1 if u < 0.67 else 2)
            theta = math.atan2(ny, nx)
            twist = math.sin(theta * 16.0 + winding_idx * 2.0)

            light = -(0.62 * nx + 0.72 * ny)
            front_bevel = (x, y + 1) in coil_mask and (x, y + 1) not in top_ring_mask

            if groove:
                shade = 2 if light > 0.1 else 1
            else:
                base = 3.5 + 1.35 * light + 0.32 * twist
                if front_bevel and nx < 0.35:
                    base += 0.65
                shade = int(round(base))
            shade = max(1, min(5, shade))
            put_px(px, w, h, x, y, yel[shade])
        else:
            # Front vertical face showing 3 stacked fat rope layers
            ratio_x = min(0.999, abs(x - cx) / rx_out)
            y_top_front = cy + ry_out * math.sqrt(max(0.0, 1.0 - ratio_x * ratio_x))
            dy = y - y_top_front

            layer_groove = abs(dy - 1.85) < 0.42 or abs(dy - 3.7) < 0.42
            layer_idx = 0 if dy < 1.85 else (1 if dy < 3.7 else 2)
            twist_notch = ((x + layer_idx * 2) % 3) == 0

            horiz_light = -0.75 * nx + 0.15
            if layer_groove:
                shade = 1 if nx < 0.25 else 0
                if shade == 0:
                    shade = 1
            else:
                strand_pos = (dy % 1.85) / 1.85
                strand_round = 0.45 if strand_pos < 0.48 else -0.25
                base = 3.0 + 1.3 * horiz_light + strand_round - (0.45 if twist_notch else 0.0)
                shade = max(1, min(5, int(round(base))))
            put_px(px, w, h, x, y, yel[shade])

    # Random tiny fiber glint texture on sunlit upper-left coil
    for _ in range(5):
        tx = rng.randint(5, 13)
        ty = rng.randint(5, 9)
        if (tx, ty) in top_ring_mask and px[tx, ty] == yel[4]:
            put_px(px, w, h, tx, ty, yel[5])

    # 5. Incoming loose rope end unwinding from lower-left front of coil into toggle
    in_mask = set()
    in_info = {}
    for y in range(19, 31):
        for x in range(4, 21):
            d, t, s, _, _ = closest_on_polyline(x, y, rope_in_pts)
            if d <= 1.75:
                in_mask.add((x, y))
                in_info[(x, y)] = (d, t, s)

    for (x, y) in in_mask:
        _, t, s = in_info[(x, y)]
        # Seamless merge at coil origin
        if t < 0.14 and (x, y) in coil_mask and not is_boundary(full_disc_mask, x, y):
            continue
        if is_boundary(in_mask, x, y) and not (t < 0.10 and (x, y - 1) in coil_mask):
            put_px(px, w, h, x, y, yel[0])
        else:
            upper = (x, y - 1) not in in_mask or is_boundary(in_mask, x, y - 1)
            twist_tick = (int(round(s)) % 3) == 0
            if upper:
                put_px(px, w, h, x, y, yel[3] if twist_tick else yel[4])
            else:
                put_px(px, w, h, x, y, yel[2] if twist_tick else yel[3])

    # 6. Red wooden toggle angled across the rope
    tog_mask = set()
    tog_meta = {}
    ax, ay = tog_a
    bx, by = tog_b
    vx, vy = bx - ax, by - ay
    vlen = math.hypot(vx, vy)
    ux, uy = vx / vlen, vy / vlen
    # Normal pointing top-left toward light source
    lnx, lny = uy, -ux
    if lnx > 0:
        lnx, lny = -lnx, -lny

    for y in range(20, 32):
        for x in range(15, 25):
            px_dx, px_dy = x - ax, y - ay
            proj = px_dx * ux + px_dy * uy
            t = proj / vlen
            if -0.06 <= t <= 1.06:
                tc = max(0.0, min(1.0, t))
                perp = px_dx * lnx + px_dy * lny
                waist_r = 1.95 + 0.45 * math.sin(math.pi * tc)
                if abs(perp) <= waist_r and -0.4 <= proj <= vlen + 0.4:
                    tog_mask.add((x, y))
                    tog_meta[(x, y)] = (tc, perp, waist_r)

    for (x, y) in tog_mask:
        if is_boundary(tog_mask, x, y):
            put_px(px, w, h, x, y, red[0])
            continue
        tc, perp, wr = tog_meta[(x, y)]
        norm_p = perp / max(0.1, wr)
        if tc < 0.16:
            # Lit top-right turned end bevel
            put_px(px, w, h, x, y, red[5] if norm_p > 0.0 else red[4])
        elif tc > 0.85:
            # Front-left turned wood end face
            put_px(px, w, h, x, y, red[3] if norm_p > 0.0 else red[2])
        else:
            ring_groove = abs(tc - 0.25) < 0.06 or abs(tc - 0.75) < 0.06
            if norm_p > 0.32:
                sh = 4 if ring_groove else 5
            elif norm_p > -0.25:
                sh = 2 if ring_groove else 3
            else:
                sh = 1 if norm_p < -0.55 else 2
            put_px(px, w, h, x, y, red[sh])

    # Dark center eyelet socket on toggle where forward rope threads out
    put_px(px, w, h, 20, 25, red[0])
    put_px(px, w, h, 20, 26, red[0])
    put_px(px, w, h, 19, 26, red[1])

    # 7. Exiting loose rope end snaking forward out of the red wooden toggle
    out_mask = set()
    out_info = {}
    for y in range(23, 31):
        for x in range(19, 31):
            d, t, s, _, _ = closest_on_polyline(x, y, rope_out_pts)
            rad = 1.72 if t < 0.85 else 1.45
            if d <= rad:
                out_mask.add((x, y))
                out_info[(x, y)] = (d, t, s)

    for (x, y) in out_mask:
        _, t, s = out_info[(x, y)]
        if is_boundary(out_mask, x, y):
            if t < 0.12 and (x, y) in tog_mask:
                put_px(px, w, h, x, y, red[0])
            else:
                put_px(px, w, h, x, y, yel[0])
        else:
            upper = (x, y - 1) not in out_mask or is_boundary(out_mask, x, y - 1)
            twist_tick = (int(round(s)) % 3) == 1
            if t > 0.88:
                put_px(px, w, h, x, y, yel[2])
            elif upper:
                put_px(px, w, h, x, y, yel[5] if (not twist_tick and t < 0.55) else yel[4])
            else:
                put_px(px, w, h, x, y, yel[2] if twist_tick else yel[3])

    return img


def draw_cylinder_section(px, w, h, cx, cy_top, rx, ry, drop, ramp, cast_shadow_top=0.0):
    mask = set()
    top_mask = set()
    cy_bot = cy_top + drop
    for y in range(max(0, int(cy_top - ry - 2)), min(h, int(cy_bot + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 3))):
            dt = ell_dist(x, y, cx, cy_top, rx, ry)
            db = ell_dist(x, y, cx, cy_bot, rx, ry)
            if dt <= 1.0 or db <= 1.0 or (abs(x - cx) <= rx and cy_top <= y <= cy_bot):
                mask.add((x, y))
                if dt <= 1.0:
                    top_mask.add((x, y))

    for (x, y) in mask:
        if is_boundary(mask, x, y):
            put_px(px, w, h, x, y, ramp[0])
            continue
        nx = (x - cx) / rx
        if (x, y) in top_mask:
            ny = (y - cy_top) / max(0.5, ry)
            light = -(0.60 * nx + 0.70 * ny)
            front_lip = (x, y + 1) in mask and (x, y + 1) not in top_mask
            val = 3.4 + 1.3 * light + (0.7 if (front_lip and nx < 0.35) else 0.0)
            sh = max(1, min(len(ramp) - 1, int(round(val))))
            put_px(px, w, h, x, y, ramp[sh])
        else:
            # Cylindrical vertical wall shaded with top-left light (peak highlight at nx ~ -0.45)
            cyl = math.cos((nx + 0.45) * 1.65)
            val = 1.6 + 2.7 * max(0.0, cyl)
            if y - cy_top < cast_shadow_top:
                val -= 1.1
            sh = max(1, min(len(ramp) - 2, int(round(val))))
            put_px(px, w, h, x, y, ramp[sh])
    return mask, top_mask


def draw_dungeon_pump(rng):
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    grn = PAL["green"]
    red = PAL["red"]
    stl = PAL["steel"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    cx = 14.5

    # 1. Ground contact shadow under broad foot
    for y in range(34, 48):
        for x in range(3, 28):
            d = ell_dist(x, y, cx + 0.8, 42.2, 10.3, 4.8)
            if d <= 1.0:
                put_px(px, w, h, x, y, asp[0] if d < 0.88 else pav[0])

    # 2. Broad cast-iron foot in 3/4 view (large visible top elliptical flange + thick rim)
    foot_mask, foot_top = draw_cylinder_section(
        px, w, h, cx=cx, cy_top=39.5, rx=9.6, ry=4.6, drop=2.5, ramp=grn
    )
    # Cast shadow from pump column onto bottom-right of foot top plane
    for (x, y) in foot_top:
        if not is_boundary(foot_mask, x, y) and x > 15 and y > 38:
            d_col = ell_dist(x, y, cx + 2.2, 39.8, 6.2, 3.0)
            if d_col < 1.0:
                put_px(px, w, h, x, y, grn[1] if d_col < 0.65 else grn[2])

    # Four steel anchor bolts on the broad foot's 3/4 top surface
    bolt_coords = [(7, 39), (10, 42), (18, 42), (21, 38)]
    for bx, by in bolt_coords:
        put_px(px, w, h, bx, by, stl[6])
        put_px(px, w, h, bx + 1, by, stl[4])
        put_px(px, w, h, bx, by + 1, stl[2])
        put_px(px, w, h, bx + 1, by + 1, stl[0])

    # Stepped pedestal collar bridging broad foot to main barrel
    ped_mask, _ = draw_cylinder_section(
        px, w, h, cx=cx, cy_top=36.5, rx=6.5, ry=2.8, drop=2.0, ramp=grn
    )
    # Soften internal top seam of pedestal where barrel sits
    for (x, y) in ped_mask:
        if y <= 38 and abs(x - cx) < 4.5 and not is_boundary(ped_mask, x, y):
            nx = (x - cx) / 6.5
            put_px(px, w, h, x, y, grn[3] if nx < 0 else grn[2])

    # 3. Main vertical green iron pump barrel
    barrel_mask, _ = draw_cylinder_section(
        px, w, h, cx=cx, cy_top=14.5, rx=4.8, ry=2.1, drop=21.2, ramp=grn, cast_shadow_top=4.2
    )
    # Replace harsh bottom black cut of barrel with dark green molding seam inside pedestal
    for x in range(10, 20):
        for y in range(35, 39):
            if (x, y) in barrel_mask and is_boundary(barrel_mask, x, y):
                if 10 < x < 19 and (x, y + 1) in ped_mask:
                    put_px(px, w, h, x, y, grn[1] if x >= 15 else grn[2])

    # Subtle dungeon cast-iron vertical seam / pitting texture on barrel
    for _ in range(7):
        tx = rng.randint(11, 17)
        ty = rng.randint(18, 34)
        if (tx, ty) in barrel_mask and not is_boundary(barrel_mask, tx, ty):
            cur = px[tx, ty]
            if cur == grn[3]:
                put_px(px, w, h, tx, ty, grn[2])
            elif cur == grn[4]:
                put_px(px, w, h, tx, ty, grn[3])

    # Mid-column bolted reinforcement ring
    ring_mask, _ = draw_cylinder_section(
        px, w, h, cx=cx, cy_top=27.2, rx=5.8, ry=2.3, drop=1.8, ramp=grn
    )
    # Keep barrel continuity above mid-ring without full black horizontal slash across lit left
    for (x, y) in ring_mask:
        if y <= 27 and 11 <= x <= 18 and (x, y - 1) in barrel_mask:
            if px[x, y] == grn[0] and 11 < x < 18:
                put_px(px, w, h, x, y, grn[2] if x < 15 else grn[1])
            elif y == 27 and 11 <= x <= 14:
                put_px(px, w, h, x, y, grn[5] if x == 12 else grn[4])

    # 4. Curved discharge spout on the left
    # Side mounting boss on left wall of barrel
    boss_mask = set()
    for y in range(18, 26):
        for x in range(8, 13):
            if ell_dist(x, y, 10.3, 21.6, 1.9, 3.3) <= 1.0:
                boss_mask.add((x, y))
    for (x, y) in boss_mask:
        if is_boundary(boss_mask, x, y):
            put_px(px, w, h, x, y, grn[1] if x >= 11 else grn[0])
        else:
            put_px(px, w, h, x, y, grn[4] if y < 21 else grn[2])

    spout_pts = sample_cubic_bezier(
        (9.8, 21.5), (4.6, 20.6), (3.8, 23.5), (3.8, 28.2), steps=30
    )
    spout_mask = set()
    spout_info = {}
    for y in range(17, 32):
        for x in range(1, 12):
            d, t, _, _, _ = closest_on_polyline(x, y, spout_pts)
            rad = 2.25 if t < 0.85 else 2.55
            if d <= rad:
                spout_mask.add((x, y))
                spout_info[(x, y)] = (d, t)
            # Flared nozzle bell lip at bottom of spout
            if ell_dist(x, y, 3.8, 28.6, 2.9, 1.6) <= 1.0:
                spout_mask.add((x, y))
                spout_info[(x, y)] = (0.5, 0.98)

    # Classic bucket-hook lug on top of curved spout elbow
    spout_mask.update({(6, 18), (6, 19), (7, 19)})
    spout_info[(6, 18)] = (1.5, 0.35)
    spout_info[(6, 19)] = (0.5, 0.35)
    spout_info[(7, 19)] = (1.0, 0.35)

    for (x, y) in spout_mask:
        _, t = spout_info[(x, y)]
        if is_boundary(spout_mask, x, y):
            if x >= 10 and (x, y) in barrel_mask:
                put_px(px, w, h, x, y, grn[1])
            else:
                put_px(px, w, h, x, y, grn[0])
            continue

        # Shade curved tube with clear lit top plane and shaded underside/right
        if (x, y) == (6, 19):
            put_px(px, w, h, x, y, grn[5])
        elif y >= 28:
            # Flared bell lip
            put_px(px, w, h, x, y, grn[4] if x <= 3 else (grn[3] if x == 4 else grn[2]))
        elif t < 0.55:
            # Horizontal/arching top section of spout
            if y <= 20:
                put_px(px, w, h, x, y, grn[5] if x in (5, 6, 7) else grn[4])
            elif y == 21:
                put_px(px, w, h, x, y, grn[4] if x < 8 else grn[3])
            elif y == 22:
                put_px(px, w, h, x, y, grn[2])
            else:
                put_px(px, w, h, x, y, grn[1])
        else:
            # Vertical downward bend of spout
            if x <= 2:
                put_px(px, w, h, x, y, grn[4])
            elif x == 3:
                put_px(px, w, h, x, y, grn[4] if y < 25 else grn[3])
            elif x == 4:
                put_px(px, w, h, x, y, grn[2])
            else:
                put_px(px, w, h, x, y, grn[1])

    # Dark hollow discharge opening under spout nozzle
    put_px(px, w, h, 3, 29, ink[0])
    put_px(px, w, h, 4, 29, ink[0])
    put_px(px, w, h, 2, 29, grn[0])
    put_px(px, w, h, 5, 29, grn[0])

    # 5. Wide top flanged bonnet/cap in 3/4 view + right fulcrum bracket lug
    # Right fulcrum hinge bracket block
    draw.rectangle([20, 8, 24, 13], fill=grn[0])
    draw.rectangle([21, 9, 23, 10], fill=grn[4])
    draw.rectangle([21, 11, 23, 12], fill=grn[2])

    cap_mask, cap_top = draw_cylinder_section(
        px, w, h, cx=cx, cy_top=10.5, rx=7.2, ry=3.8, drop=2.4, ramp=grn
    )
    # Extra rim highlight along front-left edge of wide top plane
    for (x, y) in cap_top:
        if not is_boundary(cap_mask, x, y) and (x, y + 1) not in cap_top and 9 <= x <= 14:
            put_px(px, w, h, x, y, grn[5])

    # Central raised stuffing-box gland boss on top plane
    gland_mask, _ = draw_cylinder_section(
        px, w, h, cx=cx, cy_top=9.6, rx=2.9, ry=1.6, drop=1.2, ramp=grn
    )
    for (x, y) in gland_mask:
        if is_boundary(gland_mask, x, y) and y >= 10:
            put_px(px, w, h, x, y, grn[1])

    # 6. Vertical polished steel plunger rod rising out of top stuffing box
    for y in range(5, 11):
        put_px(px, w, h, 13, y, stl[0])
        put_px(px, w, h, 14, y, stl[6] if y < 9 else stl[5])
        put_px(px, w, h, 15, y, stl[3])
        put_px(px, w, h, 16, y, stl[0])

    # 7. Long red handle arching from top plunger clevis and bent sharply down on the right
    handle_arm1 = [(14.5, 4.8), (18.8, 6.4), (22.5, 9.2), (24.6, 11.8)]
    handle_arm2 = sample_cubic_bezier(
        (24.6, 11.8), (26.3, 17.5), (27.8, 26.5), (28.5, 35.8), steps=32
    )
    handle_pts = handle_arm1 + handle_arm2[1:]

    handle_mask = set()
    handle_meta = {}
    for y in range(2, 40):
        for x in range(12, 32):
            d, t, _, nx_h, ny_h = closest_on_polyline(x, y, handle_pts)
            rad = 1.95 if t < 0.14 else (1.80 if t < 0.35 else 1.68)
            if d <= rad:
                handle_mask.add((x, y))
                handle_meta[(x, y)] = (t, nx_h, ny_h)
            # Bulbous counterweight grip knob at lower tip of handle
            if ell_dist(x, y, 28.5, 36.2, 2.1, 2.5) <= 1.0:
                handle_mask.add((x, y))
                handle_meta[(x, y)] = (0.98, -1.0, 0.0)
            # Rounded clevis knuckle at top plunger joint
            if ell_dist(x, y, 14.5, 4.8, 2.2, 1.9) <= 1.0:
                handle_mask.add((x, y))
                handle_meta[(x, y)] = (0.02, 0.0, -1.0)

    for (x, y) in handle_mask:
        if is_boundary(handle_mask, x, y):
            put_px(px, w, h, x, y, red[0])
            continue
        t, _, _ = handle_meta[(x, y)]
        if y >= 34:
            # Bottom grip ball shaded top-left to bottom-right
            dx_b = x - 28.5
            dy_b = y - 36.2
            l_ball = -(0.65 * dx_b + 0.65 * dy_b)
            sh = 5 if l_ball > 0.9 else (4 if l_ball > 0.2 else (3 if l_ball > -0.6 else 2))
            put_px(px, w, h, x, y, red[sh])
        elif t < 0.36:
            # Upper lever arm across top & bend
            top_edge = (x, y - 1) not in handle_mask or is_boundary(handle_mask, x, y - 1)
            bot_edge = (x, y + 1) not in handle_mask or is_boundary(handle_mask, x, y + 1)
            if top_edge:
                put_px(px, w, h, x, y, red[5] if x < 22 else red[4])
            elif bot_edge:
                put_px(px, w, h, x, y, red[2])
            else:
                put_px(px, w, h, x, y, red[3])
        else:
            # Long bent-down right handle shaft: lit left bevel, shaded right bevel
            left_edge = (x - 1, y) not in handle_mask or is_boundary(handle_mask, x - 1, y)
            right_edge = (x + 1, y) not in handle_mask or is_boundary(handle_mask, x + 1, y)
            if left_edge:
                put_px(px, w, h, x, y, red[4] if y < 24 else red[3])
            elif right_edge:
                put_px(px, w, h, x, y, red[1] if y > 26 else red[2])
            else:
                put_px(px, w, h, x, y, red[3])

    # Crisp steel pivot pins at plunger clevis and fulcrum hinge
    put_px(px, w, h, 14, 4, stl[6])
    put_px(px, w, h, 15, 4, stl[3])
    put_px(px, w, h, 14, 5, stl[4])
    put_px(px, w, h, 15, 5, stl[0])

    put_px(px, w, h, 22, 9, stl[6])
    put_px(px, w, h, 23, 9, stl[3])
    put_px(px, w, h, 22, 10, stl[2])
    put_px(px, w, h, 23, 10, stl[0])

    return img


def draw_stone_chock(px, w, h, side):
    stn = PAL["stone"]
    mask = set()
    plane_map = {}

    # 3/4 wedge block extruded 7px in depth (upward in screen Y)
    depth = 7
    for x_local in range(0, 10):
        x = (2 + x_local) if side == "left" else (45 - x_local)
        # Outer flat shoulder (x_local 0..3), sloped inner cradle wedge (x_local 4..9)
        y_front_top = 22 if x_local <= 3 else (22 + (x_local - 3))
        y_front_bot = 28 if x_local <= 5 else 29
        y_back_top = y_front_top - depth

        for y in range(y_back_top, y_front_bot + 1):
            mask.add((x, y))
            if y < y_front_top:
                plane_map[(x, y)] = "top_flat" if x_local <= 3 else "top_slope"
            elif y == y_front_top:
                plane_map[(x, y)] = "bevel"
            else:
                plane_map[(x, y)] = "front"

    for (x, y) in mask:
        if is_boundary(mask, x, y):
            put_px(px, w, h, x, y, stn[0])
            continue
        p = plane_map[(x, y)]
        if side == "left":
            if p == "top_flat":
                put_px(px, w, h, x, y, stn[5])
            elif p == "top_slope":
                # Slopes down-right away from top-left light and tucks into pipe shadow
                put_px(px, w, h, x, y, stn[4] if x <= 7 else (stn[3] if x <= 9 else stn[2]))
            elif p == "bevel":
                put_px(px, w, h, x, y, stn[6] if x <= 6 else stn[4])
            else:
                sh = 3 if (x <= 5 and y <= 25) else (2 if y <= 27 else 1)
                if (x, y) in ((4, 26), (5, 26)):
                    sh = 1
                put_px(px, w, h, x, y, stn[sh])
        else:
            if p == "top_slope":
                # On right chock, inner wedge slopes up-right, facing top-left light
                put_px(px, w, h, x, y, stn[2] if x <= 38 else (stn[4] if x == 39 else stn[5]))
            elif p == "top_flat":
                put_px(px, w, h, x, y, stn[5] if x <= 43 else stn[4])
            elif p == "bevel":
                put_px(px, w, h, x, y, stn[6] if 40 <= x <= 43 else stn[4])
            else:
                sh = 2 if y <= 26 else 1
                if (x, y) in ((42, 25), (43, 25)):
                    sh = 1
                put_px(px, w, h, x, y, stn[sh])


def draw_single_terracotta_pipe(
    px, w, h, cx, cy_front, body_len, brk, ink, rng, shadowed_shoulders=None
):
    rx_body, ry_body = 6.6, 5.3
    rx_bell, ry_bell = 7.5, 6.1
    rx_bore, ry_bore = 3.8, 3.1

    cy_collar_back = cy_front - 2.0
    cy_back = cy_front - body_len

    pipe_mask = set()
    collar_mask = set()
    front_face_mask = set()
    bore_mask = set()

    for y in range(h):
        for x in range(w):
            # Receding cylindrical terracotta barrel
            in_barrel = False
            for step in range(int(body_len * 2) + 1):
                cy_s = cy_back + (step / (body_len * 2)) * (cy_collar_back - cy_back)
                if ell_dist(x, y, cx, cy_s, rx_body, ry_body) <= 1.0:
                    in_barrel = True
                    break

            # Thicker front socket/bell collar (2px deep at mouth)
            in_collar = False
            for step in range(5):
                cy_s = cy_collar_back + (step / 4.0) * 2.0
                if ell_dist(x, y, cx, cy_s, rx_bell, ry_bell) <= 1.0:
                    in_collar = True
                    break

            in_front = ell_dist(x, y, cx, cy_front, rx_bell, ry_bell) <= 1.0
            in_bore = ell_dist(x, y, cx, cy_front, rx_bore, ry_bore) <= 1.0

            if in_barrel or in_collar or in_front:
                pipe_mask.add((x, y))
                if in_collar or in_front:
                    collar_mask.add((x, y))
                if in_front:
                    front_face_mask.add((x, y))
                if in_bore:
                    bore_mask.add((x, y))

    # 1. Shade receding barrel & outer collar band (3/4 visible top & side cylinder surface)
    for (x, y) in pipe_mask:
        if (x, y) in front_face_mask:
            continue
        if is_boundary(pipe_mask, x, y):
            put_px(px, w, h, x, y, brk[0])
            continue

        in_col = (x, y) in collar_mask
        rx_cur = rx_bell if in_col else rx_body
        nx = (x - cx) / rx_cur

        # Top-left directional lighting across curved cylinder top plane
        cyl_light = math.cos((nx + 0.42) * 1.62)
        val = 2.0 + 3.4 * max(0.0, cyl_light)

        # Subtle circumferential terracotta rib band & collar step shadow
        if not in_col and (x, y + 1) in collar_mask:
            val -= 1.1
        elif not in_col and int(round(y + 0.4 * abs(x - cx))) % 4 == 0:
            val -= 0.45

        if in_col and nx < 0.25:
            val += 0.45

        # Cast shadow from upper stacked pipe if applicable
        if shadowed_shoulders is not None:
            scx, scy, srx, sry = shadowed_shoulders
            if ell_dist(x, y, scx, scy, srx, sry) <= 1.0:
                val -= 1.8

        # Subtle fired-clay grain speckle
        if rng.random() < 0.12:
            val += rng.choice((-0.45, 0.45))

        sh = max(1, min(6, int(round(val))))
        put_px(px, w, h, x, y, brk[sh])

    # 2. Shade thick circular front mouth facing forward
    ring_mask = front_face_mask - bore_mask
    for (x, y) in ring_mask:
        outer_b = is_boundary(pipe_mask, x, y)
        back_step = (x, y - 1) in pipe_mask and (x, y - 1) not in front_face_mask
        inner_b = any(
            (x + dx, y + dy) in bore_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )

        nx = (x - cx) / rx_bell
        ny = (y - cy_front) / ry_bell

        if outer_b:
            put_px(px, w, h, x, y, brk[0])
            continue

        if inner_b:
            # Top-left inner rim overhangs dark bore; bottom-right inner lip catches top-left light
            if nx + ny < 0.15:
                put_px(px, w, h, x, y, brk[0])
            else:
                put_px(px, w, h, x, y, brk[5] if (nx + ny > 0.55) else brk[4])
            continue

        # Thick flat/beveled circular terracotta wall face
        face_light = -(0.55 * nx + 0.55 * ny)
        val = 3.8 + 1.5 * face_light + (0.65 if (back_step and nx < 0.3) else 0.0)
        if shadowed_shoulders is not None:
            scx, scy, srx, sry = shadowed_shoulders
            if ell_dist(x, y, scx, scy, srx * 0.88, sry * 0.88) <= 1.0:
                val -= 1.3
        sh = max(2, min(6, int(round(val))))
        put_px(px, w, h, x, y, brk[sh])

    # 3. Shade deep hollow interior bore of pipe mouth
    for (x, y) in bore_mask:
        nx = (x - cx) / rx_bore
        ny = (y - cy_front) / ry_bore
        depth_grad = 0.55 * nx + 0.65 * ny
        if depth_grad < -0.15:
            put_px(px, w, h, x, y, ink[0])
        elif depth_grad < 0.35:
            put_px(px, w, h, x, y, brk[0])
        elif depth_grad < 0.78:
            put_px(px, w, h, x, y, brk[1])
        else:
            put_px(px, w, h, x, y, brk[2])


def draw_drain_pipe_stack(rng):
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    brk = PAL["brick"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Ground contact shadow spanning under stone chocks and bottom pipes
    draw.polygon([(3, 28), (45, 28), (46, 29), (44, 30), (4, 30), (2, 29)], fill=pav[0])
    draw.rectangle([4, 28, 43, 29], fill=asp[0])
    for x in range(11, 38):
        put_px(px, w, h, x, 30, pav[0] if x in (11, 23, 24, 37) else asp[0])

    # 2. Left and right cut-stone wedge chocks bracing the outer flanks
    draw_stone_chock(px, w, h, "left")
    draw_stone_chock(px, w, h, "right")

    # 3. Bottom two loose terracotta drainpipes (slight 1px depth offset for organic loose stack)
    # Cast-shadow zone from top-center pipe (cx=23.5, cy=13.5) onto inner upper shoulders
    draw_single_terracotta_pipe(
        px,
        w,
        h,
        cx=15.5,
        cy_front=22.5,
        body_len=7.5,
        brk=brk,
        ink=ink,
        rng=rng,
        shadowed_shoulders=(23.0, 14.5, 8.2, 7.2),
    )
    draw_single_terracotta_pipe(
        px,
        w,
        h,
        cx=31.5,
        cy_front=23.5,
        body_len=7.5,
        brk=brk,
        ink=ink,
        rng=rng,
        shadowed_shoulders=(24.0, 15.0, 8.5, 7.5),
    )

    # Deep crevice occlusion in the narrow bottom gap between the two lower pipes
    for y in range(25, 29):
        for x in (23, 24):
            if px[x, y][3] == 0 or px[x, y] in (asp[0], pav[0]):
                put_px(px, w, h, x, y, ink[0])

    # 4. Top-center terracotta drainpipe resting in the triangular saddle
    draw_single_terracotta_pipe(
        px,
        w,
        h,
        cx=23.5,
        cy_front=13.5,
        body_len=7.2,
        brk=brk,
        ink=ink,
        rng=rng,
        shadowed_shoulders=None,
    )

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    random.seed(20260401)
    rng = random.Random(20260401)

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-survey-reel", (32, 32), draw_survey_reel(rng)),
        ("fa-dungeon-pump", (32, 48), draw_dungeon_pump(rng)),
        ("fa-drain-pipe-stack", (48, 32), draw_drain_pipe_stack(rng)),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()