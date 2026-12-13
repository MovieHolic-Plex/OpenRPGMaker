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
VALID_RGBS = {rgb for ramp in PAL.values() for rgb in ramp}


def put(img, x, y, rgb):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), (rgb[0], rgb[1], rgb[2], 255))


def fill_ellipse_shadow(img, cx, cy, rx, ry, inner_rgb, outer_rgb):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 0.52:
                put(img, x, y, inner_rgb)
            elif d2 <= 1.0:
                put(img, x, y, outer_rgb)


def interp_curve(pts, x):
    if x <= pts[0][0]:
        return float(pts[0][1])
    if x >= pts[-1][0]:
        return float(pts[-1][1])
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        if x0 <= x <= x1:
            t = (x - x0) / float(x1 - x0)
            st = t * t * (3.0 - 2.0 * t)
            return y0 + (y1 - y0) * st
    return float(pts[-1][1])


def draw_solid_red_wheel(img, cx, cy, r_sq, is_far=False):
    red = PAL["red"]
    steel = PAL["steel"]
    r_lim = int(math.ceil(math.sqrt(r_sq))) + 1

    # 1px 3/4 rim depth offset to bottom-right
    for dy in range(-r_lim, r_lim + 1):
        for dx in range(-r_lim, r_lim + 1):
            if dx * dx + dy * dy <= r_sq:
                put(img, cx + dx + 1, cy + dy, red[0])

    mask = set()
    for dy in range(-r_lim, r_lim + 1):
        for dx in range(-r_lim, r_lim + 1):
            if dx * dx + dy * dy <= r_sq:
                mask.add((dx, dy))

    for (dx, dy) in mask:
        is_border = any(
            (dx + ox, dy + oy) not in mask
            for (ox, oy) in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        d2 = dx * dx + dy * dy
        if is_border:
            col = red[0]
        else:
            light = -0.7 * dx - 0.7 * dy
            if is_far:
                if light >= 1.8:
                    col = red[3]
                elif light >= -0.6:
                    col = red[2]
                else:
                    col = red[1]
            else:
                # Concentric wooden-disc groove just inside outer tire
                is_groove = (r_sq * 0.42 <= d2 <= r_sq * 0.56)
                if is_groove:
                    col = red[4] if light >= 1.2 else (red[2] if light >= -1.0 else red[1])
                else:
                    if light >= 2.8:
                        col = red[5]
                    elif light >= 1.0:
                        col = red[4]
                    elif light >= -1.2:
                        col = red[3]
                    elif light >= -2.8:
                        col = red[2]
                    else:
                        col = red[1]
        put(img, cx + dx, cy + dy, col)

    # Central metal axle hub
    for hy in range(-1, 2):
        for hx in range(-1, 2):
            if abs(hx) + abs(hy) <= 2:
                if hx == -1 and hy == -1:
                    hcol = steel[4] if is_far else steel[6]
                elif hx + hy <= 0:
                    hcol = steel[3] if is_far else steel[4]
                elif hx == 1 and hy == 1:
                    hcol = steel[0]
                else:
                    hcol = steel[1] if is_far else steel[2]
                put(img, cx + hx, cy + hy, hcol)


def draw_hibiscus(img, cx, cy, radius, phase_deg, stamen_dir=1):
    yel = PAL["yellow"]
    red = PAL["red"]
    org = PAL["orange"]
    phase = math.radians(phase_deg)
    lim = int(math.ceil(radius + 2))

    inside = {}
    for dy in range(-lim, lim + 1):
        for dx in range(-lim, lim + 1):
            dy_p = dy / 0.86
            dist = math.hypot(dx, dy_p)
            if dist > radius * 1.12:
                continue
            ang = math.atan2(dy_p, dx)
            best_k = -1
            best_margin = -999.0
            best_signed_da = 0.0
            for k in range(5):
                pang = phase + k * (2.0 * math.pi / 5.0)
                sda = ((ang - pang + math.pi) % (2.0 * math.pi)) - math.pi
                da = abs(sda)
                if da < 0.78:
                    lobe = math.cos(da * 2.0)
                    lobe = max(0.0, lobe) ** 0.65
                    rp = radius * (0.48 + 0.58 * lobe)
                    margin = rp - dist
                    if margin >= 0.0 and margin > best_margin:
                        best_margin = margin
                        best_k = k
                        best_signed_da = sda
            if best_k != -1:
                inside[(dx, dy)] = (dist, best_k, best_signed_da)

    for (dx, dy), (dist, k, sda) in inside.items():
        is_edge = any(
            (dx + ox, dy + oy) not in inside
            for (ox, oy) in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            col = yel[0]
        elif dist <= 1.2:
            col = red[1]
        elif dist <= 2.1:
            col = red[2] if (dx + dy) <= 0 else red[1]
        else:
            light = (-0.65 * dx - 0.75 * dy) / max(1.0, radius)
            # Subtle pinwheel overlap crease on one side of each petal
            overlap_shadow = -0.18 if sda > 0.34 else (0.10 if sda < -0.25 else 0.0)
            val = light + overlap_shadow
            if val >= 0.42:
                col = yel[5]
            elif val >= 0.08:
                col = yel[4]
            elif val >= -0.26:
                col = yel[3]
            else:
                col = yel[2]
        put(img, int(round(cx)) + dx, int(round(cy)) + dy, col)

    # Projecting hibiscus stamen filament + bright pollen tips
    ix, iy = int(round(cx)), int(round(cy))
    put(img, ix + stamen_dir, iy - 1, red[3])
    put(img, ix + 2 * stamen_dir, iy - 2, red[4])
    put(img, ix + 3 * stamen_dir, iy - 3, yel[5])
    put(img, ix + 2 * stamen_dir, iy - 3, org[5])


def make_flower_cart():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    soil = PAL["soil"]
    wood = PAL["wood"]
    blue = PAL["blue"]
    steel = PAL["steel"]
    fol = PAL["foliage"]
    yel = PAL["yellow"]

    # 1. Ground contact shadows (handle tip, far wheel, near wheel)
    fill_ellipse_shadow(img, 4.0, 28.0, 3.4, 1.5, soil[0], soil[1])
    fill_ellipse_shadow(img, 18.0, 27.0, 5.2, 1.6, soil[0], soil[1])
    fill_ellipse_shadow(img, 31.0, 29.2, 6.2, 1.8, soil[0], soil[1])

    # 2. Far solid red wheel (offset in 3/4 perspective under rising bow)
    draw_solid_red_wheel(img, 18, 22, 24, is_far=True)

    # 3. Wooden tow handle sloping from bow bracket down onto the sand
    steps = 24
    for i in range(steps + 1):
        t = i / float(steps)
        hx = int(round(13.0 * (1.0 - t) + 4.0 * t))
        hy = int(round(17.0 * (1.0 - t) + 26.0 * t))
        put(img, hx, hy - 1, wood[0])
        put(img, hx, hy, wood[5] if t < 0.6 else wood[4])
        put(img, hx + 1, hy, wood[3])
        put(img, hx, hy + 1, wood[2])
        put(img, hx + 1, hy + 1, wood[0])
        put(img, hx, hy + 2, wood[0])

    # Resting 3/4 T-bar handle & brass hitch ring on the sand
    tbar = [
        (1, 26, wood[0]), (2, 25, wood[0]), (3, 25, wood[0]), (4, 25, wood[0]),
        (2, 26, wood[5]), (3, 26, wood[6]), (4, 26, wood[4]), (5, 26, wood[0]),
        (1, 27, yel[0]), (2, 27, yel[4]), (3, 27, wood[3]), (4, 27, wood[2]),
        (5, 27, wood[3]), (6, 27, wood[0]),
        (2, 28, yel[0]), (3, 28, wood[0]), (4, 28, wood[0]), (5, 28, wood[0]),
    ]
    for tx, ty, tc in tbar:
        put(img, tx, ty, tc)

    # Steel bow hitch bracket
    for bx in range(12, 15):
        for by in range(16, 19):
            bcol = steel[0] if (bx == 12 or by == 18) else (steel[4] if by == 16 else steel[2])
            put(img, bx, by, bcol)

    # 4. Pointed blue split-hull (3/4 top deck opening + curved clinker front planks)
    far_pts = [(9, 12), (14, 10), (22, 8), (34, 8), (42, 9), (46, 11)]
    near_pts = [(10, 15), (16, 16), (25, 17), (36, 17), (43, 16), (45, 13)]
    keel_pts = [(10, 15), (18, 19), (25, 23), (37, 23), (42, 22), (45, 16)]

    # Dark hull interior floor & foliage bed inside top plane
    for x in range(10, 46):
        yf = int(round(interp_curve(far_pts, x)))
        yn = int(round(interp_curve(near_pts, x)))
        for y in range(yf, yn + 1):
            put(img, x, y, wood[1])

    # Split-prow twin bow tips at x=8..11
    put(img, 8, 12, blue[0])
    put(img, 9, 11, wood[0])
    put(img, 9, 12, wood[5])
    put(img, 9, 13, blue[0])
    put(img, 9, 14, blue[0])
    put(img, 10, 14, wood[5])
    put(img, 9, 15, blue[0])

    # Far wooden gunwale rim
    for x in range(10, 47):
        yf = int(round(interp_curve(far_pts, x)))
        put(img, x, yf - 1, wood[0])
        put(img, x, yf, wood[5] if x < 34 else wood[4])
        put(img, x, yf + 1, wood[2])

    # Lush green hibiscus foliage filling the hull's 3/4 top plane
    random.seed(42)
    leaf_blobs = [
        (15, 12, 3.2), (19, 13, 3.5), (23, 12, 3.8), (27, 13, 3.6),
        (32, 12, 3.8), (36, 13, 3.5), (41, 12, 3.2), (24, 10, 3.0), (34, 10, 3.0),
    ]
    fol_pixels = set()
    for lx, ly, lr in leaf_blobs:
        r_int = int(math.ceil(lr)) + 1
        for dy in range(-r_int, r_int + 1):
            for dx in range(-r_int, r_int + 1):
                if dx * dx + (dy * 1.25) ** 2 <= lr * lr:
                    fol_pixels.add((lx + dx, ly + dy))

    for (fx, fy) in fol_pixels:
        is_edge = any(
            (fx + ox, fy + oy) not in fol_pixels
            for (ox, oy) in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            col = fol[0]
        else:
            shade = (15 - fy) * 0.45 + (28 - fx) * 0.08 + ((fx * 7 + fy * 13) % 3) * 0.35
            if shade >= 2.2:
                col = fol[6]
            elif shade >= 1.4:
                col = fol[5]
            elif shade >= 0.7:
                col = fol[4]
            elif shade >= 0.0:
                col = fol[3]
            else:
                col = fol[2]
        put(img, fx, fy, col)

    # Center split-hull longitudinal divider beam peeking between leaves at bow & stern
    for x in (11, 12, 13, 42, 43, 44):
        ym = int(round(0.5 * (interp_curve(far_pts, x) + interp_curve(near_pts, x))))
        put(img, x, ym, wood[4])
        put(img, x, ym + 1, wood[1])

    # Curved blue clinker-planked front hull face + split-hull seam & metal clamps
    for x in range(10, 46):
        yn = int(round(interp_curve(near_pts, x)))
        yk = int(round(interp_curve(keel_pts, x)))
        if yk < yn + 1:
            yk = yn + 1

        for y in range(yn + 1, yk + 1):
            if y == yk or x == 10 or x == 45:
                col = blue[0]
            else:
                span = max(1.0, float(yk - (yn + 1)))
                v = (y - (yn + 1)) / span
                horiz_light = 1.0 - max(0.0, (x - 16) / 30.0)

                # Split-hull longitudinal seam mid-way down the blue hull
                if abs(y - (yn + 1 + int(round(span * 0.5)))) == 0 and 13 <= x <= 43:
                    col = blue[0] if x % 2 == 0 else blue[1]
                elif y == yn + 1:
                    col = blue[5] if x < 28 else (blue[4] if x < 39 else blue[3])
                elif v < 0.45:
                    col = blue[4] if horiz_light > 0.52 else (blue[3] if horiz_light > 0.2 else blue[2])
                elif v < 0.80:
                    col = blue[3] if horiz_light > 0.58 else (blue[2] if horiz_light > 0.22 else blue[1])
                else:
                    col = blue[1]
            put(img, x, y, col)

    # Two steel split-hull reinforcement straps clamping the hull seam
    for sx in (22, 38):
        yn = int(round(interp_curve(near_pts, sx)))
        yk = int(round(interp_curve(keel_pts, sx)))
        for y in range(yn + 1, yk):
            put(img, sx, y, steel[4] if y < yn + 4 else steel[2])
            put(img, sx + 1, y, steel[1])

    # Near wooden gunwale rim (drawn cleanly across the front deck edge)
    for x in range(10, 46):
        yn = int(round(interp_curve(near_pts, x)))
        put(img, x, yn - 1, wood[0])
        if x < 26:
            top_c = wood[6]
        elif x < 38:
            top_c = wood[5]
        else:
            top_c = wood[4]
        put(img, x, yn, top_c)
        put(img, x, yn + 1, wood[2] if x < 36 else wood[1])

    # Angled 3/4 stern transom cap
    for y in range(11, 16):
        put(img, 45, y, wood[3])
        put(img, 46, y - 1, wood[0])

    # 5. Three large yellow hibiscus blooms above the hull
    draw_hibiscus(img, 18, 9, 4.9, -18, stamen_dir=-1)
    draw_hibiscus(img, 38, 9, 4.9, 14, stamen_dir=1)
    draw_hibiscus(img, 28, 6, 5.4, -5, stamen_dir=1)

    # Extra crisp leaf tips tucked around lower petals for 3/4 overlap
    leaf_accents = [
        (13, 13, fol[5]), (14, 13, fol[4]), (23, 12, fol[5]), (24, 13, fol[3]),
        (33, 12, fol[5]), (34, 13, fol[3]), (42, 13, fol[4]),
    ]
    for ax, ay, ac in leaf_accents:
        put(img, ax, ay, ac)

    # 6. Near solid red wheel + dark steel axle bracket
    put(img, 29, 22, steel[0])
    put(img, 30, 22, steel[1])
    draw_solid_red_wheel(img, 31, 24, 26, is_far=False)

    return img


def make_sextant_harp():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ink = PAL["ink"]
    pav = PAL["pavement"]
    dw = PAL["darkwood"]
    yel = PAL["yellow"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    glass = PAL["glass"]

    # 1. Soft opaque contact shadow under dark teak foot
    fill_ellipse_shadow(img, 15.5, 44.5, 11.2, 2.1, ink[0], pav[0])

    # 2. Dark teak foot (3/4 stepped top plane + moulded front face & corner feet)
    # 3/4 Top plane (y=36..39)
    for x in range(8, 24):
        put(img, x, 36, dw[0])
    for x in range(7, 25):
        put(img, x, 37, dw[0] if x in (7, 24) else (dw[5] if x < 16 else dw[4]))
    for x in range(6, 26):
        put(img, x, 38, dw[0] if x in (6, 25) else (dw[4] if (x + 1) % 4 != 0 else dw[3]))
    for x in range(5, 27):
        put(img, x, 39, dw[0] if x in (5, 26) else (dw[5] if x < 19 else dw[3]))

    # Moulded front face (y=40..44)
    for x in range(5, 27):
        put(img, x, 40, dw[0] if x in (5, 26) else (dw[3] if x < 14 else (dw[2] if x < 21 else dw[1])))
        put(img, x, 41, dw[0] if x in (5, 26) else (dw[4] if x < 11 else (dw[2] if x < 20 else dw[1])))
        put(img, x, 42, dw[0] if x in (5, 26) else (dw[2] if x < 17 else dw[1]))

    # Corner feet & recessed arch (y=43..44)
    for x in range(5, 27):
        if 11 <= x <= 20:
            put(img, x, 43, dw[0])
        else:
            put(img, x, 43, dw[0] if x in (5, 10, 21, 26) else (dw[2] if x < 11 else dw[1]))
            put(img, x, 44, dw[0])

    # Brass mounting collar joining lower fan rim into the teak foot
    for y in range(35, 39):
        for x in range(12, 20):
            if x in (12, 19) or y == 38:
                put(img, x, y, yel[0])
            elif x < 15:
                put(img, x, y, yel[4])
            elif x < 17:
                put(img, x, y, yel[3])
            else:
                put(img, x, y, yel[2])

    # 3. Fan-shaped lower rim (3/4 top soundboard ledge, radial fan ribs & graduated arc)
    pivot_x, pivot_y = 15.5, 6.0
    fan_mask = {}
    for y in range(22, 39):
        for x in range(1, 31):
            dx = x - pivot_x
            dy = y - pivot_y
            r = math.hypot(dx, dy)
            th = math.atan2(dx, dy)
            if abs(th) <= 0.49 and 21.6 <= r <= 31.2:
                # Check if inside solid bands or radial fan spokes
                in_top_ledge = (21.6 <= r <= 24.4)
                in_lower_arc = (27.6 <= r <= 31.2)
                spoke_d = min(abs(th - s) for s in (-0.44, -0.22, 0.0, 0.22, 0.44))
                in_spoke = (24.4 < r < 27.6) and (spoke_d <= 0.048)
                if in_top_ledge or in_lower_arc or in_spoke:
                    fan_mask[(x, y)] = (r, th, in_top_ledge, in_lower_arc, in_spoke)

    for (x, y), (r, th, in_top_ledge, in_lower_arc, in_spoke) in fan_mask.items():
        is_edge = any(
            (x + ox, y + oy) not in fan_mask
            for (ox, oy) in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            col = yel[0]
        elif in_top_ledge:
            # 3/4 top plane of curved lower rim catching top-left light
            if th < -0.10:
                col = yel[5]
            elif th < 0.22:
                col = yel[4]
            else:
                col = yel[3]
        elif in_spoke:
            col = yel[4] if th <= 0.05 else yel[3]
        else:
            # Graduated sextant front arc with inlaid steel degree ticks
            tick_idx = int(round((th + 0.5) * 34.0))
            if 28.8 <= r <= 29.8 and tick_idx % 2 == 0:
                col = steel[5] if th < 0.1 else steel[3]
            else:
                if th < -0.18:
                    col = yel[4]
                elif th < 0.12:
                    col = yel[3]
                elif th < 0.32:
                    col = yel[2]
                else:
                    col = yel[1]
        put(img, x, y, col)

    # 4. Left brass fore-pillar & right radial sextant strut (keeping x=10..20 clear for 4 strings)
    for y in range(7, 27):
        t = (y - 7) / 19.0
        # Left fore-pillar (outer x ~ 3..7, inner edge <= 9)
        lx = int(round(6.2 * (1.0 - t) + 3.0 * t))
        put(img, lx, y, yel[0])
        put(img, lx + 1, y, yel[5])
        put(img, lx + 2, y, yel[4] if y < 18 else yel[3])
        put(img, lx + 3, y, yel[2])
        put(img, lx + 4, y, yel[0])

        # Right radial strut (inner edge >= 22 so string at x=20 has clear gap at x=21)
        rx = int(round(22.0 * (1.0 - t) + 25.0 * t))
        put(img, rx, y, yel[0])
        put(img, rx + 1, y, yel[4] if y < 15 else yel[3])
        put(img, rx + 2, y, yel[2])
        put(img, rx + 3, y, yel[1])
        put(img, rx + 4, y, yel[0])

    # 5. Four pale strings (crisp 1px lines at x = 11, 14, 17, 20)
    for sx in (11, 14, 17, 20):
        dx = sx - pivot_x
        y_bridge = int(round(pivot_y + math.sqrt(max(1.0, 22.8 * 22.8 - dx * dx))))
        for y in range(10, y_bridge):
            if y < 16:
                scol = cream[6]
            elif y < 23:
                scol = cream[5]
            else:
                scol = cream[4]
            put(img, sx, y, scol)
        # String anchor pin on the 3/4 top ledge of the fan rim
        put(img, sx, y_bridge, steel[5])
        put(img, sx, y_bridge + 1, yel[0])

    # 6. Upper arched brass harmonic neck (with 3/4 top plane & 4 steel tuning pegs)
    for x in range(6, 24):
        arch = int(round(1.4 * math.sin(math.pi * (x - 6) / 17.0)))
        yt = 5 - arch
        put(img, x, yt, yel[0])
        put(img, x, yt + 1, yel[5] if x < 17 else yel[4])
        put(img, x, yt + 2, yel[4] if x < 16 else yel[3])
        put(img, x, yt + 3, yel[3] if x < 16 else yel[2])
        put(img, x, yt + 4, yel[2] if x < 16 else yel[1])
        put(img, x, yt + 5, yel[0])
    put(img, 6, 6, yel[0])
    put(img, 6, 7, yel[0])
    put(img, 6, 8, yel[0])

    for sx in (11, 14, 17, 20):
        arch = int(round(1.4 * math.sin(math.pi * (sx - 6) / 17.0)))
        yt = 5 - arch
        put(img, sx, yt + 2, steel[6])
        put(img, sx, yt + 3, steel[2])

    # 7. Short brass sighting tube projecting from the upper-right corner + cyan glass lens
    # Eyepiece stub on left of corner boss + main tube projecting right (x=19..30, y=3..10)
    put(img, 18, 6, yel[0])
    put(img, 18, 7, yel[0])
    put(img, 19, 5, yel[0])
    put(img, 19, 6, yel[5])
    put(img, 19, 7, yel[3])
    put(img, 19, 8, yel[0])

    for x in range(20, 29):
        put(img, x, 4, yel[0])
        put(img, x, 5, yel[5] if x != 24 else steel[5])
        put(img, x, 6, yel[4] if x != 24 else steel[3])
        put(img, x, 7, yel[3] if x != 24 else steel[2])
        put(img, x, 8, yel[1])
        put(img, x, 9, yel[0])

    # Flared objective bell & 3/4 glass lens at x=28..30
    bell = [
        (28, 3, yel[0]), (29, 3, yel[0]),
        (28, 4, yel[5]), (29, 4, glass[0]), (30, 4, glass[0]),
        (28, 5, yel[4]), (29, 5, glass[6]), (30, 5, glass[3]),
        (28, 6, yel[3]), (29, 6, glass[5]), (30, 6, glass[4]),
        (28, 7, yel[2]), (29, 7, glass[3]), (30, 7, glass[2]),
        (28, 8, yel[1]), (29, 8, glass[1]), (30, 8, glass[1]),
        (28, 9, yel[1]), (29, 9, glass[0]), (30, 9, glass[0]),
        (28, 10, yel[0]), (29, 10, yel[0]),
    ]
    for bx, by, bc in bell:
        put(img, bx, by, bc)
    put(img, 30, 5, glass[0])
    put(img, 30, 8, glass[0])

    return img


def make_sea_umbrella():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    soil = PAL["soil"]
    ink = PAL["ink"]
    red = PAL["red"]
    cream = PAL["cream"]
    yel = PAL["yellow"]
    wood = PAL["wood"]
    steel = PAL["steel"]

    # 1. Ground contact shadows beneath brass tip, lower folds, and resting cane hook
    for x in range(2, 23):
        yc = 19.5 + (x - 2) * 0.34
        half_h = 1.1 + 1.3 * math.sin(math.pi * (x - 2) / 21.0)
        for y in range(int(math.floor(yc - half_h)), int(math.ceil(yc + half_h)) + 1):
            d = abs(y - yc) / max(0.5, half_h)
            put(img, x, y, soil[0] if d <= 0.55 else soil[1])

    fill_ellipse_shadow(img, 26.5, 24.2, 3.4, 1.3, soil[0], soil[1])

    # 2. Recessed 3/4 half-open canopy interior mouth (far rim & shaded wooden ribs)
    for y in range(8, 25):
        for x in range(18, 25):
            nx = (x - 21.0) / 3.0
            ny = (y - 16.2) / 7.8
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.72 and x >= 21:
                    # Far inner edge alternating red & cream shadow
                    col = cream[0] if (y < 13 or y > 19) else red[0]
                elif y in (12, 19) and x >= 19:
                    col = wood[2]
                else:
                    col = ink[0] if x < 22 else red[0]
                put(img, x, y, col)

    # 3. Emerging wooden shaft & hooked cane handle (drawn before front canopy folds for true 3/4 overlap)
    O, D, S, M, L, H, B = wood[0], wood[1], wood[2], wood[3], wood[4], wood[5], wood[6]
    cane_rows = {
        15: [(21, O), (22, O), (23, O), (24, O), (25, O), (26, O), (27, O)],
        16: [(19, H), (20, B), (21, B), (22, B), (23, H), (24, H), (25, H), (26, H), (27, H), (28, L), (29, O)],
        17: [(19, M), (20, L), (21, L), (22, M), (23, M), (24, M), (25, S), (26, M), (27, L), (28, H), (29, M), (30, O)],
        18: [(20, O), (21, O), (22, O), (23, O), (24, O), (25, O), (26, O), (27, O), (28, L), (29, M), (30, O)],
        19: [(22, O), (23, O), (24, O), (27, O), (28, L), (29, S), (30, O)],
        20: [(22, O), (23, B), (24, O), (27, O), (28, M), (29, S), (30, O)],
        21: [(22, O), (23, H), (24, L), (25, O), (26, O), (27, L), (28, M), (29, D), (30, O)],
        22: [(23, O), (24, M), (25, H), (26, H), (27, M), (28, S), (29, O)],
        23: [(24, O), (25, S), (26, S), (27, D), (28, O)],
        24: [(25, O), (26, O), (27, O)],
    }
    for cy, entries in cane_rows.items():
        for cx, ccol in entries:
            put(img, cx, cy, ccol)

    # 4. Broad red and cream sailcloth folds spreading in 3/4 view from the brass tip
    ax, ay = 4.5, 17.5
    folds = [
        (-50.0, -28.0, "red", 18.2, 0),
        (-28.0, -6.0, "cream", 19.4, 1),
        (-6.0, 15.0, "red", 19.0, 2),
        (15.0, 36.0, "cream", 17.4, 3),
    ]

    fold_pixels = {}
    for y in range(3, 28):
        for x in range(5, 25):
            dx = x - ax
            dy = y - ay
            r = math.hypot(dx, dy * 1.04)
            if r < 1.8:
                continue
            deg = math.degrees(math.atan2(dy, dx))
            for a0, a1, mat, r_base, fidx in folds:
                if a0 <= deg < a1:
                    t = (deg - a0) / (a1 - a0)
                    r_max = r_base + 1.15 * math.sin(math.pi * t)
                    if r <= r_max:
                        fold_pixels[(x, y)] = (mat, fidx, t, r, r_max)
                    break

    for (x, y), (mat, fidx, t, r, r_max) in fold_pixels.items():
        ramp = PAL[mat]
        is_outer = any(
            (x + ox, y + oy) not in fold_pixels
            for (ox, oy) in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer:
            col = ramp[0]
        else:
            # Material-specific 3/4 volume across the 4 rounded pleats (top-left light)
            if fidx == 0:
                # Top-left red fold facing the light
                if t < 0.35 and r < r_max - 1.2:
                    col = red[5]
                elif t < 0.78:
                    col = red[4]
                else:
                    col = red[2]
            elif fidx == 1:
                # Broad upper-mid cream fold (primary 3/4 top plane)
                if t < 0.12:
                    col = cream[3]
                elif t < 0.42:
                    col = cream[6] if r < r_max - 2.0 else cream[5]
                elif t < 0.72:
                    col = cream[5] if r < 12.0 else cream[4]
                elif t < 0.88:
                    col = cream[3]
                else:
                    col = cream[1]
            elif fidx == 2:
                # Broad center-front red fold rolling from light into front shade
                if t < 0.12:
                    col = red[2]
                elif t < 0.42:
                    col = red[5] if (8.0 <= r <= 14.5 and t < 0.30) else red[4]
                elif t < 0.76:
                    col = red[3]
                elif t < 0.90:
                    col = red[2]
                else:
                    col = red[1]
            else:
                # Lower-front resting cream fold in soft shade
                if t < 0.14:
                    col = cream[1]
                elif t < 0.46:
                    col = cream[4] if (8.5 <= r <= 13.5 and t < 0.32) else cream[3]
                elif t < 0.78:
                    col = cream[2]
                else:
                    col = cream[1]
        put(img, x, y, col)

    # Small steel rib tips at the outer corners of the 4 pleats
    for tip_deg, tip_r in ((-28.0, 18.8), (-6.0, 19.3), (15.0, 18.2)):
        rad = math.radians(tip_deg)
        tx = int(round(ax + tip_r * math.cos(rad)))
        ty = int(round(ay + (tip_r / 1.04) * math.sin(rad)))
        put(img, tx, ty, steel[4])

    # 5. Tapered 3D brass tip (ferrule & decorative gathering collar at left end)
    ferrule = [
        (2, 17, yel[0]), (3, 17, yel[0]), (4, 16, yel[0]), (5, 15, yel[0]), (6, 15, yel[0]),
        (1, 18, yel[0]), (2, 18, yel[5]), (3, 18, yel[5]), (4, 17, yel[5]), (5, 16, yel[5]), (6, 16, yel[4]),
        (2, 19, yel[0]), (3, 19, yel[3]), (4, 18, yel[4]), (5, 17, yel[4]), (6, 17, yel[3]),
        (3, 20, yel[0]), (4, 19, yel[2]), (5, 18, yel[3]), (6, 18, yel[2]),
        (4, 20, yel[0]), (5, 19, yel[1]), (6, 19, yel[1]),
        (5, 20, yel[0]), (6, 20, yel[0]),
    ]
    for fx, fy, fc in ferrule:
        put(img, fx, fy, fc)

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) is outside locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-hull-flower-cart", (48, 32), make_flower_cart()),
        ("fa-sextant-shaped-harp", (32, 48), make_sextant_harp()),
        ("fa-beached-sea-umbrella", (32, 32), make_sea_umbrella()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()