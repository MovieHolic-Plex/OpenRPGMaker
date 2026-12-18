import math
import os
import random
import sys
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def pset(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def render_region(img, coords, fill_fn, outline_color):
    w, h = img.size
    valid = {(x, y) for (x, y) in coords if 0 <= x < w and 0 <= y < h}
    for x, y in valid:
        is_border = (
            (x - 1, y) not in valid
            or (x + 1, y) not in valid
            or (x, y - 1) not in valid
            or (x, y + 1) not in valid
        )
        if is_border:
            img.putpixel((x, y), outline_color)
        else:
            img.putpixel((x, y), fill_fn(x, y))


def ellipse_coords(cx, cy, rx, ry):
    pts = set()
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def draw_clamshell_camp_basket():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cedar = PAL["cedar"]
    straw = PAL["straw"]
    wood = PAL["wood"]
    red = PAL["red"]
    cream = PAL["cream"]
    pavement = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the oval basket
    for x, y in ellipse_coords(15.5, 28.2, 10.2, 2.3):
        pset(img, x, y, pavement[0])
    for x, y in ellipse_coords(15.5, 28.0, 7.6, 1.5):
        pset(img, x, y, ink[0])

    # 2. Deep oval wicker basket body (3/4 top-down)
    basket_pts = set()
    for y in range(10, 29):
        for x in range(7, 25):
            # Top rim ellipse at cy=14.0, rx=8.8, ry=4.2
            # Bottom base curve at cy=24.2, rx=7.6, ry=4.3
            if y <= 14:
                dx = (x - 15.5) / 8.8
                dy = (y - 14.0) / 4.2
                if dx * dx + dy * dy <= 1.0:
                    basket_pts.add((x, y))
            elif y >= 24:
                dx = (x - 15.5) / 7.6
                dy = (y - 24.2) / 4.3
                if dx * dx + dy * dy <= 1.0:
                    basket_pts.add((x, y))
            else:
                t = (y - 14.0) / 10.2
                rx_y = 8.8 * (1.0 - t) + 7.6 * t
                if abs(x - 15.5) <= rx_y:
                    basket_pts.add((x, y))

    def wicker_body_fill(x, y):
        nx = (x - 15.5) / 8.5
        # Base wooden foot band near bottom
        dx_b = (x - 15.5) / 7.5
        y_base = 23.6 + 3.4 * math.sqrt(max(0.0, 1.0 - dx_b * dx_b))
        if y >= y_base - 0.6:
            return wood[3] if nx < -0.15 else (wood[2] if nx < 0.35 else wood[1])

        # Woven wicker cane pattern
        rib = (y % 2 == 0)
        cane = ((x + (y // 2) * 2) % 4) < 2
        if nx < -0.35:
            if rib:
                return straw[4] if cane else cedar[5]
            return cedar[4] if cane else cedar[3]
        elif nx < 0.22:
            if rib:
                return cedar[5] if cane else cedar[4]
            return cedar[3] if cane else cedar[2]
        elif nx < 0.58:
            if rib:
                return cedar[3] if cane else cedar[2]
            return cedar[2] if cane else cedar[1]
        else:
            return cedar[2] if (rib and cane) else cedar[1]

    render_region(img, basket_pts, wicker_body_fill, cedar[0])

    # Braided upper back rim highlight before interior cutout
    for x in range(8, 24):
        dx = (x - 15.5) / 8.2
        if abs(dx) <= 1.0:
            y_back = int(round(14.0 - 3.6 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            pset(img, x, y_back, straw[4] if x < 16 else cedar[4])

    # 3. Deep oval cavity lined with red checked gingham
    def gingham_color(x, y, zone):
        # 2x2 check grid for unmistakable picnic gingham at 1x
        gx = (x // 2) % 2
        gy = (y // 2) % 2
        if zone == "cavity_deep":
            if gx == 0 and gy == 0:
                return red[1]
            elif gx == 1 and gy == 1:
                return cream[2]
            return red[2]
        elif zone == "cavity_wall":
            if gx == 0 and gy == 0:
                return red[2]
            elif gx == 1 and gy == 1:
                return cream[4]
            return red[3]
        elif zone == "rim_roll":
            if gx == 0 and gy == 0:
                return red[4]
            elif gx == 1 and gy == 1:
                return cream[6]
            return red[5]
        elif zone == "flap_lit":
            if gx == 0 and gy == 0:
                return red[3]
            elif gx == 1 and gy == 1:
                return cream[5]
            return red[4]
        else:  # flap_shade
            if gx == 0 and gy == 0:
                return red[2]
            elif gx == 1 and gy == 1:
                return cream[3]
            return red[3]

    for y in range(11, 18):
        for x in range(8, 24):
            dx = (x - 15.5) / 7.3
            dy = (y - 14.0) / 3.2
            if dx * dx + dy * dy <= 1.0:
                if y >= 15:
                    pset(img, x, y, red[0] if y == 16 and abs(x - 15.5) < 5 else gingham_color(x, y, "cavity_deep"))
                elif x > 18 or y == 14:
                    pset(img, x, y, gingham_color(x, y, "cavity_deep"))
                else:
                    pset(img, x, y, gingham_color(x, y, "cavity_wall"))

    # Inner dark crease under back wicker rim so the cavity looks deep
    for x in range(9, 23):
        dx = (x - 15.5) / 7.1
        if abs(dx) <= 1.0:
            y_in = int(round(14.0 - 2.9 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            pset(img, x, y_in, red[1])

    # 4. Two wicker lids open like wings on either side
    def wing_uv(px, py, side):
        mx = px if side == "left" else (31 - px)
        # Hinge midpoint at (8.2, 13.0)
        # u points outward-upward (-7.0, -5.6), v runs back-to-front (-0.6, 3.6)
        dx = mx - 8.2
        dy = py - 13.0
        ux, uy = -7.0, -5.6
        vx, vy = -0.6, 3.6
        det = ux * vy - uy * vx
        u = (dx * vy - dy * vx) / det
        v = (ux * dy - uy * dx) / det
        return u, v

    for side in ("left", "right"):
        wing_pts = set()
        for y in range(3, 19):
            for x in range(0, 32):
                u, v = wing_uv(x, y, side)
                # Main D-shaped wing + 1px front rim thickness
                in_main = (u >= -0.04) and (u * u + v * v <= 1.04)
                in_lip = (u >= 0.02) and (v > 0.1) and (u * u + (v - 0.16) ** 2 <= 1.04)
                if in_main or in_lip:
                    wing_pts.add((x, y))

        def wing_fill(x, y, s=side):
            u, v = wing_uv(x, y, s)
            r = math.hypot(u, v)
            weave = ((x + y) % 2 == 0)
            if s == "left":
                # Caught directly by top-left light
                if r >= 0.78:
                    return straw[5] if v < 0.25 else cedar[5]
                if v > 0.55:
                    return cedar[4] if weave else cedar[3]
                return straw[4] if weave else cedar[5]
            else:
                # Right wing angled away toward top-right: top-left edge lit, lower-right shaded
                if r >= 0.78:
                    return straw[4] if (v < -0.15) else (cedar[4] if v < 0.35 else cedar[2])
                if u > 0.55 and v > 0.15:
                    return cedar[2] if weave else cedar[1]
                if v < -0.1:
                    return cedar[5] if weave else cedar[4]
                return cedar[4] if weave else cedar[3]

        render_region(img, wing_pts, wing_fill, cedar[0])

    # Dark wood/leather hinge straps anchoring both wings to basket rim
    for hy in (11, 15):
        hx_l = 8 if hy == 11 else 7
        hx_r = 31 - hx_l
        pset(img, hx_l, hy, wood[0])
        pset(img, hx_l + 1, hy, wood[2])
        pset(img, hx_r, hy, wood[0])
        pset(img, hx_r - 1, hy, wood[1])

    # 5. Red checked lining folded over the front rim
    flap_pts = set()
    for x in range(9, 23):
        dx = (x - 15.5) / 7.5
        y_rim = int(round(14.3 + 3.1 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        # Gentle draped apron hang across the front face
        hang = int(round(5.2 * math.sqrt(max(0.15, 1.0 - (dx * 0.85) ** 2))))
        wave = 1 if ((x // 3) % 2 == 1 and abs(x - 15.5) < 5.5) else 0
        y_bot = y_rim + hang + wave
        for y in range(y_rim - 1, y_bot + 1):
            flap_pts.add((x, y))
        # Cast 1px contact shadow onto the wicker front directly beneath the cloth overhang
        if (x, y_bot + 1) in basket_pts:
            pset(img, x, y_bot + 1, cedar[1])

    for x, y in sorted(flap_pts):
        dx = (x - 15.5) / 7.5
        y_rim = int(round(14.3 + 3.1 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        is_left_edge = (x - 1, y) not in flap_pts
        is_right_edge = (x + 1, y) not in flap_pts
        is_bot_edge = (x, y + 1) not in flap_pts
        is_top_edge = (x, y - 1) not in flap_pts

        if is_bot_edge or ((is_left_edge or is_right_edge) and y >= y_rim):
            pset(img, x, y, red[0])
        elif is_top_edge:
            pset(img, x, y, gingham_color(x, y, "rim_roll"))
        elif y <= y_rim:
            pset(img, x, y, gingham_color(x, y, "rim_roll") if x < 19 else gingham_color(x, y, "flap_lit"))
        else:
            zone = "flap_lit" if x < 17 else "flap_shade"
            pset(img, x, y, gingham_color(x, y, zone))

    return img


def draw_forked_packing_bench():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    stone = PAL["stone"]
    white = PAL["white"]
    cream = PAL["cream"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    red = PAL["red"]
    yellow = PAL["yellow"]
    pavement = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Ground contact shadows under the forked birch bases and bench span
    for x, y in ellipse_coords(23.5, 28.2, 17.5, 1.7):
        pset(img, x, y, pavement[0])
    for cx in (8.5, 38.5):
        for x, y in ellipse_coords(cx, 28.3, 5.2, 2.0):
            pset(img, x, y, pavement[0])
        for x, y in ellipse_coords(cx, 28.2, 3.6, 1.3):
            pset(img, x, y, ink[0])

    def birch_bark_shade(x, y, x_left, x_right, shaded_crotch=False):
        span = max(1.0, float(x_right - x_left))
        t = (x - x_left) / span
        # Horizontal dark birch bark lenticels
        if (y in (7, 15, 22, 25) and 0.2 <= t <= 0.72) or (y in (18, 24) and 0.45 <= t <= 0.85):
            return stone[1]
        if shaded_crotch:
            return stone[4] if t < 0.35 else (stone[3] if t < 0.7 else stone[2])
        if t < 0.28:
            return white[6] if y < 22 else white[5]
        elif t < 0.58:
            return white[5] if y < 18 else stone[6]
        elif t < 0.82:
            return stone[5]
        else:
            return stone[3]

    # 2. Back fork prongs of the two forked birch logs (behind the plank)
    for bx0, bx1 in ((9, 13), (34, 38)):
        back_pts = set()
        for y in range(4, 11):
            for x in range(bx0, bx1 + 1):
                if y == 4 and (x == bx0 or x == bx1):
                    continue
                back_pts.add((x, y))

        def back_fill(x, y, x0=bx0, x1=bx1):
            if y <= 5:
                return cedar[3] if (x == (x0 + x1) // 2 and y == 5) else cream[5]
            return birch_bark_shade(x, y, x0 + 1, x1 - 1)

        render_region(img, back_pts, back_fill, stone[0])

    # 3. Broad hewn timber plank cradled inside the forks (top plane y=8..15, front face y=16..19)
    plank_pts = set()
    for y in range(8, 20):
        x_min = 3 if y <= 10 else 2
        x_max = 44 if y <= 10 else 45
        for x in range(x_min, x_max + 1):
            if (y == 8 or y == 19) and (x == x_min or x == x_max):
                continue
            plank_pts.add((x, y))

    def plank_fill(x, y):
        # Front bevel ridge between top plane and front vertical thickness
        if y == 15:
            return cedar[6] if x < 28 else cedar[5]
        # Top plane (8px tall, ~35% of bench height)
        if y < 15:
            # Cast shadow near birch prongs
            if (8 <= x <= 14 and y <= 10) or (33 <= x <= 39 and y <= 10):
                return cedar[3]
            grain = ((x + y * 5) % 11 == 0) or (y in (10, 13) and (x % 7 < 4))
            if x < 18:
                return cedar[4] if grain else cedar[5]
            elif x < 34:
                return cedar[3] if grain else cedar[4]
            else:
                return cedar[3] if not grain else cedar[2]
        # Front vertical slab face (y=16..18)
        else:
            if (5 <= x <= 10) or (37 <= x <= 42):
                return cedar[1]
            if y == 18:
                return cedar[2] if x < 24 else cedar[1]
            grain_f = ((x + y * 3) % 9 == 0)
            if x < 22:
                return cedar[2] if grain_f else cedar[3]
            else:
                return cedar[1] if grain_f else cedar[2]

    render_region(img, plank_pts, plank_fill, cedar[0])
    # Crisp dark bevel separation line at top of front slab where appropriate
    for x in range(3, 45):
        pset(img, x, 15, cedar[6] if x < 24 else cedar[5])

    # 4. Folded red packcloth resting on top of the broad plank (x=14..33, y=6..17)
    cloth_pts = set()
    for y in range(6, 18):
        for x in range(14, 34):
            if y == 6 and (x == 14 or x == 33):
                continue
            if y == 17 and (x == 14 or x == 33):
                continue
            cloth_pts.add((x, y))

    def cloth_fill(x, y):
        # Pinch shadow next to the two wide cinch straps (straps at 17..20 and 27..30)
        near_strap = x in (16, 21, 26, 31)
        # Upper folded canvas layer (y=7..9), fold seam at y=10, lower layer (y=11..13), front folded overhang (y=14..16)
        if y == 10:
            return red[2] if x < 26 else red[1]
        if y == 13:
            return red[5] if (x < 25 and not near_strap) else red[4]
        if y < 13:
            if near_strap:
                return red[2] if x > 25 else red[3]
            if y == 7 and x < 27:
                return red[5]
            return red[4] if x < 26 else red[3]
        else:
            # Front folded double-layer cloth thickness
            if y == 15:
                return red[1]
            return red[3] if (x < 24 and not near_strap) else red[2]

    render_region(img, cloth_pts, cloth_fill, red[0])

    # Cast 1px drop shadow from folded packcloth onto plank top & front
    for x in range(15, 33):
        pset(img, x, 18, cedar[1])
    for y in range(9, 15):
        pset(img, 34, y, cedar[2])

    # 5. Two wide leather straps buckled across the front (x=17..20 and x=27..30)
    for sx0 in (17, 27):
        sx1 = sx0 + 3
        strap_pts = set()
        for y in range(6, 23):
            for x in range(sx0, sx1 + 1):
                if y == 22 and (x == sx0 or x == sx1):
                    continue
                strap_pts.add((x, y))

        def strap_fill(x, y, x0=sx0):
            if y < 13:
                return wood[5] if x == x0 + 1 else wood[4]
            elif y == 13:
                return wood[6] if x == x0 + 1 else wood[5]
            elif y >= 19:
                return wood[3] if x == x0 + 1 else wood[2]
            else:
                return wood[4] if x == x0 + 1 else wood[3]

        render_region(img, strap_pts, strap_fill, wood[0])

        # Wide brass buckle frame across the front (6px wide x 4px tall: sx0-1 .. sx1+1, y=15..18)
        bx_min, bx_max = sx0 - 1, sx1 + 1
        for y in range(15, 19):
            for x in range(bx_min, bx_max + 1):
                is_outer_corner = (x in (bx_min, bx_max)) and (y in (15, 18))
                if is_outer_corner:
                    pset(img, x, y, yellow[0])
                elif y == 15 or x == bx_min:
                    pset(img, x, y, yellow[5] if (y == 15 and x < bx_max - 1) else yellow[4])
                elif y == 18 or x == bx_max:
                    pset(img, x, y, yellow[2] if (y == 18 and x > bx_min + 1) else yellow[3])
                else:
                    # Inner leather pass-through & brass buckle tongue prong
                    if x == sx0 + 1 and y == 16:
                        pset(img, x, y, yellow[5])
                    elif x == sx0 + 1 and y == 17:
                        pset(img, x, y, yellow[3])
                    else:
                        pset(img, x, y, wood[1])

    # 6. Unified lower birch trunks + Y-crotches + front fork prongs cradling the plank front
    for side in ("left", "right"):
        fork_pts = set()
        for y in range(12, 29):
            if side == "left":
                if y <= 19:
                    # Front fork prong rising up across front of plank
                    x0 = 5 if y <= 16 else 6
                    x1 = 9 if y <= 16 else 10
                elif y <= 21:
                    # Y-crotch cradling the underside of the plank (reaches x=13 to meet back prong)
                    x0 = 6
                    x1 = 13 if y == 20 else 12
                else:
                    # Splayed stout birch trunk down to ground
                    splay = (y - 22) // 3
                    x0 = 6 - min(1, splay)
                    x1 = 11 - min(1, (y - 23) // 4)
            else:
                if y <= 19:
                    x0 = 38 if y <= 16 else 37
                    x1 = 42 if y <= 16 else 41
                elif y <= 21:
                    x0 = 34 if y == 20 else 35
                    x1 = 41
                else:
                    splay = (y - 22) // 3
                    x0 = 36 + min(1, (y - 23) // 4)
                    x1 = 41 + min(1, splay)

            for x in range(x0, x1 + 1):
                if y in (12, 28) and (x == x0 or x == x1):
                    continue
                fork_pts.add((x, y))

        def front_fork_fill(x, y, s=side):
            # Pale cut wood oval face on top of the front birch fork prong (y=13..14)
            if y <= 14:
                mid_x = 7 if s == "left" else 40
                if y == 14 and x == mid_x:
                    return cedar[3]
                return cream[5] if x <= mid_x else cream[4]

            # Crotch shadow directly under the plank
            if s == "left":
                in_crotch = (y in (20, 21) and x >= 10)
                row_xs = [px for (px, py) in fork_pts if py == y]
            else:
                in_crotch = (y in (20, 21) and x <= 37)
                row_xs = [px for (px, py) in fork_pts if py == y]
            xl = min(row_xs) + 1
            xr = max(row_xs) - 1
            return birch_bark_shade(x, y, xl, xr, shaded_crotch=in_crotch)

        render_region(img, fork_pts, front_fork_fill, stone[0])

    return img


def draw_trail_bread_iron():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    kuro = PAL["kuro"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    pavement = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the three-footed pot
    for x, y in ellipse_coords(15.5, 28.4, 10.0, 2.1):
        pset(img, x, y, pavement[0])
    for fx in (7.5, 15.5, 23.5):
        fy = 29.3 if fx == 15.5 else 28.3
        for x, y in ellipse_coords(fx, fy, 2.3, 1.1):
            pset(img, x, y, ink[0])

    # 2. Scalloped cast-iron lid tipped back behind the pot rim
    lid_pts = set()
    for x, y in ellipse_coords(15.5, 9.2, 8.2, 5.2):
        lid_pts.add((x, y))

    lobe_centers = []
    for i in range(9):
        theta = math.pi * (0.98 + i * (1.04 / 8.0))
        lx = 15.5 + 7.6 * math.cos(theta)
        ly = 9.1 + 4.8 * math.sin(theta)
        lobe_centers.append((lx, ly))
        for x, y in ellipse_coords(lx, ly, 2.35, 2.15):
            lid_pts.add((x, y))

    def lid_fill(x, y):
        dx = (x - 15.5) / 6.2
        dy = (y - 9.4) / 3.7
        r_dish = dx * dx + dy * dy

        # Scalloped outer flange with radial flutes between lobes
        if r_dish > 1.0:
            # Check proximity to notch valleys between adjacent scallop lobes
            dists = sorted(math.hypot(x - lx, y - ly) for (lx, ly) in lobe_centers)
            in_flute_valley = abs(dists[0] - dists[1]) < 0.45
            if in_flute_valley:
                return kuro[2] if x < 15 else kuro[1]
            if x < 13 and y < 9:
                return kuro[5]
            elif x < 18 and y < 8:
                return kuro[4]
            elif x < 21:
                return kuro[3]
            else:
                return kuro[2]
        else:
            # Recessed inner lid dish
            return kuro[2] if (x + y < 24) else kuro[1]

    render_region(img, lid_pts, lid_fill, kuro[0])

    # Small cast-iron loop handle on the tilted lid center
    pset(img, 14, 7, kuro[5])
    pset(img, 15, 6, kuro[5])
    pset(img, 16, 6, kuro[4])
    pset(img, 17, 7, kuro[3])
    pset(img, 15, 7, kuro[0])
    pset(img, 16, 7, kuro[0])
    pset(img, 15, 8, kuro[1])
    pset(img, 16, 8, kuro[1])

    # 3. Soot-dark back rim of pot opening
    for y in range(12, 17):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.4
            dy = (y - 15.3) / 3.6
            if dx * dx + dy * dy <= 1.0:
                pset(img, x, y, kuro[0] if y == 12 else kuro[1])

    # 4. Golden loaf rising above the soot-dark front rim
    loaf_pts = set()
    for y in range(10, 20):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.2
            dy = (y - 16.0) / 5.9
            if dx * dx + dy * dy <= 1.0:
                loaf_pts.add((x, y))

    def loaf_fill(x, y):
        # Artisan baker's slash across the crown exposing warm golden crumb
        slash_y = 13 - (x - 11) // 4
        if 11 <= x <= 19:
            if y == slash_y:
                return cream[5] if x < 16 else yellow[5]
            if y == slash_y + 1 and 12 <= x <= 18:
                return yellow[4] if x < 16 else orange[4]
            if y == slash_y + 2 and 12 <= x <= 18:
                return orange[2]

        # Directional top-left golden crust shading
        d = math.hypot((x - 12.2) / 7.2, (y - 12.0) / 5.2)
        if d < 0.34:
            return yellow[5] if (x + y) % 2 == 0 else yellow[4]
        elif d < 0.66:
            return yellow[4] if y < 13 else orange[4]
        elif d < 0.96:
            return orange[3]
        elif d < 1.24:
            return orange[2]
        else:
            return orange[1]

    render_region(img, loaf_pts, loaf_fill, orange[0])

    # 5. Three short cast-iron feet under the squat pot
    feet_specs = [
        (6, 9, 23, 28, "left"),
        (14, 17, 24, 29, "center"),
        (22, 25, 23, 28, "right"),
    ]
    for fx0, fx1, fy0, fy1, pos in feet_specs:
        foot_pts = set()
        for y in range(fy0, fy1 + 1):
            for x in range(fx0, fx1 + 1):
                foot_pts.add((x, y))

        def foot_fill(x, y, x0=fx0, p=pos):
            if p == "left":
                return kuro[3] if x == x0 + 1 else kuro[2]
            elif p == "center":
                return kuro[3] if x == x0 + 1 else kuro[1]
            else:
                return kuro[2] if x == x0 + 1 else kuro[1]

        render_region(img, foot_pts, foot_fill, kuro[0])

    # 6. Side lug handles on left and right of pot rim
    for lx0, lx1, is_left in ((2, 5, True), (26, 29, False)):
        lug_pts = {(x, y) for y in range(16, 20) for x in range(lx0, lx1 + 1)}
        render_region(
            img,
            lug_pts,
            lambda x, y, left=is_left: (kuro[4] if y == 17 else kuro[2]) if left else (kuro[3] if y == 17 else kuro[1]),
            kuro[0],
        )

    # 7. Squat black baking pot belly & soot-dark front rim overlapping bottom of loaf
    pot_pts = set()
    for x in range(5, 27):
        dx = (x - 15.5) / 10.5
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_top = int(round(15.0 + 3.4 * arc))
        y_bot = int(round(22.6 + 3.4 * arc))
        for y in range(y_top, y_bot + 1):
            pot_pts.add((x, y))

    def pot_fill(x, y):
        dx = (x - 15.5) / 10.5
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_top = int(round(15.0 + 3.4 * arc))
        y_bot = int(round(22.6 + 3.4 * arc))

        # Soot-dark rolled front rim lip (1px inside top outline)
        if y == y_top + 1:
            if x < 11:
                return kuro[5] if x < 9 else kuro[4]
            elif x < 16:
                return kuro[3] if x < 14 else kuro[2]
            elif x < 22:
                return kuro[1]
            else:
                return kuro[0]

        # Soot shadow crease right beneath rolled rim
        if y == y_top + 2:
            return kuro[1] if x < 12 else kuro[0]

        # Heavy campfire soot along lower edge and right side
        if y >= y_bot - 1:
            return kuro[1] if (x < 12 and y == y_bot - 1) else kuro[0]

        # Squat cast-iron belly volume (top-left brushed iron sheen, soot-dark right)
        if x < 9:
            return kuro[3]
        elif x < 13:
            return kuro[4] if (y <= y_top + 4 and x in (9, 10)) else kuro[3]
        elif x < 18:
            return kuro[2]
        elif x < 23:
            return kuro[1]
        else:
            return kuro[0] if (x + y) % 2 == 0 else kuro[1]

    render_region(img, pot_pts, pot_fill, kuro[0])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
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
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely empty")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-clamshell-camp-basket", (32, 32), draw_clamshell_camp_basket()),
        ("fa-forked-packing-bench", (48, 32), draw_forked_packing_bench()),
        ("fa-trail-bread-iron", (32, 32), draw_trail_bread_iron()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()