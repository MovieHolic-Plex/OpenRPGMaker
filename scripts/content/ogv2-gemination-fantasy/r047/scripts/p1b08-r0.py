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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def pset(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def pget(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def hspan(img, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        pset(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_braided_piece(img, cx, cy, rx, ry, angle_deg, o_ramp, y_ramp, lit_boost=0):
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    x_min = int(math.floor(cx - max(rx, ry) - 1))
    x_max = int(math.ceil(cx + max(rx, ry) + 1))
    y_min = int(math.floor(cy - max(rx, ry) - 1))
    y_max = int(math.ceil(cy + max(rx, ry) + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x + 0.5) - cx
            dy = (y + 0.5) - cy
            ux = (dx * ca + dy * sa) / rx
            uy = (-dx * sa + dy * ca) / ry
            d2 = ux * ux + uy * uy
            if d2 <= 1.0:
                if d2 >= 0.70:
                    col = o_ramp[1] if (dx + dy * 1.2 < 0.4) else o_ramp[0]
                else:
                    light = -(dx / rx) * 0.55 - (dy / ry) * 0.75 + lit_boost * 0.18
                    if light > 0.48:
                        col = y_ramp[5] if d2 < 0.22 else o_ramp[5]
                    elif light > 0.14:
                        col = o_ramp[4]
                    elif light > -0.22:
                        col = o_ramp[3]
                    else:
                        col = o_ramp[2]
                pset(img, x, y, col)


def build_braided_challah_ring_board():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    o = PAL["orange"]
    yl = PAL["yellow"]
    cr = PAL["cream"]
    ink = PAL["ink"]

    # Soft opaque contact shadow beneath dark oval board
    hspan(img, 15, 7, 25, ink[0])
    hspan(img, 14, 24, 28, ink[0])
    hspan(img, 13, 28, 30, ink[0])
    pset(img, 30, 12, ink[0])
    pset(img, 30, 11, ink[0])

    # Dark oval board: bottom rim / front vertical thickness (3/4 depth)
    bcx, bcy = 15.0, 9.2
    brx, bry = 14.3, 4.7
    for y in range(4, 15):
        for x in range(1, 30):
            nx = ((x + 0.5) - bcx) / brx
            ny = ((y + 0.5) - (bcy + 1.1)) / bry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.84 or y == 14:
                    pset(img, x, y, dw[0])
                else:
                    pset(img, x, y, dw[2] if x < 14 else dw[1])

    # Dark oval board: top plane
    for y in range(4, 14):
        for x in range(1, 30):
            nx = ((x + 0.5) - bcx) / brx
            ny = ((y + 0.5) - bcy) / (bry - 0.25)
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.85:
                    if y <= 9:
                        col = dw[0]
                    else:
                        # Lit front rim bevel separating top surface from dark front edge
                        col = dw[4] if x < 15 else dw[3]
                else:
                    if x + y * 1.3 < 21:
                        col = dw[4]
                    elif x + y * 1.3 < 30:
                        col = dw[3]
                    else:
                        col = dw[2]
                    # Subtle horizontal wood grain lines
                    if (y in (7, 10) and (x + y) % 5 in (0, 1)) and col == dw[3]:
                        col = dw[4]
                    elif (y in (8, 11) and (x * 3 + y) % 7 == 0):
                        col = dw[2]
                pset(img, x, y, col)

    # Cast shadow of the loaf and pulled wedge on the dark board
    for y in range(5, 13):
        for x in range(5, 27):
            nx = ((x + 0.5) - 15.3) / 10.6
            ny = ((y + 0.5) - 8.2) / 3.7
            if nx * nx + ny * ny <= 1.0:
                cur = pget(img, x, y)
                if cur in (dw[3], dw[4], dw[2]):
                    pset(img, x, y, dw[1] if x > 14 else dw[2])
    for y in range(11, 14):
        for x in range(17, 26):
            cur = pget(img, x, y)
            if cur in (dw[3], dw[4], dw[2]):
                pset(img, x, y, dw[1])

    # Base lower body of the tall crown loaf (omitting front-right wedge gap)
    rcx, rcy = 14.5, 6.4
    for y in range(2, 12):
        for x in range(4, 26):
            dx = (x + 0.5) - rcx
            dy = (y + 0.5) - (rcy + 1.0)
            ro = (dx / 10.2) ** 2 + (dy / 4.3) ** 2
            ri = (dx / 3.7) ** 2 + ((dy + 0.4) / 1.75) ** 2
            ang = math.degrees(math.atan2(dy * 2.1, dx)) % 360.0
            # Wedge cut gap sits at front-right (28 deg .. 98 deg)
            in_gap = 28.0 <= ang <= 98.0
            if ro <= 1.0 and ri >= 1.0 and not in_gap:
                if ro >= 0.84 or ri <= 1.25:
                    col = o[0]
                elif x < 11:
                    col = o[3] if y < 8 else o[2]
                elif x > 19:
                    col = o[2] if y < 7 else o[1]
                else:
                    col = o[2]
                pset(img, x, y, col)

    # Interwoven tall golden braid pillows forming the crown ring
    # Ordered back-to-front so front lobes overlap cleanly
    braid_lobes = [
        (13.0, 2.7, 2.7, 1.9, -18, 1),
        (16.2, 2.7, 2.7, 1.9, 18, 1),
        (10.0, 3.3, 2.7, 2.0, -28, 1),
        (19.2, 3.3, 2.7, 2.0, 28, 0),
        (7.4, 4.6, 2.6, 2.1, -45, 1),
        (21.8, 4.6, 2.6, 2.1, 45, 0),
        (6.3, 6.6, 2.6, 2.2, 55, 1),
        (22.7, 6.4, 2.5, 2.1, -55, -1),
        (7.7, 8.5, 2.7, 2.2, 30, 1),
        (10.6, 9.4, 2.7, 2.2, -20, 0),
    ]
    for lx, ly, rx, ry, rot, boost in braid_lobes:
        draw_braided_piece(img, lx, ly, rx, ry, rot, o, yl, boost)

    # Reinforce outer material outline of the golden crown loaf in orange[0]
    loaf_pixels = set()
    for y in range(0, 13):
        for x in range(3, 27):
            if pget(img, x, y) in o or pget(img, x, y) in yl:
                loaf_pixels.add((x, y))
    for (x, y) in loaf_pixels:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            nc = pget(img, nx, ny)
            if nc[3] == 0 or (ny > y and nc in dw):
                pset(img, x, y, o[0])
                break

    # Carve & clarify the open center so the dark board clearly shows inside the ring
    for x in range(12, 18):
        pset(img, x, 5, o[0] if x in (12, 17) else o[1])
    for x in range(12, 18):
        pset(img, x, 6, dw[2] if x < 15 else dw[1])
    for x in range(13, 18):
        pset(img, x, 7, dw[2] if x < 15 else dw[1])
    # Open board floor connecting center hole through the cut gap
    for y in range(7, 11):
        for x in range(14, 19):
            pset(img, x, y, dw[2] if (x + y < 24) else dw[1])

    # Exposed cream crumb on LEFT radial cut face of main ring (x=12..14, y=6..11)
    hspan(img, 6, 12, 13, o[2])
    pset(img, 14, 6, o[1])
    for y in range(7, 11):
        pset(img, 12, y, cr[4] if y < 9 else cr[3])
        pset(img, 13, y, cr[5] if y < 9 else cr[4])
        pset(img, 14, y, cr[1] if y == 10 else cr[2])
    pset(img, 12, 8, cr[2])  # subtle crumb pore
    hspan(img, 11, 11, 13, o[0])
    pset(img, 14, 11, cr[0])

    # Exposed cream crumb on RIGHT radial cut face of main ring (x=19..22, y=5..9)
    hspan(img, 5, 20, 22, o[3])
    pset(img, 19, 5, o[1])
    for y in range(6, 9):
        pset(img, 19, y, cr[1] if y == 8 else cr[4])
        pset(img, 20, y, cr[6] if y == 6 else cr[5])
        pset(img, 21, y, cr[5] if y == 6 else cr[4])
        pset(img, 22, y, o[2] if y < 8 else o[0])
    hspan(img, 9, 19, 21, cr[0])
    pset(img, 22, 9, o[0])

    # Pulled-forward braided wedge (x=16..24, y=8..14), shifted forward-right off the ring
    # Outer golden braided crust of the pulled wedge (2 interwoven lobes on right/front)
    draw_braided_piece(img, 21.8, 10.5, 2.5, 2.0, 25, o, yl, 0)
    draw_braided_piece(img, 20.0, 12.0, 2.6, 2.0, -18, o, yl, 1)
    # Enforce orange[0] outer crust outline on pulled wedge
    for x in range(18, 25):
        for y in range(8, 15):
            if pget(img, x, y) in o or pget(img, x, y) in yl:
                if y == 14 or x == 24 or pget(img, x + 1, y) in dw or pget(img, x, y + 1) in dw:
                    pset(img, x, y, o[0])

    # Inner V-shaped cream crumb cut faces on the pulled wedge (facing gap & top-left light)
    # Back-left radial cut plane (x=17..21, y=9..10) & left radial cut plane (x=16..19, y=10..13)
    pset(img, 17, 9, cr[1])
    pset(img, 18, 9, cr[5])
    pset(img, 19, 9, cr[6])
    pset(img, 20, 9, cr[5])
    pset(img, 21, 9, o[2])

    pset(img, 16, 10, cr[0])
    pset(img, 17, 10, cr[5])
    pset(img, 18, 10, cr[6])
    pset(img, 19, 10, cr[5])
    pset(img, 20, 10, cr[4])

    pset(img, 16, 11, cr[0])
    pset(img, 17, 11, cr[4])
    pset(img, 18, 11, cr[5])
    pset(img, 19, 11, cr[4])

    pset(img, 16, 12, cr[0])
    pset(img, 17, 12, cr[3])
    pset(img, 18, 12, cr[4])

    pset(img, 17, 13, cr[0])
    pset(img, 18, 13, o[0])

    # Sesame / egg-wash specular specks on braid crowns
    for sx, sy in ((9, 3), (13, 2), (16, 2), (7, 6), (9, 8), (21, 4), (20, 11)):
        if pget(img, sx, sy) in (o[3], o[4], o[5]):
            pset(img, sx, sy, cr[6])

    return img


def draw_single_spear(img, cx, cy, tx, ty, cast_shadow_below=False):
    fol = PAL["foliage"]
    moss = PAL["moss"]
    pk = PAL["pink"]
    rt = PAL["rooftile"]
    cr = PAL["cream"]
    mid = PAL["midori"]

    dx_tot = tx - cx
    dy_tot = ty - cy
    length = math.hypot(dx_tot, dy_tot)
    ux, uy = dx_tot / length, dy_tot / length
    # Normal pointing toward bottom-right (away from top-left light)
    nx, ny = -uy, ux

    # Optional subtle contact crease onto underlying spears for upper layer
    if cast_shadow_below:
        for y in range(0, 32):
            for x in range(0, 32):
                px = (x + 0.5) - cx
                py = (y + 0.5) - cy
                s = px * ux + py * uy
                d = px * nx + py * ny
                if 1.0 <= s <= length - 5.0 and 2.1 <= d <= 3.2:
                    cur = pget(img, x, y)
                    if cur[3] == 255 and cur in fol[2:]:
                        pset(img, x, y, fol[1])

    tip_len = 6.6
    for y in range(0, 32):
        for x in range(0, 32):
            px = (x + 0.5) - cx
            py = (y + 0.5) - cy
            s = px * ux + py * uy
            d = px * nx + py * ny

            if s < -0.4 or s > length + 0.4:
                continue

            if s <= length - tip_len:
                t_stalk = max(0.0, s / max(1.0, length - tip_len))
                rad = 2.48 - 0.22 * t_stalk
                if abs(d) <= rad:
                    if abs(d) >= rad - 0.86:
                        col = fol[0]
                    elif d < -0.42 * rad:
                        col = fol[6] if (int(s) % 5 in (1, 2) and d > -0.70 * rad) else fol[5]
                    elif d < 0.12 * rad:
                        col = fol[4]
                    elif d < 0.54 * rad:
                        col = fol[3]
                    else:
                        col = fol[2] if d < 0.72 * rad else fol[1]
                    pset(img, x, y, col)
            else:
                rem = max(0.0, (length + 0.25 - s) / (tip_len + 0.25))
                rad = 2.30 * (rem ** 0.68)
                if abs(d) <= rad + 0.15:
                    on_edge = (abs(d) >= rad - 0.72) or (s >= length - 0.55)
                    if on_edge:
                        col = pk[0]
                    else:
                        # Overlapping scaled asparagus bud texture
                        phase = (int(math.floor(s * 0.95)) + int(math.floor(d * 0.95))) % 2
                        in_base = s < (length - tip_len + 1.5)
                        if in_base and phase == 0:
                            col = moss[3] if d < 0 else fol[2]
                        else:
                            if d < -0.22 * rad:
                                col = pk[4] if (phase == 0 and s > length - 4.2) else pk[3]
                            elif d < 0.28 * rad:
                                col = pk[2] if phase == 0 else pk[1]
                            else:
                                col = rt[1] if phase == 0 else rt[0]
                    pset(img, x, y, col)

    # Small triangular bract scales along the green stalk
    for s_bract in (4.8, length - tip_len - 2.6):
        if s_bract > 3.0:
            bx = int(round(cx + ux * s_bract - nx * 0.3))
            by = int(round(cy + uy * s_bract - ny * 0.3))
            if pget(img, bx, by)[3] == 255:
                pset(img, bx, by, moss[5])
            tx_b = int(round(cx + ux * (s_bract + 1.0) - nx * 0.2))
            ty_b = int(round(cy + uy * (s_bract + 1.0) - ny * 0.2))
            if pget(img, tx_b, ty_b)[3] == 255:
                pset(img, tx_b, ty_b, pk[2])
            sx_b = int(round(cx + ux * (s_bract - 0.9) + nx * 0.3))
            sy_b = int(round(cy + uy * (s_bract - 0.9) + ny * 0.3))
            if pget(img, sx_b, sy_b)[3] == 255:
                pset(img, sx_b, sy_b, fol[2])

    # Forward-facing pale cut end (3/4 elliptical cross-section)
    a_semi = 1.85
    b_semi = 2.48
    for y in range(int(cy - 4), int(cy + 5)):
        for x in range(int(cx - 4), int(cx + 5)):
            px = (x + 0.5) - cx
            py = (y + 0.5) - cy
            s = px * ux + py * uy
            d = px * nx + py * ny
            ed = math.hypot(s / a_semi, d / b_semi)
            if ed <= 1.05:
                if ed >= 0.84:
                    col = fol[0]
                elif ed >= 0.66:
                    col = fol[4] if (d + s * 0.4 < 0) else fol[2]
                else:
                    shade = d + s * 0.35
                    if shade < -0.45:
                        col = cr[6]
                    elif shade < 0.25:
                        col = cr[5] if ((x + y) % 2 == 0) else mid[7]
                    else:
                        col = cr[4]
                pset(img, x, y, col)


def build_giant_asparagus_sheaf():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    asp = PAL["asphalt"]
    fol = PAL["foliage"]
    red = PAL["red"]

    # Five thick spears: 3 bottom layer (B1, B2, B3) + 2 upper layer (T1, T2)
    bottom_spears = [
        (3.8, 21.5, 13.5, 4.5),   # B1: left-back
        (8.8, 24.8, 23.8, 4.8),   # B2: middle
        (13.8, 27.8, 29.0, 13.8), # B3: front-right
    ]
    top_spears = [
        (7.4, 18.8, 18.5, 2.8),   # T1: upper-left
        (12.2, 21.8, 27.5, 8.5),  # T2: upper-right
    ]

    # Soft opaque ground contact shadow beneath the diagonal bundle
    for (cx, cy, tx, ty) in bottom_spears:
        dx_t, dy_t = tx - cx, ty - cy
        ln = math.hypot(dx_t, dy_t)
        ux, uy = dx_t / ln, dy_t / ln
        nx, ny = -uy, ux
        for y in range(2, 31):
            for x in range(1, 31):
                # Shift shadow slightly down (+1.7px in y, +0.5px in x)
                px = (x + 0.5 - 0.5) - cx
                py = (y + 0.5 - 1.8) - cy
                s = px * ux + py * uy
                d = px * nx + py * ny
                if -1.0 <= s <= ln - 2.5 and abs(d) <= 2.35:
                    pset(img, x, y, asp[0] if abs(d) > 1.5 else ink[0])

    # Draw bottom 3 spears back-to-front
    for cx, cy, tx, ty in bottom_spears:
        draw_single_spear(img, cx, cy, tx, ty, cast_shadow_below=False)

    # Record spear coverage and draw top 2 spears nestled above them
    for cx, cy, tx, ty in top_spears:
        draw_single_spear(img, cx, cy, tx, ty, cast_shadow_below=True)

    # Collect existing sheaf mask so red cloth band wraps around the bundle cleanly
    sheaf_mask = {
        (x, y)
        for y in range(32)
        for x in range(32)
        if pget(img, x, y)[3] == 255 and pget(img, x, y) not in (ink[0], asp[0])
    }

    # Red cloth band wrapping tightly around the middle waist of the 5 spears
    wx, wy = 15.2, 15.8
    uax, uay = 0.654, -0.757  # along average spear direction (front-left to back-right)
    nax, nay = 0.757, 0.654   # across bundle (top-left B1 to front-right B3)
    hw = 2.85

    # Slight 1px expansion at top-left & bottom-right edges of bundle for cloth thickness
    band_candidates = set(sheaf_mask)
    for (sx, sy) in list(sheaf_mask):
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            band_candidates.add((sx + ox, sy + oy))

    for (x, y) in sorted(band_candidates):
        if not (0 <= x < 32 and 0 <= y < 32):
            continue
        px = (x + 0.5) - wx
        py = (y + 0.5) - wy
        along = px * uax + py * uay
        across = px * nax + py * nay

        if across < -6.9 or across > 7.4:
            continue
        # Only allow 1px outer puff near the outer boundaries where cloth wraps over B1/B3
        if (x, y) not in sheaf_mask and not (-6.9 <= across <= -5.2 or 5.2 <= across <= 7.4):
            continue

        # 3D contour arch across top spears, then vertical turn down front-right spear B3
        if across < 3.2:
            curve = 0.55 - 0.035 * ((across + 0.8) ** 2)
        else:
            curve = 0.55 - 0.035 * (4.0 ** 2) - 0.36 * (across - 3.2)

        rel = along - curve

        # Cast a 1px contact shadow from cloth onto the green stalks just forward of the band
        if -hw - 1.05 <= rel < -hw and (x, y) in sheaf_mask:
            cur = pget(img, x, y)
            if cur in fol[2:]:
                pset(img, x, y, fol[1])
            continue

        if abs(rel) <= hw:
            is_border = (
                abs(rel) >= hw - 0.88
                or across <= -6.0
                or across >= 6.5
                or ((x, y) not in sheaf_mask)
            )
            if is_border:
                col = red[0]
            else:
                if across < -1.8:
                    col = red[5] if (0.3 <= rel <= 1.3) else red[4]
                elif across < 2.4:
                    if -0.55 <= rel <= 0.25:
                        col = red[2]  # gathered cloth fold crease
                    elif rel > 0.25:
                        col = red[4]
                    else:
                        col = red[3]
                elif across < 4.7:
                    col = red[2] if rel > -0.6 else red[1]
                else:
                    col = red[1]
            pset(img, x, y, col)

    # Tied cloth knot and two short cloth tails on the front-right side of the band
    knot_pixels = {
        # Knot body (x=19..22, y=18..20)
        (19, 18): red[0], (20, 18): red[4], (21, 18): red[5], (22, 18): red[0],
        (19, 19): red[3], (20, 19): red[4], (21, 19): red[3], (22, 19): red[1], (23, 19): red[0],
        (19, 20): red[0], (20, 20): red[2], (21, 20): red[1], (22, 20): red[0],
        # Upper-right fluttering tail
        (23, 20): red[3], (24, 20): red[0],
        (22, 21): red[2], (23, 21): red[3], (24, 21): red[1], (25, 21): red[0],
        (23, 22): red[0], (24, 22): red[0],
        # Lower fluttering tail
        (20, 21): red[2], (21, 21): red[3],
        (20, 22): red[0], (21, 22): red[2], (22, 22): red[1],
        (21, 23): red[0], (22, 23): red[0],
    }
    for (kx, ky), kcol in knot_pixels.items():
        pset(img, kx, ky, kcol)

    return img


def build_glazed_bundt_cake():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    w = PAL["wood"]
    o = PAL["orange"]
    yl = PAL["yellow"]
    wh = PAL["white"]
    ink = PAL["ink"]

    # Soft opaque contact shadow under the square wooden board
    hspan(img, 15, 2, 30, ink[0])
    pset(img, 30, 14, ink[0])
    pset(img, 30, 13, ink[0])
    for sy in range(7, 13):
        pset(img, 30, sy, ink[0])

    # Square wooden board in strict 3/4 top-down perspective (foreshortened trapezoid + front edge)
    for y in range(5, 13):
        t = (y - 5) / 7.0
        xl = int(round(3 - 2 * t))
        xr = int(round(28 + 1 * t))
        if y == 5:
            hspan(img, y, xl, xr, w[0])
        else:
            pset(img, xl, y, w[0])
            pset(img, xr, y, w[0])
            for x in range(xl + 1, xr):
                if y == 12:
                    # Front lip highlight separating top plane from vertical front edge
                    col = w[6] if x < 11 else (w[5] if x < 21 else w[4])
                else:
                    if x + y < 16:
                        col = w[5]
                    elif x < 21:
                        col = w[4]
                    else:
                        col = w[3]
                    # Subtle horizontal wood plank grain
                    if y in (7, 10) and (x + y) % 6 in (0, 1):
                        col = w[5] if x < 18 else w[4]
                    elif y in (8, 11) and (x * 2 + y) % 7 == 0:
                        col = w[3]
                pset(img, x, y, col)

    # Front vertical thickness face of the wooden board (y=13..14)
    pset(img, 1, 13, w[0])
    for x in range(2, 29):
        col = w[3] if x < 12 else (w[2] if x < 22 else w[1])
        pset(img, x, 13, col)
    pset(img, 29, 13, w[0])
    hspan(img, 14, 1, 29, w[0])

    # Cast shadow of the bundt cake onto the wooden board (stronger to bottom-right)
    for y in range(8, 13):
        for x in range(6, 28):
            nx = ((x + 0.5) - 16.5) / 11.2
            ny = ((y + 0.5) - 10.2) / 2.7
            if nx * nx + ny * ny <= 1.0:
                if y == 12:
                    pset(img, x, y, w[3] if x < 16 else w[2])
                else:
                    pset(img, x, y, w[2] if x < 16 else w[1])

    # Fluted golden ring cake geometry across x=5..26 (7 symmetric lobes & 6 creases)
    y_top_map = {
        5: 4, 6: 3, 7: 3, 8: 2, 9: 2, 10: 2,
        11: 1, 12: 1, 13: 1, 14: 1, 15: 1, 16: 1, 17: 1, 18: 1, 19: 1, 20: 1,
        21: 2, 22: 2, 23: 2, 24: 3, 25: 3, 26: 4,
    }
    y_bot_map = {
        5: 9, 6: 10,
        7: 10,               # crease
        8: 11, 9: 11,        # lobe 1
        10: 11,              # crease
        11: 12, 12: 12, 13: 12,  # lobe 2
        14: 11,              # crease notch
        15: 12, 16: 12,      # center lobe 3
        17: 11,              # crease notch
        18: 12, 19: 12, 20: 12,  # lobe 4
        21: 11,              # crease
        22: 11, 23: 11,      # lobe 5
        24: 10,              # crease
        25: 10, 26: 9,
    }
    creases = {7, 10, 14, 17, 21, 24}
    lobe_left_lit = {5, 8, 11, 12, 15, 18, 22, 25}

    for x in range(5, 27):
        yt = y_top_map[x]
        yb = y_bot_map[x]
        for y in range(yt, yb + 1):
            if x in (5, 26) or y == yt or y == yb:
                col = o[0]
            elif x in creases:
                col = o[1] if (x >= 17 or y >= yb - 2) else o[2]
            else:
                if x < 14:
                    if x in lobe_left_lit and y < yb - 1:
                        col = yl[4] if y <= yt + 3 else o[5]
                    else:
                        col = o[4] if y < yb - 1 else o[3]
                elif x <= 17:
                    col = o[4] if (x == 15 and y < yb - 1) else o[3]
                else:
                    if x in lobe_left_lit and y < yb - 1:
                        col = o[4] if x < 23 else o[3]
                    else:
                        col = o[2] if y < yb - 1 else o[1]
            pset(img, x, y, col)

    # Ensure outer side step edges of golden cake are outlined cleanly in orange[0]
    for x in range(5, 27):
        yt, yb = y_top_map[x], y_bot_map[x]
        for y in (yt, yb):
            pset(img, x, y, o[0])
        if x > 5 and y_bot_map[x - 1] < yb:
            for y in range(y_bot_map[x - 1], yb + 1):
                if x in (6, 8):
                    pset(img, x, y, o[0])
        if x < 26 and y_bot_map[x + 1] < yb:
            for y in range(y_bot_map[x + 1], yb + 1):
                if x in (25, 23):
                    pset(img, x, y, o[0])

    # White icing pooled around the ring top and dripping down the front fluted ridges
    # For each column, specify (icing_start_y, icing_end_y) on outer/front ring
    front_icing_end = {
        6: 5,
        7: 5,
        8: 8, 9: 8,          # drip down lobe 1
        10: 6,               # golden crease visible below y=6
        11: 9, 12: 10, 13: 9,  # long plump drip down lobe 2 (below wide hole)
        14: 7,               # golden crease visible below y=7
        15: 10, 16: 10,      # longest central drip down lobe 3 (directly below hole)
        17: 7,               # golden crease visible below y=7
        18: 9, 19: 9, 20: 8,  # medium-long drip down lobe 4 (below wide hole)
        21: 6,               # golden crease visible below y=6
        22: 8, 23: 7,        # short drip down lobe 5
        24: 5,
        25: 5,
    }

    for x, y_end in front_icing_end.items():
        yt = y_top_map[x]
        for y in range(yt, y_end + 1):
            if y == yt:
                # Top silhouette of icing outlined with darkest shade of white ramp
                col = wh[0]
            elif x in (6, 25) and y == y_end:
                col = wh[1]
            elif y == y_end:
                col = wh[3] if x < 17 else wh[2]
            else:
                if x in creases and y >= 5:
                    col = wh[3] if x < 16 else wh[2]
                elif x < 16:
                    if x in (8, 11, 12, 15) and y <= y_end - 1:
                        col = wh[6] if y <= yt + 3 or y == y_end - 1 else wh[5]
                    else:
                        col = wh[5]
                else:
                    if x in (18, 22) and y < y_end - 1:
                        col = wh[5]
                    elif x < 22:
                        col = wh[4]
                    else:
                        col = wh[3]
            pset(img, x, y, col)

        # Subtle 1px golden shadow immediately beneath each front icing drip tip
        yb = y_bot_map[x]
        if y_end + 1 < yb:
            cur = pget(img, x, y_end + 1)
            if cur in (o[3], o[4], o[5], yl[4]):
                pset(img, x, y_end + 1, o[2] if x < 17 else o[1])

    # Carve the WIDE CENTRAL HOLE (x=12..19, y=3..6) after top glaze so inner rim is crisp
    hole_cols = {
        12: (4, 5),
        13: (3, 6),
        14: (3, 6),
        15: (3, 6),
        16: (3, 6),
        17: (3, 6),
        18: (3, 6),
        19: (4, 5),
    }
    # Outline white icing lip bordering the wide central hole
    for x, (hy0, hy1) in hole_cols.items():
        if pget(img, x, hy0 - 1) in wh:
            pset(img, x, hy0 - 1, wh[2] if x < 17 else wh[1])
        if pget(img, x, hy1 + 1) in wh:
            pset(img, x, hy1 + 1, wh[5] if x < 17 else wh[4])
    pset(img, 11, 4, wh[2])
    pset(img, 11, 5, wh[3])
    pset(img, 20, 4, wh[1])
    pset(img, 20, 5, wh[2])

    # Paint inside of the wide central hole: inner fluted golden back wall + board floor peek
    for x, (hy0, hy1) in hole_cols.items():
        for y in range(hy0, hy1 + 1):
            if y == 6 and 14 <= x <= 17:
                # Glimpse of dark shaded wooden board at bottom of central hole
                pset(img, x, y, w[1] if x >= 16 else w[2])
            elif y == hy0:
                pset(img, x, y, o[0])
            else:
                if x <= 13:
                    col = o[0]
                elif x in (14, 17):
                    col = o[1]  # inner vertical flute crease
                elif x in (15, 16):
                    col = o[2]
                else:
                    col = o[3] if y == 4 else o[2]
                pset(img, x, y, col)

    # Small inner glaze drip trickling over the back inner rim of the hole
    pset(img, 15, 3, wh[3])
    pset(img, 15, 4, wh[2])
    pset(img, 18, 3, wh[2])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-braided-challah-ring-board", (32, 16), build_braided_challah_ring_board()),
        ("fa-giant-asparagus-sheaf", (32, 32), build_giant_asparagus_sheaf()),
        ("fa-glazed-bundt-cake", (32, 16), build_glazed_bundt_cake()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()