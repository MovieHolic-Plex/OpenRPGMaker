import math
import os
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vspan(img, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_farriers_knee_cradle():
    """
    32x32 strict 3/4 top-down farrier's knee/hoof cradle:
    Short turned wooden post on three flared wooden legs (iron-shod feet),
    topped with a low curved forged-iron cradle with two blunt horizontal iron prongs
    spanned by a concave deep-brown leather sling dipping forward, plus an iron
    horseshoe lying flat on the floor beside its base.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = RAMPS["wood"]
    leather = RAMPS["darkwood"]
    steel = RAMPS["steel"]
    shadow = RAMPS["pavement"]

    # 1. Opaque contact shadows on the 3/4 floor plane
    # Back-left foot shadow
    hspan(img, 1, 5, 22, shadow[1])
    hspan(img, 2, 4, 22, shadow[0])
    hspan(img, 2, 5, 23, shadow[1])

    # Central projected hub shadow
    draw.rectangle([8, 24, 13, 25], fill=shadow[1])
    hspan(img, 9, 12, 25, shadow[0])

    # Right foot shadow
    hspan(img, 15, 19, 25, shadow[1])
    hspan(img, 16, 18, 25, shadow[0])
    hspan(img, 16, 19, 26, shadow[1])

    # Front foot shadow
    hspan(img, 4, 9, 29, shadow[1])
    hspan(img, 5, 8, 29, shadow[0])
    hspan(img, 5, 8, 30, shadow[1])

    # Horseshoe floor contact shadow
    hspan(img, 23, 27, 25, shadow[1])
    vspan(img, 30, 25, 28, shadow[1])
    hspan(img, 20, 23, 29, shadow[1])
    hspan(img, 21, 22, 29, shadow[0])
    hspan(img, 27, 30, 29, shadow[1])
    hspan(img, 28, 29, 29, shadow[0])
    hspan(img, 21, 22, 30, shadow[1])
    hspan(img, 28, 29, 30, shadow[1])

    # 2. Back-left flared tripod leg (drawn behind central post)
    hspan(img, 6, 7, 18, wood[0])
    hspan(img, 4, 5, 19, wood[0])
    hspan(img, 6, 7, 19, wood[5])
    hspan(img, 2, 3, 20, wood[0])
    hspan(img, 4, 5, 20, wood[5])
    hspan(img, 6, 7, 20, wood[3])
    px(img, 1, 21, steel[0])
    px(img, 2, 21, steel[4])
    px(img, 3, 21, wood[4])
    hspan(img, 4, 5, 21, wood[2])
    hspan(img, 6, 7, 21, wood[0])
    hspan(img, 1, 3, 22, steel[0])
    px(img, 4, 22, wood[0])

    # 3. Central short wooden post (x=7..13, y=15..23)
    for y in range(15, 20):
        px(img, 7, y, wood[0])
        px(img, 8, y, wood[4])
        px(img, 9, y, wood[6])
        px(img, 10, y, wood[5])
        px(img, 11, y, wood[4])
        px(img, 12, y, wood[2])
        px(img, 13, y, wood[0])
    # Subtle wood grain texture
    px(img, 8, 18, wood[3])
    px(img, 9, 17, wood[5])
    px(img, 10, 16, wood[4])
    px(img, 11, 18, wood[3])

    # Lower iron tripod binding collar (y=20..21) & post bottom finial (y=22..23)
    hspan(img, 7, 13, 20, steel[0])
    row_collar = [steel[0], steel[4], steel[5], steel[4], steel[3], steel[1], steel[0]]
    for dx, col in enumerate(row_collar):
        px(img, 7 + dx, 21, col)
    px(img, 8, 22, wood[0])
    px(img, 9, 22, wood[4])
    px(img, 10, 22, wood[3])
    px(img, 11, 22, wood[2])
    px(img, 12, 22, wood[0])
    hspan(img, 9, 11, 23, wood[0])

    # 4. Right flared tripod leg (x=13..18, y=20..25)
    hspan(img, 13, 14, 20, wood[0])
    px(img, 13, 21, wood[4])
    px(img, 14, 21, wood[5])
    hspan(img, 15, 16, 21, wood[0])
    px(img, 13, 22, wood[2])
    px(img, 14, 22, wood[4])
    px(img, 15, 22, wood[5])
    px(img, 16, 22, wood[4])
    px(img, 17, 22, wood[0])
    hspan(img, 13, 14, 23, wood[0])
    px(img, 15, 23, wood[2])
    px(img, 16, 23, wood[3])
    px(img, 17, 23, steel[4])
    px(img, 18, 23, steel[0])
    px(img, 15, 24, wood[0])
    px(img, 16, 24, steel[2])
    px(img, 17, 24, steel[3])
    px(img, 18, 24, steel[0])
    hspan(img, 16, 18, 25, steel[0])

    # 5. Front-left/center flared tripod leg (closest in 3/4 view, x=5..10, y=21..29)
    front_leg_rows = [
        (21, 8, [wood[0], wood[5], wood[0]]),
        (22, 7, [wood[0], wood[6], wood[4], wood[0]]),
        (23, 7, [wood[0], wood[6], wood[4], wood[0]]),
        (24, 6, [wood[0], wood[6], wood[5], wood[2], wood[0]]),
        (25, 6, [wood[0], wood[6], wood[4], wood[0]]),
        (26, 5, [wood[0], wood[5], wood[4], wood[2], wood[0]]),
        (27, 5, [steel[0], steel[5], steel[3], steel[0]]),
        (28, 5, [steel[0], steel[4], steel[2], steel[0]]),
        (29, 5, [steel[0], steel[0], steel[0], steel[0]]),
    ]
    for y, x_start, cols in front_leg_rows:
        for dx, col in enumerate(cols):
            px(img, x_start + dx, y, col)

    # 6. Curved forged-iron cradle & two blunt horizontal iron prongs (x=1..19, y=4..14)
    # Upper iron post socket & curved U-bar bridging underneath the leather sling
    hspan(img, 7, 13, 14, steel[0])
    for dx, col in enumerate([steel[0], steel[4], steel[5], steel[3], steel[2], steel[1], steel[0]]):
        px(img, 7 + dx, 13, col)
    for dx, col in enumerate(
        [steel[0], steel[3], steel[4], steel[5], steel[4], steel[3], steel[2], steel[1], steel[0]]
    ):
        px(img, 6 + dx, 12, col)

    # Left & right curved iron arms up to the blunt rounded prong caps
    px(img, 5, 11, steel[0])
    px(img, 6, 11, steel[3])
    px(img, 7, 11, steel[4])
    px(img, 13, 11, steel[2])
    px(img, 14, 11, steel[2])
    px(img, 15, 11, steel[0])

    px(img, 3, 10, steel[0])
    px(img, 4, 10, steel[0])
    px(img, 5, 10, steel[3])
    px(img, 15, 10, steel[2])
    px(img, 16, 10, steel[0])
    px(img, 17, 10, steel[0])

    px(img, 2, 9, steel[0])
    px(img, 3, 9, steel[3])
    px(img, 4, 9, steel[4])
    px(img, 16, 9, steel[2])
    px(img, 17, 9, steel[1])
    px(img, 18, 9, steel[0])

    # Left blunt iron prong end (x=1..3, y=4..8)
    hspan(img, 2, 3, 4, steel[0])
    px(img, 1, 5, steel[0])
    px(img, 2, 5, steel[6])
    px(img, 3, 5, steel[5])
    px(img, 1, 6, steel[0])
    px(img, 2, 6, steel[5])
    px(img, 3, 6, steel[4])
    px(img, 1, 7, steel[0])
    px(img, 2, 7, steel[3])
    px(img, 3, 7, steel[2])
    hspan(img, 1, 2, 8, steel[0])
    px(img, 3, 8, steel[1])

    # Right blunt iron prong end (x=17..19, y=4..8)
    hspan(img, 17, 18, 4, steel[0])
    px(img, 17, 5, steel[4])
    px(img, 18, 5, steel[5])
    px(img, 19, 5, steel[0])
    px(img, 17, 6, steel[3])
    px(img, 18, 6, steel[4])
    px(img, 19, 6, steel[0])
    px(img, 17, 7, steel[2])
    px(img, 18, 7, steel[1])
    px(img, 19, 7, steel[0])
    px(img, 17, 8, steel[1])
    hspan(img, 18, 19, 8, steel[0])

    # 7. Deep brown leather sling spanning the two blunt prongs (x=4..16, y=3..11)
    # 3/4 top-down concave saddle/hammock plane with deeper forward-facing front dip
    hspan(img, 4, 7, 3, leather[0])
    hspan(img, 13, 16, 3, leather[0])

    # y=4: back rim & cuff tops
    hspan(img, 4, 5, 4, leather[5])
    hspan(img, 6, 7, 4, leather[4])
    hspan(img, 8, 12, 4, leather[0])
    hspan(img, 13, 16, 4, leather[4])

    # y=5: concave interior starts (left shadowed by left bolster, right lit by top-left light)
    px(img, 4, 5, leather[4])
    px(img, 5, 5, leather[5])
    hspan(img, 6, 7, 5, leather[1])
    hspan(img, 8, 15, 5, leather[4])
    px(img, 16, 5, leather[3])

    # y=6: cuff steel rivets + deep concave leather bowl
    px(img, 4, 6, steel[5])
    px(img, 5, 6, leather[3])
    hspan(img, 6, 8, 6, leather[1])
    hspan(img, 9, 10, 6, leather[2])
    hspan(img, 11, 12, 6, leather[3])
    hspan(img, 13, 14, 6, leather[5])
    px(img, 15, 6, leather[3])
    px(img, 16, 6, steel[4])

    # y=7: middle of hoof-rest bowl + outer front strap beginning to dip
    px(img, 4, 7, leather[3])
    px(img, 5, 7, leather[4])
    hspan(img, 6, 7, 7, leather[1])
    hspan(img, 8, 9, 7, leather[2])
    hspan(img, 10, 11, 7, leather[3])
    hspan(img, 12, 14, 7, leather[4])
    px(img, 15, 7, leather[3])
    px(img, 16, 7, leather[2])

    # y=8: cuff bottom outlines + lower bowl + dipping front lip
    px(img, 4, 8, leather[0])
    px(img, 5, 8, leather[2])
    px(img, 6, 8, leather[5])
    hspan(img, 7, 8, 8, leather[2])
    hspan(img, 9, 11, 8, leather[3])
    hspan(img, 12, 14, 8, leather[4])
    px(img, 15, 8, leather[2])
    px(img, 16, 8, leather[0])

    # y=9: forward-facing dip of rolled front leather rim
    px(img, 5, 9, leather[0])
    px(img, 6, 9, leather[3])
    hspan(img, 7, 8, 9, leather[5])
    hspan(img, 9, 11, 9, leather[2])
    hspan(img, 12, 13, 9, leather[4])
    px(img, 14, 9, leather[2])
    px(img, 15, 9, leather[0])

    # y=10: deepest front lip highlight
    px(img, 6, 10, leather[0])
    hspan(img, 7, 8, 10, leather[3])
    hspan(img, 9, 10, 10, leather[5])
    px(img, 11, 10, leather[4])
    hspan(img, 12, 13, 10, leather[2])
    px(img, 14, 10, leather[0])

    # y=11: bottom outline of forward leather dip resting above steel cradle bar
    hspan(img, 7, 13, 11, leather[0])

    # 8. Iron horseshoe lying flat beside the base (x=20..30, y=22..28)
    hspan(img, 22, 28, 22, steel[0])
    # y=23: flat forged toe arch
    px(img, 21, 23, steel[0])
    px(img, 22, 23, steel[6])
    hspan(img, 23, 25, 23, steel[5])
    hspan(img, 26, 27, 23, steel[4])
    px(img, 28, 23, steel[3])
    px(img, 29, 23, steel[0])
    # y=24: inner arch opening begins
    px(img, 20, 24, steel[0])
    px(img, 21, 24, steel[5])
    px(img, 22, 24, steel[4])
    px(img, 23, 24, steel[3])
    hspan(img, 24, 26, 24, steel[0])
    px(img, 27, 24, steel[3])
    px(img, 28, 24, steel[4])
    px(img, 29, 24, steel[2])
    px(img, 30, 24, steel[0])
    # y=25: left & right branches with nail fuller grooves, open center x=24..26
    for dx, col in enumerate([steel[0], steel[5], steel[1], steel[0]]):
        px(img, 20 + dx, 25, col)
    for dx, col in enumerate([steel[0], steel[1], steel[3], steel[0]]):
        px(img, 27 + dx, 25, col)
    # y=26
    for dx, col in enumerate([steel[0], steel[4], steel[3], steel[0]]):
        px(img, 20 + dx, 26, col)
    for dx, col in enumerate([steel[0], steel[3], steel[2], steel[0]]):
        px(img, 27 + dx, 26, col)
    # y=27: heel tips
    for dx, col in enumerate([steel[0], steel[4], steel[2], steel[0]]):
        px(img, 20 + dx, 27, col)
    for dx, col in enumerate([steel[0], steel[2], steel[1], steel[0]]):
        px(img, 27 + dx, 27, col)
    # y=28: heel bottom outlines
    hspan(img, 21, 22, 28, steel[0])
    hspan(img, 28, 29, 28, steel[0])

    return img


def draw_iron_barrel_chair():
    """
    32x32 strict 3/4 top-down iron barrel chair:
    Cut from a cylindrical dark iron barrel with pressed horizontal ribs and rolled
    metal rims: the continuous curved rear half stands as a semi-cylindrical backrest
    with a gently flared 3-scallop top rim (no separated finger-like gaps), the front
    is cut low to hold a plump round tufted tan seat cushion inside, supported on
    four short sturdy iron legs.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    iron = RAMPS["kuro"]
    tan = RAMPS["cedar"]
    shadow = RAMPS["pavement"]

    # 1. Opaque elliptical ground contact shadow under barrel & short legs
    for y in range(26, 31):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.2
            ny = (y - 28.0) / 2.5
            d = nx * nx + ny * ny
            if d <= 1.0:
                px(img, x, y, shadow[0] if d <= 0.55 else shadow[1])

    # 2. Short rear iron legs peeking at back-left and back-right (3/4 ground depth y=26)
    # Rear-left leg (x=4..6, y=23..26)
    for y in (23, 24, 25):
        px(img, 4, y, iron[0])
        px(img, 5, y, iron[4])
        px(img, 6, y, iron[2])
    hspan(img, 4, 6, 26, iron[0])

    # Rear-right leg (x=25..27, y=23..26)
    for y in (23, 24, 25):
        px(img, 25, y, iron[2])
        px(img, 26, y, iron[1])
        px(img, 27, y, iron[0])
    hspan(img, 25, 27, 26, iron[0])

    # 3. Continuous curved half-barrel backrest with gently flared 3-scallop rolled rim
    # Smooth connected 3-arch top profile (x=4..27): zero separated finger slots
    y_top = {
        4: 7,
        5: 5,
        6: 4,
        7: 4,
        8: 4,
        9: 4,
        10: 5,
        11: 4,
        12: 3,
        13: 3,
        14: 2,
        15: 2,
        16: 2,
        17: 2,
        18: 3,
        19: 3,
        20: 4,
        21: 5,
        22: 4,
        23: 4,
        24: 4,
        25: 4,
        26: 5,
        27: 7,
    }

    # Fill concave interior backrest wall (x=6..25, down to y=15)
    for x in range(6, 26):
        yt = y_top[x]
        px(img, x, yt, iron[0])
        px(img, x, yt + 1, iron[6] if x <= 17 else iron[5])
        px(img, x, yt + 2, iron[2])

        # Concave cylinder shading: inner left faces away from top-left light, inner right faces into it
        if x <= 8:
            wall_col = iron[1]
        elif x <= 11:
            wall_col = iron[2]
        elif x <= 14:
            wall_col = iron[3]
        elif x <= 20:
            wall_col = iron[4]
        elif x <= 23:
            wall_col = iron[3]
        else:
            wall_col = iron[2]

        for y in range(yt + 3, 16):
            px(img, x, y, wall_col)

    # Interior horizontal pressed barrel rib following the concave back curve
    for x in range(7, 25):
        if 13 <= x <= 18:
            yr = 8
        elif 9 <= x <= 22:
            yr = 9
        else:
            yr = 10
        px(img, x, yr, iron[1])
        px(img, x, yr + 1, iron[3] if x <= 12 else (iron[5] if x <= 22 else iron[4]))

    # Subtle vertical panel seams below the two scallop dips showing the 3 connected flared strips
    for y in range(7, 10):
        px(img, 10, y, iron[1])
        px(img, 11, y, iron[3])
        px(img, 21, y, iron[1])
        px(img, 20, y, iron[5])
    for y in range(10, 13):
        px(img, 11, y, iron[1])
        px(img, 12, y, iron[4])
        px(img, 20, y, iron[1])
        px(img, 19, y, iron[5])

    # Flared upper outer wings & sweeping side armrests (x=4..7 left, x=24..27 right)
    # Left outer flare & rolled cut armrest edge
    vspan(img, 4, 7, 9, iron[0])
    vspan(img, 5, 5, 6, iron[0])
    vspan(img, 5, 7, 9, iron[5])
    vspan(img, 6, 6, 9, iron[6])
    for y in range(10, 17):
        px(img, 5, y, iron[0])
        px(img, 6, y, iron[5] if y <= 13 else iron[4])
        px(img, 7, y, iron[6])

    # Right outer flare & rolled cut armrest edge
    vspan(img, 27, 7, 9, iron[0])
    vspan(img, 26, 5, 6, iron[0])
    vspan(img, 26, 7, 9, iron[2])
    vspan(img, 25, 6, 9, iron[5])
    for y in range(10, 17):
        px(img, 24, y, iron[5] if y <= 13 else iron[4])
        px(img, 25, y, iron[1])
        px(img, 26, y, iron[0])

    # 4. Plump round tan seat cushion inside the cut barrel (x=8..23, y=11..19)
    hspan(img, 12, 19, 11, tan[0])

    hspan(img, 9, 11, 12, tan[0])
    hspan(img, 12, 16, 12, tan[4])
    hspan(img, 17, 19, 12, tan[3])
    hspan(img, 20, 22, 12, tan[0])

    px(img, 8, 13, tan[0])
    px(img, 9, 13, tan[4])
    hspan(img, 10, 15, 13, tan[5])
    hspan(img, 16, 19, 13, tan[4])
    hspan(img, 20, 22, 13, tan[3])
    px(img, 23, 13, tan[0])

    px(img, 8, 14, tan[4])
    hspan(img, 9, 10, 14, tan[5])
    hspan(img, 11, 14, 14, tan[6])
    hspan(img, 15, 18, 14, tan[5])
    hspan(img, 19, 21, 14, tan[4])
    hspan(img, 22, 23, 14, tan[3])

    px(img, 8, 15, tan[4])
    hspan(img, 9, 11, 15, tan[5])
    px(img, 12, 15, tan[2])  # Left upholstery button tuft
    px(img, 13, 15, tan[6])
    hspan(img, 14, 18, 15, tan[4])
    px(img, 19, 15, tan[2])  # Right upholstery button tuft
    px(img, 20, 15, tan[5])
    hspan(img, 21, 22, 15, tan[3])
    px(img, 23, 15, tan[2])

    hspan(img, 8, 10, 16, tan[4])
    hspan(img, 11, 16, 16, tan[5])
    hspan(img, 17, 20, 16, tan[4])
    hspan(img, 21, 23, 16, tan[3])

    # Cushion front piping & rounded bolster above front cut lip
    hspan(img, 9, 10, 17, tan[4])
    hspan(img, 11, 17, 17, tan[5])
    hspan(img, 18, 21, 17, tan[3])
    px(img, 22, 17, tan[2])

    hspan(img, 11, 16, 18, tan[3])
    hspan(img, 17, 20, 18, tan[2])

    # 5. Low-cut front cylindrical barrel wall with rolled lip & corrugated barrel hoop
    y_rim = {
        5: 16,
        6: 16,
        7: 17,
        8: 17,
        9: 18,
        10: 18,
        11: 19,
        12: 19,
        13: 19,
        14: 20,
        15: 20,
        16: 20,
        17: 20,
        18: 19,
        19: 19,
        20: 19,
        21: 18,
        22: 18,
        23: 17,
        24: 17,
        25: 16,
        26: 16,
    }
    y_bot = {
        5: 23,
        6: 24,
        7: 24,
        8: 25,
        9: 25,
        10: 26,
        11: 26,
        12: 26,
        13: 27,
        14: 27,
        15: 27,
        16: 27,
        17: 27,
        18: 27,
        19: 26,
        20: 26,
        21: 26,
        22: 25,
        23: 25,
        24: 24,
        25: 24,
        26: 23,
    }

    # Outer vertical cylinder outlines
    vspan(img, 5, 16, 23, iron[0])
    vspan(img, 26, 16, 23, iron[0])

    for x in range(6, 26):
        yr = y_rim[x]
        yb = y_bot[x]

        # Cushion-to-rim tuck seam
        if 8 <= x <= 23:
            px(img, x, yr - 1, tan[0])

        # Rolled steel front cut rim
        if x <= 15:
            rim_col = iron[6]
        elif x <= 22:
            rim_col = iron[5]
        else:
            rim_col = iron[4]
        px(img, x, yr, rim_col)

        # Cylindrical horizontal lighting for outer front barrel drum (lit from top-left)
        if x <= 7:
            body_col, rib_hi, chime_col = iron[3], iron[4], iron[3]
        elif x <= 12:
            body_col, rib_hi, chime_col = iron[4], iron[5], iron[4]
        elif x <= 16:
            body_col, rib_hi, chime_col = iron[3], iron[4], iron[3]
        elif x <= 20:
            body_col, rib_hi, chime_col = iron[2], iron[3], iron[2]
        else:
            body_col, rib_hi, chime_col = iron[1], iron[2], iron[1]

        for y in range(yr + 1, yb):
            px(img, x, y, body_col)

        # Pressed horizontal barrel rolling hoop/rib across the front face
        y_hoop = yr + 3
        if y_hoop < yb - 1:
            px(img, x, y_hoop, rib_hi)
            px(img, x, y_hoop + 1, iron[1] if x <= 19 else iron[0])

        # Bottom barrel chime & bottom outline
        px(img, x, yb - 1, chime_col)
        px(img, x, yb, iron[0])

    # Subtle structural rivets near lower chime above front legs
    px(img, 8, 22, iron[6])
    px(img, 23, 22, iron[4])

    # 6. Short splayed front iron legs bolted under the bottom barrel chime
    # Front-left leg (x=6..9, y=25..30)
    front_left_leg = [
        (25, 7, [iron[0], iron[5], iron[3], iron[0]]),
        (26, 7, [iron[0], iron[5], iron[2], iron[0]]),
        (27, 6, [iron[0], iron[5], iron[3], iron[0]]),
        (28, 6, [iron[0], iron[5], iron[2], iron[0]]),
        (29, 6, [iron[0], iron[4], iron[2], iron[0]]),
        (30, 6, [iron[0], iron[0], iron[0], iron[0]]),
    ]
    for y, x_start, cols in front_left_leg:
        for dx, col in enumerate(cols):
            px(img, x_start + dx, y, col)

    # Front-right leg (x=22..25, y=25..30)
    front_right_leg = [
        (25, 21, [iron[0], iron[3], iron[1], iron[0]]),
        (26, 21, [iron[0], iron[3], iron[1], iron[0]]),
        (27, 22, [iron[0], iron[3], iron[1], iron[0]]),
        (28, 22, [iron[0], iron[3], iron[1], iron[0]]),
        (29, 22, [iron[0], iron[2], iron[1], iron[0]]),
        (30, 22, [iron[0], iron[0], iron[0], iron[0]]),
    ]
    for y, x_start, cols in front_right_leg:
        for dx, col in enumerate(cols):
            px(img, x_start + dx, y, col)

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python draw_sprites.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-farriers-knee-cradle": draw_farriers_knee_cradle(),
        "fa-iron-barrel-chair": draw_iron_barrel_chair(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, expected_size=(32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()