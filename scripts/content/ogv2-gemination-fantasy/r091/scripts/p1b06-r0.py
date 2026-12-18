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


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def draw_iron_clog(img, is_left):
    """Draw one oversized iron clog projecting forward from beneath the oak worktop (y=17..29)."""
    st = PAL["steel"]
    ku = PAL["kuro"]

    # Row spans (x_min, x_max) for y = 17..29 giving a stout heel/collar and wide rounded Dutch-clog toe
    if is_left:
        spans = {
            17: (8, 18),
            18: (8, 18),
            19: (7, 18),
            20: (7, 19),
            21: (6, 19),
            22: (6, 19),
            23: (6, 19),
            24: (6, 19),
            25: (6, 18),
            26: (7, 18),
            27: (7, 17),
            28: (8, 16),
            29: (10, 14),
        }
        crest_x = 12.0
    else:
        spans = {
            17: (29, 39),
            18: (29, 39),
            19: (29, 40),
            20: (28, 40),
            21: (28, 41),
            22: (28, 41),
            23: (28, 41),
            24: (28, 41),
            25: (29, 41),
            26: (29, 40),
            27: (30, 40),
            28: (31, 39),
            29: (33, 37),
        }
        crest_x = 34.0

    for y in range(17, 30):
        x0, x1 = spans[y]
        for x in range(x0, x1 + 1):
            # Bottom outline
            if y == 29 or x == x0 or x == x1:
                put(img, x, y, st[0])
                continue
            # Check if next row doesn't cover x -> outline pixel
            nx0, nx1 = spans[y + 1]
            if x < nx0 or x > nx1:
                put(img, x, y, st[0])
                continue
            # Check if previous row doesn't cover x (for y > 17) -> outline pixel
            if y > 17:
                px0, px1 = spans[y - 1]
                if x < px0 or x > px1:
                    put(img, x, y, st[0])
                    continue

            # Normalized horizontal position inside clog (0.0 left .. 1.0 right)
            u = (x - (x0 + 1)) / max(1.0, float((x1 - 1) - (x0 + 1)))

            if y == 17:
                # Deep recessed clog opening / overhang shadow directly under bench
                put(img, x, y, ku[0] if 0.15 <= u <= 0.85 else st[1])
            elif y == 18:
                # Throat of clog opening with raised outer collar walls
                if 0.18 <= u <= 0.82:
                    put(img, x, y, ku[0] if u > 0.35 else ku[1])
                else:
                    put(img, x, y, st[3] if u < 0.5 else st[2])
            elif y == 19:
                # Curved forged iron clog collar rim with rivets
                if u < 0.35:
                    col = st[4]
                elif u < 0.7:
                    col = st[3]
                else:
                    col = st[2]
                put(img, x, y, col)
            elif y == 20:
                # Collar seam / instep transition into vamp
                if 0.2 <= u <= 0.8:
                    put(img, x, y, st[2] if u < 0.5 else st[1])
                else:
                    put(img, x, y, st[4] if u < 0.5 else st[2])
            elif 21 <= y <= 25:
                # Bulbous rounded toe dome & raised Dutch-clog central vamp ridge
                # Top-left lighting + subtle ridge break at crest_x
                dx_light = (x - (x0 + 3.2)) / 3.8
                dy_light = (y - 22.3) / 2.6
                dist = math.sqrt(dx_light * dx_light + dy_light * dy_light)

                if dist < 0.58:
                    col = st[6]
                elif dist < 1.15:
                    col = st[5]
                elif dist < 1.75:
                    col = st[4]
                elif dist < 2.35:
                    col = st[3]
                elif dist < 2.9:
                    col = st[2]
                else:
                    col = st[1]

                # Central clog ridge accent down vamp (y=21..24)
                if 21 <= y <= 24:
                    if abs(x - int(crest_x)) == 0 and col in (st[3], st[4]):
                        col = st[5]
                    elif x == int(crest_x) + 1 and col == st[4]:
                        col = st[3]

                # Lower toe curve shading at y == 25
                if y == 25:
                    if col in (st[6], st[5]):
                        col = st[4]
                    elif col == st[4] and u > 0.45:
                        col = st[3]
                put(img, x, y, col)
            elif y == 26:
                # Recessed welt groove separating upper vamp from heavy iron platform sole
                put(img, x, y, st[1] if u < 0.45 else ku[1])
            elif y == 27:
                # Heavy forged iron sole front thickness catching top-left light
                if u < 0.32:
                    col = st[4]
                elif u < 0.62:
                    col = st[3]
                elif u < 0.82:
                    col = st[2]
                else:
                    col = st[1]
                put(img, x, y, col)
            elif y == 28:
                # Lower sole bevel above bottom outline
                put(img, x, y, st[2] if u < 0.5 else st[1])

    # Small bright collar rivets on each clog
    if is_left:
        put(img, 9, 19, st[5])
        put(img, 16, 19, st[4])
    else:
        put(img, 31, 19, st[5])
        put(img, 38, 19, st[4])


def build_smiths_clog_bench():
    """48x32: Thick oak worktop resting on two oversized iron clogs projecting beyond front edge."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    cd = PAL["cedar"]
    st = PAL["steel"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadows under both iron clogs
    hline(img, 8, 17, 29, asp[0])
    hline(img, 9, 16, 30, asp[1])
    put(img, 7, 29, asp[1])
    put(img, 18, 29, asp[1])
    vline(img, 19, 25, 28, asp[1])

    hline(img, 31, 40, 29, asp[0])
    hline(img, 32, 39, 30, asp[1])
    put(img, 30, 29, asp[1])
    put(img, 41, 29, asp[1])
    vline(img, 42, 25, 28, asp[1])

    # 2. Recessed oak stretcher bar under bench overhang connecting the two clog mounts
    hline(img, 18, 29, 17, wd[1])
    hline(img, 18, 29, 18, wd[2])
    hline(img, 20, 25, 18, wd[3])
    hline(img, 18, 29, 19, wd[0])

    # 3. Two oversized iron clogs whose rounded toes project well beyond front edge (y=17..29)
    draw_iron_clog(img, is_left=True)
    draw_iron_clog(img, is_left=False)

    # 4. Thick oak worktop (x=2..45, y=2..16): top plane y=2..10, thick front face y=11..16
    # Outer wood[0] outline with 1px chamfered corners
    hline(img, 3, 44, 2, wd[0])
    hline(img, 3, 44, 16, wd[0])
    vline(img, 2, 3, 15, wd[0])
    vline(img, 45, 3, 15, wd[0])

    # Top plane (y=3..9): 3 heavy laminated oak planks with grain, bevels, knot, and mount bolts
    for y in range(3, 10):
        for x in range(3, 45):
            # Subtle top-left to right warm gradient
            if x < 18:
                base = wd[6]
            elif x < 35:
                base = wd[5] if (x + y) % 7 == 0 else wd[6]
            else:
                base = wd[5]
            put(img, x, y, base)

    # Top and left light-catching bevels
    hline(img, 3, 34, 3, cd[5])
    hline(img, 3, 14, 3, cd[6])
    hline(img, 35, 44, 3, wd[6])
    vline(img, 3, 3, 10, cd[5])
    vline(img, 44, 4, 9, wd[4])

    # Laminated plank seams at y=5 and y=7 + grain streaks
    for x in range(4, 44):
        put(img, x, 5, wd[4] if x % 5 != 0 else wd[3])
        put(img, x, 7, wd[4] if (x + 2) % 6 != 0 else wd[3])
        if x < 28 and x % 3 != 0:
            put(img, x, 6, cd[5])
            put(img, x, 8, cd[5])

    # Subtle oak grain details & knot on top plane
    for gx, gy, gc in [
        (7, 4, wd[5]), (8, 4, wd[5]), (9, 4, wd[4]),
        (21, 4, wd[4]), (22, 4, wd[4]), (23, 4, wd[5]),
        (25, 6, wd[3]), (26, 6, wd[2]), (27, 6, wd[3]), (26, 5, wd[3]),
        (15, 9, wd[4]), (16, 9, wd[4]), (17, 9, wd[5]),
        (33, 6, wd[4]), (34, 6, wd[4]), (38, 8, wd[4]), (39, 8, wd[3]),
        (30, 9, wd[4]), (31, 9, wd[4]), (40, 4, wd[4]), (41, 4, wd[4]),
    ]:
        put(img, gx, gy, gc)

    # Four recessed iron through-bolt studs anchoring worktop onto the two clogs below
    for bx in (11, 15, 32, 36):
        put(img, bx, 8, st[5])
        put(img, bx + 1, 8, st[2])

    # Crisp front arris ridge separating top surface from thick front slab face (y=10)
    hline(img, 3, 18, 10, cd[6])
    hline(img, 19, 33, 10, cd[5])
    hline(img, 34, 41, 10, wd[6])
    hline(img, 42, 44, 10, wd[5])

    # Thick front face of oak slab (y=11..15)
    for y in range(11, 16):
        for x in range(3, 45):
            if y == 15:
                col = wd[1] if x > 34 else wd[2]
            elif x < 16:
                col = wd[4] if y < 13 else wd[3]
            elif x < 33:
                col = wd[3] if y < 14 else wd[2]
            else:
                col = wd[2] if y < 14 else wd[1]
            put(img, x, y, col)

    # Left vertical highlight on front face & plank/end-grain joints + wood checks
    vline(img, 3, 11, 14, wd[5])
    for jx in (17, 31):
        vline(img, jx, 11, 15, wd[2])
        vline(img, jx + 1, 11, 13, wd[4] if jx < 25 else wd[3])

    # Horizontal front grain checks and stout oak pegs
    for gx, gy, gc in [
        (6, 12, wd[5]), (7, 12, wd[5]), (8, 13, wd[2]), (9, 13, wd[2]),
        (12, 13, wd[1]), (13, 12, wd[5]),
        (21, 12, wd[4]), (22, 12, wd[4]), (23, 14, wd[2]), (24, 14, wd[1]),
        (27, 13, wd[4]), (28, 13, wd[4]),
        (35, 13, wd[1]), (36, 12, wd[3]),
        (39, 12, wd[3]), (40, 14, wd[1]), (41, 14, wd[1]),
    ]:
        put(img, gx, gy, gc)

    return img


def cast_wheel_shadow(img, cx, cy, rx, ry, rim_h):
    """Darken underlying iron pixels where an upper staggered wheel casts a shadow."""
    st = PAL["steel"]
    ku = PAL["kuro"]
    shade_map = {
        st[6]: st[2],
        st[5]: st[2],
        st[4]: st[1],
        st[3]: st[1],
        st[2]: ku[1],
        st[1]: ku[0],
    }
    scx = cx + 1.6
    scy = cy + 1.5
    for y in range(img.height):
        for x in range(img.width):
            cur = img.getpixel((x, y))
            if cur[3] == 0 or cur == st[0]:
                continue
            dx = (x - scx) / (rx + 0.4)
            if abs(dx) > 1.0:
                continue
            y_Span = (ry + 0.3) * math.sqrt(max(0.0, 1.0 - dx * dx))
            if scy - y_Span <= y <= scy + y_Span + rim_h:
                if cur in shade_map:
                    put(img, x, y, shade_map[cur])


def draw_pulley_wheel(img, cx, cy, rx, ry, rim_h, has_square_hole=False):
    """Draw one solid flat-lying iron pulley wheel with deep circumferential rope groove."""
    st = PAL["steel"]
    ku = PAL["kuro"]

    x_start = int(math.floor(cx - rx - 1))
    x_end = int(math.ceil(cx + rx + 1))

    # Determine column spans for the top ellipse
    col_bounds = {}
    for x in range(x_start, x_end + 1):
        dx = (x - cx) / rx
        if abs(dx) <= 1.0:
            dy = ry * math.sqrt(max(0.0, 1.0 - dx * dx))
            yt = int(round(cy - dy))
            yb = int(round(cy + dy))
            if yb >= yt:
                col_bounds[x] = (yt, yb)

    min_x = min(col_bounds.keys())
    max_x = max(col_bounds.keys())

    # 1. Draw exposed grooved cylindrical rim first (below front edge yb..yb+rim_h)
    for x, (yt, yb) in col_bounds.items():
        u = (x - min_x) / max(1.0, float(max_x - min_x))
        is_extreme = (x == min_x or x == max_x)
        is_near_extreme = (x == min_x + 1 or x == max_x - 1)

        for r in range(1, rim_h + 1):
            y = yb + r
            # At extreme left/right columns, indent rows r=2,3 inward by 1px for C-notch pulley groove
            if is_extreme and r in (2, 3):
                continue

            if r == rim_h or is_extreme:
                put(img, x, y, st[0])
            elif is_near_extreme and r in (2, 3):
                # Inner outline of the 1px silhouette groove notch
                put(img, x, y, st[0])
            elif r == 1:
                # Upper flange outer rim face
                if u < 0.25:
                    col = st[4]
                elif u < 0.55:
                    col = st[3]
                elif u < 0.8:
                    col = st[2]
                else:
                    col = st[1]
                put(img, x, y, col)
            elif r == 2:
                # Deep upper shadow inside rope groove
                put(img, x, y, ku[1] if 0.12 < u < 0.32 else ku[0])
            elif r == 3:
                # Deep concave floor of rope groove
                if 0.12 < u < 0.38:
                    col = st[1]
                elif u < 0.68:
                    col = ku[1]
                else:
                    col = ku[0]
                put(img, x, y, col)
            elif r == 4:
                # Protruding lower flange rim catching top-left light
                if u < 0.18:
                    col = st[4]
                elif u < 0.42:
                    col = st[5]
                elif u < 0.68:
                    col = st[3]
                elif u < 0.85:
                    col = st[2]
                else:
                    col = st[1]
                put(img, x, y, col)

    # 2. Draw solid iron top plane (3/4 ellipse with raised rim collar, recessed web & central boss)
    for x, (yt, yb) in col_bounds.items():
        for y in range(yt, yb + 1):
            # Perimeter outline check on top ellipse
            is_outline = (
                x == min_x
                or x == max_x
                or y == yt
                or (y == yb and False)
                or (x - 1 not in col_bounds or y < col_bounds[x - 1][0])
                or (x + 1 not in col_bounds or y < col_bounds[x + 1][0])
            )
            if is_outline:
                put(img, x, y, st[0])
                continue

            # Front edge bevel separating top face from upper flange rim
            is_front_lip = (
                y == yb
                or (x - 1 in col_bounds and y > col_bounds[x - 1][1])
                or (x + 1 in col_bounds and y > col_bounds[x + 1][1])
            )
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r_ell = math.sqrt(nx * nx + ny * ny)
            light_dot = (-0.65 * nx - 0.75 * ny)

            if is_front_lip:
                if nx < -0.25:
                    col = st[5]
                elif nx < 0.25:
                    col = st[6] if nx < 0.0 else st[5]
                elif nx < 0.65:
                    col = st[4]
                else:
                    col = st[3]
                put(img, x, y, col)
                continue

            # Raised outer rim collar (0.76 <= r_ell < 1.0)
            if r_ell >= 0.76:
                if light_dot > 0.45:
                    col = st[6]
                elif light_dot > 0.05:
                    col = st[5]
                elif light_dot > -0.35:
                    col = st[4]
                else:
                    col = st[3]
            # Recessed step ring (0.67 <= r_ell < 0.76)
            elif r_ell >= 0.67:
                # Top-left inner wall is shaded, bottom-right step catches light
                if light_dot > 0.15:
                    col = st[2]
                elif light_dot < -0.2:
                    col = st[5]
                else:
                    col = st[3]
            # Central raised hub boss (r_ell <= 0.44)
            elif r_ell <= 0.44:
                if light_dot > 0.22:
                    col = st[5]
                elif light_dot > -0.2:
                    col = st[4]
                else:
                    col = st[3]
            # Solid machined iron web plate between hub and outer collar
            else:
                # Diagonal brushed metallic sheen across solid disc
                diag = nx * 0.7 - ny * 0.7
                if abs(diag) < 0.18:
                    col = st[4] if nx < 0.3 else st[3]
                elif light_dot > 0.1:
                    col = st[4]
                elif light_dot > -0.35:
                    col = st[3]
                else:
                    col = st[2]
            put(img, x, y, col)

    # 3. Square axle hole on top wheel (foreshortened perspective square with inner wall & bore)
    if has_square_hole:
        hx0, hx1 = int(round(cx)) - 3, int(round(cx)) + 2  # 6 px wide
        hy0, hy1 = int(round(cy)) - 2, int(round(cy)) + 1  # 4 px tall
        # Crisp dark rectangular outline of square cut
        hline(img, hx0, hx1, hy0, st[0])
        hline(img, hx0, hx1, hy1, st[0])
        vline(img, hx0, hy0, hy1, st[0])
        vline(img, hx1, hy0, hy1, st[0])
        # Visible back inner iron wall inside square bore (hy0 + 1)
        put(img, hx0 + 1, hy0 + 1, st[1])
        for x in range(hx0 + 2, hx1):
            put(img, x, hy0 + 1, st[2])
        # Deep dark open square shaft below (hy0 + 2)
        for x in range(hx0 + 1, hx1):
            put(img, x, hy0 + 2, ku[0])
        # Bright specular highlight along front-bottom lip of square cutout
        hline(img, hx0, hx0 + 3, hy1 + 1, st[6])
        hline(img, hx0 + 4, hx1, hy1 + 1, st[5])


def build_stacked_iron_pulleys():
    """32x32: Three solid iron pulley wheels flat in a staggered stack with square axle hole on top."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadows under lowest exposed wheel bases
    hline(img, 13, 27, 29, asp[0])
    hline(img, 15, 25, 30, asp[1])
    put(img, 12, 29, asp[1])
    put(img, 28, 29, asp[1])
    hline(img, 4, 10, 25, asp[1])
    hline(img, 5, 9, 24, asp[0])

    # 2. Bottom pulley wheel (staggered lower-right)
    draw_pulley_wheel(img, cx=19.5, cy=18.0, rx=9.5, ry=5.5, rim_h=5, has_square_hole=False)

    # 3. Cast shadow + Middle pulley wheel (staggered middle-left)
    cast_wheel_shadow(img, cx=11.5, cy=14.0, rx=9.5, ry=5.5, rim_h=5)
    draw_pulley_wheel(img, cx=11.5, cy=14.0, rx=9.5, ry=5.5, rim_h=5, has_square_hole=False)

    # 4. Cast shadow + Top pulley wheel with square axle hole
    cast_wheel_shadow(img, cx=15.5, cy=8.0, rx=9.5, ry=5.5, rim_h=5)
    draw_pulley_wheel(img, cx=15.5, cy=8.0, rx=9.5, ry=5.5, rim_h=5, has_square_hole=True)

    return img


def build_copper_pumpkin_pitcher():
    """32x32: Squat hammered copper pitcher with deep pumpkin ribs, wide black pinched mouth, squared brass handle."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cu = PAL["orange"]
    ak = PAL["aka"]
    br = PAL["yellow"]
    ku = PAL["kuro"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1. Soft opaque ground contact shadow under scalloped pumpkin base
    hline(img, 6, 20, 29, asp[0])
    hline(img, 8, 19, 30, asp[1])
    put(img, 5, 29, asp[1])
    put(img, 21, 29, asp[1])
    put(img, 22, 28, asp[1])

    # 2. Squat hammered copper pumpkin belly (y=11..28, x=2..24) with 5 distinct scalloped lobes
    belly_spans = {
        11: (6, 20),
        12: (5, 21),
        13: (4, 22),
        14: (3, 23),
        15: (3, 23),
        16: (2, 24),
        17: (2, 24),
        18: (2, 24),
        19: (2, 24),
        20: (2, 24),
        21: (2, 24),
        22: (3, 23),
        23: (3, 23),
        24: (4, 22),
        25: (5, 21),
        26: (6, 20),
        27: (6, 20),
    }

    # Normalized meridian positions for the 4 deep pumpkin rib furrows separating 5 lobes
    crease_norms = [-0.54, -0.17, 0.21, 0.57]

    # Compute exact integer furrow columns per row so creases curve smoothly in 3D
    creases_by_y = {}
    for y in range(11, 28):
        x0, x1 = belly_spans[y]
        cx_row = 0.5 * (x0 + x1)
        hw = 0.5 * (x1 - x0)
        creases_by_y[y] = [int(round(cx_row + cn * hw)) for cn in crease_norms]

    for y in range(11, 28):
        x0, x1 = belly_spans[y]
        cx_row = 0.5 * (x0 + x1)
        hw = max(1.0, 0.5 * (x1 - x0))
        vy = (y - 19.0) / 8.5  # -1 top shoulder .. +1 base
        row_creases = creases_by_y[y]

        for x in range(x0, x1 + 1):
            # Left/right copper silhouette outlines (orange[0] on lit left, aka[0] on shaded right)
            out_col = cu[0] if x < cx_row else ak[0]
            if x == x0 or x == x1:
                put(img, x, y, out_col)
                continue
            if y < 27:
                nx0, nx1 = belly_spans[y + 1]
                if x < nx0 or x > nx1:
                    put(img, x, y, out_col)
                    continue
            if y > 11:
                px0, px1 = belly_spans[y - 1]
                if x < px0 or x > px1:
                    put(img, x, y, out_col)
                    continue

            # Bottom row y=27: notch upward at the 4 rib creases for scalloped pumpkin base
            if y == 27 and x in row_creases:
                put(img, x, y, out_col)
                continue

            # Global spherical 3/4 top-left illumination
            ux = (x - cx_row) / hw
            # Neck shadow directly beneath rolled mouth rim
            if y == 11:
                put(img, x, y, cu[1] if ux < 0.0 else ak[1])
                continue

            # Check if pixel lies directly in one of the 4 deep pumpkin rib furrows
            if x in row_creases:
                if ux < -0.25:
                    col = cu[1] if y < 23 else cu[0]
                elif ux < 0.25:
                    col = cu[0] if y < 22 else ak[0]
                else:
                    col = ak[1] if y < 18 else ak[0]
                put(img, x, y, col)
                continue

            # Determine local position inside its individual pumpkin lobe [lobe_l .. lobe_r]
            bounds = [x0] + row_creases + [x1]
            lobe_idx = 0
            lobe_l, lobe_r = x0, x1
            for bi in range(len(bounds) - 1):
                if bounds[bi] <= x <= bounds[bi + 1]:
                    lobe_idx = bi
                    lobe_l = bounds[bi]
                    lobe_r = bounds[bi + 1]
                    break
            lu = (x - lobe_l) / max(1.0, float(lobe_r - lobe_l))  # 0 left of lobe .. 1 right of lobe

            # Combine global top-left sphere lighting + local convex pumpkin lobe curvature
            global_light = -0.58 * ux - 0.42 * vy
            lobe_light = 0.32 * math.sin(math.pi * (1.0 - lu * 0.85)) - 0.26 * (lu - 0.42)
            score = global_light + lobe_light

            if score > 0.56:
                col = cu[5]
            elif score > 0.26:
                col = cu[4]
            elif score > -0.04:
                col = cu[3]
            elif score > -0.32:
                col = cu[2]
            elif score > -0.58:
                col = cu[1]
            else:
                col = ak[1]

            put(img, x, y, col)

    # Scalloped bottom outline at y=28 beneath each of the 5 bulging pumpkin lobe crowns
    c27 = creases_by_y[27]
    lobe_ranges_27 = [
        (7, c27[0] - 1),
        (c27[0] + 1, c27[1] - 1),
        (c27[1] + 1, c27[2] - 1),
        (c27[2] + 1, c27[3] - 1),
        (c27[3] + 1, 19),
    ]
    for lx0, lx1 in lobe_ranges_27:
        for x in range(lx0, lx1 + 1):
            put(img, x, 28, cu[0] if x < 13 else ak[0])

    # Deliberate hammered copper planishing facets inside the pumpkin lobes (preserving rib creases)
    hammer_facets = [
        # Lobe 1 (far left)
        (4, 16, cu[4]), (4, 19, cu[4]), (5, 21, cu[3]),
        # Lobe 2 (bright lit left-front lobe)
        (8, 14, cu[5]), (9, 14, cu[5]), (9, 15, cu[3]),
        (8, 17, cu[5]), (9, 18, cu[5]), (9, 19, cu[3]),
        (8, 21, cu[4]), (9, 22, cu[4]), (9, 24, cu[3]),
        # Lobe 3 (plump center lobe)
        (12, 13, cu[5]), (13, 14, cu[5]), (13, 15, cu[3]),
        (12, 17, cu[5]), (13, 17, cu[4]), (14, 18, cu[2]),
        (12, 20, cu[4]), (13, 21, cu[4]), (13, 22, cu[2]),
        (13, 24, cu[3]), (12, 25, cu[3]),
        # Lobe 4 (mid-shaded right-front lobe)
        (17, 14, cu[4]), (17, 15, cu[2]),
        (17, 18, cu[3]), (18, 18, cu[3]), (18, 19, cu[1]),
        (17, 21, cu[3]), (17, 23, cu[2]),
        # Lobe 5 (shaded right lobe)
        (21, 16, cu[2]), (22, 19, cu[2]), (21, 21, cu[1]),
    ]
    for fx, fy, fc in hammer_facets:
        if fy in creases_by_y and fx not in creases_by_y[fy]:
            put(img, fx, fy, fc)

    # 3. Wide black mouth pinched on the left into a pouring lip (y=3..11, x=2..21)
    mouth_spans = {
        3: (9, 18),
        4: (7, 20),
        5: (5, 21),
        6: (3, 21),
        7: (2, 21),
        8: (3, 21),
        9: (5, 21),
        10: (7, 20),
        11: (9, 18),
    }
    # Outline and rolled copper rim around wide mouth & left pouring lip
    for y, (mx0, mx1) in mouth_spans.items():
        for x in range(mx0, mx1 + 1):
            out_c = cu[0] if x < 14 else ak[0]
            if y in (3, 11) or x in (mx0, mx1):
                # At y=11 front rim overhang, blend cleanly with dark neck shadow
                put(img, x, y, cu[1] if (y == 11 and x < 13) else out_c)
                continue
            if (y - 1 in mouth_spans and (x < mouth_spans[y - 1][0] or x > mouth_spans[y - 1][1])):
                put(img, x, y, out_c)
                continue
            if (y + 1 in mouth_spans and (x < mouth_spans[y + 1][0] or x > mouth_spans[y + 1][1])):
                put(img, x, y, out_c)
                continue

            # Rolled copper rim highlight vs wide black interior cavity
            if y == 4:
                put(img, x, y, cu[5] if x < 13 else (cu[4] if x < 17 else cu[3]))
            elif y == 10:
                put(img, x, y, cu[5] if x < 13 else (cu[4] if x < 17 else cu[3]))
            else:
                put(img, x, y, ku[0])

    # Shape the pinched pouring lip on the left (x=2..7, y=5..9) with narrow black channel into wide mouth
    put(img, 2, 7, cu[0])
    put(img, 3, 6, cu[5])
    put(img, 4, 6, cu[5])
    put(img, 5, 5, cu[4])
    put(img, 6, 5, cu[5])
    put(img, 7, 5, ink[0])
    # Black pinched spout channel leading seamlessly into wide black mouth cavity
    hline(img, 3, 19, 7, ku[0])
    hline(img, 7, 19, 6, ku[0])
    hline(img, 7, 19, 8, ku[0])
    hline(img, 9, 18, 5, ink[0])
    hline(img, 9, 17, 9, ku[0])
    # Bright pinched front lip edge of pouring spout & 3D spout underside
    put(img, 3, 8, cu[4])
    put(img, 4, 8, cu[5])
    put(img, 5, 8, cu[5])
    put(img, 6, 9, cu[5])
    put(img, 7, 9, cu[5])
    put(img, 8, 9, cu[4])
    put(img, 18, 9, cu[3])
    put(img, 19, 9, cu[2])
    # Underside of spout beak curving into upper-left copper neck
    put(img, 3, 9, cu[0])
    put(img, 4, 9, cu[2])
    put(img, 5, 9, cu[3])
    put(img, 4, 10, cu[0])
    put(img, 5, 10, cu[1])
    put(img, 6, 10, cu[2])

    # 4. Squared brass handle on the right (x=21..29, y=8..22) with crisp 90-degree corners
    # Top horizontal bar (y=8..10, x=21..29)
    hline(img, 21, 29, 8, br[0])
    hline(img, 21, 25, 9, br[5])
    hline(img, 26, 27, 9, br[4])
    put(img, 28, 9, br[3])
    put(img, 29, 9, br[0])
    put(img, 21, 10, br[3])
    hline(img, 22, 26, 10, br[0])
    put(img, 27, 10, br[4])
    put(img, 28, 10, br[2])
    put(img, 29, 10, br[0])

    # Straight vertical outer post (y=11..19, x=26..29) leaving transparent window inside handle
    for y in range(11, 20):
        put(img, 26, y, br[0])
        put(img, 27, y, br[4] if y < 15 else (br[3] if y < 18 else br[2]))
        put(img, 28, y, br[3] if y < 13 else (br[2] if y < 17 else br[1]))
        put(img, 29, y, br[0])

    # Bottom horizontal return bar (y=20..22, x=23..29)
    hline(img, 23, 26, 20, br[0])
    put(img, 27, 20, br[3])
    put(img, 28, 20, br[1])
    put(img, 29, 20, br[0])
    put(img, 23, 21, br[4])
    hline(img, 24, 26, 21, br[3])
    put(img, 27, 21, br[2])
    put(img, 28, 21, br[1])
    put(img, 29, 21, br[0])
    hline(img, 23, 29, 22, br[0])

    # Small squared brass attachment flange collars at neck and lower belly
    vline(img, 20, 8, 10, br[0])
    put(img, 21, 8, br[0])
    put(img, 21, 9, br[4])
    put(img, 22, 20, br[0])
    put(img, 22, 21, br[3])
    put(img, 22, 22, br[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to ensure PIL drawing primitives remain verified and available
    sprites = [
        ("fa-smiths-clog-bench", (48, 32), build_smiths_clog_bench()),
        ("fa-stacked-iron-pulleys", (32, 32), build_stacked_iron_pulleys()),
        ("fa-copper-pumpkin-pitcher", (32, 32), build_copper_pumpkin_pitcher()),
    ]

    for sprite_id, expected_size, img in sprites:
        _ = ImageDraw.Draw(img)
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()