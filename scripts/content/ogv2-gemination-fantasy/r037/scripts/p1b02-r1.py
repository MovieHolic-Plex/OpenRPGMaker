import sys
import os
import math
import random
from pathlib import Path
from PIL import Image

PALETTE_RAW = {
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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), color)


def fill_ellipse_exact(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx if rx > 0 else 0
            dy = (y - cy) / ry if ry > 0 else 0
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, color)


def validate_image(img, sprite_id):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal RGB {(r,g,b)} at ({x},{y})")


def draw_camp_boot_bath():
    """
    fa-camp-boot-bath: 32x16 px.
    An oval mustard canvas footbath sits open on the ground, with a dark blue
    water surface and three broad accordion folds across its low front.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    yel = PAL["yellow"]
    blu = PAL["blue"]
    nav = PAL["navy"]
    shd = PAL["pavement"]

    # 1. Soft opaque contact shadow on the ground underneath
    for y in range(11, 16):
        for x in range(2, 30):
            dx = (x - 15.8) / 14.0
            dy = (y - 12.8) / 2.6
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, shd[0] if dx * dx + dy * dy < 0.75 else shd[1])

    # 2. Basin front canvas wall & three broad accordion folds across its low front
    # Top rim outer ellipse: center (15.5, 4.8), rx=13.0, ry=3.6 -> y spans 1..8
    # Bottom base ellipse: center (15.5, 11.2), rx=12.6, ry=3.3 -> front bottom reaches y=14
    cx = 15.5
    for x in range(2, 30):
        nx_top = (x - cx) / 13.0
        nx_bot = (x - cx) / 12.6
        if abs(nx_top) > 1.0 and abs(nx_bot) > 1.0:
            continue
        y_front_rim = 4.8 + 3.6 * math.sqrt(max(0.0, 1.0 - min(1.0, nx_top * nx_top)))
        y_base = 11.2 + 3.3 * math.sqrt(max(0.0, 1.0 - min(1.0, nx_bot * nx_bot)))
        yt = int(round(y_front_rim))
        yb = int(round(y_base))

        if x <= 7:
            h_light = 0
        elif x <= 17:
            h_light = 1
        elif x <= 23:
            h_light = 0
        else:
            h_light = -1

        for y in range(yt, yb + 1):
            if y == yb:
                put_px(img, x, y, yel[0])
            else:
                dy_from_rim = y - yt
                # 3 distinct accordion folds stacked across the low front wall
                if dy_from_rim in (0, 2, 4):
                    c_idx = min(4, max(2, 3 + h_light))
                    if 8 <= x <= 14 and dy_from_rim in (0, 2):
                        c_idx = 4
                    put_px(img, x, y, yel[c_idx])
                else:
                    c_idx = min(2, max(0, 1 + h_light))
                    if dy_from_rim >= 5:
                        c_idx = max(0, c_idx - 1)
                    put_px(img, x, y, yel[c_idx])

    # Scalloped outer accordion profile on left and right flanks
    for fold_y in (6, 8, 10):
        put_px(img, 1, fold_y, yel[0])
        put_px(img, 2, fold_y, yel[3])
        put_px(img, 2, fold_y + 1, yel[0])

        put_px(img, 30, fold_y, yel[0])
        put_px(img, 29, fold_y, yel[2])
        put_px(img, 29, fold_y + 1, yel[0])

    # Small stitched canvas carry-loop tabs on left & right rims
    put_px(img, 1, 4, yel[0])
    put_px(img, 1, 5, yel[0])
    put_px(img, 2, 4, yel[4])
    put_px(img, 2, 5, yel[2])

    put_px(img, 30, 4, yel[0])
    put_px(img, 30, 5, yel[0])
    put_px(img, 29, 4, yel[2])
    put_px(img, 29, 5, yel[1])

    # 3. Top Rim, Interior Canvas Wall, and Dark Blue Water Surface
    for y in range(1, 10):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.0
            dy = (y - 4.8) / 3.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.08:
                dx_in = (x - 15.5) / 11.2
                dy_in = (y - 5.0) / 2.6
                d2_in = dx_in * dx_in + dy_in * dy_in
                if d2 > 0.86:
                    if y <= 4 or x <= 4 or x >= 27:
                        put_px(img, x, y, yel[0])
                    else:
                        put_px(img, x, y, yel[1])
                elif d2_in > 1.0:
                    if y <= 3 and x < 22:
                        put_px(img, x, y, yel[4] if 7 <= x <= 16 else yel[3])
                    elif y >= 6:
                        put_px(img, x, y, yel[5] if 8 <= x <= 15 else (yel[4] if x < 22 else yel[2]))
                    else:
                        put_px(img, x, y, yel[3] if x < 16 else yel[2])
                else:
                    dx_w = (x - 15.5) / 10.8
                    dy_w = (y - 5.5) / 2.2
                    if dx_w * dx_w + dy_w * dy_w > 1.0 and y <= 4:
                        put_px(img, x, y, yel[1] if x < 16 else yel[0])
                    else:
                        dist_center = math.sqrt(dx_w * dx_w + dy_w * dy_w)
                        if y <= 3 or dist_center > 0.85:
                            put_px(img, x, y, nav[1] if y == 3 else blu[0])
                        elif x > 21:
                            put_px(img, x, y, blu[1])
                        elif 8 <= x <= 19 and y in (5, 6):
                            put_px(img, x, y, blu[2])
                        else:
                            put_px(img, x, y, blu[1])

    # Crisp water surface ripples & specular glints
    for x in range(9, 15):
        put_px(img, x, 5, blu[3])
    put_px(img, 10, 5, blu[4])
    put_px(img, 11, 5, blu[5])
    for x in range(16, 21):
        put_px(img, x, 6, blu[3])
    put_px(img, 18, 6, blu[4])

    for x in range(7, 25):
        if img.getpixel((x, 3)) in yel and img.getpixel((x, 4)) in (blu + nav):
            put_px(img, x, 4, blu[0])

    # Ensure crisp dark mustard bottom outline across the front face
    for x in range(4, 28):
        col_ys = [y for y in range(8, 16) if img.getpixel((x, y)) in yel]
        if col_ys:
            put_px(img, x, max(col_ys), yel[0])

    return img


def draw_tripod_sling_chair():
    """
    fa-tripod-sling-chair: 32x48 px.
    Three stout ash poles meet above a deep chestnut sling seat whose high
    triangular back and rolled front lip leave clear gaps between the feet.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    ash = PAL["cream"]
    chst = PAL["cha"]
    stl = PAL["steel"]
    shd = PAL["pavement"]

    # 1. Ground contact shadows under the 3 tripod feet (leaving wide open gaps between the feet)
    fill_ellipse_exact(img, 16.0, 40.5, 3.2, 1.4, shd[1])
    fill_ellipse_exact(img, 16.0, 40.3, 2.2, 1.0, shd[0])

    fill_ellipse_exact(img, 4.8, 45.5, 3.4, 1.5, shd[1])
    fill_ellipse_exact(img, 4.5, 45.3, 2.3, 1.0, shd[0])

    fill_ellipse_exact(img, 26.8, 45.5, 3.4, 1.5, shd[1])
    fill_ellipse_exact(img, 26.8, 45.3, 2.3, 1.0, shd[0])

    fill_ellipse_exact(img, 16.0, 43.5, 4.5, 1.3, shd[2])

    def draw_ash_pole(x0, y0, x1, y1, radius=2.1, shade_shift=0):
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 3) + 1
        dx_line = x1 - x0
        dy_line = y1 - y0
        length = math.hypot(dx_line, dy_line) or 1.0

        pts = {}
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + dx_line * t
            cy = y0 + dy_line * t
            for oy in range(-4, 5):
                for ox in range(-4, 5):
                    px_x = int(round(cx + ox))
                    px_y = int(round(cy + oy))
                    vx = px_x - x0
                    vy = px_y - y0
                    proj = (vx * dx_line + vy * dy_line) / (length * length)
                    if -0.02 <= proj <= 1.02:
                        closest_x = x0 + max(0.0, min(1.0, proj)) * dx_line
                        closest_y = y0 + max(0.0, min(1.0, proj)) * dy_line
                        dist = math.hypot(px_x - closest_x, px_y - closest_y)
                        if dist <= radius:
                            signed = ((px_x - closest_x) * 0.85 + (px_y - closest_y) * 0.52) / radius
                            pts[(px_x, px_y)] = (dist, signed)

        for (px_x, px_y), (dist, signed) in pts.items():
            if dist >= radius - 0.85:
                col = ash[0]
            else:
                if signed < -0.35:
                    idx = 5
                elif signed < 0.15:
                    idx = 4
                elif signed < 0.55:
                    idx = 3
                else:
                    idx = 2
                if (px_y * 3 + px_x) % 11 == 0 and idx >= 3:
                    idx -= 1
                idx = max(1, min(6, idx + shade_shift))
                col = ash[idx]
            put_px(img, px_x, px_y, col)

    # 2. Back-center stout ash pole
    draw_ash_pole(16.0, 2.5, 16.0, 39.5, radius=2.1, shade_shift=-1)
    for dx in (-1, 0, 1):
        put_px(img, 16 + dx, 40, ash[0])
        put_px(img, 16 + dx, 1, ash[0])
        put_px(img, 16 + dx, 2, ash[5] if dx <= 0 else ash[4])
    put_px(img, 14, 2, ash[0])
    put_px(img, 18, 2, ash[0])

    # 3. Front-left and front-right stout ash poles meeting above the sling seat
    draw_ash_pole(19.5, 2.2, 4.5, 44.8, radius=2.25, shade_shift=0)
    draw_ash_pole(12.5, 2.2, 27.0, 44.8, radius=2.25, shade_shift=0)

    for ox in (3, 4, 5):
        put_px(img, ox, 45, ash[0])
    for ox in (26, 27, 28):
        put_px(img, ox, 45, ash[0])

    # 3/4 circular end-grain faces of crossed front pole tips
    fill_ellipse_exact(img, 12.2, 2.0, 2.1, 1.4, ash[0])
    fill_ellipse_exact(img, 12.2, 2.0, 1.3, 0.8, ash[6])
    put_px(img, 12, 2, ash[5])

    fill_ellipse_exact(img, 19.5, 2.0, 2.1, 1.4, ash[0])
    fill_ellipse_exact(img, 19.5, 2.0, 1.3, 0.8, ash[5])
    put_px(img, 19, 2, ash[6])

    # 4. Leather lashing binding where the 3 poles meet at (16, 5..8)
    for y in range(5, 9):
        half_w = 3 if y in (6, 7) else 2
        for x in range(16 - half_w - 1, 16 + half_w + 2):
            if abs(x - 16) == half_w + 1:
                put_px(img, x, y, chst[0])
            elif y in (5, 8):
                put_px(img, x, y, chst[0] if abs(x - 16) == half_w else chst[3])
            else:
                c_idx = 5 if x < 16 else (4 if x == 16 else 2)
                if y == 7:
                    c_idx -= 1
                put_px(img, x, y, chst[c_idx])

    # Steel suspension ring & leather hanger strap to top of triangular back
    put_px(img, 15, 9, stl[1])
    put_px(img, 16, 9, stl[4])
    put_px(img, 17, 9, stl[0])
    put_px(img, 15, 10, chst[0])
    put_px(img, 16, 10, chst[4])
    put_px(img, 17, 10, chst[0])

    # 5. Deep Chestnut Sling Seat: High Triangular Back + Deep Concave Seat Bowl
    for y in range(11, 32):
        t = (y - 11) / 19.0
        sag_in = math.sin(min(1.0, t) * math.pi) * 0.7
        half_span = 1.0 + t * 8.2 - sag_in
        xl = int(round(15.8 - half_span))
        xr = int(round(15.8 + half_span))

        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                put_px(img, x, y, chst[0])
                continue
            if x == xl + 1:
                put_px(img, x, y, chst[5] if y < 25 else chst[4])
                continue
            if x == xr - 1:
                put_px(img, x, y, chst[3] if y < 22 else chst[2])
                continue

            nx = (x - 15.8) / max(1.0, half_span)
            if y < 21:
                if x == 16 and y >= 15:
                    shade = 2
                elif nx < -0.2:
                    shade = 3
                elif nx < 0.45:
                    shade = 4
                else:
                    shade = 3
                if y <= 14:
                    shade = 5 if x <= 16 else 3
                put_px(img, x, y, chst[shade])
            else:
                bowl_dy = (y - 25.5) / 5.0
                pocket_dist = nx * nx * 0.7 + bowl_dy * bowl_dy
                if pocket_dist < 0.28:
                    shade = 1
                elif pocket_dist < 0.65:
                    shade = 2
                elif y >= 28:
                    shade = 4 if nx < 0.3 else 3
                else:
                    shade = 3 if nx > -0.2 else 2
                put_px(img, x, y, chst[shade])

    for x in range(11, 21):
        cy_crease = 21 + int(round(1.5 * (1.0 - ((x - 15.8) / 5.5) ** 2)))
        put_px(img, x, cy_crease, chst[1])

    # 6. Rolled Front Lip & Seat Underbelly (leaving y=37..45 open between the legs)
    for x in range(7, 25):
        nx = (x - 15.8) / 9.0
        if abs(nx) > 1.0:
            continue
        curve = math.sqrt(max(0.0, 1.0 - nx * nx))
        lip_top = int(round(28.5 + 2.8 * curve))
        lip_bot = int(round(31.5 + 3.8 * curve))
        belly_bot = lip_bot + (1 if abs(nx) < 0.65 else 0)

        for y in range(lip_top, belly_bot + 1):
            if y == belly_bot or x in (7, 24):
                put_px(img, x, y, chst[0])
            elif y == lip_top:
                put_px(img, x, y, chst[2] if nx < 0.4 else chst[1])
            elif y == lip_top + 1:
                if -0.65 <= nx <= 0.25:
                    put_px(img, x, y, chst[6])
                elif nx < 0.65:
                    put_px(img, x, y, chst[5])
                else:
                    put_px(img, x, y, chst[4])
            elif y == lip_top + 2:
                if nx < 0.2:
                    put_px(img, x, y, chst[5])
                elif nx < 0.65:
                    put_px(img, x, y, chst[4])
                else:
                    put_px(img, x, y, chst[3])
            elif y == lip_top + 3:
                put_px(img, x, y, chst[2] if nx < 0.3 else chst[1])
            else:
                put_px(img, x, y, chst[1])

    # 7. Leather pole cuffs & brass rivets wrapping the left and right poles
    for dy in range(-2, 3):
        for dx in range(-2, 2):
            px_x, px_y = 8 + dx, 30 + dy
            if dx in (-2, 1) or abs(dy) == 2:
                put_px(img, px_x, px_y, chst[0])
            else:
                put_px(img, px_x, px_y, chst[5] if dy <= 0 and dx <= 0 else chst[3])
    put_px(img, 8, 30, PAL["yellow"][4])

    for dy in range(-2, 3):
        for dx in range(-1, 3):
            px_x, px_y = 23 + dx, 30 + dy
            if dx in (-1, 2) or abs(dy) == 2:
                put_px(img, px_x, px_y, chst[0])
            else:
                put_px(img, px_x, px_y, chst[4] if dy <= 0 else chst[2])
    put_px(img, 24, 30, PAL["yellow"][3])

    return img


def draw_travel_pie_safe():
    """
    fa-travel-pie-safe: 32x32 px.
    A round bentwood carrier stands open with its lid propped behind it and
    one broad lattice-topped pie visible through a deep cutaway in the front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ced = PAL["cedar"]
    wd = PAL["wood"]
    ora = PAL["orange"]
    yel = PAL["yellow"]
    red = PAL["red"]
    mpl = PAL["maple"]
    stl = PAL["steel"]
    shd = PAL["pavement"]

    # 1. Ground contact shadow
    fill_ellipse_exact(img, 16.0, 26.2, 13.5, 4.8, shd[1])
    fill_ellipse_exact(img, 15.8, 26.0, 12.6, 4.2, shd[0])

    # 2. Propped Round Bentwood Lid leaning behind the open carrier
    lid_cx, lid_cy, lid_rx, lid_ry = 16.2, 8.5, 9.8, 7.2
    for y in range(1, 15):
        for x in range(5, 28):
            dx_b = (x - (lid_cx - 0.8)) / lid_rx
            dy_b = (y - (lid_cy - 0.6)) / lid_ry
            dx_f = (x - lid_cx) / lid_rx
            dy_f = (y - lid_cy) / lid_ry
            d2_b = dx_b * dx_b + dy_b * dy_b
            d2_f = dx_f * dx_f + dy_f * dy_f

            if d2_f <= 1.0:
                dist = math.sqrt(d2_f)
                if dist > 0.88:
                    put_px(img, x, y, wd[0] if x > 20 else ced[0])
                elif dist > 0.74:
                    put_px(img, x, y, ced[5] if (x < 17 and y < 7) else (ced[4] if x < 21 else ced[2]))
                else:
                    grain = 1 if (y % 3 == 0 and (x + y) % 5 != 0) else 0
                    base_idx = 3 if (x - 16) + (y - 6) < 3 else 2
                    put_px(img, x, y, ced[max(1, base_idx - grain)])
            elif d2_b <= 1.0:
                if d2_b > 0.84:
                    put_px(img, x, y, ced[0])
                else:
                    put_px(img, x, y, ced[6] if x < 17 else ced[4])

    # Top leather tab on propped lid
    put_px(img, 15, 0, ced[0])
    put_px(img, 16, 0, ced[0])
    put_px(img, 17, 0, ced[0])
    put_px(img, 14, 1, ced[0])
    put_px(img, 15, 1, ced[5])
    put_px(img, 16, 1, ced[4])
    put_px(img, 17, 1, ced[0])

    # 3. Back Interior Wall & Wooden Floor of the Round Bentwood Carrier Drum
    cx = 15.5
    rx = 12.5
    ry = 5.0

    for y in range(8, 29):
        for x in range(3, 29):
            nx = (x - cx) / rx
            if abs(nx) > 1.0:
                continue
            y_top_back = 13.5 - ry * math.sqrt(max(0.0, 1.0 - nx * nx))
            y_bot_front = 24.5 + ry * math.sqrt(max(0.0, 1.0 - nx * nx))
            if y_top_back <= y <= y_bot_front:
                dx_fl = (x - cx) / 11.5
                dy_fl = (y - 23.5) / 4.3
                if dx_fl * dx_fl + dy_fl * dy_fl <= 1.0 and y >= 19:
                    put_px(img, x, y, wd[2] if x > 14 else wd[1])
                else:
                    if nx < -0.35:
                        col = wd[2]
                    elif nx < 0.25:
                        col = wd[3] if y > 13 else wd[2]
                    else:
                        col = ced[2] if (y % 4 != 0) else wd[3]
                    put_px(img, x, y, col)

    # Back top rim lip of the open carrier drum
    for x in range(3, 29):
        nx = (x - cx) / rx
        if abs(nx) > 1.0:
            continue
        y_back = 13.5 - ry * math.sqrt(max(0.0, 1.0 - nx * nx))
        yb_int = int(round(y_back))
        put_px(img, x, yb_int, ced[0])
        put_px(img, x, yb_int + 1, ced[5] if x < 17 else ced[4])
        if abs(nx) > 0.85:
            put_px(img, x, yb_int + 2, ced[4] if x < 16 else ced[3])

    # 4. Broad Lattice-Topped Pie inside the carrier
    pie_cx = 15.5
    pie_top_cy = 19.6
    pie_rx = 9.6
    pie_ry = 3.8

    # Sloped tin pie pan visible in front cutaway
    for x in range(6, 26):
        nx = (x - pie_cx) / (pie_rx - 0.4)
        if abs(nx) > 1.0:
            continue
        y_dish_top = int(round(pie_top_cy + pie_ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
        y_dish_bot = int(round(21.8 + 3.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        for y in range(y_dish_top, y_dish_bot + 1):
            if y == y_dish_bot:
                put_px(img, x, y, stl[0])
            else:
                s_idx = 4 if (-0.5 <= nx <= 0.1) else (3 if nx < 0.55 else 2)
                put_px(img, x, y, stl[s_idx])

    # Pie crust rim, berry filling, and woven crisscross lattice top
    for y in range(15, 25):
        for x in range(6, 26):
            dx = (x - pie_cx) / pie_rx
            dy = (y - pie_top_cy) / pie_ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.06:
                if d2 > 0.88:
                    put_px(img, x, y, ora[0] if y >= 20 else PAL["floorwood"][1])
                elif d2 > 0.64:
                    crimp = ((x + y) % 2 == 0)
                    if y < 18:
                        c = yel[4] if crimp else ora[3]
                    elif x < 18:
                        c = yel[5] if crimp else yel[3]
                    else:
                        c = ora[4] if crimp else ora[2]
                    put_px(img, x, y, c)
                else:
                    u = x + int(round((y - 16) * 1.8))
                    v = x - int(round((y - 16) * 1.8))
                    strip_u = (u % 4 in (0, 1))
                    strip_v = (v % 4 in (0, 1))

                    if strip_u or strip_v:
                        is_center_ridge = (u % 4 == 0 and strip_u) or (v % 4 == 0 and strip_v)
                        if strip_u and strip_v:
                            put_px(img, x, y, yel[4] if x < 18 else ora[4])
                        elif is_center_ridge:
                            put_px(img, x, y, yel[3] if x < 19 else ora[3])
                        else:
                            put_px(img, x, y, ora[3] if x < 17 else ora[2])
                    else:
                        if (x + y) % 5 == 0:
                            put_px(img, x, y, red[3])
                        elif x < 16:
                            put_px(img, x, y, mpl[2])
                        else:
                            put_px(img, x, y, mpl[1])

    # 5. Front & Side Bentwood Carrier Wall with Deep Cutaway in the Front
    for x in range(3, 29):
        nx = (x - cx) / rx
        if abs(nx) > 1.0:
            continue
        ell_span = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_rim_front = int(round(13.5 + ry * ell_span))
        y_base_front = int(round(24.5 + ry * ell_span))

        if x <= 7 or x >= 24:
            wall_top = y_rim_front
            in_cutaway = False
        elif x in (8, 23):
            wall_top = y_rim_front + 3
            in_cutaway = True
        elif x in (9, 22):
            wall_top = y_rim_front + 6
            in_cutaway = True
        else:
            wall_top = y_base_front - 3
            in_cutaway = True

        if x <= 5:
            wood_col = 3
        elif x <= 11:
            wood_col = 5
        elif x <= 17:
            wood_col = 4
        elif x <= 23:
            wood_col = 3
        else:
            wood_col = 2

        for y in range(wall_top, y_base_front + 1):
            if x in (3, 28) or y == y_base_front:
                put_px(img, x, y, wd[0] if (x >= 22 or y == y_base_front) else ced[0])
                continue

            if y == wall_top:
                if in_cutaway:
                    put_px(img, x, y, ced[0])
                else:
                    put_px(img, x, y, ced[6] if x < 15 else ced[4])
                continue

            if in_cutaway and y == wall_top + 1 and 10 <= x <= 21:
                put_px(img, x, y, ced[5] if x < 17 else ced[4])
                continue

            if x == 9 and y >= y_rim_front + 6 and y < y_base_front - 3:
                put_px(img, x, y, ced[0])
                continue
            if x == 22 and y >= y_rim_front + 6 and y < y_base_front - 3:
                put_px(img, x, y, wd[0])
                continue

            is_hoop_seam = (y == y_base_front - 3 and not in_cutaway) or (
                y == y_rim_front + 2 and not in_cutaway
            )
            c_idx = wood_col
            if is_hoop_seam or y == y_base_front - 1:
                c_idx = max(1, c_idx - 1)

            put_px(img, x, y, ced[c_idx])

    # Bentwood lapped seam & copper tacks
    for ty in (18, 21, 24):
        put_px(img, 6, ty, ora[4])
        put_px(img, 7, ty, ced[1])
    for tx in (11, 16, 20):
        put_px(img, tx, 28, ora[3] if tx < 18 else ora[2])

    # Side bail handle ears + brass pivot pins
    put_px(img, 2, 14, ced[0])
    put_px(img, 2, 15, ced[4])
    put_px(img, 2, 16, ced[3])
    put_px(img, 2, 17, ced[0])
    put_px(img, 1, 15, ced[0])
    put_px(img, 1, 16, ced[0])
    put_px(img, 4, 15, yel[4])

    put_px(img, 29, 14, wd[0])
    put_px(img, 29, 15, ced[3])
    put_px(img, 29, 16, ced[2])
    put_px(img, 29, 17, wd[0])
    put_px(img, 30, 15, wd[0])
    put_px(img, 30, 16, wd[0])
    put_px(img, 27, 15, yel[3])

    for y in range(11, 25):
        row_xs = [x for x in range(2, 30) if img.getpixel((x, y))[3] == 255]
        if row_xs:
            lx, rx_end = min(row_xs), max(row_xs)
            if lx <= 4:
                put_px(img, lx, y, ced[0])
            if rx_end >= 27:
                put_px(img, rx_end, y, wd[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-camp-boot-bath": ((32, 16), draw_camp_boot_bath),
        "fa-tripod-sling-chair": ((32, 48), draw_tripod_sling_chair),
        "fa-travel-pie-safe": ((32, 32), draw_travel_pie_safe),
    }

    for sprite_id, (expected_size, builder) in sprites.items():
        img = builder()
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_image(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()