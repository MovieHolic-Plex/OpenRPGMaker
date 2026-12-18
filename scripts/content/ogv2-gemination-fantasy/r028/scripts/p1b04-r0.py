import sys
import os
import math
from PIL import Image, ImageDraw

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
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def ellipse_fill(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / float(rx)
            dy = (y - cy) / float(ry)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, color)


def outline_region(img, mask_fn, outline_color):
    w, h = img.size
    to_draw = []
    for y in range(h):
        for x in range(w):
            if mask_fn(x, y):
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not (0 <= nx < w and 0 <= ny < h) or not mask_fn(nx, ny):
                        to_draw.append((x, y))
                        break
    for x, y in to_draw:
        put(img, x, y, outline_color)


def validate_sprite(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x},{y}) not in palette")


def draw_daybed():
    # fa-elven-swan-neck-daybed: 48x32
    # Pale magnolia-wood daybed (cream/kinari ramps), tall petal at head (left),
    # low curled footboard (right), moss-green mattress between.
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    mw = PAL["cream"]    # magnolia wood: 0 dark .. 6 light
    ms = PAL["moss"]     # moss mattress: 0 dark .. 5 light
    sh_dark = PAL["pavement"][0]
    sh_soft = PAL["pavement"][1]

    # 1. Soft opaque contact shadow under daybed footprint
    ellipse_fill(img, 24, 28, 20, 2.4, sh_soft)
    ellipse_fill(img, 24, 28, 17, 1.5, sh_dark)
    hline(img, 6, 42, 29, sh_soft)

    # 2. Back rim / rear magnolia wood rail (3/4 top-down top edge behind mattress)
    rect(img, 10, 10, 38, 13, mw[0])
    hline(img, 11, 37, 11, mw[5])
    hline(img, 11, 37, 12, mw[4])

    # Small curved back crest swooping down from head petal into rear rail
    draw.polygon([(8, 6), (14, 9), (19, 11), (10, 12)], fill=mw[4])
    draw.line([(9, 6), (14, 8), (19, 10)], fill=mw[0])
    draw.line([(9, 7), (14, 9), (18, 10)], fill=mw[6])

    # 3. Moss-green mattress (top plane y=12..19, front bolster/edge y=20..22)
    # Top plane clearly visible (~32% of sprite height)
    rect(img, 10, 12, 38, 22, ms[0])
    # Top surface fill
    rect(img, 11, 13, 37, 19, ms[3])
    # Top-left light gradient & quilted plushness
    hline(img, 11, 36, 13, ms[4])
    hline(img, 12, 33, 14, ms[5])
    hline(img, 11, 35, 15, ms[4])
    hline(img, 11, 37, 18, ms[3])
    hline(img, 11, 37, 19, ms[4])  # rounded front lip catchlight
    # Subtle botanical tufting/creases on mattress top
    for tx in (18, 24, 30):
        put(img, tx, 15, ms[2])
        put(img, tx + 1, 15, ms[2])
        put(img, tx, 16, ms[4])
        put(img, tx - 1, 14, ms[5])
    # Front face of mattress (depth before wood apron)
    hline(img, 11, 37, 20, ms[2])
    hline(img, 11, 37, 21, ms[1])
    hline(img, 11, 37, 22, ms[0])

    # Cylindrical moss bolster pillow tucked against the tall head petal
    draw.polygon([(11, 12), (15, 12), (16, 19), (11, 20)], fill=ms[4])
    vline(img, 12, 13, 18, ms[5])
    vline(img, 13, 13, 18, ms[4])
    vline(img, 15, 13, 19, ms[2])
    vline(img, 16, 13, 19, ms[1])
    hline(img, 11, 15, 12, ms[0])
    hline(img, 11, 15, 20, ms[1])

    # 4. Tall magnolia petal headboard (left side, x=2..12, y=2..27)
    # Sweeping swan-neck S-curve flaring into a pointed magnolia petal at top
    petal_pts = [
        (7, 2), (10, 3), (12, 6), (12, 10), (11, 15), (11, 23),
        (8, 26), (5, 24), (4, 19), (3, 13), (2, 8), (4, 4)
    ]
    draw.polygon(petal_pts, fill=mw[4])

    # Inner petal concavity & 3/4 thickness (showing inner face + front-left rim)
    inner_petal = [
        (7, 4), (10, 5), (11, 9), (10, 15), (10, 21), (7, 22), (5, 16), (4, 9), (5, 5)
    ]
    draw.polygon(inner_petal, fill=mw[3])

    # Leftward bright outer ridge of the swan-neck petal (top-left light)
    bright_ridge = [(6, 3), (4, 5), (3, 8), (4, 13), (5, 18), (6, 22), (7, 18), (5, 12), (5, 7), (7, 4)]
    draw.polygon(bright_ridge, fill=mw[5])
    for px, py in [(6, 3), (5, 4), (4, 6), (4, 7), (4, 8), (4, 9), (5, 10), (5, 11), (7, 3), (8, 3)]:
        put(img, px, py, mw[6])

    # Central carved petal midrib vein
    for py, px in [(5, 7), (6, 7), (7, 7), (8, 7), (9, 7), (10, 8), (11, 8), (12, 8), (13, 8), (14, 8), (15, 8)]:
        put(img, px, py, mw[5])
        put(img, px + 1, py, mw[2])

    # Outline headboard with mw[0]
    hb_outline = [
        (7, 2), (8, 2), (9, 2), (10, 3), (11, 4), (12, 6), (12, 7), (12, 8), (12, 9), (12, 10),
        (11, 11), (11, 12), (11, 13), (11, 14), (11, 15), (11, 16), (11, 17), (11, 18), (11, 19),
        (11, 20), (11, 21), (11, 22), (10, 23),
        (6, 2), (5, 3), (4, 4), (3, 5), (2, 7), (2, 8), (2, 9), (3, 10), (3, 11), (3, 12), (3, 13),
        (4, 14), (4, 15), (4, 16), (4, 17), (4, 18), (4, 19), (5, 20), (5, 21), (5, 22), (5, 23)
    ]
    for ox, oy in hb_outline:
        put(img, ox, oy, mw[0])

    # 5. Sculpted front magnolia-wood apron / frame rail (y=21..25, x=9..39)
    rect(img, 9, 21, 39, 25, mw[0])
    hline(img, 10, 38, 21, mw[0])   # separation under mattress
    hline(img, 10, 38, 22, mw[5])   # top bevel catchlight of front rail
    hline(img, 10, 37, 23, mw[4])   # mid magnolia wood tone
    hline(img, 10, 38, 24, mw[2])   # lower curve shadow
    # Elven flowing leaf relief along front rail
    hline(img, 15, 33, 22, mw[6])
    for vx in (17, 21, 25, 29, 33):
        put(img, vx, 23, mw[5])
        put(img, vx + 1, 24, mw[3])
    # Scalloped bottom contour of apron (arched up slightly in center)
    for ax in range(15, 34):
        put(img, ax, 25, sh_dark)
    hline(img, 15, 33, 24, mw[0])
    hline(img, 16, 32, 23, mw[2])

    # 6. Low curled footboard on the right (x=37..45, y=12..26)
    # Outward volute curl rising slightly above mattress and curling clockwise
    fb_pts = [
        (37, 20), (37, 15), (39, 12), (42, 11), (44, 13), (45, 16),
        (44, 19), (42, 21), (40, 23), (38, 25)
    ]
    draw.polygon(fb_pts, fill=mw[3])
    # Top thickness of curled footboard (3/4 view top surface of scroll)
    for cx, cy in [(39, 12), (40, 12), (41, 12), (42, 12), (43, 13), (38, 14), (38, 15), (38, 16)]:
        put(img, cx, cy, mw[5])
    put(img, 40, 12, mw[6])
    put(img, 41, 12, mw[6])

    # Spiral volute detail on front face of footboard curl
    for cx, cy in [(39, 17), (39, 18), (39, 19), (40, 19), (41, 18), (42, 17), (42, 15), (41, 14)]:
        put(img, cx, cy, mw[4])
    # Inner eye of the scroll curl
    put(img, 41, 16, mw[1])
    put(img, 41, 15, mw[0])
    put(img, 40, 16, mw[2])
    put(img, 42, 16, mw[2])

    # Outline footboard curl cleanly with mw[0]
    fb_outline = [
        (37, 15), (38, 13), (39, 11), (40, 11), (41, 11), (42, 11), (43, 12), (44, 13),
        (45, 14), (45, 15), (45, 16), (45, 17), (44, 18), (44, 19), (43, 20), (42, 21),
        (41, 22), (40, 23), (39, 24),
        (37, 16), (37, 17), (37, 18), (37, 19), (37, 20)
    ]
    for ox, oy in fb_outline:
        put(img, ox, oy, mw[0])

    # 7. Curved swan-foot legs (left front leg x=6..12, right front leg x=36..41)
    # Left leg tapering into graceful outward paw
    left_leg = [(6, 23), (11, 23), (11, 27), (9, 28), (6, 28), (5, 26)]
    draw.polygon(left_leg, fill=mw[3])
    for lx, ly in [(7, 24), (7, 25), (6, 26), (7, 26), (8, 24)]:
        put(img, lx, ly, mw[5])
    put(img, 7, 25, mw[6])
    for lx, ly in [(9, 25), (10, 25), (10, 26), (9, 27)]:
        put(img, lx, ly, mw[2])
    for ox, oy in [(5, 24), (5, 25), (5, 26), (5, 27), (6, 28), (7, 28), (8, 28), (9, 28), (10, 27), (11, 26), (11, 25)]:
        put(img, ox, oy, mw[0])

    # Right leg curving down from footboard scroll
    right_leg = [(36, 23), (40, 22), (41, 26), (40, 28), (37, 28), (36, 26)]
    draw.polygon(right_leg, fill=mw[2])
    for rx, ry in [(37, 24), (37, 25), (38, 24), (38, 25), (38, 26)]:
        put(img, rx, ry, mw[4])
    put(img, 37, 24, mw[5])
    for rx, ry in [(39, 25), (40, 25), (40, 26), (39, 27)]:
        put(img, rx, ry, mw[1])
    for ox, oy in [(36, 25), (36, 26), (36, 27), (37, 28), (38, 28), (39, 28), (40, 28), (41, 27), (41, 26), (41, 25), (41, 24)]:
        put(img, ox, oy, mw[0])

    return img


def draw_ginkgo_chair():
    # fa-elven-ginkgo-back-chair: 32x32
    # Golden ginkgo-leaf backrest opens into a broad notched fan above a green seat,
    # with two short forked legs visible at the front.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    gd = PAL["yellow"]   # golden ginkgo & wood: 0 dark .. 5 bright gold
    gr = PAL["green"]    # rich elven green seat: 0 dark .. 5 light
    wd = PAL["cedar"]    # warm golden wood legs/stem accents
    sh_dark = PAL["pavement"][0]
    sh_soft = PAL["pavement"][1]

    # 1. Contact shadow on ground
    ellipse_fill(img, 16, 29, 10.5, 2.0, sh_soft)
    ellipse_fill(img, 16, 29, 7.5, 1.2, sh_dark)

    # 2. Broad notched golden ginkgo-leaf fan backrest (x=3..28, y=2..17)
    # Build pixel mask for symmetric notched fan with central V-cleft and wavy bilobed top
    fan_mask = set()
    cx = 15.5
    base_y = 17.0
    for y in range(2, 18):
        for x in range(2, 30):
            dx = x - cx
            dy = base_y - y  # height up from stem base (0..15)
            dist = math.hypot(dx * 0.92, dy)
            angle = math.degrees(math.atan2(dy, abs(dx)))  # 90 is straight up, 0 is horizontal
            # Ginkgo fan: spans angles ~24 deg to 90 deg, radius ~14.5 with undulating lobes
            if angle >= 24.0 and dy >= 1.0:
                # Top wave lobes
                lobe = 0.7 * math.cos((abs(dx) - 5.5) * 0.65)
                max_r = 14.3 + lobe
                # Central V-notch cleft directly at top center (|dx| < 2.3 near top)
                if abs(dx) < 2.2:
                    notch_depth = (2.2 - abs(dx)) * 2.1
                    max_r -= notch_depth
                # Slight side notch indentations on each lobe
                if 6.8 < abs(dx) < 8.4 and y < 7:
                    max_r -= 0.9
                if dist <= max_r:
                    fan_mask.add((x, y))

    # Narrow petiole / stem connecting fan into back of seat
    for y in range(14, 19):
        for x in range(14, 18):
            fan_mask.add((x, y))

    # Fill ginkgo fan with directional top-left golden lighting + radiating veins
    for (x, y) in fan_mask:
        dx = x - cx
        dy = base_y - y
        # Base shade: brighter on upper-left lobe, warmer deeper gold on lower-right lobe
        light_val = -dx * 0.45 + (15 - y) * 0.55
        if light_val > 7.5:
            col = gd[4]
        elif light_val > 2.5:
            col = gd[3]
        elif light_val > -2.5:
            col = gd[2]
        else:
            col = gd[1]

        # Radiating ginkgo venation lines from base (15.5, 17)
        ang = math.degrees(math.atan2(max(0.5, dy), dx))  # 25..155
        # Quantize angle bands for crisp radiating ridges
        vein_phase = (ang * 0.36) % 2.0
        if 0.0 <= vein_phase < 0.42 and dy > 3:
            if dx < 2:
                col = gd[5] if y < 9 else gd[4]
            else:
                col = gd[4] if y < 10 else gd[3]
        elif 1.0 <= vein_phase < 1.35 and dy > 4:
            col = gd[2] if dx < 0 else gd[1]

        # Upper rim catchlight on top margin of ginkgo fan
        if (x, y - 1) not in fan_mask and y <= 9:
            col = gd[5] if x <= 18 else gd[4]

        put(img, x, y, col)

    # Outline ginkgo backrest with darkest golden ramp shade gd[0]
    outline_region(img, lambda x, y: (x, y) in fan_mask, gd[0])

    # Reinforce crisp central notch and radiating mid-cleft seam
    put(img, 15, 5, gd[0])
    put(img, 16, 5, gd[0])
    vline(img, 15, 6, 13, gd[2])
    vline(img, 16, 6, 13, gd[1])

    # 3. 3/4 Top-Down Green Seat Cushion (y=15..23, x=6..25)
    # Top plane is y=15..20 (6px tall), front cushion face + wood seat rim is y=21..24 (4px tall)
    seat_mask = set()
    for y in range(15, 24):
        for x in range(6, 26):
            # Rounded organic leaf/cushion ellipse for top + extruded front
            dx = (x - 15.5) / 9.8
            if y <= 19:
                dy = (y - 18.0) / 3.4
                if dx * dx + dy * dy <= 1.0:
                    seat_mask.add((x, y))
            else:
                dy = (y - 19.2) / 4.3
                if dx * dx + dy * dy <= 1.0:
                    seat_mask.add((x, y))

    for (x, y) in seat_mask:
        if y <= 19:
            # Top plane of green seat
            dist_tl = math.hypot((x - 12.5) * 0.6, (y - 16.5) * 1.3)
            if dist_tl < 3.2:
                col = gr[5]
            elif dist_tl < 6.2:
                col = gr[4]
            else:
                col = gr[3]
            # Back shadow right under the ginkgo backrest fan
            if y <= 16 and 11 <= x <= 20:
                col = gr[2]
            # Front top bevel catchlight
            if y == 19 and 9 <= x <= 21:
                col = gr[4] if x < 18 else gr[3]
        elif y == 20:
            # Cushion rounded front roll
            col = gr[3] if x < 15 else gr[2]
        elif y == 21:
            # Shaded lower edge of green cushion
            col = gr[2] if x < 14 else gr[1]
        else:
            # Golden wood under-seat rail supporting the green cushion
            col = gd[3] if x < 15 else gd[2]
        put(img, x, y, col)

    # Subtle stitched leaf vein detail on green seat top
    hline(img, 11, 19, 18, gr[3])
    put(img, 13, 17, gr[5])
    put(img, 14, 17, gr[5])

    # Outline green seat cushion area (y<=21) in gr[0], wood apron (y>=22) in gd[0]
    for (x, y) in list(seat_mask):
        is_edge = any((nx, ny) not in seat_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            if y <= 21:
                put(img, x, y, gr[0])
            else:
                put(img, x, y, gd[0])

    # Crisp dark separation line between green cushion and golden wood seat rail
    for x in range(8, 24):
        if (x, 22) in seat_mask:
            put(img, x, 21, gr[0])
            if (x, 23) in seat_mask:
                put(img, x, 22, gd[4] if x < 16 else gd[2])

    # Back leg hints peeking behind in darker wood for 3/4 grounding
    rect(img, 9, 23, 10, 26, wd[1])
    vline(img, 8, 23, 26, gd[0])
    vline(img, 11, 23, 26, gd[0])
    rect(img, 21, 23, 22, 26, wd[0])

    # 4. Two short forked legs clearly visible at the front (y=22..29)
    # Each leg descends from the front rail and bifurcates into two diverging root/twig prongs!
    # Left front forked leg (centered around x=9..10, splitting into prongs at x=7 and x=12)
    left_fork = [
        # Upper stem
        (8, 22, gd[3]), (9, 22, gd[4]), (10, 22, gd[3]),
        (8, 23, gd[3]), (9, 23, gd[4]), (10, 23, gd[2]),
        (8, 24, gd[4]), (9, 24, gd[5]), (10, 24, gd[3]),
        # Fork split (y=25..28): outer prong goes left to x=6..7, inner prong goes right to x=11..12
        (7, 25, gd[4]), (8, 25, gd[4]), (10, 25, gd[3]), (11, 25, gd[2]),
        (6, 26, gd[4]), (7, 26, gd[5]), (11, 26, gd[3]), (12, 26, gd[2]),
        (6, 27, gd[3]), (7, 27, gd[4]), (11, 27, gd[3]), (12, 27, gd[2]),
        (6, 28, gd[3]),                 (12, 28, gd[2]),
    ]
    lf_set = {(x, y) for x, y, _ in left_fork}
    # Outline left forked leg
    for (x, y) in lf_set:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in lf_set and ny >= 22:
                put(img, nx, ny, gd[0])
    for x, y, c in left_fork:
        put(img, x, y, c)

    # Right front forked leg (centered around x=21..22, splitting into prongs at x=19 and x=25)
    right_fork = [
        # Upper stem
        (21, 22, gd[3]), (22, 22, gd[3]), (23, 22, gd[2]),
        (21, 23, gd[3]), (22, 23, gd[3]), (23, 23, gd[1]),
        (21, 24, gd[3]), (22, 24, gd[4]), (23, 24, gd[2]),
        # Fork split (y=25..28): inner prong left to x=19..20, outer prong right to x=24..25
        (20, 25, gd[3]), (21, 25, gd[3]), (23, 25, gd[2]), (24, 25, gd[1]),
        (19, 26, gd[3]), (20, 26, gd[4]), (24, 26, gd[2]), (25, 26, gd[1]),
        (19, 27, gd[3]), (20, 27, gd[2]), (24, 27, gd[2]), (25, 27, gd[1]),
        (19, 28, gd[2]),                  (25, 28, gd[1]),
    ]
    rf_set = {(x, y) for x, y, _ in right_fork}
    for (x, y) in rf_set:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in rf_set and ny >= 22:
                put(img, nx, ny, gd[0])
    for x, y, c in right_fork:
        put(img, x, y, c)

    return img


def make_pointed_leaf_mask(cx, cy, rx, ry, point_dir=1, tilt=0.0):
    """Creates a pointed botanical lily/leaf tabletop mask in 3/4 foreshortened view.
    point_dir=1 points right-front; point_dir=-1 points left-front."""
    pts = set()
    for y in range(0, 32):
        for x in range(0, 32):
            # Shift & slight tilt
            dx = (x - cx) / float(rx)
            dy = ((y - (cy + tilt * (x - cx))) / float(ry))
            # Taper into a sharp botanical tip on the pointed side, rounded cordate/lily notch or curve on base
            if point_dir == 1:
                # x > cx tapers sharply to a point at dx = +1.15
                if dx >= 0:
                    width_scale = max(0.0, 1.0 - (dx / 1.15) ** 1.35)
                else:
                    width_scale = math.sqrt(max(0.0, 1.0 - (dx / 0.95) ** 2))
            else:
                # x < cx tapers sharply to a point at dx = -1.15
                if dx <= 0:
                    width_scale = max(0.0, 1.0 - (abs(dx) / 1.15) ** 1.35)
                else:
                    width_scale = math.sqrt(max(0.0, 1.0 - (dx / 0.95) ** 2))
            if width_scale > 0 and abs(dy) <= width_scale:
                pts.add((x, y))
    return pts


def draw_lily_table():
    # fa-elven-lily-skirt-table: 32x32
    # Two overlapping leaf-shaped tabletops sit at different heights on one pale branching foot,
    # with a dark green edge beneath each pointed top.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    pw = PAL["cream"]     # pale branching wood foot: 0 dark .. 6 light
    lf = PAL["moss"]      # pale-sage/lily leaf top surface: 0 dark .. 5 light
    dk = PAL["foliage"]   # rich dark-green skirt/edge beneath each pointed top: 0..6
    md = PAL["midori"]    # subtle botanical mid-tones
    sh_dark = PAL["pavement"][0]
    sh_soft = PAL["pavement"][1]

    # 1. Ground contact shadow under branching foot
    ellipse_fill(img, 16, 29, 10.0, 2.0, sh_soft)
    ellipse_fill(img, 16, 29, 7.0, 1.2, sh_dark)

    # 2. One pale branching foot at center rising into two stems and spreading roots at bottom
    # Central trunk around x=14..17, y=14..26, branching out to left stem (up to upper leaf)
    # and right stem (up to lower leaf), plus 3 arched roots at base (y=25..29)
    foot_pixels = {}

    def add_foot_seg(pts, shade_bias=0):
        for idx, (fx, fy) in enumerate(pts):
            foot_pixels[(fx, fy)] = shade_bias

    # Main central pale wood trunk (x=14..17, y=15..26)
    for y in range(15, 27):
        foot_pixels[(14, y)] = 5
        foot_pixels[(15, y)] = 6 if y < 22 else 5
        foot_pixels[(16, y)] = 4
        foot_pixels[(17, y)] = 3

    # Upper-left branch supporting the higher left leaf top (curves from (14,18) up-left to (11,12))
    ul_branch = [
        (13, 18, 5), (14, 18, 4),
        (12, 17, 6), (13, 17, 5), (14, 17, 3),
        (11, 16, 6), (12, 16, 5), (13, 16, 3),
        (11, 15, 5), (12, 15, 4),
        (10, 14, 5), (11, 14, 4),
        (10, 13, 4), (11, 13, 3),
    ]
    for fx, fy, s in ul_branch:
        foot_pixels[(fx, fy)] = s

    # Right branch supporting the lower right leaf top (curves from (17,21) up-right to (21,17))
    ur_branch = [
        (17, 21, 3), (18, 21, 2),
        (18, 20, 4), (19, 20, 3),
        (19, 19, 4), (20, 19, 2),
        (20, 18, 3), (21, 18, 2),
    ]
    for fx, fy, s in ur_branch:
        foot_pixels[(fx, fy)] = s

    # Root flare at base (3 graceful pale roots: left root to x=8, center-front root to x=15, right root to x=23)
    roots = [
        # Left root
        (13, 25, 5), (12, 26, 5), (13, 26, 4), (10, 27, 6), (11, 27, 5), (12, 27, 4),
        (8, 28, 5), (9, 28, 5), (10, 28, 3),
        # Center-front root toe
        (15, 27, 5), (16, 27, 4), (14, 28, 6), (15, 28, 5), (16, 28, 3), (15, 29, 4),
        # Right root
        (18, 25, 3), (18, 26, 4), (19, 26, 3), (19, 27, 4), (20, 27, 3), (21, 27, 2),
        (21, 28, 3), (22, 28, 2), (23, 28, 2),
    ]
    for fx, fy, s in roots:
        foot_pixels[(fx, fy)] = s

    # Cast under-table shadow onto top of stems
    for (fx, fy) in list(foot_pixels.keys()):
        if fy <= 15:
            foot_pixels[(fx, fy)] = max(2, foot_pixels[(fx, fy)] - 2)
        elif fy <= 19 and fx >= 16:
            foot_pixels[(fx, fy)] = max(2, foot_pixels[(fx, fy)] - 2)

    # Outline pale branching foot with pw[0]
    for (fx, fy) in foot_pixels:
        for nx, ny in ((fx - 1, fy), (fx + 1, fy), (fx, fy - 1), (fx, fy + 1)):
            if (nx, ny) not in foot_pixels:
                put(img, nx, ny, pw[0])
    for (fx, fy), s in foot_pixels.items():
        put(img, fx, fy, pw[s])

    def render_leaf_tier(cx, cy, rx, ry, point_dir, tilt, skirt_h, cast_shadow_from=None):
        top_mask = make_pointed_leaf_mask(cx, cy, rx, ry, point_dir=point_dir, tilt=tilt)

        # Skirt / dark green edge beneath the pointed top (extruded downward by skirt_h pixels)
        skirt_mask = set()
        for (x, y) in top_mask:
            for sy in range(1, skirt_h + 1):
                if (x, y + sy) not in top_mask:
                    skirt_mask.add((x, y + sy))

        full_tier = top_mask | skirt_mask

        # 1. Draw dark green edge / lily skirt beneath top
        for (x, y) in skirt_mask:
            # Pleated / scalloped lily-skirt shading: dark green ramp (foliage 0..3)
            # Light from top-left makes left face dk[2..3], right face dk[1..0]
            if x < cx - 2:
                col = dk[2] if (x % 2 == 0) else dk[3]
            elif x < cx + 3:
                col = dk[1] if (x % 2 == 0) else dk[2]
            else:
                col = dk[1]
            # Bottom border of dark green edge
            if (x, y + 1) not in skirt_mask:
                col = dk[0]
            # Top crease directly under tabletop lip
            if (x, y - 1) in top_mask:
                col = dk[1] if x < cx else dk[0]
            put(img, x, y, col)

        # Side outlines of dark green skirt
        for (x, y) in skirt_mask:
            if (x - 1, y) not in full_tier or (x + 1, y) not in full_tier:
                put(img, x, y, dk[0])

        # 2. Draw leaf tabletop surface (3/4 top plane clearly visible)
        for (x, y) in top_mask:
            # Distance from top-left highlight zone
            lx = (x - (cx - rx * 0.3)) / float(rx)
            ly = (y - (cy - ry * 0.25)) / float(ry)
            d = math.hypot(lx, ly)
            if d < 0.48:
                col = lf[5]
            elif d < 0.92:
                col = lf[4]
            elif d < 1.35:
                col = lf[3]
            else:
                col = md[4]

            # Central leaf midrib & delicate lateral veins across tabletop
            mid_y = cy + tilt * (x - cx)
            if abs(y - mid_y) < 0.55 and abs(x - cx) < rx * 0.85:
                col = lf[5] if x < cx + 2 else lf[4]
            elif abs(y - mid_y - 0.9) < 0.45 and abs(x - cx) < rx * 0.75:
                col = md[4]

            # Lateral diagonal veins branching toward pointed tip
            v_dist = ((x - cx) * point_dir + abs(y - mid_y) * 1.6)
            if abs(y - mid_y) >= 1.2 and int(round(v_dist)) % 4 == 0 and abs(x - cx) < rx * 0.7:
                col = lf[5] if y < mid_y else md[4]

            # If another higher tabletop overlaps above, cast soft dark-green shadow on this lower leaf
            if cast_shadow_from is not None:
                # Check if pixel is just below/right of upper tier
                if (x - 1, y - 2) in cast_shadow_from or (x, y - 2) in cast_shadow_from or (x - 1, y - 1) in cast_shadow_from:
                    col = md[2]
                elif (x - 2, y - 3) in cast_shadow_from or (x, y - 3) in cast_shadow_from:
                    col = md[3]

            put(img, x, y, col)

        # Outline tabletop perimeter with dark green (dk[0] / lf[0]) so dark green edge reads crisply
        for (x, y) in top_mask:
            is_top_border = any((nx, ny) not in top_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
            if is_top_border:
                # Top-left outer rim gets dark moss outline; front/bottom edge transitions into dark green skirt
                if (x, y + 1) in skirt_mask:
                    put(img, x, y, dk[1] if x < cx else dk[0])
                else:
                    put(img, x, y, lf[0])
            # Inner bright rim highlight just inside top-left edge
            elif (x, y - 1) in top_mask and (x, y - 2) not in top_mask and x < cx + 3:
                put(img, x, y, lf[5])

        return full_tier

    # 3. Render LOWER leaf tabletop first (right/lower tier, pointed toward right: x~11..30, y~11..19)
    upper_preview = make_pointed_leaf_mask(11.5, 8.5, 9.2, 4.3, point_dir=-1, tilt=0.06)
    upper_full_shadow = set(upper_preview) | {(x, y + 1) for (x, y) in upper_preview} | {(x, y + 2) for (x, y) in upper_preview}

    render_leaf_tier(
        cx=20.0, cy=14.0, rx=9.0, ry=4.2,
        point_dir=1, tilt=0.08, skirt_h=3,
        cast_shadow_from=upper_full_shadow
    )

    # 4. Render HIGHER overlapping leaf tabletop second (left/upper tier, pointed toward left: x~1..21, y~4..13)
    render_leaf_tier(
        cx=11.5, cy=8.5, rx=9.2, ry=4.3,
        point_dir=-1, tilt=0.06, skirt_h=3,
        cast_shadow_from=None
    )

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-elven-swan-neck-daybed": (draw_daybed(), (48, 32)),
        "fa-elven-ginkgo-back-chair": (draw_ginkgo_chair(), (32, 32)),
        "fa-elven-lily-skirt-table": (draw_lily_table(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()