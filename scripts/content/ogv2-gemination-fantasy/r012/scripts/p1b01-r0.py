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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            put(img, x, y, color)


def line_px(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        put(img, x, y, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def validate_image(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: color {(r,g,b)} at ({x},{y}) not in palette")


def draw_waterskin():
    """
    fa-camp-water-skin: 32x16 px.
    A bulging russet waterskin rests on its flat belly, with a short plugged neck
    angled upward and a pale stitched seam following the near edge.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Ramps:
    # Russet leather: brick (dark wine-russet to warm russet highlight) + floorwood accents
    russet = P["brick"]      # 0..6: #2e1830 .. #dc9c74
    cork = P["cedar"]        # 0..6: wooden/cork plug
    stitch = P["cream"]      # 0..6: pale stitched seam
    cord = P["straw"]        # neck binding cord
    shadow = P["ink"][0]     # #1a1226 contact shadow
    shadow2 = P["asphalt"][0]

    # Contact shadow under flat belly (y=14..15)
    hline(img, 5, 25, 15, shadow)
    hline(img, 3, 27, 14, shadow2)

    # Pouch silhouette bounds per column x=2..25 (bulging teardrop/kidney resting on flat belly)
    # Left end is wide rounded rump (x=2..17), tapering right (x=18..25) into angled neck (x=24..29)
    col_bounds = {
        2: (7, 12),
        3: (5, 13),
        4: (4, 13),
        5: (3, 14),
        6: (2, 14),
        7: (2, 14),
        8: (2, 14),
        9: (2, 14),
        10: (2, 14),
        11: (2, 14),
        12: (2, 14),
        13: (2, 14),
        14: (2, 14),
        15: (3, 14),
        16: (3, 14),
        17: (3, 14),
        18: (4, 14),
        19: (4, 13),
        20: (5, 13),
        21: (5, 13),
        22: (5, 12),
        23: (5, 12),
        24: (4, 11),
        25: (4, 10),
    }

    # Fill leather body with 3/4 top-down volume:
    # Top plane (upper ~38% of height) catches top-left light;
    # Near seam divides top plane from front/lower belly face (y around 8..9)
    for x, (yt, yb) in col_bounds.items():
        for y in range(yt, yb + 1):
            # Outline on outer boundary
            is_top = (y == yt)
            is_bot = (y == yb)
            is_left = (x == 2) or (x - 1 in col_bounds and (y < col_bounds[x - 1][0] or y > col_bounds[x - 1][1]))
            is_right = (x == 25 and y > 9)
            if is_top or is_bot or is_left or is_right:
                put(img, x, y, russet[0])
                continue

            # Interior shading: top plane vs front face below the near-edge welt/seam
            # Seam path curves gently across front-near edge around y = 8..10
            seam_y = 9 if x < 17 else (8 if x < 22 else 7)

            if y < seam_y:
                # Top bulging plane (lit from top-left)
                dist_top = y - yt
                if dist_top == 1 and 5 <= x <= 15:
                    c = russet[5]
                elif dist_top <= 2 and 4 <= x <= 18:
                    c = russet[4]
                elif x <= 19:
                    c = russet[3]
                else:
                    c = russet[2]
            elif y == seam_y:
                # Welt ridge groove right along the near edge
                c = russet[1]
            else:
                # Front/lower belly face below the near seam (darker, rounded underbelly)
                if y == yb - 1:
                    c = russet[1]
                elif y == seam_y + 1 and x <= 16:
                    c = russet[3]
                else:
                    c = russet[2]
            put(img, x, y, c)

    # Specular sheen & leather grain creases on bulging top-left dome
    hline(img, 7, 12, 4, russet[6])
    put(img, 6, 5, russet[5])
    put(img, 13, 4, russet[5])
    put(img, 14, 5, russet[5])
    # Subtle leather stretch creases radiating from neck
    put(img, 18, 6, russet[2])
    put(img, 19, 6, russet[2])
    put(img, 16, 7, russet[2])
    put(img, 20, 7, russet[1])

    # Left tail / knotted leather tab at rump (x=1..2, y=8..10)
    put(img, 1, 8, russet[0])
    put(img, 1, 9, russet[2])
    put(img, 1, 10, russet[0])
    put(img, 2, 9, russet[3])

    # Pale stitched seam following the near edge (clear alternating cream stitches on dark welt)
    # Runs along the near bulge from left rump (x=4) to neck base (x=23)
    seam_pts = [
        (4, 9), (5, 9), (6, 10), (7, 10), (8, 10), (9, 10), (10, 10),
        (11, 10), (12, 10), (13, 10), (14, 10), (15, 10), (16, 9),
        (17, 9), (18, 9), (19, 9), (20, 8), (21, 8), (22, 8), (23, 7),
    ]
    # Dark leather welt lip around stitches so pale thread pops cleanly at 1x
    for idx, (sx, sy) in enumerate(seam_pts):
        put(img, sx, sy + 1, russet[1])
        if idx % 2 == 0:
            # Bright pale stitch dash
            col = stitch[5] if sx < 16 else stitch[4]
            put(img, sx, sy, col)
        else:
            # Stitch hole / recessed leather between stitches
            put(img, sx, sy, russet[0])

    # Short leather neck angled upward-right (x=23..27, y=2..8)
    # Leather collar / throat flaring out slightly
    neck_pixels = [
        (23, 4, russet[0]), (23, 5, russet[3]), (23, 6, russet[2]),
        (24, 3, russet[0]), (24, 4, russet[4]), (24, 5, russet[3]), (24, 6, russet[2]), (24, 7, russet[1]), (24, 8, russet[0]),
        (25, 2, russet[0]), (25, 3, russet[4]), (25, 4, russet[3]), (25, 5, russet[2]), (25, 6, russet[1]), (25, 7, russet[0]),
        (26, 2, russet[0]), (26, 3, russet[3]), (26, 4, russet[2]), (26, 5, russet[1]), (26, 6, russet[0]),
        (27, 3, russet[0]), (27, 4, russet[1]), (27, 5, russet[0]),
    ]
    for nx, ny, nc in neck_pixels:
        put(img, nx, ny, nc)

    # Tightly lashed cord / twine binding around neck throat (diagonal wrap)
    put(img, 23, 4, cord[0])
    put(img, 24, 4, cord[4])
    put(img, 24, 5, cord[3])
    put(img, 25, 5, cord[2])
    put(img, 25, 6, cord[1])
    put(img, 26, 6, cord[0])
    # Tiny cord tail / carrying loop hint at neck underside
    put(img, 25, 8, cord[1])
    put(img, 26, 8, cord[0])

    # Wooden/cork stopper plug angled upward out of neck mouth (x=26..30, y=1..5)
    plug_pixels = [
        # Outline of plug
        (27, 1, cork[0]), (28, 1, cork[0]), (29, 1, cork[0]),
        (26, 2, cork[0]), (30, 2, cork[0]),
        (30, 3, cork[0]), (30, 4, cork[0]),
        (28, 5, cork[0]), (29, 5, cork[0]),
        # Top-left lit face of cork plug
        (27, 2, cork[5]), (28, 2, cork[6]), (29, 2, cork[5]),
        # Mid/side of plug
        (27, 3, cork[4]), (28, 3, cork[4]), (29, 3, cork[3]),
        (28, 4, cork[2]), (29, 4, cork[2]),
    ]
    for px, py, pc in plug_pixels:
        put(img, px, py, pc)

    return img


def draw_camp_stool():
    """
    fa-felt-camp-stool: 32x32 px.
    A square mustard felt seat sags slightly between dark wooden rails,
    leaving the crossed front legs and their round brass pivot clearly exposed.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    dwood = P["darkwood"]    # 0..5: dark wooden rails & crossed legs
    wood = P["wood"]         # extra warm dark wood highlight if needed
    felt = P["yellow"]       # 0..5: mustard felt seat (#4a3020 .. #f8eca0)
    straw = P["straw"]       # muted felt fold shadow tones
    brass = P["orange"]      # 0..5: warm golden-brass pivot + highlight from yellow
    shadow = P["ink"][0]
    shadow2 = P["asphalt"][0]

    # 1. Contact shadows under the four leg feet + soft ground shadow bar
    # Back feet land around y=24 (x=7..9 and x=22..24); front feet land around y=29 (x=5..8 and x=23..26)
    hline(img, 7, 24, 25, shadow2)
    hline(img, 6, 10, 25, shadow)
    hline(img, 21, 25, 25, shadow)

    hline(img, 6, 25, 29, shadow2)
    hline(img, 4, 9, 30, shadow)
    hline(img, 22, 27, 30, shadow)
    hline(img, 9, 22, 28, shadow2)

    # 2. Back X-legs (drawn first, darker so front X-legs read clearly in front)
    # Back legs attach between left/right rails at back-ish depth (top ~y=10, feet ~y=24)
    # Back leg A: top-left (8, 11) -> bottom-right (23, 24)
    # Back leg B: top-right (23, 11) -> bottom-left (8, 24)
    for step in range(32):
        t = step / 31.0
        xa = int(round(8 + t * (23 - 8)))
        ya = int(round(11 + t * (24 - 11)))
        rect(img, xa - 1, ya, xa + 1, ya + 1, dwood[0])
        put(img, xa, ya, dwood[1])

    for step in range(32):
        t = step / 31.0
        xb = int(round(23 + t * (8 - 23)))
        yb = int(round(11 + t * (24 - 11)))
        rect(img, xb - 1, yb, xb + 1, yb + 1, dwood[0])
        put(img, xb, yb, dwood[2])

    # Small dark rear pivot hint on back X
    put(img, 15, 17, brass[1])
    put(img, 16, 17, brass[0])

    # Rear wooden cross-spreader bar between back legs at bottom (optional structural bar or top stretcher)
    # Let's keep space under seat clean so the front crossed legs & round brass pivot stand out unmistakably!

    # 3. Upper seat assembly in strict 3/4 top-down perspective:
    # Left & right dark wooden rails run front-to-back (slightly foreshortened trapezoid):
    # Back edge of seat at y=3..4 (x=6..25), Front edge of seat at y=12..14 (x=3..28).
    # Top plane of seat spans y=3..13 (11 px tall, ~38% of total 28px stool height).

    # First, draw the mustard felt seat slung between the left and right dark wooden rails,
    # with a gentle downward sag (+1 to +2 px dip toward center x=15..16).
    for x in range(6, 26):
        # Normalized distance from center (-1.0 .. +1.0)
        nx = (x - 15.5) / 9.5
        # Sag curve: deeper in middle (2 px sag at center, 0 at rails)
        sag = int(round(2.0 * (1.0 - nx * nx)))

        y_back = 3 + (1 if abs(nx) < 0.65 else 0) + (1 if abs(nx) < 0.28 else 0)
        y_front = 11 + sag

        # Outline back edge of felt
        put(img, x, y_back, felt[0])

        # Top surface of mustard felt (y_back+1 .. y_front)
        for y in range(y_back + 1, y_front + 1):
            # Shading: top-left lit, gentle concave hammock shadow in center-right trough,
            # bright highlight along left rise and front-left lip
            if nx < -0.45:
                # Left slope sloping down-right (faces top-left light directly!)
                c = felt[4] if y < y_front else felt[5]
            elif nx < 0.15:
                # Center-left trough of sag
                c = felt[3] if y < y_front - 1 else felt[4]
            elif nx < 0.60:
                # Center-right trough (shaded bowl of sag)
                c = felt[2] if y > y_back + 2 else felt[3]
            else:
                # Right slope rising up toward right rail (catches some top light, shaded near rail crease)
                c = felt[3] if nx < 0.85 else felt[2]

            # Subtle woven wool/felt texture fleck
            if (x + y) % 5 == 0 and -0.3 < nx < 0.5 and y_back + 2 <= y <= y_front - 1:
                c = straw[3] if c == felt[2] else felt[3]

            put(img, x, y, c)

        # Thick front felt edge / rolled hem hanging slightly at the front lip (2-3 px thick front edge)
        # Shows thickness of heavy camp felt + stitched hem
        put(img, x, y_front, felt[4] if nx < 0.2 else felt[3])
        put(img, x, y_front + 1, felt[2] if nx < 0.1 else felt[1])
        put(img, x, y_front + 2, felt[0])
        # Subtle stitch dots along front felt hem
        if x % 2 == 0 and 8 <= x <= 23:
            put(img, x, y_front + 1, felt[3] if nx < 0.3 else felt[2])

    # Crease shadows right where felt tucks around/into the wooden side rails
    for y in range(4, 12):
        put(img, 7, y, felt[1])
        put(img, 24, y, felt[0])

    # 4. Left & Right Dark Wooden Side Rails (thick cylindrical/rounded bars in 3/4 view)
    # Left rail angles slightly outward from back-left (x=5..7, y=2..4) to front-left (x=3..6, y=12..15)
    for dy in range(0, 12):
        y = 3 + dy
        # Rail shifts left by ~2px from back to front for 3/4 perspective
        shift = dy // 4
        rx0 = 5 - shift
        rx1 = 7 - shift
        put(img, rx0 - 1, y, dwood[0])  # outer dark outline
        put(img, rx0, y, dwood[4])      # lit top-left wood face
        put(img, rx0 + 1, y, dwood[3])  # mid top wood face
        put(img, rx1, y, dwood[1])      # inner edge next to felt
        # Felt wrap sleeve texture / tacks over rail middle (y=5..10)
        if dy in (0, 11):
            hline(img, rx0 - 1, rx1, y, dwood[0])

    # Front end-cap of Left Rail (x=2..5, y=13..16) showing dark wood end grain & brass pin
    rect(img, 2, 13, 5, 16, dwood[0])
    rect(img, 3, 14, 4, 15, dwood[3])
    put(img, 3, 14, dwood[5])
    put(img, 4, 15, brass[3])  # tiny brass dowel/tack on rail end

    # Right rail angles slightly outward from back-right (x=24..26, y=3) to front-right (x=26..29, y=14)
    for dy in range(0, 12):
        y = 3 + dy
        shift = dy // 4
        rx0 = 24 + shift
        rx1 = 26 + shift
        put(img, rx0, y, dwood[0])      # inner crease outline
        put(img, rx0 + 1, y, dwood[4])  # top highlight
        put(img, rx1, y, dwood[2])      # right side shaded
        put(img, rx1 + 1, y, dwood[0])  # outer outline
        if dy in (0, 11):
            hline(img, rx0, rx1 + 1, y, dwood[0])

    # Front end-cap of Right Rail (x=26..29, y=13..16)
    rect(img, 26, 13, 29, 16, dwood[0])
    rect(img, 27, 14, 28, 15, dwood[2])
    put(img, 27, 14, dwood[4])
    put(img, 28, 15, brass[2])

    # 5. Front Crossed Wooden Legs (clearly exposed below the sagging felt front edge!)
    # Front-back leg (underneath at the X): top-right rail underside (25, 15) -> bottom-left foot (6, 29)
    # Front-most leg (overlapping in front at the X): top-left rail underside (6, 15) -> bottom-right foot (25, 29)

    def draw_thick_leg(x0, y0, x1, y1, is_front_overlap):
        steps = 40
        pts = []
        for s in range(steps + 1):
            t = s / steps
            px = int(round(x0 + t * (x1 - x0)))
            py = int(round(y0 + t * (y1 - y0)))
            if not pts or pts[-1] != (px, py):
                pts.append((px, py))

        # First pass: darkwood[0] outline (width ~4px)
        for px, py in pts:
            rect(img, px - 2, py - 1, px + 1, py + 1, dwood[0])

        # Second pass: 3-shade wood volume inside the leg bar
        for px, py in pts:
            if is_front_overlap:
                # Slopes down-right: top-right edge catches top-left light
                put(img, px - 1, py - 1, dwood[5])
                put(img, px, py - 1, dwood[4])
                put(img, px - 1, py, dwood[3])
                put(img, px, py, dwood[2])
            else:
                # Slopes down-left: upper-left face catches light, slightly darker behind overlap
                put(img, px - 1, py - 1, dwood[4])
                put(img, px, py - 1, dwood[3])
                put(img, px - 1, py, dwood[2])
                put(img, px, py, dwood[1])

    # Draw inner of the two front legs first (top-right -> bottom-left)
    draw_thick_leg(25, 16, 6, 28, is_front_overlap=False)
    # Draw outer front leg crossing over it (top-left -> bottom-right)
    draw_thick_leg(6, 16, 25, 28, is_front_overlap=True)

    # Clean up Squared Foot Tips on both front legs so they plant solidly on the ground
    # Left front foot (x=4..8, y=27..29)
    rect(img, 4, 27, 7, 29, dwood[0])
    put(img, 5, 27, dwood[4])
    put(img, 6, 27, dwood[3])
    put(img, 5, 28, dwood[3])
    put(img, 6, 28, dwood[2])

    # Right front foot (x=24..27, y=27..29)
    rect(img, 24, 27, 27, 29, dwood[0])
    put(img, 25, 27, dwood[4])
    put(img, 26, 27, dwood[3])
    put(img, 25, 28, dwood[2])
    put(img, 26, 28, dwood[1])

    # Crisp dark separation shadow at the X intersection around (15..16, 22)
    put(img, 13, 23, dwood[0])
    put(img, 18, 21, dwood[0])

    # 6. Round Brass Pivot Hardware at the center of the front crossed legs (center ~(15.5, 22))
    # 4x4 round brass rivet/washer with dark outline, gleaming gold-brass highlight on top-left
    # Outer dark brass/wood ring (radius ~2.5)
    pivot_ring = [
        (15, 20), (16, 20),
        (14, 21), (17, 21),
        (14, 22), (17, 22),
        (14, 23), (17, 23),
        (15, 24), (16, 24),
    ]
    for px, py in pivot_ring:
        put(img, px, py, brass[0])

    # Inner round brass boss (2x3 / circular disc)
    put(img, 15, 21, felt[5])   # bright specular brass glint (#f8eca0)
    put(img, 16, 21, brass[4])  # warm gold (#e8a448)
    put(img, 15, 22, brass[4])  # warm brass center
    put(img, 16, 22, brass[3])  # deeper brass (#d07a2c)
    put(img, 15, 23, brass[2])  # lower brass shade (#a85420)
    put(img, 16, 23, brass[1])  # bottom-right shadow (#783420)

    # Re-enforce front felt hem overlap at y=14..15 so rails/seat cleanly overhang top of legs
    for x in range(9, 23):
        nx = (x - 15.5) / 9.5
        sag = int(round(2.0 * (1.0 - nx * nx)))
        yf = 11 + sag
        put(img, x, yf + 2, felt[0])

    return img


def draw_biscuit_tin():
    """
    fa-camp-biscuit-tin: 32x16 px.
    A shallow blue tin holds two rows of thick square biscuits,
    with its bright metal lid slid halfway underneath and projecting beyond the right side.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    blue = P["blue"]         # 0..5: enameled blue tin (#101a40 .. #a0c0e0)
    metal = P["steel"]       # 0..6: bright tinplate metal lid & inner rim (#1c1c2c .. #cdd2d0)
    shine = P["coolwhite"]   # 0..5: extra bright specular metal sheen (#eef2f2)
    bisc = P["cedar"]        # 0..6: golden-baked thick square biscuits
    crumb = P["cream"]       # 0..6: pale biscuit top highlights
    shadow = P["ink"][0]
    shadow2 = P["asphalt"][0]

    # Layout in 32x16 canvas:
    # - Blue tin box occupies x=1..22, y=1..13:
    #     - Open top plane (interior holding two rows of square biscuits): x=1..22, y=1..8 (8px tall)
    #     - Shallow front blue enamel wall: x=1..22, y=9..13 (5px tall -> top plane is ~60%/45% with rim)
    #       Wait: rule 1 says top plane is clearly visible (about 25-45% of object's height) above a front face!
    #       Let's tune proportions carefully:
    #       Total height = 14 px (y=1..14).
    #       Top plane (rim + visible biscuit rows) = y=1..6 (6 px -> 43% of 14px height!).
    #       Front face of shallow tin + slid lid underneath = y=7..14 (8 px).
    #       Let's check biscuit readability in y=1..7:
    #       If top plane is y=1..7 (7px, ~46% of 15px object height y=1..15), we have room for:
    #         y=1: back tin rim
    #         y=2..4: back row of thick square biscuits (protruding slightly above back rim!)
    #         y=5..7: front row of thick square biscuits
    #         y=8: front bright tin rim
    #         y=9..13: blue tin front face (5px tall, rich enameled blue with embossed panel/stripe)
    #         y=13..14: bright metal lid slid halfway underneath (x=11..30) and projecting beyond right side (x=23..30, y=5..14)!

    # 1. Contact shadows on ground (y=14..15)
    # Under left half of blue tin (resting directly on ground/table, slightly tilted/supported)
    hline(img, 2, 22, 14, shadow)
    hline(img, 3, 12, 15, shadow2)
    # Under the bright metal lid slid halfway underneath (x=11..30)
    hline(img, 11, 30, 15, shadow)

    # 2. Bright Metal Lid slid halfway underneath (x=11..30) and projecting beyond the right side (x=22..30)
    # In 3/4 top-down view, the flat rectangular metal lid lies flat under the right half of the tin:
    # - Back edge of lid is visible to the right of the tin at y=5 (x=22..30)
    # - Top flat metal surface of projecting lid: x=23..29, y=6..11
    # - Rolled bright metal front/right flange of lid:
    #     Under the tin's right half: x=11..22, y=13..14 (sticking out from right under the tin!)
    #     Projecting right portion front lip: x=23..30, y=12..14

    # Draw projecting right part of lid (x=22..30, y=5..14)
    # Outline of lid
    hline(img, 22, 30, 5, metal[0])    # back outline
    vline(img, 30, 5, 14, metal[0])    # right outline
    hline(img, 11, 30, 14, metal[0])    # bottom outline spanning from halfway under tin (x=11) to right tip (x=30)
    put(img, 11, 13, metal[0])         # left stop of lid halfway under the tin

    # Fill flat top surface of projecting metal lid (x=23..29, y=6..11)
    for y in range(6, 12):
        for x in range(23, 30):
            # Diagonal metallic sheen streaks (bright silver/steel)
            d = (x - 23) + (y - 6)
            if d in (2, 3, 4):
                c = shine[5]
            elif d in (1, 5):
                c = metal[6]
            elif d in (6, 7):
                c = metal[5]
            else:
                c = metal[4]
            put(img, x, y, c)

    # Lid recessed inner tray lip / stamped bevel on projecting lid top (gives unmistakable tin-lid character)
    hline(img, 23, 28, 6, metal[3])
    vline(img, 28, 6, 10, metal[3])
    hline(img, 23, 28, 11, shine[5])  # bright top front crease of lid rim

    # Shadow cast onto the projecting metal lid by the blue tin wall directly to its left (x=23..24)
    vline(img, 23, 6, 12, metal[1])
    vline(img, 24, 7, 12, metal[2])

    # Front rolled metal edge of the lid (y=12..13 on right x=23..29, and y=13 under tin x=12..22)
    for x in range(23, 30):
        put(img, x, 12, shine[4] if x < 28 else metal[5])
        put(img, x, 13, metal[4] if x < 27 else metal[3])
    # Halfway-underneath front edge of lid peeking out below the blue tin's right half (x=12..22, y=13)
    for x in range(12, 23):
        # Shaded slightly by tin overhang on y=13, with bright metallic gleam
        put(img, x, 13, metal[5] if x % 3 != 0 else metal[6])
    put(img, 12, 13, metal[3])

    # 3. Shallow Blue Tin Body (x=1..22, y=2..13)
    # Outer dark-blue outline of tin box
    hline(img, 2, 21, 1, blue[0])     # back rim top outline
    vline(img, 1, 2, 12, blue[0])     # left vertical wall outline
    vline(img, 22, 2, 12, blue[0])    # right vertical wall outline
    hline(img, 2, 21, 13, blue[0])    # bottom edge of blue tin (sits right on lid at x=11..22!)
    put(img, 1, 13, blue[0])

    # Dark interior cavity of tin (x=2..21, y=2..7) before placing biscuits
    rect(img, 2, 2, 21, 7, blue[0])
    # Inner steel/tin lining visible along left & right inside walls
    vline(img, 2, 2, 7, metal[2])
    vline(img, 21, 2, 7, metal[1])

    # 4. Two Rows of Thick Square Biscuits packed inside the open tin (x=3..20, y=1..7)
    # 4 square biscuits per row (each 4px wide: x=3..6, 7..10, 12..15, 16..19 -> or tight 4 biscuits across 18px:
    # columns: [3..6], [8..11], [12..15], [17..20] -> wait: 3..6 (4px), 7..10 (4px), 11..14 (4px), 16..19 (4px)?
    # Let's check 4 equal columns in x=3..20 (18px total):
    # Biscuit 1: x=3..6 (4px), gap/crease at x=7? No, 4*4 = 16px + 3 creases = 19px (x=2..20 = 19px!).
    # Let's use x=2..20 (19px):
    # Biscuits at x=[2..5], [7..10], [12..15], [17..20] with 1px dark separator shadow at x=6, 11, 16!
    # That makes FOUR unmistakably square, chunky biscuits in EACH of the TWO rows (2x4 grid)!

    biscuit_cols = [(2, 5), (7, 10), (12, 15), (17, 20)]

    # Back row of thick square biscuits (y=2..4, top at y=2..3, thick front edge at y=4)
    for bi, (bx0, bx1) in enumerate(biscuit_cols):
        # Top baked face of biscuit (y=2..3)
        for bx in range(bx0, bx1 + 1):
            put(img, bx, 2, crumb[5] if bx < bx1 else bisc[5])
            put(img, bx, 3, bisc[6] if bx == bx0 else bisc[5])
        # Docker pinhole in center of biscuit
        put(img, bx0 + 1, 3, bisc[3])
        put(img, bx0 + 2, 2, bisc[3])
        # Thick front baked side of back-row biscuit (y=4) before front row
        for bx in range(bx0, bx1 + 1):
            put(img, bx, 4, bisc[2])
        # Dark toasted separation between adjacent square biscuits
        if bx1 + 1 <= 20:
            vline(img, bx1 + 1, 2, 4, bisc[0])

    # Dark crease shadow between back row and front row of biscuits (y=4..5 boundary)
    # Front row of thick square biscuits (y=5..7: top face y=5..6, thick golden front edge at y=7)
    for bi, (bx0, bx1) in enumerate(biscuit_cols):
        # Slightly varied height/tilt on one biscuit for natural hand-packed charm
        for bx in range(bx0, bx1 + 1):
            put(img, bx, 5, crumb[5] if bx <= bx0 + 1 else bisc[6])
            put(img, bx, 6, bisc[6] if bx == bx0 else bisc[5])
        # Classic biscuit docker holes
        put(img, bx0 + 1, 5, bisc[3])
        put(img, bx0 + 2, 6, bisc[3])
        # Thick biscuit front crust visible just behind the front tin rim (y=7)
        for bx in range(bx0, bx1 + 1):
            put(img, bx, 7, bisc[3] if bx < bx1 else bisc[2])
        if bx1 + 1 <= 20:
            vline(img, bx1 + 1, 5, 7, bisc[0])

    # 5. Tin Rolled Metal Rim around the open top (y=1 back, x=1 left, x=22 right, y=8 front)
    # Back & side rolled steel/tin lip
    hline(img, 2, 21, 1, metal[4])
    put(img, 2, 1, metal[5])
    vline(img, 1, 2, 7, metal[4])
    put(img, 1, 2, metal[5])
    vline(img, 22, 2, 7, metal[2])
    # Front rolled metal rim of the blue tin (y=8, x=1..22) - crisp bright lip separating biscuits from blue front!
    put(img, 1, 8, metal[0])
    for x in range(2, 22):
        if x < 10:
            c = shine[5]
        elif x < 17:
            c = metal[6]
        else:
            c = metal[4]
        put(img, x, 8, c)
    put(img, 22, 8, metal[0])

    # 6. Shallow Blue Tin Front Face (x=1..22, y=9..12, with bottom outline at y=13)
    for y in range(9, 13):
        for x in range(2, 22):
            # Left-to-right cylindrical/box lighting from top-left
            if x == 2:
                c = blue[4]
            elif x <= 5:
                c = blue[4] if y <= 10 else blue[3]
            elif x <= 15:
                c = blue[3] if y <= 11 else blue[2]
            elif x <= 19:
                c = blue[2]
            else:
                c = blue[1]
            put(img, x, y, c)

    # Top highlight directly under rolled rim & embossed camp-tin label band on front face
    hline(img, 3, 13, 9, blue[5])
    # Recessed / stamped horizontal label stripe or cream/gold tin trim in center of front wall (x=6..17, y=10..11)
    rect(img, 7, 10, 16, 11, blue[1])
    hline(img, 8, 15, 10, crumb[4])   # crisp pale cream tin label band
    hline(img, 8, 15, 11, crumb[2])   # shaded lower half of label
    put(img, 10, 10, blue[2])         # tiny faux lettering ticks on label
    put(img, 12, 10, blue[2])
    put(img, 14, 10, blue[2])

    # Left corner vertical specular glint on blue enamel
    put(img, 2, 9, blue[5])
    put(img, 2, 10, blue[5])
    # Right corner deep blue shade
    vline(img, 21, 9, 12, blue[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-camp-water-skin": (draw_waterskin(), (32, 16)),
        "fa-felt-camp-stool": (draw_camp_stool(), (32, 32)),
        "fa-camp-biscuit-tin": (draw_biscuit_tin(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()