import sys
import os
import math
import random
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

def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)

def hline(img, x0, x1, y, col):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, col)

def vline(img, x, y0, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, col)

def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, col)

def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, col)

def validate_image(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: color {(r,g,b)} not in palette at ({x},{y})")


def draw_bellows_neck_bottle():
    """
    32x32 px: A square green glass bottle stands beneath a broad red bellows cap
    whose three thick folds overhang the shoulders, leaving the pale liquid line
    visible across the front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    G = PAL["green"]      # 0..5 dark->light green glass
    M = PAL["midori"]     # 0..7 muted green/pale liquid tones
    C = PAL["cream"]      # 0..6 pale liquid meniscus
    R = PAL["red"]        # 0..5 dark->light red bellows
    AK = PAL["aka"]       # 0..7 extra dark/warm red tones
    INK = PAL["ink"]      # contact shadow

    # 1. Soft opaque contact shadow under square bottle base (y=28..30)
    fill_rect(img, 8, 29, 24, 30, INK[0])
    hline(img, 7, 25, 29, INK[0])
    hline(img, 9, 23, 30, INK[1])
    px(img, 7, 30, INK[0])
    px(img, 24, 30, INK[0])
    px(img, 25, 28, INK[0])

    # 2. Square Green Glass Bottle Body (x=7..24, y=14..29)
    # 3/4 top-down square bottle: visible shoulder bevel at y=14..16, front face y=16..28,
    # slight right side bevel / thick glass walls on left & right.
    # Outer dark green outline: G[0]
    fill_rect(img, 7, 15, 24, 28, G[0])
    hline(img, 8, 23, 14, G[0])
    hline(img, 8, 23, 29, G[0])

    # Interior glass base fill (upper empty glass above liquid line)
    fill_rect(img, 8, 15, 23, 20, G[2])
    # Shoulder top plane visible peeking under overhanging bellows (y=15..16)
    hline(img, 9, 22, 15, G[3])
    hline(img, 9, 17, 16, G[4])
    hline(img, 18, 22, 16, G[2])

    # Cast shadow right beneath overhanging bellows fold 3 (y=15..17)
    hline(img, 8, 23, 15, G[0])
    hline(img, 8, 23, 16, G[1])
    hline(img, 9, 22, 17, G[2])
    # Bright left glass shoulder catchlight below shadow
    px(img, 8, 17, G[4])
    px(img, 9, 17, G[3])

    # Pale liquid inside the square bottle!
    # Meniscus / pale liquid top surface in 3/4 perspective (y=19..21)
    # Pale meniscus ellipse/rectangle across front & visible interior depth
    hline(img, 9, 22, 19, M[6])     # back edge of liquid surface
    hline(img, 9, 22, 20, C[5])     # bright pale cream-green liquid line across front!
    hline(img, 10, 19, 20, C[6])    # brightest pale highlight on liquid line
    px(img, 21, 20, M[6])
    px(img, 22, 20, M[5])

    # Liquid volume below the pale line (y=21..27): glowing pale-tinted green through glass
    fill_rect(img, 9, 21, 22, 27, G[3])
    # Left lit zone of liquid
    fill_rect(img, 9, 21, 15, 26, G[4])
    fill_rect(img, 10, 21, 13, 24, M[6])
    # Subtle pale swirl / refraction just under meniscus
    hline(img, 10, 20, 21, M[7])
    hline(img, 14, 21, 22, G[4])
    # Right & bottom darker green shading for square 3D volume
    fill_rect(img, 20, 21, 22, 27, G[2])
    vline(img, 22, 17, 27, G[1])
    vline(img, 23, 16, 28, G[1])
    hline(img, 9, 22, 27, G[2])
    hline(img, 8, 23, 28, G[1])

    # Thick square glass wall highlights (left edge & front-left corner pillar)
    vline(img, 8, 17, 27, G[3])
    vline(img, 9, 18, 26, G[5])     # crisp vertical glass corner highlight
    px(img, 9, 20, C[6])            # intersection of corner highlight & pale liquid line
    px(img, 9, 27, G[4])
    # Right inner glass wall reflection
    vline(img, 21, 18, 26, G[3])
    px(img, 21, 20, C[4])

    # Glass bottom thick base refraction line
    hline(img, 10, 18, 27, G[4])
    hline(img, 11, 15, 28, G[3])

    # 3. Broad Red Bellows Cap with THREE thick folds overhanging the shoulders!
    # Bottle shoulders are at x=7..24. Overhanging folds reach x=4..27 (width 24, wider than 18px bottle!).
    # Top plane clearly visible at y=2..7 (~35% of total height) in 3/4 view.
    # Fold 3 (bottom, widest overhang): y=11..15, x=4..27
    # Fold 2 (middle): y=7..11, x=4..27
    # Fold 1 (top fold + broad top plane): y=2..8, x=5..26, plus central stopper plug on top.

    def draw_bellows_fold(xc0, xc1, y_top, y_bot, is_top=False):
        # Draws a thick horizontal pleated disc/fold in 3/4 view
        # Outer dark red outline: R[0]
        hline(img, xc0 + 2, xc1 - 2, y_top, R[0])
        hline(img, xc0 + 1, xc1 - 1, y_top + 1, R[0])
        for yy in range(y_top + 2, y_bot):
            hline(img, xc0, xc1, yy, R[0])
        hline(img, xc0 + 1, xc1 - 1, y_bot, R[0])
        hline(img, xc0 + 3, xc1 - 3, y_bot + 1, R[0])

        # Upper bevel of fold (catches top-left light)
        hline(img, xc0 + 2, xc1 - 2, y_top + 1, R[3])
        hline(img, xc0 + 3, xc0 + (xc1 - xc0) // 2 + 2, y_top + 1, R[4])
        # Ridge crest (thick rounded pleat edge)
        hline(img, xc0 + 1, xc1 - 1, y_top + 2, R[3])
        hline(img, xc0 + 2, xc0 + (xc1 - xc0) * 2 // 3, y_top + 2, R[4])
        hline(img, xc0 + 4, xc0 + (xc1 - xc0) // 2 - 1, y_top + 2, R[5])
        px(img, xc1 - 1, y_top + 2, R[1])
        px(img, xc1 - 2, y_top + 2, R[2])

        # Lower underside of fold (curves inward into crease shadow)
        hline(img, xc0 + 1, xc1 - 1, y_bot - 1, R[2])
        hline(img, xc0 + 2, xc0 + (xc1 - xc0) // 2, y_bot - 1, R[3])
        hline(img, xc1 - 5, xc1 - 1, y_bot - 1, R[1])
        # Deep crease shadow at bottom of fold
        hline(img, xc0 + 2, xc1 - 2, y_bot, R[1])
        hline(img, xc1 - 6, xc1 - 2, y_bot, AK[1])
        hline(img, xc0 + 4, xc1 - 4, y_bot + 1, R[0])

    # Draw bottom fold (#3): y=11..15, x=4..27 (overhangs bottle x=7..24 by 3px on each side!)
    draw_bellows_fold(4, 27, 11, 14)

    # Draw middle fold (#2): y=7..11, x=4..27
    draw_bellows_fold(4, 27, 7, 10)
    # Deepen accordion pinch groove between fold 2 and fold 3 (y=11)
    hline(img, 6, 25, 11, R[0])
    hline(img, 7, 18, 11, R[1])
    px(img, 4, 11, (0, 0, 0, 0))
    px(img, 27, 11, (0, 0, 0, 0))

    # Draw top fold (#1) + broad 3/4 top plane: y=2..7, x=5..26
    # Outer silhouette of top fold & top oval plane
    hline(img, 9, 22, 1, R[0])
    hline(img, 7, 24, 2, R[0])
    hline(img, 5, 26, 3, R[0])
    hline(img, 4, 27, 4, R[0])
    hline(img, 4, 27, 5, R[0])
    hline(img, 5, 26, 6, R[0])
    hline(img, 6, 25, 7, R[0])

    # Deep accordion pinch groove between fold 1 and fold 2 (y=7)
    hline(img, 6, 25, 7, R[0])
    hline(img, 7, 17, 7, R[1])

    # Top plane of bellows cap (y=2..5): clearly visible flat/domed red leather/rubber disc
    hline(img, 9, 22, 2, R[3])
    hline(img, 10, 18, 2, R[4])
    hline(img, 7, 24, 3, R[4])
    hline(img, 8, 17, 3, R[5])
    hline(img, 6, 25, 4, R[3])
    hline(img, 7, 19, 4, R[4])
    hline(img, 8, 14, 4, R[5])
    # Front ridge of top fold #1 (y=5..6)
    hline(img, 5, 26, 5, R[3])
    hline(img, 6, 18, 5, R[4])
    hline(img, 7, 13, 5, R[5])
    hline(img, 22, 26, 5, R[2])
    px(img, 26, 5, R[1])
    hline(img, 6, 25, 6, R[2])
    hline(img, 7, 16, 6, R[3])
    hline(img, 20, 25, 6, R[1])

    # Central recessed nozzle / valve ring on top plane of bellows (x=13..18, y=2..4)
    hline(img, 13, 18, 2, R[1])
    hline(img, 12, 19, 3, R[1])
    hline(img, 13, 18, 4, R[2])
    # Raised central button/pip inside ring
    hline(img, 14, 17, 3, R[4])
    px(img, 14, 3, R[5])
    px(img, 15, 3, R[5])
    px(img, 18, 3, R[0])

    return img


def draw_chamomile_balm_wheel():
    """
    32x16 px: A squat wooden salve box has a lid carved into six broad white petals
    around a raised yellow knob, with a dark seam across the ochre front.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    FW = PAL["floorwood"]  # warm ochre wood: 0..5 (#3c1e24 .. #dcb070)
    OR = PAL["orange"]     # warm ochre accents
    WD = PAL["wood"]       # dark seam / wood shadow
    WH = PAL["white"]      # 0..6 white carved petals
    CR = PAL["cream"]      # warm white/ivory petal shading
    YL = PAL["yellow"]     # 0..5 raised yellow knob
    INK = PAL["ink"]       # contact shadow

    # 1. Contact shadow beneath squat circular/octagonal salve box (y=14..15)
    hline(img, 5, 26, 14, INK[0])
    hline(img, 7, 24, 15, INK[0])
    hline(img, 9, 22, 15, INK[1])

    # 2. Squat Ochre Wooden Salve Box Base & Front Face (x=3..28, y=6..14)
    # In 3/4 top-down view on 32x16 canvas:
    # Lid top plane spans y=1..9 (height ~8px, 53% of object height / ~45% visual top plane),
    # Squat front wooden cylinder wall spans y=8..14 with dark seam across the ochre front!

    # Cylinder front wall silhouette (x=3..28, curved bottom y=11..14)
    for x in range(3, 29):
        dx = (x - 15.5) / 13.0
        # Bottom curve of squat round box
        yb = int(round(12.2 + 2.0 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        yt = 7
        for y in range(yt, yb + 1):
            px(img, x, y, FW[0])

    # Ochre wooden front face shading (left-lit cylinder: bright ochre on left-center, darker right)
    for x in range(4, 28):
        dx = (x - 15.5) / 12.5
        yb = int(round(12.2 + 2.0 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        # Cylinder lighting gradient
        if x <= 7:
            c_top, c_bot = FW[3], FW[2]
        elif x <= 14:
            c_top, c_bot = FW[5], FW[4]
        elif x <= 19:
            c_top, c_bot = FW[4], FW[3]
        elif x <= 24:
            c_top, c_bot = FW[3], FW[2]
        else:
            c_top, c_bot = FW[2], FW[1]

        for y in range(8, yb):
            col = c_top if y <= 11 else c_bot
            px(img, x, y, col)
        # Ensure bottom outline pixel is darkest wood
        px(img, x, yb, FW[0])

    # Subtle ochre wood grain streaks on front face
    hline(img, 8, 12, 9, OR[4])
    hline(img, 14, 18, 12, FW[3])
    hline(img, 9, 15, 13, FW[4])
    px(img, 6, 11, FW[4])
    px(img, 22, 12, FW[1])

    # Dark horizontal lid-meets-base SEAM across the ochre front!
    # Curves parallel to the cylinder front rim around y=10..11
    for x in range(4, 28):
        dx = (x - 15.5) / 12.5
        ys = int(round(9.4 + 1.8 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        px(img, x, ys, FW[0])
        # Bright ochre lower lip highlight catching light right below the dark seam
        if 6 <= x <= 19 and ys + 1 <= 13:
            px(img, x, ys + 1, FW[5] if x <= 14 else FW[4])
        elif 20 <= x <= 25 and ys + 1 <= 13:
            px(img, x, ys + 1, FW[3])

    # 3. Lid Rim & Carved Six Broad White Petals on Top Plane (center cx=15.5, cy=5.2)
    # First draw wooden lid rim collar surrounding the carved petals
    cx, cy = 15.5, 5.3
    rx_rim, ry_rim = 12.6, 4.4
    for y in range(1, 11):
        for x in range(3, 29):
            dx = (x - cx) / rx_rim
            dy = (y - cy) / ry_rim
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.80:
                    # Outer wooden lid bevel
                    if y >= 7:
                        px(img, x, y, FW[1] if x > 18 else FW[2])
                    else:
                        px(img, x, y, FW[4] if x < 16 else FW[3])
                else:
                    # Recessed carved wood bed between petals
                    px(img, x, y, FW[2])
            elif d2 <= 1.15 and y <= 8:
                px(img, x, y, FW[0])

    # Six broad white petals radiating around center in foreshortened 3/4 view!
    # Angles: 0 deg (right), 60 deg (front-right), 120 deg (front-left),
    # 180 deg (left), 240 deg (back-left), 300 deg (back-right).
    petal_angles = [0, 60, 120, 180, 240, 300]
    petal_mask = {}

    for idx, deg in enumerate(petal_angles):
        rad = math.radians(deg)
        ux, uy = math.cos(rad), math.sin(rad)
        # Foreshorten y by 0.38 for crisp 3/4 top-down perspective
        # Each petal center sits partway out from knob, broad rounded lobe
        for y in range(1, 11):
            for x in range(4, 28):
                # Map pixel back to un-foreshortened lid space
                lx = (x - cx)
                ly = (y - cy) / 0.37
                r = math.hypot(lx, ly)
                if r < 2.2 or r > 11.2:
                    continue
                # Project onto petal axis (ux, uy) and perpendicular (-uy, ux)
                along = lx * ux + ly * uy
                perp = abs(-lx * uy + ly * ux)
                if 2.0 <= along <= 10.8:
                    # Broad rounded chamomile petal width profile: widens toward outer tip
                    t = (along - 2.0) / 8.8  # 0..1
                    half_w = 2.1 + 2.4 * math.sin(t * math.pi * 0.82)
                    if perp <= half_w:
                        edge_dist = half_w - perp
                        tip_dist = 10.8 - along
                        petal_mask[(x, y)] = (idx, deg, along, perp, edge_dist, tip_dist)

    # Render the six broad white petals with crisp dark petal-groove separation & 3D shading
    for (x, y), (idx, deg, along, perp, edge_dist, tip_dist) in petal_mask.items():
        # Check if border between petals or outer petal rim
        is_groove = edge_dist < 0.72
        is_outer = tip_dist < 0.85
        if is_groove:
            # Carved dark separation crease between adjacent white petals
            px(img, x, y, WH[0] if y < 6 else FW[1])
        elif is_outer:
            # Crisp petal tip edge: bright on top-left petals, shaded on front/right petals
            if y >= 7:
                px(img, x, y, WH[1])
            elif x < 16 and y <= 4:
                px(img, x, y, WH[3])
            else:
                px(img, x, y, WH[2])
        else:
            # Interior of broad carved white petal: dome volume lit from top-left
            if deg in (180, 240):
                col = WH[6] if edge_dist > 1.5 else WH[5]
            elif deg in (120, 300):
                col = WH[5] if x < 16 else WH[4]
                if edge_dist > 2.0 and y <= 6:
                    col = WH[6]
            else:  # 0, 60 (right and front-right)
                col = WH[4] if edge_dist > 1.6 else WH[3]
            if y >= 8 and col == WH[5]:
                col = WH[4]
            px(img, x, y, col)

    # Clean up & sharpen the 6 petal silhouettes and radial grooves so every single petal reads clearly at 1x!
    # Left petal (180°): x=5..11, y=4..6
    hline(img, 6, 11, 5, WH[6])
    hline(img, 6, 11, 4, WH[5])
    hline(img, 7, 11, 6, WH[4])
    px(img, 5, 5, WH[3])

    # Right petal (0°): x=20..26, y=4..6
    hline(img, 20, 25, 5, WH[4])
    hline(img, 20, 25, 4, WH[5])
    hline(img, 20, 24, 6, WH[3])
    px(img, 26, 5, WH[1])

    # Back-left petal (240°): x=9..14, y=2..3
    hline(img, 10, 14, 2, WH[6])
    hline(img, 9, 14, 3, WH[5])
    px(img, 9, 2, WH[3])

    # Back-right petal (300°): x=17..22, y=2..3
    hline(img, 17, 21, 2, WH[5])
    hline(img, 17, 22, 3, WH[4])
    px(img, 22, 2, WH[2])

    # Front-left petal (120°): x=9..14, y=7..8
    hline(img, 9, 14, 7, WH[5])
    hline(img, 10, 14, 8, WH[4])
    hline(img, 10, 14, 9, WH[1])

    # Front-right petal (60°): x=17..22, y=7..8
    hline(img, 17, 22, 7, WH[4])
    hline(img, 17, 21, 8, WH[3])
    hline(img, 17, 21, 9, WH[1])

    # Explicit radial dark grooves separating the 6 petals
    # Top vertical groove (between back-left & back-right)
    vline(img, 15, 1, 3, WH[0])
    vline(img, 16, 1, 3, WH[1])
    # Bottom vertical groove (between front-left & front-right)
    vline(img, 15, 7, 9, WH[0])
    vline(img, 16, 7, 9, WH[0])
    # Upper-left diagonal groove
    px(img, 8, 3, WH[0]); px(img, 10, 4, WH[0]); px(img, 11, 4, WH[1])
    # Lower-left diagonal groove
    px(img, 8, 7, WH[0]); px(img, 10, 6, WH[0]); px(img, 11, 6, WH[1])
    # Upper-right diagonal groove
    px(img, 23, 3, WH[0]); px(img, 21, 4, WH[0]); px(img, 20, 4, WH[1])
    # Lower-right diagonal groove
    px(img, 23, 7, WH[0]); px(img, 21, 6, WH[0]); px(img, 20, 6, WH[1])

    # Crisp top outer outline of lid
    hline(img, 10, 21, 1, FW[0])
    px(img, 8, 2, FW[0]); px(img, 9, 2, FW[0])
    px(img, 22, 2, FW[0]); px(img, 23, 2, FW[0])
    px(img, 6, 3, FW[0]); px(img, 7, 3, FW[0])
    px(img, 24, 3, FW[0]); px(img, 25, 3, FW[0])
    px(img, 4, 4, FW[0]); px(img, 5, 4, FW[0])
    px(img, 26, 4, FW[0]); px(img, 27, 4, FW[0])

    # 4. Raised Yellow Chamomile Center Knob (x=12..19, y=3..7)
    # Stands proud above the white petals with its own dark golden-brown outline YL[0]
    hline(img, 13, 18, 3, YL[0])
    hline(img, 12, 19, 4, YL[0])
    hline(img, 12, 19, 5, YL[0])
    hline(img, 12, 19, 6, YL[0])
    hline(img, 13, 18, 7, YL[0])

    # Knob dome shading + seeded chamomile center texture
    hline(img, 13, 18, 4, YL[4])
    px(img, 13, 4, YL[5]); px(img, 14, 4, YL[5]); px(img, 15, 4, YL[5])
    px(img, 18, 4, YL[3])
    hline(img, 13, 18, 5, YL[3])
    px(img, 13, 5, YL[4]); px(img, 14, 5, YL[5]); px(img, 16, 5, YL[4])
    px(img, 18, 5, YL[2])
    # Front thickness of raised knob (y=6)
    hline(img, 13, 18, 6, YL[2])
    px(img, 13, 6, YL[3]); px(img, 14, 6, YL[3])
    px(img, 18, 6, YL[1])

    return img


def draw_purple_cabbage_dye_fan():
    """
    32x16 px: Three broad purple cabbage leaves fan across the ground from one bound stem,
    with pale branching ribs on top and thick curled edges facing forward.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    # Purple cabbage ramp constructed from palette's rich purples/magentas/lilacs:
    # Darkest outline: ink[0] (#1a1226)
    # Deep shadow purple: ink[1] (#2b203f) / pink[0] (#3c1c38)
    # Mid-dark purple: rooftop/ink[2] (#3d2f52) & pink[1] (#6a3050)
    # Vibrant cabbage violet-magenta: pink[2] (#984c6a) & concrete[2] (#706a80)
    # Lit purple-pink leaf blade: pink[3] (#c47088)
    # Curled edge highlight & pale ribs: pink[4] (#e09aa8), pink[5] (#f4c8cc), white[5] (#f2eeea)
    INK = PAL["ink"]        # 0:#1a1226, 1:#2b203f, 2:#3d2f52
    PK = PAL["pink"]        # 0:#3c1c38, 1:#6a3050, 2:#984c6a, 3:#c47088, 4:#e09aa8, 5:#f4c8cc
    RT = PAL["rooftile"]    # 0:#2b203f, 1:#562945
    WH = PAL["white"]       # 2:#b4b0be, 3:#d0ccd4, 4:#e4e0e2, 5:#f2eeea, 6:#fcfaf4
    ST = PAL["straw"]       # twine binding: 0..5
    WD = PAL["wood"]        # twine outline

    # Contact shadow on ground beneath fanned leaves and bound stem (y=12..15)
    hline(img, 4, 27, 13, INK[0])
    hline(img, 8, 23, 14, INK[0])
    hline(img, 11, 20, 15, INK[0])
    px(img, 2, 11, INK[0]); px(img, 3, 12, INK[0])
    px(img, 28, 12, INK[0]); px(img, 29, 11, INK[0])

    # Layout in 3/4 top-down view (32x16):
    # Bound stem sits at the back-top center (x=13..18, y=1..4), gathered with straw twine!
    # Three broad purple cabbage leaves fan outward & forward across the ground:
    # - Leaf L (left fan): sweeps from stem (14,3) out to left-front (x=1..12, y=3..13)
    # - Leaf R (right fan): sweeps from stem (17,3) out to right-front (x=19..30, y=3..13)
    # - Leaf C (center-front broad leaf, overlapping inner edges): fans straight forward (x=9..22, y=4..15)
    # Each leaf displays its broad 3/4 top blade with pale branching midrib/veins AND
    # a thick, ruffled/curled front edge facing forward showing depth!

    def draw_leaf_poly(pts, base_col, shade_col, outline_col):
        poly_img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(poly_img)
        d.polygon(pts, fill=base_col, outline=outline_col)
        for y in range(16):
            for x in range(32):
                c = poly_img.getpixel((x, y))
                if c[3] == 255:
                    px(img, x, y, c)

    # --- LEAF 1: LEFT BROAD CABBAGE LEAF (x=1..14, y=2..12) ---
    left_pts = [(14, 3), (9, 2), (4, 3), (1, 6), (2, 10), (5, 12), (10, 12), (13, 8)]
    draw_leaf_poly(left_pts, PK[1], RT[1], INK[0])
    # Top blade shading (lit from top-left)
    for y in range(3, 10):
        for x in range(2, 13):
            if img.getpixel((x, y)) == PK[1]:
                if x + y <= 11:
                    px(img, x, y, PK[2])
                elif y >= 8:
                    px(img, x, y, RT[1])
    # Upper-left sheen on left leaf blade
    hline(img, 5, 9, 3, PK[3])
    hline(img, 3, 8, 4, PK[2])
    px(img, 3, 5, PK[3]); px(img, 4, 5, PK[3])

    # Thick curled front-left edge facing forward (y=8..12, x=1..10): wavy 2-3px thick rolled rim!
    # Rolled crest highlight (top of curl) + thick front face of curl + dark underside
    curl_L = [(2, 8), (2, 9), (3, 9), (4, 10), (5, 10), (6, 10), (7, 11), (8, 10), (9, 10)]
    for idx_c, (cx_p, cy_p) in enumerate(curl_L):
        # Dark trough just behind upward curl
        px(img, cx_p + 1, cy_p - 1, RT[1])
        # Bright rolled upper lip of curled cabbage edge
        px(img, cx_p, cy_p, PK[4] if idx_c % 2 == 0 else PK[3])
        # Front vertical thickness of curled edge
        px(img, cx_p, cy_p + 1, PK[2] if idx_c < 6 else PK[1])
        # Bottom dark outline of thick curled rim
        px(img, cx_p, cy_p + 2, INK[0])
    px(img, 1, 7, INK[0]); px(img, 1, 8, PK[3]); px(img, 1, 9, PK[1]); px(img, 1, 10, INK[0])

    # Pale branching ribs on Left Leaf top plane (from stem (13,4) -> (4,8))
    rib_L_main = [(13, 4), (11, 5), (9, 5), (8, 6), (6, 7), (5, 8)]
    for rx_p, ry_p in rib_L_main:
        px(img, rx_p, ry_p, PK[5])
    px(img, 12, 4, WH[5]); px(img, 10, 5, WH[5])  # thicker pale base near stem
    # Side vein branches on Left Leaf
    px(img, 9, 4, PK[4]); px(img, 8, 3, PK[4])
    px(img, 7, 5, PK[4]); px(img, 5, 5, PK[4])
    px(img, 8, 7, PK[4]); px(img, 8, 8, PK[4])

    # --- LEAF 2: RIGHT BROAD CABBAGE LEAF (x=17..30, y=2..12) ---
    right_pts = [(17, 3), (22, 2), (27, 3), (30, 6), (29, 10), (26, 12), (21, 12), (18, 8)]
    draw_leaf_poly(right_pts, RT[1], PK[0], INK[0])
    # Top blade shading (slightly darker than left leaf because light is top-left)
    for y in range(3, 10):
        for x in range(19, 30):
            if img.getpixel((x, y)) == RT[1]:
                if y <= 5 and x <= 26:
                    px(img, x, y, PK[1])
                elif x >= 27 or y >= 9:
                    px(img, x, y, PK[0])
    hline(img, 21, 25, 3, PK[2])
    hline(img, 22, 26, 4, PK[1])

    # Thick curled front-right edge facing forward (y=8..12, x=22..30)
    curl_R = [(22, 10), (23, 10), (24, 11), (25, 10), (26, 10), (27, 10), (28, 9), (29, 9), (29, 8)]
    for idx_c, (cx_p, cy_p) in enumerate(curl_R):
        px(img, cx_p - 1, cy_p - 1, PK[0])
        px(img, cx_p, cy_p, PK[3] if idx_c % 2 == 0 else PK[2])
        px(img, cx_p, cy_p + 1, PK[1] if idx_c < 4 else RT[1])
        px(img, cx_p, cy_p + 2, INK[0])
    px(img, 30, 7, INK[0]); px(img, 30, 8, PK[2]); px(img, 30, 9, RT[1]); px(img, 30, 10, INK[0])

    # Pale branching ribs on Right Leaf top plane (from stem (18,4) -> (26,8))
    rib_R_main = [(18, 4), (20, 5), (22, 5), (23, 6), (25, 7), (26, 8)]
    for rx_p, ry_p in rib_R_main:
        px(img, rx_p, ry_p, PK[4])
    px(img, 19, 4, PK[5]); px(img, 21, 5, PK[5])
    # Side vein branches on Right Leaf
    px(img, 22, 4, PK[3]); px(img, 23, 3, PK[3])
    px(img, 24, 5, PK[4]); px(img, 26, 5, PK[3])
    px(img, 23, 7, PK[4]); px(img, 23, 8, PK[3])

    # --- LEAF 3: CENTER-FRONT BROAD CABBAGE LEAF (x=8..23, y=4..14) ---
    # Overlaps inner sides of Left and Right leaves with dark shadow separation
    center_pts = [(14, 4), (17, 4), (21, 6), (23, 9), (22, 13), (18, 14), (13, 14), (9, 13), (8, 9), (10, 6)]
    draw_leaf_poly(center_pts, PK[1], RT[1], INK[0])

    # Rich purple blade interior on center leaf (top plane y=5..10)
    for y in range(5, 11):
        for x in range(10, 22):
            if img.getpixel((x, y)) != INK[0]:
                if x <= 14 and y <= 8:
                    px(img, x, y, PK[2])
                elif x >= 19 or y >= 10:
                    px(img, x, y, RT[1])
                else:
                    px(img, x, y, PK[1])
    # Soft highlight lobes between veins on center leaf
    px(img, 12, 6, PK[3]); px(img, 13, 6, PK[3]); px(img, 11, 7, PK[2])
    px(img, 18, 6, PK[2]); px(img, 19, 7, PK[1])

    # Prominent THICK CURLED FRONT EDGE across center leaf (x=9..22, y=10..14)
    # Ruffled cabbage wave facing the viewer: bright curled top crest at y=10..11,
    # 2px thick forward face at y=11..13, dark outline at y=13..14!
    center_wave_y = {
        9: 10, 10: 11, 11: 11, 12: 10, 13: 11, 14: 12,
        15: 12, 16: 11, 17: 11, 18: 12, 19: 11, 20: 11, 21: 11, 22: 10
    }
    for x, yc in center_wave_y.items():
        # Shadow pocket behind rolled edge
        px(img, x, yc - 1, PK[0] if x > 16 else RT[1])
        # Thick curled lip highlight (top of roll)
        if x in (11, 12, 13, 15, 16, 17):
            px(img, x, yc, PK[4])
        elif x < 16:
            px(img, x, yc, PK[3])
        else:
            px(img, x, yc, PK[3] if x in (19, 20) else PK[2])
        # Forward-facing thick curled leaf wall (2px high for unmistakable thick curled edge!)
        px(img, x, yc + 1, PK[2] if x <= 16 else PK[1])
        px(img, x, yc + 2, RT[1] if x <= 15 else PK[0])
        # Dark bottom outline of center curled leaf
        px(img, x, yc + 3, INK[0])

    # Pale branching central midrib & veins on Center Leaf (x=15..16, y=4..10)
    # Thick pale cream-lilac midrib tapering toward front curl
    px(img, 15, 4, WH[6]); px(img, 16, 4, WH[5])
    px(img, 15, 5, WH[6]); px(img, 16, 5, PK[5])
    px(img, 15, 6, WH[5]); px(img, 16, 6, PK[5])
    px(img, 15, 7, PK[5]); px(img, 16, 7, PK[4])
    px(img, 15, 8, PK[5]); px(img, 15, 9, PK[4])
    px(img, 16, 9, PK[4]); px(img, 15, 10, PK[4])

    # Branching lateral ribs off center midrib
    # Left branches
    px(img, 14, 6, PK[5]); px(img, 13, 7, PK[4]); px(img, 11, 8, PK[4]); px(img, 10, 8, PK[3])
    px(img, 14, 8, PK[4]); px(img, 13, 9, PK[4]); px(img, 12, 9, PK[3])
    # Right branches
    px(img, 17, 6, PK[5]); px(img, 18, 7, PK[4]); px(img, 19, 7, PK[4]); px(img, 20, 8, PK[3])
    px(img, 17, 8, PK[4]); px(img, 18, 9, PK[4]); px(img, 19, 9, PK[3])

    # --- ONE BOUND STEM AT BACK-CENTER (x=13..18, y=0..4) ---
    # Fleshy pale-purple cabbage stalk stub at y=0..2 bound tightly by straw/hemp twine at y=2..4!
    # Stalk end outline
    hline(img, 14, 17, 0, INK[0])
    px(img, 13, 1, INK[0]); px(img, 18, 1, INK[0])
    # Cut stalk core (pale cabbage pith + purple rind)
    px(img, 14, 1, PK[4]); px(img, 15, 1, WH[6]); px(img, 16, 1, WH[5]); px(img, 17, 1, PK[3])

    # Bound twine wrap around gathered stem (x=13..18, y=2..4)
    px(img, 12, 2, WD[0]); px(img, 19, 2, WD[0])
    px(img, 12, 3, WD[0]); px(img, 19, 3, WD[0])
    hline(img, 13, 18, 2, ST[4])
    px(img, 13, 2, ST[5]); px(img, 14, 2, ST[5]); px(img, 18, 2, ST[2])
    hline(img, 13, 18, 3, ST[3])
    px(img, 14, 3, ST[4]); px(img, 15, 3, ST[2]); px(img, 16, 3, ST[4]); px(img, 18, 3, ST[1])
    hline(img, 13, 18, 4, WD[1])
    # Small twine knot & tail on front-left of binding
    px(img, 15, 2, ST[5]); px(img, 15, 4, ST[3]); px(img, 16, 4, WD[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-bellows-neck-bottle": (32, 32, draw_bellows_neck_bottle),
        "fa-chamomile-balm-wheel": (32, 16, draw_chamomile_balm_wheel),
        "fa-purple-cabbage-dye-fan": (32, 16, draw_purple_cabbage_dye_fan),
    }

    for sprite_id, (ew, eh, fn) in sprites.items():
        img = fn()
        if img.mode != "RGBA" or img.size != (ew, eh):
            raise ValueError(f"{sprite_id}: expected RGBA {ew}x{eh}, got {img.mode} {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()