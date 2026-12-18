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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def closest_on_polyline(px, py, pts):
    best_d2 = 1e9
    best_s = 0.0
    best_cx = 0.0
    best_cy = 0.0
    best_tx = 1.0
    best_ty = 0.0
    acc_s = 0.0
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dx = x1 - x0
        dy = y1 - y0
        seg_len2 = dx * dx + dy * dy
        seg_len = math.sqrt(seg_len2) if seg_len2 > 1e-9 else 1e-6
        if seg_len2 > 1e-9:
            t = clamp(((px - x0) * dx + (py - y0) * dy) / seg_len2, 0.0, 1.0)
        else:
            t = 0.0
        cx = x0 + t * dx
        cy = y0 + t * dy
        d2 = (px - cx) ** 2 + (py - cy) ** 2
        if d2 < best_d2:
            best_d2 = d2
            best_s = acc_s + t * seg_len
            best_cx = cx
            best_cy = cy
            best_tx = dx / seg_len
            best_ty = dy / seg_len
        acc_s += seg_len
    return math.sqrt(best_d2), best_s, best_cx, best_cy, best_tx, best_ty


def draw_rope_strand(img, pts, radius, ramp, extrude_y=1):
    w, h = img.size
    # 3/4 underside thickness first so top plane sits cleanly over front-bottom edge
    if extrude_y > 0:
        for y in range(h):
            for x in range(w):
                d, _, cx, cy, _, _ = closest_on_polyline(x, y - extrude_y, pts)
                if d <= radius:
                    if d > radius - 0.95:
                        put(img, x, y, ramp[0])
                    else:
                        put(img, x, y, ramp[1])

    # Main woven top-and-front rounded rope strand
    mask = {}
    for y in range(h):
        for x in range(w):
            d, s, cx, cy, tx, ty = closest_on_polyline(x, y, pts)
            if d <= radius:
                mask[(x, y)] = (d, s, cx, cy, tx, ty)

    for (x, y), (d, s, cx, cy, tx, ty) in mask.items():
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mask:
                is_edge = True
                break
        if is_edge or d > radius - 0.85:
            put(img, x, y, ramp[0])
        else:
            ox = x - cx
            oy = y - cy
            # Top-left lighting score
            light = -(0.55 * ox + 0.83 * oy) / max(0.8, radius - 0.7)
            # Perpendicular coordinate for diagonal rope ply twist
            perp = -ty * ox + tx * oy
            twist = int(math.floor(s * 0.78 + perp * 0.75)) % 3
            if twist == 0:
                col = ramp[3] if light > 0.15 else (ramp[2] if light > -0.25 else ramp[1])
            elif twist == 1:
                col = ramp[4] if light > 0.25 else (ramp[3] if light > -0.2 else ramp[2])
            else:
                if light > 0.45:
                    col = ramp[5]
                elif light > 0.05:
                    col = ramp[4]
                elif light > -0.35:
                    col = ramp[3]
                else:
                    col = ramp[1]
            put(img, x, y, col)


def draw_rope_mat():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    yel = PAL["yellow"]
    fw = PAL["floorwood"]
    sh = PAL["pavement"]

    # Soft ground contact shadow along bottom and right underside
    for x in range(3, 29):
        put(img, x, 14, sh[1])
    for x in range(5, 27):
        put(img, x, 14, sh[0])
        if 6 <= x <= 12 or 19 <= x <= 25:
            put(img, x, 15, sh[1])
        if 7 <= x <= 11 or 20 <= x <= 24:
            put(img, x, 15, sh[0])
    for y in range(6, 13):
        put(img, 30, y, sh[1])

    # Ocean-plait sailor's knot paths around 3 open gaps:
    # Gap centers: G1=(6.5, 7.0), G2=(15.5, 7.0), G3=(24.5, 7.0)
    seg_a1 = [
        (6.5, 2.3),
        (9.0, 3.0),
        (11.0, 7.0),
        (13.2, 10.8),
        (15.5, 11.4),
    ]
    seg_b2 = [
        (15.5, 2.3),
        (17.8, 3.0),
        (20.0, 7.0),
        (22.2, 10.8),
        (24.5, 11.4),
        (27.8, 10.1),
        (28.7, 7.0),
        (27.8, 3.8),
        (24.5, 2.3),
    ]
    # Left blunt end tucked under Bridge 1 along front-left
    end_left = [(11.8, 11.6), (9.5, 12.6), (6.8, 12.6)]
    # Right blunt end tucked under Bridge 2 along front-right
    end_right = [(19.2, 11.6), (21.5, 12.6), (24.2, 12.6)]

    seg_b1 = [
        (7.0, 2.3),
        (3.4, 3.8),
        (2.3, 7.0),
        (3.4, 10.1),
        (6.5, 11.4),
        (8.8, 10.8),
        (11.0, 7.0),
        (13.2, 3.0),
        (16.0, 2.3),
    ]
    seg_a2 = [
        (15.0, 11.4),
        (17.8, 10.8),
        (20.0, 7.0),
        (22.2, 3.0),
        (25.0, 2.3),
    ]

    r = 2.05
    # Under-passes and tucked front ends first, then over-passes for true weave
    draw_rope_strand(img, seg_a1, r, yel, extrude_y=1)
    draw_rope_strand(img, seg_b2, r, yel, extrude_y=1)
    draw_rope_strand(img, end_left, 1.85, yel, extrude_y=1)
    draw_rope_strand(img, end_right, 1.85, yel, extrude_y=1)
    draw_rope_strand(img, seg_b1, r, yel, extrude_y=1)
    draw_rope_strand(img, seg_a2, r, yel, extrude_y=1)

    # Crisp blunt rope end details tucked along front (whipping bands + flat cut faces)
    # Left blunt tip at x=6..8, y=11..14
    put(img, 5, 12, yel[0])
    put(img, 5, 13, yel[0])
    put(img, 6, 11, yel[0])
    put(img, 6, 12, yel[5])
    put(img, 6, 13, yel[3])
    put(img, 6, 14, yel[0])
    put(img, 7, 11, fw[0])
    put(img, 7, 12, fw[3])
    put(img, 7, 13, fw[1])
    put(img, 7, 14, fw[0])

    # Right blunt tip at x=23..25, y=11..14
    put(img, 23, 11, fw[0])
    put(img, 23, 12, fw[2])
    put(img, 23, 13, fw[1])
    put(img, 23, 14, fw[0])
    put(img, 24, 11, yel[0])
    put(img, 24, 12, yel[4])
    put(img, 24, 13, yel[2])
    put(img, 24, 14, yel[0])
    put(img, 25, 12, yel[0])
    put(img, 25, 13, yel[0])

    # Guarantee 3 generous open transparent gaps with clean dark-honey inner outlines
    gap_centers = [6.5, 15.5, 24.5]
    open_coords = set()
    for gx in gap_centers:
        for y in range(5, 10):
            for x in range(int(gx - 3), int(gx + 4)):
                nx = (x - gx) / 2.15
                ny = (y - 7.1) / 1.95
                if nx * nx + ny * ny <= 1.0:
                    img.putpixel((x, y), (0, 0, 0, 0))
                    open_coords.add((x, y))

    for gx, gy in open_coords:
        for nx, ny in ((gx - 1, gy), (gx + 1, gy), (gx, gy - 1), (gx, gy + 1)):
            if 0 <= nx < 32 and 0 <= ny < 16 and (nx, ny) not in open_coords:
                if img.getpixel((nx, ny))[3] == 255:
                    put(img, nx, ny, yel[0])

    return img


def draw_butter_churn():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    oak = PAL["cedar"]
    crm = PAL["cream"]
    irn = PAL["kuro"]
    sh = PAL["pavement"]

    cx = 15.5

    # 1. Contact shadow beneath broad base
    for y in range(41, 47):
        for x in range(2, 30):
            nx = (x - 16.2) / 12.6
            ny = (y - 43.3) / 3.4
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                put(img, x, y, sh[0] if d2 < 0.72 else sh[1])

    # 2. Tapered oak body staves (y=18..44)
    def body_rx(y):
        t = clamp((y - 18.0) / 23.0, 0.0, 1.0)
        return 7.6 + 3.6 * t

    body_mask = set()
    for y in range(18, 46):
        rx = body_rx(y)
        for x in range(32):
            dx = x - cx
            if abs(dx) <= rx:
                u_bot = dx / 11.4
                y_bot = 40.6 + 3.6 * math.sqrt(max(0.0, 1.0 - u_bot * u_bot))
                if y <= y_bot:
                    body_mask.add((x, y))

    stave_angles = [-0.96, -0.48, 0.0, 0.48, 0.96]
    for x, y in body_mask:
        is_border = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in body_mask:
                is_border = True
                break
        if is_border:
            put(img, x, y, oak[0])
            continue

        rx = body_rx(y)
        u = clamp((x - cx) / rx, -0.99, 0.99)
        ang = math.asin(u)

        # Stave seam check
        min_ad = min(abs(ang - sa) for sa in stave_angles)
        is_seam = min_ad < 0.065

        # Cylindrical oak illumination (top-left light)
        if u < -0.72:
            shade = 3
        elif u < -0.25:
            shade = 5
        elif u < 0.15:
            shade = 4
        elif u < 0.55:
            shade = 3 if (y + x) % 5 != 0 else 2
        elif u < 0.80:
            shade = 2
        else:
            shade = 1

        # Vertical woodgrain accents
        grain = ((int((ang + 1.6) * 9) * 13 + y) % 7 == 0)
        if grain and not is_seam:
            if shade == 5 and y < 33:
                shade = 6
            elif shade in (3, 4):
                shade -= 1

        if is_seam:
            shade = 1 if u < 0.1 else 0

        # Shadow directly beneath overhanging cream lid
        u_lid = clamp((x - cx) / 8.3, -1.0, 1.0)
        y_lid_lip = 19.2 + 3.7 * math.sqrt(max(0.0, 1.0 - u_lid * u_lid))
        if y <= y_lid_lip + 1.4:
            shade = min(shade, 1)

        put(img, x, y, oak[shade])

    # 3. Broad stepped oak base plinth (y=38..45, rx=12.1)
    base_mask = set()
    for y in range(38, 46):
        for x in range(32):
            dx = x - cx
            if abs(dx) <= 12.1:
                ub = dx / 12.1
                arc = math.sqrt(max(0.0, 1.0 - ub * ub))
                y_top = 38.6 + 3.4 * arc
                y_bot = 41.2 + 4.1 * arc
                if y_top <= y <= y_bot:
                    base_mask.add((x, y))

    for x, y in base_mask:
        is_border = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in base_mask:
                is_border = True
                break
        ub = clamp((x - cx) / 12.1, -1.0, 1.0)
        arc = math.sqrt(max(0.0, 1.0 - ub * ub))
        y_top = 38.6 + 3.4 * arc
        if is_border:
            put(img, x, y, oak[0])
        else:
            if y - y_top < 1.15:
                # Top bevel of broad base foot
                col = oak[6] if -0.65 < ub < -0.15 else (oak[5] if ub < 0.25 else oak[3])
            else:
                col = oak[4] if -0.65 < ub < -0.15 else (oak[3] if ub < 0.2 else (oak[2] if ub < 0.65 else oak[1]))
            put(img, x, y, col)

    # 4. Two dark wrought-iron hoops crossing front staves
    hoop_specs = [
        (25.0, 2.7),
        (33.4, 3.3),
    ]
    for y_base, sag in hoop_specs:
        rx_h = body_rx(y_base + 1.5) + 0.45
        for x in range(32):
            dx = x - cx
            if abs(dx) <= rx_h:
                uh = clamp(dx / rx_h, -1.0, 1.0)
                yc = y_base + sag * math.sqrt(max(0.0, 1.0 - uh * uh))
                yt = int(round(yc)) - 1
                ym = int(round(yc))
                yb = int(round(yc)) + 1

                if abs(dx) > rx_h - 1.0:
                    put(img, x, yt, irn[0])
                    put(img, x, ym, irn[0])
                    put(img, x, yb, irn[0])
                else:
                    # Top border of hoop
                    put(img, x, yt, irn[3] if -0.6 < uh < -0.15 else irn[0])
                    # Middle metallic face
                    if -0.58 < uh < -0.25:
                        mcol = irn[5]
                    elif uh < 0.10:
                        mcol = irn[4]
                    elif uh < 0.48:
                        mcol = irn[2]
                    else:
                        mcol = irn[1]
                    # Rivets
                    if abs(uh + 0.36) < 0.06 or abs(uh - 0.34) < 0.06:
                        mcol = irn[6] if uh < 0 else irn[4]
                    put(img, x, ym, mcol)
                    # Bottom border of hoop
                    put(img, x, yb, irn[0])
                    # 1px cast shadow on oak staves under hoop
                    if (x, yb + 1) in body_mask and (x, yb + 1) not in base_mask:
                        put(img, x, yb + 1, oak[1] if uh < 0 else oak[0])

    # 5. Cream-colored lid (3/4 top ellipse + vertical rim + raised splash collar)
    lid_rx = 8.4
    lid_ry = 3.9
    lid_cy = 17.5
    lid_mask = set()
    top_face_mask = set()
    for y in range(12, 25):
        for x in range(32):
            dx = x - cx
            nx = dx / lid_rx
            ny_top = (y - lid_cy) / lid_ry
            in_top = (nx * nx + ny_top * ny_top) <= 1.0
            in_rim = False
            if abs(nx) <= 1.0 and y >= lid_cy:
                y_rim_bot = (lid_cy + 1.7) + lid_ry * math.sqrt(max(0.0, 1.0 - nx * nx))
                if y <= y_rim_bot:
                    in_rim = True
            if in_top:
                top_face_mask.add((x, y))
            if in_top or in_rim:
                lid_mask.add((x, y))

    for x, y in lid_mask:
        is_border = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in lid_mask:
                is_border = True
                break
        u = clamp((x - cx) / lid_rx, -1.0, 1.0)
        if is_border:
            put(img, x, y, crm[0])
        elif (x, y) in top_face_mask:
            # 3/4 top lid plane
            r_ell = math.sqrt(((x - cx) / lid_rx) ** 2 + ((y - lid_cy) / lid_ry) ** 2)
            light = -(0.5 * u + 0.6 * ((y - lid_cy) / lid_ry))
            if 0.66 < r_ell < 0.82:
                # Turned lid recess groove
                col = crm[3] if light > 0 else crm[6]
            else:
                col = crm[6] if light > 0.22 else (crm[5] if light > -0.18 else crm[4])
            put(img, x, y, col)
        else:
            # Front vertical lid edge
            if (x, y - 1) in top_face_mask:
                put(img, x, y, crm[2] if u > 0.3 else crm[3])
            else:
                col = crm[4] if u < -0.35 else (crm[3] if u < 0.15 else (crm[2] if u < 0.6 else crm[1]))
                put(img, x, y, col)

    # Raised central cream collar / splash cup around dasher hole
    for y in range(15, 21):
        for x in range(11, 21):
            nx = (x - cx) / 3.9
            ny = (y - 17.6) / 2.1
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.68:
                    put(img, x, y, crm[2] if (x - cx) > 0 else crm[6])
                elif d2 > 0.32:
                    put(img, x, y, crm[5] if (x - cx) < 0 else crm[4])
                else:
                    put(img, x, y, crm[0])

    # 6. Thick oak dasher shaft rising vertically through the cream lid (x=13..18, y=1..18)
    # Dark socket shadow where shaft enters collar
    for x in range(13, 19):
        put(img, x, 18, crm[0] if x in (13, 18) else oak[0])
    put(img, 14, 19, crm[6])
    put(img, 15, 19, crm[6])
    put(img, 16, 19, crm[5])

    for y in range(3, 18):
        put(img, 13, y, oak[0])
        if y == 5:
            # Turned decorative handle groove near top
            put(img, 14, y, oak[4])
            put(img, 15, y, oak[5])
            put(img, 16, y, oak[3])
            put(img, 17, y, oak[1])
        else:
            put(img, 14, y, oak[5])
            put(img, 15, y, oak[6] if y % 4 != 0 else oak[5])
            put(img, 16, y, oak[4])
            put(img, 17, y, oak[2])
        put(img, 18, y, oak[0])

    # 3/4 circular top end plane of dasher shaft (y=1..3)
    for x in range(14, 18):
        put(img, x, 1, oak[0])
    put(img, 13, 2, oak[0])
    put(img, 14, 2, oak[6])
    put(img, 15, 2, oak[6])
    put(img, 16, 2, oak[5])
    put(img, 17, 2, oak[4])
    put(img, 18, 2, oak[0])
    put(img, 14, 3, oak[6])
    put(img, 15, 3, oak[6])
    put(img, 16, 3, oak[5])
    put(img, 17, 3, oak[3])

    return img


def draw_beam(img, x0, y0, x1, y1, half_w, ramp, shade_shift=0, flat_y_min=None, flat_y_max=None):
    w, h = img.size
    dx = x1 - x0
    dy = y1 - y0
    seg_len = math.hypot(dx, dy)
    ux = dx / seg_len
    uy = dy / seg_len
    # Normal pointing toward top-left light source
    nx = -uy
    ny = ux
    if (0.6 * nx + 0.8 * ny) > 0:
        nx = -nx
        ny = -ny

    mx = 0.5 * (x0 + x1)
    my = 0.5 * (y0 + y1)
    half_len = 0.5 * seg_len

    beam_px = {}
    for y in range(h):
        if flat_y_min is not None and y < flat_y_min:
            continue
        if flat_y_max is not None and y > flat_y_max:
            continue
        for x in range(w):
            rx = x - mx
            ry = y - my
            s = rx * ux + ry * uy
            d = rx * nx + ry * ny
            if abs(s) <= half_len and abs(d) <= half_w:
                beam_px[(x, y)] = (s, d)

    max_idx = len(ramp) - 1
    for (x, y), (s, d) in beam_px.items():
        is_border = False
        for qx, qy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (qx, qy) not in beam_px:
                is_border = True
                break
        if is_border:
            put(img, x, y, ramp[0])
        else:
            dn = d / half_w
            if dn > 0.32:
                # Top-left lit plane of stout timber
                idx = 5 + shade_shift
            elif dn > -0.28:
                # Front timber face with subtle woodgrain
                idx = (4 if int(round(s)) % 4 != 0 else 3) + shade_shift
            else:
                # Shaded underside
                idx = 2 + shade_shift
            idx = clamp(idx, 1, max_idx)
            put(img, x, y, ramp[idx])


def draw_trestle_saw():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    cd = PAL["cedar"]
    wh = PAL["white"]
    crm = PAL["cream"]
    rd = PAL["red"]
    st = PAL["steel"]
    kr = PAL["kuro"]
    sh = PAL["pavement"]

    # 1. Ground contact shadows under front & rear trestle legs and log center
    shadow_spots = [
        (11.0, 21.3, 3.8, 1.3),
        (36.0, 21.3, 3.8, 1.3),
        (10.0, 30.0, 4.4, 1.5),
        (37.0, 30.0, 4.4, 1.5),
        (23.5, 29.5, 6.5, 1.6),
    ]
    for sx, sy, srx, sry in shadow_spots:
        for y in range(int(sy - sry - 1), int(sy + sry + 2)):
            for x in range(int(sx - srx - 1), int(sx + srx + 2)):
                d2 = ((x - sx) / srx) ** 2 + ((y - sy) / sry) ** 2
                if d2 <= 1.0:
                    cur = img.getpixel((x, y)) if (0 <= x < 48 and 0 <= y < 32) else (0, 0, 0, 255)
                    if cur != sh[0]:
                        put(img, x, y, sh[0] if d2 < 0.62 else sh[1])

    # 2. Rear stout X-shaped trestle (shaded deeper in background plane)
    # Cross center around (23.5, 13.0)
    draw_beam(img, 10.5, 21.5, 36.0, 4.8, 2.05, wd, shade_shift=-1, flat_y_min=5, flat_y_max=21)
    draw_beam(img, 36.5, 21.5, 11.0, 4.8, 2.05, wd, shade_shift=-1, flat_y_min=5, flat_y_max=21)

    # 3. Side connecting stretcher rails (front-to-back in 3/4 depth)
    draw_beam(img, 11.8, 18.0, 10.8, 27.0, 1.8, wd, shade_shift=0, flat_y_min=18, flat_y_max=27)
    draw_beam(img, 35.2, 18.0, 36.2, 27.0, 1.8, wd, shade_shift=-1, flat_y_min=18, flat_y_max=27)

    # 4. Single white birch log cradled in the two V-notches
    # Rear rounded top end at cy_back=7.8, front cut face at cy_front=18.5
    log_cx = 23.5
    log_rx = 6.5
    log_ry = 5.4
    cy_back = 8.4
    cy_front = 18.4

    bark_mask = set()
    for y in range(3, 25):
        for x in range(15, 33):
            dx = x - log_cx
            if abs(dx) <= log_rx:
                nx = dx / log_rx
                y_back_curve = cy_back - log_ry * math.sqrt(max(0.0, 1.0 - nx * nx))
                y_front_mid = cy_front
                if y_back_curve <= y <= y_front_mid:
                    bark_mask.add((x, y))

    for x, y in bark_mask:
        is_border = False
        for qx, qy in ((x - 1, y), (x + 1, y), (x, y - 1)):
            if (qx, qy) not in bark_mask:
                is_border = True
                break
        u = clamp((x - log_cx) / log_rx, -1.0, 1.0)
        if is_border:
            put(img, x, y, wh[0])
        else:
            if u < -0.68:
                col = wh[4]
            elif u < -0.10:
                col = wh[6]
            elif u < 0.35:
                col = wh[5]
            elif u < 0.72:
                col = wh[3]
            else:
                col = wh[1]
            put(img, x, y, col)

    # Characteristic dark horizontal birch bark lenticels on visible top cylinder
    lenticels = [
        (20, 5, 3, wh[0]),
        (21, 5, 1, kr[2]),
        (25, 6, 3, wh[1]),
        (26, 6, 2, wh[0]),
        (19, 8, 2, wh[0]),
        (23, 7, 3, wh[0]),
        (24, 7, 1, kr[1]),
        (21, 12, 3, wh[0]),
        (22, 12, 1, kr[2]),
        (26, 12, 2, wh[1]),
    ]
    for lx, ly, lw, lcol in lenticels:
        for k in range(lw):
            if (lx + k, ly) in bark_mask:
                put(img, lx + k, ly, lcol)

    # Saw kerf notch on birch bark right under the blade (y=10..11)
    for x in range(18, 30):
        if (x, 11) in bark_mask:
            put(img, x, 11, wd[1])

    # 5. Front X-shaped trestle upper arms & lower cradle legs
    # Upper V-arms hug the sides of the birch log; crossing & stout legs sit cleanly under the log
    draw_beam(img, 9.5, 30.2, 36.8, 13.8, 2.2, cd, shade_shift=0, flat_y_min=14, flat_y_max=30)
    draw_beam(img, 37.5, 30.2, 10.2, 13.8, 2.2, cd, shade_shift=0, flat_y_min=14, flat_y_max=30)

    # Iron center bolt on front X-trestle lap joint at (23..24, 23..24)
    put(img, 23, 24, st[5])
    put(img, 24, 24, st[2])
    put(img, 23, 25, st[1])
    put(img, 24, 25, st[0])

    # 6. Round cut end of birch log facing straight forward (drawn cleanly in the front V-cradle)
    cut_mask = set()
    for y in range(12, 25):
        for x in range(16, 32):
            nx = (x - log_cx) / log_rx
            ny = (y - cy_front) / log_ry
            if nx * nx + ny * ny <= 1.0:
                cut_mask.add((x, y))

    for x, y in cut_mask:
        is_border = False
        for qx, qy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (qx, qy) not in cut_mask:
                is_border = True
                break
        nx = (x - log_cx) / log_rx
        ny = (y - cy_front) / log_ry
        r = math.hypot(nx, ny)
        light = -(0.55 * nx + 0.65 * ny)

        if is_border:
            # Papery birch bark outer rim outline
            put(img, x, y, wh[0] if ny < 0.4 else wd[0])
        elif r > 0.80:
            # Inner papery white bark & thin cambium ring
            put(img, x, y, wh[6] if light > 0.1 else (wh[4] if light > -0.3 else cd[2]))
        else:
            # Concentric birch wood growth rings & pith
            if r < 0.16:
                col = cd[2]
            elif 0.36 < r < 0.46 or 0.62 < r < 0.71:
                col = crm[3] if light > 0.05 else crm[2]
            else:
                col = crm[6] if light > 0.25 else (crm[5] if light > -0.15 else crm[4])
            # Small radial check line from pith
            if x == 24 and 19 <= y <= 21:
                col = cd[3]
            put(img, x, y, col)

    # 7. Broad red-framed bow saw resting across the top of the birch log
    # Taut steel toothed blade first (x=5..40, y=9..11)
    for x in range(5, 41):
        put(img, x, 9, st[0])
        # Gleaming 3/4 top flat surface of saw blade
        if 15 <= x <= 28:
            put(img, x, 10, st[6])
        elif x < 15:
            put(img, x, 10, st[5])
        else:
            put(img, x, 10, st[4])
        # Serrated teeth along front edge
        if x % 2 == 0:
            put(img, x, 11, st[5] if x < 30 else st[3])
        else:
            put(img, x, 11, st[0])

    # Tiny pale sawdust flecks beside the blade kerf on top of log
    put(img, 18, 12, crm[6])
    put(img, 29, 12, crm[5])

    # Broad tubular red bow-saw frame + right D-handle loop
    bow_main = [
        (4.2, 10.2),
        (4.8, 5.2),
        (8.5, 2.6),
        (36.8, 2.6),
        (39.5, 5.2),
        (40.2, 10.8),
    ]
    bow_handle = [
        (39.5, 5.2),
        (44.2, 6.0),
        (44.2, 10.8),
        (40.0, 10.8),
    ]

    frame_mask = {}
    for y in range(32):
        for x in range(48):
            d1, _, cx1, cy1, _, _ = closest_on_polyline(x, y, bow_main)
            d2, _, cx2, cy2, _, _ = closest_on_polyline(x, y, bow_handle)
            if d1 <= 1.85 or d2 <= 1.55:
                if d1 <= d2:
                    frame_mask[(x, y)] = (d1, 1.85, cx1, cy1)
                else:
                    frame_mask[(x, y)] = (d2, 1.55, cx2, cy2)

    for (x, y), (d, rad, cxp, cyp) in frame_mask.items():
        is_border = False
        for qx, qy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (qx, qy) not in frame_mask:
                is_border = True
                break
        if is_border:
            put(img, x, y, rd[0])
        else:
            ox = x - cxp
            oy = y - cyp
            light = -(0.45 * ox + 0.88 * oy)
            if light > 0.25 and x < 34:
                col = rd[5]
            elif light > -0.10:
                col = rd[4] if x < 38 else rd[3]
            elif light > -0.45:
                col = rd[3]
            else:
                col = rd[2]
            put(img, x, y, col)

    # Steel tension pins at both blade attachment ends
    put(img, 4, 10, st[5])
    put(img, 40, 10, st[5])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Output directory argument sys.argv[1] is required.")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-lodge-rope-mat", (32, 16), draw_rope_mat()),
        ("fa-lodge-butter-churn", (32, 48), draw_butter_churn()),
        ("fa-lodge-trestle-saw", (48, 32), draw_trestle_saw()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()