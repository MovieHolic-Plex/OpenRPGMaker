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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode or size {img.mode} {img.size}")
    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r,g,b)} at ({x},{y}) not in palette")


def draw_kettle_pannier():
    """
    fa-camp-kettle-pannier (32x32)
    3/4 top-down leather saddle pannier bag with a plain single-buckled flap
    (no side-by-side buckles / face pareidolia) and a round copper kettle
    strapped onto its outside right wall by its arched handle, spout poking right,
    round lid clearly visible in 3/4 view.
    """
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    orange = PAL["orange"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Grounded opaque contact shadow beneath bag and protruding copper kettle
    hline(img, 4, 20, 27, asphalt[1])
    hline(img, 3, 27, 28, asphalt[0])
    hline(img, 5, 25, 28, asphalt[1])
    hline(img, 16, 26, 29, asphalt[0])
    hline(img, 18, 24, 29, asphalt[1])

    # 2. Top-back single wide saddle mount strap loop (1 tab, no twin ears)
    hline(img, 10, 14, 2, dwood[0])
    for y in (3, 4):
        put(img, 9, y, dwood[0])
        put(img, 10, y, dwood[4])
        put(img, 11, y, dwood[3])
        put(img, 12, y, dwood[3])
        put(img, 13, y, dwood[2])
        put(img, 14, y, dwood[1])
        put(img, 15, y, dwood[0])

    # 3. Leather saddle pannier lower body & 3D left side gusset (x=2..19, y=5..27)
    # Left gusset (x=2..5, y=7..26) showing 3D side depth
    for y in range(8, 25):
        put(img, 2, y, wood[0])
        for x in (3, 4):
            if y < 14:
                c = wood[4] if x == 3 else wood[3]
            elif y < 20:
                c = wood[3] if x == 3 else wood[2]
            else:
                c = wood[2] if x == 3 else wood[1]
            put(img, x, y, c)
        put(img, 5, y, wood[1])  # inner gusset seam
    put(img, 3, 7, wood[0])
    put(img, 4, 7, wood[4])
    put(img, 3, 25, wood[0])
    put(img, 4, 25, wood[1])
    put(img, 4, 26, wood[0])
    put(img, 5, 26, wood[1])

    # Main lower front body (x=5..19, y=15..27)
    for y in range(15, 27):
        for x in range(6, 19):
            if y <= 17:
                # Cast shadow directly beneath overhanging plain flap
                c = wood[1]
            else:
                if x < 10:
                    c = wood[4] if y < 22 else wood[3]
                elif x < 14:
                    c = wood[3] if y < 23 else wood[2]
                else:
                    # Shaded darker on right behind strapped kettle
                    c = wood[1] if x >= 15 else wood[2]
            put(img, x, y, c)

    # Subtle leather texture grain (no symmetrical dots)
    put(img, 7, 20, wood[5])
    put(img, 8, 21, wood[4])
    put(img, 12, 23, wood[2])

    # Bottom corner leather reinforcement patch on bottom-left
    for y in range(23, 27):
        for x in range(6, 9):
            if (x - 6) + (26 - y) <= 3:
                put(img, x, y, dwood[3] if x == 6 and y < 26 else dwood[2])

    # Bottom and right outline of pannier body
    hline(img, 5, 18, 27, wood[0])
    put(img, 5, 26, wood[0])
    put(img, 18, 26, wood[0])
    vline(img, 19, 11, 25, wood[0])

    # 4. Plain Leather Flap: 3/4 Top Plane (y=4..10) + Smooth Front Drop (y=10..16)
    # Top plane ( ~30% of bag height for clear 3/4 top-down perspective )
    top_bounds = {
        4: (6, 17),
        5: (5, 18),
        6: (4, 19),
        7: (3, 19),
        8: (3, 19),
        9: (4, 19),
        10: (5, 19),
    }
    for y, (x1, x2) in top_bounds.items():
        for x in range(x1, x2 + 1):
            if y == 4 or x == x1 or x == x2:
                put(img, x, y, wood[0])
            else:
                if y in (9, 10) and 6 <= x <= 15:
                    # Specular front fold ridge separating top plane from front drop
                    c = wood[6] if x <= 12 else wood[5]
                elif x <= 12 and y <= 8:
                    c = wood[5]
                elif x <= 15:
                    c = wood[4]
                else:
                    c = wood[3]
                put(img, x, y, c)
    put(img, 7, 6, wood[6])
    put(img, 8, 6, wood[6])
    put(img, 6, 7, wood[6])

    # Plain smooth vertical front hang of flap (y=11..16, x=5..19) - NO twin buckles!
    for y in range(11, 17):
        x1, x2 = 5, 19
        if y == 16:
            x1, x2 = 6, 17
        for x in range(x1, x2 + 1):
            if x == 5 or x == 19:
                put(img, x, y, wood[0])
            elif y == 16 or (y == 15 and x in (6, 17, 18)):
                put(img, x, y, dwood[0])
            else:
                if x <= 10 and y <= 13:
                    c = wood[5] if (x <= 8 and y == 11) else wood[4]
                elif x <= 14:
                    c = wood[3]
                else:
                    c = wood[2]
                put(img, x, y, c)

    # 5. Single leather closure billet & single brass buckle on left-center (x=8..11)
    # Lower strap tail below buckle
    for y in range(19, 23):
        put(img, 8, y, dwood[0])
        put(img, 9, y, dwood[4] if y < 22 else dwood[3])
        put(img, 10, y, dwood[2])
        put(img, 11, y, dwood[0])
    put(img, 9, 23, dwood[0])
    put(img, 10, 23, dwood[0])

    # Single brass buckle (4x3 at x=8..11, y=16..18)
    hline(img, 8, 11, 16, yellow[4])
    put(img, 8, 16, yellow[5])
    put(img, 11, 16, yellow[2])
    put(img, 8, 17, yellow[4])
    put(img, 9, 17, dwood[1])
    put(img, 10, 17, yellow[5])  # brass prong
    put(img, 11, 17, yellow[1])
    hline(img, 8, 10, 18, yellow[2])
    put(img, 11, 18, yellow[0])
    put(img, 8, 19, yellow[0])

    # Cast shadow on pannier behind the kettle
    for y in range(12, 26):
        put(img, 14, y, wood[1] if y < 16 else dwood[1])
        if y >= 17:
            put(img, 13, y, wood[1])

    # 6. Kettle Arched Iron Handle (drawn before lid/strap so strap wraps cleanly over it)
    # Hollow arch from left lug (16,13) up to y=7..8 across x=17..23 and down right (25,13)
    handle_pixels = [
        # Left upright
        (15, 10, steel[0]), (15, 11, steel[0]), (15, 12, steel[0]),
        (16, 9, steel[0]), (16, 10, steel[4]), (16, 11, steel[3]), (16, 12, steel[2]),
        (17, 10, steel[0]), (17, 11, steel[0]), (17, 12, steel[0]),
        # Top arch
        (16, 8, steel[0]), (17, 7, steel[0]), (18, 6, steel[0]), (19, 6, steel[0]),
        (20, 6, steel[0]), (21, 6, steel[0]), (22, 6, steel[0]), (23, 7, steel[0]),
        (17, 8, steel[5]), (18, 7, steel[5]), (19, 7, steel[5]), (20, 7, steel[4]),
        (21, 7, steel[4]), (22, 7, steel[3]), (23, 8, steel[2]),
        (18, 8, steel[2]), (19, 8, steel[1]), (20, 8, steel[0]), (21, 8, steel[0]),
        (22, 8, steel[0]), (23, 9, steel[0]),
        # Right upright
        (24, 7, steel[0]), (24, 8, steel[3]), (24, 9, steel[3]), (24, 10, steel[2]),
        (24, 11, steel[1]), (24, 12, steel[1]),
        (23, 10, steel[0]), (23, 11, steel[0]), (23, 12, steel[0]),
        (25, 8, steel[0]), (25, 9, steel[0]), (25, 10, steel[0]), (25, 11, steel[0]),
        (25, 12, steel[0]),
    ]
    for hx, hy, hc in handle_pixels:
        put(img, hx, hy, hc)

    # 7. Copper Kettle Body strapped to outside right of pannier (x=14..27, y=12..27)
    cx, cy = 20.5, 20.0
    rx, ry = 6.6, 7.2
    for y in range(13, 28):
        for x in range(14, 28):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                # Check if outline pixel
                is_edge = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    enx = (x + dx - cx) / rx
                    eny = (y + dy - cy) / ry
                    if enx * enx + eny * eny > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    put(img, x, y, orange[0])
                else:
                    # Spherical metallic copper shading with top-left light
                    ld = math.hypot(nx + 0.42, ny + 0.38)
                    if ld < 0.28:
                        c = orange[5]
                    elif ld < 0.58:
                        c = orange[4]
                    elif ld < 0.92:
                        c = orange[3]
                    elif ld < 1.24:
                        c = orange[2]
                    else:
                        # Core shadow with tiny bottom-right metallic bounce light
                        c = orange[2] if (x == 24 and y == 24) else orange[1]
                    put(img, x, y, c)

    # 8. Copper Gooseneck Spout poking cleanly out to the right (x=26..30, y=13..21)
    spout_pixels = [
        # Outer dark copper outline
        (27, 17, orange[0]), (27, 16, orange[0]), (28, 15, orange[0]),
        (28, 13, orange[0]), (29, 13, orange[0]), (30, 13, orange[0]),
        (30, 14, orange[0]), (30, 15, orange[0]), (30, 16, orange[0]),
        (29, 17, orange[0]), (29, 18, orange[0]), (28, 19, orange[0]),
        (28, 20, orange[0]), (27, 21, orange[0]),
        # Spout tube volume & bright top-left highlight
        (26, 18, orange[3]), (26, 19, orange[2]), (26, 20, orange[1]),
        (27, 18, orange[4]), (27, 19, orange[2]), (27, 20, orange[1]),
        (28, 16, orange[4]), (28, 17, orange[3]), (28, 18, orange[1]),
        (28, 14, orange[5]), (29, 15, orange[4]), (29, 16, orange[2]),
        # Dark spout mouth opening
        (29, 14, orange[0]),
    ]
    for sx, sy, sc in spout_pixels:
        put(img, sx, sy, sc)

    # 9. Round Copper Kettle Lid in 3/4 Top-Down View (x=16..25, y=11..16)
    lcx, lcy = 20.5, 14.0
    lrx, lry = 4.5, 2.2
    for y in range(12, 17):
        for x in range(16, 26):
            nx = (x - lcx) / lrx
            ny = (y - lcy) / lry
            d2 = nx * nx + ny * ny
            if d2 <= 1.05:
                is_rim = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    enx = (x + dx - lcx) / lrx
                    eny = (y + dy - lcy) / lry
                    if enx * enx + eny * eny > 1.05:
                        is_rim = True
                        break
                if is_rim:
                    # Top outer edge outlined in orange[0], inner seating seam in orange[0]/orange[1]
                    put(img, x, y, orange[0] if y <= 14 or x in (16, 25) else orange[1])
                else:
                    if x <= 19 and y <= 14:
                        c = orange[5]
                    elif x <= 21:
                        c = orange[4]
                    else:
                        c = orange[3] if y == 13 else orange[2]
                    put(img, x, y, c)

    # Brass/copper central lid knob (x=20..21, y=10..12)
    put(img, 20, 10, orange[0])
    put(img, 21, 10, orange[0])
    put(img, 19, 11, orange[0])
    put(img, 20, 11, yellow[5])
    put(img, 21, 11, yellow[3])
    put(img, 22, 11, orange[0])
    put(img, 20, 12, orange[1])
    put(img, 21, 12, orange[1])

    # 10. Tan Leather Mounting Strap clamping the Kettle Handle to the Pannier Outside
    # Anchored on upper-right pannier wall (13..15, 8..10) and looping tightly over handle (16..19, 6..8)
    strap_pixels = [
        (13, 8, cedar[0]), (13, 9, cedar[0]), (13, 10, cedar[0]),
        (14, 7, cedar[0]), (15, 6, cedar[0]), (16, 5, cedar[0]), (17, 5, cedar[0]), (18, 5, cedar[0]),
        (14, 8, cedar[5]), (15, 7, cedar[6]), (16, 6, cedar[6]), (17, 6, cedar[5]), (18, 6, cedar[4]),
        (15, 8, cedar[4]), (16, 7, cedar[5]), (17, 7, cedar[4]), (18, 7, cedar[3]), (19, 6, cedar[0]),
        (14, 9, yellow[5]),  # brass mounting rivet on pannier
        (15, 9, cedar[3]), (16, 8, cedar[3]), (17, 8, cedar[2]), (18, 8, cedar[0]), (19, 7, cedar[0]),
        (14, 10, cedar[0]), (15, 10, cedar[0]), (16, 9, cedar[0]), (17, 9, cedar[0]),
    ]
    for tx, ty, tc in strap_pixels:
        put(img, tx, ty, tc)

    draw.point([], fill=None)
    return img


def draw_barrel_lid_snowseat():
    """
    fa-camp-barrel-lid-snowseat (32x32)
    Low rustic camp stool in 3/4 top-down view:
    - Seat: round oak barrel lid (planked top + riveted steel barrel hoop rim)
    - Three short wooden legs clearly separated underneath
    - Triangular wooden backrest fixed at the back with steel brackets
    - A little snow resting on top of the backrest peak and back rim of the lid
    """
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cedar = PAL["cedar"]      # Golden oak barrel-lid planks
    wood = PAL["wood"]        # Darker walnut three short legs
    cha = PAL["cha"]          # Warm timber triangular backrest
    steel = PAL["steel"]      # Riveted iron barrel hoop & mounting brackets
    cwhite = PAL["coolwhite"] # Snow ramp + outline
    white = PAL["white"]      # Crisp sunlit snow highlight
    asphalt = PAL["asphalt"]  # Opaque contact shadows

    # 1. Separate grounded opaque contact shadow pads under each of the 3 legs
    # (Keeping space between legs transparent so all 3 legs read unmistakably)
    # Back-center foot shadow
    hline(img, 12, 17, 25, asphalt[1])
    hline(img, 11, 18, 26, asphalt[0])
    hline(img, 13, 16, 26, asphalt[1])
    # Front-left foot shadow
    hline(img, 4, 9, 28, asphalt[0])
    hline(img, 5, 8, 28, asphalt[1])
    hline(img, 4, 8, 29, asphalt[0])
    # Front-right foot shadow
    hline(img, 21, 26, 28, asphalt[0])
    hline(img, 22, 25, 28, asphalt[1])
    hline(img, 22, 26, 29, asphalt[0])

    # 2. Three Short Wooden Legs (drawn before seat so top tucks cleanly under rim)
    # Leg A: Back-center leg (x=13..16, y=21..25) - shaded darker for depth
    for y in range(21, 26):
        put(img, 13, y, wood[0])
        put(img, 14, y, wood[1] if y <= 22 else wood[2])
        put(img, 15, y, wood[1])
        put(img, 16, y, wood[0])
    hline(img, 14, 15, 25, wood[0])

    # Leg B: Front-left short sturdy splayed leg (y=20..28)
    for y in range(20, 28):
        x0 = 6 if y <= 22 else 5
        put(img, x0, y, wood[0])
        put(img, x0 + 1, y, wood[1] if y <= 21 else wood[5])
        put(img, x0 + 2, y, wood[1] if y <= 21 else wood[3])
        put(img, x0 + 3, y, wood[0])
    hline(img, 6, 7, 28, wood[0])

    # Leg C: Front-right short sturdy splayed leg (y=20..28)
    for y in range(20, 28):
        x0 = 21 if y <= 22 else 22
        put(img, x0, y, wood[0])
        put(img, x0 + 1, y, wood[1] if y <= 21 else wood[3])
        put(img, x0 + 2, y, wood[1] if y <= 21 else wood[2])
        put(img, x0 + 3, y, wood[0])
    hline(img, 23, 24, 28, wood[0])

    # 3. Round Wooden Barrel-Lid Seat (x=3..27, y=12..23)
    # Compute smooth elliptical top bounds + 2px front riveted iron barrel band
    cx, cy = 15.0, 16.5
    rx, ry = 12.0, 4.5
    plank_seams = {8, 12, 16, 20}

    top_y = {}
    bot_y = {}
    for x in range(3, 28):
        dx = (x - cx) / rx
        half_h = ry * math.sqrt(max(0.0, 1.0 - dx * dx))
        top_y[x] = int(round(cy - half_h))
        bot_y[x] = int(round(cy + half_h))

    for x in range(3, 28):
        yt = top_y[x]
        yb = bot_y[x]

        # Back iron hoop outline along top arc
        put(img, x, yt, steel[0])

        # Oak planked top surface of the barrel lid
        for y in range(yt + 1, yb):
            if x in (3, 27):
                put(img, x, y, steel[0])
                continue
            if x in (4, 26) and (y == yt + 1 or y == yb - 1):
                put(img, x, y, steel[2] if x == 4 else steel[1])
                continue

            # Oak plank grooves running front-to-back across the barrel head
            if x in plank_seams:
                # Slight break near center for organic stave joinery
                c = cedar[2] if (y == 16 and x in (12, 20)) else cedar[1]
            else:
                # Top-left to bottom-right oak illumination + subtle per-plank bevel
                plank_left_edge = (x - 1) in plank_seams
                score = (15 - x) * 0.45 + (17 - y) * 0.7 + (0.9 if plank_left_edge else 0.0)
                if y == yb - 1 and 7 <= x <= 14:
                    c = cedar[6]  # crisp chamfer highlight inside front-left hoop
                elif score > 4.2:
                    c = cedar[6]
                elif score > 1.8:
                    c = cedar[5]
                elif score > -1.2:
                    c = cedar[4]
                elif score > -4.0:
                    c = cedar[3]
                else:
                    c = cedar[2]
            put(img, x, y, c)

        # Front 3px riveted steel barrel hoop band (y = yb .. yb + 2)
        if x in (3, 27):
            vline(img, x, yt, yb + 1, steel[0])
        else:
            # Upper rim lip of iron band
            if x <= 11:
                upper_c = steel[4]
            elif x <= 18:
                upper_c = steel[3]
            else:
                upper_c = steel[2]
            put(img, x, yb, upper_c)

            # Mid barrel hoop body with steel rivets
            if x in (7, 12):
                mid_c = steel[6]  # bright sunlit rivet
            elif x in (18, 23):
                mid_c = steel[4]  # shaded side rivet
            elif x <= 10:
                mid_c = steel[4]
            elif x <= 16:
                mid_c = steel[3]
            elif x <= 22:
                mid_c = steel[2]
            else:
                mid_c = steel[1]
            put(img, x, yb + 1, mid_c)

            # Bottom outline of iron barrel hoop
            put(img, x, yb + 2, steel[0])

    # Subtle cast shadow on oak planks just in front of backrest base
    for x in range(10, 22):
        put(img, x, 14, cedar[1] if x in plank_seams else cedar[2])

    # 4. Triangular Wooden Backrest Fixed at the Back (x=9..22, y=3..14)
    # Tapers cleanly from 14px base (x=9..22 at y=13) to 4px peak (x=14..17 at y=3)
    tri_rows = {
        3: (14, 17),
        4: (14, 17),
        5: (13, 18),
        6: (13, 18),
        7: (12, 19),
        8: (12, 19),
        9: (11, 20),
        10: (11, 20),
        11: (10, 21),
        12: (10, 21),
        13: (9, 22),
    }
    for y, (x1, x2) in tri_rows.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 3:
                put(img, x, y, cha[0])
            elif x == x1 + 1:
                # 3D top-left lit wooden board thickness bevel
                put(img, x, y, cha[6] if y <= 9 else cha[5])
            elif y in (7, 10):
                # Horizontal timber joinery seams across triangular backrest
                put(img, x, y, cha[1] if x > x1 + 2 else cha[2])
            else:
                # Warm timber shading across triangular face
                if x <= 15 and y <= 9:
                    c = cha[5]
                elif x <= 17:
                    c = cha[4]
                elif x < x2 - 1:
                    c = cha[3]
                else:
                    c = cha[2]
                put(img, x, y, c)

    # Bottom contour of backrest seated snugly into barrel lid
    hline(img, 9, 10, 13, cha[0])
    hline(img, 21, 22, 13, cha[0])
    hline(img, 11, 20, 14, cha[1])

    # Two sturdy steel L-brackets fixing the backrest to the back of the barrel lid
    for bx in (11, 19):
        put(img, bx, 12, steel[5] if bx == 11 else steel[4])
        put(img, bx + 1, 12, steel[3] if bx == 11 else steel[2])
        put(img, bx, 13, steel[3] if bx == 11 else steel[2])
        put(img, bx + 1, 13, steel[0])
        put(img, bx, 14, steel[0])
        put(img, bx + 1, 14, steel[0])

    # 5. A Little Snow on Top (capped on backrest peak + small drift on back lid rim)
    # Snow cap on apex and upper-left slope of triangular backrest
    snow_backrest = [
        (14, 2, cwhite[0]), (15, 2, cwhite[0]), (16, 2, cwhite[0]), (17, 2, cwhite[0]),
        (13, 3, cwhite[0]), (14, 3, white[6]), (15, 3, white[6]), (16, 3, cwhite[5]),
        (17, 3, cwhite[4]), (18, 3, cwhite[0]),
        (12, 4, cwhite[0]), (13, 4, white[6]), (14, 4, white[6]), (15, 4, cwhite[5]),
        (16, 4, cwhite[4]), (17, 4, cwhite[3]), (18, 4, cwhite[2]), (19, 4, cwhite[0]),
        (11, 5, cwhite[0]), (12, 5, cwhite[5]), (13, 5, cwhite[4]), (14, 5, cwhite[3]),
        (15, 5, cwhite[2]), (17, 5, cwhite[2]), (18, 5, cwhite[1]),
        (11, 6, cwhite[0]), (12, 6, cwhite[3]), (13, 6, cwhite[2]),
    ]
    for sx, sy, sc in snow_backrest:
        put(img, sx, sy, sc)
    # Subtle contact shadow under snow cap on backrest wood
    put(img, 15, 6, cha[2])
    put(img, 16, 5, cha[2])

    # Small snow drift resting on back-right rim of the barrel-lid seat
    snow_seat_right = [
        (22, 12, cwhite[0]), (23, 12, cwhite[0]),
        (21, 13, cwhite[5]), (22, 13, white[6]), (23, 13, cwhite[5]), (24, 13, cwhite[0]),
        (20, 14, white[6]), (21, 14, cwhite[5]), (22, 14, cwhite[4]), (23, 14, cwhite[3]),
        (24, 14, cwhite[2]), (25, 14, cwhite[0]),
        (21, 15, cwhite[3]), (22, 15, cwhite[2]), (23, 15, cwhite[2]), (24, 15, cwhite[1]),
    ]
    for sx, sy, sc in snow_seat_right:
        put(img, sx, sy, sc)

    # Tiny snow fleck on back-left rim of the barrel lid
    snow_seat_left = [
        (7, 13, cwhite[0]), (8, 13, cwhite[0]),
        (6, 14, cwhite[4]), (7, 14, white[6]), (8, 14, cwhite[4]),
        (6, 15, cwhite[2]), (7, 15, cwhite[2]),
    ]
    for sx, sy, sc in snow_seat_left:
        put(img, sx, sy, sc)

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-camp-kettle-pannier": draw_kettle_pannier(),
        "fa-camp-barrel-lid-snowseat": draw_barrel_lid_snowseat(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()