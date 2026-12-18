import sys
import os
import math
import random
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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            put(img, x, y, col)


def ellipse_fill(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(rx, 0.5)
            dy = (y - cy) / max(ry, 0.5)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def validate_image(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: must be 32x32 RGBA")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal color {(r,g,b)} at ({x},{y})")


def draw_polar_bear_bookstand():
    """
    fa-polar-bear-bookstand: 32x32
    Seated white marble bear statue holding a broad open blue book on raised paws,
    with squared hind feet merging into a dark stone plinth. Strict 3/4 top-down view.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    w = PAL["white"]      # 0..6 marble white
    cw = PAL["coolwhite"] # 0..5 cool marble veins/shadows
    st = PAL["pavement"]  # 0..6 dark stone plinth
    asph = PAL["asphalt"] # 0..5 darkest stone base & shadow
    bl = PAL["blue"]      # 0..5 blue book cover
    cr = PAL["cream"]     # 0..6 book pages
    yl = PAL["yellow"]    # 0..5 gold bookmark / trim

    # 1. Soft opaque contact shadow on ground around plinth
    hline(img, 5, 26, 30, asph[0])
    hline(img, 3, 28, 29, asph[0])
    hline(img, 3, 28, 28, asph[1])

    # 2. Dark stone plinth in 3/4 view (top plane y=22..25, front face y=26..29)
    # Plinth top plane
    rect(img, 4, 22, 27, 25, st[3])
    hline(img, 5, 26, 22, st[4])  # back top edge lit
    hline(img, 5, 16, 23, st[4])  # top-left light
    rect(img, 19, 23, 26, 25, st[2])  # right side of top plane shaded
    # Plinth outline top
    hline(img, 4, 27, 21, st[0])
    vline(img, 3, 22, 28, st[0])
    vline(img, 28, 22, 28, st[0])

    # Plinth front face (y=26..28, bottom outline y=29)
    hline(img, 4, 27, 25, st[4])  # front bevel highlight
    hline(img, 18, 27, 25, st[3])
    rect(img, 4, 26, 27, 28, st[1])
    rect(img, 5, 26, 15, 27, st[2])  # left front slightly lighter
    rect(img, 21, 26, 27, 28, asph[1])  # right front deeper shadow
    # Carved recessed panel on front of plinth
    rect(img, 9, 27, 22, 27, asph[1])
    hline(img, 9, 21, 26, st[0])
    hline(img, 4, 27, 29, st[0])  # bottom outline of plinth

    # 3. Seated Marble Bear Lower Body & Squared Hind Feet merging into plinth
    # Seated haunches/hips behind hind feet (x=7..24, y=17..23)
    rect(img, 7, 18, 24, 23, w[3])
    rect(img, 8, 18, 15, 22, w[4])
    rect(img, 18, 18, 24, 23, w[2])
    vline(img, 6, 19, 23, w[0])
    vline(img, 25, 19, 23, w[0])

    # Squared marble hind feet extending forward onto plinth top (left x=6..12, right x=19..25, y=20..24)
    # Left squared hind foot (lit from top-left)
    rect(img, 6, 20, 12, 24, w[4])
    hline(img, 7, 11, 20, w[6])  # top plane of squared foot
    hline(img, 7, 11, 21, w[5])
    rect(img, 7, 22, 11, 23, w[3])  # front face of squared foot
    # Carved toe grooves on squared block foot
    put(img, 8, 23, w[1])
    put(img, 10, 23, w[1])
    # Merging seam into stone plinth (chiseled transition)
    hline(img, 6, 12, 24, st[4])
    put(img, 6, 24, st[2])
    put(img, 12, 24, w[1])
    vline(img, 6, 20, 23, w[0])
    vline(img, 12, 21, 23, w[1])
    hline(img, 7, 11, 19, w[1])

    # Right squared hind foot (shaded side)
    rect(img, 19, 20, 25, 24, w[3])
    hline(img, 20, 24, 20, w[5])  # top plane
    hline(img, 20, 24, 21, w[4])
    rect(img, 20, 22, 24, 23, w[2])  # front face
    put(img, 21, 23, w[0])
    put(img, 23, 23, w[0])
    # Merging seam into plinth
    hline(img, 19, 25, 24, st[3])
    put(img, 25, 24, st[1])
    vline(img, 25, 20, 23, w[0])
    vline(img, 19, 21, 23, w[1])
    hline(img, 20, 24, 19, w[1])

    # Bear belly / seated lower torso between hind feet (x=13..18, y=18..23)
    rect(img, 13, 18, 18, 23, w[2])
    rect(img, 13, 19, 15, 22, w[3])
    hline(img, 13, 18, 24, st[2])  # shadow on plinth between feet
    # subtle marble veining on torso/legs
    put(img, 9, 21, cw[3])
    put(img, 14, 21, cw[2])
    put(img, 22, 21, cw[1])

    # 4. Bear Upper Shoulders, Head & Snout (seen from 3/4 top-down above the open book)
    # Broad marble shoulders (x=7..24, y=6..12)
    ellipse_fill(img, 15.5, 9.5, 8.5, 4.5, w[4])
    ellipse_fill(img, 14.0, 8.5, 6.5, 3.5, w[5])
    # Outline shoulders
    for x in range(7, 25):
        for y in range(5, 14):
            if img.getpixel((x, y))[3] == 0:
                continue
    vline(img, 7, 8, 11, w[0])
    vline(img, 24, 8, 11, w[0])
    put(img, 8, 7, w[0])
    put(img, 23, 7, w[0])

    # Round polar bear ears (left x=8..11, y=2..5; right x=20..23, y=2..5)
    # Left ear
    rect(img, 9, 3, 11, 5, w[5])
    put(img, 10, 4, cw[3])  # inner ear hollow
    hline(img, 9, 11, 2, w[0])
    vline(img, 8, 3, 5, w[0])
    put(img, 12, 3, w[0])
    # Right ear
    rect(img, 20, 3, 22, 5, w[4])
    put(img, 21, 4, cw[2])
    hline(img, 20, 22, 2, w[0])
    vline(img, 23, 3, 5, w[0])
    put(img, 19, 3, w[0])

    # Bear head crown & face (x=10..21, y=2..10)
    ellipse_fill(img, 15.5, 6.0, 5.5, 4.2, w[5])
    # Top of head bright marble highlight (3/4 top plane of head!)
    rect(img, 12, 3, 17, 5, w[6])
    put(img, 18, 4, w[5])
    # Right side of head shaded
    rect(img, 18, 5, 20, 9, w[3])
    vline(img, 20, 5, 8, w[2])
    # Head top outline
    hline(img, 12, 19, 2, w[0])
    put(img, 11, 3, w[1])
    put(img, 20, 3, w[1])

    # Carved marble eyes (subtle sculpted indents)
    put(img, 13, 6, w[1])
    put(img, 18, 6, w[1])
    put(img, 13, 5, w[4])
    put(img, 18, 5, w[4])

    # Sculpted marble snout projecting forward (x=13..18, y=6..10)
    rect(img, 14, 6, 17, 9, w[5])
    hline(img, 14, 16, 6, w[6])  # bridge of snout lit
    vline(img, 17, 7, 9, w[3])   # right side of snout shaded
    hline(img, 14, 17, 10, w[2]) # underside of snout
    # Carved nose tip
    put(img, 15, 8, w[1])
    put(img, 16, 8, w[0])

    # 5. Broad Open Blue Book held on raised paws (x=3..28, y=10..19)
    # In 3/4 top-down view, the open spread of pages faces upward & slightly forward,
    # while the thick blue outer cover & bottom edges show below, supported by marble paws!

    # Raised arms connecting shoulders to underneath book (left x=5..8, right x=23..26, y=10..14)
    rect(img, 5, 10, 8, 13, w[4])
    vline(img, 4, 10, 13, w[0])
    rect(img, 23, 10, 26, 13, w[2])
    vline(img, 27, 10, 13, w[0])

    # Blue book cover outer rim & bottom thickness (x=3..28, y=10..18)
    # Top/back edge of open book cover (dips slightly at spine x=15..16)
    hline(img, 4, 14, 10, bl[0])
    hline(img, 17, 27, 10, bl[0])
    hline(img, 15, 16, 11, bl[0])

    # Side edges of blue book cover
    vline(img, 3, 11, 17, bl[0])
    vline(img, 4, 11, 17, bl[3])  # left blue cover rim
    vline(img, 28, 11, 17, bl[0])
    vline(img, 27, 11, 17, bl[2]) # right blue cover rim

    # Open book pages top surface (left page x=5..15, right page x=16..26, y=11..16)
    # Left page (angled toward top-left light -> brighter)
    rect(img, 5, 11, 14, 15, cr[6])
    vline(img, 14, 11, 15, cr[5])  # curve down into center gutter
    vline(img, 15, 12, 16, cr[3])  # spine gutter shadow
    # Right page (slightly shaded toward gutter & right)
    rect(img, 17, 11, 26, 15, cr[5])
    vline(img, 16, 12, 16, cr[2])  # spine gutter dark side
    vline(img, 17, 11, 15, cr[4])
    vline(img, 26, 11, 15, cr[4])

    # Neat text lines / illumination on open pages
    hline(img, 7, 12, 12, cr[3])
    hline(img, 7, 13, 14, cr[3])
    put(img, 7, 12, bl[3])  # illuminated blue drop-cap initial!
    put(img, 7, 13, bl[2])
    hline(img, 19, 24, 12, cr[3])
    hline(img, 19, 23, 14, cr[3])

    # Front thickness of pages (page block front face y=16)
    hline(img, 5, 14, 16, cr[4])
    hline(img, 17, 26, 16, cr[3])
    hline(img, 15, 16, 17, cr[2])

    # Broad blue lower cover / front board & spine (y=17..18, spine dips to y=19)
    hline(img, 4, 14, 17, bl[4])  # lit upper bevel of blue cover
    hline(img, 17, 27, 17, bl[3])
    hline(img, 4, 14, 18, bl[2])  # front thickness of blue cover
    hline(img, 17, 27, 18, bl[1])
    # Center spine ridge
    rect(img, 15, 17, 16, 19, bl[2])
    put(img, 15, 18, bl[3])
    # Little gold bookmark ribbon hanging from center spine
    put(img, 15, 19, yl[4])
    put(img, 15, 20, yl[3])
    put(img, 16, 20, yl[1])

    # Bottom dark blue outline of book cover
    hline(img, 4, 14, 19, bl[0])
    hline(img, 17, 27, 19, bl[0])
    put(img, 14, 20, bl[0])

    # 6. Raised Marble Front Paws gripping/supporting the bottom-front of the open book!
    # Left raised paw curling under & up front edge of left book cover (x=6..10, y=16..19)
    rect(img, 6, 17, 9, 19, w[5])
    hline(img, 6, 9, 16, w[6])   # top of paw fingers gripping book edge
    put(img, 7, 18, w[3])        # claw/digit groove
    put(img, 9, 18, w[3])
    vline(img, 5, 17, 19, w[0])
    hline(img, 6, 9, 20, w[0])
    put(img, 10, 18, w[1])
    put(img, 10, 19, w[0])

    # Right raised paw gripping right book cover (x=22..25, y=16..19)
    rect(img, 22, 17, 25, 19, w[4])
    hline(img, 22, 25, 16, w[5])
    put(img, 23, 18, w[2])
    put(img, 25, 18, w[2])
    vline(img, 26, 17, 19, w[0])
    hline(img, 22, 25, 20, w[0])
    put(img, 21, 18, w[1])
    put(img, 21, 19, w[0])

    # Shadow cast by book onto bear's chest/lap directly underneath (y=20)
    hline(img, 10, 14, 20, cw[1])
    hline(img, 17, 21, 20, cw[0])

    return img


def draw_snow_festival_stocking():
    """
    fa-snow-festival-stocking: 32x32
    An oversized red felt stocking sits on its bent toe, with a white rolled cuff
    around the open top and a square gold parcel poking out. Strict 3/4 top-down view.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rd = PAL["red"]       # 0..5 red felt
    mp = PAL["maple"]     # 0..5 deeper red felt folds/stitching
    w = PAL["white"]      # 0..6 white fluffy rolled cuff
    cw = PAL["coolwhite"] # 0..5 cool shadow on white cuff
    yl = PAL["yellow"]    # 0..5 gold parcel
    orng = PAL["orange"]  # 0..5 warm gold shading
    gr = PAL["green"]     # 0..5 festive ribbon accent on gold parcel or stocking trim
    asph = PAL["asphalt"] # 0..5 contact shadow

    # 1. Soft opaque contact shadow under heel and bent toe (y=28..30)
    ellipse_fill(img, 16.5, 28.5, 11.5, 2.0, asph[0])
    ellipse_fill(img, 16.0, 28.0, 9.5, 1.5, asph[1])

    # 2. Oversized Red Felt Stocking Body sitting upright/plump on its bent toe
    # Shaft sits around x=6..20, y=13..26; Heel bulges left x=5..11, y=22..28;
    # Bent toe curves out to the right x=11..28, y=20..29, showing a clear 3/4 top surface of the foot!

    # Fill foot & bent toe volume (x=6..27, y=20..28)
    ellipse_fill(img, 11.0, 24.5, 5.8, 4.2, rd[2])  # plump heel
    ellipse_fill(img, 18.0, 24.5, 7.5, 4.2, rd[3])  # mid-foot bridge
    ellipse_fill(img, 22.5, 24.5, 5.5, 4.0, rd[3])  # bulbous bent toe tip (curled slightly up/forward)

    # Stocking vertical/stuffed shaft below cuff (x=7..20, y=14..24)
    rect(img, 7, 14, 20, 23, rd[3])

    # Shape & shade the 3/4 top plane of the bent foot/toe (x=14..26, y=20..24)
    # Because of 3/4 view & top-left light, the upper instep & bent toe top catch bright red felt light!
    ellipse_fill(img, 20.5, 22.2, 5.5, 2.2, rd[4])
    hline(img, 18, 24, 21, rd[5])  # top highlight along upper toe plane
    hline(img, 19, 23, 22, rd[5])

    # Left side of stocking shaft catches top-left light (x=8..13, y=15..24)
    rect(img, 8, 15, 12, 23, rd[4])
    vline(img, 9, 16, 22, rd[5])
    vline(img, 10, 17, 21, rd[5])

    # Soft stuffed crease/fold at the ankle bend (around x=15..19, y=19..22)
    hline(img, 15, 18, 20, rd[2])
    hline(img, 16, 19, 21, mp[2])
    put(img, 14, 19, rd[2])

    # Shade right side of shaft & lower underside of foot/heel
    rect(img, 17, 15, 19, 19, rd[2])
    vline(img, 19, 15, 19, mp[2])
    # Bottom belly shadow along heel through toe (y=26..28)
    for x in range(7, 27):
        if img.getpixel((x, 27))[3] == 255:
            put(img, x, 27, mp[2])
        if img.getpixel((x, 26))[3] == 255 and x > 14:
            put(img, x, 26, rd[2])
    rect(img, 24, 24, 27, 26, rd[2])
    put(img, 26, 25, mp[2])

    # Decorative stitched white/cream heel & toe patch lines (classic felt stocking detail!)
    # Heel seam curve (dotted stitch in cream/white shade)
    for px, py in [(7, 23), (9, 23), (11, 24), (12, 26), (12, 27)]:
        put(img, px, py, PAL["kinari"][4])
    # Toe cap seam curve
    for px, py in [(22, 21), (21, 23), (21, 25), (22, 27)]:
        put(img, px, py, PAL["kinari"][3])
    # Little embroidered snow-festival snowflake/star motif on front of shaft!
    put(img, 13, 18, w[6])
    put(img, 12, 18, w[4])
    put(img, 14, 18, w[4])
    put(img, 13, 17, w[5])
    put(img, 13, 19, w[4])

    # Clean dark-red material outline around entire red felt body (using rd[0] / mp[0])
    body_pixels = {
        (x, y)
        for y in range(13, 31)
        for x in range(3, 30)
        if img.getpixel((x, y))[3] == 255 and img.getpixel((x, y)) not in (asph[0], asph[1])
    }
    for x, y in list(body_pixels):
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < 32 and 0 <= ny < 32) or (nx, ny) not in body_pixels:
                is_edge = True
                break
        if is_edge and y >= 14:
            put(img, x, y, rd[0])

    # Hanging felt loop on top-left back side of cuff (x=4..6, y=9..13)
    put(img, 4, 10, rd[0])
    put(img, 4, 11, rd[0])
    put(img, 4, 12, rd[0])
    put(img, 5, 9, rd[0])
    put(img, 5, 10, rd[4])
    put(img, 5, 11, rd[3])
    put(img, 5, 12, rd[2])
    put(img, 5, 13, rd[0])

    # 3. White Rolled Cuff around the open top in 3/4 view (x=5..22, y=7..15)
    # In 3/4 top-down view, the open mouth of the rolled cuff forms a clear horizontal ellipse (y=7..12),
    # with a thick, plush front roll hanging down to y=15!
    # Back rim of rolled white cuff (behind the parcel)
    ellipse_fill(img, 13.5, 10.5, 8.2, 3.5, w[5])
    # Dark interior hollow of the open stocking mouth (x=8..19, y=8..11)
    ellipse_fill(img, 13.5, 10.0, 5.8, 2.0, mp[0])
    ellipse_fill(img, 13.5, 10.3, 5.0, 1.4, rd[1])

    # 4. Square Gold Parcel poking out of the open top! (x=9..19, y=2..11)
    # Drawn angled slightly in 3/4 top-down cube perspective:
    # - Clearly visible square top plane (y=2..6)
    # - Front-left and front-right vertical faces descending down into the open cuff mouth (y=6..11)!
    # Top square face of parcel (tilted slightly for rich 3/4 read, or crisp 3/4 box x=9..18, y=2..6)
    poly_top = [(13, 2), (19, 4), (14, 7), (8, 5)]
    draw = ImageDraw.Draw(img)
    draw.polygon(poly_top, fill=yl[4])
    # Highlight top-left edges of gold box top
    draw.line([(8, 5), (13, 2), (18, 4)], fill=yl[5])

    # Front-left face of square gold parcel (lit, x=8..14, y=5..11)
    draw.polygon([(8, 5), (14, 7), (14, 11), (8, 9)], fill=yl[3])
    # Warm specular sheen on front-left gold paper
    vline(img, 10, 6, 9, yl[4])
    vline(img, 11, 7, 10, yl[5])

    # Front-right face of square gold parcel (shaded gold, x=14..19, y=4..11)
    draw.polygon([(14, 7), (19, 4), (19, 9), (14, 11)], fill=yl[2])
    vline(img, 18, 5, 9, orng[2])
    vline(img, 14, 7, 11, yl[4])  # crisp vertical front corner highlight!

    # Festive red/crimson ribbon cross wrapped over the square gold parcel + little bow on top!
    # Ribbon across top plane
    draw.line([(11, 3), (16, 6)], fill=rd[4])
    draw.line([(11, 6), (16, 3)], fill=rd[4])
    # Ribbon descending down front faces
    vline(img, 11, 6, 10, rd[3])
    vline(img, 17, 6, 10, rd[2])
    # Tiny ribbon bow knot on center of top plane (13..14, 4)
    put(img, 13, 4, rd[5])
    put(img, 14, 4, rd[4])
    put(img, 12, 4, rd[3])
    put(img, 15, 4, rd[2])

    # Parcel dark gold/brown outline on exposed top & side edges (yl[0])
    draw.line([(8, 5), (13, 2), (19, 4)], fill=yl[0])
    vline(img, 8, 5, 9, yl[0])
    vline(img, 19, 4, 9, yl[0])

    # 5. Front Half of Plush White Rolled Cuff wrapping IN FRONT of the gold parcel! (x=5..22, y=10..15)
    # Thick fluffy front roll overlapping bottom of parcel at y=10..15
    for x in range(6, 22):
        # Curved smile arc for cuff top inner rim & bottom outer roll
        dx = (x - 13.5) / 8.0
        drop = int(round(1.6 * (1.0 - dx * dx)))  # 0 at ends, +2 in middle
        y_top = 10 + (1 if abs(x - 13.5) < 5.5 else 0)
        y_bot = 13 + drop
        for y in range(y_top, y_bot + 1):
            col = w[5]
            if y == y_top:
                col = w[6]  # bright top lip of rolled fleece
            elif y == y_bot:
                col = cw[2]  # soft underside of roll
            elif x > 17:
                col = w[4]  # right side shaded
            elif x < 10 and y == y_top + 1:
                col = w[6]  # top-left plush highlight
            put(img, x, y, col)

    # Fluffy fleece texture dimples on white cuff
    put(img, 9, 13, w[4])
    put(img, 12, 14, w[4])
    put(img, 15, 13, cw[3])
    put(img, 18, 13, cw[2])

    # Outline white rolled cuff cleanly with its darkest ramp shade (w[0] / cw[0])
    # Left & right cuff outer cheeks
    vline(img, 5, 9, 13, w[0])
    put(img, 6, 8, w[0])
    put(img, 7, 7, w[0])
    vline(img, 22, 9, 13, cw[0])
    put(img, 21, 8, cw[0])
    put(img, 20, 7, cw[0])
    # Top back cuff edge behind parcel (only where parcel isn't covering)
    put(img, 7, 8, w[5])
    put(img, 6, 9, w[5])
    put(img, 6, 10, w[6])
    put(img, 20, 8, w[4])
    put(img, 21, 9, w[4])
    put(img, 21, 10, w[4])
    # Inner seam where cuff grips parcel (y=10..11)
    hline(img, 9, 18, 10, cw[2])
    hline(img, 10, 17, 11, w[6])
    # Bottom outline of plush white cuff resting over red stocking shaft (creates crisp material separation + cast shadow!)
    for x in range(6, 22):
        dx = (x - 13.5) / 8.0
        drop = int(round(1.6 * (1.0 - dx * dx)))
        y_bot = 13 + drop
        put(img, x, y_bot + 1, cw[0] if x > 14 else w[0])
        if 8 <= x <= 19:
            put(img, x, y_bot + 2, rd[1] if x < 15 else mp[1])  # soft shadow cast onto red felt

    return img


def draw_ice_cream_churn():
    """
    fa-ice-cream-churn: 32x32
    A blue wooden ice-cream churn has crushed ice around a lidded tin cylinder,
    with a broad iron crank curving down past the front hoop. Strict 3/4 top-down view.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    bl = PAL["blue"]      # 0..5 painted blue wooden staves
    tl = PAL["tile"]      # 0..6 muted slate-blue wood shadows/grain
    gl = PAL["glass"]     # 0..6 glistening crushed ice
    cw = PAL["coolwhite"] # 0..5 bright white crushed ice chunks
    st = PAL["steel"]     # 0..6 tin cylinder, metal hoops, & dark iron crank
    asph = PAL["asphalt"] # 0..5 dark iron outline & ground shadow
    wd = PAL["cedar"]     # 0..6 warm wooden handle grip on the iron crank

    # 1. Soft opaque contact shadow under the bucket base (y=28..30)
    ellipse_fill(img, 15.5, 28.5, 10.5, 2.2, asph[0])
    ellipse_fill(img, 15.0, 28.0, 8.8, 1.6, asph[1])

    # 2. Blue Wooden Bucket Staves (tapered tub: wider at top x=5..25, slightly narrower at base x=7..23)
    # Top rim ellipse sits at y=4..12 (center 15, 8.5, rx=10, ry=4.2 -> ~9px tall top plane, ~35% of 26px height!)
    # Front face extends from y=9 down to y=28.
    for y in range(9, 29):
        t = (y - 9) / 19.0  # 0 at top, 1 at bottom
        half_w = 10.0 - 1.6 * t
        x_left = int(round(15.0 - half_w))
        x_right = int(round(15.0 + half_w))
        # Bottom ellipse curvature at y >= 25
        for x in range(x_left, x_right + 1):
            dx = (x - 15.0) / max(half_w, 1.0)
            y_curve_limit = 26.2 + 2.3 * math.sqrt(max(0.0, 1.0 - dx * dx))
            if y > y_curve_limit:
                continue

            # Cylindrical shading across blue wooden staves (light from top-left)
            if dx < -0.65:
                col = bl[2]
            elif dx < -0.15:
                col = bl[4]  # bright lit left-front staves
            elif dx < 0.25:
                col = bl[3]  # mid blue staves
            elif dx < 0.65:
                col = bl[2]  # shaded right staves
            else:
                col = bl[1]  # deep right edge

            # Vertical wood stave seam lines every ~3-4 px!
            if x in (9, 12, 15, 18, 21) and x_left < x < x_right:
                # Subtle stave groove
                col = tl[2] if dx < 0.2 else bl[1]
            elif x == 10 or x == 11:
                if y < 23:
                    col = bl[5] if (x == 10 and y < 18) else bl[4]

            put(img, x, y, col)

    # Outline left, right, and bottom edges of blue wooden tub with bl[0]
    tub_pixels = {
        (x, y)
        for y in range(9, 30)
        for x in range(3, 28)
        if img.getpixel((x, y))[3] == 255 and img.getpixel((x, y)) not in (asph[0], asph[1])
    }
    for x, y in list(tub_pixels):
        for dx, dy in ((-1, 0), (1, 0), (0, 1)):
            if (x + dx, y + dy) not in tub_pixels:
                put(img, x, y, bl[0])
                break

    # 3. Two Curved Metal Hoops (front hoop near upper-mid y=15..17, lower hoop y=23..25)
    for hoop_y in (15, 23):
        t = (hoop_y - 9) / 19.0
        half_w = 10.0 - 1.6 * t
        xl = int(round(15.0 - half_w))
        xr = int(round(15.0 + half_w))
        for x in range(xl, xr + 1):
            dx = (x - 15.0) / half_w
            yc = hoop_y + int(round(1.8 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            # Metal hoop shading (dark iron/steel band with rivets)
            if x == xl or x == xr:
                c_top, c_bot = st[0], st[0]
            elif dx < -0.2:
                c_top, c_bot = st[4], st[2]
            elif dx < 0.3:
                c_top, c_bot = st[3], st[1]
            else:
                c_top, c_bot = st[2], st[0]
            put(img, x, yc, c_top)
            put(img, x, yc + 1, c_bot)
            # Shadow directly under hoop on blue wood
            if xl < x < xr and yc + 2 <= 27:
                cur = img.getpixel((x, yc + 2))
                if cur[3] == 255 and cur != bl[0]:
                    put(img, x, yc + 2, bl[1])
        # Bright metallic rivet dots on hoop
        put(img, 10, hoop_y + 2, st[5])
        put(img, 19, hoop_y + 2, st[3])

    # 4. Top Plane of Tub: Wooden Rim + Ring of Crushed Ice + Lidded Tin Cylinder (y=3..13)
    # Outer wooden rim ellipse (center 15, 8.5, rx=10.2, ry=4.4)
    ellipse_fill(img, 15.0, 8.5, 10.2, 4.4, bl[0])   # outer rim outline
    ellipse_fill(img, 15.0, 8.5, 9.3, 3.7, bl[4])    # wooden lip thickness
    # Shade wooden rim top lip (bright top-left/front-left, darker right)
    for y in range(4, 14):
        for x in range(5, 26):
            if img.getpixel((x, y)) == bl[4]:
                if x > 18:
                    put(img, x, y, bl[2])
                elif x < 12 and y < 10:
                    put(img, x, y, bl[5])

    # Interior basin filled with sparkling Crushed Ice! (rx=8.2, ry=3.0)
    ellipse_fill(img, 15.0, 8.6, 8.2, 3.0, gl[4])
    # Chunky crushed-ice facets & frosty white crystals around the inner tin can!
    ice_chunks = [
        (8, 8, cw[5]), (9, 7, gl[6]), (10, 7, cw[4]), (11, 6, gl[5]),
        (8, 9, gl[6]), (9, 9, cw[5]), (10, 10, cw[5]), (11, 10, gl[6]),
        (12, 11, cw[5]), (14, 11, gl[6]), (16, 11, cw[4]), (18, 10, gl[5]),
        (20, 10, gl[4]), (21, 9, cw[4]), (22, 8, gl[5]), (20, 7, gl[5]),
        (19, 6, cw[4]), (13, 6, cw[5]), (7, 8, gl[3]), (22, 9, gl[3]),
        (10, 8, gl[3]), (19, 9, gl[3]), (15, 11, cw[5]), (17, 10, cw[3]),
    ]
    for ix, iy, ic in ice_chunks:
        put(img, ix, iy, ic)
    # Dark cold recess shadow right inside back wooden lip
    hline(img, 10, 20, 6, gl[2])
    put(img, 8, 7, gl[2])
    put(img, 21, 7, gl[2])

    # 5. Center Lidded Tin Cylinder rising slightly out of the crushed ice (x=11..19, y=4..10)
    # Lower tin cylinder wall nestled in ice (x=11..19, y=7..10)
    rect(img, 11, 7, 19, 9, st[4])
    vline(img, 11, 7, 9, st[1])
    vline(img, 12, 7, 9, st[5])
    vline(img, 13, 7, 9, st[6])  # shiny tin specular highlight!
    vline(img, 17, 7, 9, st[3])
    vline(img, 18, 7, 9, st[2])
    vline(img, 19, 7, 9, st[0])
    hline(img, 12, 18, 10, st[1])  # tin base tucked into crushed ice
    # Re-poke a couple of bright crushed ice cubes overlapping the front base of the tin cylinder!
    put(img, 12, 10, cw[5])
    put(img, 15, 10, gl[6])
    put(img, 17, 10, cw[4])

    # Lidded Tin Cylinder Top Lid (ellipse centered at 15, 6.2, rx=4.3, ry=2.0)
    ellipse_fill(img, 15.0, 6.2, 4.4, 2.1, st[1])  # lid rim outline
    ellipse_fill(img, 15.0, 6.0, 3.6, 1.5, st[5])  # shiny tin lid top
    hline(img, 13, 16, 5, st[6])                   # bright lid top-left sheen
    hline(img, 16, 18, 6, st[4])                   # shaded right lid top
    hline(img, 13, 17, 7, st[3])                   # front lip bevel of tin lid

    # 6. Gear Bridge / Crossbar Bracket across top of tub + Broad Iron Crank curving down past the front hoop!
    # Cast-iron gear housing crossbar spanning across the tub rim (left ear x=5, over tin lid center x=15, right ear x=25)
    # Left bracket clamp on tub rim
    rect(img, 5, 7, 8, 8, st[2])
    put(img, 6, 7, st[4])
    put(img, 5, 8, st[0])
    # Right bracket clamp on tub rim
    rect(img, 22, 7, 25, 8, st[1])
    put(img, 23, 7, st[3])
    put(img, 25, 8, st[0])
    # Crossbar arm spanning across top to center gear box (y=5..6)
    hline(img, 7, 23, 6, st[1])
    hline(img, 8, 14, 5, st[4])
    hline(img, 16, 22, 5, st[3])
    # Center cast-iron bevel-gear housing sitting atop the tin lid spindle (x=13..17, y=3..6)
    rect(img, 13, 4, 17, 6, st[2])
    hline(img, 14, 16, 3, st[0])
    hline(img, 14, 16, 4, st[5])  # top highlight on gear cap
    vline(img, 13, 4, 6, st[0])
    vline(img, 17, 4, 6, st[0])

    # Broad Iron Crank Shaft extending FORWARD from the gear housing over the front rim,
    # and curving sharply DOWNWARD right past the front hoop (front hoop is at y=16..18)!
    # Forward horizontal neck coming out over front wooden rim (x=15..17, y=6..11)
    rect(img, 15, 6, 16, 10, st[4])
    vline(img, 14, 7, 10, st[0])
    vline(img, 17, 7, 10, st[0])

    # Cast shadow of the overhanging iron crank onto the front of the blue tub & front hoop!
    vline(img, 14, 13, 21, bl[1])
    put(img, 14, 17, st[0])

    # Broad S-curved iron crank arm sweeping down & slightly right from (16, 10) past front hoop (y=17) down to (22, 21)!
    # Let's make it unmistakably broad (2-3px thick iron bar with 1px dark iron outline st[0]) so it reads boldly at 1x!
    crank_spine = [
        (16, 10),
        (16, 11),
        (17, 12),
        (17, 13),
        (18, 14),
        (18, 15),
        (19, 16),  # crosses right in front of the front hoop!
        (19, 17),  # passes front hoop!
        (19, 18),
        (20, 19),
        (21, 20),
        (22, 20),
    ]
    # First draw dark iron outline (st[0]) around the broad crank arm
    for cx, cy in crank_spine:
        rect(img, cx - 1, cy - 1, cx + 2, cy + 1, st[0])
    # Now fill the 2px-wide broad iron crank bar inside with metallic steel/iron ramp shading!
    for idx, (cx, cy) in enumerate(crank_spine):
        # Left pixel of bar catches top-left metallic sheen, right pixel is darker iron
        c_lit = st[5] if idx < 4 else (st[4] if idx < 9 else st[3])
        c_shd = st[3] if idx < 4 else (st[2] if idx < 9 else st[1])
        put(img, cx, cy, c_lit)
        put(img, cx + 1, cy, c_shd)

    # Turned Wooden Crank Handle Grip sticking out horizontally/forward-right at bottom of crank (x=22..28, y=19..22)
    # Outline handle
    rect(img, 22, 19, 28, 22, wd[0])
    put(img, 29, 20, st[0])  # iron rivet pin at end of wooden handle
    put(img, 29, 21, st[0])
    # Fill turned cedar-wood grip
    hline(img, 23, 27, 20, wd[5])  # lit top of wooden cylinder grip
    put(img, 24, 20, wd[6])        # specular wood polish highlight
    hline(img, 23, 27, 21, wd[3])  # shaded underside of wooden grip
    put(img, 28, 20, st[4])        # metal end-washer

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    random.seed(42)

    sprites = {
        "fa-polar-bear-bookstand": draw_polar_bear_bookstand(),
        "fa-snow-festival-stocking": draw_snow_festival_stocking(),
        "fa-ice-cream-churn": draw_ice_cream_churn(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()