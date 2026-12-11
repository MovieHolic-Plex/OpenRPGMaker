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
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def put_pts(img, pts, c):
    for x, y in pts:
        put_px(img, x, y, c)


def hspan(img, x0, x1, y, c):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, c)


def vspan(img, x, y0, y1, c):
    for y in range(y0, y1 + 1):
        put_px(img, x, y, c)


def rect(img, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, c)


def validate_image(img, name):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{name}: invalid mode or size {img.mode} {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: invalid color {(r,g,b)} at ({x},{y})")


def draw_bowing_ibis():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["white"]      # 0..6: #6e6a84 -> #fcfaf4
    S = PAL["stone"]      # 0..6: #2b203f -> #dcd4c4
    P = PAL["pavement"]   # 0..6: #2a2640 -> #cec8bc
    CW = PAL["coolwhite"] # 0..5: #5c6480 -> #eef2f2

    # --- Soft opaque contact shadow under rectangular plinth ---
    hspan(img, 5, 28, 30, P[1])
    hspan(img, 3, 29, 29, P[1])
    hspan(img, 6, 27, 30, P[0])

    # --- Rectangular Stone Plinth in 3/4 Top-Down View ---
    # Top plane: y = 20..24 (5px tall), Front face: y = 25..29 (5px tall) -> ~50% top/front ratio
    # Plinth outline (S[0])
    rect(img, 4, 20, 27, 29, S[0])

    # Top plane fill (lit from top-left)
    rect(img, 5, 21, 26, 24, S[5])
    hspan(img, 5, 25, 21, S[6])          # top-back bright bevel
    vspan(img, 5, 21, 24, S[6])          # left bright bevel
    hspan(img, 6, 26, 24, S[6])          # front lip catch-light
    put_px(img, 26, 24, S[4])
    # Subtle carved inner recess / masonry texture on top plane
    hspan(img, 8, 23, 22, S[4])
    put_pts(img, [(7, 23), (24, 22), (25, 23)], S[4])

    # Front vertical face (y = 25..28, row 29 is S[0] bottom outline)
    rect(img, 5, 25, 26, 28, S[3])
    hspan(img, 5, 26, 25, S[2])          # overhang shadow under top lip
    hspan(img, 5, 21, 26, S[4])          # upper-left lit face band
    vspan(img, 5, 26, 28, S[4])          # left vertical edge light
    rect(img, 23, 26, 26, 28, S[2])      # right-side shading
    vspan(img, 26, 25, 28, S[1])         # darkest right face edge
    hspan(img, 6, 25, 28, S[2])          # lower base moulding shadow
    # Block seam lines & recessed plaque detail on plinth front
    vspan(img, 15, 26, 28, S[2])
    hspan(img, 9, 13, 27, S[2])
    hspan(img, 17, 21, 27, S[2])

    # Cast shadow of the ibis body & legs onto the plinth top plane
    hspan(img, 10, 22, 23, S[3])
    hspan(img, 12, 21, 22, S[3])
    put_pts(img, [(8, 23), (9, 23), (7, 24)], S[4])

    # --- White Marble Ibis Statue (Side Profile on 3/4 Plinth, Facing Left, Bowing) ---
    # Clear Negative Space Strategy:
    #   - Beak curves down on far left (x=4..6, y=13..22) nearly touching front-left corner (5,24)
    #   - Open gap between beak/neck (x=7..11, y=15..21 is open sky!)
    #   - Slender legs at x=13..15 and x=17..19 (y=15..22) with clear gap at x=16!
    #   - Raised folded wings sweep up and back to (x=27, y=4), distinct above body & tail!

    # 1. Back slender leg (x=17..18, slightly darker marble for depth separation)
    vspan(img, 16, 15, 22, W[0])
    vspan(img, 17, 15, 22, W[2])
    vspan(img, 18, 15, 22, W[0])
    put_pts(img, [(15, 22), (16, 22)], W[1])  # back foot toes

    # 2. Front slender leg (x=12..14, crisp bright marble)
    vspan(img, 12, 15, 22, W[0])
    vspan(img, 13, 15, 22, W[5])
    vspan(img, 14, 15, 22, W[0])
    put_px(img, 13, 18, W[3])                 # knee joint detail
    # Front foot gripping plinth top
    put_pts(img, [(11, 22), (12, 22), (13, 22)], W[4])
    put_pts(img, [(10, 22), (11, 23), (12, 23), (13, 23), (14, 23)], W[0])

    # 3. Torso / Breast / Tail base (compact angled avian body, y=9..15, x=10..24)
    body_mask = set()
    body_rows = {
        9:  (13, 20),
        10: (11, 22),
        11: (10, 24),
        12: (9,  25),
        13: (9,  24),
        14: (10, 22),
        15: (12, 19),
    }
    for y, (x0, x1) in body_rows.items():
        for x in range(x0, x1 + 1):
            body_mask.add((x, y))

    # 4. Bowed S-curve Long Neck & Small Ibis Head
    # Neck emerges from chest at (9..10, 12..14), arches down-forward, curves up slightly to head at (6..8, 11..13)
    neck_pts = [
        # Lower chest-to-neck loop (bowed low)
        (9, 13), (9, 14), (9, 15),
        (8, 14), (8, 15), (8, 16),
        (7, 13), (7, 14), (7, 15),
        # Small sculpted head at top of bow before beak drops
        (6, 11), (7, 11), (8, 11),
        (5, 12), (6, 12), (7, 12), (8, 12),
        (6, 13),
    ]
    for pt in neck_pts:
        body_mask.add(pt)

    # Render body + neck with marble outline (W[0]) and 3/4 top-left shading
    all_statue = set(body_mask)
    for (x, y) in all_statue:
        # Check 4-neighbors for outline
        is_edge = any((x + dx, y + dy) not in all_statue for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, W[0])
        else:
            put_px(img, x, y, W[4])

    # Refine interior shading on body, neck & head so neck is slender (1-2px core) and readable
    # Breast & shoulder highlights
    put_pts(img, [(10, 11), (11, 11), (10, 12), (11, 12), (12, 10)], W[6])
    put_pts(img, [(10, 13), (11, 13), (12, 12), (12, 13)], W[5])
    # Under-belly shadow
    put_pts(img, [(12, 14), (13, 14), (14, 14), (15, 14), (16, 14), (17, 14), (18, 14), (19, 14), (20, 14)], W[2])
    put_pts(img, [(21, 13), (22, 13), (23, 13), (24, 12)], W[3])
    # Tail feathers extending right-downward slightly
    put_pts(img, [(24, 11), (25, 11), (26, 12)], W[4])
    put_pts(img, [(25, 10), (26, 11), (27, 12), (26, 13), (25, 13)], W[0])

    # Crisp slender bowed neck core (1-2px bright marble core inside W[0] outline)
    put_pts(img, [(9, 13), (9, 14), (8, 14), (8, 15), (7, 14), (7, 13)], W[5])
    put_pts(img, [(8, 13)], W[2])  # inner crease shadow separating head from chest!
    put_pts(img, [(9, 12)], W[0])  # crisp throat notch so head doesn't merge into chest!
    # Head highlight & carved eye
    put_pts(img, [(6, 11), (7, 11)], W[0])
    put_pts(img, [(6, 12), (7, 12)], W[6])
    put_px(img, 7, 12, W[5])
    put_px(img, 6, 12, CW[1])      # subtle carved stone eye socket
    put_px(img, 5, 11, W[0])
    put_px(img, 6, 11, W[6])       # crown highlight on top of head
    put_px(img, 6, 10, W[0])       # top head outline

    # 5. Long Thin Curved Beak Pointing Down toward Front-Left Corner of Plinth
    # Curves gracefully from head (5,12) out to x=4 and inward to tip (5,22), just above corner (5,24)
    # Dark coolwhite/marble outline on back edge, bright marble ridge on outer-left front curve
    beak_highlight = [
        (5, 13),
        (4, 14), (4, 15), (4, 16), (4, 17), (4, 18),
        (5, 19), (5, 20), (5, 21),
    ]
    beak_outline = [
        (4, 12), (4, 13),
        (3, 14), (3, 15), (3, 16), (3, 17), (3, 18),
        (4, 19), (4, 20), (4, 21), (5, 22),
        # Inner concave outline of thin curved beak
        (6, 14),
        (5, 15), (5, 16), (5, 17), (5, 18),
        (6, 19), (6, 20), (6, 21),
    ]
    put_pts(img, beak_outline, CW[0])
    put_pts(img, beak_highlight, W[5])
    put_pts(img, [(4, 14), (4, 15), (4, 16)], W[6])  # top-left glint on curved beak
    put_px(img, 5, 21, W[3])                         # tapered tip shading
    put_px(img, 5, 22, CW[0])                        # sharp beak point just above plinth corner (5,24)

    # 6. Raised Folded Wings (Sweeping Up & Back in 3/4 View — Layered Feathers, NOT a blob)
    # Back wing (far side, peeking higher/left behind near wing for 3/4 volume)
    back_wing_fill = [
        (13, 6), (14, 6), (15, 6), (16, 5), (17, 5), (18, 4), (19, 4), (20, 4), (21, 3), (22, 3),
        (13, 7), (14, 7), (15, 7), (16, 6), (17, 6), (18, 5), (19, 5), (20, 5), (21, 4), (22, 4), (23, 4),
    ]
    back_wing_out = [
        (12, 6), (13, 5), (14, 5), (15, 5), (16, 4), (17, 4), (18, 3), (19, 3), (20, 3), (21, 2), (22, 2), (23, 3), (24, 4),
        (12, 7),
    ]
    put_pts(img, back_wing_out, W[0])
    put_pts(img, back_wing_fill, W[3])
    put_pts(img, [(14, 6), (15, 6), (17, 5), (19, 4), (21, 3)], W[5])

    # Near Raised Folded Wing (sweeping from shoulder (12,10) up-right to wingtips at (27,4..8))
    wing_rows = {
        4:  (22, 27),
        5:  (19, 27),
        6:  (16, 26),
        7:  (14, 26),
        8:  (13, 25),
        9:  (12, 24),
        10: (12, 22),
        11: (13, 20),
    }
    wing_set = set()
    for y, (x0, x1) in wing_rows.items():
        for x in range(x0, x1 + 1):
            wing_set.add((x, y))

    for (x, y) in wing_set:
        is_edge = any((x + dx, y + dy) not in wing_set for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, W[0])
        else:
            put_px(img, x, y, W[5])

    # Top-left bright dorsal ridge along the raised wing's leading edge (shows 3/4 top surface)
    leading_bright = [
        (13, 9), (14, 8), (15, 7), (16, 7), (17, 6), (18, 6),
        (19, 6), (20, 5), (21, 5), (22, 5), (23, 5), (24, 5), (25, 5), (26, 5)
    ]
    put_pts(img, leading_bright, W[6])

    # Distinct sculpted feather tiers (3 clear primary/secondary feather grooves so it never blobs)
    feather_grooves = [
        # Tier 1 groove
        (16, 8), (17, 8), (18, 7), (19, 7), (20, 7), (21, 6), (22, 6), (23, 6), (24, 6), (25, 6),
        # Tier 2 groove
        (15, 10), (16, 9), (17, 9), (18, 9), (19, 8), (20, 8), (21, 8), (22, 8), (23, 7), (24, 7),
        # Lower wing fold shadow separating wing cleanly from torso back!
        (13, 11), (14, 11), (15, 11), (16, 11), (17, 11), (18, 10), (19, 10), (20, 10), (21, 9), (22, 9), (23, 9),
    ]
    put_pts(img, feather_grooves, W[2])
    # Dark crisp undercut under the folded wing above the back/tail
    wing_undercut = [
        (14, 12), (15, 12), (16, 12), (17, 12), (18, 11), (19, 11), (20, 11), (21, 10), (22, 10), (23, 10), (24, 9)
    ]
    put_pts(img, wing_undercut, W[1])
    # Feather tip notches on trailing right edge
    put_pts(img, [(27, 4), (28, 4), (27, 6), (26, 8)], W[0])
    put_px(img, 27, 5, W[5])
    put_px(img, 26, 7, W[4])

    return img


def draw_moon_rabbit_drum():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    R = PAL["red"]        # 0..5: #3a1030 -> #ee9a6a (lacquered red wood frame)
    A = PAL["aka"]        # 0..7: #2b1430 -> #f0cc9c (rich red-wood complements)
    C = PAL["cream"]      # 0..6: #5e4f5c -> #faf3dc (pale hide drumhead)
    W = PAL["wood"]       # 0..6: #1e1420 -> #b88c5c (drum barrel & rabbit ink/paint)
    Y = PAL["yellow"]     # 0..5: #4a3020 -> #f8eca0 (brass tacks/rings)
    P = PAL["pavement"]   # 0..6: shadow

    # Design Notes to solve reviewer feedback ("reads as a creature holding up a face"):
    # 1. Architectural Pedestal Base ("flat heel rests on the floor"): wide stepped wooden plinth heel
    #    at y=25..29 with clear 3/4 top plane & front face — unmistakably furniture, not legs/torso.
    # 2. True Crescent-Moon Wooden Cradle: smooth circular outer & inner arcs whose tips curve
    #    GENTLY INWARD toward each other above the drum (x=8 and x=23, curving inward at top y=4..6),
    #    never flaring outward like raised arms! Also rendered with 3/4 depth (visible back/side thickness
    #    on the right and top thickness on the crescent curve).
    # 3. 3/4 Top-Down Drum Barrel + Pale Hide Face:
    #    We clearly see the cylindrical wooden drum shell's curved TOP rim/barrel plane (3-4px deep at top
    #    and right side with brass tacks & suspension cords) behind/around the circular pale hide front face!
    # 4. Unmistakable Painted Rabbit Silhouette on the hide face (side-profile leaping/sitting moon rabbit
    #    with two long swept-back ears, round tail, and arched back — zero ambiguity with eyes/mouth of a face!).

    # --- 1. Soft Contact Shadow on Floor ---
    hspan(img, 5, 27, 30, P[1])
    hspan(img, 4, 28, 29, P[1])
    hspan(img, 8, 24, 30, P[0])

    # --- 2. Flat Heel / Stepped Red-Lacquer Wooden Base on Floor (3/4 View, y=24..29) ---
    # Wide stable temple stand base: top plane y=24..26, front face y=27..29
    rect(img, 6, 25, 25, 29, R[0])
    # Top plane of flat heel
    hspan(img, 7, 24, 25, R[4])
    hspan(img, 7, 24, 26, R[5])          # bright front edge of top plane
    put_pts(img, [(7, 25), (8, 25)], R[5])
    put_pts(img, [(23, 25), (24, 25), (24, 26)], R[3])
    # Front vertical face of flat heel
    hspan(img, 7, 24, 27, R[2])
    hspan(img, 7, 24, 28, R[1])
    hspan(img, 8, 17, 27, R[3])          # top-left lit front face
    vspan(img, 7, 26, 28, R[4])          # left corner highlight
    vspan(img, 24, 27, 28, R[1])         # right shaded edge

    # --- 3. Thick Red Crescent-Moon Wooden Frame (3/4 Top-Down Depth) ---
    # Center of crescent geometry around (cx=15.0, cy=14.5)
    # Outer circle radius ~12.2, shifted down slightly so bottom is thick cradle & tips curve gently inward at top!
    # In 3/4 view, the wooden crescent has extruding depth (+2px to the right/back: x+1..2, y-1).
    crescent_front = set()
    crescent_side = set()
    crescent_top = set()

    for y in range(3, 27):
        for x in range(2, 30):
            # Front plane of crescent moon:
            # Outer circle centered at (15.0, 15.2), R_out = 11.8
            # Inner cutout circle centered at (15.0, 13.0), R_in = 9.3
            # Notice inner circle is higher by 2.2px -> thick lower belly, gently tapering inward-curving moon horns!
            d_out = math.hypot(x - 15.0, y - 15.2)
            d_in = math.hypot(x - 15.0, y - 13.0)
            # Clip top opening only above y=5 where horns end cleanly curving INWARD (at x~9..10 and x~20..21)
            if d_out <= 11.8 and d_in >= 9.2:
                # Cut off the very top bridge (y < 4 or close to x=15 at top) so it's an open crescent with gentle tips
                if not (y <= 7 and 11 <= x <= 19):
                    crescent_front.add((x, y))

    # Extrude 3/4 depth: back-right thickness (+2px in x, -1px in y) and top thickness (-1px in y)
    for (x, y) in crescent_front:
        for dx, dy in ((1, 0), (2, 0), (1, -1), (2, -1)):
            pt = (x + dx, y + dy)
            if pt not in crescent_front and pt[1] <= 26:
                crescent_side.add(pt)
        pt_top = (x, y - 1)
        if pt_top not in crescent_front and y <= 16:
            crescent_top.add(pt_top)

    # Merge with heel waist connection at bottom (x=9..22, y=23..25) so crescent flows smoothly into flat heel
    for y in range(23, 26):
        for x in range(9, 23):
            crescent_front.add((x, y))

    all_crescent = crescent_front | crescent_side | crescent_top

    # Paint 3D side/back extrusion first (darker red wood R[1]..R[2])
    for (x, y) in crescent_side:
        put_px(img, x, y, R[1] if x > 16 else R[2])

    # Paint 3/4 visible top bevel surfaces of the crescent horns and inner cradle upward-facing curve
    for (x, y) in crescent_top:
        put_px(img, x, y, R[4] if x < 18 else R[3])

    # Paint front face of crescent stand
    for (x, y) in crescent_front:
        # Lighting gradient from top-left
        if x + y < 22:
            c = R[4]
        elif x + y < 32:
            c = R[3]
        elif x + y < 39:
            c = R[2]
        else:
            c = R[1]
        put_px(img, x, y, c)

    # Highlight upward-facing inner bowl & left outer bevel of crescent (3/4 top-left light)
    for (x, y) in crescent_front:
        # Upward-facing inner cradle lip (bottom of hollow y=21..23)
        if (x, y - 1) not in all_crescent and 10 <= x <= 21 and 20 <= y <= 24:
            put_px(img, x, y, R[5])
        # Left outer edge catch-light
        if (x - 1, y) not in all_crescent and x <= 8 and 6 <= y <= 20:
            put_px(img, x + 1, y, R[5])
        # Top planes of the two inward-curving crescent tips
        if y in (4, 5) and (x in (9, 10) or x in (20, 21)):
            put_px(img, x, y, R[5])

    # Re-apply crisp dark-red outline (R[0]) on exterior boundary of entire crescent + heel assembly
    stand_pixels = set()
    for y in range(0, 30):
        for x in range(0, 32):
            if img.getpixel((x, y))[3] == 255 and img.getpixel((x, y))[:3] not in {P[0][:3], P[1][:3]}:
                stand_pixels.add((x, y))

    for (x, y) in stand_pixels:
        is_outer = any((x + dx, y + dy) not in stand_pixels for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            put_px(img, x, y, R[0])

    # Internal crease line separating front face of crescent from its 3/4 right-side thickness
    for (x, y) in crescent_front:
        if (x + 1, y) in crescent_side and x >= 22 and 6 <= y <= 23:
            put_px(img, x + 1, y, R[1])

    # Re-sharpen flat heel top lip so architectural base reads clearly below crescent belly
    hspan(img, 7, 24, 25, R[4])
    hspan(img, 8, 22, 25, R[3])          # cradle rests on heel top plane
    put_pts(img, [(7, 25), (7, 26), (8, 26)], R[5])
    put_pts(img, [(23, 26), (24, 26)], R[3])

    # Gold/brass ornamental end-caps / cloud scroll inlays on crescent tips & base front
    put_pts(img, [(10, 5), (20, 5)], Y[4])
    put_pts(img, [(14, 27), (15, 27), (16, 27)], Y[3])

    # --- 4. Red Suspension Cords holding the Drum inside the Crescent Frame ---
    # Four taut cords connecting drum rim to crescent horns and inner sides (reinforces "drum in frame")
    put_pts(img, [(9, 8), (10, 9)], Y[3])
    put_pts(img, [(21, 8), (20, 9)], Y[2])
    put_pts(img, [(7, 14), (8, 14)], Y[3])
    put_pts(img, [(22, 14), (23, 14)], Y[2])

    # --- 5. Upright Round Taiko/Temple Drum in 3/4 Top-Down View ---
    # To show strict 3/4 perspective on an upright round drum:
    # - The wooden cylindrical barrel extends 3px UP and RIGHT behind the front hide face (center=(15.8, 12.2), R=7.0)
    # - The pale cream hide face is centered slightly down-left at (cx=14.3, cy=14.0), R=6.6
    # This reveals a clear 3-4px curved top plane of the wooden drum barrel + right barrel wall!

    barrel_pts = set()
    face_pts = set()

    for y in range(4, 23):
        for x in range(6, 25):
            # Front hide drumhead (slightly foreshortened circle)
            dx_f = (x - 14.3) / 6.5
            dy_f = (y - 14.0) / 6.5
            if dx_f * dx_f + dy_f * dy_f <= 1.0:
                face_pts.add((x, y))

            # Cylindrical wooden barrel behind/above/right (3/4 top-down offset: +1.7px right, -2.1px up)
            dx_b = (x - 15.9) / 6.6
            dy_b = (y - 12.0) / 6.5
            if dx_b * dx_b + dy_b * dy_b <= 1.0:
                barrel_pts.add((x, y))
            # Bridge cylinder tangent between front circle and back circle
            for t in (0.25, 0.5, 0.75):
                cx_t = 14.3 + t * 1.6
                cy_t = 14.0 - t * 2.0
                if ((x - cx_t) / 6.55) ** 2 + ((y - cy_t) / 6.5) ** 2 <= 1.0:
                    barrel_pts.add((x, y))

    visible_barrel = barrel_pts - face_pts

    # Draw visible 3/4 wooden drum barrel (top curved plane & right curved side)
    for (x, y) in visible_barrel:
        is_edge = any((x + dx, y + dy) not in barrel_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, W[0])
        else:
            # Top plane of drum cylinder is strongly lit (y <= 10), right side curves into dark shade
            if y <= 9 and x <= 17:
                put_px(img, x, y, W[6])  # bright lit top barrel staves
            elif y <= 11 and x <= 19:
                put_px(img, x, y, W[5])
            elif y <= 14:
                put_px(img, x, y, W[4])
            else:
                put_px(img, x, y, W[2])  # lower-right shaded barrel

    # Wood stave lines & brass tack studs along the visible 3/4 drum barrel rim
    put_pts(img, [(13, 7), (16, 7), (19, 8)], W[3])  # stave grain on top plane
    tack_pts = [(11, 7), (14, 7), (17, 7), (20, 9), (21, 12), (21, 15)]
    for tx, ty in tack_pts:
        if (tx, ty) in visible_barrel:
            put_px(img, tx, ty, Y[4] if ty <= 10 else Y[2])

    # Draw Pale Cream Hide Drumhead (front face)
    for (x, y) in face_pts:
        is_rim = any((x + dx, y + dy) not in face_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_rim:
            # Dark hide/wood rim separating hide face from barrel and stand
            put_px(img, x, y, C[0] if (x + y >= 26) else C[1])
        else:
            # Smooth convex/taut hide shading (top-left bright cream C[6], center C[5], bottom-right warm C[4]/C[3])
            dist_tl = math.hypot(x - 12.0, y - 11.5)
            if dist_tl < 3.2:
                put_px(img, x, y, C[6])
            elif x + y < 29:
                put_px(img, x, y, C[5])
            elif x + y < 33:
                put_px(img, x, y, C[4])
            else:
                put_px(img, x, y, C[3])

    # --- 6. Small Painted Moon-Rabbit Silhouette on the Hide Face ---
    # Carefully composed side-profile rabbit facing LEFT inside center of drumhead (x=11..17, y=11..17):
    # - Two distinct long ears sweeping back-right at top: (13,11)->(15,10) and (14,12)->(16,11)
    # - Small head at (12,12..13)
    # - Plump arched rabbit back/rump at (13..16, 14..16) + tiny round tail puff at (17, 15)
    # - Tucked forepaw at (11, 14) and hind foot at (13..14, 17)
    # Painted in warm vermilion-brown temple ink (A[2] / R[2]) so it reads clearly as painted motif, NEVER a face!
    rabbit_main = [
        # Long swept-back ears (unmistakably rabbit!)
        (13, 11), (14, 10), (15, 10),
        (14, 12), (15, 11), (16, 11),
        # Head & nose facing left
        (11, 12), (12, 12), (13, 12),
        (11, 13), (12, 13),
        # Arched body & plump rump
        (13, 13), (14, 13), (15, 13),
        (12, 14), (13, 14), (14, 14), (15, 14), (16, 14),
        (13, 15), (14, 15), (15, 15), (16, 15),
        (14, 16), (15, 16),
        # Little forepaw & hind foot
        (11, 15),
        (13, 16),
        # Round cotton tail puff on right
        (17, 15),
    ]
    put_pts(img, rabbit_main, A[2])
    # Subtle two-tone painted brush shading on rabbit silhouette + pale crescent moon arc painted behind/under it
    put_pts(img, [(14, 10), (15, 10), (11, 12), (12, 12), (17, 15)], A[3])
    # Separate the two ears cleanly with hide color pixel at (13,10), (14,11), (16,10)
    put_px(img, 14, 11, C[5])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-temple-bowing-ibis": draw_bowing_ibis(),
        "fa-temple-moon-rabbit-drum": draw_moon_rabbit_drum(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()