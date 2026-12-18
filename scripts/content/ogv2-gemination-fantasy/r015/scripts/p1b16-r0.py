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
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def draw_ellipse_filled(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if rx > 0 and ry > 0:
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    put_px(img, x, y, col)


def validate_image(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: Non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: Disallowed RGB {(r,g,b)} at ({x},{y})")


def build_coat_tree():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W = PAL["wood"]
    DW = PAL["darkwood"]
    Y = PAL["yellow"]
    G = PAL["green"]
    ST = PAL["steel"]
    SH = PAL["asphalt"]

    # 1. Soft opaque contact shadow on floor (3/4 footprint)
    draw_ellipse_filled(img, 15.5, 44.0, 11.5, 3.2, SH[1])
    draw_ellipse_filled(img, 15.0, 44.0, 9.0, 2.3, SH[0])
    # Shadow under hanging cloak
    draw_ellipse_filled(img, 10.0, 44.5, 5.5, 2.0, SH[0])

    # 2. Back-right broad foot (receding into 3/4 top-down depth)
    # Foot pad top & front
    back_foot_poly = [(17, 39), (24, 37), (27, 38), (27, 41), (20, 42), (17, 41)]
    draw.polygon(back_foot_poly, fill=W[3], outline=W[0])
    # Top highlight of back foot
    draw.line([(18, 39), (24, 38), (26, 38)], fill=W[5])
    draw.line([(19, 40), (25, 39)], fill=W[4])
    draw.line([(20, 41), (26, 40)], fill=W[2])

    # 3. Central Oak Post (lower & middle trunk before front legs overlap)
    # Post x = 13..18, y = 7..42
    for y in range(8, 42):
        put_px(img, 13, y, W[0])
        put_px(img, 14, y, W[5])
        put_px(img, 15, y, W[4])
        put_px(img, 16, y, W[3])
        put_px(img, 17, y, W[2])
        put_px(img, 18, y, W[0])
        # Subtle oak wood grain knots
        if y in (16, 25, 33):
            put_px(img, 15, y, W[3])
            put_px(img, 16, y, W[2])
        if y in (12, 21, 29):
            put_px(img, 14, y, W[6])

    # Turned wooden collar rings on central post (3/4 elliptical bands)
    for ry in (18, 35):
        draw.rectangle([12, ry, 19, ry + 2], fill=W[3], outline=W[0])
        put_px(img, 13, ry, W[6])
        put_px(img, 14, ry, W[6])
        put_px(img, 15, ry, W[5])
        put_px(img, 13, ry + 1, W[5])
        put_px(img, 14, ry + 1, W[4])
        put_px(img, 17, ry + 1, W[2])
        put_px(img, 18, ry + 1, W[1])

    # Top turned finial knob of oak post (showing 3/4 top plane clearly)
    # Top oval cap y = 3..7, x = 12..19
    draw.rectangle([13, 3, 18, 7], fill=W[4], outline=W[0])
    draw.rectangle([12, 4, 19, 6], fill=W[4], outline=W[0])
    # Top plane highlight
    put_px(img, 14, 3, W[0])
    put_px(img, 15, 3, W[0])
    for px in range(13, 18):
        put_px(img, px, 4, W[6] if px < 16 else W[5])
    put_px(img, 13, 5, W[5])
    put_px(img, 14, 5, W[6])
    put_px(img, 15, 5, W[5])
    put_px(img, 16, 5, W[4])
    put_px(img, 17, 5, W[3])
    put_px(img, 18, 5, W[2])
    for px in range(13, 19):
        put_px(img, px, 6, W[2] if px > 15 else W[3])

    # 4. Left & Right Upper Oak Forks / Branches
    # Left fork (x = 7..13, y = 10..15) - mustard cloak drapes from this fork
    left_fork = [(13, 13), (9, 10), (7, 10), (7, 12), (11, 15), (13, 15)]
    draw.polygon(left_fork, fill=W[4], outline=W[0])
    put_px(img, 8, 11, W[6])
    put_px(img, 9, 11, W[5])
    put_px(img, 10, 12, W[5])

    # Right fork (x = 18..25, y = 9..15) - wide green cap rests on this fork
    right_fork = [(18, 13), (22, 10), (24, 10), (24, 12), (20, 15), (18, 15)]
    draw.polygon(right_fork, fill=W[3], outline=W[0])
    put_px(img, 22, 11, W[5])
    put_px(img, 21, 12, W[4])
    # Small lower peg on right side for silhouette richness
    draw.rectangle([18, 21, 21, 23], fill=W[3], outline=W[0])
    put_px(img, 19, 21, W[5])
    put_px(img, 20, 21, W[0])

    # 5. Front-left and Front-right Broad Oak Feet (tripod base in 3/4 view)
    # Front-left broad foot: sweeps from post (13, 37) out to (4, 41..45)
    fl_foot = [(14, 37), (10, 39), (4, 41), (3, 43), (4, 45), (10, 45), (14, 42)]
    draw.polygon(fl_foot, fill=W[4], outline=W[0])
    # Top plane of front-left broad foot (lit from top-left)
    draw.line([(13, 38), (9, 40), (5, 41)], fill=W[6])
    draw.line([(13, 39), (9, 41), (4, 42)], fill=W[5])
    draw.line([(12, 40), (8, 42), (5, 42)], fill=W[5])
    # Front-facing thickness of left foot
    draw.line([(4, 43), (9, 43), (12, 41)], fill=W[3])
    draw.line([(5, 44), (10, 44)], fill=W[2])

    # Front-right broad foot: sweeps from post (17, 37) out to (27, 42..46)
    fr_foot = [(17, 37), (22, 39), (27, 41), (28, 43), (27, 45), (21, 45), (17, 42)]
    draw.polygon(fr_foot, fill=W[3], outline=W[0])
    # Top plane of front-right broad foot
    draw.line([(18, 38), (22, 40), (26, 41)], fill=W[5])
    draw.line([(18, 39), (22, 41), (27, 42)], fill=W[4])
    draw.line([(19, 40), (23, 42), (26, 42)], fill=W[3])
    # Front/right thickness shaded darker
    draw.line([(21, 43), (27, 43)], fill=W[2])
    draw.line([(21, 44), (26, 44)], fill=W[1])

    # Center post base cap between feet
    draw.rectangle([14, 40, 17, 43], fill=W[3], outline=W[0])
    put_px(img, 15, 40, W[5])
    put_px(img, 15, 41, W[4])
    put_px(img, 16, 41, W[2])

    # 6. Mustard Cloak draped from Left Fork (x = 3..15, y = 10..39)
    # Cloak has a clearly visible 3/4 top hood/shoulder drape plane (y=10..18)
    # and deep vertical hanging folds down to y=39.
    cloak_poly = [
        (7, 10), (12, 10), (14, 13), (15, 19),
        (14, 28), (14, 37), (11, 39), (8, 38),
        (5, 39), (3, 36), (3, 25), (4, 16), (5, 12)
    ]
    draw.polygon(cloak_poly, fill=Y[3], outline=Y[0])

    # Top shoulder / hood plane of draped cloak (3/4 top-down surface y=11..17)
    for y in range(11, 17):
        for x in range(5, 14):
            if img.getpixel((x, y))[3] == 255 and img.getpixel((x, y)) != Y[0]:
                if x + y < 20:
                    put_px(img, x, y, Y[5])
                elif x + y < 23:
                    put_px(img, x, y, Y[4])
                else:
                    put_px(img, x, y, Y[3])

    # Hood collar fold ring & brass clasp on top-front
    draw.line([(6, 14), (9, 16), (12, 15)], fill=Y[1])
    draw.line([(6, 13), (9, 15), (12, 14)], fill=Y[5])
    # Small metal clasp at neck of cloak
    put_px(img, 11, 14, ST[5])
    put_px(img, 12, 14, ST[2])

    # Vertical heavy fabric folds (3 distinct tubular pleats from y=17..38)
    for y in range(17, 38):
        for x in range(4, 14):
            cur = img.getpixel((x, y))
            if cur[3] == 255 and cur != Y[0]:
                # Leftmost lit ridge (x=4..6)
                if x in (4, 5):
                    col = Y[5] if (x == 5 and y < 30) else Y[4]
                # First valley (x=6, 7)
                elif x == 6:
                    col = Y[2]
                elif x == 7:
                    col = Y[1] if y > 20 else Y[2]
                # Center bright pleat (x=8, 9, 10)
                elif x == 8:
                    col = Y[4]
                elif x == 9:
                    col = Y[5] if y < 32 else Y[4]
                elif x == 10:
                    col = Y[3]
                # Right deep valley & inner fold against oak post (x=11..13)
                elif x == 11:
                    col = Y[1]
                elif x == 12:
                    col = Y[3] if y < 34 else Y[2]
                else:
                    col = Y[2]
                put_px(img, x, y, col)

    # Bottom hem trim & wave shadow on mustard cloak
    put_px(img, 5, 38, Y[2])
    put_px(img, 6, 38, Y[1])
    put_px(img, 8, 37, Y[1])
    put_px(img, 9, 37, Y[3])
    put_px(img, 10, 38, Y[2])
    put_px(img, 11, 38, Y[2])
    put_px(img, 12, 37, Y[1])
    # Re-enforce clean outline along cloak bottom wave
    for bx, by in [(4, 37), (4, 38), (5, 39), (6, 39), (7, 38), (8, 38), (9, 38), (10, 39), (11, 39), (12, 38), (13, 38), (14, 37)]:
        put_px(img, bx, by, Y[0])

    # Oak fork peg tip peeking through cloak loop at (8, 11)
    put_px(img, 8, 11, W[5])
    put_px(img, 9, 11, W[3])
    put_px(img, 8, 12, W[0])

    # 7. Wide Green Cap perched on Right Fork (x = 17..30, y = 5..16)
    # In 3/4 top-down view, we see the broad oval green brim AND the puffy rounded crown on top!
    # Wide brim polygon/ellipse (tilted slightly on the fork)
    brim_pts = [
        (17, 11), (19, 9), (24, 8), (28, 9), (30, 12),
        (29, 15), (25, 16), (20, 16), (17, 14)
    ]
    draw.polygon(brim_pts, fill=G[2], outline=G[0])

    # Shade wide brim top surface (lit top-left, shaded bottom-right)
    for y in range(9, 16):
        for x in range(18, 30):
            c = img.getpixel((x, y))
            if c[3] == 255 and c != G[0]:
                if x + y < 32:
                    put_px(img, x, y, G[4])
                elif x + y < 36:
                    put_px(img, x, y, G[3])
                elif x + y < 40:
                    put_px(img, x, y, G[2])
                else:
                    put_px(img, x, y, G[1])

    # Crown of the wide green cap rising above brim (x = 19..28, y = 5..12)
    crown_pts = [
        (19, 10), (20, 7), (22, 5), (26, 5), (28, 7),
        (28, 11), (25, 12), (21, 12)
    ]
    draw.polygon(crown_pts, fill=G[3], outline=G[0])

    # Shade the 3/4 top plane of the cap crown (bright highlight top-left, band at base)
    for y in range(6, 12):
        for x in range(20, 28):
            c = img.getpixel((x, y))
            if c[3] == 255 and c != G[0]:
                if y <= 7 and x <= 24:
                    put_px(img, x, y, G[5])
                elif y <= 8 and x <= 25:
                    put_px(img, x, y, G[4])
                elif y == 11:
                    # Darker hatband / crease where crown meets wide brim
                    put_px(img, x, y, G[1])
                elif x >= 26:
                    put_px(img, x, y, G[2])
                else:
                    put_px(img, x, y, G[3])

    # Crisp specular highlight dot on cap crown & feather/buckle accent
    put_px(img, 22, 6, G[5])
    put_px(img, 23, 6, G[5])
    put_px(img, 21, 7, G[5])
    # Small yellow/gold hatband buckle or trim detail on left side of cap
    put_px(img, 20, 10, Y[4])
    put_px(img, 21, 11, Y[3])

    return img


def build_malt_shovel_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = random.Random(42)

    W = PAL["wood"]
    CW = PAL["cedar"]
    Y = PAL["yellow"]
    OR = PAL["orange"]
    R = PAL["red"]
    ST = PAL["steel"]
    SH = PAL["asphalt"]

    # 1. Soft opaque contact shadow on floor under hopper & projecting chute
    draw.rectangle([4, 27, 27, 29], fill=SH[1])
    draw.rectangle([3, 28, 28, 29], fill=SH[1])
    draw.rectangle([5, 28, 26, 29], fill=SH[0])
    # Extra contact shadow under front sliding chute
    draw.rectangle([11, 29, 20, 30], fill=SH[0])

    # 2. Short sturdy wooden feet at corners (x = 4..8 and x = 23..27, y = 24..29)
    # Left front foot
    draw.rectangle([4, 24, 8, 29], fill=W[3], outline=W[0])
    put_px(img, 5, 25, W[5])
    put_px(img, 5, 26, W[4])
    put_px(img, 5, 27, W[4])
    put_px(img, 6, 25, W[4])
    put_px(img, 7, 26, W[2])
    put_px(img, 7, 27, W[1])
    put_px(img, 7, 28, W[1])

    # Right front foot
    draw.rectangle([23, 24, 27, 29], fill=W[2], outline=W[0])
    put_px(img, 24, 25, W[4])
    put_px(img, 24, 26, W[3])
    put_px(img, 24, 27, W[3])
    put_px(img, 25, 26, W[2])
    put_px(img, 26, 25, W[1])
    put_px(img, 26, 26, W[1])
    put_px(img, 26, 27, W[1])
    put_px(img, 26, 28, W[1])

    # Back corner feet hints peeking at outer edges (3/4 depth)
    draw.rectangle([3, 20, 5, 24], fill=W[2], outline=W[0])
    draw.rectangle([26, 20, 28, 24], fill=W[1], outline=W[0])

    # 3. Tapered Wooden Hopper Front Body (y = 13..26)
    # Broad square rim above (x = 2..29 at y = 13) tapering inward to (x = 6..25 at y = 25)
    hopper_front = [
        (2, 13), (29, 13),
        (26, 25), (5, 25)
    ]
    draw.polygon(hopper_front, fill=W[3], outline=W[0])

    # Horizontal plank seams & tapered vertical bevel shading on hopper front
    for y in range(14, 25):
        # Compute left and right inner x bounds for row y
        t = (y - 13) / 12.0
        lx = int(round(2 + 3 * t))
        rx = int(round(29 - 3 * t))
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                put_px(img, x, y, W[0])
            elif x == lx + 1:
                # Left chamfered corner post highlight
                put_px(img, x, y, W[5])
            elif x == lx + 2:
                put_px(img, x, y, W[4])
            elif x == rx - 1:
                # Right chamfered corner post shadow
                put_px(img, x, y, W[1])
            elif x == rx - 2:
                put_px(img, x, y, W[2])
            else:
                # Main tapered front planks
                if y in (17, 21):
                    # Plank groove line
                    put_px(img, x, y, W[1] if x > 16 else W[2])
                elif y in (18, 22):
                    # Top edge of lower plank catches slight top-left light
                    put_px(img, x, y, W[4] if x < 18 else W[3])
                else:
                    # Subtle left-to-right gradient across hopper face
                    if x < 11:
                        put_px(img, x, y, W[4])
                    elif x < 21:
                        put_px(img, x, y, W[3])
                    else:
                        put_px(img, x, y, W[2])

    # Bottom wooden apron beam under tapered hopper (x = 5..26, y = 24..26)
    draw.rectangle([5, 24, 26, 26], fill=W[2], outline=W[0])
    for x in range(6, 26):
        put_px(img, x, 25, W[3] if x < 16 else W[1])

    # Iron corner brackets reinforcing the hopper corners
    for bx in (4, 26):
        put_px(img, bx, 15, ST[2])
        put_px(img, bx + (1 if bx == 4 else -1), 15, ST[4] if bx == 4 else ST[1])
    put_px(img, 6, 23, ST[3])
    put_px(img, 7, 23, ST[4])
    put_px(img, 24, 23, ST[2])
    put_px(img, 25, 23, ST[1])

    # 4. Broad Square Top Wooden Rim (3/4 top-down perspective plane: y = 3..14)
    # Outer square rim in 3/4 projection:
    # Back edge y = 4, x = 5..26
    # Front edge y = 13, x = 2..29 (trapezoid foreshortened square top)
    rim_outer = [(5, 4), (26, 4), (29, 12), (29, 14), (2, 14), (2, 12)]
    draw.polygon(rim_outer, fill=CW[3], outline=W[0])

    # Front lip thickness of the wooden rim (y = 12..14, x = 2..29)
    for x in range(3, 29):
        put_px(img, x, 12, CW[5] if x < 18 else CW[4])
        put_px(img, x, 13, W[4] if x < 16 else W[3])
        put_px(img, x, 14, W[0])

    # Left & right side rim rails (top surface of broad square wooden rim)
    for y in range(5, 12):
        t = (y - 4) / 8.0
        lx = int(round(5 - 3 * t))
        rx = int(round(26 + 3 * t))
        put_px(img, lx, y, W[0])
        put_px(img, lx + 1, y, CW[5])
        put_px(img, lx + 2, y, CW[4])
        put_px(img, rx - 2, y, CW[3])
        put_px(img, rx - 1, y, CW[2])
        put_px(img, rx, y, W[0])

    # Back rim rail (y = 4..5)
    for x in range(6, 26):
        put_px(img, x, 5, CW[4] if x < 17 else CW[3])

    # Inner dark wooden wall border around malt opening
    inner_rim = [(7, 6), (24, 6), (26, 11), (5, 11)]
    draw.polygon(inner_rim, fill=W[1], outline=W[0])

    # 5. Mound of Golden Malt Heaped Above the Rim (y = 1..11, x = 5..26)
    # Heaped dome breaks ABOVE the back rim (y=1..5) and fills the entire interior hopper opening (y=6..11)
    malt_poly = [
        (5, 11), (5, 8), (7, 5), (10, 3), (13, 2),
        (18, 2), (21, 3), (24, 5), (26, 8), (26, 11)
    ]
    draw.polygon(malt_poly, fill=Y[3], outline=Y[0])

    # Volumetric shading + granular golden malt kernel texture across mound
    cx_m, cy_m = 13.5, 5.0
    for y in range(2, 12):
        for x in range(5, 27):
            c = img.getpixel((x, y))
            if c[3] == 255 and c != Y[0]:
                # Distance from top-left highlight peak
                dist = math.hypot((x - cx_m) * 0.75, (y - cy_m) * 1.35)
                if dist < 3.2:
                    base_idx = 5
                elif dist < 5.8:
                    base_idx = 4
                elif dist < 8.5:
                    base_idx = 3
                elif dist < 10.8:
                    base_idx = 2
                else:
                    base_idx = 1

                # Add crisp individual malt grain texture (dithered kernel highlights/shadows)
                grain = (x * 7 + y * 13 + rng.randint(0, 2)) % 5
                if grain == 0 and base_idx < 5:
                    col = Y[base_idx + 1]
                elif grain == 1 and base_idx > 1:
                    col = OR[min(base_idx + 1, 4)]  # warm toasted amber malt kernels
                else:
                    col = Y[base_idx]
                put_px(img, x, y, col)

    # Re-establish crisp front inner rim edge at y = 11..12 where malt meets front wood lip
    for x in range(5, 27):
        put_px(img, x, 11, Y[1] if x > 18 else Y[2])
    put_px(img, 5, 11, W[0])
    put_px(img, 26, 11, W[0])

    # Extra bright specular clusters on golden malt peak
    for gx, gy in [(12, 3), (14, 3), (11, 4), (13, 4), (15, 4), (10, 5), (12, 5), (16, 5)]:
        put_px(img, gx, gy, Y[5])
    # Warm golden-orange crevices on lower right slope of malt mound
    for gx, gy in [(20, 8), (22, 8), (21, 9), (23, 9), (24, 10), (19, 10)]:
        put_px(img, gx, gy, OR[2])

    # 6. Red Sliding Chute Projecting from the Tapered Front (x = 10..21, y = 16..30)
    # Consists of:
    # A) Vertical red sliding gate / housing mounted on tapered front (x = 11..20, y = 15..23)
    # B) Angled red open-top spout / chute projecting forward & downward in 3/4 view (x = 10..21, y = 21..30)

    # Side wooden/metal guide rails flanking the sliding gate
    draw.rectangle([10, 15, 11, 23], fill=ST[2], outline=ST[0])
    put_px(img, 10, 16, ST[4])
    put_px(img, 10, 19, ST[4])
    draw.rectangle([20, 15, 21, 23], fill=ST[1], outline=ST[0])
    put_px(img, 20, 16, ST[3])
    put_px(img, 20, 19, ST[3])

    # A) Vertical Red Sliding Gate Plate with pull handle at top (x = 11..20, y = 15..22)
    draw.rectangle([11, 15, 20, 22], fill=R[3], outline=R[0])
    for y in range(16, 22):
        for x in range(12, 20):
            if y == 16:
                put_px(img, x, y, R[5] if x < 17 else R[4])
            elif x == 12:
                put_px(img, x, y, R[4])
            elif x == 19:
                put_px(img, x, y, R[1])
            else:
                put_px(img, x, y, R[3] if x < 17 else R[2])

    # Red gate top pull-bar / handle projecting slightly
    draw.rectangle([13, 14, 18, 16], fill=R[4], outline=R[0])
    put_px(img, 14, 14, R[5])
    put_px(img, 15, 14, R[5])
    put_px(img, 16, 14, R[4])
    put_px(img, 17, 15, R[2])

    # B) Projecting Red Sliding Chute / Spout extending forward from gate opening (y = 21..30)
    # In 3/4 view, the chute projects down-front: open trough top plane + red raised side walls + front lip
    chute_outer = [
        (11, 21), (20, 21),
        (21, 27), (21, 29),
        (10, 29), (10, 27)
    ]
    draw.polygon(chute_outer, fill=R[2], outline=R[0])

    # Left raised chute wall (top edge lit R[5]/R[4], outer side R[3])
    for y in range(22, 29):
        put_px(img, 10, y, R[0])
        put_px(img, 11, y, R[5] if y < 27 else R[4])
        put_px(img, 12, y, R[3])

    # Right raised chute wall (top edge R[4]/R[3], outer shaded side R[1])
    for y in range(22, 29):
        put_px(img, 19, y, R[1])
        put_px(img, 20, y, R[4] if y < 26 else R[2])
        put_px(img, 21, y, R[0])

    # Interior trough bed of projecting red chute (x = 13..18, y = 22..27)
    for y in range(22, 28):
        for x in range(13, 19):
            if y == 22:
                # Shadow cast under sliding gate into trough
                put_px(img, x, y, R[1])
            else:
                put_px(img, x, y, R[2] if x > 15 else R[3])

    # Trickle of golden malt grains resting inside the open red chute trough!
    for gx, gy, gc in [
        (14, 23, Y[3]), (15, 23, Y[4]), (16, 23, Y[2]),
        (14, 24, Y[4]), (15, 24, Y[5]), (16, 24, Y[3]), (17, 24, Y[2]),
        (15, 25, Y[4]), (16, 25, Y[3]), (14, 26, Y[3])
    ]:
        put_px(img, gx, gy, gc)

    # Front thickness of the projecting red chute spout mouth (y = 27..29, x = 10..21)
    for x in range(11, 21):
        put_px(img, x, 27, R[4] if x < 16 else R[3])
        put_px(img, x, 28, R[2] if x < 16 else R[1])
        put_px(img, x, 29, R[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-coat-tree": (build_coat_tree(), (32, 48)),
        "fa-malt-shovel-bin": (build_malt_shovel_bin(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_image(img, sprite_id)
        out_path = Path(out_dir) / f"{sprite_id}.png"
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()