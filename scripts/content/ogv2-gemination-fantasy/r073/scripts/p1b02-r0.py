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
ALLOWED_RGB = {c[:3] for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_rivet_seat_sled():
    """48x32: Oxblood leather chair sitting low between two blunt iron runners,
    brass rivets around its square back, and an open footwell at the front."""
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    steel = PAL["steel"]
    maple = PAL["maple"]
    yellow = PAL["yellow"]
    dwood = PAL["darkwood"]

    # 1. Soft opaque contact shadows under runners and low-slung chassis
    hline(img, 4, 9, 30, ink[1])
    hline(img, 5, 8, 30, ink[0])
    hline(img, 38, 43, 30, ink[1])
    hline(img, 39, 42, 30, ink[0])
    draw.rectangle([13, 28, 34, 29], fill=ink[0])
    hline(img, 15, 32, 30, ink[1])
    hline(img, 18, 29, 30, ink[0])
    draw.rectangle([10, 25, 12, 26], fill=ink[1])
    draw.rectangle([35, 25, 37, 26], fill=ink[1])

    # 2. Forged iron drop-struts slinging the low chair between the high runners
    for sy in (10, 21):
        draw.rectangle([9, sy, 38, sy + 4], fill=steel[1], outline=steel[0])
        hline(img, 10, 37, sy + 1, steel[3])
        hline(img, 10, 22, sy + 2, steel[2])
        # Strut rivets
        px(img, 11, sy + 1, steel[5])
        px(img, 11, sy + 2, steel[0])
        px(img, 36, sy + 1, steel[4])
        px(img, 36, sy + 2, steel[0])

    # 3. Two heavy blunt iron runners (left: x=3..9, right: x=38..44)
    def draw_runner(x0, is_right):
        # Outer iron silhouette with slightly rounded blunt heel & heavy blunt toe
        hline(img, x0 + 1, x0 + 5, 4, steel[0])
        draw.rectangle([x0, 5, x0 + 6, 28], fill=steel[2], outline=steel[0])
        hline(img, x0 + 1, x0 + 5, 29, steel[0])

        # Long top runner skid plane (y=5..19), lit from top-left
        c_hi = steel[4] if is_right else steel[5]
        c_mid1 = steel[3] if is_right else steel[4]
        c_mid2 = steel[2] if is_right else steel[3]
        c_sh = steel[1] if is_right else steel[2]

        vline(img, x0 + 1, 5, 18, c_hi)
        vline(img, x0 + 2, 5, 18, c_mid1)
        vline(img, x0 + 3, 5, 18, c_mid1)
        vline(img, x0 + 4, 5, 18, c_mid2)
        vline(img, x0 + 5, 5, 18, c_sh)

        # Countersunk iron skid bolts on top runner deck
        for by in (8, 15):
            px(img, x0 + 3, by, steel[1])
            px(img, x0 + 3, by + 1, c_hi)

        # Crease where runner curves upward into blunt front prow
        hline(img, x0 + 1, x0 + 5, 19, steel[1])

        # Upturned thick blunt iron nose top brow (y=20..22) catching bright light
        hline(img, x0 + 1, x0 + 4, 20, steel[6] if not is_right else steel[5])
        px(img, x0 + 5, 20, c_mid1)
        hline(img, x0 + 1, x0 + 4, 21, steel[5] if not is_right else steel[4])
        px(img, x0 + 5, 21, c_mid2)
        hline(img, x0 + 1, x0 + 5, 22, c_mid1)

        # Blunt vertical front bumper face of runner (y=23..28)
        hline(img, x0 + 1, x0 + 5, 23, steel[3] if not is_right else steel[2])
        draw.rectangle([x0 + 1, 24, x0 + 5, 26], fill=steel[2] if not is_right else steel[1])
        draw.rectangle([x0 + 1, 27, x0 + 5, 28], fill=steel[1])
        vline(img, x0 + 5, 24, 28, steel[1] if not is_right else steel[0])
        # Heavy nose rivet on blunt runner face
        px(img, x0 + 2, 25, steel[5] if not is_right else steel[4])
        px(img, x0 + 3, 25, steel[3])
        px(img, x0 + 3, 26, steel[0])

    draw_runner(3, is_right=False)
    draw_runner(38, is_right=True)

    # 4. Recessed front footwell (x=13..34, y=21..28), open across the front edge
    # Side sills/coaming framing the left & right of the footwell
    draw.rectangle([13, 21, 16, 27], fill=dwood[2], outline=dwood[0])
    hline(img, 14, 15, 22, dwood[4])
    hline(img, 14, 15, 23, dwood[3])
    hline(img, 14, 15, 26, dwood[1])

    draw.rectangle([31, 21, 34, 27], fill=dwood[1], outline=dwood[0])
    hline(img, 32, 33, 22, dwood[3])
    hline(img, 32, 33, 23, dwood[2])

    # Sunken horizontal floorboard pan (x=17..30, y=21..28) with NO front wall
    hline(img, 17, 30, 21, dwood[0])
    hline(img, 17, 30, 22, dwood[1])
    draw.rectangle([17, 23, 30, 26], fill=dwood[2])
    draw.rectangle([17, 23, 24, 26], fill=dwood[3])
    # Ribbed iron/wood floor grip slats inside footwell
    hline(img, 18, 25, 24, dwood[4])
    hline(img, 26, 29, 24, dwood[3])
    hline(img, 18, 29, 25, dwood[1])
    hline(img, 18, 24, 26, dwood[4])
    # Exposed thin front floorboard lip (visibly open at front between side sills)
    hline(img, 17, 30, 27, dwood[1])
    hline(img, 17, 22, 27, dwood[2])
    hline(img, 17, 30, 28, dwood[0])

    # 5. Low oxblood leather seat cushion (x=17..30, y=15..21)
    hline(img, 17, 30, 15, maple[1])
    draw.rectangle([17, 16, 30, 19], fill=maple[2])
    draw.rectangle([17, 16, 26, 18], fill=maple[3])
    hline(img, 18, 23, 17, maple[4])
    hline(img, 18, 24, 18, maple[4])
    # Subtle seat cushion center dimple
    px(img, 23, 17, maple[2])
    px(img, 24, 17, maple[2])
    # Front rolled lip of low seat
    hline(img, 17, 30, 19, maple[2])
    hline(img, 17, 30, 20, maple[1])
    hline(img, 17, 30, 21, maple[0])

    # 6. Square oxblood leather backrest (x=14..33, y=1..15)
    hline(img, 15, 32, 1, maple[0])
    draw.rectangle([14, 2, 33, 15], fill=maple[2], outline=maple[0])

    # Top thickness plane of square back (y=2..3)
    hline(img, 15, 26, 2, maple[4])
    hline(img, 27, 32, 2, maple[3])
    hline(img, 15, 23, 3, maple[3])
    hline(img, 24, 32, 3, maple[2])

    # Front perimeter rivet band shading
    vline(img, 15, 4, 14, maple[3])
    vline(img, 32, 4, 14, maple[1])
    vline(img, 31, 4, 14, maple[1])
    hline(img, 15, 32, 14, maple[1])

    # Inner tufted square cushion panel (x=18..29, y=7..13)
    draw.rectangle([18, 7, 29, 13], fill=maple[2], outline=maple[1])
    draw.rectangle([19, 8, 25, 11], fill=maple[3])
    hline(img, 19, 20, 8, maple[4])
    hline(img, 24, 25, 8, maple[4])
    # Deep leather diamond-tuft buttons
    for bx in (21, 26):
        px(img, bx, 10, maple[0])
        px(img, bx, 9, maple[1])
        px(img, bx + 1, 11, maple[3])

    # Brass rivets around the square back perimeter
    rivet_coords = [
        (16, 5), (19, 5), (22, 5), (25, 5), (28, 5), (31, 5),
        (16, 8), (16, 11), (16, 13),
        (31, 8), (31, 11), (31, 13),
    ]
    for rx, ry in rivet_coords:
        bright = yellow[5] if (rx <= 22 and ry == 5) else yellow[4]
        px(img, rx, ry, bright)
        px(img, rx, ry + 1, yellow[1])

    # 7. Low rolled oxblood leather armrests (left: x=13..16, right: x=31..34)
    # Left armrest
    draw.rectangle([13, 12, 16, 21], fill=maple[2], outline=maple[0])
    vline(img, 14, 13, 17, maple[4])
    vline(img, 15, 13, 17, maple[3])
    hline(img, 14, 15, 18, maple[1])
    hline(img, 14, 15, 20, maple[1])
    px(img, 14, 19, yellow[4])
    px(img, 15, 19, yellow[2])

    # Right armrest
    draw.rectangle([31, 12, 34, 21], fill=maple[1], outline=maple[0])
    vline(img, 32, 13, 17, maple[3])
    vline(img, 33, 13, 17, maple[2])
    hline(img, 32, 33, 18, maple[0])
    px(img, 32, 19, yellow[3])
    px(img, 33, 19, yellow[1])

    return img


def draw_copper_boot_bath():
    """32x32: Broad copper footbath following the outline of a work boot,
    water visible through the open ankle, and a squared toe projecting forward."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    copper = PAL["orange"]
    sole = PAL["wood"]
    brass = PAL["yellow"]
    water = PAL["glass"]

    # 1. Soft opaque contact shadow hugging boot sole outline
    hline(img, 4, 29, 29, ink[0])
    hline(img, 4, 11, 30, ink[1])
    hline(img, 5, 10, 30, ink[0])
    hline(img, 12, 15, 28, ink[0])
    hline(img, 16, 28, 30, ink[1])
    hline(img, 17, 27, 30, ink[0])

    # 2. Heavy work-boot sole flange with distinct heel block, arch notch & squared forefoot
    # Heel block (x=3..11, y=26..29)
    draw.rectangle([3, 26, 11, 29], fill=sole[2], outline=sole[0])
    hline(img, 4, 7, 27, sole[3])
    hline(img, 8, 10, 27, sole[2])
    hline(img, 4, 10, 28, sole[1])
    # Raised arch bridge (x=11..16, y=26..27)
    draw.rectangle([11, 26, 16, 27], fill=sole[1], outline=sole[0])
    hline(img, 12, 15, 26, sole[2])
    # Squared forefoot sole (x=16..29, y=26..29)
    draw.rectangle([16, 26, 29, 29], fill=sole[2], outline=sole[0])
    hline(img, 17, 24, 27, sole[3])
    hline(img, 25, 28, 27, sole[1])
    hline(img, 17, 28, 28, sole[1])
    # Work-boot welt stitch rivets along sole flange
    for wx in (5, 8, 11, 17, 20, 23, 26):
        px(img, wx, 26, brass[3])

    # 3. Forged copper pull-strap loop on upper back-left of ankle
    draw.rectangle([1, 5, 3, 9], fill=copper[3], outline=copper[0])
    px(img, 2, 6, copper[4])
    px(img, 2, 7, copper[0])
    px(img, 2, 8, copper[2])

    # 4. Copper boot body: broad ankle shaft (x=3..19) + projecting squared toe (x=18..29)
    # Ankle shaft front wall (x=3..19, y=10..26)
    draw.rectangle([3, 10, 19, 26], fill=copper[2], outline=copper[0])
    vline(img, 4, 11, 25, copper[3])
    for x in range(5, 8):
        vline(img, x, 11, 25, copper[4])
    for x in range(8, 13):
        vline(img, x, 11, 25, copper[3])
    for x in range(13, 17):
        vline(img, x, 11, 25, copper[2])
    vline(img, 17, 11, 25, copper[1])
    vline(img, 18, 11, 25, copper[1])
    hline(img, 4, 18, 25, copper[1])

    # Hammered copper specular glints on lit left shaft
    for gx, gy in ((6, 14), (6, 15), (5, 18), (6, 21)):
        px(img, gx, gy, copper[5])
    for dx, dy in ((10, 15), (12, 18), (9, 22)):
        px(img, dx, dy, copper[2])

    # Projecting squared toe box (x=18..29, y=11..26)
    # Strict orthogonal 3/4 top-down: broad flat squared top plane (y=11..18) above vertical front/end wall (y=19..26)
    draw.rectangle([18, 11, 29, 26], fill=copper[2], outline=copper[0])
    # Clean 1px corner bevel on top-right outline while keeping toe unmistakably squared
    px(img, 29, 11, TRANSPARENT)
    px(img, 28, 12, copper[0])

    # Broad top plane of vamp & squared toe (y=12..18, x=18..28)
    draw.rectangle([18, 12, 27, 18], fill=copper[3])
    hline(img, 19, 26, 12, copper[4])
    hline(img, 20, 25, 13, copper[5])
    hline(img, 19, 24, 14, copper[4])
    # Throat transition crease where ankle bends into horizontal vamp
    vline(img, 18, 12, 18, copper[2])
    px(img, 18, 12, copper[1])
    # Crisp horizontal corner highlight ridge at front of squared toe top deck (y=18)
    hline(img, 19, 27, 18, copper[4])
    hline(img, 20, 25, 18, copper[5])
    vline(img, 28, 13, 18, copper[2])

    # Vertical front wall of vamp & squared toe bumper (y=19..25, x=18..28)
    draw.rectangle([18, 19, 25, 24], fill=copper[2])
    hline(img, 19, 24, 19, copper[3])
    # Shaded right-end squared toe bumper face (x=26..28) for strong 3D boxy volume
    draw.rectangle([26, 19, 28, 25], fill=copper[1])
    vline(img, 26, 19, 23, copper[2])
    hline(img, 18, 28, 25, copper[1])

    # Riveted copper work-boot toe-cap seam across x=23
    vline(img, 23, 12, 25, copper[1])
    px(img, 23, 18, copper[3])
    for ry in (13, 16, 20, 23):
        px(img, 24, ry, copper[5] if ry < 19 else copper[4])

    # Curved copper heel-counter patch & rivets on lower-left boot heel
    heel_seam = [(4, 19), (5, 19), (6, 19), (7, 20), (8, 20), (9, 21), (10, 22), (11, 23), (11, 24), (11, 25)]
    for sx, sy in heel_seam:
        px(img, sx, sy, copper[1])
    for rx, ry in ((5, 20), (8, 21), (10, 24)):
        px(img, rx, ry, copper[4])

    # 5. Broad rolled copper ankle rim & visible bathwater (x=3..19, y=2..12)
    # Outer dark copper collar outline (rounded-square work-boot ankle opening)
    hline(img, 5, 17, 2, copper[0])
    hline(img, 4, 18, 3, copper[0])
    for y in range(4, 11):
        hline(img, 3, 19, y, copper[0])
    hline(img, 4, 18, 11, copper[0])
    hline(img, 5, 17, 12, copper[0])
    # Cast shadow under front rolled collar lip
    hline(img, 5, 17, 13, copper[1])

    # Rolled thick copper collar bevels
    hline(img, 5, 17, 3, copper[4])
    hline(img, 6, 13, 3, copper[5])
    vline(img, 4, 4, 10, copper[4])
    vline(img, 4, 5, 8, copper[5])
    vline(img, 18, 4, 10, copper[2])
    hline(img, 5, 17, 11, copper[3])
    hline(img, 13, 17, 11, copper[2])

    # Inner basin outline & concave copper back wall above waterline
    draw.rectangle([5, 4, 17, 10], fill=water[3])
    px(img, 5, 4, copper[1])
    px(img, 17, 4, copper[2])
    px(img, 5, 10, copper[2])
    px(img, 17, 10, copper[2])
    # Inner far copper wall visible at y=4
    hline(img, 6, 10, 4, copper[1])
    hline(img, 11, 16, 4, copper[2])
    hline(img, 13, 15, 4, copper[3])

    # Bathwater visible inside open ankle (x=5..17, y=5..10)
    hline(img, 5, 10, 5, water[1])
    hline(img, 11, 17, 5, water[2])
    vline(img, 5, 6, 9, water[1])
    vline(img, 6, 6, 9, water[2])
    draw.rectangle([7, 6, 12, 9], fill=water[3])
    draw.rectangle([13, 6, 17, 9], fill=water[4])
    hline(img, 6, 16, 10, water[4])
    hline(img, 6, 9, 10, water[3])

    # Crisp water surface ripples & meniscus highlights
    hline(img, 8, 15, 7, water[5])
    hline(img, 10, 12, 7, water[6])
    hline(img, 7, 11, 9, water[5])
    hline(img, 8, 9, 9, water[6])
    hline(img, 12, 15, 10, water[5])

    return img


def draw_pretzel_cake_tin():
    """32x16: Thick brass pretzel forming the raised handle of a squat black biscuit tin,
    its two open loops silhouetted above a broad oval lid."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)

    ink = PAL["ink"]
    kuro = PAL["kuro"]
    brass = PAL["yellow"]

    # 1. Soft opaque contact shadow on bottom row (y=15)
    hline(img, 7, 24, 15, ink[1])
    hline(img, 9, 22, 15, ink[0])

    # 2. Squat black biscuit tin cylindrical body (y=10..14, x=3..28)
    # Bottom oval base edge (y=14)
    hline(img, 7, 24, 14, kuro[0])

    # Lower body wall (y=13, x=4..27)
    hline(img, 4, 6, 13, kuro[0])
    hline(img, 7, 9, 13, kuro[3])
    hline(img, 10, 16, 13, kuro[2])
    hline(img, 17, 24, 13, kuro[1])
    hline(img, 25, 27, 13, kuro[0])

    # Mid body wall (y=12, x=3..28) with crisp metallic sheen on left
    px(img, 3, 12, kuro[0])
    hline(img, 4, 5, 12, kuro[2])
    hline(img, 6, 9, 12, kuro[3])
    hline(img, 7, 8, 12, kuro[4])
    hline(img, 10, 16, 12, kuro[2])
    hline(img, 17, 24, 12, kuro[1])
    hline(img, 25, 28, 12, kuro[0])

    # Upper body wall tucked beneath overhanging lid skirt (y=11, x=3..28)
    px(img, 3, 11, kuro[0])
    hline(img, 4, 6, 11, kuro[1])
    hline(img, 7, 9, 11, kuro[2])
    hline(img, 10, 16, 11, kuro[1])
    hline(img, 17, 28, 11, kuro[0])

    # 3. Broad black oval lid (y=6..10, x=2..29 - 28px wide)
    # Back outline at y=6 so rows y=0..5 stay completely clear for the pretzel loops
    hline(img, 7, 24, 6, kuro[0])

    # y=7 (x=4..27)
    hline(img, 4, 6, 7, kuro[0])
    hline(img, 7, 12, 7, kuro[3])
    hline(img, 8, 10, 7, kuro[4])
    hline(img, 13, 20, 7, kuro[2])
    hline(img, 21, 24, 7, kuro[1])
    hline(img, 25, 27, 7, kuro[0])

    # y=8 (x=2..29 - widest span of broad oval lid)
    hline(img, 2, 3, 8, kuro[0])
    hline(img, 4, 10, 8, kuro[4])
    hline(img, 6, 8, 8, kuro[5])
    hline(img, 11, 18, 8, kuro[3])
    hline(img, 19, 24, 8, kuro[2])
    hline(img, 25, 27, 8, kuro[1])
    hline(img, 28, 29, 8, kuro[0])

    # y=9 (x=2..29 - front bevel highlight of broad oval lid)
    px(img, 2, 9, kuro[0])
    hline(img, 3, 11, 9, kuro[4])
    hline(img, 5, 9, 9, kuro[5])
    hline(img, 12, 19, 9, kuro[3])
    hline(img, 20, 25, 9, kuro[2])
    hline(img, 26, 28, 9, kuro[1])
    px(img, 29, 9, kuro[0])

    # y=10 (x=3..28 - overhanging front skirt of oval lid)
    hline(img, 3, 4, 10, kuro[0])
    hline(img, 5, 12, 10, kuro[2])
    hline(img, 13, 21, 10, kuro[1])
    hline(img, 22, 28, 10, kuro[0])

    # Small brass front tin clasp at center of lid lip
    px(img, 15, 10, brass[4])
    px(img, 16, 10, brass[2])
    px(img, 15, 11, brass[2])
    px(img, 16, 11, brass[0])

    # Subtle contact shadow on lid top around the brass handle mounting posts
    hline(img, 10, 14, 8, kuro[1])
    hline(img, 17, 21, 8, kuro[1])

    # 4. Thick brass pretzel handle (x=7..24, y=0..8)
    # Two open 8-pixel loops (y=2..4) are completely silhouetted above the y=6 lid horizon
    pretzel_map = [
        "..00000....00000..",  # y=0
        ".0454320000344320.",  # y=1
        "0430...0430...0320",  # y=2 (3px left hole + 3px right hole)
        "0420...0340...0310",  # y=3 (3px left hole + 3px right hole)
        "0320..032320..0210",  # y=4 (2px left hole + 2px right hole)
        ".0330034213200220.",  # y=5 (bottom loop outlines & center twist above lid)
        "..02332100132210..",  # y=6 (pretzel lower curves meeting lid back rim)
        "...0320....0310...",  # y=7 (two brass handle feet anchored on lid)
        "....00......00....",  # y=8 (handle base collars on lid center)
    ]
    for dy, row in enumerate(pretzel_map):
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, 7 + dx, dy, brass[int(ch)])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-rivet-seat-sled", (48, 32), draw_rivet_seat_sled),
        ("fa-dwarven-copper-boot-bath", (32, 32), draw_copper_boot_bath),
        ("fa-dwarven-pretzel-cake-tin", (32, 16), draw_pretzel_cake_tin),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()