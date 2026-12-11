import sys
import os
import math
import random
from pathlib import Path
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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, col)


def fill_rect(img, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, col)


def fill_ellipse_mask(cx, cy, rx, ry, w=32, h=32):
    pts = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def validate_image(img, name):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{name}: invalid mode or size {img.mode} {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} not in palette at ({x},{y})")


def draw_handbell_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = PAL["stone"]
    gd = PAL["yellow"]
    pk = PAL["pink"]
    tl = PAL["teal"]
    yl = PAL["straw"]
    vl = PAL["pavement"]
    ink = PAL["ink"]

    # Contact shadow underneath plinth
    hline(img, 5, 27, 30, ink[0])
    hline(img, 4, 28, 29, ink[0])
    hline(img, 6, 27, 31, ink[1])

    # Square plinth in 3/4 view:
    # Top face: y=20..24, x=5..26 (beveled corners)
    for y in range(20, 25):
        x1, x2 = 5, 26
        if y == 20:
            x1, x2 = 6, 25
        hline(img, x1, x2, y, st[0])
        if y == 20:
            hline(img, x1 + 1, x2 - 1, y, st[0])
        elif y == 21:
            hline(img, x1 + 1, x2 - 1, y, st[5])
            hline(img, x1 + 2, 18, y, st[6])
        elif y in (22, 23):
            hline(img, x1 + 1, x2 - 1, y, st[4])
            hline(img, x1 + 1, 16, y, st[5])
        elif y == 24:
            hline(img, x1 + 1, x2 - 1, y, st[6])  # bright top-front bevel
            hline(img, 20, x2 - 1, y, st[5])

    # Front face of square plinth: y=25..29, x=5..26
    for y in range(25, 30):
        hline(img, 5, 26, y, st[0])
        if y < 29:
            for x in range(6, 26):
                if x < 10:
                    col = st[4]
                elif x < 20:
                    col = st[3]
                else:
                    col = st[2]
                if y == 28:
                    col = st[2] if x < 18 else st[1]
                put(img, x, y, col)
    # Carved stone cracks / masonry joints on plinth front
    vline(img, 12, 25, 28, st[1])
    put(img, 13, 26, st[4])
    vline(img, 20, 26, 28, st[1])
    hline(img, 7, 10, 26, st[5])

    # Flared violet skirt draped over front edge of bell & plinth top (y=18..27)
    # Drawn before lower bell overhang details or coordinated cleanly:
    # Bell sits on plinth top around center (15.5, 21.5).
    # Bell body carved from 3 bands of colored stone (mouth-down):
    # Top dome + Band 1 (Rose/Pink stone): y=7..12
    # Band 2 (Golden/Amber stone): y=13..16
    # Band 3 (Jade/Teal stone): y=17..21
    bell_rows = [
        (7, 12, 19, "top"),
        (8, 10, 21, "b1"),
        (9, 9, 22, "b1"),
        (10, 9, 22, "b1"),
        (11, 8, 23, "b1"),
        (12, 8, 23, "b1"),
        (13, 8, 23, "b2"),
        (14, 7, 24, "b2"),
        (15, 7, 24, "b2"),
        (16, 7, 24, "b2"),
        (17, 6, 25, "b3"),
        (18, 6, 25, "b3"),
        (19, 5, 26, "b3"),
    ]

    def shade_band(ramp, x, x1, x2, is_top_plane=False):
        span = max(1, x2 - x1)
        t = (x - x1) / span
        if is_top_plane:
            if t < 0.35:
                return ramp[5]
            elif t < 0.7:
                return ramp[4]
            else:
                return ramp[3]
        if t < 0.18:
            return ramp[3]
        elif t < 0.42:
            return ramp[5]
        elif t < 0.68:
            return ramp[4]
        elif t < 0.85:
            return ramp[2]
        else:
            return ramp[1]

    for y, x1, x2, band in bell_rows:
        if band in ("top", "b1"):
            ramp = pk
        elif band == "b2":
            ramp = yl
        else:
            ramp = tl
        put(img, x1, y, ramp[0])
        put(img, x2, y, ramp[0])
        for x in range(x1 + 1, x2):
            if y == 7:
                put(img, x, y, ramp[0])
            elif y in (8, 9) and x1 + 2 <= x <= x2 - 2:
                # 3/4 visible top plane of bell crown
                col = shade_band(ramp, x, x1, x2, is_top_plane=True)
                if y == 8 and 12 <= x <= 16:
                    col = ramp[5]
                put(img, x, y, col)
            else:
                col = shade_band(ramp, x, x1, x2, is_top_plane=False)
                # Curved band seam shadows (3/4 downward arc)
                arc_drop = 1 if 11 <= x <= 20 else 0
                if y == 12 + arc_drop and band in ("b1", "b2"):
                    col = pk[1] if x > 15 else pk[2]
                if y == 16 + arc_drop and band in ("b2", "b3"):
                    col = yl[1] if x > 15 else yl[2]
                put(img, x, y, col)

    # Extra 3/4 elliptical curvature on band transitions
    for x in range(11, 21):
        put(img, x, 13, pk[2] if x < 16 else pk[1])
        put(img, x, 14, yl[5] if x < 15 else (yl[4] if x < 18 else yl[3]))
        put(img, x, 17, yl[2] if x < 16 else yl[1])
        put(img, x, 18, tl[5] if x < 15 else (tl[4] if x < 18 else tl[3]))

    # Top crown elliptical rim highlight (clearly showing 3/4 top surface of bell)
    for x in range(11, 21):
        put(img, x, 10, pk[5] if x < 16 else pk[4])
    put(img, 12, 8, pk[5])
    put(img, 13, 8, pk[5])
    put(img, 14, 9, pk[5])

    # Flared violet skirt around the bell mouth & draping over the front edge of the plinth
    # Back/side flare on plinth top (y=19..22) + front drape hanging down over plinth front edge (y=21..27)
    skirt_rows = [
        (19, 5, 26),
        (20, 4, 27),
        (21, 4, 27),
        (22, 5, 26),
        (23, 7, 24),
        (24, 8, 23),
        (25, 8, 23),
        (26, 9, 22),
        (27, 11, 20),
    ]
    # Violet ramp using concrete + ink/rooftile accents? Let's use concrete (rich purple-violet grays) + ink/pavement/pink?
    # Actually concrete is ["#3a3452","#544c68","#706a80","#908a94"...], navy is deep indigo-violet,
    # Let's check palette for vivid violet: ink ["#1a1226","#2b203f","#3d2f52"] + concrete[0..2] + white[0..2] ["#6e6a84","#9490a4","#b4b0be"]!
    # Look at ink[0] #1a1226, ink[1] #2b203f, ink[2] #3d2f52, concrete[1] #544c68, white[0] #6e6a84, white[1] #9490a4, white[2] #b4b0be:
    # That forms a gorgeous 7-shade violet ramp!
    violet = [ink[0], ink[1], ink[2], PAL["concrete"][1], PAL["white"][0], PAL["white"][1], PAL["white"][2]]

    for y, x1, x2 in skirt_rows:
        for x in range(x1, x2 + 1):
            is_edge = (x == x1 or x == x2)
            if y == 19 and 7 <= x <= 24:
                # Top seam where violet skirt meets jade band
                put(img, x, y, violet[1] if x > 16 else violet[2])
                continue
            if is_edge or (y == 27) or (y == 26 and x in (9, 10, 21, 22)) or (y == 23 and x in (7, 24)) or (y == 22 and x in (5, 6, 25, 26)):
                put(img, x, y, violet[0])
            else:
                # Pleated flared violet folds
                t = (x - x1) / max(1, x2 - x1)
                pleat = ((x - 8) % 4)
                if t < 0.22:
                    base_idx = 4
                elif t < 0.52:
                    base_idx = 5
                elif t < 0.78:
                    base_idx = 3
                else:
                    base_idx = 2
                # Front edge bend highlight at y=22..23 where skirt folds over plinth front edge
                if y in (21, 22) and 8 <= x <= 21:
                    base_idx = min(6, base_idx + 1)
                if y >= 24:
                    # Vertical hang over front edge with scallop pleats
                    if pleat == 0:
                        base_idx = max(1, base_idx - 1)
                    elif pleat == 2 and x < 19:
                        base_idx = min(6, base_idx + 1)
                put(img, x, y, violet[base_idx])

    # Scalloped bottom trim details on front violet drape
    put(img, 10, 26, violet[0])
    put(img, 14, 27, violet[1])
    put(img, 15, 27, violet[0])
    put(img, 18, 27, violet[1])
    put(img, 21, 26, violet[0])
    # Gold trim dots along flared violet skirt hem
    for gx in (10, 13, 16, 19):
        put(img, gx, 25, gd[4] if gx < 16 else gd[3])

    # Chunky gold loop on top of the bell (y=1..9, x=11..20)
    # Base collar / boss on top center of bell (y=7..9, x=12..19)
    hline(img, 12, 19, 8, gd[0])
    hline(img, 13, 18, 8, gd[4])
    hline(img, 13, 16, 8, gd[5])
    hline(img, 12, 19, 9, gd[0])
    hline(img, 13, 18, 9, gd[3])
    put(img, 13, 9, gd[4])

    # Chunky ring loop (outer y=1..8, x=11..20, inner hole y=4..6, x=14..17)
    loop_outer = [
        (1, 13, 18),
        (2, 12, 19),
        (3, 11, 20),
        (4, 11, 20),
        (5, 11, 20),
        (6, 11, 20),
        (7, 12, 19),
    ]
    hole = {(x, y) for y in range(4, 7) for x in range(15, 17)}
    hole_outline = {
        (14, 4), (14, 5), (14, 6),
        (17, 4), (17, 5), (17, 6),
        (15, 3), (16, 3),
        (15, 7), (16, 7),
    }
    for y, x1, x2 in loop_outer:
        for x in range(x1, x2 + 1):
            if (x, y) in hole:
                continue
            if x == x1 or x == x2 or y == 1 or (y == 2 and x in (12, 19)) or (y == 7 and x in (12, 19)):
                put(img, x, y, gd[0])
            elif (x, y) in hole_outline:
                put(img, x, y, gd[1] if x >= 16 or y == 3 else gd[2])
            else:
                # Gold shading top-left light
                if y <= 3 and x <= 16:
                    put(img, x, y, gd[5])
                elif x <= 14 and y <= 6:
                    put(img, x, y, gd[4])
                elif x <= 17 and y <= 5:
                    put(img, x, y, gd[3])
                else:
                    put(img, x, y, gd[2])
    # Specular glint on top-left of chunky gold loop
    put(img, 13, 2, PAL["white"][6])
    put(img, 14, 2, gd[5])

    return img


def draw_roller_skate():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    nv = PAL["navy"]
    bl = PAL["blue"]
    wh = PAL["white"]
    gd = PAL["yellow"]
    st = PAL["steel"]
    ink = PAL["ink"]

    # Contact shadow under all four wheels
    hline(img, 3, 28, 30, ink[0])
    hline(img, 5, 27, 31, ink[1])
    hline(img, 4, 26, 29, ink[0])

    # Skate oriented facing forward-left in 3/4 top-down view:
    # Curled toe is on the left/front (x=2..12, lifted high up to y=9..21),
    # High ankle boot collar is on the right/back (x=14..28, y=2..21) with clearly visible elliptical 3/4 top opening (y=2..8),
    # Broad white tongue folds forward and down over the front laces (x=9..18, y=6..18),
    # Chassis/truck plate under sole (y=21..24),
    # Four gold wheels visible in 3/4 perspective:
    # Back-left (far front-side wheel peeking at x=3..8, y=23..28),
    # Back-right (far rear-side wheel peeking at x=16..20, y=23..28),
    # Front-near wheel (foreground front wheel at x=8..15, y=24..30),
    # Rear-near wheel (foreground rear wheel at x=19..26, y=24..30).

    def draw_gold_wheel(cx, cy, r_x, r_y, is_far=False):
        for y in range(cy - r_y - 1, cy + r_y + 2):
            for x in range(cx - r_x - 1, cx + r_x + 2):
                dx = (x - cx) / (r_x + 0.35)
                dy = (y - cy) / (r_y + 0.35)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    # Edge test
                    is_edge = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        ndx = (nx - cx) / (r_x + 0.35)
                        ndy = (ny - cy) / (r_y + 0.35)
                        if ndx * ndx + ndy * ndy > 1.0:
                            is_edge = True
                            break
                    if is_edge:
                        put(img, x, y, gd[0])
                    else:
                        if is_far:
                            col = gd[2] if (x <= cx and y <= cy) else gd[1]
                        else:
                            # 3/4 wheel thickness (left cylinder tread + right recessed hub face)
                            if x == cx and y == cy:
                                col = st[1]  # axle nut center
                            elif abs(x - cx) <= 1 and abs(y - cy) <= 1:
                                col = gd[2]
                            elif x < cx and y <= cy:
                                col = gd[5]
                            elif y < cy:
                                col = gd[4]
                            elif x < cx:
                                col = gd[3]
                            else:
                                col = gd[2]
                        put(img, x, y, col)

    # Far-side gold wheels first (behind chassis/front wheels)
    draw_gold_wheel(6, 25, 2, 2, is_far=True)
    draw_gold_wheel(17, 25, 2, 2, is_far=True)

    # Steel skate chassis / trucks under boot sole (y=21..25, x=6..27)
    hline(img, 7, 26, 22, st[0])
    hline(img, 8, 25, 23, st[3])
    hline(img, 18, 25, 23, st[2])
    hline(img, 9, 24, 24, st[1])
    # Axle struts
    fill_rect(img, 10, 24, 12, 26, st[2])
    fill_rect(img, 21, 24, 23, 26, st[2])

    # Oversized indigo boot + curled high-lifted toe (seven-league boot silhouette!)
    # Let's build the boot pixel mask carefully:
    boot_pts = set()

    # High ankle shaft & heel (x=14..28, y=3..21)
    for y in range(3, 22):
        if y == 3:
            x1, x2 = 16, 26
        elif y == 4:
            x1, x2 = 15, 27
        elif y <= 8:
            x1, x2 = 14, 28
        elif y <= 13:
            x1, x2 = 13, 28
        elif y <= 18:
            x1, x2 = 12, 28
        else:
            x1, x2 = 10, 27
        for x in range(x1, x2 + 1):
            boot_pts.add((x, y))

    # Vamp / instep bridge (x=7..16, y=13..21)
    for y in range(13, 22):
        x1 = 7 if y >= 15 else (9 if y == 14 else 11)
        for x in range(x1, 18):
            boot_pts.add((x, y))

    # Curled toe lifted high on the left!
    # Sweeps upward from (x=5..11, y=15..21) up to a spiral curl tip at (x=2..8, y=8..16)
    curl_rows = [
        (8, 4, 7),
        (9, 3, 8),
        (10, 2, 8),
        (11, 2, 7),
        (12, 2, 6),
        (13, 2, 7),
        (14, 2, 9),
        (15, 3, 10),
        (16, 3, 11),
        (17, 4, 12),
        (18, 5, 13),
        (19, 6, 13),
        (20, 8, 13),
    ]
    for y, x1, x2 in curl_rows:
        for x in range(x1, x2 + 1):
            boot_pts.add((x, y))
    # Carve inner curl notch at (x=7..8, y=11..13) so the spiral curl reads cleanly!
    for p in [(8, 11), (7, 12), (8, 12), (8, 13)]:
        boot_pts.discard(p)
    # Add cute curl tip point curling inward at (8, 10)
    boot_pts.add((8, 10))

    # Shade indigo boot (combining navy + blue for rich 6-shade indigo ramp)
    indigo = [nv[0], nv[1], nv[2], nv[3], bl[3], bl[4], bl[5]]

    for (x, y) in boot_pts:
        # Outline check
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in boot_pts:
                is_outline = True
                break
        if is_outline:
            put(img, x, y, indigo[0])
        else:
            # 3/4 shading: top-left lit, right heel darker
            if y <= 12 and x <= 7:
                # Top surface of curled toe
                col = indigo[5] if x <= 5 and y <= 11 else indigo[4]
            elif y <= 16 and x <= 10:
                col = indigo[4] if y <= 15 else indigo[3]
            elif x <= 18 and y <= 15:
                col = indigo[4]
            elif x <= 22:
                col = indigo[3]
            elif x <= 25:
                col = indigo[2]
            else:
                col = indigo[1]
            if y >= 19:
                col = indigo[2] if x < 20 else indigo[1]
            put(img, x, y, col)

    # Top plane of boot opening (3/4 view inside cuff, y=3..8, x=15..27)
    # Outer white/cream fleece cuff rim + dark interior opening
    cuff_outer = fill_ellipse_mask(21.0, 5.5, 6.5, 2.8)
    cuff_inner = fill_ellipse_mask(21.0, 5.5, 4.3, 1.5)
    for (x, y) in cuff_outer:
        is_edge = any((nx, ny) not in cuff_outer for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put(img, x, y, indigo[0])
        elif (x, y) in cuff_inner:
            # Inside dark boot opening
            put(img, x, y, nv[0] if y == 5 else nv[1])
        else:
            # Top plane of indigo collar cuff
            if y <= 5 and x <= 22:
                put(img, x, y, indigo[5])
            elif x <= 24:
                put(img, x, y, indigo[4])
            else:
                put(img, x, y, indigo[3])

    # Thick gold/wood sole welt following the bottom of the boot & curling up under the lifted toe!
    sole_pts = [
        (3, 15), (3, 16), (4, 17), (5, 18), (6, 19), (7, 20),
        (8, 21), (9, 21), (10, 21), (11, 21), (12, 21), (13, 21),
        (14, 21), (15, 21), (16, 21), (17, 21), (18, 21), (19, 21),
        (20, 21), (21, 21), (22, 21), (23, 21), (24, 21), (25, 21), (26, 21), (27, 21)
    ]
    for sx, sy in sole_pts:
        put(img, sx, sy, PAL["cedar"][4] if sx < 18 else PAL["cedar"][2])
        put(img, sx, sy + 1, PAL["cedar"][0])

    # Decorative seven-league gold wing/stitching motif on side of indigo ankle boot (x=20..26, y=11..16)
    put(img, 20, 14, gd[4])
    put(img, 21, 13, gd[5])
    put(img, 22, 13, gd[4])
    put(img, 23, 12, gd[5])
    put(img, 24, 12, gd[3])
    put(img, 25, 11, gd[4])
    put(img, 21, 15, gd[3])
    put(img, 22, 14, gd[4])
    put(img, 23, 14, gd[3])
    put(img, 24, 13, gd[2])

    # Front laces down the throat below the folded tongue (x=9..15, y=13..18)
    for ly in (14, 16, 18):
        hline(img, 9, 13, ly, wh[5])
        put(img, 8, ly, wh[0])
        put(img, 14, ly, gd[4])  # gold eyelets!
    hline(img, 10, 14, 15, indigo[1])
    hline(img, 9, 13, 17, indigo[1])

    # Broad white tongue folded forward over the front laces!
    # Top arch of tongue rises out of front of collar (y=5..8, x=11..18) and folds forward/down (y=8..15, x=9..17)
    tongue_pts = set()
    tongue_rows = [
        (5, 13, 18),
        (6, 11, 19),
        (7, 10, 19),
        (8, 10, 18),
        (9, 9, 17),
        (10, 9, 17),
        (11, 9, 16),
        (12, 9, 16),
        (13, 10, 15),
    ]
    for y, x1, x2 in tongue_rows:
        for x in range(x1, x2 + 1):
            tongue_pts.add((x, y))

    for (x, y) in tongue_pts:
        is_edge = any((nx, ny) not in tongue_pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put(img, x, y, wh[0])
        else:
            # Top fold plane (y=6..8) is brightest white; folded front flap (y=9..12) shows soft shading
            if y <= 8:
                col = wh[6] if x <= 16 else wh[5]
            elif y == 9:
                col = wh[5] if x <= 14 else wh[4]
            elif y <= 11:
                col = wh[5] if x <= 12 else wh[3]
            else:
                col = wh[4] if x <= 12 else wh[2]
            put(img, x, y, col)
    # Crease line under the top fold to show it folding over
    put(img, 16, 8, wh[2])
    put(img, 17, 7, wh[2])

    # Curl toe highlight
    put(img, 4, 9, indigo[6])
    put(img, 5, 9, indigo[6])
    put(img, 3, 10, indigo[6])
    put(img, 3, 11, indigo[5])

    # Near-side oversized gold wheels (drawn last in foreground)
    draw_gold_wheel(11, 26, 3, 3, is_far=False)
    draw_gold_wheel(22, 26, 3, 3, is_far=False)

    # Extra crisp specular highlights on near gold wheels
    put(img, 10, 24, PAL["white"][6])
    put(img, 21, 24, PAL["white"][6])

    return img


def draw_moon_slice_book_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    br = PAL["yellow"]   # deep rich brass ramp
    ch = PAL["cha"]      # warm dark bronze-brass shadow accents
    bl = PAL["blue"]     # flat blue foot
    pg = PAL["cream"]    # pale page blocks
    ink = PAL["ink"]

    # Contact shadow under flat blue foot
    hline(img, 6, 26, 30, ink[0])
    hline(img, 8, 25, 31, ink[1])
    hline(img, 5, 27, 29, ink[0])

    # 1. Flat blue foot in 3/4 view (y=25..29, x=6..25)
    # Top visible bevel/ledge of flat blue foot (y=25..27) + front edge thickness (y=28..29)
    foot_rows = [
        (25, 8, 23),
        (26, 6, 25),
        (27, 6, 25),
        (28, 6, 25),
        (29, 7, 24),
    ]
    foot_pts = {(x, y) for y, x1, x2 in foot_rows for x in range(x1, x2 + 1)}
    for (x, y) in foot_pts:
        is_edge = any((nx, ny) not in foot_pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put(img, x, y, bl[0])
        else:
            if y == 26:
                col = bl[5] if x < 15 else bl[4]
            elif y == 27:
                col = bl[4] if x < 17 else bl[3]
            else:
                col = bl[3] if x < 14 else (bl[2] if x < 20 else bl[1])
            put(img, x, y, col)

    # 2. Deep brass crescent basket (3/4 top-down view!)
    # A deep crescent basket has a front crescent wall AND a back crescent wall separated in Y (depth ~5px),
    # joined at the two upturned horns on left (x=2..7, y=7..14) and right (x=24..29, y=7..14),
    # creating a deep open trough/cradle in 3/4 perspective where the three thick books sit wedged upright!

    # Back wall of the brass crescent trough (behind the books, visible around horns and inner rim, y=7..18)
    def crescent_front_y_top(x):
        # U-shaped upper rim of front crescent wall: horns high at x=3 and x=28 (y=9), middle dips to y=18 at x=15.5
        dx = (x - 15.5) / 12.5
        return int(round(18.5 - 9.5 * (dx * dx)))

    def crescent_front_y_bot(x):
        # Bottom belly curve of crescent resting on blue foot at y=26
        dx = (x - 15.5) / 13.5
        return int(round(26.2 - 12.5 * (dx * dx)))

    def crescent_back_y_top(x):
        # Back rim sits ~4-5px higher (further back in 3/4 view) and meets horns at x=3, 28
        dx = (x - 15.5) / 12.5
        return int(round(14.0 - 5.2 * (dx * dx)))

    # Draw back interior wall of brass crescent first (visible between horns and behind/around books)
    back_pts = set()
    for x in range(3, 29):
        yt = crescent_back_y_top(x)
        yb = crescent_front_y_top(x) + 2
        for y in range(yt, yb + 1):
            back_pts.add((x, y))

    for (x, y) in back_pts:
        yt = crescent_back_y_top(x)
        if y == yt or x in (3, 28):
            put(img, x, y, br[0])
        elif y == yt + 1:
            # Top rim of back brass wall
            put(img, x, y, br[4] if x < 16 else br[3])
        else:
            # Deep shaded interior of brass basket
            put(img, x, y, ch[2] if x < 16 else br[1])

    # 3. Three thick books wedged upright between the crescent's horns, pale page blocks facing forward!
    # In 3/4 top-down view, for each upright book we clearly see:
    # - The TOP PLANE of the book (top edges of covers + top pale page block receding back-to-front, ~4-5px tall)
    # - The FRONT FACE showing the thick pale page block framed on left & right by the thick colored cover boards!
    # Left book (crimson/red cover, tilted slightly left against left horn): x=7..12, y=6..20
    # Middle book (emerald/green cover, tallest upright center): x=12..19, y=4..21
    # Right book (royal purple/rooftile or teal/navy cover - let's use brick/maple orplum/pink or foliage):
    # Let's make the 3 covers super distinct against brass & blue:
    # Book 1 (Left): Crimson Red (PAL["red"])
    # Book 2 (Center): Forest Emerald (PAL["green"])
    # Book 3 (Right): Royal Plum/Amethyst (PAL["pink"])

    def draw_upright_book(x1, x2, y_top, y_front_start, y_bot, cov_ramp):
        # Outline box
        fill_rect(img, x1, y_top, x2, y_bot, cov_ramp[0])

        # Top plane (y = y_top+1 .. y_front_start-1):
        # Shows U-shaped cover boards wrapping back & sides, and pale page block top surface inside!
        # Back spine/cover across y_top+1, left board at x1+1, right board at x2-1, pale pages in center
        hline(img, x1 + 1, x2 - 1, y_top + 1, cov_ramp[4])
        put(img, x1 + 1, y_top + 1, cov_ramp[5])
        for y in range(y_top + 2, y_front_start):
            put(img, x1 + 1, y, cov_ramp[4])
            put(img, x2 - 1, y, cov_ramp[3])
            # Pale page block top plane!
            for px in range(x1 + 2, x2 - 1):
                col = pg[6] if px < (x1 + x2) // 2 else pg[5]
                if y == y_front_start - 1:
                    col = pg[6]  # bright front-top page corner highlight
                put(img, px, y, col)

        # Horizontal division/shadow slightly delineating top page plane from front page block
        for y in range(y_front_start, y_bot):
            # Left cover board front edge
            put(img, x1 + 1, y, cov_ramp[3] if y < y_front_start + 5 else cov_ramp[2])
            # Right cover board front edge
            put(img, x2 - 1, y, cov_ramp[2] if y < y_front_start + 5 else cov_ramp[1])
            # Thick pale page block facing forward!
            for px in range(x1 + 2, x2 - 1):
                # Subtle vertical page riffling lines
                if px == x1 + 2:
                    col = pg[5]
                elif px == x2 - 2:
                    col = pg[3]
                elif (y + px) % 3 == 0:
                    col = pg[3]
                else:
                    col = pg[4]
                put(img, px, y, col)

        # Bookmark ribbon peeking out from front pages!
        mid_x = (x1 + x2) // 2
        put(img, mid_x, y_front_start + 1, PAL["yellow"][4])
        put(img, mid_x, y_front_start + 2, PAL["yellow"][3])

    # Draw left and right books first, then center book slightly proud in front
    draw_upright_book(6, 12, 6, 10, 20, PAL["red"])
    draw_upright_book(19, 25, 6, 10, 20, PAL["pink"])
    draw_upright_book(12, 19, 4, 9, 21, PAL["green"])

    # 4. Front wall & upturned horns of the deep brass crescent basket (wrapping in front of books!)
    front_pts = set()
    for x in range(2, 30):
        if x in (2, 29):
            # Horn outer tips
            for y in range(9, 14):
                front_pts.add((x, y))
        else:
            yt = crescent_front_y_top(x)
            yb = crescent_front_y_bot(x)
            if yb >= yt:
                for y in range(yt, yb + 1):
                    front_pts.add((x, y))

    # Add sculpted horn finials at top of left horn (x=2..5, y=6..10) and right horn (x=26..29, y=6..10)
    for hx, hy in [
        (3, 6), (4, 6), (2, 7), (3, 7), (4, 7), (5, 7), (2, 8), (3, 8), (4, 8), (5, 8),
        (27, 6), (28, 6), (26, 7), (27, 7), (28, 7), (29, 7), (26, 8), (27, 8), (28, 8), (29, 8)
    ]:
        front_pts.add((hx, hy))

    for (x, y) in front_pts:
        is_edge = any((nx, ny) not in front_pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        yt = crescent_front_y_top(max(3, min(28, x)))
        yb = crescent_front_y_bot(max(3, min(28, x)))
        if is_edge:
            put(img, x, y, br[0])
        else:
            # Top thick rim bevel of front crescent wall (3/4 top plane of brass rim!)
            if y <= yt + 1 or y <= 8:
                col = br[5] if x < 18 else br[4]
            else:
                # Curved brass belly shading (top-left light, right/bottom warm darker brass)
                v_ratio = (y - yt) / max(1, yb - yt)
                h_ratio = (x - 2) / 27.0
                shade = 0.55 * h_ratio + 0.45 * v_ratio
                if shade < 0.28:
                    col = br[5]
                elif shade < 0.48:
                    col = br[4]
                elif shade < 0.68:
                    col = br[3]
                elif shade < 0.84:
                    col = br[2]
                else:
                    col = br[1]

                # Hammered / ribbed brass basket weave texture on crescent belly
                if y >= yt + 2 and y <= yb - 2 and (x + y) % 4 == 0 and 8 <= x <= 23:
                    col = br[2] if col in (br[3], br[4]) else (br[3] if col == br[5] else br[1])
            put(img, x, y, col)

    # Specular glints on brass horns and front rim
    put(img, 3, 7, PAL["white"][6])
    put(img, 4, 8, br[5])
    put(img, 10, 17, br[5])
    put(img, 11, 18, br[5])
    put(img, 27, 7, br[4])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-rainbow-handbell-statue": draw_handbell_statue(),
        "fa-seven-league-roller-skate": draw_roller_skate(),
        "fa-moon-slice-book-bin": draw_moon_slice_book_bin(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()