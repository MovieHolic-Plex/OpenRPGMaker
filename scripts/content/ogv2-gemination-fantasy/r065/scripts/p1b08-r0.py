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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.put(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.put(x, y, col)

    def rect(self, x1, y1, x2, y2, col):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.hline(x1, x2, y, col)

    def fill_ellipse(self, cx, cy, rx, ry, col):
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.put(x, y, col)


def catmull_rom(p0, p1, p2, p3, t):
    t2 = t * t
    t3 = t2 * t
    return tuple(
        0.5
        * (
            (2.0 * p1[k])
            + (-p0[k] + p2[k]) * t
            + (2.0 * p0[k] - 5.0 * p1[k] + 4.0 * p2[k] - p3[k]) * t2
            + (-p0[k] + 3.0 * p1[k] - 3.0 * p2[k] + p3[k]) * t3
        )
        for k in range(len(p0))
    )


def sample_spline(pts, steps_per_seg=48):
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(len(pts) - 1):
        for s in range(steps_per_seg):
            t = s / float(steps_per_seg)
            out.append(catmull_rom(ext[i], ext[i + 1], ext[i + 2], ext[i + 3], t))
    out.append(pts[-1])
    return out


# ---------------------------------------------------------------------------
# Sprite 1: fa-seven-league-shoe (48x32)
# ---------------------------------------------------------------------------
def draw_brass_wheel_34(c, cx, cy):
    yel = PAL["yellow"]
    wd = PAL["wood"]

    # 3/4 cylindrical brass tire depth shifted 2px top-left from wheel face
    for y in range(cy - 5, cy + 6):
        for x in range(cx - 6, cx + 6):
            # Face ellipse centered at (cx, cy) with rx=4.6, ry=4.8
            df = ((x - cx) / 4.6) ** 2 + ((y - cy) / 4.8) ** 2
            # Back-left tread ellipse centered at (cx - 1.8, cy - 0.5)
            db = ((x - (cx - 1.8)) / 4.6) ** 2 + ((y - (cy - 0.5)) / 4.8) ** 2
            in_wheel = (df <= 1.0) or (db <= 1.0) or (
                cx - 1.8 <= x <= cx and abs(y - (cy - 0.25)) <= 4.7
            )
            if not in_wheel:
                continue

            # Check outer boundary
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                ndf = ((nx - cx) / 4.6) ** 2 + ((ny - cy) / 4.8) ** 2
                ndb = ((nx - (cx - 1.8)) / 4.6) ** 2 + ((ny - (cy - 0.5)) / 4.8) ** 2
                nin = (ndf <= 1.0) or (ndb <= 1.0) or (
                    cx - 1.8 <= nx <= cx and abs(ny - (cy - 0.25)) <= 4.7
                )
                if not nin:
                    is_edge = True
                    break

            if is_edge:
                c.put(x, y, yel[0])
            elif df > 1.0:
                # 3D tire tread side band (lit strongly on top-left)
                if y <= cy - 2:
                    c.put(x, y, yel[5])
                elif y <= cy + 1:
                    c.put(x, y, yel[4])
                elif y <= cy + 3:
                    c.put(x, y, yel[2])
                else:
                    c.put(x, y, yel[1])
            else:
                # Front wheel face: outer rim, spoke recess, spokes, central hub
                r_face = math.sqrt(df)
                if r_face >= 0.70:
                    # Brass rim bevel
                    if (x - cx) + (y - cy) < -1:
                        c.put(x, y, yel[5])
                    elif (x - cx) + (y - cy) <= 2:
                        c.put(x, y, yel[3])
                    else:
                        c.put(x, y, yel[2])
                else:
                    # Spokes (+ and x hints) inside dark wheel recess
                    dx = x - cx
                    dy = y - cy
                    if dx == 0 or dy == 0:
                        c.put(x, y, yel[3] if (dx + dy <= 0) else yel[2])
                    elif abs(dx) == abs(dy) and abs(dx) == 2:
                        c.put(x, y, yel[2])
                    else:
                        c.put(x, y, wd[0])

    # Central protruding 3D brass hubcap
    c.rect(cx - 1, cy - 1, cx + 1, cy + 1, yel[3])
    c.put(cx - 1, cy - 1, yel[5])
    c.put(cx, cy - 1, yel[4])
    c.put(cx - 1, cy, yel[4])
    c.put(cx + 1, cy + 1, yel[1])


def make_seven_league_shoe():
    c = Canvas(48, 32)
    blu = PAL["blue"]
    wd = PAL["wood"]
    dwd = PAL["darkwood"]
    yel = PAL["yellow"]
    pav = PAL["pavement"]
    asp = PAL["asphalt"]
    stl = PAL["steel"]

    # 1. Ground contact shadow (opaque stepped dark shades)
    c.fill_ellipse(16, 29, 7.5, 1.8, pav[1])
    c.fill_ellipse(31, 29, 7.5, 1.8, pav[1])
    c.rect(16, 28, 31, 30, pav[1])
    c.fill_ellipse(16, 29, 6.0, 1.2, pav[0])
    c.fill_ellipse(31, 29, 6.0, 1.2, pav[0])
    c.rect(17, 29, 30, 29, asp[0])

    # 2. Undercarriage axle beam & leather sole / prow keel
    c.rect(13, 23, 34, 25, stl[1])
    c.hline(14, 33, 24, stl[2])

    # Per-column vamp & upturned toe prow profile: x -> (y_top, y_ridge, y_bot)
    foot_prof = {
        9:  (14, 17, 22),
        10: (13, 16, 22),
        11: (12, 16, 22),
        12: (12, 16, 22),
        13: (12, 16, 22),
        14: (12, 16, 22),
        15: (12, 16, 22),
        16: (12, 16, 22),
        17: (12, 16, 22),
        18: (12, 16, 22),
        19: (13, 16, 22),
        20: (13, 17, 22),
        21: (13, 17, 22),
        22: (14, 17, 22),
        23: (14, 18, 22),
        24: (14, 18, 22),
        25: (15, 18, 22),
        26: (15, 18, 22),
        27: (15, 18, 22),
        28: (15, 18, 22),
        29: (15, 18, 22),
        30: (15, 18, 22),
        31: (15, 18, 22),
        32: (15, 18, 22),
        33: (14, 18, 22),
        34: (14, 17, 22),
        35: (13, 17, 21),
        36: (13, 16, 21),
        37: (12, 16, 20),
        38: (11, 15, 20),
        39: (10, 14, 19),
        40: (9,  13, 18),
        41: (8,  12, 17),
        42: (8,  11, 15),
        43: (7,  10, 14),
        44: (7,  9,  12),
        45: (7,  8,  10),
    }

    # Draw thick brown leather sole welt & upturned prow keel beneath the upper
    for x, (yt, yr, yb) in foot_prof.items():
        sole_top = yb
        sole_bot = yb + 2 if x <= 41 else yb + 1
        c.put(x, sole_top, wd[4] if x < 28 else wd[3])
        if sole_bot > sole_top:
            c.vline(x, sole_top + 1, sole_bot - 1, wd[2])
        c.put(x, sole_bot, wd[0])
        # Welt stitch dots
        if x % 3 == 0 and 10 <= x <= 39:
            c.put(x, sole_top, yel[4])
    # Left & right leather sole end outlines + sculpted heel block
    c.vline(8, 21, 24, wd[0])
    c.rect(9, 23, 12, 24, wd[2])
    c.hline(9, 12, 25, wd[0])
    c.put(45, 11, wd[0])

    # Small brass riding spur at back of heel
    c.hline(6, 8, 20, yel[0])
    c.hline(5, 8, 21, yel[4])
    c.put(5, 21, yel[5])
    c.hline(6, 8, 22, yel[0])

    # 3. Leaning boot ankle shaft + foot vamp + upturned toe prow
    boot_mask = set()
    # Lower leaning shaft (y=8..22) leaning back toward top-left
    for y in range(8, 23):
        t = (y - 8) / 14.0
        xl = int(round(6.5 + 3.2 * t))
        if y >= 18:
            xl -= 1  # sculpted heel counter curve
        xr = int(round(20.0 + 1.5 * t))
        for x in range(xl, xr + 1):
            boot_mask.add((x, y))

    # Foot vamp and upturned ship-like prow
    for x, (yt, yr, yb) in foot_prof.items():
        for y in range(yt, yb + 1):
            boot_mask.add((x, y))

    # Shade boot shaft, broad 3/4 top deck of vamp/prow, and front vertical wall
    for (x, y) in boot_mask:
        is_outline = any(
            (nx, ny) not in boot_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outline:
            # Keep bottom seam against leather sole dark blue
            c.put(x, y, blu[0])
            continue

        if x >= 19 and x in foot_prof:
            yt, yr, yb = foot_prof[x]
            if y <= yr:
                # 3/4 Top Plane (instep & upturned prow deck)
                if y <= yt + 2:
                    c.put(x, y, blu[5])
                else:
                    c.put(x, y, blu[4])
            else:
                # Front/Right Side Wall of foot & prow
                frac = (y - yr) / max(1.0, float(yb - yr))
                if frac < 0.45:
                    c.put(x, y, blu[3])
                elif frac < 0.80:
                    c.put(x, y, blu[2])
                else:
                    c.put(x, y, blu[1])
        else:
            # Cylindrical leaning shaft + heel transition
            # Center of shaft shifts right as y increases
            cx_s = 13.5 + (y - 8) * 0.22
            dx = x - cx_s
            if dx <= -3.5:
                c.put(x, y, blu[5])
            elif dx <= -0.5:
                c.put(x, y, blu[4])
            elif dx <= 3.0:
                c.put(x, y, blu[3])
            elif dx <= 5.5:
                c.put(x, y, blu[2])
            else:
                c.put(x, y, blu[1])

    # Prow center crest highlight & stitched leather seam along heel/prow
    for x in range(34, 44):
        yt, yr, yb = foot_prof[x]
        if (x, yt + 1) in boot_mask:
            c.put(x, yt + 1, blu[5])
        if (x, yr) in boot_mask:
            c.put(x, yr, blu[3])
    # Heel counter stitch arc
    for y in range(17, 22):
        c.put(14, y, blu[2])
        c.put(13, y, blu[4])

    # 4. Tall folded cavalier cuff leaning back-left with wide 3/4 open top plane
    # Tilted perpendicular to the backward-leaning shaft: left rim lower, right rim higher
    def cuff_top_center_y(x):
        return 5.4 - (x - 12.5) * 0.12

    cuff_mask = set()
    for y in range(1, 16):
        for x in range(3, 24):
            # Top 3/4 ellipse boundary
            cy_t = cuff_top_center_y(x)
            dx_t = (x - 12.5) / 9.2
            dy_t = (y - cy_t) / 3.5
            in_top_oval = (dx_t * dx_t + dy_t * dy_t) <= 1.0

            # Leaning cuff side walls down to bottom curved hem
            t_down = max(0.0, (y - cy_t))
            xl_c = 3.4 + t_down * 0.30
            xr_c = 21.6 + t_down * 0.14
            # Bottom 3/4 curved hem of folded cuff flap
            hem_y = cy_t + 6.4 + 2.2 * math.sqrt(max(0.0, 1.0 - ((x - 13.8) / 9.2) ** 2))
            in_flap = (y >= cy_t) and (xl_c <= x <= xr_c) and (y <= hem_y)

            if in_top_oval or in_flap:
                cuff_mask.add((x, y))

    # Cast shadow directly under the folded cuff hem onto the shaft
    for (x, y) in list(cuff_mask):
        if (x, y + 1) not in cuff_mask and (x, y + 1) in boot_mask:
            c.put(x, y + 1, blu[0])
            if (x, y + 2) in boot_mask and c.get(x, y + 2) != blu[0]:
                c.put(x, y + 2, blu[1])

    # Draw folded cuff exterior, wide top rim, and deep open interior
    for (x, y) in cuff_mask:
        cy_t = cuff_top_center_y(x)
        dx_in = (x - 12.5) / 6.8
        dy_in = (y - (cy_t - 0.1)) / 2.1
        d_in = dx_in * dx_in + dy_in * dy_in

        dx_rim = (x - 12.5) / 9.1
        dy_rim = (y - cy_t) / 3.45
        d_rim = dx_rim * dx_rim + dy_rim * dy_rim

        is_outer_edge = any(
            (nx, ny) not in cuff_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )

        if d_in <= 0.78:
            # Hollow open boot interior: shadow under top-left lip, warm leather lining on far right
            if x <= 9 or y <= cy_t - 0.6:
                c.put(x, y, dwd[0])
            elif x <= 13:
                c.put(x, y, dwd[1])
            elif x <= 16:
                c.put(x, y, wd[2])
            else:
                c.put(x, y, wd[3])
        elif d_in <= 1.05:
            # Inner lip outline separating rim from hollow interior
            c.put(x, y, blu[0])
        elif is_outer_edge:
            c.put(x, y, blu[0])
        elif d_rim <= 1.02:
            # Broad 3/4 top plane of leather cuff rim
            if x <= 14:
                c.put(x, y, blu[5])
            else:
                c.put(x, y, blu[4])
        else:
            # Exterior folded cuff flap cylinder shading
            cx_f = 12.8 + (y - 6) * 0.22
            dx = x - cx_f
            if dx <= -4.5:
                c.put(x, y, blu[5])
            elif dx <= -1.0:
                c.put(x, y, blu[4])
            elif dx <= 3.0:
                c.put(x, y, blu[3])
            elif dx <= 6.0:
                c.put(x, y, blu[2])
            else:
                c.put(x, y, blu[1])

    # Side notch & brass rivet on the cavalier cuff
    c.put(18, 12, blu[1])
    c.put(18, 13, blu[0])
    c.put(16, 11, yel[5])
    c.put(16, 12, yel[2])

    # 5. Instep leather strap & brass buckle
    for step in range(8):
        sx = 17 + step
        sy = 19 - (step // 2)
        c.put(sx, sy - 1, wd[0])
        c.put(sx, sy, wd[3] if step < 4 else wd[4])
        c.put(sx, sy + 1, wd[0])
    # Gleaming 4x4 brass buckle on instep
    bx, by = 19, 15
    c.rect(bx, by, bx + 3, by + 3, yel[0])
    c.put(bx + 1, by, yel[5])
    c.put(bx + 2, by, yel[4])
    c.put(bx, by + 1, yel[5])
    c.put(bx + 3, by + 1, yel[3])
    c.put(bx, by + 2, yel[4])
    c.put(bx + 3, by + 2, yel[2])
    c.put(bx + 1, by + 3, yel[3])
    c.put(bx + 2, by + 3, yel[2])
    c.put(bx + 1, by + 1, wd[2])
    c.put(bx + 2, by + 2, yel[4])

    # 6. Brass axle brackets & two 3/4 brass wheels
    for ax in (16, 31):
        c.rect(ax - 2, 22, ax + 1, 24, yel[1])
        c.hline(ax - 1, ax, 22, yel[3])
    draw_brass_wheel_34(c, 16, 25)
    draw_brass_wheel_34(c, 31, 25)

    return c.img


# ---------------------------------------------------------------------------
# Sprite 2: fa-wizard-knot-candle (32x32)
# ---------------------------------------------------------------------------
def make_wizard_knot_candle():
    c = Canvas(32, 32)
    crm = PAL["cream"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    red = PAL["red"]
    wht = PAL["white"]
    dwd = PAL["darkwood"]
    pav = PAL["pavement"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the pooled wax foot
    c.fill_ellipse(15.5, 27.2, 12.2, 3.2, pav[1])
    c.fill_ellipse(9.0, 28.2, 4.2, 1.8, pav[1])
    c.fill_ellipse(15.8, 28.6, 4.8, 1.8, pav[1])
    c.fill_ellipse(22.5, 28.0, 4.2, 1.8, pav[1])
    c.fill_ellipse(15.5, 27.3, 10.6, 2.3, pav[0])
    c.fill_ellipse(15.5, 27.5, 8.2, 1.6, asp[0])

    # 2. Pooled wax foot in 3/4 view (wide top plane + thick lobed front rim)
    puddle_lobes = [
        (15.5, 25.0, 11.2, 3.5),
        (8.2,  26.4, 3.8,  2.1),
        (15.6, 26.9, 4.6,  2.2),
        (22.4, 26.3, 3.8,  2.1),
        (6.2,  24.6, 2.5,  1.8),
        (24.8, 24.6, 2.5,  1.8),
    ]
    puddle_mask = set()
    for y in range(20, 30):
        for x in range(3, 29):
            for cx, cy, rx, ry in puddle_lobes:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    puddle_mask.add((x, y))
                    break

    for (x, y) in puddle_mask:
        is_edge = any(
            (nx, ny) not in puddle_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            c.put(x, y, crm[0])
            continue
        # Check distance to bottom rim for 2px front thickness
        dist_bot = 0
        while (x, y + dist_bot + 1) in puddle_mask:
            dist_bot += 1
        if dist_bot == 0:
            c.put(x, y, crm[2] if x < 18 else crm[1])
        elif dist_bot == 1:
            c.put(x, y, crm[3] if x < 19 else crm[2])
        else:
            # Broad 3/4 top surface of wax puddle
            if x + (y - 21) * 1.5 <= 15:
                c.put(x, y, crm[6])
            elif x <= 21:
                c.put(x, y, crm[5])
            else:
                c.put(x, y, crm[4])

    # Subtle contact depression ring on puddle top before knot rises
    c.fill_ellipse(15.5, 23.8, 6.2, 1.6, crm[3])

    # 3. Single open overhand knot in thick ivory candle with upright emerging tip
    # 3D centerline points (x, y, z):
    # Base -> Front-Bottom -> Right Wall -> Back-Top -> Left Wall -> Tuck behind Front -> Upright Tip
    ctrl_pts = [
        (11.8, 24.2, -0.20),
        (16.0, 21.8,  1.00),
        (21.8, 20.8,  0.90),
        (25.2, 16.6,  0.40),
        (22.2, 12.4, -0.80),
        (15.2, 12.1, -1.00),
        (8.6,  12.8, -0.75),
        (6.2,  16.6, -0.45),
        (9.2,  20.6, -0.65),
        (15.0, 20.3, -0.15),
        (17.0, 16.8,  0.35),
        (17.0, 12.2,  0.70),
        (17.0, 8.2,   0.70),
    ]
    samples = sample_spline(ctrl_pts, steps_per_seg=56)
    n_samp = len(samples)
    r_tube = 2.35
    r_tube_sq = r_tube * r_tube
    r_shad_sq = (r_tube + 1.35) ** 2

    # Determine winning 3D branch per pixel so crossings have clean 1px outlines & open hole stays clear
    win_branch = {}
    cast_shadow = set()

    for y in range(6, 27):
        for x in range(3, 29):
            hits = []
            near_branches = []
            i = 0
            while i < n_samp:
                sx, sy, sz = samples[i]
                d2 = (x - sx) * (x - sx) + (y - sy) * (y - sy)
                if d2 <= r_shad_sq:
                    # Collect contiguous index cluster along spline
                    best_d2 = d2
                    best_idx = i
                    j = i + 1
                    gap = 0
                    while j < n_samp and gap <= 12:
                        sx2, sy2, _ = samples[j]
                        dj2 = (x - sx2) * (x - sx2) + (y - sy2) * (y - sy2)
                        if dj2 <= r_shad_sq:
                            gap = 0
                            if dj2 < best_d2:
                                best_d2 = dj2
                                best_idx = j
                        else:
                            gap += 1
                        j += 1
                    bx, by, bz = samples[best_idx]
                    s_norm = best_idx / float(n_samp - 1)
                    near_branches.append((bz, best_d2, bx, by, s_norm, best_idx))
                    if best_d2 <= r_tube_sq:
                        hits.append((bz, best_d2, bx, by, s_norm, best_idx))
                    i = j
                else:
                    i += 1

            if hits:
                hits.sort(key=lambda item: item[0], reverse=True)
                top_hit = hits[0]
                win_branch[(x, y)] = top_hit
                # Check if a distinct higher-z strand passes immediately adjacent
                for oz, od2, _, _, _, oidx in near_branches:
                    if abs(oidx - top_hit[5]) > 35 and oz > top_hit[0] + 0.25:
                        cast_shadow.add((x, y))
                        break

    # Cast subtle shadow from lower knot onto the pooled wax foot
    for (x, y) in puddle_mask:
        if (x, y) not in win_branch and (x, y - 1) in win_branch and y >= 23:
            if c.get(x, y) not in (crm[0], crm[1]):
                c.put(x, y, crm[2])

    # Render knot & upright stem with exact 1px material outlines and cylindrical top-left lighting
    for (x, y), (bz, bd2, bx, by, s_norm, bidx) in win_branch.items():
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            nb = win_branch.get((nx, ny))
            if nb is None:
                is_outline = True
                break
            # Draw crossing outline on the UPPER strand only when crossing a deeper strand
            if abs(nb[5] - bidx) > 35 and nb[0] < bz - 0.25:
                is_outline = True
                break

        # Blend base end seamlessly into the pooled wax foot
        if s_norm < 0.045 and y >= 23 and is_outline and (x, y + 1) in puddle_mask:
            is_outline = False

        if is_outline:
            c.put(x, y, crm[0])
            continue

        # Cylindrical surface normal relative to top-left light (-0.68, -0.73)
        nx_v = (x - bx) / r_tube
        ny_v = (y - by) / r_tube
        nz_v = math.sqrt(max(0.0, 1.0 - nx_v * nx_v - ny_v * ny_v))
        lit = nx_v * (-0.68) + ny_v * (-0.73) + nz_v * 0.38

        if lit > 0.62:
            idx = 6
        elif lit > 0.30:
            idx = 5
        elif lit > -0.02:
            idx = 4
        elif lit > -0.32:
            idx = 3
        else:
            idx = 2

        if (x, y) in cast_shadow:
            idx = max(1, idx - 2)

        c.put(x, y, crm[idx])

    # 4. 3/4 Top plane wax cup of the upright emerging tip (centered at x=17, y=7..9)
    # Outer cup rim (x=14..20, y=7..9)
    for x in range(15, 20):
        c.put(x, 7, crm[0])
        c.put(x, 10, crm[4] if x <= 17 else crm[3])
    c.put(14, 8, crm[0])
    c.put(20, 8, crm[0])
    c.put(14, 9, crm[0])
    c.put(20, 9, crm[0])

    # Lit ivory rim & glowing melted wax pool inside the 3/4 top cup
    c.put(15, 8, crm[6])
    c.put(16, 8, yel[5])
    c.put(17, 8, org[4])
    c.put(18, 8, yel[4])
    c.put(19, 8, crm[4])

    c.put(15, 9, crm[6])
    c.put(16, 9, crm[6])
    c.put(17, 9, crm[5])
    c.put(18, 9, crm[5])
    c.put(19, 9, crm[3])

    # Tiny melted wax drips on the upright shaft and front knot arch
    c.put(15, 10, crm[6])
    c.put(15, 11, crm[6])
    c.put(15, 12, crm[5])
    c.put(18, 22, crm[5])
    c.put(18, 23, crm[6])

    # 5. Charred wick & upright teardrop flame
    c.put(17, 7, dwd[0])
    c.put(17, 8, dwd[1])

    # Flame pixels (y=1..6, x=15..19), self-outlined with dark warm orange/red shades
    flame_pixels = {
        (17, 1): red[3],
        (16, 2): org[2], (17, 2): org[4], (18, 2): red[2],
        (16, 3): org[3], (17, 3): yel[4], (18, 3): org[3],
        (15, 4): org[2], (16, 4): yel[4], (17, 4): yel[5], (18, 4): yel[4], (19, 4): red[2],
        (15, 5): org[3], (16, 5): yel[5], (17, 5): wht[6], (18, 5): yel[4], (19, 5): org[2],
        (15, 6): red[2], (16, 6): org[4], (17, 6): wht[6], (18, 6): org[3], (19, 6): red[2],
    }
    for (fx, fy), fcol in flame_pixels.items():
        c.put(fx, fy, fcol)

    return c.img


# ---------------------------------------------------------------------------
# Sprite 3: fa-rainbow-book-slide (48x32)
# ---------------------------------------------------------------------------
def make_rainbow_book_slide():
    c = Canvas(48, 32)
    stn = PAL["stone"]
    nvy = PAL["navy"]
    crm = PAL["cream"]
    yel = PAL["yellow"]
    pav = PAL["pavement"]
    asp = PAL["asphalt"]

    rainbow_ramps = [
        PAL["red"],
        PAL["red"],
        PAL["orange"],
        PAL["orange"],
        PAL["yellow"],
        PAL["yellow"],
        PAL["green"],
        PAL["green"],
        PAL["blue"],
        PAL["blue"],
        PAL["pink"],
    ]

    # 1. Ground contact shadows under low block and floor end of rainbow page
    c.rect(3, 27, 33, 28, pav[1])
    c.hline(4, 32, 29, pav[1])
    c.rect(4, 28, 32, 28, asp[0])

    c.rect(36, 28, 46, 30, pav[1])
    c.hline(37, 45, 29, pav[0])
    c.hline(38, 44, 29, asp[0])

    # 2. Low stone block (3/4 top ledge y=14..22 + carved front face y=23..27)
    c.rect(3, 14, 33, 27, stn[0])
    # Top plane of low block
    for y in range(15, 22):
        for x in range(4, 33):
            c.put(x, y, stn[5] if x < 18 else stn[4])
    # Bright front-top bevel edge of block
    c.hline(4, 22, 22, stn[6])
    c.hline(23, 32, 22, stn[5])

    # Front vertical face of low block (y=23..26) with masonry joints & bevels
    for y in range(23, 27):
        for x in range(4, 33):
            base = stn[3] if x < 21 else stn[2]
            if y == 26:
                base = stn[2] if x < 21 else stn[1]
            c.put(x, y, base)
    # Recessed stone joints on front face
    for jx in (13, 23):
        c.vline(jx, 23, 26, stn[1])
        c.vline(jx + 1, 23, 25, stn[4])
    c.hline(5, 11, 24, stn[4])
    c.hline(15, 21, 24, stn[4])

    # Cast shadow of spellbook resting on the stone block top plane
    c.hline(5, 31, 21, stn[2])
    c.vline(4, 15, 20, stn[3])

    # 3. Open Indigo Spellbook (x=5..31, y=4..20)
    # Indigo hardcover base board
    c.rect(5, 4, 31, 20, nvy[0])
    for y in range(5, 20):
        c.put(5, y, nvy[4] if y < 14 else nvy[3])
        c.put(6, y, nvy[3])
        c.put(30, y, nvy[2])
    c.hline(6, 17, 4, nvy[0])
    c.hline(19, 30, 4, nvy[0])
    c.hline(6, 17, 5, nvy[4])
    c.hline(19, 30, 5, nvy[3])
    # Front indigo cover lip (y=19..20) with spine dip at x=18
    c.hline(6, 17, 19, nvy[3])
    c.hline(19, 30, 19, nvy[2])
    c.hline(6, 30, 20, nvy[0])
    c.put(18, 20, nvy[2])
    c.put(18, 21, nvy[0])

    # Brass corner clasps on the indigo spellbook cover
    for (cx0, cy0, bright) in ((5, 4, True), (5, 18, True), (29, 4, False), (29, 18, False)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 2, yel[0])
        c.put(cx0 + 1, cy0 + 1, yel[5] if bright else yel[3])
        c.put(cx0 + (0 if cx0 == 5 else 2), cy0 + 1, yel[4] if bright else yel[2])

    # Left & Right open cream page blocks with 1px arched 3/4 page curvature
    for x in range(7, 18):
        arch = -1 if 10 <= x <= 15 else 0
        yt = 5 + arch
        yb = 16 + arch
        c.put(x, yt - 1, crm[0])
        for y in range(yt, yb + 1):
            if x == 17:
                col = crm[3]
            elif 9 <= x <= 14 and y <= 12:
                col = crm[6]
            elif x <= 15:
                col = crm[5]
            else:
                col = crm[4]
            c.put(x, y, col)
        # 3px thick front edge of left page block
        c.put(x, yb + 1, crm[4])
        c.put(x, yb + 2, crm[2])
        c.put(x, yb + 3, crm[0])

    # Central spine gutter (x=18)
    c.vline(18, 5, 16, crm[2])
    c.put(18, 5, crm[1])
    c.put(18, 17, crm[1])
    c.put(18, 18, crm[0])
    c.put(18, 19, yel[3])  # brass spine boss

    # Arcane sigil & spell text lines on left open page
    c.put(11, 7, nvy[3])
    c.put(10, 8, nvy[3])
    c.put(11, 8, yel[4])
    c.put(12, 8, nvy[3])
    c.put(11, 9, nvy[3])
    c.hline(9, 15, 11, crm[2])
    c.put(12, 11, crm[5])
    c.hline(9, 14, 13, crm[2])
    c.put(11, 13, crm[5])

    # Right underlying cream page block (visible behind & beneath the curling rainbow page)
    for x in range(19, 30):
        arch = -1 if 21 <= x <= 26 else 0
        yt = 5 + arch
        yb = 16 + arch
        c.put(x, yt - 1, crm[0])
        for y in range(yt, yb + 1):
            c.put(x, y, crm[4] if x < 27 else crm[3])
        # Front page block thickness
        c.put(x, yb + 1, crm[3])
        c.put(x, yb + 2, crm[1])
        c.put(x, yb + 3, crm[0])
    # Right fore-edge page thickness at x=29..30
    c.vline(29, 6, 17, crm[2])
    c.vline(30, 6, 18, crm[0])

    # 4. Cast shadows underneath the overarching rainbow page onto right page, fore-edge & block
    for x in range(20, 31):
        for y in range(13, 19):
            cur = c.get(x, y)
            if cur in (crm[5], crm[4], crm[3]):
                c.put(x, y, crm[1])
            elif cur == crm[2]:
                c.put(x, y, crm[0])
    # Overhang shadow on right side of the stone block
    for y in range(15, 26):
        for x in range(31, 34):
            cur = c.get(x, y)
            if cur in (stn[5], stn[4], stn[3], stn[2]):
                c.put(x, y, stn[1])

    # 5. Thick rainbow page curling up from spine (x=19), over fore-edge (x=30), down to floor (x=45)
    # Every step |dy/dx| <= 1 so all 6 rainbow bands remain 100% continuous and 4-connected
    y_back_map = {
        19: 6,
        20: 5,
        21: 5,
        22: 4,
        23: 4,
        24: 3,
        25: 3,
        26: 4,
        27: 4,
        28: 5,
        29: 6,
        30: 7,
        31: 8,
        32: 9,
        33: 10,
        34: 11,
        35: 12,
        36: 13,
        37: 14,
        38: 15,
        39: 16,
        40: 16,
        41: 16,
        42: 16,
        43: 15,
        44: 14,
    }

    # Shade index per column across crest (top-left lit), steep drop (shaded), and floor curl (lit)
    def slide_shade(x, band_idx):
        if x == 19:
            s = 2
        elif x == 20:
            s = 3
        elif 21 <= x <= 22:
            s = 4
        elif 23 <= x <= 26:
            # Diagonal specular crest highlight across the top of the curl
            s = 5 if (x + (band_idx // 3)) in (24, 25, 26) else 4
        elif 27 <= x <= 28:
            s = 4
        elif 29 <= x <= 30:
            s = 3
        elif 31 <= x <= 35:
            s = 2
        elif 36 <= x <= 38:
            s = 3
        elif 39 <= x <= 42:
            s = 5 if (x == 41 and band_idx < 8) else 4
        else:
            s = 5
        return s

    n_rows = len(rainbow_ramps)  # 11 px tall rainbow surface matching book page height
    for x in range(19, 45):
        yb0 = y_back_map[x]
        # Top/back silhouette outline in darkest shade of the top stripe ramp
        c.put(x, yb0 - 1, PAL["red"][0])

        # 6 vibrant shaded rainbow bands running lengthwise down the curling page
        for dy, ramp in enumerate(rainbow_ramps):
            sh = slide_shade(x, dy)
            c.put(x, yb0 + dy, ramp[sh])

        # Thick parchment front slab edge (2 px thick + 1 px dark outline)
        y_edge = yb0 + n_rows
        if x == 19:
            # Tucked into spine gutter
            c.put(x, y_edge, crm[2])
            c.put(x, y_edge + 1, crm[0])
        else:
            sh = slide_shade(x, 5)
            top_e = crm[5] if sh >= 4 else (crm[4] if sh == 3 else crm[3])
            bot_e = crm[3] if sh >= 4 else (crm[2] if sh == 3 else crm[1])
            c.put(x, y_edge, top_e)
            c.put(x, y_edge + 1, bot_e)
            c.put(x, y_edge + 2, crm[0])

    # Leading cut fore-edge of the thick rainbow page resting curled on the floor (x=45..46)
    yb_end = y_back_map[44]
    c.put(45, yb_end - 1, crm[0])
    for dy in range(n_rows):
        c.put(45, yb_end + dy, crm[5] if dy < 7 else crm[4])
    c.put(45, yb_end + n_rows, crm[4])
    c.put(45, yb_end + n_rows + 1, crm[2])
    c.put(45, yb_end + n_rows + 2, crm[0])
    c.vline(46, yb_end, yb_end + n_rows + 1, crm[0])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-seven-league-shoe", (48, 32), make_seven_league_shoe()),
        ("fa-wizard-knot-candle", (32, 32), make_wizard_knot_candle()),
        ("fa-rainbow-book-slide", (48, 32), make_rainbow_book_slide()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()