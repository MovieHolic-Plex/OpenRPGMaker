import math
import os
import pathlib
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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def col(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def set_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def set_pixels(img, coords, rgba):
    for x, y in coords:
        set_px(img, x, y, rgba)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_tied_cauliflower_pair():
    """
    32x16 px 3/4 top-down sprite: two plump round white cauliflower heads sitting
    side-by-side with bumpy white curds facing upward, cupped below by broad folded
    green leaves, and joined at their short lower stems by one short piece of twine.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under both round heads and center tie
    shadow = col("ink", 0)
    draw.line([(4, 14), (27, 14)], fill=shadow)
    draw.line([(6, 15), (12, 15)], fill=shadow)
    draw.line([(14, 15), (17, 15)], fill=shadow)
    draw.line([(19, 15), (25, 15)], fill=shadow)

    # Shorthands for ramps
    f0, f1, f2, f3, f4, f5, f6 = [col("foliage", i) for i in range(7)]
    w0, w1, w2, w3, w4, w5, w6 = [col("white", i) for i in range(7)]
    cr0, cr1, cr2, cr3, cr4, cr5, cr6 = [col("cream", i) for i in range(7)]
    m2, m3, m4, m5, m6 = [col("midori", i) for i in (2, 3, 4, 5, 6)]
    st0, st1, st2, st3, st4, st5 = [col("straw", i) for i in range(6)]

    # 2. Outer/back wrapper leaves cupping each round head
    # Left head outer leaf frame (x=1..15, y=4..13)
    draw.polygon([(2, 5), (4, 3), (13, 4), (15, 6), (14, 12), (12, 13), (4, 13), (1, 10), (1, 6)], fill=f0)
    draw.polygon([(2, 6), (4, 4), (13, 5), (14, 7), (13, 12), (4, 12), (2, 10)], fill=f3)
    # Lit outer-left leaf cheek
    set_pixels(img, [(2, 5), (3, 4)], f0)
    set_pixels(img, [(2, 6), (2, 7), (3, 5), (3, 6)], f5)
    set_pixels(img, [(2, 8), (2, 9), (3, 7), (3, 8)], f4)
    set_pixels(img, [(2, 10), (3, 9), (3, 10)], f3)
    # Inner-right tucked leaf of left head
    set_pixels(img, [(13, 5), (14, 6), (14, 7)], f3)
    set_pixels(img, [(14, 8), (14, 9), (14, 10)], f2)
    set_pixels(img, [(15, 5), (15, 6), (15, 7), (15, 8), (15, 9), (15, 10)], f0)

    # Right head outer leaf frame (x=16..30, y=4..13)
    draw.polygon([(16, 6), (18, 4), (27, 3), (29, 5), (30, 6), (30, 10), (27, 13), (19, 13), (17, 12)], fill=f0)
    draw.polygon([(17, 7), (18, 5), (27, 4), (29, 6), (29, 10), (27, 12), (18, 12)], fill=f2)
    # Lit inner-left leaf tip of right head
    set_pixels(img, [(16, 5), (16, 6), (16, 7), (16, 8), (16, 9), (16, 10)], f1)
    set_pixels(img, [(17, 5), (17, 6)], f5)
    set_pixels(img, [(17, 7), (17, 8), (18, 6)], f4)
    set_pixels(img, [(17, 9), (17, 10)], f3)
    # Shaded far-right outer leaf cheek
    set_pixels(img, [(28, 5), (28, 6)], f4)
    set_pixels(img, [(28, 7), (28, 8), (29, 6), (29, 7)], f3)
    set_pixels(img, [(28, 9), (29, 8), (29, 9), (29, 10)], f2)
    set_pixels(img, [(28, 10), (28, 11), (27, 12)], f1)

    # 3. Bumpy white cauliflower curd domes facing upward (top plane)
    # Left curd dome (x=3..13, y=1..9)
    draw.ellipse([3, 1, 13, 9], fill=w5)
    # Clean material-matched top dome outline (white[0] & cream[0])
    set_pixels(img, [(3, 1), (4, 1), (12, 1), (13, 1), (3, 2), (13, 2), (3, 8), (3, 9), (13, 8), (13, 9)], (0, 0, 0, 0))
    # Restore outer leaf pixels where ellipse bounding corners were cleared
    set_pixels(img, [(3, 8), (3, 9)], f4)
    set_pixels(img, [(13, 8), (13, 9)], f3)
    # Scalloped upper dome outline
    set_pixels(img, [(5, 1), (6, 1), (7, 1), (8, 1), (9, 1)], w0)
    set_pixels(img, [(10, 1), (11, 2), (12, 3)], cr0)
    set_pixels(img, [(4, 2), (3, 3), (3, 4)], w0)
    set_px(img, 10, 1, cr0)
    set_px(img, 11, 1, (0, 0, 0, 0))

    # Sculpt 6 distinct rounded floret clusters inside left curd dome (x=4..12, y=2..8)
    # Top-left & crown florets (brightest)
    set_pixels(img, [(5, 2), (6, 2), (7, 2), (8, 2), (4, 3), (5, 3), (7, 3)], w6)
    set_pixels(img, [(9, 2), (8, 3), (4, 4), (5, 4)], cr6)
    # Top-right floret
    set_pixels(img, [(10, 2), (10, 3)], w5)
    set_pixels(img, [(11, 3), (10, 4), (11, 4)], w4)
    set_px(img, 12, 4, w3)
    # Center-front prominent curd mound
    set_pixels(img, [(7, 5), (8, 5), (4, 5)], w6)
    set_pixels(img, [(6, 5), (6, 6), (7, 6), (4, 6), (5, 6)], w5)
    set_pixels(img, [(8, 6), (9, 6), (7, 7), (8, 7), (5, 7)], w4)
    # Right-lower florets
    set_pixels(img, [(10, 5), (11, 5)], cr5)
    set_pixels(img, [(10, 6), (11, 6), (9, 7), (10, 7)], w3)
    set_pixels(img, [(12, 5), (12, 6), (11, 7), (12, 7)], w2)
    # Internal floret dimple crevices for unmistakable bumpy cauliflower texture
    set_pixels(img, [(6, 3), (9, 3), (5, 5), (8, 4), (11, 4), (6, 7), (9, 6)], w3)
    set_pixels(img, [(6, 4), (9, 4), (10, 5), (9, 7)], w2)
    set_pixels(img, [(6, 4), (9, 5)], w1)

    # Right curd dome (x=18..28, y=1..9) - distinct organic floret arrangement
    draw.ellipse([18, 1, 28, 9], fill=w5)
    set_pixels(img, [(18, 1), (19, 1), (27, 1), (28, 1), (18, 2), (28, 2)], (0, 0, 0, 0))
    set_pixels(img, [(18, 8), (18, 9)], f4)
    set_pixels(img, [(28, 8), (28, 9)], f2)
    # Scalloped upper dome outline
    set_pixels(img, [(21, 1), (22, 1), (23, 1), (20, 2), (19, 3), (18, 4)], w0)
    set_pixels(img, [(24, 1), (25, 1), (26, 2), (27, 3), (28, 4)], cr0)
    set_px(img, 20, 1, (0, 0, 0, 0))
    set_px(img, 26, 1, (0, 0, 0, 0))

    # Sculpt 6 bumpy floret clusters inside right curd dome (x=19..27, y=2..8)
    # Upper-left & crown florets
    set_pixels(img, [(21, 2), (22, 2), (20, 3), (21, 3), (19, 4), (20, 4)], w6)
    set_pixels(img, [(23, 2), (22, 3), (21, 4)], cr6)
    # Upper-right floret
    set_pixels(img, [(24, 2), (25, 2), (24, 3)], w5)
    set_pixels(img, [(25, 3), (26, 3), (25, 4), (26, 4)], w4)
    set_px(img, 27, 4, w2)
    # Lower-left & center plump florets
    set_pixels(img, [(20, 5), (23, 5)], w6)
    set_pixels(img, [(19, 5), (21, 5), (19, 6), (20, 6), (23, 6), (24, 5)], w5)
    set_pixels(img, [(21, 6), (24, 6), (20, 7), (21, 7), (23, 7), (24, 7)], w4)
    # Shaded right-side florets
    set_pixels(img, [(25, 5), (26, 5)], cr4)
    set_pixels(img, [(25, 6), (26, 6), (25, 7)], w3)
    set_pixels(img, [(27, 5), (27, 6), (26, 7), (27, 7)], w2)
    # Floret dimple crevices
    set_pixels(img, [(23, 3), (19, 5), (22, 5), (25, 4), (22, 7)], w3)
    set_pixels(img, [(22, 4), (25, 5), (22, 6), (25, 7)], w2)
    set_pixels(img, [(22, 4), (25, 6)], w1)

    # 4. Broad folded green front wrapper leaves (3/4 front face cupping below domes)
    # Left head front-left folded leaf & midrib
    set_pixels(img, [(3, 8), (4, 8), (5, 8), (6, 9)], f5)
    set_pixels(img, [(3, 9), (4, 9), (5, 9), (6, 10), (7, 10), (4, 10), (4, 11)], f4)
    set_pixels(img, [(5, 11), (6, 12), (7, 12), (8, 12), (3, 11)], f3)
    # Pale green central leaf rib curving toward base
    set_pixels(img, [(5, 10), (6, 11)], f6)
    set_pixels(img, [(7, 11), (8, 12)], f5)
    # Left head front-right overlapping leaf
    set_pixels(img, [(10, 8), (11, 8), (12, 8), (9, 9)], f4)
    set_pixels(img, [(8, 9), (10, 9), (11, 9), (9, 10), (10, 10), (11, 10), (12, 9)], f3)
    set_pixels(img, [(10, 11), (11, 11), (12, 10), (12, 11), (11, 12)], f2)
    # Diagonal fold crease between overlapping front leaves
    set_pixels(img, [(8, 10), (9, 11), (10, 12)], f1)
    # Left head bottom leaf outline
    set_pixels(img, [(2, 11), (3, 12), (4, 13), (5, 13), (6, 13), (7, 13), (8, 13), (9, 13), (10, 13), (11, 13)], f0)

    # Right head front-left folded leaf & midrib
    set_pixels(img, [(19, 8), (20, 8), (21, 8), (22, 9)], f5)
    set_pixels(img, [(18, 9), (19, 9), (20, 9), (21, 9), (19, 10), (20, 10), (22, 10)], f4)
    set_pixels(img, [(19, 11), (20, 11), (20, 12), (21, 12), (22, 11)], f3)
    # Pale leaf rib curving left toward tied stem
    set_pixels(img, [(21, 10), (20, 11)], f6)
    set_pixels(img, [(19, 12)], f5)
    # Right head front-right overlapping shaded leaf
    set_pixels(img, [(25, 8), (26, 8), (27, 8)], f4)
    set_pixels(img, [(24, 9), (25, 9), (26, 9), (24, 10), (25, 10)], f3)
    set_pixels(img, [(26, 10), (27, 9), (27, 10), (24, 11), (25, 11), (26, 11), (23, 12), (24, 12), (25, 12)], f2)
    set_pixels(img, [(26, 12), (27, 11), (28, 11)], f1)
    # Fold crease
    set_pixels(img, [(23, 9), (23, 10), (22, 11), (22, 12)], f1)
    # Right head bottom leaf outline
    set_pixels(img, [(20, 13), (21, 13), (22, 13), (23, 13), (24, 13), (25, 13), (26, 13), (27, 13), (28, 12), (29, 11)], f0)

    # 5. Short pale-green stems meeting at bottom center + one short piece of twine
    # Left short cut stem angling slightly inward (x=12..14, y=11..13)
    set_pixels(img, [(12, 11), (13, 11)], m6)
    set_pixels(img, [(12, 12), (13, 12)], m5)
    set_pixels(img, [(12, 13), (13, 13)], m3)
    # Right short cut stem angling slightly inward (x=17..19, y=11..13)
    set_pixels(img, [(18, 11), (19, 11)], m5)
    set_pixels(img, [(18, 12), (19, 12)], m4)
    set_pixels(img, [(18, 13), (19, 13)], m2)

    # Short piece of straw/hemp twine wrapping across the two stems (x=14..17, y=10..14)
    set_pixels(img, [(14, 10), (15, 10), (16, 10), (17, 10)], st0)
    # Upper cord & lit knot bump
    set_px(img, 14, 11, st4)
    set_px(img, 15, 11, st5)
    set_px(img, 16, 11, st4)
    set_px(img, 17, 11, st3)
    # Lower cord & shaded knot
    set_px(img, 14, 12, st3)
    set_px(img, 15, 12, st4)
    set_px(img, 16, 12, st2)
    set_px(img, 17, 12, st2)
    # Short twine tail tips & bottom twine outline
    set_px(img, 14, 13, st3)
    set_pixels(img, [(15, 13), (16, 13)], st0)
    set_px(img, 17, 13, st2)
    set_pixels(img, [(13, 14), (14, 14), (17, 14), (18, 14)], st0)

    return img


def draw_gingerbread_mitten(img, bx):
    """
    Draws one crisp 9x10 gingerbread mitten cookie (at x = bx..bx+8, y = 2..11)
    with a rounded 5px hand pouch, a distinct angled 2px thumb separated by a 1px
    notch, a 2px-thick snowy white icing cuff stripe, and a 3/4 baked lower edge.
    """
    # Gingerbread ramp (floorwood)
    g0, g1, g2, g3, g4, g5 = [col("floorwood", i) for i in range(6)]
    # White icing ramp (white)
    w0, w2, w3, w4, w5, w6 = [col("white", i) for i in (0, 2, 3, 4, 5, 6)]

    # y=2: rounded fingertip top outline
    set_pixels(img, [(bx + 2, 2), (bx + 3, 2), (bx + 4, 2)], g0)

    # y=3: 3px rounded dome crown
    set_px(img, bx + 1, 3, g0)
    set_pixels(img, [(bx + 2, 3), (bx + 3, 3)], g5)
    set_px(img, bx + 4, 3, g4)
    set_px(img, bx + 5, 3, g0)

    # y=4: 5px upper hand + thumb top outline
    set_px(img, bx + 0, 4, g0)
    set_pixels(img, [(bx + 1, 4), (bx + 2, 4)], g5)
    set_pixels(img, [(bx + 3, 4), (bx + 4, 4)], g4)
    set_px(img, bx + 5, 4, g3)
    set_pixels(img, [(bx + 6, 4), (bx + 7, 4)], g0)

    # y=5: 5px hand + 1px dark cleft notch (bx+6) + bright angled thumb tip (bx+7)
    set_px(img, bx + 0, 5, g0)
    set_px(img, bx + 1, 5, g5)
    set_pixels(img, [(bx + 2, 5), (bx + 3, 5), (bx + 4, 5)], g4)
    set_px(img, bx + 5, 5, g3)
    set_px(img, bx + 6, 5, g0)
    set_px(img, bx + 7, 5, g5)
    set_px(img, bx + 8, 5, g0)

    # y=6: 5px palm smoothly joined to 2px protruding thumb (bx+6, bx+7)
    set_px(img, bx + 0, 6, g0)
    set_px(img, bx + 1, 6, g5)
    set_pixels(img, [(bx + 2, 6), (bx + 3, 6)], g4)
    set_pixels(img, [(bx + 4, 6), (bx + 5, 6)], g3)
    set_px(img, bx + 6, 6, g5)
    set_px(img, bx + 7, 6, g4)
    set_px(img, bx + 8, 6, g0)

    # y=7: lower palm + thumb base curving back inward
    set_px(img, bx + 0, 7, g0)
    set_pixels(img, [(bx + 1, 7), (bx + 2, 7), (bx + 3, 7)], g4)
    set_pixels(img, [(bx + 4, 7), (bx + 5, 7)], g3)
    set_px(img, bx + 6, 7, g2)
    set_px(img, bx + 7, 7, g0)

    # y=8: 5px brown gingerbread wrist notch above cuff (open space under thumb)
    set_px(img, bx + 0, 8, g0)
    set_pixels(img, [(bx + 1, 8), (bx + 2, 8)], g4)
    set_pixels(img, [(bx + 3, 8), (bx + 4, 8)], g3)
    set_px(img, bx + 5, 8, g2)
    set_px(img, bx + 6, 8, g0)

    # y=9: thick white icing cuff stripe (upper row)
    set_px(img, bx + 0, 9, w0)
    set_pixels(img, [(bx + 1, 9), (bx + 2, 9)], w6)
    set_px(img, bx + 3, 9, w5)
    set_px(img, bx + 4, 9, w4)
    set_px(img, bx + 5, 9, w3)
    set_px(img, bx + 6, 9, w0)

    # y=10: thick white icing cuff stripe (lower piped row)
    set_px(img, bx + 0, 10, w0)
    set_px(img, bx + 1, 10, w4)
    set_px(img, bx + 2, 10, w6)
    set_px(img, bx + 3, 10, w5)
    set_px(img, bx + 4, 10, w3)
    set_px(img, bx + 5, 10, w2)
    set_px(img, bx + 6, 10, w0)

    # y=11: 3/4 front-facing baked gingerbread cookie thickness below cuff
    set_px(img, bx + 0, 11, g0)
    set_px(img, bx + 1, 11, g3)
    set_pixels(img, [(bx + 2, 11), (bx + 3, 11)], g2)
    set_pixels(img, [(bx + 4, 11), (bx + 5, 11)], g1)
    set_px(img, bx + 6, 11, g0)


def draw_gingerbread_mitten_tray():
    """
    32x16 px 3/4 top-down sprite: a flat rectangular wooden tray with raised rims
    and visible front face holding three golden-brown gingerbread mitten cookies
    side-by-side with clear protruding thumbs and thick white icing cuffs.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wd0, wd1, wd2, wd3, wd4, wd5, wd6 = [col("wood", i) for i in range(7)]
    dw1, dw2, dw3 = [col("darkwood", i) for i in (1, 2, 3)]
    shadow = col("ink", 0)

    # 1. Soft opaque contact shadow under the wooden tray
    draw.line([(2, 15), (29, 15)], fill=shadow)

    # 2. Wooden tray outer silhouette & darkwood outline (x=0..31, y=0..14)
    draw.line([(2, 0), (29, 0)], fill=wd0)
    draw.rectangle([1, 1, 30, 14], fill=wd0)
    draw.rectangle([0, 2, 31, 13], fill=wd0)

    # 3. Raised wooden tray rims (top plane, lit from top-left)
    # Back rim top (y=1)
    draw.line([(2, 1), (10, 1)], fill=wd6)
    draw.line([(11, 1), (22, 1)], fill=wd5)
    draw.line([(23, 1), (29, 1)], fill=wd4)
    # Left rim top (x=1, y=2..11)
    draw.line([(1, 2), (1, 6)], fill=wd6)
    draw.line([(1, 7), (1, 11)], fill=wd5)
    # Right rim top (x=30, y=2..11)
    draw.line([(30, 2), (30, 6)], fill=wd4)
    draw.line([(30, 7), (30, 11)], fill=wd3)

    # 4. Recessed dark wooden tray interior bed (x=2..29, y=2..11) for high cookie contrast
    draw.rectangle([2, 2, 29, 11], fill=dw2)
    # Top and left inner drop shadow from raised tray rim
    draw.line([(2, 2), (29, 2)], fill=dw1)
    draw.line([(2, 2), (2, 11)], fill=dw1)
    # Subtle horizontal wood plank seams & warm wood grain on tray floor
    draw.line([(3, 6), (29, 6)], fill=dw1)
    set_pixels(img, [(10, 4), (11, 4), (19, 3), (20, 3), (9, 9), (10, 9), (28, 8), (29, 8)], dw3)

    # 5. Three clear gingerbread mitten cookies sitting side-by-side on the tray
    for bx in (2, 11, 20):
        draw_gingerbread_mitten(img, bx)

    # 6. Front wooden tray rim top lip (y=12) + 3/4 front vertical wooden wall (y=13)
    # Front rim top plane (y=12)
    draw.line([(1, 12), (7, 12)], fill=wd6)
    draw.line([(8, 12), (18, 12)], fill=wd5)
    draw.line([(19, 12), (25, 12)], fill=wd4)
    draw.line([(26, 12), (30, 12)], fill=wd3)

    # Front 3/4 face (y=13) showing tray thickness, corner joinery, and wood grain
    draw.line([(1, 13), (9, 13)], fill=wd3)
    draw.line([(10, 13), (21, 13)], fill=wd2)
    draw.line([(22, 13), (30, 13)], fill=wd1)
    # Wood grain highlights & dark dovetail corner pins on front face
    set_pixels(img, [(4, 13), (5, 13)], wd4)
    set_pixels(img, [(14, 13), (15, 13)], wd3)
    set_pixels(img, [(7, 13), (19, 13)], wd1)
    set_pixels(img, [(2, 13), (29, 13)], dw1)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-tied-cauliflower-pair": (draw_tied_cauliflower_pair(), (32, 16)),
        "fa-market-gingerbread-mitten-tray": (draw_gingerbread_mitten_tray(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()