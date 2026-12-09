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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGBS = {hex_to_rgba(c)[:3] for cols in PALETTE_RAW.values() for c in cols}


def set_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_image(img, sprite_id):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: Off-palette color {(r, g, b)} at ({x}, {y})")


def draw_pretzel_knot(img, ox, oy, variant=0):
    """
    Draws compact, unambiguous twisted pretzel knots at varied angles.
    Avoids symmetric eye-mouth layouts so none read like a face.
    Uses floorwood + cha + white salt flecks.
    """
    fw = PAL["floorwood"]
    ch = PAL["cha"]
    salt = PAL["white"][6]
    sh = PAL["asphalt"][1]

    # Templates: 's'=contact shadow, 'o'=dark outline, 'd'=dark bake,
    # 'm'=mid golden brown, 'l'=light crust, 'w'=salt crystal
    templates = [
        # Variant 0: Tilted SE twisted figure-8 / crossed-arm knot (7x6)
        [
            " .ooo. ",
            "omllmo.",
            "odmmdlo",
            ".omlmdo",
            "omd.dmo",
            "soooos.",
        ],
        # Variant 1: Horizontal braided twist knot (8x5)
        [
            " .oo.oo.",
            "omlmodmo",
            "odmlwmlo",
            ".oodmoo.",
            " .ssss. ",
        ],
        # Variant 2: Angled SW compact pretzel twist (7x6)
        [
            " .oooo.",
            ".omllmo",
            "omlwmdo",
            "odmdmo.",
            ".omdo. ",
            " .sss. ",
        ],
        # Variant 3: Vertical-diagonal twisted knot (6x7)
        [
            " .oo. ",
            "omlmo.",
            "odmdo.",
            ".omlmo",
            "omwmdo",
            ".oooo.",
            " .sss.",
        ],
        # Variant 4: Small flat overlap knot (6x5)
        [
            ".oooo.",
            "omlwmo",
            "odmmdo",
            ".oodo.",
            " .sss.",
        ],
    ]

    cmap = {
        "s": sh,
        "o": fw[0],
        "d": fw[1],
        "m": fw[3],
        "l": fw[4],
        "w": salt,
    }

    grid = templates[variant % len(templates)]
    for dy, row in enumerate(grid):
        for dx, c in enumerate(row):
            if c in cmap:
                # Only draw shadow if pixel is currently transparent or shadow
                cur = img.getpixel((ox + dx, oy + dy)) if (0 <= ox + dx < img.width and 0 <= oy + dy < img.height) else (0, 0, 0, 0)
                if c == "s" and cur[3] == 255:
                    continue
                set_px(img, ox + dx, oy + dy, cmap[c])

    # Extra crisp golden highlight on top-left curve
    if variant in (0, 2, 3):
        set_px(img, ox + 2, oy + 1, ch[6])


def build_spilled_pretzel_sack():
    """
    fa-spilled-pretzel-sack (32x32):
    Tipped-over cloth flour/grain sack on the upper-left / center-left,
    mouth open toward the bottom-right, spilling many small twisted pretzel
    knots in a wide fan across the floor at different angles.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    cr = PAL["cream"]
    st = PAL["stone"]
    ch = PAL["cha"]
    fw = PAL["floorwood"]
    wh = PAL["white"]
    sh_dark = PAL["pavement"][0]
    sh_mid = PAL["pavement"][1]

    # 1. Soft opaque contact shadow under the tipped sack and spilled pretzel fan
    d.ellipse([2, 11, 21, 23], fill=sh_mid)
    d.ellipse([3, 13, 19, 22], fill=sh_dark)
    d.ellipse([12, 16, 29, 29], fill=sh_mid)

    # 2. Flour / salt dust scatter on the floor around the sack mouth
    flour_dots = [
        (15, 22, wh[4]), (17, 23, cr[5]), (20, 17, wh[5]),
        (13, 25, cr[4]), (23, 28, cr[5]), (28, 22, wh[4]),
        (18, 27, wh[5]), (26, 17, cr[4]),
    ]
    for fx, fy, fcol in flour_dots:
        set_px(img, fx, fy, fcol)

    # 3. Tipped-over cloth sack body (3/4 top-down, lying diagonally from top-left to center)
    # Tied bottom corners / ears on top-left
    sack_outline = cr[0]
    # Main sack silhouette polygon
    sack_poly = [
        (3, 8), (6, 5), (12, 5), (17, 8), (19, 12),
        (18, 18), (13, 20), (7, 19), (3, 15), (2, 11)
    ]
    d.polygon(sack_poly, fill=cr[3], outline=sack_outline)

    # Cinched corner ears at back-left of sack (2,7)-(5,5)
    set_px(img, 2, 7, sack_outline)
    set_px(img, 3, 6, sack_outline)
    set_px(img, 4, 5, sack_outline)
    set_px(img, 3, 7, cr[4])
    set_px(img, 4, 6, cr[5])
    set_px(img, 2, 15, sack_outline)
    set_px(img, 3, 16, sack_outline)
    set_px(img, 3, 15, cr[2])

    # Top plane of the sack (clearly visible 3/4 top face, lit from top-left)
    top_plane = [
        (5, 6), (12, 6), (16, 9), (15, 13), (9, 13), (4, 10)
    ]
    d.polygon(top_plane, fill=cr[5])

    # Brightest highlight ridge & cloth weave folds on top-left
    d.line([(6, 7), (11, 7)], fill=cr[6])
    d.line([(5, 8), (13, 8)], fill=cr[5])
    d.line([(5, 9), (10, 9)], fill=cr[6])
    # Diagonal cloth crease shadows across top & front face
    d.line([(8, 7), (6, 12)], fill=cr[4])
    d.line([(12, 8), (10, 14)], fill=cr[4])
    d.line([(7, 13), (5, 17)], fill=cr[2])
    d.line([(11, 14), (9, 18)], fill=cr[2])

    # Lower-left / front-bottom face of sack showing 3/4 depth & volume
    front_shade = [
        (4, 12), (9, 14), (13, 15), (12, 19), (7, 18), (4, 15)
    ]
    d.polygon(front_shade, fill=cr[2])
    d.line([(5, 17), (11, 19)], fill=cr[1])
    d.line([(4, 15), (7, 18)], fill=cr[1])

    # Decorative woven red/brown grain stripe on sack cloth
    rp = PAL["brick"]
    set_px(img, 8, 9, rp[4])
    set_px(img, 9, 10, rp[4])
    set_px(img, 10, 11, rp[3])
    set_px(img, 9, 13, rp[2])
    set_px(img, 8, 15, rp[2])

    # 4. Rolled cloth cuff & dark open mouth facing bottom-right
    # Dark interior hollow of tipped sack
    mouth_interior = [
        (14, 10), (18, 11), (19, 16), (15, 19), (13, 16)
    ]
    d.polygon(mouth_interior, fill=ch[1], outline=sack_outline)
    d.polygon([(14, 12), (17, 12), (17, 16), (14, 17)], fill=ch[0])

    # Rolled burlap/linen cuff rim arching over the top & left of the opening
    cuff_pixels = [
        (13, 8, sack_outline), (14, 8, sack_outline), (15, 8, sack_outline), (16, 9, sack_outline),
        (17, 9, sack_outline), (18, 10, sack_outline), (19, 11, sack_outline),
        (13, 9, cr[6]), (14, 9, cr[6]), (15, 9, cr[5]), (16, 10, cr[5]), (17, 10, cr[4]),
        (12, 10, sack_outline), (13, 10, cr[5]), (14, 10, cr[4]),
        (12, 11, sack_outline), (13, 11, cr[5]),
        (11, 12, sack_outline), (12, 12, cr[4]), (13, 12, sack_outline),
        (11, 13, sack_outline), (12, 13, cr[4]), (13, 13, sack_outline),
        (11, 14, sack_outline), (12, 14, cr[3]), (13, 14, sack_outline),
        (11, 15, sack_outline), (12, 15, cr[3]), (13, 15, cr[2]),
        (12, 16, sack_outline), (13, 16, cr[2]), (14, 17, sack_outline),
        (12, 17, sack_outline), (13, 17, cr[2]), (13, 18, cr[1]),
        (12, 18, sack_outline), (13, 19, sack_outline), (14, 19, sack_outline),
    ]
    for cx, cy, col in cuff_pixels:
        set_px(img, cx, cy, col)

    # Loose hemp twine lying near cuff
    set_px(img, 10, 19, PAL["straw"][2])
    set_px(img, 10, 20, PAL["straw"][3])
    set_px(img, 9, 21, PAL["straw"][1])
    set_px(img, 11, 20, PAL["straw"][0])

    # 5. Pretzels emerging from inside the sack mouth + spilling out in a wide fan!
    # Inside mouth pile (partially tucked into the dark opening)
    draw_pretzel_knot(img, 14, 12, variant=4)
    # Darken the tucked top edge under the cuff shadow so it sits *inside* the mouth
    set_px(img, 15, 12, fw[1])
    set_px(img, 16, 12, fw[1])

    # Fan of scattered small twisted pretzel knots across the floor (varied angles & positions)
    # Upper branch of fan (right / upper-right)
    draw_pretzel_knot(img, 20, 10, variant=1)
    draw_pretzel_knot(img, 24, 14, variant=2)

    # Middle spill stream out of mouth
    draw_pretzel_knot(img, 16, 16, variant=0)
    draw_pretzel_knot(img, 22, 19, variant=3)

    # Lower branch of fan (bottom-center & bottom-right)
    draw_pretzel_knot(img, 12, 21, variant=1)
    draw_pretzel_knot(img, 18, 23, variant=2)
    draw_pretzel_knot(img, 24, 24, variant=4)

    # Tiny broken pretzel twist piece & coarse salt grains on floor for crisp detail
    set_px(img, 9, 23, fw[0])
    set_px(img, 10, 23, fw[4])
    set_px(img, 11, 23, fw[2])
    set_px(img, 10, 24, fw[0])

    set_px(img, 29, 19, fw[0])
    set_px(img, 28, 19, fw[3])
    set_px(img, 28, 20, fw[0])

    return img


def build_embers_foot_warmer():
    """
    fa-embers-foot-warmer (32x16):
    Reviewer feedback: "Draw a small square brass box with a pierced lid of many
    tiny holes glowing orange, on four short feet, a carrying handle folded on top."
    Strict 3/4 top-down perspective, centered nicely to fill most of the 32x16 canvas.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    yl = PAL["yellow"]     # Brass ramp: [0]=#4a3020 .. [5]=#f8eca0
    or_ = PAL["orange"]    # Glowing ember ramp: [0]=#4a2028 .. [5]=#f6cc7c
    rd = PAL["red"]        # Deep ember core accents
    st = PAL["steel"]      # Folded iron/dark-brass bail handle & rivets
    sh_dark = PAL["ink"][0]
    sh_mid = PAL["pavement"][0]

    # Box occupies x=6..25 (20px wide), y=1..14 (14px tall) -> fills 32x16 cleanly
    # Top plane: y=2..7 (6px tall -> ~43% of object height, right in 25-45% rule!)
    # Front face: y=8..12 (5px tall), plus 4 short corner/side feet extending to y=14.

    # 1. Soft contact shadow beneath the box and between the four feet
    d.rectangle([7, 13, 25, 14], fill=sh_mid)
    d.rectangle([9, 13, 23, 14], fill=sh_dark)
    set_px(img, 6, 13, sh_mid)
    set_px(img, 26, 13, sh_mid)

    # 2. Back-left & back-right short brass feet (peeking out at sides in 3/4 view)
    # Left rear foot peek (x=5..6, y=9..11)
    d.rectangle([5, 9, 6, 11], fill=yl[1], outline=yl[0])
    set_px(img, 5, 9, yl[2])
    # Right rear foot peek (x=25..26, y=9..11)
    d.rectangle([25, 9, 26, 11], fill=yl[0])
    set_px(img, 25, 10, yl[1])

    # 3. Main square brass box body (3/4 perspective trapezoidal top + vertical front face)
    # Top pierced lid trapezoid: back edge x=8..23 at y=2, front edge x=6..25 at y=7
    top_poly = [(8, 2), (23, 2), (25, 7), (6, 7)]
    d.polygon(top_poly, fill=yl[3], outline=yl[0])

    # Top lid bevel & top-left lighting
    d.line([(8, 2), (23, 2)], fill=yl[0])
    d.line([(8, 3), (22, 3)], fill=yl[4])
    set_px(img, 8, 3, yl[5])
    set_px(img, 9, 3, yl[5])
    d.line([(7, 4), (7, 6)], fill=yl[4])
    d.line([(24, 5), (24, 6)], fill=yl[2])

    # Inner recessed pierced plate on top plane (x=8..23, y=3..6)
    d.polygon([(9, 3), (22, 3), (23, 6), (8, 6)], fill=yl[2])
    d.line([(9, 3), (21, 3)], fill=yl[3])

    # Many tiny pierced holes across the brass lid glowing bright orange/yellow from live coals!
    # Row 1 of holes (y=4)
    hole_row_1 = [10, 12, 14, 16, 18, 20, 22]
    for idx, hx in enumerate(hole_row_1):
        glow = or_[5] if idx in (2, 3, 4) else or_[4]
        set_px(img, hx, 4, glow)
        # Warm brass rim catchlight next to hole
        if hx - 1 >= 9:
            set_px(img, hx - 1, 4, yl[3])

    # Row 2 of holes (y=5, staggered)
    hole_row_2 = [9, 11, 13, 15, 17, 19, 21, 23]
    for idx, hx in enumerate(hole_row_2):
        glow = or_[5] if idx in (2, 3, 4, 5) else or_[3]
        set_px(img, hx, 5, glow)

    # Row 3 of holes (y=6)
    hole_row_3 = [10, 12, 14, 16, 18, 20, 22]
    for idx, hx in enumerate(hole_row_3):
        glow = or_[4] if idx in (2, 3, 4) else rd[4]
        set_px(img, hx, 6, glow)

    # Subtle warm heat reflection on center lid bridges between glowing holes
    for hx in (13, 15, 17, 19):
        set_px(img, hx, 4, or_[3])
    for hx in (14, 16, 18):
        set_px(img, hx, 5, yl[4])

    # Front lip / lid molding overhang at y=7
    d.line([(6, 7), (25, 7)], fill=yl[4])
    set_px(img, 6, 7, yl[0])
    set_px(img, 7, 7, yl[5])
    set_px(img, 8, 7, yl[5])
    set_px(img, 24, 7, yl[2])
    set_px(img, 25, 7, yl[0])

    # 4. Front face of brass box (x=6..25, y=8..12) showing solid metallic depth & coal drawer seam
    d.rectangle([6, 8, 25, 12], fill=yl[2], outline=yl[0])
    # Top shadow under lid lip (y=8)
    d.line([(7, 8), (24, 8)], fill=yl[1])
    # Left lit vertical corner bevel, right shaded corner bevel
    d.line([(7, 8), (7, 11)], fill=yl[4])
    d.line([(8, 9), (8, 11)], fill=yl[3])
    d.line([(23, 9), (23, 11)], fill=yl[1])
    d.line([(24, 8), (24, 11)], fill=yl[1])

    # Recessed front panel / ember tray door with tiny draft vent pinholes glowing faintly
    d.rectangle([9, 9, 22, 11], fill=yl[2])
    d.line([(9, 9), (21, 9)], fill=yl[3])
    d.line([(9, 11), (22, 11)], fill=yl[1])

    # Small brass latch knob in center of front ember door + 3 tiny front draft holes glowing orange
    set_px(img, 15, 10, yl[5])
    set_px(img, 16, 10, yl[0])
    for vx in (11, 13, 19, 21):
        set_px(img, vx, 10, or_[4] if vx in (13, 19) else or_[2])

    # 5. Four short sturdy brass feet (two prominent front corner feet + the two rear side feet already drawn)
    # Front-left short foot (x=6..9, y=12..14)
    d.rectangle([6, 12, 9, 14], fill=yl[2], outline=yl[0])
    set_px(img, 7, 12, yl[4])
    set_px(img, 7, 13, yl[3])
    set_px(img, 8, 13, yl[2])

    # Front-right short foot (x=22..25, y=12..14)
    d.rectangle([22, 12, 25, 14], fill=yl[1], outline=yl[0])
    set_px(img, 23, 12, yl[3])
    set_px(img, 23, 13, yl[2])
    set_px(img, 24, 13, yl[1])

    # Clean bottom edge of box between the front feet
    d.line([(10, 12), (21, 12)], fill=yl[0])

    # 6. Carrying handle folded flat across the top lid (hinged at left & right side lugs, resting back)
    # Side hinge lugs at (7, 4..5) and (24, 4..5)
    set_px(img, 6, 4, st[0])
    set_px(img, 7, 4, st[4])
    set_px(img, 7, 5, st[1])

    set_px(img, 25, 4, st[0])
    set_px(img, 24, 4, st[3])
    set_px(img, 24, 5, st[1])

    # Folded wire/strap bail resting toward the rear-top of the lid (y=1..3) so glowing holes stay clearly visible
    # Left arm folding back from (7,4) -> (9,2)
    set_px(img, 8, 3, st[4])
    set_px(img, 8, 2, st[0])
    set_px(img, 9, 2, st[4])
    # Horizontal grip bar folded across back of lid (x=10..21, y=1..2)
    d.line([(10, 1), (21, 1)], fill=st[0])
    d.line([(10, 2), (21, 2)], fill=st[4])
    # Wooden/turned grip sleeve in center of folded handle (x=13..18, y=1..2)
    wd = PAL["darkwood"]
    d.line([(13, 1), (18, 1)], fill=wd[0])
    d.line([(13, 2), (18, 2)], fill=wd[4])
    set_px(img, 14, 2, wd[5])
    set_px(img, 15, 2, wd[5])
    set_px(img, 18, 2, wd[2])
    # Right arm folding down to right lug (22,2) -> (24,4)
    set_px(img, 22, 2, st[3])
    set_px(img, 23, 2, st[0])
    set_px(img, 23, 3, st[2])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-spilled-pretzel-sack": (build_spilled_pretzel_sack(), (32, 32)),
        "fa-embers-foot-warmer": (build_embers_foot_warmer(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: Image mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()