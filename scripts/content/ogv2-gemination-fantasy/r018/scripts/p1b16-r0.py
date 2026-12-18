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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def validate_image(img, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: image mode must be RGBA, got {img.mode}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: pixel ({x},{y}) has non-binary alpha {a}")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: pixel ({x},{y}) RGB {(r, g, b)} not in palette")


def draw_hand_bilge_pump():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    blue = PAL["blue"]
    steel = PAL["steel"]
    brass = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under oak skid & front discharge spout
    draw.ellipse([4, 26, 28, 30], fill=ink[0])
    draw.rectangle([5, 29, 27, 30], fill=asphalt[0])
    draw.ellipse([12, 28, 21, 31], fill=ink[0])
    set_px(img, 4, 29, asphalt[0])
    set_px(img, 28, 29, asphalt[0])

    # 2. Oak Skid Base (3/4 top-down rectangular timber platform with side rails)
    # Outer dark wood outline
    draw.polygon([(5, 22), (26, 22), (28, 25), (28, 28), (4, 28), (4, 25)], fill=wood[0])

    # Top plane of oak skid (y=23..25)
    draw.polygon([(6, 23), (25, 23), (27, 25), (5, 25)], fill=wood[5])
    # Top-left bright bevel & wood grain planks
    draw.line([(6, 23), (24, 23)], fill=wood[6])
    draw.line([(5, 24), (14, 24)], fill=wood[6])
    draw.line([(5, 24), (26, 24)], fill=wood[5])
    # Plank seam across top plane
    draw.line([(6, 24), (25, 24)], fill=wood[3])
    set_px(img, 8, 23, wood[4])
    set_px(img, 20, 23, wood[4])
    set_px(img, 26, 25, wood[4])

    # Front face of oak skid (y=26..27) showing thickness, end-grain skids, and shadow
    draw.rectangle([5, 26, 27, 27], fill=wood[3])
    draw.line([(5, 26), (12, 26)], fill=wood[4])
    draw.line([(20, 26), (26, 26)], fill=wood[4])
    draw.line([(5, 27), (27, 27)], fill=wood[2])

    # Left & right timber runner ends protruding slightly at front
    draw.rectangle([5, 25, 8, 28], fill=wood[0])
    draw.rectangle([6, 25, 7, 26], fill=wood[5])
    draw.rectangle([6, 27, 7, 27], fill=wood[3])

    draw.rectangle([24, 25, 27, 28], fill=wood[0])
    draw.rectangle([25, 25, 26, 26], fill=wood[4])
    draw.rectangle([25, 27, 26, 27], fill=wood[2])

    # Shadow cast by pump barrel onto skid top plane
    draw.ellipse([10, 23, 22, 26], fill=wood[2])
    draw.ellipse([11, 24, 21, 25], fill=wood[1])

    # Iron corner bolts on oak skid
    set_px(img, 7, 23, steel[4])
    set_px(img, 24, 23, steel[3])

    # 3. Blue Cast-Iron Pump Base Flange (bolted to skid)
    draw.ellipse([9, 21, 22, 25], fill=blue[0])
    draw.ellipse([10, 21, 21, 24], fill=blue[2])
    draw.line([(11, 22), (15, 22)], fill=blue[4])
    # Mounting bolts on flange
    set_px(img, 10, 23, steel[5])
    set_px(img, 21, 23, steel[3])
    set_px(img, 13, 24, steel[4])
    set_px(img, 18, 24, steel[2])

    #Rear suction / intake lug hint on left-back for mechanical silhouette richness
    draw.rectangle([7, 17, 10, 21], fill=blue[0])
    draw.rectangle([8, 18, 9, 20], fill=blue[3])
    set_px(img, 8, 18, blue[4])

    # 4. Main Blue Iron Cylinder Barrel (x=10..21, y=9..23)
    # Outline
    draw.rectangle([10, 10, 21, 22], fill=blue[0])
    draw.ellipse([10, 8, 21, 13], fill=blue[0])
    draw.ellipse([10, 20, 21, 24], fill=blue[0])

    # Cylindrical shading across barrel body (top-left light -> right shadow)
    for y in range(11, 23):
        set_px(img, 11, y, blue[3])
        set_px(img, 12, y, blue[4])
        set_px(img, 13, y, blue[5])  # specular vertical highlight
        set_px(img, 14, y, blue[4])
        set_px(img, 15, y, blue[3])
        set_px(img, 16, y, blue[3])
        set_px(img, 17, y, blue[2])
        set_px(img, 18, y, blue[2])
        set_px(img, 19, y, blue[1])
        set_px(img, 20, y, blue[1])

    # Mid-barrel cast reinforcing rib / collar band (y=15..16)
    draw.rectangle([9, 15, 22, 16], fill=blue[0])
    set_px(img, 10, 15, blue[3])
    set_px(img, 11, 15, blue[4])
    set_px(img, 12, 15, blue[5])
    set_px(img, 13, 15, blue[5])
    set_px(img, 14, 15, blue[4])
    set_px(img, 15, 15, blue[3])
    set_px(img, 16, 15, blue[3])
    set_px(img, 17, 15, blue[2])
    set_px(img, 18, 15, blue[2])
    set_px(img, 19, 15, blue[1])
    set_px(img, 20, 15, blue[1])
    set_px(img, 21, 15, blue[1])

    # Upper flared lip / top cap of barrel (3/4 top ellipse clearly visible! y=8..13)
    draw.ellipse([9, 8, 22, 13], fill=blue[0])
    draw.ellipse([10, 9, 21, 12], fill=blue[3])
    # Highlight top-left arc of upper rim
    draw.line([(11, 9), (16, 9)], fill=blue[5])
    set_px(img, 10, 10, blue[5])
    set_px(img, 11, 10, blue[4])
    set_px(img, 17, 9, blue[4])
    # Lower front edge of top cap rim
    draw.line([(11, 12), (15, 12)], fill=blue[4])
    draw.line([(16, 12), (20, 12)], fill=blue[2])

    # Brass / steel packing gland nut in center of top cap (x=13..18, y=9..11)
    draw.ellipse([13, 8, 18, 11], fill=steel[0])
    draw.rectangle([14, 9, 17, 10], fill=steel[4])
    set_px(img, 14, 9, steel[6])
    set_px(img, 17, 10, steel[2])

    # 5. Vertical Steel Plunger Rod rising from packing gland (x=15..16, y=5..9)
    draw.rectangle([14, 5, 17, 9], fill=steel[0])
    for y in range(5, 9):
        set_px(img, 15, y, steel[6])
        set_px(img, 16, y, steel[3])

    # 6. Crosswise Plunger Grip (T-handle above barrel, x=7..24, y=2..6)
    # Iron central T-socket collar holding the wooden cross-handle
    # Left & right wooden cylindrical grip handles + center steel T-hub
    # Wooden grip bar outline
    draw.rectangle([8, 2, 23, 6], fill=wood[0])
    set_px(img, 7, 3, wood[0])
    set_px(img, 7, 4, wood[0])
    set_px(img, 7, 5, wood[0])
    set_px(img, 24, 3, wood[0])
    set_px(img, 24, 4, wood[0])
    set_px(img, 24, 5, wood[0])

    # Top plane of wooden crosswise grip (y=3)
    draw.line([(8, 3), (23, 3)], fill=wood[6])
    set_px(img, 22, 3, wood[5])
    set_px(img, 23, 3, wood[5])
    # Front face of wooden grip (y=4..5)
    draw.line([(8, 4), (23, 4)], fill=wood[5])
    draw.line([(8, 5), (23, 5)], fill=wood[3])
    set_px(img, 8, 4, wood[6])
    set_px(img, 23, 5, wood[2])

    # Brass ferrules / end-caps on grip ends
    for gx in (8, 23):
        set_px(img, gx, 3, brass[4])
        set_px(img, gx, 4, brass[3])
        set_px(img, gx, 5, brass[1])

    # Central steel T-socket clamping the crosswise grip (x=13..18, y=2..6)
    draw.rectangle([13, 2, 18, 6], fill=steel[0])
    draw.rectangle([14, 3, 17, 3], fill=steel[5])
    set_px(img, 14, 3, steel[6])
    draw.rectangle([14, 4, 17, 5], fill=steel[3])
    set_px(img, 14, 4, steel[5])
    set_px(img, 17, 5, steel[2])

    # 7. Thick Brass Discharge Elbow Jutting Out at the Front (center-front x=12..20, y=16..28)
    # Shadow on blue barrel right behind/around elbow flange
    draw.ellipse([11, 16, 20, 23], fill=blue[0])

    # Brass mounting flange bolted to front of barrel (x=12..19, y=16..21)
    draw.ellipse([12, 16, 19, 21], fill=brass[0])
    draw.ellipse([13, 17, 18, 20], fill=brass[2])
    set_px(img, 13, 17, brass[4])
    set_px(img, 14, 17, brass[4])

    # Thick brass elbow body jutting forward & curving downward (3/4 foreshortened bend)
    # Top plane of horizontal neck coming forward (y=17..20, x=12..19)
    draw.polygon([
        (12, 18), (19, 18),
        (20, 20), (20, 26),
        (19, 27), (13, 27),
        (12, 26), (12, 20)
    ], fill=brass[0])

    # Top curved plane of brass elbow (y=18..21, clearly lit from top-left)
    draw.rectangle([13, 18, 18, 20], fill=brass[4])
    draw.line([(13, 18), (16, 18)], fill=brass[5])
    set_px(img, 14, 19, brass[5])
    set_px(img, 15, 19, brass[5])
    set_px(img, 18, 19, brass[3])
    set_px(img, 18, 20, brass[3])

    # Knuckle bend & downward thick spout barrel (y=21..25)
    for y in range(21, 26):
        set_px(img, 13, y, brass[4])
        set_px(img, 14, y, brass[5])  # bright brass specular highlight
        set_px(img, 15, y, brass[4])
        set_px(img, 16, y, brass[3])
        set_px(img, 17, y, brass[2])
        set_px(img, 18, y, brass[1])
        if y <= 24:
            set_px(img, 19, y, brass[1])

    # Thick rolled brass nozzle collar / rim at bottom of elbow (y=24..27)
    draw.rectangle([12, 24, 19, 27], fill=brass[0])
    # Lit collar ring
    set_px(img, 13, 24, brass[4])
    set_px(img, 14, 24, brass[5])
    set_px(img, 15, 24, brass[5])
    set_px(img, 16, 24, brass[3])
    set_px(img, 17, 24, brass[2])
    set_px(img, 18, 24, brass[1])

    set_px(img, 13, 25, brass[3])
    set_px(img, 14, 25, brass[4])
    set_px(img, 15, 25, brass[3])
    set_px(img, 16, 25, brass[2])
    set_px(img, 17, 25, brass[1])
    set_px(img, 18, 25, brass[1])

    # Dark bore opening visible slightly angled down-front + drip highlight
    draw.rectangle([14, 26, 17, 26], fill=ink[0])
    set_px(img, 13, 26, brass[2])
    set_px(img, 18, 26, brass[1])
    # Tiny turquoise/glass water glint at spout lip
    set_px(img, 15, 27, PAL["teal"][4])

    return img


def inside_kidney(x, y, cx=24.0, cy=14.0, rx=18.5, ry=9.8):
    # Kidney shape indented gently at front-center (south side) and slightly asymmetric
    nx = (x - cx) / rx
    ny = (y - cy) / ry
    # Bend y upward near x == cx on the front (bottom) and bulge slightly on left/right lobes
    indent = 0.28 * math.exp(-((nx * 1.9) ** 2))
    # Slight organic skew
    skew = 0.06 * math.sin(nx * 2.5)
    ny_adj = ny + (indent if ny > -0.1 else -0.08 * math.exp(-((nx * 1.5) ** 2))) + skew
    dist = nx * nx + ny_adj * ny_adj
    return dist


def draw_tidal_rock_pool():
    rng = random.Random(4207)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    kuro = PAL["kuro"]       # charcoal rock ramp (8 shades: #14121f -> #b9bdbc)
    asphalt = PAL["asphalt"] # secondary dark charcoal accents
    teal = PAL["teal"]       # turquoise water ramp (#0c2a34 -> #a4dcc0)
    glass = PAL["glass"]     # deep water/highlight accents
    ochre = PAL["yellow"]    # ochre bladderwrack ramp (#4a3020 -> #f8eca0)
    straw = PAL["straw"]     # olive-ochre seaweed undertone
    orange = PAL["orange"]   # rich warm ochre-amber seaweed shade
    ink = PAL["ink"]

    w, h = 48, 32

    # Precompute organic outer rock shelf footprint (3/4 top-down low shelf)
    # Top plane occupies roughly y=3..22, front cliff/shelf face occupies y=21..29
    def rock_top_dist(x, y):
        # Outer silhouette of the rock shelf top plane
        nx = (x - 23.5) / 21.5
        ny = (y - 13.8) / 10.6
        # Kidney-like rocky contour with craggy lobes
        angle = math.atan2(ny, nx)
        lobe = (
            0.06 * math.cos(3 * angle + 0.4)
            + 0.04 * math.sin(5 * angle - 0.8)
            + 0.03 * math.cos(7 * angle)
        )
        # Slight front-center indentation for the spillover notch around x=23..28
        notch_indent = 0.10 * math.exp(-(((x - 25.0) / 4.5) ** 2)) if y > 15 else 0.0
        return math.sqrt(nx * nx + (ny + notch_indent) ** 2) - lobe

    # Build top-plane height/mask and front face depth
    top_mask = [[False] * w for _ in range(h)]
    pool_mask = [[False] * w for _ in range(h)]
    pool_dist_map = [[9.9] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            d_rock = rock_top_dist(x, y)
            if d_rock <= 1.0:
                top_mask[y][x] = True

            # Inner kidney-shaped turquoise water basin (shifted slightly up so front rim + front face show 3/4 depth)
            d_pool = inside_kidney(x, y, cx=23.5, cy=13.0, rx=15.2, ry=6.8)
            pool_dist_map[y][x] = d_pool
            if d_pool <= 1.0:
                pool_mask[y][x] = True

    # Carve a drainage notch through the front rock rim at x=22..28, y=17..24
    notch_mask = [[False] * w for _ in range(h)]
    for y in range(16, 26):
        for x in range(21, 29):
            half_w = 3.2 - 0.18 * abs(y - 20)
            if abs(x - 24.8) <= half_w:
                notch_mask[y][x] = True

    # Determine lowest top_mask y for each column to extrude the 3/4 front rock shelf face (depth 5..7 px)
    front_bottom = [-1] * w
    front_top = [-1] * w
    for x in range(w):
        ys = [y for y in range(h) if top_mask[y][x]]
        if ys:
            max_y = max(ys)
            front_top[x] = max_y
            # Craggy stepped shelf height (thicker in front-center/sides, tapering at left/right edges)
            edge_taper = max(0.0, 1.0 - ((x - 23.5) / 22.0) ** 2)
            depth = int(round(3.2 + 3.6 * (edge_taper ** 0.65) + 0.7 * math.sin(x * 0.8)))
            front_bottom[x] = min(29, max_y + depth)

    # 1. Contact shadow beneath front & right rock base
    for x in range(2, 46):
        fb = front_bottom[x]
        if fb > 0:
            for sy in range(fb, min(31, fb + 2)):
                set_px(img, x, sy, ink[0])
            if x > 10 and fb + 1 < 31:
                set_px(img, x + 1, min(30, fb + 1), asphalt[0])

    # 2. Draw Charcoal Rock Shelf Front Face (vertical striated rock strata & ledges)
    for x in range(w):
        if front_top[x] < 0:
            continue
        y0 = front_top[x]
        y1 = front_bottom[x]
        for y in range(y0, y1 + 1):
            # Outline at very bottom and outer vertical boundaries
            is_left_outline = (x == 0 or front_top[x - 1] < 0 or y > front_bottom[x - 1])
            is_right_outline = (x == w - 1 or front_top[x + 1] < 0 or y > front_bottom[x + 1])
            is_bottom_outline = (y == y1)

            if is_bottom_outline or is_left_outline or is_right_outline:
                col = kuro[0]
            else:
                # Top-left directional lighting across curved front face
                rel_y = (y - y0) / max(1, (y1 - y0))
                if x < 15:
                    base_idx = 3 if rel_y < 0.5 else 2
                elif x < 31:
                    base_idx = 2 if rel_y < 0.45 else 1
                else:
                    base_idx = 1 if rel_y < 0.4 else 0

                # Vertical rock fissure lines & horizontal shelf step
                if x in (11, 18, 32, 38) and rel_y > 0.2:
                    base_idx = max(0, base_idx - 1)
                elif rel_y < 0.25 and x < 22 and (x % 3 != 0):
                    base_idx = min(4, base_idx + 1)

                col = kuro[base_idx]
            set_px(img, x, y, col)

    # 3. Draw Charcoal Rock Shelf Top Plane (surrounding the kidney pool)
    for y in range(h):
        for x in range(w):
            if not top_mask[y][x] or pool_mask[y][x]:
                continue

            # Check outer rock boundary for kuro[0] outline
            is_outer = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_p, ny_p = x + dx, y + dy
                if nx_p < 0 or nx_p >= w or ny_p < 0 or ny_p >= h:
                    is_outer = True
                    break
                if not top_mask[ny_p][nx_p] and (front_top[nx_p] < 0 or ny_p > front_bottom[nx_p] or ny_p < front_top[nx_p]):
                    is_outer = True
                    break

            if is_outer:
                set_px(img, x, y, kuro[0])
                continue

            # Shade top rock plane: top-left lit (kuro[4..6]), bottom-right slightly darker (kuro[3..4])
            light_bias = (24 - x) * 0.035 + (14 - y) * 0.06
            d_pool = pool_dist_map[y][x]

            # Inner bevel dropping into the pool:
            # North/west inner rim faces bottom-right (in shadow/wet dark charcoal),
            # South/east inner rim top lip catches top-left light!
            if d_pool < 1.22:
                if y < 13:
                    col = kuro[1]  # inner north rock wall descending into water
                else:
                    col = kuro[5] if x < 30 else kuro[4]  # sunlit top lip of front rim
            else:
                idx = 4
                if light_bias > 0.55:
                    idx = 5
                elif light_bias < -0.45:
                    idx = 3

                # Add natural flat rock slab plates and small fractures
                slab_val = math.sin(x * 0.55 + y * 0.35) + 0.5 * math.cos(x * 0.25 - y * 0.8)
                if slab_val > 1.05 and x < 34 and y < 18:
                    idx = min(6, idx + 1)
                elif slab_val < -1.05:
                    idx = max(2, idx - 1)

                col = kuro[idx]

            # Front cliff ridge highlight along front_top[x]
            if y == front_top[x] and not notch_mask[y][x]:
                col = kuro[5] if x < 24 else kuro[3]
            elif y == front_top[x] - 1 and x < 20 and not pool_mask[y][x]:
                col = kuro[5]

            set_px(img, x, y, col)

    # Add crisp dark fissures/cracks on top rock shelf for unmistakable rock texture
    cracks = [
        [(6, 11), (8, 12), (9, 13)],
        [(13, 5), (14, 6), (15, 6)],
        [(34, 6), (35, 7), (37, 7)],
        [(39, 13), (41, 14), (42, 14)],
        [(10, 19), (12, 20), (13, 21)],
        [(34, 19), (36, 20), (37, 21)],
    ]
    for crack in cracks:
        for cx_p, cy_p in crack:
            if top_mask[cy_p][cx_p] and not pool_mask[cy_p][cx_p]:
                set_px(img, cx_p, cy_p, kuro[1])
                if cy_p + 1 < h and top_mask[cy_p + 1][cx_p] and not pool_mask[cy_p + 1][cx_p]:
                    set_px(img, cx_p, cy_p + 1, kuro[5] if cx_p < 28 else kuro[4])

    # 4. Draw Submerged North Rock Wall & Turquoise Kidney-Shaped Pool
    for y in range(h):
        for x in range(w):
            if not pool_mask[y][x]:
                continue

            d = pool_dist_map[y][x]
            # 3/4 perspective: along the north/top-left rim of the basin, we see 1-2px of steep wet rock wall above water surface
            north_wall_Check = (y <= 9 and inside_kidney(x, y - 1.6, cx=23.5, cy=13.0, rx=15.2, ry=6.8) > 0.96)
            west_wall_check = (x <= 11 and y <= 13 and inside_kidney(x - 1.5, y - 0.8, cx=23.5, cy=13.0, rx=15.2, ry=6.8) > 0.98)

            if d > 0.90 and y < 14:
                # Dark wet charcoal rim outline around inner edge of pool
                set_px(img, x, y, kuro[0] if y < 11 else teal[0])
            elif north_wall_Check or west_wall_check:
                # Steep dark wet charcoal shelf wall visible before water level
                set_px(img, x, y, kuro[1] if (x + y) % 2 == 0 else kuro[2])
            else:
                # Turquoise water depth gradient:
                # Shallow bright turquoise shelf near edges (especially lit bottom-right/front & shallow ledges),
                # rich mid-turquoise across basin, deeper dark teal in center-top trough
                # Shift deep center slightly toward top-left (under overhanging north rock wall shadow)
                deep_d = inside_kidney(x, y, cx=22.5, cy=12.2, rx=11.5, ry=4.6)

                if d > 0.84:
                    col = teal[4]  # shallow turquoise water lapping rock shelf
                elif deep_d < 0.36:
                    col = teal[1]  # deep sheltered tidal pocket
                elif deep_d < 0.68:
                    col = teal[2]  # mid-deep turquoise
                elif deep_d < 1.02:
                    col = teal[3]  # vibrant turquoise
                else:
                    col = teal[4]  # shallow sunlit turquoise

                set_px(img, x, y, col)

    # Water surface caustics, foam rim & specular highlights
    # Bright turquoise/foam shoreline touches & shimmering ripples
    ripples = [
        # Specular light streaks (top-left light reflecting on flat water plane)
        (15, 11, teal[5]), (16, 11, teal[5]), (17, 11, glass[6]), (18, 11, teal[5]),
        (13, 13, teal[4]), (14, 13, teal[5]), (15, 13, teal[4]),
        (27, 10, teal[4]), (28, 10, teal[5]), (29, 10, teal[5]), (30, 10, teal[4]),
        (31, 13, teal[4]), (32, 13, teal[5]), (33, 13, glass[6]), (34, 13, teal[4]),
        (19, 15, teal[4]), (20, 15, teal[5]), (21, 15, teal[4]),
        (28, 15, teal[4]), (29, 15, teal[5]),
    ]
    for rx_p, ry_p, rcol in ripples:
        if pool_mask[ry_p][rx_p]:
            set_px(img, rx_p, ry_p, rcol)

    # Subtle submerged pebble shapes in deep water for crystal-clear tidal look
    for px_p, py_p, pcol in [(20, 12, teal[0]), (24, 13, teal[1]), (26, 12, teal[1]), (17, 14, teal[2])]:
        if pool_mask[py_p][px_p]:
            set_px(img, px_p, py_p, pcol)

    # 5. Carve the Front Spillover Notch in the Charcoal Shelf (x=21..28, y=17..26)
    # Recessed wet channel cutting down through the front rock rim with trickle of turquoise water
    for y in range(17, 27):
        for x in range(21, 29):
            if not notch_mask[y][x]:
                continue
            # Left & right rock walls of the notch
            if abs(x - 24.8) > 2.1:
                set_px(img, x, y, kuro[0] if x < 25 else kuro[2])
            else:
                # Wet rock channel & turquoise trickle feeding the bladderwrack
                if y <= 20:
                    set_px(img, x, y, teal[3] if x == 25 else teal[2])
                else:
                    set_px(img, x, y, teal[1] if (x + y) % 2 == 0 else kuro[1])

    # Highlight right-facing inner notch cheek catching top-left light
    for y in range(18, 24):
        set_px(img, 28, y, kuro[4])
        set_px(img, 21, y, kuro[0])

    # 6. Ochre Fringe of Bladderwrack (Fucus vesiculosus)
    # Grows as a lush clumped fringe along the front-inner pool margin and spills out through the front notch down onto the front rock face (y=15..29)
    # Define bladderwrack frond clusters (x, y, radius/type)
    frond_blobs = [
        # Inner rim fringe flanking the notch (left & right along front pool edge)
        (16, 17), (17, 17), (18, 17), (19, 17), (20, 17),
        (18, 18), (19, 18), (20, 18), (21, 18),
        (28, 17), (29, 17), (30, 17), (31, 17),
        (28, 18), (29, 18), (30, 18),
        # Small ochre tuft on far-left shallow ledge for natural balance
        (11, 15), (12, 15), (11, 16),
        # Dense spillover mass pouring through the front notch (x=21..28, y=17..28)
        (22, 17), (23, 17), (24, 17), (25, 17), (26, 17), (27, 17),
        (21, 18), (22, 18), (23, 18), (24, 18), (25, 18), (26, 18), (27, 18),
        (21, 19), (22, 19), (23, 19), (24, 19), (25, 19), (26, 19), (27, 19), (28, 19),
        (20, 20), (21, 20), (22, 20), (23, 20), (24, 20), (25, 20), (26, 20), (27, 20), (28, 20),
        (20, 21), (21, 21), (22, 21), (23, 21), (24, 21), (25, 21), (26, 21), (27, 21), (28, 21), (29, 21),
        (21, 22), (22, 22), (23, 22), (24, 22), (25, 22), (26, 22), (27, 22), (28, 22), (29, 22),
        (20, 23), (21, 23), (22, 23), (23, 23), (24, 23), (25, 23), (26, 23), (27, 23), (28, 23),
        (20, 24), (21, 24), (22, 24), (23, 24), (24, 24), (25, 24), (26, 24), (27, 24), (28, 24),
        # Forked dangling dichotomous frond tips draping down front rock face & onto base
        (20, 25), (21, 25), (23, 25), (24, 25), (25, 25), (27, 25), (28, 25),
        (19, 26), (20, 26), (23, 26), (24, 26), (26, 26), (27, 26), (28, 26),
        (20, 27), (23, 27), (24, 27), (27, 27),
        (23, 28), (27, 28),
    ]

    seaweed_set = set(frond_blobs)

    # Soft dark contact shadow on rock directly right/below draping seaweed fronds
    for sx, sy in seaweed_set:
        for dx, dy in ((1, 1), (0, 1)):
            nx_p, ny_p = sx + dx, sy + dy
            if (nx_p, ny_p) not in seaweed_set and 0 <= nx_p < w and 0 <= ny_p < h:
                cur = img.getpixel((nx_p, ny_p))
                if cur[3] == 255 and not pool_mask[ny_p][nx_p]:
                    set_px(img, nx_p, ny_p, kuro[0])

    # Outline & shade the bladderwrack using ochre (yellow ramp) + warm orange-ochre undertones
    for sx, sy in sorted(seaweed_set, key=lambda p: (p[1], p[0])):
        # Check if perimeter pixel of seaweed cluster
        empty_neighbors = 0
        is_bottom_or_right_edge = False
        is_top_left_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (sx + dx, sy + dy) not in seaweed_set:
                empty_neighbors += 1
                if dx == 1 or dy == 1:
                    is_bottom_or_right_edge = True
                if dx == -1 or dy == -1:
                    is_top_left_edge = True

        # Outline with darkest ochre shade (yellow[0] = #4a3020)
        if is_bottom_or_right_edge and (sy >= 24 or sx >= 28 or sx <= 12 or empty_neighbors >= 2):
            col = ochre[0]
        elif empty_neighbors >= 3:
            col = ochre[0]
        else:
            # 3D volume shading on seaweed fronds: top-left bright ochre, lower/crevice rich golden-brown
            if sy <= 19 and is_top_left_edge:
                col = ochre[3]
            elif (sx + sy * 2) % 5 == 0:
                col = orange[2]  # warm brownish-ochre frond shadow
            elif sy <= 21:
                col = ochre[3] if sx < 26 else ochre[2]
            elif sy <= 24:
                col = ochre[2] if sx < 26 else ochre[1]
            else:
                col = ochre[1]

            # Dark outline along extreme left/top edge against rock so material separates cleanly
            if is_top_left_edge and sy >= 20 and sx <= 20:
                col = ochre[0]

        set_px(img, sx, sy, col)

    # Distinct round air-bladders (vesicles) & glossy wet highlights characteristic of bladderwrack!
    vesicles = [
        (17, 17, ochre[4]), (19, 18, ochre[4]),
        (22, 18, ochre[4]), (23, 18, ochre[5]),  # bright wet bladder highlight
        (25, 19, ochre[4]), (22, 20, ochre[4]), (21, 20, ochre[5]),
        (24, 21, ochre[4]), (26, 20, ochre[3]),
        (22, 22, ochre[4]), (23, 22, ochre[4]),
        (25, 23, ochre[3]), (21, 24, ochre[3]),
        (24, 25, ochre[3]), (27, 25, ochre[3]),
        (29, 17, ochre[4]), (30, 18, ochre[3]),
        (11, 15, ochre[3]),
    ]
    for vx, vy, vcol in vesicles:
        if (vx, vy) in seaweed_set:
            set_px(img, vx, vy, vcol)

    # A couple of turquoise water droplets / trickle glints threading through the notch seaweed
    set_px(img, 24, 19, teal[4])
    set_px(img, 25, 22, teal[4])
    set_px(img, 24, 28, teal[3])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-hand-bilge-pump": (draw_hand_bilge_pump(), (32, 32)),
        "fa-tidal-rock-pool": (draw_tidal_rock_pool(), (48, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()