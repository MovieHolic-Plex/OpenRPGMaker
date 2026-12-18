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


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, color)


def draw_ellipse_filled(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx if rx > 0 else 0
            dy = (y - cy) / ry if ry > 0 else 0
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, color)


def validate_image(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: illegal RGB {(r, g, b)} at ({x}, {y})")


def draw_captains_folding_chair():
    """
    32x32 px. A low teak deck chair stretches red-and-cream striped canvas
    between a steep reclining back and two crossed side rails.
    3/4 top-down view facing front-slightly-right/front with visible reclining
    backrest, slung canvas seat plane, top teak crossbar, front teak bar,
    and crossed teak X-frame side rails on left and right.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    teak = PAL["floorwood"]  # 0..5 warm rich teak
    wood_d = PAL["wood"]     # extra deep wood shadows
    red = PAL["red"]         # 0..5 red canvas
    crm = PAL["cream"]       # 0..6 cream canvas
    shd = PAL["asphalt"]     # opaque ground contact shadow
    brs = PAL["yellow"]      # brass pins/hinges

    # 1. Ground contact shadow under legs & low seat
    draw_ellipse_filled(img, 15.5, 28.0, 12.5, 2.6, shd[1])
    draw_ellipse_filled(img, 15.5, 28.0, 10.5, 1.8, shd[0])
    fill_rect(img, 4, 24, 27, 26, shd[1])
    fill_rect(img, 6, 25, 25, 27, shd[0])

    # 2. Rear support strut / back notched leg base (behind canvas)
    # Left & right rear base skids extending back
    for x in range(5, 27):
        put(img, x, 22, wood_d[0])
        put(img, x, 23, teak[1])
    # Rear upright adjustment props
    for y in range(11, 23):
        put(img, 6, y, wood_d[0])
        put(img, 7, y, teak[1])
        put(img, 24, y, teak[1])
        put(img, 25, y, wood_d[0])

    # 3. Left X-rail (back leg sloping top-front to bottom-back, front leg top-back to bottom-front)
    # Left outer frame occupies x=3..7
    # Back-sloping rail (top-back x=5,y=4 down to front-bottom x=4,y=28)
    for y in range(4, 29):
        # Steep main backrest stile going down into front foot
        t = (y - 4) / 24.0
        xc = int(round(6.0 - 2.0 * t))
        put(img, xc - 1, y, wood_d[0])
        put(img, xc, y, teak[4] if y < 18 else teak[3])
        put(img, xc + 1, y, teak[5] if y < 14 else teak[2])
        put(img, xc + 2, y, wood_d[0])

    # Left crossing leg: from mid-backrest (x=6,y=12) diagonally forward/back-down to rear foot (x=7,y=26)
    # and front armrest/cross-rail from front seat bar (x=4,y=21) to rear base (x=7,y=26)
    for step in range(16):
        t = step / 15.0
        lx = int(round(4.0 + 4.0 * t))
        ly = int(round(14.0 + 13.0 * t))
        put(img, lx - 1, ly, wood_d[0])
        put(img, lx, ly, teak[3])
        put(img, lx + 1, ly, teak[4] if step < 8 else teak[2])
        put(img, lx + 2, ly, wood_d[0])

    # 4. Top wooden header dowel (stretches across top of steep backrest y=3..5, x=6..25)
    for x in range(6, 26):
        put(img, x, 2, wood_d[0])
        put(img, x, 3, teak[5] if x < 20 else teak[4])
        put(img, x, 4, teak[3] if x < 20 else teak[2])
        put(img, x, 5, wood_d[0])
    # Left & right end caps of top bar
    fill_rect(img, 5, 3, 6, 4, teak[4])
    put(img, 4, 3, wood_d[0])
    put(img, 4, 4, wood_d[0])
    fill_rect(img, 25, 3, 26, 4, teak[2])
    put(img, 27, 3, wood_d[0])
    put(img, 27, 4, wood_d[0])

    # 5. Striped canvas sling!
    # Two clear planes in 3/4 view:
    # - Steep reclining backrest: y=5..17, gently curving inward (sagging) and widening slightly toward front
    # - Low deep seat hammock plane (top plane ~35% of sprite height): y=17..24, stretching forward to front knee bar
    # Stripes run vertically/longitudinally from top dowel down backrest and forward across seat to front dowel!
    # Canvas width: x from 7 to 24 at top, widening slightly to x from 6 to 25 at front bar (3/4 perspective + slight angle)
    for y in range(5, 25):
        if y < 17:
            # Steep reclining back plane
            prog = (y - 5) / 12.0
            sag = int(round(math.sin(prog * math.pi) * 1.0))
            x_left = 7
            x_right = 24
        else:
            # Top-facing slung seat plane (clearly visible 3/4 top surface)
            prog = (y - 17) / 7.0
            sag = 1
            x_left = 6 if y >= 19 else 7
            x_right = 25 if y >= 19 else 24

        for x in range(x_left, x_right + 1):
            # Perspective fan of stripes from center x=15.5
            rel = (x - 15.5) / (0.88 + 0.14 * ((y - 5) / 20.0))
            stripe_idx = int(math.floor((rel + 10.5) / 2.2))
            is_red = (stripe_idx % 2 == 0)

            # Canvas edge outline
            if x == x_left or x == x_right:
                c = red[0] if is_red else crm[0]
                put(img, x, y + (1 if (x_left + 2 < x < x_right - 2 and y == 24) else 0), c)
                put(img, x, y, c)
                continue

            # Lighting based on plane, hammock crease at y=16..18, and top-left light source
            right_bias = 1 if x > 18 else 0
            if y == 5:
                # Shadow right under top wooden bar
                c = red[1] if is_red else crm[2]
            elif y < 15:
                # Upper reclined backrest catches good top-left light
                if y < 10 and x < 17:
                    c = red[4] if is_red else crm[6]
                else:
                    c = red[3 - right_bias] if is_red else crm[5 - right_bias]
            elif y in (15, 16, 17):
                # Deep hammock fold/crease between back and seat
                c = red[1] if is_red else crm[2]
                if y == 16 and 9 <= x <= 22:
                    c = red[0] if is_red else crm[1]
            elif y < 23:
                # Top plane of seat! Strongly lit from above
                if x < 16 and y in (19, 20, 21):
                    c = red[4] if is_red else crm[6]
                elif x < 21:
                    c = red[3] if is_red else crm[5]
                else:
                    c = red[2] if is_red else crm[4]
            else:
                # Front curve rolling over front wooden crossbar (y=23..24)
                if y == 23:
                    c = red[4 - right_bias] if is_red else crm[6 - right_bias]
                else:
                    c = red[2 - right_bias] if is_red else crm[3 - right_bias]

            put(img, x, y, c)

    # Subtle woven canvas texture / stitched hem along left and right canvas borders
    for y in range(6, 24, 2):
        xl = 7 if y < 19 else 6
        xr = 24 if y < 19 else 25
        put(img, xl + 1, y, crm[2])
        put(img, xr - 1, y, crm[1])

    # 6. Front wooden seat crossbar (knee rail wrapped/visible at y=24..26, x=5..26)
    # Canvas wraps over center x=7..24 at y=24..25, exposed teak ends and lower bar edge
    for x in range(5, 27):
        if x <= 7 or x >= 24:
            put(img, x, 23, wood_d[0])
            put(img, x, 24, teak[4] if x < 16 else teak[3])
            put(img, x, 25, teak[2] if x < 16 else teak[1])
            put(img, x, 26, wood_d[0])
        else:
            # Front hanging apron of striped canvas + dark teak bar peeking underneath
            rel = (x - 15.5) / 1.02
            stripe_idx = int(math.floor((rel + 10.5) / 2.2))
            is_red = (stripe_idx % 2 == 0)
            put(img, x, 25, red[1] if is_red else crm[2])
            put(img, x, 26, red[0] if is_red else crm[0])
            put(img, x, 27, wood_d[0])

    # 7. Foreground / Prominent Crossed Side Rails (Left & Right X-frames) & Teak Arm/Side Bars
    # Redraw crisp crossed side rails on both sides so the X-cross silhouette reads unmistakably at 1x!
    # Left side crossed rails (x=2..7):
    # Rail A1: top-back (x=6, y=4) -> front-bottom foot (x=3, y=28)
    for y in range(4, 29):
        t = (y - 4) / 24.0
        xc = int(round(6.0 - 3.0 * t))
        put(img, xc - 1, y, wood_d[0])
        put(img, xc, y, teak[5] if y < 16 else teak[4])
        put(img, xc + 1, y, teak[3])
        if y < 26:
            put(img, xc + 2, y, wood_d[0])

    # Rail A2 (crossing over A1): front-seat side (x=3, y=16) -> rear-bottom foot (x=8, y=27)
    for step in range(15):
        t = step / 14.0
        xc = int(round(3.0 + 5.0 * t))
        yc = int(round(15.0 + 12.0 * t))
        put(img, xc - 1, yc, wood_d[0])
        put(img, xc, yc, teak[4])
        put(img, xc + 1, yc, teak[3])
        put(img, xc + 2, yc, wood_d[0])
    # Brass pivot rivet at left X intersection (~x=4, y=20)
    put(img, 4, 19, brs[4])
    put(img, 5, 20, brs[2])

    # Right side crossed rails (x=24..29) - shaded slightly darker as right side away from top-left light:
    # Rail B1: top-back (x=25, y=4) -> front-bottom foot (x=28, y=28)
    for y in range(4, 29):
        t = (y - 4) / 24.0
        xc = int(round(25.0 + 3.0 * t))
        if y < 26:
            put(img, xc - 2, y, wood_d[0])
        put(img, xc - 1, y, teak[3] if y < 15 else teak[2])
        put(img, xc, y, teak[2] if y < 15 else teak[1])
        put(img, xc + 1, y, wood_d[0])

    # Rail B2 (crossing B1): front-seat side (x=28, y=15) -> rear-bottom foot (x=23, y=27)
    for step in range(15):
        t = step / 14.0
        xc = int(round(28.0 - 5.0 * t))
        yc = int(round(15.0 + 12.0 * t))
        put(img, xc - 2, yc, wood_d[0])
        put(img, xc - 1, yc, teak[3])
        put(img, xc, yc, teak[2])
        put(img, xc + 1, yc, wood_d[0])
    # Brass pivot rivet at right X intersection (~x=27, y=19)
    put(img, 27, 19, brs[3])
    put(img, 26, 20, brs[1])

    # Clean foot caps at bottom of the 4 feet
    for fx, fy in [(3, 29), (8, 28), (23, 28), (28, 29)]:
        put(img, fx - 1, fy, wood_d[0])
        put(img, fx, fy, wood_d[0])
        put(img, fx + 1, fy, wood_d[0])

    return img


def draw_sugarcane_bundle():
    """
    32x16 px. A broad bundle of jointed purple sugarcane lies under two straw ties,
    with pale cut ends at the front and green leaf tips at the back.
    Strict 3/4 top-down view: bundle lies diagonally/broadly so pale pithy cut circular
    ends face front-left, broad top & front surfaces of stacked jointed purple stalks fill
    the middle under two golden straw bindings, and fresh green leaf blades flare out at back-right.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    purp = PAL["rooftile"]   # 0:#2b203f, 1:#562945, 2:#7a3440 (deep purple-plum sugarcane)
    pink = PAL["pink"]       # 0:#3c1c38, 1:#6a3050, 2:#984c6a, 3:#c47088 (purple-magenta highlights & nodes)
    ink = PAL["ink"]         # 0:#1a1226, 1:#2b203f, 2:#3d2f52
    crm = PAL["cream"]       # 0..6 pale pithy cut sugarcane interior
    strw = PAL["straw"]      # 0..5 straw ties
    fol = PAL["foliage"]     # 0..6 green leaf tips
    shd = PAL["asphalt"]     # ground contact shadow

    # 1. Soft opaque contact shadow underneath the broad bundle (y=11..14, x=2..29)
    for x in range(3, 29):
        put(img, x, 13, shd[1])
        if 5 <= x <= 25:
            put(img, x, 14, shd[0])
    fill_rect(img, 2, 11, 27, 12, shd[1])

    # 2. Green leaf tips flaring out at the back-right (x=21..30, y=1..11)
    # Multiple layered pointed sugarcane leaves in 3/4 perspective
    leaf_blades = [
        # (start_x, start_y, dx_list_per_step, shade_top, shade_bot)
        [(21, 4), (23, 3), (25, 2), (27, 2), (29, 3)],
        [(22, 6), (24, 5), (26, 4), (28, 4), (30, 5)],
        [(21, 7), (24, 7), (27, 6), (29, 7), (30, 8)],
        [(20, 9), (23, 9), (26, 9), (28, 10), (29, 11)],
        [(19, 3), (21, 2), (23, 1), (25, 1)],
    ]
    # Base leaf mass outline & body
    for y in range(2, 12):
        x_end = 30 - abs(y - 6) // 2
        for x in range(20, x_end + 1):
            if y == 2 or y == 11 or x == x_end:
                put(img, x, y, fol[0])
            elif y < 6:
                put(img, x, y, fol[4] if (x + y) % 3 != 0 else fol[5])
            elif y < 9:
                put(img, x, y, fol[3] if (x + y) % 2 == 0 else fol[4])
            else:
                put(img, x, y, fol[2])

    # Crisp individual leaf blade tips & highlights so leaves look sharp and organic
    # Top-back bright leaf tip
    for x, y in [(21, 2), (22, 2), (23, 1), (24, 1), (25, 1), (26, 2)]:
        put(img, x, y, fol[0])
    for x, y in [(22, 3), (23, 2), (24, 2), (25, 2), (26, 3), (27, 3)]:
        put(img, x, y, fol[5])
    put(img, 24, 2, fol[6])
    # Upper-right long arching blade
    for x in range(24, 31):
        yy = 3 if x < 28 else (4 if x < 30 else 5)
        put(img, x, yy - 1, fol[0])
        put(img, x, yy, fol[6] if x < 28 else fol[5])
        put(img, x, yy + 1, fol[3])
    put(img, 31, 5, fol[0])
    # Mid-right blade
    for x in range(23, 31):
        yy = 6 if x < 27 else 7
        put(img, x, yy, fol[5] if x < 28 else fol[4])
        put(img, x, yy + 1, fol[2])
    put(img, 31, 7, fol[0])
    # Lower-right shaded blade
    for x in range(22, 30):
        yy = 9 if x < 26 else 10
        put(img, x, yy, fol[3])
        put(img, x, yy + 1, fol[1])
        put(img, x, yy + 2, fol[0])
    # Carve small V notches between leaf tips on right edge
    put(img, 30, 2, (0, 0, 0, 0))
    put(img, 31, 2, (0, 0, 0, 0))
    put(img, 31, 3, (0, 0, 0, 0))
    put(img, 30, 6, fol[0])
    put(img, 31, 6, (0, 0, 0, 0))
    put(img, 30, 9, fol[0])
    put(img, 30, 11, (0, 0, 0, 0))

    # 3. Broad stacked bundle of jointed purple sugarcane stalks (x=3..23, y=2..13)
    # Define 6 distinct horizontal/slightly-angled stalks stacked in 3/4 view:
    # Top plane stalks (3 rows across top of broad bundle: y=2..7) + Front face stalks (2-3 rows at y=8..12)
    stalks = [
        # (x_start, x_end, y_top, height, lit_level)  -- slight 3/4 stagger: back stalks shifted right/up!
        (6, 23, 2, 2, 2),   # far-back top stalk
        (5, 23, 4, 2, 3),   # mid-top stalk (brightest top plane)
        (4, 22, 6, 2, 3),   # front-top stalk (bright top plane edge)
        (3, 22, 8, 2, 2),   # upper-front face stalk
        (4, 21, 10, 2, 1),  # lower-front face stalk (shaded bottom/front)
    ]

    # Dark purple-ink top & bottom outer outline of stalk bundle
    for x in range(6, 24):
        put(img, x, 1, ink[0])
    for x in range(4, 22):
        put(img, x, 12, ink[0])
        if 5 <= x <= 20:
            put(img, x, 13, ink[0])

    for idx, (xs, xe, yt, hh, lit) in enumerate(stalks):
        for x in range(xs, xe + 1):
            # Jointed sugarcane nodes every 4 pixels (staggered per stalk for natural realism!)
            node_pos = (x + idx * 2) % 4 == 0
            pre_node = (x + idx * 2) % 4 == 3

            if lit == 3:
                c_hi = pink[3]
                c_mid = pink[2]
                c_lo = purp[1]
            elif lit == 2:
                c_hi = pink[2]
                c_mid = pink[1]
                c_lo = purp[0]
            else:
                c_hi = pink[1]
                c_mid = purp[1]
                c_lo = ink[0]

            if node_pos:
                # Pale waxy purplish-cream growth ring (joint node!)
                put(img, x, yt, crm[3] if lit >= 2 else pink[2])
                put(img, x, yt + 1, pink[2] if lit >= 2 else pink[1])
            elif pre_node:
                # Dark indentation right next to joint ring
                put(img, x, yt, purp[1] if lit >= 2 else ink[1])
                put(img, x, yt + 1, ink[0])
            else:
                put(img, x, yt, c_hi)
                put(img, x, yt + 1, c_mid if idx < 3 else c_lo)

        # Greenish sheath transition where stalks meet leaves on the right
        put(img, xe, yt, fol[2])
        put(img, xe, yt + 1, fol[1])
        put(img, xe + 1, yt, fol[3] if lit >= 2 else fol[2])

    # Crease lines separating top plane from front face so 3/4 volume pops
    for x in range(5, 22):
        if (x % 4) != 1:
            put(img, x, 8, ink[1] if x < 14 else ink[0])

    # 4. Two Straw Ties cinching the broad bundle (at x=9..10 and x=17..18)
    for tx in (9, 17):
        # Outline edges slightly cinched inward at top & bottom
        put(img, tx, 1, strw[0])
        put(img, tx + 1, 1, strw[0])
        for y in range(2, 13):
            if y in (2, 3, 4):
                # Top plane of straw tie (bright)
                put(img, tx, y, strw[5] if y == 3 else strw[4])
                put(img, tx + 1, y, strw[3])
            elif y in (5, 6, 7):
                # Upper curve of tie
                put(img, tx, y, strw[4])
                put(img, tx + 1, y, strw[2])
            elif y in (8, 9, 10):
                # Front face of straw tie
                put(img, tx, y, strw[3])
                put(img, tx + 1, y, strw[1])
            else:
                # Bottom shaded wrap of tie
                put(img, tx, y, strw[1])
                put(img, tx + 1, y, strw[0])
        put(img, tx, 13, strw[0])
        put(img, tx + 1, 13, strw[0])

        # Twisted straw knot / loose end sticking out slightly on top-front of each tie
        put(img, tx - 1, 5, strw[4])
        put(img, tx - 1, 6, strw[2])
        put(img, tx + 2, 5, strw[0])

    # 5. Pale Cut Ends at the Front-Left (x=1..6, y=2..13)
    # Cluster of 7 circular/oval pale pithy cross-sections arranged in a broad 2-layer bundle end!
    cut_ends = [
        # (cx, cy) from back-top to front-bottom
        (5, 3),
        (7, 3),
        (3, 5),
        (5, 6),
        (2, 8),
        (4, 9),
        (6, 10),
        (3, 11),
    ]
    for cx, cy in cut_ends:
        # Dark purple rind rim around each cut stalk end
        for dy in range(-1, 3):
            for dx in range(-1, 3):
                if (dx in (-1, 2)) and (dy in (-1, 2)):
                    continue
                put(img, cx + dx, cy + dy, purp[0] if dy < 1 else ink[0])
        # Pale creamy-white sugarcane pith interior (2x2 px)
        put(img, cx, cy, crm[6])
        put(img, cx + 1, cy, crm[5])
        put(img, cx, cy + 1, crm[5])
        put(img, cx + 1, cy + 1, crm[3])

    return img


def draw_brass_porthole_stack():
    """
    32x32 px. Two salvaged brass portholes lie face up in the sand, with the blue
    glass lid of the upper one hinged upright behind its open ring.
    3/4 top-down view:
    - Sandy base / nestled sand mounds around bottom rim.
    - Lower brass porthole lying flat face-up (foreshortened 3/4 ellipse), bolted flange,
      blue glass visible inside, shifted slightly bottom-right/left.
    - Upper brass porthole stacked slightly offset on top of the lower one, lying face-up
      with an open dark/interior cavity ring (showing lower porthole/sand beneath),
      and its hinged brass-rimmed blue glass lid standing upright at the back!
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    sand = PAL["cream"]      # warm beach sand mounds & contact
    earth = PAL["earth"]     # deeper wet/shaded sand
    brs = PAL["yellow"]      # 0:#4a3020, 1:#7a5420, 2:#aa8024, 3:#d4ac38, 4:#ecd060, 5:#f8eca0
    cpr = PAL["floorwood"]   # warm bronze/aged brass shadows
    gls = PAL["glass"]       # 0..6 blue nautical porthole glass
    stl = PAL["steel"]       # inner latch / hinge pin accents

    # 1. Sand bed & soft drifted sand piles around the salvaged portholes (y=19..30, x=2..29)
    draw_ellipse_filled(img, 16.0, 25.0, 13.5, 5.2, earth[1])
    draw_ellipse_filled(img, 15.8, 24.8, 12.8, 4.6, sand[2])
    draw_ellipse_filled(img, 15.0, 24.2, 11.5, 3.8, sand[3])
    # Outline sand edge softly with darker sand shade (no black box)
    for y in range(19, 31):
        for x in range(1, 31):
            r, g, b, a = img.getpixel((x, y))
            if a == 255:
                # Check if boundary pixel
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not (0 <= nx < 32 and 0 <= ny < 32) or img.getpixel((nx, ny))[3] == 0:
                        is_edge = True
                        break
                if is_edge:
                    put(img, x, y, earth[0] if y > 24 else sand[1])

    # Sand highlights on top-left drift and small sand grains
    for sx, sy in [(4, 24), (5, 23), (6, 23), (5, 25), (7, 27), (25, 26), (26, 25)]:
        put(img, sx, sy, sand[4])
    for sx, sy in [(9, 28), (14, 29), (20, 29), (24, 27), (27, 25)]:
        put(img, sx, sy, earth[1])

    # Helper to draw a thick 3/4 foreshortened brass porthole base lying face-up
    def draw_flat_porthole(cx, cy, rx, ry, thick, has_glass=True):
        # Extruded vertical cylinder front wall (thickness = thick px)
        for dy_t in range(thick, 0, -1):
            for y in range(int(cy - ry - 1), int(cy + ry + 2)):
                for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                    dx = (x - cx) / rx
                    dy = (y - cy) / ry
                    d2 = dx * dx + dy * dy
                    if d2 <= 1.0:
                        # Front-facing cylindrical rim side
                        if y + dy_t >= cy:
                            if d2 >= 0.76 or dy_t == thick:
                                put(img, x, y + dy_t, brs[0])
                            elif x < cx - 2:
                                put(img, x, y + dy_t, brs[2])
                            elif x < cx + 3:
                                put(img, x, y + dy_t, brs[1])
                            else:
                                put(img, x, y + dy_t, cpr[1])

        # Top face of outer bolted brass flange
        irx = rx * 0.62
        iry = ry * 0.58
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    idx = (x - cx) / irx
                    idy = (y - cy) / iry
                    id2 = idx * idx + idy * idy
                    if d2 >= 0.84:
                        # Outer brass flange outline
                        put(img, x, y, brs[0])
                    elif id2 > 1.0:
                        # Flat top plane of brass flange ring
                        angle_lit = (-dx - dy)  # top-left bright, bottom-right shaded
                        if angle_lit > 0.55:
                            put(img, x, y, brs[4])
                        elif angle_lit > -0.15:
                            put(img, x, y, brs[3])
                        elif angle_lit > -0.7:
                            put(img, x, y, brs[2])
                        else:
                            put(img, x, y, brs[1])
                    elif id2 >= 0.72:
                        # Inner raised brass collar outline / bevel
                        put(img, x, y, brs[0] if dy < 0 else brs[4])
                    else:
                        # Inside the circular opening!
                        if has_glass:
                            # Closed blue nautical glass lens
                            g_lit = (-idx - idy)
                            if (x + y) % 5 == 0 and idx < 0.2 and idy < 0.2:
                                put(img, x, y, gls[5])
                            elif g_lit > 0.35:
                                put(img, x, y, gls[4])
                            elif g_lit > -0.25:
                                put(img, x, y, gls[3])
                            else:
                                put(img, x, y, gls[2])
                        else:
                            # Open ring! Deep interior wall at top edge + view of lower porthole glass/brass below
                            if y <= cy - iry + 2.2:
                                # Inner vertical brass throat wall seen in 3/4 perspective
                                put(img, x, y, brs[1] if x < cx else brs[0])
                            else:
                                # Glimpse of lower porthole's dark blue glass & shadow inside the open ring
                                if x < cx - 1:
                                    put(img, x, y, gls[2])
                                elif x < cx + 2:
                                    put(img, x, y, gls[1])
                                else:
                                    put(img, x, y, gls[0])

        # Brass bolts / rivets spaced around the top flange
        for ang_deg in (25, 75, 135, 180, 225, 275, 325):
            rad = math.radians(ang_deg)
            bx = int(round(cx + math.cos(rad) * (rx * 0.80)))
            by = int(round(cy + math.sin(rad) * (ry * 0.80)))
            put(img, bx, by, brs[5] if ang_deg in (180, 225, 275) else brs[1])

    # 2. Lower salvaged brass porthole lying face-up in the sand (shifted slightly right-front)
    # Contact shadow in sand under lower porthole
    draw_ellipse_filled(img, 17.5, 24.5, 10.2, 4.8, earth[0])
    draw_flat_porthole(cx=17.0, cy=22.0, rx=9.8, ry=4.6, thick=2, has_glass=True)

    # Partial sand drift lapping slightly over front-right bottom edge of lower porthole
    for sx, sy, sc in [
        (23, 27, sand[3]), (24, 27, sand[4]), (25, 26, sand[3]), (26, 26, sand[2]),
        (8, 25, sand[4]), (9, 26, sand[3]), (10, 26, sand[2]),
    ]:
        put(img, sx, sy, sc)

    # 3. Cast shadow of upper porthole onto lower porthole
    draw_ellipse_filled(img, 14.5, 20.2, 9.2, 4.3, cpr[0])

    # 4. Upper salvaged brass porthole lying face-up (open ring!), stacked slightly up-left on lower one
    draw_flat_porthole(cx=14.0, cy=18.2, rx=9.4, ry=4.5, thick=3, has_glass=False)
    # Front screw-dog latch lug on front rim of upper open porthole (x=13..15, y=22..24)
    fill_rect(img, 13, 22, 14, 24, brs[0])
    put(img, 13, 22, brs[4])
    put(img, 14, 22, brs[3])
    put(img, 13, 23, brs[2])

    # 5. Upright Hinged Lid of Upper Porthole standing open behind its ring!
    # Center of upright lid: ucx=14.0, ucy=8.5, rx=7.4, ry=6.8 (nearly circular, slightly angled in 3/4 view,
    # with visible 2px brass rim thickness on the right/back edge!)
    ucx, ucy = 14.0, 8.5
    urx, ury = 7.4, 6.6

    # Back/right 3D thickness of upright brass lid (shifted +1..+2 in x)
    for dx_t in (2, 1):
        for y in range(int(ucy - ury - 1), int(ucy + ury + 2)):
            for x in range(int(ucx - urx - 1), int(ucx + urx + 2)):
                nx = (x - ucx) / urx
                ny = (y - ucy) / ury
                if nx * nx + ny * ny <= 1.0:
                    put(img, x + dx_t, y, brs[0] if dx_t == 2 else brs[1])

    # Front face of upright brass-rimmed blue glass lid
    girx, giry = urx * 0.68, ury * 0.68
    for y in range(int(ucy - ury - 1), int(ucy + ury + 2)):
        for x in range(int(ucx - urx - 1), int(ucx + urx + 2)):
            nx = (x - ucx) / urx
            ny = (y - ucy) / ury
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                gnx = (x - ucx) / girx
                gny = (y - ucy) / giry
                gd2 = gnx * gnx + gny * gny

                if d2 >= 0.83:
                    # Dark brass outer silhouette
                    put(img, x, y, brs[0])
                elif gd2 > 1.0:
                    # Upright brass lid frame
                    lit = (-nx - ny)
                    if lit > 0.55:
                        put(img, x, y, brs[5])
                    elif lit > 0.0:
                        put(img, x, y, brs[4])
                    elif lit > -0.55:
                        put(img, x, y, brs[3])
                    else:
                        put(img, x, y, brs[2])
                elif gd2 >= 0.78:
                    # Inner brass bezel around glass
                    put(img, x, y, brs[1] if (-nx - ny) > 0 else brs[3])
                else:
                    # Upright thick blue glass pane!
                    # Diagonal sky specular reflection streak across blue glass
                    diag = gnx + gny * 0.85
                    if -0.45 <= diag <= -0.15:
                        put(img, x, y, gls[6])
                    elif 0.10 <= diag <= 0.28:
                        put(img, x, y, gls[5])
                    elif (-gnx - gny) > 0.2:
                        put(img, x, y, gls[4])
                    elif (-gnx - gny) > -0.35:
                        put(img, x, y, gls[3])
                    else:
                        put(img, x, y, gls[2])

    # Top fastening dog-ear / latch handle at top of upright lid (x=13..15, y=1..2)
    fill_rect(img, 12, 1, 15, 2, brs[0])
    put(img, 13, 1, brs[5])
    put(img, 14, 1, brs[4])
    put(img, 13, 2, brs[3])

    # Side dog-ear latches on upright lid (left x=6,y=8; right x=22,y=8)
    fill_rect(img, 5, 7, 6, 9, brs[0])
    put(img, 6, 8, brs[4])
    fill_rect(img, 22, 7, 23, 9, brs[0])
    put(img, 22, 8, brs[2])

    # Heavy brass hinge mechanism connecting bottom of upright lid (y=13..15) to back of upper ring
    fill_rect(img, 12, 13, 16, 15, brs[0])
    fill_rect(img, 13, 13, 15, 14, brs[3])
    put(img, 13, 13, brs[4])
    put(img, 12, 14, stl[3])
    put(img, 16, 14, stl[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    random.seed(42)

    sprites = {
        "fa-captains-folding-chair": (draw_captains_folding_chair(), (32, 32)),
        "fa-sugarcane-bundle": (draw_sugarcane_bundle(), (32, 16)),
        "fa-brass-porthole-stack": (draw_brass_porthole_stack(), (32, 32)),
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