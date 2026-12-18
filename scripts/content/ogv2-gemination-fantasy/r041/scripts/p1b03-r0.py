import math
import os
import pathlib
import random
import sys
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put_px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put_px(img, x, y, color)


def rect_fill(img, x1, y1, x2, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            put_px(img, x, y, color)


def draw_giants_brass_key():
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    B = PAL["yellow"]  # 0:outline, 1:deep, 2:mid-dark, 3:base, 4:bright, 5:spec
    S = PAL["ink"]     # 0:deep shadow, 1:soft shadow

    # Build top surface pixel map: (x, y) -> color
    top_px = {}

    # 1. Square open bow tilted diagonally on left (x=2..15)
    # Upper bar of square bow
    for x in range(2, 15):
        sh = 2 if x <= 4 else (1 if x <= 9 else 0)
        y0 = 1 + sh
        top_px[(x, y0)] = B[4] if x < 12 else B[3]
        top_px[(x, y0 + 1)] = B[3]
    top_px[(5, 2)] = B[5]
    top_px[(6, 2)] = B[5]
    top_px[(10, 1)] = B[5]

    # Lower bar of square bow
    for x in range(4, 16):
        sh = 2 if x <= 4 else (1 if x <= 9 else 0)
        y0 = 9 + sh
        top_px[(x, y0)] = B[4] if x < 11 else B[3]
        top_px[(x, y0 + 1)] = B[3] if x < 12 else B[2]
    top_px[(6, 10)] = B[5]

    # Left bar of square bow (angled slightly to stay orthogonal to diagonal shaft)
    for y in range(3, 12):
        x0 = 2 if y <= 6 else (3 if y <= 9 else 4)
        top_px[(x0, y)] = B[4]
        top_px[(x0 + 1, y)] = B[3]
    top_px[(2, 4)] = B[5]
    top_px[(3, 7)] = B[4]

    # Right bar of square bow
    for y in range(1, 11):
        x0 = 13 if y <= 5 else 14
        top_px[(x0, y)] = B[4] if y <= 4 else B[3]
        top_px[(x0 + 1, y)] = B[3] if y <= 5 else B[2]

    # 2. Long bench-length diagonal shaft sloping up-right (x=15..45)
    def shaft_y(x):
        if x <= 21:
            return 5
        elif x <= 27:
            return 4
        elif x <= 33:
            return 3
        elif x <= 39:
            return 2
        else:
            return 1

    for x in range(15, 46):
        sy = shaft_y(x)
        top_px[(x, sy)] = B[4]
        top_px[(x, sy + 1)] = B[3]
        if x in (19, 20, 29, 30, 36, 43):
            top_px[(x, sy)] = B[5]

    # Heavy forged bolster collar where shaft meets bow (x=16..17)
    for x in (16, 17):
        top_px[(x, 4)] = B[5] if x == 16 else B[4]
        top_px[(x, 5)] = B[4]
        top_px[(x, 6)] = B[3]
        top_px[(x, 7)] = B[2]

    # Mid-shaft decorative brass ring (x=24..25)
    for x in (24, 25):
        top_px[(x, 3)] = B[5] if x == 24 else B[4]
        top_px[(x, 4)] = B[4]
        top_px[(x, 5)] = B[3]
        top_px[(x, 6)] = B[2]

    # 3. Three deep brass teeth projecting forward-downward at the bit end
    teeth_specs = [
        (28, 30, 5, 10),  # Tooth 1
        (34, 36, 4, 9),   # Tooth 2
        (40, 42, 3, 8),   # Tooth 3
    ]
    for tx1, tx2, ty1, ty2 in teeth_specs:
        for y in range(ty1, ty2 + 1):
            top_px[(tx1, y)] = B[4]
            top_px[(tx1 + 1, y)] = B[3]
            top_px[(tx2, y)] = B[2]
            # Ward groove notch across mid-tooth
            if y == ty1 + 2:
                top_px[(tx1, y)] = B[3]
                top_px[(tx1 + 1, y)] = B[2]
                top_px[(tx2, y)] = B[1]
            elif y == ty1 + 3:
                top_px[(tx1, y)] = B[5]
                top_px[(tx1 + 1, y)] = B[4]

    # Build 2px vertical 3/4 front face below top surface
    front_px = {}
    for (x, y) in top_px:
        if (x, y + 1) not in top_px:
            # Shade right side & lower ledges darker
            is_collar = x in (16, 17, 24, 25)
            c1 = B[3] if is_collar and x in (16, 24) else B[2]
            front_px[(x, y + 1)] = c1
        if (x, y + 2) not in top_px and (x, y + 2) not in front_px:
            front_px[(x, y + 2)] = B[1]

    # Refine tooth vertical front faces so right edge of each tooth is darker
    for tx1, tx2, ty1, ty2 in teeth_specs:
        if (tx1, ty2 + 1) in front_px:
            front_px[(tx1, ty2 + 1)] = B[3]
        if (tx2, ty2 + 1) in front_px:
            front_px[(tx2, ty2 + 1)] = B[1]
        if (tx2, ty2 + 2) in front_px:
            front_px[(tx2, ty2 + 2)] = B[1]

    body_coords = set(top_px.keys()) | set(front_px.keys())

    # Outline all 4-neighbors of brass body with darkest brass shade B[0]
    outline_coords = set()
    for (x, y) in body_coords:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in body_coords:
                outline_coords.add((nx, ny))

    all_key = body_coords | outline_coords

    # Ground contact shadow underneath bottom outline (opaque dark ramp pixels)
    shadow_px = {}
    for (x, y) in outline_coords:
        if (x, y - 1) in front_px and (x, y + 1) not in all_key:
            if 0 <= y + 1 < h:
                shadow_px[(x, y + 1)] = S[0]
            if 0 <= x + 1 < w and 0 <= y + 1 < h and (x + 1, y + 1) not in all_key:
                shadow_px.setdefault((x + 1, y + 1), S[1])

    # Render layers bottom to top
    for (x, y), col in shadow_px.items():
        put_px(img, x, y, col)
    for (x, y) in outline_coords:
        put_px(img, x, y, B[0])
    for (x, y), col in front_px.items():
        put_px(img, x, y, col)
    for (x, y), col in top_px.items():
        put_px(img, x, y, col)

    return img


def draw_stepped_paddle_base(img, cx_left, y_top, I, shade_shift=0):
    """Draws an 18px-wide broad iron paddle with 3-tier stepped upper edges in 3/4 view."""
    # Tiers relative to cx_left (total inner width 18px: 0..17, outlines at -1 and 18)
    # Outer steps: dx 0..2 and 15..17 (y_top + 4)
    # Mid steps:   dx 3..5 and 12..14 (y_top + 2)
    # Center crest: dx 6..11          (y_top + 0)
    def step_y(dx):
        if 6 <= dx <= 11:
            return y_top
        elif 3 <= dx <= 5 or 12 <= dx <= 14:
            return y_top + 2
        else:
            return y_top + 4

    y_bot = y_top + 14
    for dx in range(18):
        x = cx_left + dx
        sy = step_y(dx)
        # Top outline
        put_px(img, x, sy, I[0])
        # 2px visible 3/4 top thickness plane on every stepped edge
        top_c1 = I[max(2, 6 - shade_shift)] if dx < 10 else I[max(2, 5 - shade_shift)]
        top_c2 = I[max(2, 5 - shade_shift)] if dx < 12 else I[max(1, 4 - shade_shift)]
        put_px(img, x, sy + 1, top_c1)
        put_px(img, x, sy + 2, top_c2)
        # Vertical step riser outlines where steps drop
        if dx in (3, 6):
            vline(img, x - 1, sy, sy + 2, I[0])
        if dx in (11, 14):
            vline(img, x + 1, sy, sy + 2, I[0])
        # Front iron face below top thickness
        for y in range(sy + 3, y_bot + 1):
            base_idx = 3 if dx < 7 else (2 if dx < 14 else 1)
            idx = max(1, base_idx - (1 if shade_shift > 0 and dx > 10 else 0))
            put_px(img, x, y, I[idx])

    # Left and right iron outlines
    vline(img, cx_left - 1, y_top + 4, y_bot, I[0])
    vline(img, cx_left + 18, y_top + 4, y_bot, I[0])

    # Forged rivets along upper center band
    put_px(img, cx_left + 7, y_top + 3, I[5])
    put_px(img, cx_left + 10, y_top + 3, I[5])
    put_px(img, cx_left + 4, y_top + 5, I[4])
    put_px(img, cx_left + 13, y_top + 5, I[3])


def draw_forge_waterwheel_paddles():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    I = PAL["steel"]  # 0..6 iron ramp
    W = PAL["wood"]   # 0..6 oak ramp
    S = PAL["ink"]    # 0..2 contact shadow

    # 1. Soft opaque ground contact shadow under oak cradle
    hline(img, 3, 28, 30, S[0])
    put_px(img, 2, 30, S[1])
    put_px(img, 29, 30, S[1])
    hline(img, 9, 22, 29, S[0])

    # 2. Back oak cradle tie-beam peeking behind paddles (y=16..20)
    rect_fill(img, 3, 16, 28, 17, W[4])
    hline(img, 3, 28, 15, W[0])
    rect_fill(img, 3, 18, 28, 20, W[2])

    # 3. Back & Middle broad iron waterwheel paddles leaning in cradle
    draw_stepped_paddle_base(img, 9, 1, I, shade_shift=1)
    draw_stepped_paddle_base(img, 7, 6, I, shade_shift=0)

    # 4. Left & right low oak cradle side arms (3/4 top plane + front/side depth)
    # Left oak arm (x=1..5, y=16..29)
    vline(img, 1, 17, 28, W[0])
    vline(img, 5, 16, 24, W[0])
    hline(img, 2, 4, 16, W[0])
    for y in range(17, 24):
        put_px(img, 2, y, W[6] if y < 21 else W[5])
        put_px(img, 3, y, W[5])
        put_px(img, 4, y, W[4])

    # Right oak arm (x=25..30, y=16..29)
    vline(img, 25, 16, 24, W[0])
    vline(img, 30, 17, 28, W[0])
    hline(img, 26, 29, 16, W[0])
    for y in range(17, 24):
        put_px(img, 26, y, W[5] if y < 20 else W[4])
        put_px(img, 27, y, W[4])
        put_px(img, 28, y, W[3])
        put_px(img, 29, y, W[2])

    # 5. Front broad iron paddle (x=6..23, y=11..24)
    draw_stepped_paddle_base(img, 6, 11, I, shade_shift=0)

    # 6. Front oak cradle crossbeam & carved skid feet (y=24..29)
    # Top plane of front oak crossbeam (y=24..25)
    hline(img, 2, 29, 23, W[0])
    hline(img, 2, 29, 24, W[6])
    hline(img, 2, 29, 25, W[5])
    # Shaded right end of top plane
    hline(img, 22, 29, 24, W[5])
    hline(img, 23, 29, 25, W[4])
    # Front vertical oak face (y=26..28)
    rect_fill(img, 2, 26, 29, 26, W[4])
    rect_fill(img, 2, 27, 29, 27, W[3])
    rect_fill(img, 2, 28, 8, 28, W[2])
    rect_fill(img, 23, 28, 29, 28, W[1])
    # Wood grain texture & joinery pegs on front oak beam
    hline(img, 10, 15, 26, W[3])
    hline(img, 18, 25, 26, W[3])
    hline(img, 6, 12, 27, W[2])
    hline(img, 20, 27, 27, W[2])
    put_px(img, 3, 26, W[5])
    put_px(img, 4, 27, W[1])
    put_px(img, 27, 26, W[4])
    put_px(img, 28, 27, W[1])
    # Cradle bottom outline with raised center arch & sturdy skid feet
    vline(img, 1, 24, 28, W[0])
    vline(img, 30, 24, 28, W[0])
    hline(img, 2, 8, 29, W[0])
    hline(img, 9, 22, 28, W[0])
    hline(img, 23, 29, 29, W[0])

    # 7. Curved iron scoop facing forward on the front paddle (juts forward over cradle top!)
    # Concave trough spans x=5..24, y=15..25
    # Left & right curved side cheeks projecting forward
    vline(img, 5, 16, 22, I[0])
    vline(img, 6, 17, 21, I[5])
    put_px(img, 6, 18, I[6])
    put_px(img, 6, 22, I[0])

    vline(img, 24, 16, 22, I[0])
    vline(img, 23, 17, 21, I[3])
    put_px(img, 23, 17, I[4])
    put_px(img, 23, 22, I[0])

    # Scoop upper crease, recessed shadow, lit upward-curving belly, and arched forward lip
    for x in range(7, 23):
        # Forward curve profile: deeper projection in center
        if 11 <= x <= 18:
            arch = 2
        elif 9 <= x <= 20:
            arch = 1
        else:
            arch = 0

        y_top_crease = 15 if 11 <= x <= 18 else 16
        y_lip = 21 + arch  # 21 at sides -> 22 -> 23 in center

        # Sharp crease under upper flat paddle flange
        put_px(img, x, y_top_crease, I[0])
        # Deep shadow inside upper overhang of curved scoop
        put_px(img, x, y_top_crease + 1, I[1])
        if y_top_crease + 2 < y_lip - 2:
            put_px(img, x, y_top_crease + 2, I[1] if x > 15 else I[2])

        # Mid concave transition
        put_px(img, x, y_lip - 3, I[3] if x < 16 else I[2])
        # Upward-facing curved scoop belly catching top-left light
        belly_c1 = I[5] if 8 <= x <= 15 else (I[4] if x <= 19 else I[3])
        belly_c2 = I[6] if 9 <= x <= 13 else (I[5] if 7 <= x <= 17 else I[4])
        put_px(img, x, y_lip - 2, belly_c1)
        put_px(img, x, y_lip - 1, belly_c2)

        # Rolled forward-projecting scoop lip
        lip_c = I[6] if x <= 15 else (I[5] if x <= 19 else I[4])
        put_px(img, x, y_lip, lip_c)
        # Front vertical thickness of rolled lip
        put_px(img, x, y_lip + 1, I[2] if x <= 15 else I[1])
        # Dark iron outline under overhanging scoop lip
        put_px(img, x, y_lip + 2, I[0])

    # Cast shadow of forward-jutting scoop onto the oak cradle's top plane
    hline(img, 9, 20, 25, W[2])
    hline(img, 11, 18, 25, W[1])

    return img


def draw_empty_copper_beak_bin(img, y0, K, C):
    """Draws an outward-tipped deep copper bin shaped like an open beak at row y0."""
    hline(img, 7, 24, y0, C[0])

    def y_lip(x):
        if x in (7, 24):
            return y0 + 2
        elif x in (8, 9, 10, 21, 22, 23):
            return y0 + 3
        elif x in (11, 12, 13, 18, 19, 20):
            return y0 + 4
        else:
            return y0 + 5

    # Copper side cheeks emerging from cabinet slot
    put_px(img, 7, y0 + 1, K[0])
    put_px(img, 8, y0 + 1, K[6])
    put_px(img, 8, y0 + 2, K[5])

    put_px(img, 24, y0 + 1, K[0])
    put_px(img, 23, y0 + 1, K[4])
    put_px(img, 23, y0 + 2, K[3])

    # Deep hollow interior of tipped copper bin
    for x in range(9, 23):
        yl = y_lip(x)
        for y in range(y0 + 1, yl):
            if y == y0 + 1:
                col = K[0] if x in (9, 22) else K[1]
            elif y == yl - 1 and 11 <= x <= 20:
                col = K[1]  # crisp inner crease behind bright beak rim
            else:
                # Top-left light illuminates right-center inner copper wall
                col = K[1] if x <= 12 else (K[2] if x <= 16 else K[3])
            put_px(img, x, y, col)

    # Flared outer copper outlines overlapping cabinet stiles (x=6 and x=25)
    vline(img, 6, y0 + 2, y0 + 5, K[0])
    vline(img, 25, y0 + 2, y0 + 5, K[0])

    # Protruding V-beak copper front facets
    for x in range(7, 25):
        yl = y_lip(x)
        # Upper beak rim
        if x <= 14:
            rim_c = K[7] if x >= 10 else K[6]
        elif x in (15, 16):
            rim_c = K[7]
        else:
            rim_c = K[5] if x <= 20 else K[4]
        put_px(img, x, yl, rim_c)

        # Two-Row angled copper beak plates (lit left facet, bright center ridge, shaded right)
        if x <= 14:
            c1, c2 = K[5], K[4]
        elif x == 15:
            c1, c2 = K[6], K[5]
        elif x == 16:
            c1, c2 = K[4], K[3]
        else:
            c1, c2 = K[3], K[2]
        put_px(img, x, yl + 1, c1)
        put_px(img, x, yl + 2, c2)

        # Small rivet accent near prow
        if x == 13:
            put_px(img, x, yl + 1, K[6])
        if x == 18:
            put_px(img, x, yl + 1, K[4])

        # Bottom copper outline of beak
        put_px(img, x, yl + 3, K[0])

    # Beak cast shadow on charcoal divider rail below
    hline(img, 10, 21, y0 + 8, C[1])
    hline(img, 13, 18, y0 + 9, C[0])


def draw_smiths_tilt_bin():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    C = PAL["asphalt"]  # 0..5 charcoal-grey cabinet ramp
    K = PAL["aka"]      # 0..7 rich copper ramp
    N = PAL["steel"]    # 0..6 forged iron nail heads ramp
    S = PAL["ink"]      # 0..2 contact shadow

    # 1. Ground contact shadow
    hline(img, 5, 26, 46, S[0])
    put_px(img, 4, 46, S[1])
    put_px(img, 27, 46, S[1])
    hline(img, 10, 21, 45, S[0])

    # 2. Narrow charcoal-grey cabinet top plane (y=2..12 -> 11px tall = 25% of 44px height)
    hline(img, 5, 26, 2, C[0])
    # Raised top-tray rim & recessed charcoal top surface
    for y in range(3, 11):
        put_px(img, 5, y, C[0])
        put_px(img, 26, y, C[0])
        if y == 3:
            hline(img, 6, 22, 3, C[5])
            hline(img, 23, 25, 3, C[4])
        else:
            put_px(img, 6, y, C[5])
            put_px(img, 25, y, C[3])
            # Recessed top tray interior (x=7..24)
            for x in range(7, 25):
                if y == 4 or x == 7:
                    col = C[2]
                elif x <= 18 and y <= 8:
                    col = C[4]
                else:
                    col = C[3]
                put_px(img, x, y, col)
    # Corner rivets on cabinet top tray
    put_px(img, 8, 5, C[5])
    put_px(img, 23, 5, C[4])
    put_px(img, 8, 9, C[5])
    put_px(img, 23, 9, C[4])

    # Overhanging front top cornice molding (x=4..27, y=11..12)
    put_px(img, 4, 11, C[0])
    put_px(img, 27, 11, C[0])
    hline(img, 5, 19, 11, C[5])
    hline(img, 20, 25, 11, C[4])
    put_px(img, 26, 11, C[3])

    put_px(img, 4, 12, C[0])
    put_px(img, 27, 12, C[0])
    hline(img, 5, 18, 12, C[3])
    hline(img, 19, 26, 12, C[2])

    # 3. Narrow charcoal-grey cabinet front carcass & base feet (x=5..26, y=13..45)
    rect_fill(img, 6, 13, 25, 42, C[0])
    vline(img, 5, 13, 42, C[0])
    vline(img, 26, 13, 42, C[0])
    # Left lit stile & right shaded stile
    vline(img, 6, 14, 42, C[3])
    vline(img, 25, 14, 42, C[1])
    for ry in (14, 23, 32):
        put_px(img, 6, ry, C[4])
        put_px(img, 25, ry, C[2])

    # Horizontal divider rails between bays
    hline(img, 7, 24, 21, C[3])
    hline(img, 7, 24, 22, C[2])
    hline(img, 7, 24, 30, C[3])
    hline(img, 7, 24, 31, C[2])

    # Base plinth & bracket feet (x=4..27, y=43..45)
    put_px(img, 4, 43, C[0])
    put_px(img, 27, 43, C[0])
    hline(img, 5, 14, 43, C[3])
    hline(img, 15, 26, 43, C[2])

    # Left foot
    put_px(img, 4, 44, C[0])
    hline(img, 5, 8, 44, C[2])
    put_px(img, 9, 44, C[0])
    hline(img, 4, 9, 45, C[0])

    # Center skirt arch outline
    hline(img, 10, 21, 44, C[0])

    # Right foot
    put_px(img, 22, 44, C[0])
    hline(img, 23, 26, 44, C[1])
    put_px(img, 27, 44, C[0])
    hline(img, 22, 27, 45, C[0])

    # 4. Upper and middle outward-tipped deep copper beak bins
    draw_empty_copper_beak_bin(img, 13, K, C)
    draw_empty_copper_beak_bin(img, 22, K, C)

    # 5. Lowest deep copper beak bin tipped wider open & filled with broad square nail heads
    y0 = 31
    hline(img, 7, 24, y0, C[0])

    def y_lip3(x):
        if x in (6, 25):
            return 37
        elif x in (7, 8, 9, 22, 23, 24):
            return 38
        elif x in (10, 11, 12, 19, 20, 21):
            return 39
        else:
            return 40

    # Wide-flaring copper side cheeks (x=5..7 on left, x=24..26 on right)
    vline(img, 6, 32, 34, K[0])
    vline(img, 5, 35, 40, K[0])
    vline(img, 7, 32, 35, K[6])
    vline(img, 6, 35, 38, K[6])

    vline(img, 25, 32, 34, K[0])
    vline(img, 26, 35, 40, K[0])
    vline(img, 24, 32, 35, K[4])
    vline(img, 25, 35, 38, K[3])

    # Fill open bin mouth with dark iron crevices N[0] first
    for x in range(7, 25):
        yl = y_lip3(x)
        y_start = 32 if 8 <= x <= 23 else 35
        for y in range(y_start, yl):
            put_px(img, x, y, N[0])

    # Helper to draw a broad 3x3 square forged nail head clipped above the copper beak lip
    nail_facets = [
        [N[6], N[5], N[4]],
        [N[5], N[4], N[3]],
        [N[4], N[3], N[2]],
    ]

    def draw_square_nail(nx, ny, bright=False):
        for dy in range(3):
            for dx in range(3):
                px, py = nx + dx, ny + dy
                if 7 <= px <= 24 and py < y_lip3(px):
                    col = nail_facets[dy][dx]
                    if bright and dx == 1 and dy == 1:
                        col = N[5]
                    put_px(img, px, py, col)

    # Back tier of 3x3 broad square nail heads (y=32..34, separated by 1px N[0] crevices)
    draw_square_nail(8, 32, bright=True)
    draw_square_nail(12, 32, bright=False)
    draw_square_nail(16, 32, bright=True)
    draw_square_nail(20, 32, bright=False)

    # Front staggered tier of 3x3 broad square nail heads (y=36..38)
    draw_square_nail(7, 36, bright=False)
    draw_square_nail(11, 36, bright=True)
    draw_square_nail(15, 36, bright=True)
    draw_square_nail(19, 36, bright=False)
    # Tucked right-corner partial nail head
    if 36 < y_lip3(23):
        put_px(img, 23, 36, N[5])
        put_px(img, 24, 36, N[4])
        put_px(img, 23, 37, N[4])
        put_px(img, 24, 37, N[3])

    # Lowest bin's protruding V-beak copper front face (y_lip3 down to y_lip3 + 4)
    for x in range(6, 26):
        yl = y_lip3(x)
        if x <= 14:
            rim_c = K[7] if x >= 9 else K[6]
        elif x in (15, 16):
            rim_c = K[7]
        else:
            rim_c = K[5] if x <= 21 else K[4]
        put_px(img, x, yl, rim_c)

        if x <= 14:
            c1, c2, c3 = K[5], K[4], K[3]
        elif x == 15:
            c1, c2, c3 = K[6], K[5], K[4]
        elif x == 16:
            c1, c2, c3 = K[4], K[3], K[2]
        else:
            c1, c2, c3 = K[3], K[2], K[1]

        put_px(img, x, yl + 1, c1)
        put_px(img, x, yl + 2, c2)
        put_px(img, x, yl + 3, c3)
        if x == 13:
            put_px(img, x, yl + 1, K[6])
        if x == 18:
            put_px(img, x, yl + 1, K[4])
        put_px(img, x, yl + 4, K[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giants-brass-key", (48, 16), draw_giants_brass_key()),
        ("fa-forge-waterwheel-paddles", (32, 32), draw_forge_waterwheel_paddles()),
        ("fa-smiths-tilt-bin", (32, 48), draw_smiths_tilt_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()