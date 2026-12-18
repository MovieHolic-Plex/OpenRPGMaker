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
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            put(img, x, y, col)


def validate_sprite(img, expected_w, expected_h, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: image mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{name}: expected size {(expected_w, expected_h)}, got {img.size}")
    pixels = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_split_shield_sled():
    """
    48x16 px, 3/4 top-down view:
    A round wooden shield (with iron rim & painted red quadrants) lying face up
    on two pale curved wooden sled runners, a bundle of supplies tied on top,
    and a braided tow rope trailing out from the front.
    Avoids any narrow shaft + bow limb geometry so it reads strictly as a round shield sled + cargo + rope.
    """
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cedar = PAL["cedar"]      # pale sled runners
    wood = PAL["wood"]        # wooden shield planks & posts
    red = PAL["red"]          # red shield paint accents
    steel = PAL["steel"]      # iron shield rim & rivets
    straw = PAL["straw"]      # braided tow rope & tie lashing
    kinari = PAL["kinari"]    # canvas supply bundle sack
    midori = PAL["midori"]    # rolled bedroll / tarp in bundle
    pavement = PAL["pavement"]  # ground contact shadow

    # 1. Soft opaque contact shadow on ground underneath runners and trailing rope
    hline(img, 5, 31, 14, pavement[1])
    hline(img, 4, 33, 15, pavement[0])
    hline(img, 7, 29, 15, pavement[1])
    # Shadow under trailing tow rope on right
    hline(img, 36, 40, 14, pavement[0])
    hline(img, 41, 45, 15, pavement[0])

    # 2. Back sled runner (top/far pale wooden runner, curving up at front right x=31..35)
    # Visible behind & protruding past the round shield (shield spans x=6..30)
    # Rear tail of back runner (x=2..6, y=3..5)
    hline(img, 2, 6, 3, cedar[0])
    hline(img, 2, 6, 4, cedar[5])
    hline(img, 2, 6, 5, cedar[2])
    put(img, 1, 4, cedar[0])
    # Front curved tip of back runner (x=29..35, curving up to y=1..4)
    hline(img, 29, 32, 3, cedar[0])
    hline(img, 29, 33, 4, cedar[4])
    hline(img, 29, 32, 5, cedar[2])
    # Upturned ski-like nose of back runner
    put(img, 33, 2, cedar[0])
    put(img, 34, 1, cedar[0])
    put(img, 35, 1, cedar[0])
    put(img, 33, 3, cedar[5])
    put(img, 34, 2, cedar[6])
    put(img, 35, 2, cedar[4])
    put(img, 34, 3, cedar[2])
    put(img, 35, 3, cedar[0])
    put(img, 36, 2, cedar[0])

    # Crossbar connecting runners at front (x=31..33, y=5..11)
    vline(img, 31, 5, 11, wood[1])
    vline(img, 32, 5, 11, wood[4])
    vline(img, 33, 5, 11, wood[0])
    # Crossbar at rear (x=4..5, y=5..11)
    vline(img, 4, 5, 11, wood[0])
    vline(img, 5, 5, 11, wood[3])

    # 3. Round wooden shield lying horizontally face-up in 3/4 view
    # Foreshortened ellipse: center cx=18.0, cy=7.5, rx=12.5 (x=6..30), ry=5.5 (y=2..13)
    # With 1-2px front thickness rim at bottom (y=12..13) for 3/4 depth!
    cx, cy = 18.0, 7.2
    rx, ry = 12.2, 5.2

    # First draw shield bottom thickness / 3/4 side rim (shifted down 1.4px)
    for y in range(3, 15):
        for x in range(5, 32):
            dx = (x - cx) / rx
            dy = (y - (cy + 1.3)) / ry
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d > 0.82 or y >= 12:
                    put(img, x, y, steel[0])
                else:
                    put(img, x, y, steel[2])

    # Now draw top face of the round wooden shield
    for y in range(1, 14):
        for x in range(5, 32):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = dx * dx + dy * dy
            if d <= 1.0:
                # Outer 1px iron rim outline
                if d > 0.80:
                    # Top-left lit iron rim, bottom-right shaded iron rim
                    if (x - cx) + (y - cy) * 1.5 < -3:
                        put(img, x, y, steel[5])
                    elif (x - cx) + (y - cy) * 1.5 < 4:
                        put(img, x, y, steel[3])
                    else:
                        put(img, x, y, steel[1])
                elif d > 0.66:
                    # Inner bevel of iron shield rim
                    if y < cy:
                        put(img, x, y, steel[4])
                    else:
                        put(img, x, y, steel[2])
                else:
                    # Wooden planked shield face with red painted quarter pattern
                    # Plank horizontal seam lines at y=5, y=8, y=10
                    is_seam = (y in (5, 9))
                    # Red painted Nordic/RPG shield motif (alternating quarters / ring)
                    in_red_paint = ((x < 18 and y < 7) or (x >= 18 and y >= 7)) and d > 0.12
                    light_bias = (18 - x) * 0.08 + (7 - y) * 0.22
                    if in_red_paint:
                        if is_seam:
                            col = red[1]
                        elif light_bias > 0.8:
                            col = red[4]
                        elif light_bias > -0.4:
                            col = red[3]
                        else:
                            col = red[2]
                    else:
                        if is_seam:
                            col = wood[2]
                        elif light_bias > 0.8:
                            col = wood[6]
                        elif light_bias > -0.4:
                            col = wood[5]
                        else:
                            col = wood[4]
                    put(img, x, y, col)

    # Clean outer dark outline on top/left/right of shield iron rim (steel[0])
    for y in range(1, 14):
        for x in range(5, 32):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = dx * dx + dy * dy
            if 0.90 < d <= 1.08:
                # Only outline boundary pixels
                put(img, x, y, steel[0])

    # Re-apply crisp iron rim highlights inside the steel[0] outline so the round rim pops
    rim_highlights = [
        (13, 2, steel[5]), (14, 2, steel[6]), (15, 2, steel[6]), (16, 2, steel[5]),
        (17, 2, steel[5]), (18, 2, steel[4]), (19, 2, steel[4]), (20, 2, steel[4]),
        (10, 3, steel[5]), (11, 3, steel[6]), (12, 3, steel[5]),
        (8, 4, steel[5]), (9, 4, steel[5]),
        (7, 5, steel[4]), (7, 6, steel[4]),
        (21, 3, steel[4]), (22, 3, steel[4]), (24, 3, steel[3]), (25, 4, steel[3]),
        # Bottom front 3/4 rim face (y=12)
        (12, 12, steel[3]), (13, 12, steel[4]), (14, 12, steel[4]), (15, 12, steel[3]),
        (16, 12, steel[3]), (17, 12, steel[3]), (18, 12, steel[2]), (19, 12, steel[2]),
        (20, 12, steel[2]), (21, 12, steel[2]), (22, 12, steel[1]), (23, 12, steel[1]),
        # Iron rivets around rim
        (11, 3, steel[6]), (18, 2, steel[6]), (24, 3, steel[5]),
        (8, 7, steel[5]), (28, 7, steel[4]),
        (11, 11, steel[5]), (18, 12, steel[5]), (24, 11, steel[4]),
    ]
    for rx_p, ry_p, col in rim_highlights:
        put(img, rx_p, ry_p, col)

    # 4. Bundle of supplies tied on top of the round shield (center-left to center, x=11..25, y=2..10)
    # Distinct 3/4 volume: canvas pack + rolled green tarp/bedroll on top + crisscross rope lashing
    # Shadow of bundle cast onto shield face (bottom-right of bundle)
    hline(img, 13, 25, 10, wood[1])
    hline(img, 24, 26, 8, wood[1])
    hline(img, 24, 26, 9, wood[1])

    # Main plump canvas supply sack (x=12..24, y=4..9)
    # Outline in kinari[0]
    rect(img, 12, 4, 24, 9, kinari[0])
    put(img, 12, 4, red[3])  # round corner back to shield
    put(img, 24, 4, wood[5])
    # Fill sack body with 3/4 top plane (y=4..6 bright) and front face (y=7..8 shaded)
    hline(img, 13, 23, 4, kinari[0])
    hline(img, 13, 22, 5, kinari[5])  # top-left lit plane
    put(img, 23, 5, kinari[3])
    hline(img, 13, 20, 6, kinari[4])
    hline(img, 21, 23, 6, kinari[3])
    # Crease & front face of supply sack
    hline(img, 13, 18, 7, kinari[3])
    hline(img, 19, 23, 7, kinari[2])
    hline(img, 13, 16, 8, kinari[2])
    hline(img, 17, 23, 8, kinari[1])
    #Highlight fold on top-left of canvas sack
    hline(img, 14, 18, 5, kinari[5])
    put(img, 15, 4, kinari[4])
    put(img, 16, 4, kinari[4])

    # Rolled green bedroll / tarp strapped across top-back of supply bundle (x=13..22, y=2..4)
    hline(img, 14, 21, 2, midori[0])
    hline(img, 13, 22, 3, midori[5])
    put(img, 13, 3, midori[0])
    put(img, 22, 3, midori[0])
    put(img, 14, 3, midori[6])
    put(img, 15, 3, midori[6])
    put(img, 20, 3, midori[3])
    put(img, 21, 3, midori[2])
    hline(img, 13, 21, 4, midori[2])
    put(img, 22, 4, midori[1])  # circular end of rolled tarp on right
    put(img, 21, 3, midori[4])

    # Small wooden ration box / canteen peeking on front-right of bundle (x=21..25, y=5..8)
    rect(img, 21, 5, 25, 8, wood[0])
    hline(img, 22, 24, 5, wood[6])
    hline(img, 22, 24, 6, wood[5])
    hline(img, 22, 24, 7, wood[3])

    # Rope lashings tying the bundle down across the shield rim (two tight straps + knot)
    # Left strap (x=15..16, from y=2 down to y=11 anchored to shield rim)
    for sy in range(2, 11):
        put(img, 15, sy, straw[4] if sy < 7 else straw[2])
        if sy in (4, 7, 10):
            put(img, 14, sy, straw[0])
    put(img, 15, 11, straw[0])
    # Right strap (x=20..21, from y=2 down to y=11)
    for sy in range(2, 11):
        put(img, 20, sy, straw[4] if sy < 7 else straw[2])
        if sy in (4, 7, 10):
            put(img, 19, sy, straw[0])
    put(img, 20, 11, straw[0])
    # Horizontal cross-cord & knot on bundle
    hline(img, 12, 21, 6, straw[3])
    put(img, 15, 6, straw[5])  # bright knot highlight
    put(img, 20, 6, straw[5])

    # 5. Front sled runner (foreground pale wooden curved runner along bottom y=11..14, curving up at front right x=31..37)
    # Clearly visible under the round shield with upright wooden struts!
    # Support blocks between runner and shield
    rect(img, 10, 11, 11, 12, wood[1])
    rect(img, 25, 11, 26, 12, wood[1])

    # Main horizontal rail of front runner (x=2..32, y=12..14)
    hline(img, 2, 32, 12, cedar[0])   # top dark edge separating runner from shield
    hline(img, 3, 32, 13, cedar[5])   # bright lit wooden side/top edge of pale runner
    hline(img, 4, 18, 13, cedar[6])   # extra highlight toward top-left light
    hline(img, 25, 32, 13, cedar[4])
    hline(img, 2, 32, 14, cedar[0])   # bottom dark wood outline of runner
    # Rear rounded heel of front runner (x=1..3, y=11..13)
    put(img, 1, 12, cedar[0])
    put(img, 2, 11, cedar[0])
    put(img, 2, 13, cedar[4])
    put(img, 1, 13, cedar[0])

    # Front curved ski-tip of foreground runner sweeping upward (x=32..37, y=7..13)
    runner_curve = [
        # (x, y, col)
        (32, 11, cedar[0]), (33, 11, cedar[0]),
        (33, 12, cedar[5]), (34, 12, cedar[4]),
        (33, 13, cedar[2]), (34, 13, cedar[0]),
        (34, 10, cedar[0]), (34, 11, cedar[5]),
        (35, 9, cedar[0]),  (35, 10, cedar[6]), (35, 11, cedar[3]), (35, 12, cedar[0]),
        (36, 8, cedar[0]),  (36, 9, cedar[6]),  (36, 10, cedar[4]), (36, 11, cedar[0]),
        (37, 8, cedar[0]),  (37, 9, cedar[4]),  (37, 10, cedar[0]),
    ]
    for rx_p, ry_p, col in runner_curve:
        put(img, rx_p, ry_p, col)

    # Front wooden bridle bar / spreader joining the two curved runner tips (x=34..36, y=3..9)
    put(img, 34, 4, wood[0])
    put(img, 35, 4, wood[4])
    put(img, 35, 5, wood[4])
    put(img, 34, 5, wood[1])
    put(img, 35, 6, wood[3])
    put(img, 36, 6, wood[0])
    put(img, 35, 7, wood[3])
    put(img, 36, 7, wood[1])

    # 6. Braided tow rope tied to both runner tips and trailing realistically along the ground to the right (x=35..46)
    # Upper bridle strand from back runner tip (35,3) -> knot at (38,8)
    bridle_back = [
        (35, 3, straw[3]), (36, 4, straw[4]), (36, 5, straw[0]),
        (37, 5, straw[4]), (37, 6, straw[2]), (38, 7, straw[4]),
    ]
    for px, py, col in bridle_back:
        put(img, px, py, col)

    # Lower bridle strand from front runner tip (36,9) -> knot at (38,9)
    put(img, 37, 9, straw[4])
    put(img, 38, 8, straw[5])  # Tow knot!
    put(img, 38, 9, straw[2])
    put(img, 37, 8, straw[0])
    put(img, 38, 10, straw[0])

    # Trailing S-curved tow rope lying forward on the ground (x=39..46, y=9..14)
    rope_path = [
        # (x, y_top_outline, y_lit, y_bot_outline)
        (39, 8, 9, 10, straw[4]),
        (40, 9, 10, 11, straw[4]),
        (41, 10, 11, 12, straw[5]),
        (42, 11, 12, 13, straw[4]),
        (43, 12, 13, 14, straw[5]),
        (44, 12, 13, 14, straw[4]),
        (45, 11, 12, 13, straw[5]),
        (46, 11, 12, 13, straw[3]),
    ]
    for rx_p, yt, ym, yb, mid_col in rope_path:
        put(img, rx_p, yt, straw[0])
        put(img, rx_p, ym, mid_col)
        put(img, rx_p, yb, straw[1])

    # Frayed / looped rope end at x=46..47
    put(img, 45, 10, straw[0])
    put(img, 46, 10, straw[0])
    put(img, 47, 11, straw[0])
    put(img, 47, 12, straw[4])
    put(img, 47, 13, straw[0])

    return img


def draw_cave_chalk_shelf():
    """
    32x16 px, strict 3/4 top-down view:
    A rough white chalk rock ledge with angular, jagged stepped layers and vertical/diagonal cracks,
    deep gray undercuts across its fractured cliff-like front face, and a few loose chalk sticks
    and crumbs lying on the flat top shelf and ground.
    Avoids soft rounded pillowy curves by using sharp stepped horizontal strata, angular facets,
    vertical rock fissures, and crisp undercut overhangs.
    """
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    white = PAL["white"]          # bright chalk stone top & lit facets: [0]=#6e6a84 .. [6]=#fcfaf4
    cool = PAL["coolwhite"]       # cool chalk shadow facets: [0]=#5c6480 .. [5]=#eef2f2
    pavement = PAL["pavement"]    # deep gray cave undercuts & fissures: [0]=#2a2640 .. [6]=#cec8bc
    asphalt = PAL["asphalt"]      # deepest undercut & contact shadow: [0]=#1c1a2c .. [3]=#4c4a5a
    cream = PAL["cream"]          # warm chalk stick tint for readability on white ledge

    # 1. Ground contact shadow beneath the jagged rock base (y=13..15)
    hline(img, 3, 28, 14, asphalt[1])
    hline(img, 5, 26, 15, asphalt[0])
    put(img, 2, 13, asphalt[1])
    put(img, 29, 13, asphalt[1])

    # 2. Jagged outer rock silhouette & dark outline (angular, stepped polygon - NOT rounded!)
    # Upper silhouette is stepped: left terrace y=3, high central-left crag y=1, stepped right shelf y=2..4
    top_profile = {
        2: 7, 3: 5, 4: 4, 5: 3, 6: 3, 7: 2, 8: 1, 9: 1, 10: 1, 11: 2, 12: 2,
        13: 1, 14: 1, 15: 2, 16: 2, 17: 2, 18: 2, 19: 3, 20: 2, 21: 2, 22: 2,
        23: 3, 24: 3, 25: 3, 26: 4, 27: 4, 28: 5, 29: 7
    }
    bot_profile = {
        2: 11, 3: 12, 4: 13, 5: 13, 6: 13, 7: 14, 8: 14, 9: 14, 10: 13, 11: 14, 12: 14,
        13: 14, 14: 14, 15: 13, 16: 14, 17: 14, 18: 14, 19: 14, 20: 13, 21: 14, 22: 14,
        23: 14, 24: 13, 25: 13, 26: 13, 27: 12, 28: 12, 29: 10
    }

    # Fill base rock mass
    for x in range(2, 30):
        yt = top_profile[x]
        yb = bot_profile[x]
        for y in range(yt, yb + 1):
            if y == yt:
                put(img, x, y, cool[0])       # top outline of chalk ramp
            elif y == yb:
                put(img, x, y, pavement[0])   # dark rocky base outline
            else:
                put(img, x, y, white[3])
    # Left & right jagged vertical cliff edges
    vline(img, 1, 8, 10, pavement[0])
    put(img, 2, 7, cool[0])
    put(img, 2, 11, pavement[0])
    vline(img, 30, 7, 9, pavement[0])

    # 3. Top flat/stepped 3/4 chalk plane (occupies ~38% of height: y=2..6)
    # Three distinct angular stepped strata terraces on top so it reads as solid sedimentary chalk ledge:
    # - Upper-left high plateau: x=7..17, y=2..5 (brightest white[6] & white[5])
    # - Mid-right stepped shelf (1px step down with crisp vertical drop line at x=18): x=18..26, y=3..6
    # - Lower-left angular spur: x=3..6, y=4..7
    for x in range(7, 18):
        yt = top_profile[x] + 1
        for y in range(yt, 6):
            put(img, x, y, white[6] if (x + y) % 5 != 0 else white[5])
    # Sharp front lip highlight of upper plateau (jagged line at y=5..6)
    upper_lip_y = {7: 5, 8: 5, 9: 6, 10: 6, 11: 6, 12: 5, 13: 6, 14: 6, 15: 6, 16: 5, 17: 5}
    for x, ly in upper_lip_y.items():
        put(img, x, ly, white[6])

    # Step-down drop shadow along x=18 between upper plateau and right shelf
    vline(img, 18, 3, 5, cool[1])
    put(img, 18, 6, pavement[1])

    # Right stepped top shelf (x=19..27, y=3..6)
    right_lip_y = {19: 6, 20: 6, 21: 6, 22: 7, 23: 7, 24: 6, 25: 6, 26: 6, 27: 6}
    for x in range(19, 28):
        yt = top_profile[x] + 1
        ly = right_lip_y[x]
        for y in range(yt, ly + 1):
            if y == ly:
                put(img, x, y, white[5])
            else:
                put(img, x, y, white[5] if x < 24 else white[4])

    # Left stepped spur (x=3..6, y=5..7)
    for x in range(3, 7):
        yt = top_profile[x] + 1
        for y in range(yt, 8):
            put(img, x, y, white[5] if y < 7 else white[6])
    vline(img, 7, 3, 5, white[6])  # lit edge of upper step rising from left spur
    vline(img, 6, 4, 6, cool[2])   # step seam

    # 4. Jagged stepped front cliff face (y=6..13) with sharp overhanging shelves & deep gray undercuts
    # Step Tier 1: Deep jagged undercut right beneath the main top lip (y=6..8)
    for x in range(3, 29):
        if x in upper_lip_y:
            uy = upper_lip_y[x] + 1
        elif x in right_lip_y:
            uy = right_lip_y[x] + 1
        elif x < 7:
            uy = 8
        else:
            uy = 7
        put(img, x, uy, pavement[1])          # sharp dark gray undercut shadow
        if uy + 1 < bot_profile[x]:
            put(img, x, uy + 1, cool[2] if x < 18 else cool[1])  # recessed vertical rock face

    # Step Tier 2: Intermediate jagged chalk ledge jutting out halfway down the front face (x=4..26, y=8..10)
    # Broken into three angular fractured blocks (NOT smooth rounded curves!)
    # Block A (left-front shelf): x=4..10 at y=9
    for x in range(4, 11):
        ly = 9 if x < 9 else 8
        put(img, x, ly, white[5] if x < 8 else white[4])      # crisp lit horizontal step edge
        put(img, x, ly + 1, white[3] if x < 8 else cool[2])   # vertical chalk facet
        put(img, x, ly + 2, pavement[1])                      # deep undercut below Block A
        if ly + 3 < bot_profile[x]:
            put(img, x, ly + 3, pavement[3])

    # Block B (central-front jagged ledge): x=12..19 at y=9..10
    for x in range(12, 20):
        ly = 9 if x in (12, 13, 14, 18, 19) else 10
        put(img, x, ly, white[5] if x < 16 else white[3])     # bright step top edge
        if ly + 1 < bot_profile[x]:
            put(img, x, ly + 1, cool[3] if x < 16 else cool[1])
        if ly + 2 < bot_profile[x]:
            put(img, x, ly + 2, pavement[0])                  # deep gray cave undercut!
        if ly + 3 < bot_profile[x]:
            put(img, x, ly + 3, pavement[2])

    # Block C (right-side lower stepped shelf, shaded away from top-left light): x=21..28 at y=9..11
    for x in range(21, 29):
        ly = 9 if x < 25 else 8
        put(img, x, ly, white[3] if x < 25 else cool[2])
        if ly + 1 < bot_profile[x]:
            put(img, x, ly + 1, cool[1])
        if ly + 2 < bot_profile[x]:
            put(img, x, ly + 2, pavement[0])                  # deep undercut on right
        if ly + 3 < bot_profile[x]:
            put(img, x, ly + 3, pavement[1])

    # Rightmost dark shaded cliff wall (x=27..29, y=6..11) for strong top-left -> bottom-right lighting
    for y in range(6, 11):
        put(img, 28, y, cool[1] if y < 8 else pavement[2])
        put(img, 29, y, pavement[1] if y < 9 else pavement[0])

    # Step Tier 3: Rough rocky basetoe slabs emerging below the lowest undercut (y=12..13)
    base_teeth = [
        (5, 12, cool[2]), (6, 12, white[3]), (7, 13, cool[1]), (8, 13, cool[2]), (9, 13, pavement[3]),
        (13, 13, cool[2]), (14, 13, white[3]), (17, 13, cool[1]), (18, 13, pavement[3]),
        (22, 13, cool[1]), (23, 13, pavement[3]), (25, 12, pavement[2]),
    ]
    for bx, by, col in base_teeth:
        put(img, bx, by, col)

    # 5. Sharp jagged cracks & vertical tectonic fissures splitting the chalk layers
    # Crack 1: Deep diagonal-vertical fissure at x=11 cutting from top surface (y=3) all the way down to y=13
    crack1 = [
        (11, 3, cool[1]), (11, 4, cool[0]), (11, 5, pavement[1]),
        (11, 6, pavement[0]), (11, 7, pavement[0]), (11, 8, pavement[1]),
        (11, 9, pavement[0]), (11, 10, pavement[0]), (12, 11, pavement[0]), (12, 12, pavement[1]),
    ]
    for cx_p, cy_p, col in crack1:
        put(img, cx_p, cy_p, col)
    # Bright chalk edge catch-light on right lip of Crack 1 (light from top-left hits right face of crack)
    put(img, 12, 4, white[6])
    put(img, 12, 5, white[6])
    put(img, 12, 7, white[4])

    # Crack 2: Branching surface & cliff crack around x=20..21
    crack2 = [
        (19, 3, cool[1]), (20, 4, cool[0]), (20, 5, pavement[2]),
        (20, 6, pavement[0]), (20, 7, pavement[0]), (20, 8, pavement[0]),
        (20, 9, pavement[1]), (20, 10, pavement[0]), (20, 11, pavement[0]), (20, 12, pavement[0]),
    ]
    for cx_p, cy_p, col in crack2:
        put(img, cx_p, cy_p, col)
    put(img, 21, 4, white[6])
    put(img, 21, 5, white[5])

    # Small hairline surface fracture on top-left plateau (x=8..9, y=3..4)
    put(img, 8, 3, cool[2])
    put(img, 9, 4, cool[1])
    put(img, 15, 3, cool[2])
    put(img, 16, 4, cool[2])

    # 6. Chalk sticks and crumbs lying on top of the ledge and scattered at the base!
    # To read clearly against the white[5..6] top plane, give each chalk stick a crisp dark-gray/cream
    # shadow edge underneath it (cool[0] / cream[2]) and pure cream[6]/white[6] cylinder body.

    # Chalk Stick 1: Angled broken cylinder stick lying on upper-left plateau (x=8..10, y=3..4)
    put(img, 7, 4, cool[1])       # stick contact shadow on shelf
    put(img, 8, 5, cool[1])
    put(img, 9, 5, cool[1])
    put(img, 10, 5, cool[0])
    put(img, 7, 3, cream[6])      # chalk stick lit body
    put(img, 8, 4, white[6])
    put(img, 9, 4, cream[6])
    put(img, 10, 4, cream[4])     # flat circular broken tip of chalk stick

    # Chalk Stick 2: Longer straight chalk stick resting near middle-right top shelf (x=14..17, y=3..4)
    hline(img, 14, 17, 4, cool[0])   # distinct cast shadow under cylinder stick
    put(img, 13, 3, cool[1])         # left end cap outline
    hline(img, 14, 16, 3, cream[6])  # bright cylindrical chalk stick
    put(img, 17, 3, cream[3])        # shaded right flat tip of stick
    put(img, 18, 3, cool[0])

    # Chalk Stick 3: Short broken stub lying diagonally on right terrace (x=22..24, y=4..5)
    put(img, 22, 5, cool[0])
    put(img, 23, 6, cool[0])
    put(img, 24, 6, pavement[2])
    put(img, 22, 4, white[6])
    put(img, 23, 5, cream[6])
    put(img, 24, 5, cream[4])

    # Loose chalk crumbs on top shelf & fallen onto cave floor in front of base
    # Top shelf crumbs (1px bright dots with 1px shadow adjacent)
    put(img, 5, 5, cream[6])
    put(img, 5, 6, cool[1])
    put(img, 13, 5, white[6])
    put(img, 13, 6, cool[1])
    put(img, 25, 4, white[6])
    put(img, 26, 5, cool[1])

    # Fallen white chalk crumbs & broken mini-stick on dark ground shadow in front (high contrast!)
    # Small fallen chalk stick piece at bottom-left (x=10..11, y=14)
    put(img, 10, 14, white[6])
    put(img, 11, 14, white[4])
    put(img, 10, 15, asphalt[0])
    put(img, 11, 15, asphalt[0])
    # Scattered chalk crumbs at x=4, x=16, x=21, x=27
    put(img, 4, 14, white[5])
    put(img, 16, 15, white[6])
    put(img, 15, 15, asphalt[0])
    put(img, 20, 14, white[5])
    put(img, 27, 14, white[4])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-shield-sled", 48, 16, draw_split_shield_sled()),
        ("fa-cave-chalk-shelf", 32, 16, draw_cave_chalk_shelf()),
    ]

    for sprite_id, exp_w, exp_h, img in sprites:
        validate_sprite(img, exp_w, exp_h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()