import math
import os
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_allowed_rgbs():
    allowed = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            allowed.add((rgba[0], rgba[1], rgba[2]))
    return allowed


def put_px(img, x, y, hex_color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def fill_span(img, y, x0, x1, hex_color):
    if 0 <= y < img.height:
        rgba = hex_to_rgba(hex_color)
        lo = max(0, x0)
        hi = min(img.width - 1, x1)
        for x in range(lo, hi + 1):
            img.putpixel((x, y), rgba)


def quad_bezier(p0, p1, p2, t):
    mt = 1.0 - t
    x = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
    y = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
    return (x, y)


def draw_crescent_blade(img, spine_pts, edge_pts, is_rear=False, facing_left_light=True):
    steel = PALETTE["steel"]
    core_meta = {}
    steps_t = 220
    steps_u = 22
    for it in range(steps_t + 1):
        t = it / float(steps_t)
        sp = quad_bezier(spine_pts[0], spine_pts[1], spine_pts[2], t)
        ed = quad_bezier(edge_pts[0], edge_pts[1], edge_pts[2], t)
        for iu in range(steps_u + 1):
            u = iu / float(steps_u)
            px = int(round((1.0 - u) * ed[0] + u * sp[0]))
            py = int(round((1.0 - u) * ed[1] + u * sp[1]))
            if 0 <= px < img.width and 0 <= py < img.height:
                prev = core_meta.get((px, py))
                if prev is None or u > prev[1]:
                    core_meta[(px, py)] = (t, u)

    tip_x = int(round(spine_pts[2][0]))
    tip_y = int(round(spine_pts[2][1]))
    core_meta[(tip_x, tip_y)] = (1.0, 0.9)

    outline_set = set()
    for (cx, cy) in core_meta:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (cx + dx, cy + dy)
            if nb not in core_meta:
                outline_set.add(nb)

    for (ox, oy) in outline_set:
        put_px(img, ox, oy, steel[0])

    for (cx, cy), (t, u) in core_meta.items():
        if is_rear:
            if cy <= 16:
                col = steel[1]
            elif u > 0.62:
                col = steel[3] if facing_left_light else steel[2]
            else:
                col = steel[2] if u < 0.28 else steel[1]
        else:
            if cy <= 15:
                col = steel[1]
            elif cy == 16:
                col = steel[3] if u > 0.65 else steel[2]
            else:
                if (cx, cy) == (tip_x, tip_y):
                    col = steel[6] if facing_left_light else steel[5]
                elif u >= 0.70:
                    if facing_left_light and 0.25 <= t <= 0.85:
                        col = steel[6]
                    else:
                        col = steel[5]
                elif u <= 0.30:
                    col = steel[5] if t >= 0.35 else steel[4]
                else:
                    col = steel[4] if facing_left_light else steel[3]
        put_px(img, cx, cy, col)


def make_crescent_scissors_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    ink = PALETTE["ink"]
    blue = PALETTE["blue"]
    steel = PALETTE["steel"]
    yellow = PALETTE["yellow"]

    # Soft opaque contact shadows under the four scissor-blade feet and stool center
    fill_span(img, 24, 4, 8, ink[1])
    fill_span(img, 24, 5, 7, ink[0])
    fill_span(img, 25, 5, 7, ink[1])

    fill_span(img, 24, 23, 27, ink[1])
    fill_span(img, 24, 24, 26, ink[0])
    fill_span(img, 25, 24, 26, ink[1])

    fill_span(img, 28, 3, 8, ink[1])
    fill_span(img, 28, 4, 7, ink[0])
    fill_span(img, 29, 4, 7, ink[1])
    fill_span(img, 29, 5, 6, ink[0])

    fill_span(img, 28, 23, 28, ink[1])
    fill_span(img, 28, 24, 27, ink[0])
    fill_span(img, 29, 24, 27, ink[1])
    fill_span(img, 29, 25, 26, ink[0])

    fill_span(img, 28, 12, 19, ink[1])
    fill_span(img, 28, 14, 17, ink[0])
    fill_span(img, 29, 13, 18, ink[1])

    # Rear pair of crossed folding scissor-blade legs (3/4 depth)
    draw_crescent_blade(
        img,
        spine_pts=((21.5, 12.2), (13.6, 16.5), (6.0, 24.0)),
        edge_pts=((23.0, 13.5), (16.0, 19.0), (6.0, 24.0)),
        is_rear=True,
        facing_left_light=True,
    )
    draw_crescent_blade(
        img,
        spine_pts=((9.5, 12.2), (17.4, 16.5), (25.0, 24.0)),
        edge_pts=((8.0, 13.5), (15.0, 19.0), (25.0, 24.0)),
        is_rear=True,
        facing_left_light=False,
    )
    # Rear pivot pin peek
    draw.rectangle([15, 17, 16, 17], fill=hex_to_rgba(steel[3]))

    # Front pair of crossed crescent scissor-blade legs
    draw_crescent_blade(
        img,
        spine_pts=((22.5, 14.2), (13.2, 19.0), (5.0, 28.0)),
        edge_pts=((24.5, 15.8), (16.4, 22.2), (5.0, 28.0)),
        is_rear=False,
        facing_left_light=True,
    )
    draw_crescent_blade(
        img,
        spine_pts=((8.5, 14.2), (17.8, 19.0), (26.0, 28.0)),
        edge_pts=((6.5, 15.8), (14.6, 22.2), (26.0, 28.0)),
        is_rear=False,
        facing_left_light=False,
    )

    # Central brass scissor pivot screw where front blades cross
    for px, py in ((15, 19), (16, 19), (14, 20), (17, 20), (14, 21), (17, 21), (15, 22), (16, 22)):
        put_px(img, px, py, yellow[0])
    put_px(img, 15, 20, yellow[5])
    put_px(img, 16, 20, yellow[3])
    put_px(img, 15, 21, yellow[4])
    put_px(img, 16, 21, yellow[2])

    # Round plush blue velvet cushioned stool seat (y = 3..15, strictly nothing above y = 3)
    row_spans = {
        3: (12, 19),
        4: (8, 23),
        5: (6, 25),
        6: (5, 26),
        7: (4, 27),
        8: (4, 27),
        9: (4, 27),
        10: (4, 27),
        11: (4, 27),
        12: (5, 26),
        13: (6, 25),
        14: (8, 23),
        15: (12, 19),
    }
    seat_mask = set()
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            seat_mask.add((x, y))

    for (x, y) in seat_mask:
        is_border = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in seat_mask:
                is_border = True
                break
        if is_border:
            put_px(img, x, y, blue[0])
            continue

        # Front piping boundary separating 3/4 top cushion plane from plush cylindrical front face
        norm_x = (x - 15.5) / 11.4
        arc = math.sqrt(max(0.0, 1.0 - norm_x * norm_x))
        y_piping = int(round(7.3 + 4.1 * arc))

        if y < y_piping:
            # Top plane of round velvet cushion (3/4 top-down ellipse, top-left lit)
            dx = (x - 12.0) / 10.5
            dy = (y - 5.6) / 3.8
            d = math.sqrt(dx * dx + dy * dy)
            if d < 0.34:
                col = blue[5]
            elif d < 0.72:
                col = blue[4]
            elif d < 1.18:
                col = blue[3]
            elif d < 1.58:
                col = blue[2]
            else:
                col = blue[1]
            put_px(img, x, y, col)
        elif y == y_piping:
            # Raised velvet piping cord
            if x <= 14:
                col = blue[4]
            elif x <= 21:
                col = blue[3]
            else:
                col = blue[2]
            put_px(img, x, y, col)
        elif y == y_piping + 1:
            # Piping seam crease
            col = blue[1] if x <= 22 else blue[0]
            put_px(img, x, y, col)
        else:
            # Plush cylindrical front face of cushion
            if x <= 6:
                col = blue[2]
            elif x <= 11:
                col = blue[4]
            elif x <= 15:
                col = blue[3]
            elif x <= 20:
                col = blue[2]
            else:
                col = blue[1]
            # Soft bottom roll shadow right above lower outline
            if (x, y + 1) not in seat_mask or ((x, y + 2) not in seat_mask and x >= 18):
                if col == blue[4]:
                    col = blue[3]
                elif col == blue[3]:
                    col = blue[2]
                else:
                    col = blue[1]
            put_px(img, x, y, col)

    # Single central plush tuft dimple on the cushion top (never twin loops or eye shapes)
    put_px(img, 15, 7, blue[5])
    put_px(img, 16, 7, blue[1])
    put_px(img, 14, 6, blue[3])
    put_px(img, 17, 6, blue[2])
    put_px(img, 14, 8, blue[2])
    put_px(img, 17, 8, blue[1])

    # Five odd-numbered tiny brass upholstery tacks along the bottom cushion welt
    put_px(img, 8, 13, yellow[4])
    put_px(img, 11, 14, yellow[4])
    put_px(img, 15, 14, yellow[3])
    put_px(img, 20, 14, yellow[3])
    put_px(img, 23, 13, yellow[2])

    return img


def build_ring_layer(core_points, cx, cy, rx, ry):
    yellow = PALETTE["yellow"]
    core_set = set(core_points)
    outline_set = set()
    for (x, y) in core_set:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (x + dx, y + dy)
            if nb not in core_set:
                outline_set.add(nb)

    pixels = {}
    for pt in outline_set:
        pixels[pt] = yellow[0]

    for (x, y) in core_set:
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        light = -0.66 * nx - 0.75 * ny
        if light > 0.72:
            col = yellow[5]
        elif light > 0.18:
            col = yellow[4]
        elif light > -0.35:
            col = yellow[3]
        elif -0.82 < light <= -0.56:
            col = yellow[3]
        else:
            col = yellow[2]
        pixels[(x, y)] = col

    return pixels, core_set, outline_set


def make_side_ring_core(x_shift):
    pts = []
    for x in range(5, 10):
        pts.append((x + x_shift, 4))
    for x in (4, 5, 9, 10):
        pts.append((x + x_shift, 5))
    for x in (3, 4, 10, 11):
        pts.append((x + x_shift, 6))
    for x in (3, 11):
        pts.append((x + x_shift, 7))
    for x in (2, 3, 11, 12):
        pts.append((x + x_shift, 8))
    for y in range(9, 17):
        pts.append((2 + x_shift, y))
        pts.append((12 + x_shift, y))
    for x in (2, 3, 11, 12):
        pts.append((x + x_shift, 17))
    for x in (3, 11):
        pts.append((x + x_shift, 18))
    for x in (3, 4, 10, 11):
        pts.append((x + x_shift, 19))
    for x in (4, 5, 9, 10):
        pts.append((x + x_shift, 20))
    for x in range(5, 10):
        pts.append((x + x_shift, 21))
    return pts


def make_center_ring_core():
    pts = []
    for x in range(13, 19):
        pts.append((x, 3))
    for x in (11, 12, 13, 18, 19, 20):
        pts.append((x, 4))
    for x in (10, 11, 20, 21):
        pts.append((x, 5))
    for x in (9, 10, 21, 22):
        pts.append((x, 6))
    for x in (8, 9, 22, 23):
        pts.append((x, 7))
    for y in range(8, 18):
        pts.append((8, y))
        pts.append((23, y))
    for x in (8, 9, 22, 23):
        pts.append((x, 18))
    for x in (9, 10, 21, 22):
        pts.append((x, 19))
    for x in (10, 11, 20, 21):
        pts.append((x, 20))
    for x in (11, 12, 13, 18, 19, 20):
        pts.append((x, 21))
    for x in range(13, 19):
        pts.append((x, 22))
    return pts


def make_magicians_linking_rings():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PALETTE["ink"]
    red = PALETTE["red"]
    darkwood = PALETTE["darkwood"]
    yellow = PALETTE["yellow"]

    # Soft opaque contact shadow under the small velvet stand
    fill_span(img, 29, 5, 26, ink[1])
    fill_span(img, 29, 7, 24, ink[0])
    fill_span(img, 30, 8, 23, ink[1])

    # Small crimson velvet display stand in 3/4 top-down perspective (y = 20..28, x = 4..27)
    # Visible top plane: y = 20..23; front velvet + darkwood plinth face: y = 24..28
    fill_span(img, 20, 6, 25, red[0])

    put_px(img, 5, 21, red[0])
    fill_span(img, 21, 6, 11, red[4])
    fill_span(img, 21, 12, 19, red[3])
    fill_span(img, 21, 20, 25, red[2])
    put_px(img, 26, 21, red[0])

    put_px(img, 4, 22, red[0])
    fill_span(img, 22, 5, 10, red[4])
    fill_span(img, 22, 11, 18, red[3])
    fill_span(img, 22, 19, 26, red[2])
    put_px(img, 27, 22, red[0])

    put_px(img, 4, 23, red[0])
    put_px(img, 5, 23, red[4])
    fill_span(img, 23, 6, 9, red[5])
    fill_span(img, 23, 10, 15, red[4])
    fill_span(img, 23, 16, 21, red[3])
    fill_span(img, 23, 22, 26, red[2])
    put_px(img, 27, 23, red[0])

    put_px(img, 4, 24, red[0])
    fill_span(img, 24, 5, 13, red[2])
    fill_span(img, 24, 14, 26, red[1])
    put_px(img, 27, 24, red[0])

    put_px(img, 4, 25, red[0])
    fill_span(img, 25, 5, 11, red[3])
    fill_span(img, 25, 12, 18, red[2])
    fill_span(img, 25, 19, 26, red[1])
    put_px(img, 27, 25, red[0])

    put_px(img, 4, 26, red[0])
    fill_span(img, 26, 5, 10, red[2])
    fill_span(img, 26, 11, 21, red[1])
    fill_span(img, 26, 22, 26, red[0])
    put_px(img, 27, 26, red[0])

    put_px(img, 4, 27, darkwood[0])
    put_px(img, 5, 27, yellow[3])
    fill_span(img, 27, 6, 11, darkwood[4])
    fill_span(img, 27, 12, 18, darkwood[3])
    fill_span(img, 27, 19, 23, darkwood[2])
    fill_span(img, 27, 24, 25, darkwood[1])
    put_px(img, 26, 27, yellow[2])
    put_px(img, 27, 27, darkwood[0])

    fill_span(img, 28, 5, 26, darkwood[0])

    # Three large thin separate gold rings interlinked in a linear chain
    r1_px, r1_core, _ = build_ring_layer(make_side_ring_core(0), cx=7.0, cy=12.5, rx=5.0, ry=8.5)
    r2_px, r2_core, _ = build_ring_layer(make_center_ring_core(), cx=15.5, cy=12.5, rx=7.5, ry=9.5)
    r3_px, r3_core, _ = build_ring_layer(make_side_ring_core(17), cx=24.0, cy=12.5, rx=5.0, ry=8.5)

    # Base paint: Ring 3 -> Ring 2 -> Ring 1 (gives R1 over R2 at top-left, R2 over R3 at top-right)
    for (x, y), col in r3_px.items():
        put_px(img, x, y, col)
    for (x, y), col in r2_px.items():
        put_px(img, x, y, col)
    for (x, y), col in r1_px.items():
        put_px(img, x, y, col)

    # Weave lower crossings so rings genuinely interlock in a chain:
    # Bottom-left crossing: Ring 2 passes IN FRONT OF Ring 1
    for (x, y), col in r2_px.items():
        if y >= 17 and x <= 13:
            put_px(img, x, y, col)

    # Bottom-right crossing: Ring 3 passes IN FRONT OF Ring 2
    for (x, y), col in r3_px.items():
        if y >= 17 and x >= 18:
            put_px(img, x, y, col)

    # Subtle 1px dark-gold occlusion accents on the under-passing ring right next to each crossing
    for pt in ((11, 4), (9, 7)):
        if pt in r2_core:
            put_px(img, pt[0], pt[1], yellow[1])
    for pt in ((11, 18), (8, 20)):
        if pt in r1_core:
            put_px(img, pt[0], pt[1], yellow[1])
    for pt in ((20, 4), (22, 7)):
        if pt in r3_core:
            put_px(img, pt[0], pt[1], yellow[1])
    for pt in ((20, 18), (23, 20)):
        if pt in r2_core:
            put_px(img, pt[0], pt[1], yellow[1])

    # Seat the bottom of each upright ring cleanly into recessed slots in the velvet top plane
    fill_span(img, 22, 5, 9, red[0])
    put_px(img, 10, 22, red[1])
    fill_span(img, 22, 22, 26, red[0])

    fill_span(img, 23, 13, 18, red[0])
    fill_span(img, 24, 13, 15, red[3])
    fill_span(img, 24, 16, 18, red[2])

    return img


def validate_sprite(img, sprite_id, expected_size, allowed_rgbs):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgbs:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    allowed_rgbs = build_allowed_rgbs()

    sprites = [
        ("fa-crescent-scissors-seat", (32, 32), make_crescent_scissors_seat()),
        ("fa-magicians-linking-rings", (32, 32), make_magicians_linking_rings()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size, allowed_rgbs)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()