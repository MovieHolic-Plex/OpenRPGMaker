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


def hex_to_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if 0 <= y < img.height:
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), col)


def vline(img, x, y0, y1, col):
    if 0 <= x < img.width:
        for y in range(max(0, y0), min(img.height, y1 + 1)):
            img.putpixel((x, y), col)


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
                raise ValueError(f"{name}: pixel ({r},{g},{b}) at ({x},{y}) not in palette")


def draw_paddle_blade_upright(img, cx, top_y, cedar, red_band):
    """
    Draws an unmistakable upright wooden canoe paddle with blade at top and shaft below.
    Long rectangular-oval beavertail blade (not triangular/cone-shaped!), painted red heritage stripe,
    distinct throat taper, and narrow cylindrical shaft entering the bench rail.
    Width ~8px (cx-3 .. cx+4), height ~16px (top_y .. top_y+15).
    """
    # Blade row widths (half-offsets from cx: left_off, right_off)
    # Long flat-sided canoe paddle blade: rounded tip, parallel broad sides, curved shoulders, narrow shaft
    profile = [
        (-1, 2),   # y+0: rounded tip top outline
        (-2, 3),   # y+1: tip curve
        (-3, 4),   # y+2: upper blade
        (-3, 4),   # y+3: decorative stripe row 1
        (-3, 4),   # y+4: decorative stripe row 2
        (-3, 4),   # y+5: mid blade
        (-3, 4),   # y+6: mid blade
        (-3, 4),   # y+7: mid blade
        (-3, 4),   # y+8: lower blade
        (-3, 4),   # y+9: lower blade shoulder start
        (-2, 3),   # y+10: throat taper
        (-1, 2),   # y+11: narrow neck
        (-1, 2),   # y+12: shaft
        (-1, 2),   # y+13: shaft
        (-1, 2),   # y+14: shaft into rail
    ]

    for dy, (lo, ro) in enumerate(profile):
        y = top_y + dy
        x0 = cx + lo
        x1 = cx + ro
        if dy == 0:
            for x in range(x0, x1 + 1):
                put_px(img, x, y, cedar[0])
            continue

        for x in range(x0, x1 + 1):
            is_left_edge = (x == x0)
            is_right_edge = (x == x1)
            if is_left_edge or is_right_edge:
                put_px(img, x, y, cedar[0])
            else:
                # Interior shading: center spine ridge + top-left light
                rel = x - cx
                if dy in (3, 4):
                    # Classic painted red/maple canoe-paddle band across blade
                    if rel <= -1:
                        col = red_band[4]
                    elif rel in (0, 1):
                        col = red_band[3]
                    else:
                        col = red_band[2]
                elif dy == 1:
                    col = cedar[6] if rel <= 1 else cedar[5]
                elif dy <= 9:
                    # Central spine on canoe blade (x == cx or cx+1)
                    if rel == -2:
                        col = cedar[6]
                    elif rel == -1:
                        col = cedar[5]
                    elif rel == 0:
                        col = cedar[6]  # raised center rib light side
                    elif rel == 1:
                        col = cedar[3]  # raised center rib shadow side
                    else:
                        col = cedar[4] if dy < 7 else cedar[3]
                elif dy == 10:
                    col = cedar[5] if rel <= 0 else cedar[3]
                else:
                    # Cylindrical shaft (rel in 0, 1)
                    col = cedar[5] if rel <= 0 else cedar[3]
                put_px(img, x, y, col)

    # Top inner highlight just below top outline
    put_px(img, cx - 1, top_y + 1, cedar[6])
    put_px(img, cx, top_y + 1, cedar[6])


def build_canoe_paddle_settee():
    """
    fa-canoe-paddle-settee: 48x32 px.
    Wooden birch/cedar settee bench in strict 3/4 top-down view:
    - Backrest made of FOUR upright wooden canoe paddles side by side, blades at top, shafts mortised into backrest rail
    - Horizontal wooden back rail tying the 4 shafts together
    - Sculpted wooden armrests on left and right showing top plane + front/side depth
    - Broad top plane of seat (y=15..22) with a green wool cushion/pad stretched across the birch plank seat
    - Visible birch plank seat border around/under the cushion + front apron & sturdy legs + contact shadow
    """
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    birch = PAL["cream"]     # light birch planks / frame highlights
    cedar = PAL["cedar"]     # warm birch/cedar paddles & frame structure
    wood = PAL["wood"]       # dark structural shadow / under-seat / legs
    wool = PAL["foliage"]    # rich forest/meadow green wool cushion
    midori = PAL["midori"]   # muted wool weave accents
    red_band = PAL["maple"]  # classic heritage painted stripe on paddle blades
    shadow = PAL["ink"]      # opaque contact shadow

    # 1. Soft opaque contact shadow on ground plane (y=28..30)
    hline(img, 5, 42, 30, shadow[1])
    hline(img, 3, 44, 29, shadow[0])
    hline(img, 4, 43, 28, shadow[1])
    # Extra shadow pockets around the 4 legs
    rect(img, 3, 29, 8, 30, shadow[0])
    rect(img, 39, 29, 44, 30, shadow[0])

    # 2. Back legs (slightly recessed, visible behind side stretchers)
    rect(img, 6, 23, 8, 28, wood[0])
    vline(img, 7, 23, 27, wood[2])
    rect(img, 39, 23, 41, 28, wood[0])
    vline(img, 40, 23, 27, wood[1])

    # 3. Horizontal backrest cross-rail behind paddle shafts (y=11..14, x=6..41)
    # Top face of back rail (y=11) + front face (y=12..13) + bottom shadow (y=14)
    hline(img, 6, 41, 10, cedar[0])
    hline(img, 6, 41, 11, birch[5])   # top plane of rail catching top-left light
    hline(img, 6, 41, 12, cedar[4])   # front face upper
    hline(img, 6, 41, 13, cedar[3])   # front face lower
    hline(img, 6, 41, 14, cedar[0])   # bottom outline
    vline(img, 6, 10, 14, cedar[0])
    vline(img, 41, 10, 14, cedar[0])

    # Lower backrest rail right above seat (y=15..16)
    hline(img, 6, 41, 15, cedar[2])
    hline(img, 6, 41, 16, cedar[0])

    # 4. Four upright wooden canoe paddles side by side (centers across backrest: 10, 19, 28, 37)
    # Blades at top (y=1..11), throats tapering at y=11..12, shafts descending through rail to seat at y=16
    paddle_centers = [10, 19, 28, 37]
    for idx, cx in enumerate(paddle_centers):
        # Slight natural height cadence (outer pair 1px lower or uniform crisp bench craft - keep uniform/subtle 1px arch)
        top_y = 2 if idx in (0, 3) else 1
        draw_paddle_blade_upright(img, cx, top_y, cedar, red_band)
        # Continue shaft cleanly down into the lower rail with wood joinery pin
        for sy in range(top_y + 12, 16):
            put_px(img, cx - 1, sy, cedar[0])
            put_px(img, cx, sy, cedar[5])
            put_px(img, cx + 1, sy, cedar[3])
            put_px(img, cx + 2, sy, cedar[0])
        # Tiny brass/darkwood dowel peg where shaft crosses upper cross-rail
        put_px(img, cx + 1, 12, wood[1])

    # 5. Seat wooden plank frame (3/4 top-down plane: y=15..23, x=4..43)
    # Birch plank border visible at left, right, back, and front edge under the green wool pad
    rect(img, 4, 15, 43, 23, cedar[0])
    # Top plane of birch seat deck (y=16..22)
    rect(img, 5, 16, 42, 22, birch[4])
    hline(img, 5, 42, 16, birch[3])  # shadow cast by backrest onto back of seat
    hline(img, 5, 42, 22, birch[5])  # sunlit front birch lip of plank seat
    # Plank join lines on exposed birch strips (left x=5..7, right x=40..42)
    for py in (18, 20):
        hline(img, 5, 8, py, cedar[4])
        hline(img, 39, 42, py, cedar[4])

    # 6. Green wool cushion / pad stretched across the low plank seat (x=8..39, y=16..22)
    # Clear 3/4 top plane (y=16..20, 5px tall) + plush front edge thickness (y=21..22)
    rect(img, 8, 16, 39, 22, wool[0])  # dark green wool outline
    # Top surface of green wool pad (y=17..20)
    rect(img, 9, 17, 38, 20, wool[4])
    # Top-left light gradient across wool pad
    hline(img, 9, 36, 17, wool[5])
    hline(img, 9, 24, 18, wool[5])
    vline(img, 9, 17, 20, wool[5])
    # Subtle right-side shading on top plane
    rect(img, 33, 18, 38, 20, wool[3])
    # Tufted button dimples & subtle wool weave texture across the two-seat pad (4 tufts)
    for tx in (13, 20, 27, 34):
        put_px(img, tx, 18, wool[1])
        put_px(img, tx + 1, 18, wool[2])
        put_px(img, tx, 19, wool[5])
        # Subtle crease lines radiating 1px
        put_px(img, tx - 1, 18, midori[4])
    # Wool herringbone/fleck texture pixels
    for wx in range(11, 37, 4):
        put_px(img, wx, 20, midori[5])
    # Plush rolled front edge of cushion (y=21) + bottom seam shadow (y=22)
    hline(img, 9, 38, 21, wool[2])
    hline(img, 10, 22, 21, wool[3])  # light hitting left-front roll
    hline(img, 9, 38, 22, wool[0])

    # Tie straps securing wool pad at left and right ends onto birch seat
    vline(img, 8, 18, 21, wool[1])
    vline(img, 39, 18, 21, wool[1])

    # 7. Front birch plank apron & bench front face (y=23..25, x=4..43)
    hline(img, 4, 43, 23, cedar[0])   # crisp division under cushion/seat lip
    hline(img, 5, 42, 23, birch[5])   # bright birch plank top edge
    hline(img, 5, 42, 24, cedar[5])   # front plank face mid
    hline(img, 5, 42, 25, cedar[3])   # front plank face lower shade
    hline(img, 4, 43, 26, cedar[0])   # apron bottom outline
    # Vertical plank joints & dowel pins on front apron
    for jx in (16, 24, 32):
        put_px(img, jx, 24, cedar[3])
        put_px(img, jx, 25, cedar[2])
    vline(img, 4, 23, 26, cedar[0])
    vline(img, 43, 23, 26, cedar[0])

    # 8. Sculpted wooden armrests in 3/4 view (left x=3..7, right x=40..44)
    # Left armrest: connected to back post at y=13, sloping/projecting forward to y=20, supported by front post
    rect(img, 3, 13, 7, 19, cedar[0])
    # Top plane of left armrest (x=4..6, y=14..18) - broad, bright birch/cedar
    rect(img, 4, 14, 6, 18, birch[5])
    vline(img, 4, 14, 18, birch[6])   # top-left specular edge
    vline(img, 6, 15, 18, cedar[5])   # inner side slope
    # Front end-grain face of left armrest (y=19..20)
    rect(img, 3, 19, 7, 20, cedar[0])
    hline(img, 4, 6, 19, cedar[4])
    # Left armrest front support spindle down to seat (x=4..6, y=21..23)
    vline(img, 4, 21, 22, cedar[0])
    vline(img, 5, 21, 22, cedar[5])
    vline(img, 6, 21, 22, cedar[3])
    vline(img, 7, 21, 22, cedar[0])

    # Right armrest: x=40..44, y=13..20 (shaded slightly darker on right side)
    rect(img, 40, 13, 44, 19, cedar[0])
    rect(img, 41, 14, 43, 18, birch[4])
    vline(img, 41, 14, 18, birch[5])
    vline(img, 43, 14, 18, cedar[4])
    rect(img, 40, 19, 44, 20, cedar[0])
    hline(img, 41, 43, 19, cedar[3])
    # Right armrest front support spindle (x=40..43, y=21..22)
    vline(img, 40, 21, 22, cedar[0])
    vline(img, 41, 21, 22, cedar[4])
    vline(img, 42, 21, 22, cedar[2])
    vline(img, 43, 21, 22, cedar[0])

    # 9. Sturdy front birch legs + low stretcher bar (y=26..29)
    # Left front leg (x=4..7, y=25..29)
    rect(img, 4, 25, 7, 29, cedar[0])
    vline(img, 5, 25, 28, birch[4])
    vline(img, 6, 25, 28, cedar[3])

    # Right front leg (x=40..43, y=25..29)
    rect(img, 40, 25, 43, 29, cedar[0])
    vline(img, 41, 25, 28, cedar[4])
    vline(img, 42, 25, 28, cedar[2])

    # Low wooden stretcher rail between legs for structural craft look (y=27, x=8..39)
    hline(img, 8, 39, 27, wood[1])
    hline(img, 8, 39, 28, shadow[0])

    return img


def build_gamekeepers_cape_basket():
    """
    fa-gamekeepers-cape-basket: 32x32 px.
    Tall broad open wicker hamper in strict 3/4 top-down view (NEVER looking like a bell pepper!):
    - Prominent warm golden-brown wicker basket occupying ~65% of the visible silhouette so the basket
      reads unmistakably FIRST as a woven hamper: braided rolled wicker rim oval at top (y=4..12),
      dark recessed interior crescent clearly exposed on the back/left half, and tall cylindrical/slightly
      tapered woven wicker front & left side (y=11..28) with crisp alternating over-under basketweave pattern
      and vertical ribs + woven base hoop + leather/wicker carry handle on the left side.
    - Folded forest-green wool gamekeeper's cape draped asymmetrically over the right/front-right rim
      and hanging down ONE side (x=14..27, y=6..26) with diagonal layered cloth folds, pointed hood
      folded across the right rim with brass clasp/cord detail, and wool hem hanging cleanly against the
      wicker weave (no bulbous green lobes!).
    """
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Warm golden wicker / rattan palette (straw + cedar + wood darks for unmistakable basketweave contrast)
    straw = PAL["straw"]       # 0..5 golden straw
    cedar = PAL["cedar"]       # 0..6 warm rattan browns
    wood = PAL["wood"]         # 0..6 deep shadow crevices inside weave & interior
    wool = PAL["midori"]       # 0..7 muted forest-green woollen broadcloth (distinct from shiny vegetable green!)
    foliage = PAL["foliage"]   # deep forest shadow accents
    brass = PAL["yellow"]      # 0..5 small brass hood clasp on gamekeeper's cape
    shadow = PAL["ink"]        # contact shadow

    # 1. Ground contact shadow (y=28..30, x=5..27)
    hline(img, 7, 25, 30, shadow[1])
    hline(img, 5, 27, 29, shadow[0])
    hline(img, 6, 26, 28, shadow[0])

    # 2. Tall wicker hamper body (front/side face y=9..28, tapered slightly from rim x=4..27 to base x=6..25)
    # Build silhouette row-by-row with crisp woven rattan checkerboard/rib texture
    for y in range(9, 29):
        # Gentle hamper taper from top rim (y=9: x=4..27) to woven foot ring (y=28: x=6..25)
        if y <= 14:
            x0, x1 = 4, 27
        elif y <= 21:
            x0, x1 = 5, 26
        else:
            x0, x1 = 6, 25

        # Curve bottom edge of round hamper at y=27..28
        if y == 27:
            x0, x1 = 7, 24
        elif y == 28:
            x0, x1 = 9, 22

        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 28:
                put_px(img, x, y, wood[0])
                continue
            if y == 27 and (x <= x0 + 1 or x >= x1 - 1):
                put_px(img, x, y, wood[0])
                continue

            # Horizontal braided base hoop at y=25..27
            if y in (25, 26):
                nx = (x - x0) / max(1, (x1 - x0))
                if (x + y) % 2 == 0:
                    col = straw[4] if nx < 0.45 else (straw[3] if nx < 0.75 else cedar[2])
                else:
                    col = cedar[3] if nx < 0.5 else wood[2]
                put_px(img, x, y, col)
                continue

            # Decorative mid-band double twine weave at y=17
            if y == 17:
                nx = (x - x0) / max(1, (x1 - x0))
                col = straw[5] if nx < 0.38 else (straw[3] if nx < 0.72 else cedar[3])
                if x % 2 == 0:
                    col = cedar[3] if nx < 0.5 else wood[2]
                put_px(img, x, y, col)
                continue

            # Unmistakable horizontal & vertical wicker weave pattern!
            # Vertical stakes every 3 px + alternating horizontal reed courses every 2 px
            nx = (x - x0) / max(1, (x1 - x0))  # 0.0 left (lit) -> 1.0 right (shaded)
            course = (y - 10) // 2
            is_course_seam = ((y - 10) % 2 == 1)
            stake_phase = (x + (course % 2) * 2) % 4

            if is_course_seam:
                # Dark horizontal shadow groove between woven reed rows, broken by vertical over-stakes
                if stake_phase == 0:
                    col = straw[4] if nx < 0.4 else (straw[2] if nx < 0.75 else cedar[2])
                else:
                    col = wood[2] if nx < 0.55 else wood[1]
            else:
                # Plump horizontal reed passing over/under stakes
                if stake_phase == 1:
                    # Peak of reed bow catching light
                    col = straw[5] if nx < 0.38 else (straw[4] if nx < 0.7 else straw[2])
                elif stake_phase in (0, 2):
                    col = straw[4] if nx < 0.45 else (straw[3] if nx < 0.75 else cedar[3])
                else:
                    # Dip where reed tucks behind vertical stake
                    col = cedar[3] if nx < 0.45 else (wood[3] if nx < 0.78 else wood[1])

            put_px(img, x, y, col)

    # 3. Braided wicker side ear-handle on exposed left side of hamper (x=2..4, y=13..18)
    put_px(img, 3, 13, wood[0])
    put_px(img, 2, 14, wood[0])
    put_px(img, 3, 14, straw[5])
    put_px(img, 2, 15, wood[0])
    put_px(img, 3, 15, straw[4])
    put_px(img, 2, 16, wood[0])
    put_px(img, 3, 16, cedar[4])
    put_px(img, 3, 17, wood[0])

    # 4. Top 3/4 oval opening & thick braided wicker rim of hamper (cx=15.5, cy=8.0, rx=12, ry=4.5)
    # Clearly shows the open top plane (~30% of height) and an exposed crescent of dark interior weave!
    for y in range(3, 14):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.0
            dy = (y - 8.0) / 4.5
            d2 = dx * dx + dy * dy
            if d2 <= 1.08:
                # Outer rim ring vs inner opening cavity
                inner_dx = (x - 15.5) / 9.4
                inner_dy = (y - 8.2) / 2.8
                in_d2 = inner_dx * inner_dx + inner_dy * inner_dy

                if d2 > 0.84:
                    # Outer outline of rim
                    put_px(img, x, y, wood[0])
                elif in_d2 >= 1.0:
                    # Thick rolled braided wicker rim!
                    # Diagonal rope-twist highlight along rim
                    twist = (x + y) % 3
                    is_front_rim = (y >= 9)
                    if twist == 0:
                        col = straw[5] if x < 19 else straw[4]
                    elif twist == 1:
                        col = straw[4] if not is_front_rim else straw[3]
                    else:
                        col = cedar[4] if x < 18 else cedar[2]
                    put_px(img, x, y, col)
                else:
                    # Open interior crescent of basket! Deep warm shadow showing inner horizontal wicker ribs
                    if abs(in_d2 - 1.0) < 0.24 and y < 8:
                        put_px(img, x, y, wood[0])  # inner back rim shadow lip
                    else:
                        if y % 2 == 0:
                            col = wood[2] if x > 14 else wood[1]
                        else:
                            col = wood[1] if x > 15 else wood[0]
                        # Subtle inner reed texture on back-right wall catching top-left light
                        if y in (6, 8) and 11 <= x <= 17 and (x % 2 == 0):
                            col = cedar[2]
                        put_px(img, x, y, col)

    # Reinforce front rim bottom shadow line at y=12..13 so rim overhangs basket wall crisply
    for x in range(6, 25):
        dx = (x - 15.5) / 11.5
        rim_bottom_y = int(round(8.0 + 4.3 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        put_px(img, x, rim_bottom_y, wood[0])
        if 8 <= x <= 14:
            put_px(img, x, rim_bottom_y - 1, straw[4])

    # 5. Folded Forest-Green Wool Gamekeeper's Cape draped over the right/front-right rim and hanging down ONE side
    # Keep left half of rim & left half of wicker basket (x=4..14) COMPLETELY EXPOSED so the woven basket
    # and interior crescent read unmistakably!
    # Cape shape:
    # - Folded cloth bundle coming out of right interior (x=14..24, y=6..10), leaving left interior crescent (x=7..14, y=5..9) open
    # - Pointed hood folded flat across the right rim toward upper-right/front (tip pointing right-down at x=27, y=13)
    # - Straight/diagonally pleated wool drape hanging down the front-right side (x=15..25, y=11..24) with an angled hem
    #   (lowest corner at x=20, y=25), completely avoiding any rounded 3-lobed bell-pepper silhouette!

    # 5a. Cape cloth tucked inside right side of basket opening & crossing front-right rim
    cape_body = {}  # (x, y) -> shade index in wool (0..7)

    # Inner folded wool layer inside right half of basket (x=14..23, y=6..10)
    for y in range(6, 11):
        x_start = 15 if y == 6 else (14 if y <= 8 else 13)
        x_end = 22 if y == 6 else (24 if y <= 9 else 25)
        for x in range(x_start, x_end + 1):
            cape_body[(x, y)] = 5 if y <= 7 else 4

    # Hanging wool cape drape down front-right side of basket (y=11..25)
    # Asymmetric angled tailoring: diagonal left fold edge slanting from x=13 at rim (y=11) to x=17 at hem (y=24),
    # right edge slanting from x=26 at rim to x=23 at y=22, creating a crisp triangular/trapezoidal tailored wool cloak fold!
    for y in range(11, 26):
        t = (y - 11) / 14.0
        left_x = int(round(13.0 + 3.5 * t))
        if y <= 21:
            right_x = 26 if y <= 15 else 25
        elif y == 22:
            right_x = 24
        elif y == 23:
            right_x = 23
        elif y == 24:
            right_x = 21
        else:
            left_x, right_x = 18, 20  # single angled corner tip at y=25

        for x in range(left_x, right_x + 1):
            # Diagonal cloth pleat shading (3 crisp tailored vertical-diagonal folds, lit from top-left)
            pleat = (x - left_x)
            if pleat <= 1:
                s = 5  # bright lit fold turnover on left edge
            elif pleat in (2, 3):
                s = 4
            elif pleat == 4:
                s = 2  # deep fold crease valley
            elif pleat in (5, 6):
                s = 5 if y < 18 else 4  # second fold ridge
            elif pleat == 7:
                s = 3
            elif pleat == 8:
                s = 1  # second fold shadow crease
            else:
                s = 3 if y < 17 else 2  # right side curving away from light
            cape_body[(x, y)] = s

    # Render main cape drape with dark wool[0] outline and cast shadow onto wicker basket
    for (x, y), s in cape_body.items():
        # Cast a 1px contact shadow onto the wicker weave just left and below the hanging cape
        if (x - 1, y) not in cape_body and x - 1 >= 6 and y >= 11:
            put_px(img, x - 1, y, wood[1])
        if (x, y + 1) not in cape_body and y + 1 <= 26 and 7 <= x <= 24:
            put_px(img, x, y + 1, wood[0])

    for (x, y), s in cape_body.items():
        # Check boundary within cape_body for outline
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in cape_body:
                is_edge = True
                break
        if is_edge:
            put_px(img, x, y, foliage[0])
        else:
            put_px(img, x, y, wool[s])

    # Add woollen broadcloth weave highlights & stitched hem trim along bottom diagonal edge
    for y in range(12, 24, 2):
        lx = int(round(13.0 + 3.5 * ((y - 11) / 14.0))) + 1
        put_px(img, lx, y, wool[6])
    # Subtle darker forest hem border 1px above bottom outline
    put_px(img, 17, 23, foliage[2])
    put_px(img, 18, 24, foliage[2])
    put_px(img, 19, 24, foliage[2])
    put_px(img, 20, 23, foliage[2])
    put_px(img, 21, 22, foliage[2])
    put_px(img, 22, 21, foliage[2])

    # 5b. Pointed Hood folded distinctly across the right rim (y=6..14, x=17..29)
    # Drawn OVER the upper cape with its own crisp dark outline so the folded hood and pointed tip read unmistakably!
    hood_rows = {
        6:  (18, 23),
        7:  (17, 25),
        8:  (17, 26),
        9:  (18, 27),
        10: (19, 28),
        11: (21, 28),
        12: (23, 29),
        13: (26, 29),  # pointed hood tip extending cleanly past right rim!
    }
    hood_set = set()
    for hy, (hx0, hx1) in hood_rows.items():
        for hx in range(hx0, hx1 + 1):
            hood_set.add((hx, hy))

    for (hx, hy) in hood_set:
        is_edge = any((hx + dx, hy + dy) not in hood_set for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, hx, hy, foliage[0])
        else:
            # Top plane of folded hood catches strong top-left light
            if hy <= 8:
                put_px(img, hx, hy, wool[6] if hx <= 22 else wool[5])
            elif hy <= 10:
                # Folded hood opening cuff shadow line + upper plane
                if hx <= 20:
                    put_px(img, hx, hy, wool[5])
                elif hx == 21:
                    put_px(img, hx, hy, foliage[2])  # hood fold crease
                else:
                    put_px(img, hx, hy, wool[4])
            else:
                put_px(img, hx, hy, wool[4] if hx < 27 else wool[3])

    # Pointed hood tassel / tip highlight at (28, 12) and brass gamekeeper throat-clasp at neck fold (16, 10)
    put_px(img, 27, 12, wool[5])
    put_px(img, 15, 10, brass[1])
    put_px(img, 16, 10, brass[4])
    put_px(img, 16, 11, brass[2])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-canoe-paddle-settee": (build_canoe_paddle_settee(), (48, 32)),
        "fa-gamekeepers-cape-basket": (build_gamekeepers_cape_basket(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        img.save(out_dir / f"{sprite_id}.png", format="PNG")


if __name__ == "__main__":
    main()