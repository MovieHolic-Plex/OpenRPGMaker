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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, col)


def is_border_4(mask, x, y, w, h):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"Disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_daisy_parade_bass():
    """32x32: Yellow bass drum on two green leaf feet, broad white petals around front rim, deep gold shell behind."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    yel = PAL["yellow"]
    ora = PAL["orange"]
    wht = PAL["white"]
    fol = PAL["foliage"]
    crm = PAL["cream"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the two leaf feet and lower rim
    draw.rectangle([4, 29, 27, 29], fill=pav[0])
    draw.rectangle([6, 29, 25, 29], fill=asp[0])
    draw.rectangle([6, 30, 25, 30], fill=pav[0])
    draw.rectangle([9, 30, 22, 30], fill=asp[0])

    # 2. Deep gold cylindrical drum shell visible behind (3/4 top-down barrel)
    cx, cy_back, cy_front = 15.5, 8.6, 17.2
    rx_shell, ry_shell = 10.3, 6.8
    shell_mask = set()
    col_ymin = {}
    for y in range(h):
        for x in range(w):
            in_back = ((x - cx) / rx_shell) ** 2 + ((y - cy_back) / ry_shell) ** 2 <= 1.0
            in_front = ((x - cx) / rx_shell) ** 2 + ((y - cy_front) / ry_shell) ** 2 <= 1.0
            in_mid = (cy_back <= y <= cy_front) and (abs(x - cx) <= rx_shell)
            if in_back or in_front or in_mid:
                shell_mask.add((x, y))
                if x not in col_ymin or y < col_ymin[x]:
                    col_ymin[x] = y

    for (x, y) in shell_mask:
        if is_border_4(shell_mask, x, y, w, h):
            put(img, x, y, yel[0])
            continue
        nx = (x - cx) / rx_shell
        dy_top = y - col_ymin[x]

        # Rear gold hoop along upper 3/4 rim
        if dy_top <= 2:
            if dy_top == 2:
                col = yel[0] if nx > 0.55 else yel[1]
            else:
                if nx < -0.55:
                    col = yel[4]
                elif nx < 0.08:
                    col = yel[5]
                elif nx < 0.45:
                    col = yel[3]
                elif nx < 0.75:
                    col = yel[2]
                else:
                    col = yel[1]
            put(img, x, y, col)
        else:
            # Deep gold lacquered barrel staves
            if nx < -0.72:
                col = yel[2]
            elif nx < -0.28:
                col = yel[5] if dy_top in (3, 4) and nx > -0.52 else yel[4]
            elif nx < 0.12:
                col = yel[3]
            elif nx < 0.46:
                col = ora[3]
            elif nx < 0.74:
                col = yel[2]
            else:
                col = ora[1] if dy_top > 6 else yel[1]

            # Subtle wood-grain stave lines along barrel
            if x in (8, 12, 16, 20, 23) and dy_top >= 4 and col in (yel[3], ora[3], yel[2]):
                col = yel[2] if col != yel[2] else yel[1]
            put(img, x, y, col)

    # Parade tension rods & brass/ivory lug straps running front-to-back on the top plane
    for rx_rod, rod_col, lug_col in (
        (9, crm[5], yel[3]),
        (13, crm[6], yel[4]),
        (18, crm[4], yel[2]),
        (22, crm[2], yel[1]),
    ):
        yt = col_ymin.get(rx_rod, 3)
        put(img, rx_rod, yt + 1, lug_col)
        for yy in range(yt + 3, yt + 9):
            if (rx_rod, yy) in shell_mask and not is_border_4(shell_mask, rx_rod, yy, w, h):
                put(img, rx_rod, yy, rod_col)

    # 3. Broad white daisy petals radiating around the foreshortened 3/4 front rim
    p_cx, p_cy = 15.5, 18.4
    num_petals = 10
    # Sort petals back-to-front (top-most y first) for natural overlapping
    petal_angles = [-90.0 + k * (360.0 / num_petals) for k in range(num_petals)]
    petal_angles.sort(key=lambda deg: math.sin(math.radians(deg)))

    for deg in petal_angles:
        rad_ang = math.radians(deg)
        ca, sa = math.cos(rad_ang), math.sin(rad_ang)
        pmask = set()
        for y in range(6, 30):
            for x in range(1, 31):
                # Foreshortened 3/4 coordinates
                dx = (x - p_cx) / 1.16
                dy = (y - p_cy) / 0.96
                along = dx * ca + dy * sa
                perp = -dx * sa + dy * ca
                # Plump obovate broad petal from rim (4.7) out to tip (9.7)
                if 4.4 <= along <= 9.9:
                    u = (along - 7.15) / 2.65
                    w_half = 2.08 + 0.25 * max(0.0, (along - 5.5) / 4.0)
                    v = perp / w_half
                    if u * u + v * v <= 1.0:
                        pmask.add((x, y))

        # Light direction from top-left (-0.7, -0.7)
        petal_light = -(ca * 0.65 + sa * 0.75)
        for (x, y) in pmask:
            if is_border_4(pmask, x, y, w, h):
                put(img, x, y, wht[0])
            else:
                dx = (x - p_cx) / 1.16
                dy = (y - p_cy) / 0.96
                along = dx * ca + dy * sa
                perp = -dx * sa + dy * ca
                # Local shading across each broad petal
                local_l = petal_light * 0.55 - (perp * 0.12 * sa) + ((along - 6.5) * 0.12)
                if along < 5.7:
                    col = wht[3] if petal_light > 0 else wht[2]
                elif local_l > 0.35:
                    col = wht[6]
                elif local_l > -0.02:
                    col = wht[5]
                elif local_l > -0.35:
                    col = wht[4]
                else:
                    col = wht[3]
                put(img, x, y, col)

    # 4. Two sculpted green leaf feet supporting the lower left and right base
    for side in (-1, 1):
        lmask = set()
        # Foot center & curve outward from under the drum rim
        fx = 15.5 + side * 7.8
        fy = 26.8
        for y in range(23, 31):
            for x in range(1, 31):
                dx = (x - fx) * side
                dy = y - fy
                # Pointed leaf blade extending outward (dx > 0) and tucking under drum (dx < 0)
                if -3.8 <= dx <= 5.4:
                    u = (dx - 0.8) / 4.6
                    # Leaf curves slightly upward at outer tip
                    y_curve = -0.35 * max(0.0, dx - 1.5)
                    half_h = 2.25 * math.sqrt(max(0.0, 1.0 - u * u))
                    if abs(dy - y_curve) <= half_h + 0.15:
                        lmask.add((x, y))

        for (x, y) in lmask:
            if is_border_4(lmask, x, y, w, h):
                put(img, x, y, fol[0])
            else:
                dx = (x - fx) * side
                dy = y - fy
                # Central leaf midrib highlight
                if abs(dy + 0.15 * max(0.0, dx)) < 0.65 and -2.0 <= dx <= 3.6:
                    col = fol[6] if side == -1 else fol[5]
                elif dy < -0.3:
                    col = fol[5] if side == -1 else fol[4]
                elif dy < 0.8:
                    col = fol[4] if side == -1 else fol[3]
                else:
                    col = fol[2]
                put(img, x, y, col)

    # 5. Front yellow wooden hoop & taut yellow bass drumhead
    h_rx, h_ry = 6.3, 5.2
    hoop_mask = set()
    for y in range(11, 26):
        for x in range(8, 24):
            if ((x - p_cx) / h_rx) ** 2 + ((y - p_cy) / h_ry) ** 2 <= 1.0:
                hoop_mask.add((x, y))

    for (x, y) in hoop_mask:
        if is_border_4(hoop_mask, x, y, w, h):
            put(img, x, y, yel[0])
            continue
        nx = (x - p_cx) / h_rx
        ny = (y - p_cy) / h_ry
        r_inner = ((x - p_cx) / 4.6) ** 2 + ((y - p_cy) / 3.7) ** 2

        if r_inner > 1.0:
            # Raised yellow front hoop
            l_val = -0.7 * nx - 0.7 * ny
            if l_val > 0.45:
                col = yel[5]
            elif l_val > 0.05:
                col = yel[4]
            elif l_val > -0.38:
                col = yel[3]
            else:
                col = yel[2] if l_val > -0.7 else yel[1]
            put(img, x, y, col)
        elif r_inner > 0.72:
            # Inner hoop cast shadow / recessed rim bevel
            col = yel[2] if (nx + ny < 0.15) else yel[4]
            put(img, x, y, col)
        else:
            # Taut sunny yellow drumhead skin
            l_val = -0.65 * nx - 0.75 * ny
            if l_val > 0.32:
                col = crm[6] if l_val > 0.58 else yel[5]
            elif l_val > -0.25:
                col = yel[4]
            else:
                col = yel[3]
            put(img, x, y, col)

    # Subtle daisy-center stipple ring on the yellow drumhead
    for sx, sy, scol in (
        (14, 17, yel[3]),
        (17, 17, yel[3]),
        (13, 19, yel[3]),
        (18, 19, ora[3]),
        (15, 20, ora[3]),
        (16, 18, yel[5]),
    ):
        put(img, sx, sy, scol)

    return img


def draw_peapod_pencil_box():
    """48x16: Long green pea pod open on its side, upper half propped behind 3 thick colored pencils with blunt tips projecting past the lip."""
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    fol = PAL["foliage"]
    grn = PAL["green"]
    red = PAL["red"]
    yel = PAL["yellow"]
    blu = PAL["blue"]
    ced = PAL["cedar"]
    crm = PAL["cream"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the resting pea pod
    hline(img, 6, 36, 15, pav[0])
    hline(img, 8, 34, 15, asp[0])
    hline(img, 37, 42, 14, pav[0])

    # 2. Propped upper half of the green pea pod (hinged open behind the pencils)
    upper_mask = set()
    for x in range(4, 39):
        if 8 <= x <= 33:
            yt = 0
        elif 6 <= x <= 35:
            yt = 1
        elif 5 <= x <= 37:
            yt = 2
        else:
            yt = 3
        yb = 7 if x < 35 else (6 if x < 37 else 4)
        for y in range(yt, yb + 1):
            upper_mask.add((x, y))

    for (x, y) in upper_mask:
        if is_border_4(upper_mask, x, y, w, h):
            put(img, x, y, fol[0])
            continue
        # Top exterior curved ridge vs pale concave inner pod shell
        yt_col = min(yy for (xx, yy) in upper_mask if xx == x)
        dy = y - yt_col
        if dy == 1:
            # Bright top-left lit exterior of propped pod lid
            if x < 21:
                col = fol[6]
            elif x < 31:
                col = fol[5]
            else:
                col = fol[4]
            # Subtle pea-segment swell rhythm
            if x in (13, 19, 25, 31) and col == fol[6]:
                col = fol[5]
            put(img, x, y, col)
        elif dy == 2:
            # Rim seam transitioning into pale concave interior
            if x < 7 or x > 35:
                col = fol[4]
            else:
                col = grn[5] if (x % 6 not in (0, 5)) else grn[4]
            put(img, x, y, col)
        else:
            # Concave pale-green inner pod pocket chambers
            if x < 9:
                col = grn[3] if y > 4 else grn[4]
            elif x % 6 == 5:
                col = grn[3]
            else:
                col = grn[4] if y == 3 else grn[3]
            put(img, x, y, col)

    # Deep hollow inside left end of lower pod before drawing pencils
    for y in range(6, 13):
        for x in range(4, 11):
            if 5 <= x <= 9 and 6 <= y <= 11:
                put(img, x, y, grn[2] if y > 8 else grn[3])

    # 3. Three thick colored pencils nestled inside with blunt tips projecting past the right lip
    def draw_pencil(y_top, x_butt, x_collar, x_lead_end, ramp):
        # Butt end outline on left inside pod cavity
        put(img, x_butt - 1, y_top + 1, ramp[0])
        put(img, x_butt - 1, y_top + 2, ramp[0])

        # Top outline: barrel -> cedar wood cone -> blunt colored lead
        hline(img, x_butt, x_collar - 1, y_top, ramp[0])
        hline(img, x_collar, x_collar + 2, y_top, ced[0])
        hline(img, x_collar + 3, x_lead_end, y_top, ramp[0])

        # Upper lit cylinder row (y_top + 1)
        put(img, x_butt, y_top + 1, ramp[5])
        put(img, x_butt + 1, y_top + 1, ramp[4])
        put(img, x_butt + 2, y_top + 1, crm[5])  # painted end stripe
        for x in range(x_butt + 3, x_collar):
            put(img, x, y_top + 1, ramp[5] if x < x_butt + 19 else ramp[4])
        # Shaved cedar wood cone upper row
        put(img, x_collar, y_top + 1, ced[6])
        put(img, x_collar + 1, y_top + 1, ced[6])
        put(img, x_collar + 2, y_top + 1, ced[5])
        # Blunt thick lead tip upper row (2px wide x 2px tall blunt core)
        for x in range(x_collar + 3, x_lead_end + 1):
            put(img, x, y_top + 1, ramp[4] if ramp != yel else ramp[5])
        put(img, x_lead_end + 1, y_top + 1, ramp[0])

        # Lower shaded cylinder row (y_top + 2)
        put(img, x_butt, y_top + 2, ramp[4])
        put(img, x_butt + 1, y_top + 2, ramp[3])
        put(img, x_butt + 2, y_top + 2, crm[3])  # painted end stripe shaded
        for x in range(x_butt + 3, x_collar):
            put(img, x, y_top + 2, ramp[3] if x < x_butt + 24 else ramp[2])
        # Shaved cedar wood cone lower row
        put(img, x_collar, y_top + 2, ced[4])
        put(img, x_collar + 1, y_top + 2, ced[4])
        put(img, x_collar + 2, y_top + 2, ced[3])
        # Blunt thick lead tip lower row
        for x in range(x_collar + 3, x_lead_end + 1):
            put(img, x, y_top + 2, ramp[3])
        put(img, x_lead_end + 1, y_top + 2, ramp[0])

        # Bottom outline where projecting
        hline(img, x_butt, x_collar - 1, y_top + 3, ramp[0])
        hline(img, x_collar, x_collar + 2, y_top + 3, ced[0])
        hline(img, x_collar + 3, x_lead_end, y_top + 3, ramp[0])

    # Back pencil: Red (y=3..6, tip to x=44)
    draw_pencil(y_top=3, x_butt=8, x_collar=39, x_lead_end=43, ramp=red)
    # Middle pencil: Golden-Yellow (y=6..9, projects furthest to x=46)
    draw_pencil(y_top=6, x_butt=7, x_collar=41, x_lead_end=45, ramp=yel)
    # Front pencil: Cobalt-Blue (y=9..12, tip to x=44)
    draw_pencil(y_top=9, x_butt=8, x_collar=39, x_lead_end=43, ramp=blu)

    # 4. Lower green pea pod front face & open right lip cupping the pencils
    lower_mask = set()
    for x in range(3, 38):
        if x == 3:
            yt, yb = 7, 10
        elif x == 4:
            yt, yb = 7, 12
        elif x == 5:
            yt, yb = 8, 13
        elif x == 6:
            yt, yb = 10, 13
        elif x == 7:
            yt, yb = 11, 14
        elif 8 <= x <= 33:
            yt, yb = 12, 14
        elif x == 34:
            yt, yb = 12, 14
        elif x == 35:
            yt, yb = 12, 13
        elif x == 36:
            yt, yb = 12, 13
        else:  # x == 37 pointed right lip tip
            yt, yb = 12, 12
        for y in range(yt, yb + 1):
            lower_mask.add((x, y))

    for (x, y) in lower_mask:
        # Bottom and outer left/right silhouette outlined in foliage[0]
        if y == 14 or x == 3 or (x in (4, 5, 6) and y == max(yy for (xx, yy) in lower_mask if xx == x)):
            put(img, x, y, fol[0])
        elif x == 37 or (x in (35, 36) and y == 13):
            put(img, x, y, fol[0])
        elif y == 12 and 8 <= x <= 35:
            # Bright top-facing front lip seam of the open lower pod
            col = fol[6] if x < 24 else (fol[5] if x < 33 else fol[4])
            put(img, x, y, col)
        elif y == 13 and 7 <= x <= 34:
            # Plump curved front pod wall with 5 subtle pea-belly swells
            in_swell = (x in (10, 11, 12, 16, 17, 18, 22, 23, 24, 28, 29))
            if x < 25:
                col = fol[5] if in_swell else fol[4]
            elif x < 31:
                col = fol[4] if in_swell else fol[3]
            else:
                col = fol[2]
            put(img, x, y, col)
        else:
            # Left curving pod hinge cheek
            if (x - 1, y) not in lower_mask or (x, y - 1) not in lower_mask:
                col = fol[0] if x <= 4 else fol[5]
            else:
                col = fol[5] if y < 11 else fol[4]
            put(img, x, y, col)

    # 5. Curled pea-pod stem & sepal calyx on the far left (x=1..5, y=4..10)
    stem_pixels = [
        (1, 5, fol[0]), (2, 4, fol[0]), (3, 4, fol[0]),
        (1, 6, fol[0]), (2, 5, fol[6]), (3, 5, fol[5]), (4, 5, fol[0]),
        (2, 6, fol[0]), (3, 6, fol[5]), (4, 6, fol[6]), (5, 6, fol[5]), (6, 6, fol[0]),
        (3, 7, fol[0]), (4, 7, fol[4]), (5, 7, fol[5]),
        (4, 8, fol[4]), (5, 8, fol[4]),
    ]
    for sx, sy, scol in stem_pixels:
        put(img, sx, sy, scol)

    return img


def draw_buttercup_butter_churn():
    """32x32: Five yellow petals cup a squat wooden churn, broad green paddle rising from open top, leaf band cinching front."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    yel = PAL["yellow"]
    wod = PAL["wood"]
    ced = PAL["cedar"]
    crm = PAL["cream"]
    fol = PAL["foliage"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the 5-petal buttercup base
    draw.rectangle([5, 29, 26, 29], fill=pav[0])
    draw.rectangle([7, 29, 24, 29], fill=asp[0])
    draw.rectangle([7, 30, 24, 30], fill=pav[0])
    draw.rectangle([9, 30, 22, 30], fill=asp[0])
    draw.rectangle([11, 31, 20, 31], fill=pav[0])

    def paint_buttercup_petal(pcx, pcy, rx, ry, tilt_deg, is_back=False):
        ang = math.radians(tilt_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        pmask = set()
        for y in range(h):
            for x in range(w):
                dx = x - pcx
                dy = y - pcy
                u = (dx * ca + dy * sa) / rx
                v = (-dx * sa + dy * ca) / ry
                # Broad cupped buttercup petal (slightly fuller at upper lip)
                widen = 1.0 - 0.12 * v
                if (u / max(0.5, widen)) ** 2 + v * v <= 1.0:
                    pmask.add((x, y))

        for (x, y) in pmask:
            if is_border_4(pmask, x, y, w, h):
                put(img, x, y, yel[0])
                continue
            nx = (x - pcx) / rx
            ny = (y - pcy) / ry
            if is_back:
                # Concave inner golden cup seen in 3/4 view
                l_val = -0.5 * nx - 0.75 * ny
                if ny < -0.45 and nx < 0.35:
                    col = yel[5]
                elif l_val > 0.05:
                    col = yel[4]
                elif l_val > -0.45:
                    col = yel[3]
                else:
                    col = yel[2]
            else:
                # Glossy outer/cupping front buttercup petals lit from top-left
                l_val = -0.6 * nx - 0.75 * ny
                if ny < -0.52 and nx < 0.3:
                    col = yel[5]
                elif l_val > 0.38:
                    col = yel[5]
                elif l_val > -0.08:
                    col = yel[4]
                elif l_val > -0.52:
                    col = yel[3]
                else:
                    col = yel[2] if nx < 0.45 else yel[1]
            put(img, x, y, col)

    # 2. Back two yellow buttercup petals (#1 Back-Left, #2 Back-Right)
    paint_buttercup_petal(pcx=6.4, pcy=15.8, rx=4.6, ry=3.9, tilt_deg=-28.0, is_back=True)
    paint_buttercup_petal(pcx=24.6, pcy=15.8, rx=4.6, ry=3.9, tilt_deg=28.0, is_back=True)

    # 3. Squat coopered wooden churn barrel & open 3/4 top mouth
    barrel_mask = set()
    cx = 15.5
    top_cy, top_rx, top_ry = 11.2, 6.8, 3.1
    for y in range(8, 27):
        for x in range(6, 26):
            in_top = ((x - cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2 <= 1.0
            in_body = False
            if 11 <= y <= 25:
                # Squat plump barrel profile, slightly cinched around waist y=17
                if y <= 14:
                    hw = 7.0
                elif y <= 16:
                    hw = 7.4
                elif y <= 18:
                    hw = 7.1
                elif y <= 23:
                    hw = 8.0
                else:
                    hw = 7.3
                if abs(x - cx) <= hw:
                    in_body = True
            if in_top or in_body:
                barrel_mask.add((x, y))

    for (x, y) in barrel_mask:
        if is_border_4(barrel_mask, x, y, w, h):
            put(img, x, y, wod[0])
            continue

        # Check if inside the 3/4 elliptical open top plane
        d_top = ((x - cx) / (top_rx - 0.6)) ** 2 + ((y - top_cy) / (top_ry - 0.5)) ** 2
        if y <= 14 and d_top <= 1.08:
            d_cavity = ((x - cx) / 4.9) ** 2 + ((y - (top_cy + 0.15)) / 1.85) ** 2
            if d_cavity > 1.0:
                # Thick wooden top stave rim
                col = ced[6] if (x + y < 25) else (ced[5] if x < 18 else wod[5])
                put(img, x, y, col)
            else:
                # Open mouth interior: dark rear inner wood wall + churned golden butter/cream swirl
                if y <= 9 or (y == 10 and abs(x - cx) > 3.6):
                    col = wod[2] if x < 16 else wod[1]
                else:
                    if x < 14 and y <= 11:
                        col = crm[6]
                    elif (x + y) % 3 == 0:
                        col = yel[5]
                    elif x < 17:
                        col = crm[5]
                    else:
                        col = crm[4]
                put(img, x, y, col)
        else:
            # Front cylindrical wooden staves
            nx = (x - cx) / 8.0
            # Vertical coopered stave grooves curving slightly with barrel belly
            is_seam = x in (11, 15, 19)
            if is_seam:
                col = wod[3] if nx < -0.1 else (wod[2] if nx < 0.35 else wod[1])
            else:
                if nx < -0.52:
                    col = wod[6]
                elif nx < -0.12:
                    col = ced[5] if y < 17 else wod[6]
                elif nx < 0.25:
                    col = wod[5]
                elif nx < 0.58:
                    col = wod[4]
                else:
                    col = wod[3] if y < 21 else wod[2]
            # Subtle shadow directly beneath top rim and beneath leaf band
            if y == 14 and 11 <= x <= 20 and not is_seam:
                col = wod[3] if nx < 0.2 else wod[2]
            put(img, x, y, col)

    # Re-crisp lower rim edge of the 3/4 open top ellipse so top plane reads sharply
    for x in range(10, 22):
        y_front_rim = int(round(top_cy + top_ry * math.sqrt(max(0.0, 1.0 - ((x - cx) / top_rx) ** 2))))
        put(img, x, y_front_rim, wod[2] if x > 17 else wod[4])
        if 11 <= x <= 20:
            put(img, x, y_front_rim - 1, ced[5] if x < 17 else wod[5])

    # 4. Green leaf band cinching the front waist of the wooden churn (3/4 curved band)
    band_mask = set()
    for x in range(7, 25):
        # Curves downward by 1px across the front center to match 3/4 cylinder perspective
        dip = 1 if 11 <= x <= 20 else 0
        for y in range(15 + dip, 18 + dip + 1):
            band_mask.add((x, y))
    # Front overlapping leaf-knot clasp at center (x=14..17)
    for x in range(14, 18):
        band_mask.add((x, 20))

    for (x, y) in band_mask:
        dip = 1 if 11 <= x <= 20 else 0
        if y == 15 + dip or y == (20 if 14 <= x <= 17 else 18 + dip) or x in (7, 24):
            put(img, x, y, fol[0])
        else:
            # Overlapping woven leaves texture
            nx = (x - cx) / 8.5
            if 14 <= x <= 17 and y >= 17:
                # Central leaf knot highlight
                col = fol[6] if (x in (14, 15) and y == 17) else (fol[5] if x < 16 else fol[3])
            elif (x + y) % 4 == 0 and nx < 0.35:
                col = fol[6]
            elif nx < -0.25:
                col = fol[5]
            elif nx < 0.3:
                col = fol[4]
            else:
                col = fol[3] if nx < 0.6 else fol[2]
            put(img, x, y, col)

    # 5. Broad green paddle rising from the open creamy top (x=12..19, y=1..12)
    paddle_mask = set()
    for y in range(1, 13):
        if y == 1:
            x0, x1 = 13, 18
        elif 2 <= y <= 7:
            x0, x1 = 12, 19  # Broad 8px-wide paddle blade
        elif y == 8:
            x0, x1 = 13, 18
        elif y == 9:
            x0, x1 = 14, 17
        else:
            x0, x1 = 14, 17  # Sturdy neck descending into the butter
        for x in range(x0, x1 + 1):
            paddle_mask.add((x, y))

    for (x, y) in paddle_mask:
        # Submerge base cleanly into the whipped butter with no dark bottom box line
        if y == 12:
            col = crm[6] if x <= 15 else yel[5]
            put(img, x, y, col)
            continue
        if is_border_4(paddle_mask, x, y, w, h):
            put(img, x, y, fol[0])
            continue

        # 3/4 top bevel plane on paddle crown (y==2) and left lit bevel (x==13)
        if y == 2:
            col = fol[6] if x < 18 else fol[5]
        elif x == 13 and y <= 7:
            col = fol[6]
        elif y in (4, 5) and x in (14, 17):
            # Classic churn-paddle agitator slots
            col = fol[1] if y == 4 else fol[2]
        elif x <= 15:
            col = fol[5]
        elif x == 16:
            col = fol[4]
        else:
            col = fol[3]
        put(img, x, y, col)

    # Fresh butter dollop clinging around the paddle where it rises out of the cream
    put(img, 13, 11, crm[6])
    put(img, 14, 11, crm[6])
    put(img, 17, 11, yel[5])
    put(img, 18, 11, crm[5])

    # 6. Front three yellow buttercup petals cupping the lower churn (#3 Front-Left, #4 Front-Right, #5 Front-Center)
    paint_buttercup_petal(pcx=6.8, pcy=23.8, rx=5.0, ry=4.0, tilt_deg=24.0, is_back=False)
    paint_buttercup_petal(pcx=24.2, pcy=23.8, rx=5.0, ry=4.0, tilt_deg=-24.0, is_back=False)
    paint_buttercup_petal(pcx=15.5, pcy=26.0, rx=5.6, ry=3.8, tilt_deg=0.0, is_back=False)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-daisy-parade-bass", (32, 32), draw_daisy_parade_bass),
        ("fa-fairy-peapod-pencil-box", (48, 16), draw_peapod_pencil_box),
        ("fa-fairy-buttercup-butter-churn", (32, 32), draw_buttercup_butter_churn),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()