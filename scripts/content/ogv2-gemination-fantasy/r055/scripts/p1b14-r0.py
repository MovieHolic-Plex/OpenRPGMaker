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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def rect(img, x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), c)


def hline(img, x0, x1, y, c):
    if 0 <= y < img.height:
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), c)


def vline(img, x, y0, y1, c):
    if 0 <= x < img.width:
        for y in range(max(0, y0), min(img.height, y1 + 1)):
            img.putpixel((x, y), c)


def ellipse_fill(img, cx, cy, rx, ry, c):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if rx > 0 and ry > 0:
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    put(img, x, y, c)


def validate_image(img, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    pixels = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x},{y}) not in palette")


def draw_songbook_stool():
    """
    fa-tavern-songbook-stool: 32x32 px.
    Square green stool in strict 3/4 top-down view, deep V-shaped sling beneath the seat,
    thick closed songbook nestled spine-down with its ivory pages facing forward.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    gr = PAL["green"]       # 0..5 dark to light green painted wood
    md = PAL["midori"]      # 0..7 muted sage/green accents
    wd = PAL["wood"]        # 0..6 leather/wood sling
    rd = PAL["red"]         # 0..5 crimson book cover
    cr = PAL["cream"]       # 0..6 ivory pages
    yl = PAL["yellow"]      # 0..5 brass book corners / clasp
    sh = PAL["asphalt"]     # shadow

    # 1. Soft opaque contact shadow under the 4 legs & sling drop
    ellipse_fill(img, 15.5, 28.5, 11.5, 2.2, sh[1])
    ellipse_fill(img, 15.5, 28.5, 9.5, 1.4, sh[0])
    for lx in (6, 25):
        rect(img, lx - 2, 28, lx + 2, 29, sh[0])
    for bx in (8, 23):
        rect(img, bx - 1, 24, bx + 1, 25, sh[1])

    # 2. Back legs (slightly recessed, darker green ramp)
    # Left-back leg (x=7..9, y=13..24)
    rect(img, 7, 13, 9, 24, gr[0])
    vline(img, 8, 14, 23, gr[1])
    # Right-back leg (x=22..24, y=13..24)
    rect(img, 22, 13, 24, 24, gr[0])
    vline(img, 23, 14, 23, gr[1])

    # Back rung between back legs
    rect(img, 9, 19, 22, 20, gr[0])
    hline(img, 10, 21, 19, gr[1])

    # Side rungs connecting front legs to back legs (3/4 depth perspective)
    draw.line([(6, 22), (8, 19)], fill=gr[0], width=2)
    draw.line([(6, 21), (8, 18)], fill=gr[2], width=1)
    draw.line([(25, 22), (23, 19)], fill=gr[0], width=2)
    draw.line([(25, 21), (23, 18)], fill=gr[1], width=1)

    # 3. Deep V-shaped leather/canvas sling suspended beneath the seat
    # Back inner wall of the V-sling (visible behind/around the book)
    for dx in range(-7, 8):
        x = 15 + dx
        y_top = 13
        y_bot = 25 - abs(dx) // 1
        if y_bot >= y_top:
            vline(img, x, y_top, y_bot, wd[1] if dx > 0 else wd[2])
            put(img, x, y_bot, wd[0])

    # 4. Thick closed songbook nestled spine-down inside the V-sling, ivory pages facing forward
    # Book rests nestled down into the V trough: center x=15..16, tilted slightly in 3/4 view
    # Bottom spine (nestled at y=23..24), top fore-edge & ivory page block facing viewer (y=14..22)
    # Left cover board (crimson leather + gold corner) & Right cover board wrapping the thick ivory block

    # Outer silhouette / dark red outline of the thick book
    poly_book = [(10, 15), (15, 13), (21, 15), (21, 21), (16, 24), (15, 24), (10, 21)]
    draw.polygon(poly_book, fill=rd[0])

    # Top cover plane of the closed songbook (angled into V, visible from 3/4 top-down)
    draw.polygon([(11, 15), (15, 14), (20, 15), (16, 17), (15, 17)], fill=rd[3])
    hline(img, 12, 16, 15, rd[4])
    put(img, 14, 14, rd[4])
    # Small gold musical note / lyre emblem on top cover
    put(img, 15, 15, yl[4])
    put(img, 16, 15, yl[3])
    put(img, 15, 16, yl[3])

    # Thick ivory pages facing forward (front vertical/angled page block between top & bottom covers)
    # Left page face (lit) and right page face (shaded) meeting down toward the spine
    for x in range(11, 21):
        dist = abs(x - 15.5)
        y_top_p = 16 + int(dist * 0.25)
        y_bot_p = 22 - int(dist * 0.45)
        for y in range(y_top_p, y_bot_p + 1):
            # Horizontal page striations
            if (y + x) % 2 == 0:
                shade = cr[6] if x <= 15 else cr[4]
            else:
                shade = cr[5] if x <= 15 else cr[3]
            if y == y_bot_p:
                shade = cr[2]
            put(img, x, y, shade)

    # Bottom spine & lower cover edges cradling the ivory page block
    draw.line([(11, 20), (15, 23)], fill=rd[2])
    draw.line([(16, 23), (20, 20)], fill=rd[1])
    # Top cover front lip overhang
    draw.line([(11, 16), (15, 17)], fill=rd[3])
    draw.line([(16, 17), (20, 16)], fill=rd[2])
    # Brass corner protectors & center clasp over the ivory pages
    put(img, 11, 16, yl[4])
    put(img, 20, 16, yl[3])
    vline(img, 15, 17, 19, yl[4])
    put(img, 15, 20, yl[2])

    # 5. Front V-shaped sling straps framing & cradling the songbook from under the seat rails
    # Left arm of V-sling: from (7, 13) down to vertex (15, 26)
    for i in range(9):
        x = 7 + i
        y = 14 + int(i * 1.4)
        put(img, x, y - 1, wd[0])
        put(img, x, y, wd[5] if i < 6 else wd[4])
        put(img, x, y + 1, wd[4] if i < 6 else wd[3])
        put(img, x, y + 2, wd[0])
    # Right arm of V-sling: from (24, 13) down to vertex (16, 26)
    for i in range(9):
        x = 24 - i
        y = 14 + int(i * 1.4)
        put(img, x, y - 1, wd[0])
        put(img, x, y, wd[3])
        put(img, x, y + 1, wd[2])
        put(img, x, y + 2, wd[0])
    # Bottom V-fold apex stitch
    rect(img, 15, 25, 16, 26, wd[3])
    hline(img, 14, 17, 27, wd[0])
    put(img, 15, 25, wd[5])

    # 6. Front legs of the green stool (vertical sturdy posts in front of sling attachment)
    # Left front leg (x=4..7, y=13..28) - top-left lit
    rect(img, 4, 13, 7, 28, gr[0])
    vline(img, 5, 13, 27, gr[4])
    vline(img, 6, 13, 27, gr[2])
    hline(img, 5, 6, 27, gr[1])
    put(img, 5, 14, gr[5])

    # Right front leg (x=24..27, y=13..28) - shaded right side
    rect(img, 24, 13, 27, 28, gr[0])
    vline(img, 25, 13, 27, gr[3])
    vline(img, 26, 13, 27, gr[1])
    hline(img, 25, 26, 27, gr[1])

    # 7. Square Green Stool Seat in strict 3/4 top-down perspective
    # Top plane occupies y=3..10 (8px tall), front apron/edge occupies y=11..13 (3px tall).
    # Slight foreshortening trapezoid for square top: back width x=6..25, front width x=3..28
    for y in range(3, 11):
        t = (y - 3) / 7.0
        x_left = int(round(6 - 3 * t))
        x_right = int(round(25 + 3 * t))
        for x in range(x_left, x_right + 1):
            if y == 3 or x == x_left or x == x_right:
                put(img, x, y, gr[0])
            else:
                # Top plane green painted wood planks with top-left illumination
                base = gr[4] if (x + y) < 24 else gr[3]
                if y == 4 and x < 22:
                    base = gr[5]
                if x == x_left + 1 and y < 10:
                    base = gr[5]
                # Subtle plank seam lines across the square seat
                if y in (6, 8):
                    base = gr[2] if x > 18 else md[4]
                put(img, x, y, base)

    # Front thickness / bevel & apron of the square green seat (y=10..13, x=3..28)
    hline(img, 4, 27, 10, gr[5])  # crisp front highlight bevel
    put(img, 3, 10, gr[0])
    put(img, 28, 10, gr[0])

    rect(img, 3, 11, 28, 13, gr[0])
    hline(img, 4, 27, 11, gr[3])
    hline(img, 4, 16, 11, gr[4])
    hline(img, 4, 27, 12, gr[2])
    hline(img, 18, 27, 12, gr[1])
    # Decorative carved/riveted apron detail
    put(img, 6, 12, yl[3])
    put(img, 25, 12, yl[2])

    return img


def draw_onion_sack_pouf():
    """
    fa-tavern-onion-sack-pouf: 32x16 px.
    Squat onion-shaped leather pouf resting on its broad belly,
    with a gathered green tuft on top and three deep seams curving down the russet front.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    rt = PAL["rooftile"]    # russet leather: 0:#2b203f, 1:#562945, 2:#7a3440, 3:#a04a38, 4:#c67832, 5:#e0a04c
    br = PAL["brick"]       # warm russet midtones: 0..6
    fl = PAL["floorwood"]   # warm saddle russet highlights
    gr = PAL["foliage"]     # gathered green tuft: 0..6
    yl = PAL["straw"]       # twine / cord tie around the neck
    sh = PAL["asphalt"]     # opaque ground contact shadow

    # 1. Broad contact shadow under the squat belly (y=13..15)
    ellipse_fill(img, 15.5, 14.0, 13.0, 1.6, sh[1])
    ellipse_fill(img, 15.5, 14.2, 11.0, 1.0, sh[0])

    # 2. Squat onion-shaped russet leather body (x=3..28, y=3..14)
    # Broad low belly widest around y=10..11 (radius ~12.5px), tapering smoothly inward at top neck (y=4, radius ~5px)
    cx = 15.5
    row_profiles = {
        4:  5.5,
        5:  8.5,
        6:  10.5,
        7:  11.6,
        8:  12.3,
        9:  12.6,
        10: 12.6,
        11: 12.2,
        12: 11.2,
        13: 9.2,
        14: 6.0,
    }

    # Precompute 3 deep curved seams running from the gathered neck down the russet front face:
    # Left seam curves outward to the left belly then tucks under;
    # Center seam drops slightly curved down the middle front;
    # Right seam curves outward to the right belly then tucks under.
    def seam_xs(y):
        # Normalized vertical progress down front/top from neck (y=4) to base (y=14)
        t = (y - 4) / 10.0
        bulge = math.sin(t * math.pi * 0.85)
        s_left = cx - 2.0 - 4.8 * bulge
        s_mid = cx - 0.3 + 0.6 * bulge
        s_right = cx + 2.0 + 4.8 * bulge
        return (s_left, s_mid, s_right)

    for y, rx in row_profiles.items():
        x0 = int(math.ceil(cx - rx))
        x1 = int(math.floor(cx + rx))
        for x in range(x0, x1 + 1):
            # Outline boundary check
            is_edge = (x == x0 or x == x1 or y == 14)
            if y == 4 and (x <= x0 + 1 or x >= x1 - 1):
                is_edge = True
            if y == 13 and (x <= x0 + 1 or x >= x1 - 1):
                is_edge = True

            if is_edge:
                put(img, x, y, br[0])
                continue

            # 3/4 top-down volume lighting:
            # Top plane of the onion dome (y=4..7) faces upward; front belly (y=8..13) curves down & under.
            nx = (x - cx) / rx  # -1..1
            ny = (y - 7.0) / 6.5  # negative on top plane, positive on lower front belly

            # Light vector from top-left (-0.55, -0.65)
            light = -0.55 * nx - 0.65 * ny + 0.45

            # Pillow lobe puffiness between the 3 seams!
            s1, s2, s3 = seam_xs(y)
            d1 = abs(x - s1)
            d2 = abs(x - s2)
            d3 = abs(x - s3)
            min_d = min(d1, d2, d3)

            # Lobe rounding adds local highlight just left of each seam, shadow right in the crease
            if min_d < 1.3:
                light -= 0.25
            elif min_d < 2.3:
                light += 0.08

            if light > 0.78:
                col = rt[5]
            elif light > 0.56:
                col = rt[4]
            elif light > 0.34:
                col = fl[3]
            elif light > 0.12:
                col = rt[3]
            elif light > -0.12:
                col = br[3]
            else:
                col = br[1]

            put(img, x, y, col)

    # 3. Carve the 3 deep curving seams down the russet front with dark crease + bright stitched lip
    for y in range(5, 14):
        s1, s2, s3 = seam_xs(y)
        for idx, sx_f in enumerate((s1, s2, s3)):
            sx = int(round(sx_f))
            # Deep russet seam groove
            put(img, sx, y, br[0] if y >= 9 else br[1])
            # Lit puff edge adjacent to seam (left side of groove catches top-left light, right side on left seam)
            if idx == 0:
                if y <= 11:
                    put(img, sx - 1, y, rt[5] if y <= 8 else rt[4])
                    put(img, sx + 1, y, br[2])
            elif idx == 1:
                if y <= 12:
                    put(img, sx - 1, y, rt[4] if y <= 9 else fl[3])
                    put(img, sx + 1, y, br[2] if y >= 10 else rt[3])
            else:
                if y <= 12:
                    put(img, sx - 1, y, fl[3] if y <= 9 else rt[3])
                    put(img, sx + 1, y, br[1])

    # Extra back-plane radial gather creases on top shoulder (3/4 perspective cue at y=4..6)
    put(img, 11, 5, br[2])
    put(img, 20, 5, br[1])
    # Specular leather sheen on upper-left onion lobe
    put(img, 9, 6, rt[5])
    put(img, 8, 7, rt[5])
    put(img, 10, 6, fl[5])
    put(img, 9, 7, fl[5])
    put(img, 13, 6, rt[5])

    # 4. Gathered cord collar & lush green tuft on top (y=0..5, centered at x=15..16)
    # Cinched twine ring at the neck (y=4..5, x=12..19)
    hline(img, 12, 19, 4, yl[1])
    hline(img, 13, 18, 5, yl[0])
    put(img, 13, 4, yl[4])
    put(img, 14, 4, yl[5])
    put(img, 15, 5, yl[4])
    put(img, 16, 5, yl[3])
    put(img, 17, 4, yl[2])

    # Gathered green tuft flaring out above the cinched neck (y=0..4, x=10..21)
    # Outer dark foliage silhouette of fanned fabric/leafy tuft folds
    tuft_pixels = [
        # y=0 tips (3 flared gathers)
        (12, 0, gr[0]), (13, 0, gr[0]), (15, 0, gr[0]), (16, 0, gr[0]), (18, 0, gr[0]), (19, 0, gr[0]),
        # y=1
        (11, 1, gr[0]), (12, 1, gr[5]), (13, 1, gr[4]), (14, 1, gr[1]),
        (15, 1, gr[5]), (16, 1, gr[4]), (17, 1, gr[1]),
        (18, 1, gr[4]), (19, 1, gr[3]), (20, 1, gr[0]),
        # y=2
        (10, 2, gr[0]), (11, 2, gr[5]), (12, 2, gr[6]), (13, 2, gr[3]), (14, 2, gr[1]),
        (15, 2, gr[5]), (16, 2, gr[4]), (17, 2, gr[2]),
        (18, 2, gr[3]), (19, 2, gr[2]), (20, 2, gr[1]), (21, 2, gr[0]),
        # y=3 (converging into the gathered neck tie)
        (11, 3, gr[0]), (12, 3, gr[4]), (13, 3, gr[5]), (14, 3, gr[2]),
        (15, 3, gr[4]), (16, 3, gr[3]), (17, 3, gr[1]),
        (18, 3, gr[3]), (19, 3, gr[1]), (20, 3, gr[0]),
    ]
    for tx, ty, tc in tuft_pixels:
        put(img, tx, ty, tc)

    return img


def draw_mug_mail_slot():
    """
    fa-tavern-mug-shaped-mail-slot: 32x32 px.
    Floor-standing blue wooden tankard with a thick loop handle,
    a white slot cut across its foamy scalloped lid, and one cream envelope protruding from the top.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    bl = PAL["blue"]        # 0..5 blue painted wooden staves
    nv = PAL["navy"]        # 0..5 deep blue-navy stave accents
    st = PAL["steel"]       # 0..6 iron tankard hoops
    wh = PAL["white"]       # 0..6 foamy white scalloped lid & bright white slot rim
    cw = PAL["coolwhite"]   # 0..5 cool shadow shading on foam
    cr = PAL["cream"]       # 0..6 cream envelope protruding from top
    rd = PAL["red"]         # 0..5 wax seal on envelope
    sh = PAL["asphalt"]     # contact shadow

    cx = 13.5  # Shifted slightly left so thick loop handle on right (x=23..29) balances the 32x32 canvas

    # 1. Opaque contact shadow beneath the floor-standing tankard & handle overhang
    ellipse_fill(img, 14.0, 29.2, 10.5, 2.0, sh[1])
    ellipse_fill(img, 14.0, 29.3, 8.8, 1.3, sh[0])
    ellipse_fill(img, 24.5, 29.0, 2.5, 1.0, sh[1])

    # 2. Thick blue wooden loop handle on the right side (x=21..29, y=12..25)
    # Drawn before/integrated with cylinder right edge
    # Outer loop polygon/curve
    for y in range(12, 26):
        for x in range(21, 30):
            # D-shaped thick wooden handle ring centered around (23.5, 18.5)
            dx = (x - 23.0) / 5.6
            dy = (y - 18.5) / 6.2
            dist = dx * dx + dy * dy
            # Inner hole of loop
            idx = (x - 23.2) / 2.6
            idy = (y - 18.5) / 3.3
            idist = idx * idx + idy * idy
            if x >= 22 and dist <= 1.05 and idist >= 1.0:
                # Edge outline vs inner volume
                if dist >= 0.80 or idist <= 1.38:
                    put(img, x, y, bl[0])
                else:
                    # Top arm of handle catches top-left light; lower curve is darker
                    if y <= 14:
                        put(img, x, y, bl[4] if y == 13 else bl[3])
                    elif y <= 20:
                        put(img, x, y, bl[3] if x <= 26 else bl[2])
                    else:
                        put(img, x, y, bl[1])
    # Crisp top highlight on thick handle arch
    hline(img, 23, 26, 13, bl[4])
    put(img, 24, 13, bl[5])

    # 3. Floor-standing Blue Wooden Tankard Body (x=5..22, y=10..29)
    # Slight tapered barrel/tankard silhouette: slightly wider at base (x=4..23 at y=26..28) than top (x=5..22)
    stave_xs = [7, 10, 14, 18, 20]  # vertical wooden stave seams

    for y in range(10, 30):
        w_half = 8.5 + (0.6 if y >= 19 else 0.0)
        x0 = int(round(cx - w_half))
        x1 = int(round(cx + w_half))
        # Rounded bottom elliptical base edge of cylinder
        for x in range(x0, x1 + 1):
            dx_norm = (x - cx) / w_half
            # Bottom curve drop (0 at sides, +1.8 at center)
            y_base = 27.5 + 1.6 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
            if y > int(round(y_base)):
                continue

            is_bottom_outline = (y == int(round(y_base)))
            if x == x0 or x == x1 or is_bottom_outline:
                put(img, x, y, bl[0])
                continue

            # Cylindrical lighting from top-left across blue wooden staves
            if dx_norm < -0.55:
                col = bl[3]
            elif dx_norm < -0.15:
                col = bl[4] if y < 24 else bl[3]
            elif dx_norm < 0.25:
                col = bl[3]
            elif dx_norm < 0.65:
                col = bl[2]
            else:
                col = bl[1]

            # Specular highlight strip on front-left stave
            if -0.45 <= dx_norm <= -0.28 and y < 26:
                col = bl[5]

            # Vertical wooden stave grooves
            if x in stave_xs:
                col = nv[1] if dx_norm > 0 else bl[1]

            put(img, x, y, col)

    # Iron/steel barrel hoops wrapping the wooden tankard (curved downward in 3/4 view!)
    for hoop_y in (16, 24):
        w_half = 8.5 + (0.6 if hoop_y >= 19 else 0.0)
        x0 = int(round(cx - w_half))
        x1 = int(round(cx + w_half))
        for x in range(x0, x1 + 1):
            dx_norm = (x - cx) / w_half
            curve = int(round(1.3 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))
            hy = hoop_y + curve
            if x == x0 or x == x1:
                put(img, x, hy, st[0])
                put(img, x, hy + 1, st[0])
            else:
                if dx_norm < -0.25:
                    c_top, c_bot = st[5], st[3]
                elif dx_norm < 0.3:
                    c_top, c_bot = st[4], st[2]
                else:
                    c_top, c_bot = st[2], st[1]
                put(img, x, hy, c_top)
                put(img, x, hy + 1, c_bot)
        # Rivets on hoops
        put(img, 9, hoop_y + 1, st[6])
        put(img, 18, hoop_y + 1, st[3])

    # 4. Foamy Scalloped White Lid in 3/4 top-down perspective (y=5..15, overhanging x=4..23)
    # Top oval plane of the foamy head: center=(13.5, 8.5), rx=9.5, ry=3.6 (clearly visible 3/4 top plane!)
    # Scalloped dripping foam skirt overhanging the front & sides of the tankard rim (y=9..15)

    # First draw the scalloped foam skirt hanging over the front face (x=4..23)
    # 5 plump rounded foam scallops across the front arc
    scallop_centers = [
        (6.0, 11.2, 2.1, 2.2),
        (9.5, 12.2, 2.3, 2.6),
        (13.5, 12.8, 2.5, 2.8),
        (17.5, 12.2, 2.3, 2.5),
        (21.0, 11.2, 2.1, 2.2),
    ]
    # Cast slight blue drop shadow on wooden staves directly beneath the foam scallops
    for sx, sy, srx, sry in scallop_centers:
        for x in range(int(sx - srx), int(sx + srx + 1)):
            if 5 <= x <= 21:
                y_drop = int(round(sy + sry * math.sqrt(max(0.0, 1.0 - ((x - sx) / srx) ** 2)))) + 1
                if 11 <= y_drop <= 16:
                    put(img, x, y_drop, bl[0])

    # Fill scalloped foam blobs + top oval dome
    foam_mask = set()
    for y in range(4, 16):
        for x in range(4, 24):
            # Top oval foam cap
            dx_top = (x - 13.5) / 9.5
            dy_top = (y - 8.3) / 3.7
            in_top = (dx_top * dx_top + dy_top * dy_top) <= 1.0
            in_scallop = False
            for sx, sy, srx, sry in scallop_centers:
                ddx = (x - sx) / srx
                ddy = (y - sy) / sry
                if ddx * ddx + ddy * ddy <= 1.0:
                    in_scallop = True
                    break
            if in_top or in_scallop:
                foam_mask.add((x, y))

    for (x, y) in foam_mask:
        # Outline with darkest white/coolwhite ramp shade (wh[0] / cw[0])
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        if any(n not in foam_mask for n in neighbors):
            put(img, x, y, cw[0])
        else:
            # 3/4 lighting across puffy foam lid
            if y <= 7:
                col = wh[6] if x <= 16 else wh[5]
            elif y <= 10:
                col = wh[6] if x <= 12 else (wh[5] if x <= 18 else wh[3])
            else:
                # Lower scalloped puffs
                col = wh[4] if x <= 14 else wh[2]
            put(img, x, y, col)

    # Accentuate individual scallop clefts and puffy specular highlights
    for cleft_x in (8, 11, 16, 19):
        put(img, cleft_x, 13, cw[1])
        if (cleft_x, 12) in foam_mask and (cleft_x, 14) not in foam_mask:
            put(img, cleft_x, 12, cw[2])
    put(img, 9, 11, wh[6])
    put(img, 13, 12, wh[5])
    put(img, 7, 6, wh[6])
    put(img, 8, 6, wh[6])

    # 5. White Mail Slot cut horizontally across the foamy lid top plane (x=7..20, y=7..9)
    # Bright crisp white molded slot bezel surrounding the dark interior mail chute
    hline(img, 7, 20, 7, wh[6])     # Crisp bright white upper bezel lip
    hline(img, 7, 20, 10, wh[6])    # Crisp bright white front/lower bezel lip
    put(img, 6, 8, wh[5])
    put(img, 6, 9, wh[5])
    put(img, 21, 8, wh[4])
    put(img, 21, 9, wh[4])
    # Recessed mail slot opening across the lid
    hline(img, 7, 20, 8, cw[0])
    hline(img, 7, 20, 9, PAL["ink"][1])

    # 6. Cream Envelope protruding upward at a slight jaunty angle from inside the mail slot (y=1..8, x=9..19)
    # Bottom edge of envelope is tucked cleanly into the slot at y=8!
    env_poly = [(9, 8), (10, 1), (19, 2), (18, 8)]
    draw.polygon(env_poly, fill=cr[0])

    # Fill cream paper interior of protruding envelope
    for y in range(2, 9):
        x_l = 10 if y <= 5 else 9
        x_r = 18 if y <= 5 else 17
        for x in range(x_l, x_r + 1):
            if y == 2 and x >= 11:
                put(img, x, y, cr[6])
            else:
                put(img, x, y, cr[5] if x <= 14 else cr[4])

    # Crisp dark cream outline around the exposed top & sides of the envelope
    draw.line([(9, 8), (10, 1)], fill=cr[0])
    draw.line([(10, 1), (19, 2)], fill=cr[0])
    draw.line([(19, 2), (18, 8)], fill=cr[0])

    # Envelope triangular V-flap lines & red wax seal facing forward!
    draw.line([(11, 2), (14, 5)], fill=cr[2])
    draw.line([(18, 3), (14, 5)], fill=cr[2])
    # Lighter flap upper triangle
    for fx in range(12, 18):
        put(img, fx, 2 if fx < 15 else 3, cr[6])
    put(img, 14, 3, cr[6])
    put(img, 15, 3, cr[5])

    # Red wax seal on the flap tip (x=14..15, y=5..6)
    put(img, 14, 5, rd[4])
    put(img, 15, 5, rd[3])
    put(img, 14, 6, rd[2])
    put(img, 15, 6, rd[1])

    # Re-affirm the front white lip of the slot overlapping the base of the inserted envelope (y=9..10)
    hline(img, 8, 19, 9, wh[6])
    hline(img, 9, 18, 10, wh[5])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-tavern-songbook-stool": (draw_songbook_stool(), (32, 32)),
        "fa-tavern-onion-sack-pouf": (draw_onion_sack_pouf(), (32, 16)),
        "fa-tavern-mug-shaped-mail-slot": (draw_mug_mail_slot(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()