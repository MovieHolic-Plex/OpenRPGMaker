import os
import sys
from PIL import Image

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


def hex_to_rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


RGB_RAMPS = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {rgb for ramp in RGB_RAMPS.values() for rgb in ramp}


def c(ramp, idx):
    r, g, b = RGB_RAMPS[ramp][idx]
    return (r, g, b, 255)


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def row_pixels(img, x_start, y, colors):
    for i, col in enumerate(colors):
        if col is not None:
            px(img, x_start + i, y, col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_folded_guard_tabards():
    # 32x16: Neat 3-layer stack of folded ochre & crimson guard tabards in 3/4 view,
    # top tabard showing square neck opening, heraldic shield crest, leather waist belt
    # with buckle lying across, and two trimmed split panels draped down the front.
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow
    hline(img, 4, 6, 15, c("pavement", 0))
    hline(img, 7, 25, 15, c("ink", 0))
    hline(img, 26, 28, 15, c("pavement", 0))
    px(img, 3, 14, c("pavement", 0))
    hline(img, 28, 29, 14, c("pavement", 0))

    # 2. Layer 3 (Bottom folded ochre tabard, y=12..14)
    px(img, 2, 12, c("yellow", 0))
    hline(img, 3, 8, 12, c("yellow", 4))
    hline(img, 9, 19, 12, c("yellow", 3))
    hline(img, 20, 28, 12, c("yellow", 2))
    px(img, 29, 12, c("yellow", 0))

    px(img, 2, 13, c("yellow", 0))
    px(img, 3, 13, c("yellow", 3))
    hline(img, 4, 8, 13, c("yellow", 1))  # left U-fold inner crease
    hline(img, 9, 22, 13, c("yellow", 2))
    hline(img, 23, 27, 13, c("yellow", 1))  # right U-fold inner crease
    px(img, 28, 13, c("yellow", 1))
    px(img, 29, 13, c("yellow", 0))

    hline(img, 4, 27, 14, c("yellow", 0))

    # 3. Layer 2 (Middle folded crimson guard tabard, y=9..11)
    px(img, 2, 9, c("red", 0))
    hline(img, 3, 6, 9, c("red", 4))
    hline(img, 7, 19, 9, c("red", 3))
    hline(img, 20, 26, 9, c("red", 2))
    hline(img, 27, 28, 9, c("red", 1))
    px(img, 29, 9, c("red", 0))

    px(img, 2, 10, c("red", 0))
    px(img, 3, 10, c("red", 3))
    hline(img, 4, 8, 10, c("red", 1))  # left U-fold inner crease
    hline(img, 9, 22, 10, c("red", 2))
    hline(img, 23, 27, 10, c("red", 0))  # right U-fold inner crease
    px(img, 28, 10, c("red", 1))
    px(img, 29, 10, c("red", 0))

    hline(img, 3, 28, 11, c("red", 0))  # scalloped seam between middle & bottom folds

    # 4. Layer 1 Front Fold (Top folded ochre tabard front edge, y=6..8)
    px(img, 2, 6, c("yellow", 0))
    hline(img, 3, 10, 6, c("yellow", 5))
    hline(img, 11, 22, 6, c("yellow", 4))
    hline(img, 23, 27, 6, c("yellow", 3))
    px(img, 28, 6, c("yellow", 2))
    px(img, 29, 6, c("yellow", 0))

    px(img, 2, 7, c("yellow", 0))
    px(img, 3, 7, c("yellow", 4))
    hline(img, 4, 8, 7, c("yellow", 2))  # left U-fold inner crease
    hline(img, 9, 22, 7, c("yellow", 3))
    hline(img, 23, 27, 7, c("yellow", 1))  # right U-fold inner crease
    px(img, 28, 7, c("yellow", 2))
    px(img, 29, 7, c("yellow", 0))

    hline(img, 3, 28, 8, c("yellow", 0))  # scalloped seam between top & middle folds
    hline(img, 4, 10, 8, c("yellow", 1))
    hline(img, 21, 26, 8, c("yellow", 1))

    # 5. Top Plane of Upper Tabard (3/4 top surface, y=0..5, ~36% of height)
    hline(img, 5, 26, 0, c("yellow", 0))

    # y=1
    px(img, 4, 1, c("yellow", 0))
    hline(img, 5, 11, 1, c("yellow", 5))
    hline(img, 12, 23, 1, c("yellow", 4))
    hline(img, 24, 26, 1, c("yellow", 3))
    px(img, 27, 1, c("yellow", 0))

    # y=2
    px(img, 3, 2, c("yellow", 0))
    hline(img, 4, 7, 2, c("yellow", 5))
    hline(img, 8, 22, 2, c("yellow", 4))
    hline(img, 23, 26, 2, c("yellow", 3))
    px(img, 27, 2, c("yellow", 2))
    px(img, 28, 2, c("yellow", 0))

    # y=3..5
    for y in range(3, 6):
        px(img, 2, y, c("yellow", 0))
        hline(img, 3, 5, y, c("yellow", 5))
        hline(img, 6, 21, y, c("yellow", 4))
        hline(img, 22, 26, y, c("yellow", 3))
        hline(img, 27, 28, y, c("yellow", 2))
        px(img, 29, y, c("yellow", 0))

    # Soft cloth fold crease on right shoulder of top plane
    px(img, 22, 2, c("yellow", 5))
    px(img, 23, 2, c("yellow", 2))
    px(img, 23, 3, c("yellow", 5))
    px(img, 24, 3, c("yellow", 2))
    px(img, 24, 4, c("yellow", 3))
    px(img, 25, 4, c("yellow", 2))

    # Square neck opening at back-center of top tabard (x=12..19, y=0..3)
    hline(img, 13, 18, 0, c("yellow", 0))
    vline(img, 12, 1, 3, c("red", 3))
    vline(img, 19, 1, 3, c("red", 1))
    rect(img, 13, 1, 15, 2, c("red", 0))
    rect(img, 16, 1, 18, 2, c("ink", 0))
    hline(img, 12, 15, 3, c("red", 3))
    hline(img, 16, 18, 3, c("red", 2))
    px(img, 19, 3, c("red", 1))

    # Small heraldic shield crest emblem on left chest (x=6..10, y=1..4)
    row_pixels(img, 6, 1, [c("red", 2), c("red", 3), c("cream", 6), c("red", 3), c("red", 1)])
    row_pixels(img, 6, 2, [c("red", 3), c("cream", 6), c("cream", 6), c("cream", 6), c("red", 2)])
    row_pixels(img, 6, 3, [c("red", 2), c("red", 3), c("cream", 5), c("red", 2), c("red", 1)])
    row_pixels(img, 7, 4, [c("red", 1), c("red", 2), c("red", 1)])

    # 6. Two split front panels draped down the front (x=11..14 and x=17..20, y=8..13)
    # separated by 2px center slit (x=15..16) revealing the stacked layers beneath
    vline(img, 10, 8, 12, c("yellow", 0))
    vline(img, 21, 8, 12, c("yellow", 0))
    for y in range(8, 12):
        row_pixels(img, 11, y, [c("yellow", 5), c("yellow", 4), c("yellow", 4), c("yellow", 1)])
        row_pixels(img, 17, y, [c("yellow", 1), c("yellow", 4), c("yellow", 3), c("yellow", 2)])
    # Crimson heraldic hem trim on both draped panels
    row_pixels(img, 11, 12, [c("red", 4), c("red", 3), c("red", 3), c("red", 1)])
    row_pixels(img, 17, 12, [c("red", 1), c("red", 3), c("red", 2), c("red", 2)])
    hline(img, 11, 14, 13, c("yellow", 0))
    hline(img, 17, 20, 13, c("yellow", 0))

    # 7. Dark leather belt lying across the stack (x=5..26, y=6..7) + polished steel buckle
    px(img, 5, 6, c("darkwood", 0))
    hline(img, 6, 13, 6, c("darkwood", 5))
    hline(img, 18, 25, 6, c("darkwood", 4))
    px(img, 26, 6, c("darkwood", 0))

    px(img, 5, 7, c("darkwood", 0))
    hline(img, 6, 13, 7, c("darkwood", 2))
    hline(img, 18, 25, 7, c("darkwood", 1))
    px(img, 26, 7, c("darkwood", 0))

    # Belt holes & angled metal-tipped loose strap tail
    px(img, 10, 6, c("darkwood", 1))
    px(img, 12, 6, c("darkwood", 1))
    row_pixels(img, 20, 8, [c("darkwood", 3), c("darkwood", 2), c("darkwood", 1), c("steel", 5), c("steel", 2)])

    # Center steel frame buckle (x=14..17, y=5..7)
    row_pixels(img, 14, 5, [c("steel", 6), c("steel", 6), c("steel", 5), c("steel", 3)])
    row_pixels(img, 14, 6, [c("steel", 6), c("white", 6), c("darkwood", 1), c("steel", 4)])
    row_pixels(img, 14, 7, [c("steel", 4), c("steel", 4), c("steel", 3), c("steel", 1)])

    return img


def draw_buckled_map_quiver():
    # 32x32: Wide cylindrical saddle-leather map case in 3/4 view standing on a flat
    # forged-iron shoe base, buckled cinch strap across body, three rolled parchment
    # maps sticking out of the elliptical mouth, and hinged round cap flopped open right.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Elliptical 3/4 curvature offsets for cylinder (x=5..19, center=12)
    cyl_off = {7: 0, 6: 1, 5: 2, 4: 2, 3: 3, 2: 3, 1: 3, 0: 3}
    # Elliptical 3/4 curvature offsets for flat iron base flange (x=3..21, center=12)
    base_off = {9: 0, 8: 1, 7: 2, 6: 2, 5: 3, 4: 3, 3: 3, 2: 4, 1: 4, 0: 4}

    # 1. Opaque contact shadow under flat iron base
    hline(img, 5, 21, 30, c("pavement", 0))
    hline(img, 6, 19, 30, c("asphalt", 0))
    hline(img, 4, 22, 29, c("pavement", 0))
    hline(img, 5, 20, 29, c("asphalt", 0))

    # 2. Back half of open leather tube mouth & dark hollow interior (y=6..12)
    hline(img, 8, 16, 6, c("wood", 0))
    px(img, 6, 7, c("wood", 0))
    hline(img, 7, 17, 7, c("cedar", 4))
    px(img, 18, 7, c("wood", 0))
    px(img, 5, 8, c("wood", 0))
    px(img, 6, 8, c("cedar", 4))
    hline(img, 7, 17, 8, c("darkwood", 0))
    px(img, 18, 8, c("cedar", 3))
    px(img, 19, 8, c("wood", 0))
    rect(img, 6, 9, 18, 12, c("darkwood", 0))

    # 3. Three rolled parchment maps protruding from open mouth (y=1..11)
    # Roll A: Back-left tall scroll (x=6..10, y=1..10) with spiral end & red ribbon tie
    row_pixels(img, 7, 1, [c("straw", 1), c("cream", 5), c("straw", 1)])
    row_pixels(img, 6, 2, [c("straw", 1), c("cream", 6), c("straw", 0), c("cream", 5), c("straw", 0)])
    row_pixels(img, 7, 3, [c("cream", 3), c("cream", 5), c("straw", 1)])
    for y in range(4, 11):
        row_pixels(img, 6, y, [c("straw", 1), c("cream", 6), c("cream", 5), c("cream", 3), c("straw", 1)])
    row_pixels(img, 6, 6, [c("red", 1), c("red", 4), c("red", 3), c("red", 2), c("red", 0)])

    # Roll B: Back-right aged parchment scroll (x=13..17, y=2..10) with spiral end & map ink lines
    row_pixels(img, 14, 2, [c("straw", 1), c("straw", 5), c("straw", 1)])
    row_pixels(img, 13, 3, [c("straw", 1), c("cream", 5), c("straw", 0), c("straw", 4), c("straw", 0)])
    row_pixels(img, 14, 4, [c("straw", 3), c("straw", 5), c("straw", 1)])
    for y in range(5, 11):
        row_pixels(img, 13, y, [c("straw", 1), c("cream", 5), c("straw", 5), c("straw", 3), c("straw", 0)])
    px(img, 15, 7, c("teal", 2))
    px(img, 15, 8, c("teal", 2))

    # Roll C: Front-center thick primary parchment roll (x=9..14, y=4..11) with spiral top
    row_pixels(img, 10, 4, [c("straw", 1), c("cream", 6), c("cream", 5), c("straw", 2)])
    row_pixels(
        img,
        9,
        5,
        [c("straw", 1), c("cream", 6), c("straw", 0), c("cream", 5), c("straw", 2), c("straw", 0)],
    )
    row_pixels(img, 10, 6, [c("straw", 2), c("cream", 5), c("cream", 4), c("straw", 1)])
    for y in range(7, 12):
        row_pixels(
            img,
            9,
            y,
            [c("straw", 1), c("cream", 6), c("cream", 5), c("cream", 4), c("straw", 2), c("straw", 0)],
        )

    # 4. Main cylindrical cognac-leather case body (x=5..19)
    leather_cols = [
        c("wood", 0),       # x=5  left outline
        c("floorwood", 2),  # x=6  reflected core
        c("cedar", 5),      # x=7  top-left specular highlight
        c("floorwood", 5),  # x=8  lit leather
        c("floorwood", 4),  # x=9
        c("floorwood", 4),  # x=10
        c("floorwood", 3),  # x=11 mid cognac leather
        c("floorwood", 3),  # x=12
        c("floorwood", 3),  # x=13
        c("floorwood", 2),  # x=14 shaded leather
        c("floorwood", 2),  # x=15
        c("wood", 1),       # x=16 vertical seam
        c("floorwood", 1),  # x=17 deep core shadow
        c("wood", 2),       # x=18
        c("wood", 0),       # x=19 right outline
    ]

    for x in range(5, 20):
        off = cyl_off[abs(x - 12)]
        y_top = 9 + off
        y_bot = 22 + off
        col = leather_cols[x - 5]
        for y in range(y_top, y_bot + 1):
            px(img, x, y, col)

        # Front mouth rim bevel overlapping bottom of scrolls
        if 7 <= x <= 17:
            px(img, x, y_top - 1, c("wood", 0))
        if x in (5, 19):
            px(img, x, y_top, c("wood", 0))
        elif 6 <= x <= 10:
            px(img, x, y_top, c("cedar", 6) if x >= 7 else c("cedar", 5))
        elif 11 <= x <= 14:
            px(img, x, y_top, c("cedar", 5))
        else:
            px(img, x, y_top, c("cedar", 3))

        # Reinforced upper collar stitch groove
        if 6 <= x <= 18:
            px(img, x, 12 + off, c("floorwood", 1) if x < 14 else c("wood", 1))

    # Collar stitch ticks & vertical seam stitch ticks
    for sx in (8, 11, 14):
        px(img, sx, 12 + cyl_off[abs(sx - 12)], c("cedar", 5))
    for sy in range(14, 24, 2):
        px(img, 16, sy, c("cedar", 4))

    # Diagonal leather carrying sling across front body (strictly inside cylinder walls)
    for i, sx in enumerate(range(6, 18)):
        sy = 13 + (i * 9) // 11
        px(img, sx, sy, c("darkwood", 4) if sx < 12 else c("darkwood", 2))
        px(img, sx, sy + 1, c("darkwood", 1))
    px(img, 6, 13, c("yellow", 4))  # upper brass strap ring

    # Upper front lid-latch leather patch & brass catch stud
    rect(img, 11, 14, 12, 15, c("darkwood", 2))
    px(img, 11, 14, c("yellow", 5))
    px(img, 12, 14, c("yellow", 3))

    # Horizontal buckled cinch belt wrapping cylinder contour
    for x in range(5, 20):
        off = cyl_off[abs(x - 12)]
        yb = 15 + off
        if x in (5, 19):
            vline(img, x, yb, yb + 2, c("darkwood", 0))
        else:
            px(img, x, yb, c("darkwood", 5) if x <= 10 else (c("darkwood", 4) if x <= 14 else c("darkwood", 2)))
            px(img, x, yb + 1, c("darkwood", 3) if x <= 10 else (c("darkwood", 2) if x <= 14 else c("darkwood", 1)))
            px(img, x, yb + 2, c("darkwood", 0))

    # Punched belt holes
    px(img, 15, 19, c("darkwood", 0))
    px(img, 17, 18, c("darkwood", 0))

    # Prominent 5x5 brass/gold frame buckle on front (x=9..13, y=17..21)
    row_pixels(img, 9, 17, [c("yellow", 5), c("yellow", 5), c("yellow", 4), c("yellow", 4), c("yellow", 3)])
    row_pixels(img, 9, 18, [c("yellow", 5), c("darkwood", 2), c("darkwood", 2), c("darkwood", 1), c("yellow", 3)])
    row_pixels(img, 9, 19, [c("yellow", 4), c("darkwood", 3), c("yellow", 5), c("yellow", 3), c("yellow", 2)])
    row_pixels(img, 9, 20, [c("yellow", 4), c("darkwood", 1), c("darkwood", 1), c("darkwood", 0), c("yellow", 2)])
    row_pixels(img, 9, 21, [c("yellow", 3), c("yellow", 3), c("yellow", 2), c("yellow", 2), c("yellow", 1)])

    # 5. Flat forged-iron shoe base & ferrule cup (x=3..21, y=22..29)
    ferrule_cols = [
        c("steel", 0),
        c("steel", 3),
        c("steel", 6),
        c("steel", 5),
        c("steel", 4),
        c("steel", 4),
        c("steel", 4),
        c("steel", 3),
        c("steel", 3),
        c("steel", 3),
        c("steel", 2),
        c("steel", 2),
        c("steel", 1),
        c("steel", 1),
        c("steel", 0),
    ]
    for x in range(5, 20):
        off = cyl_off[abs(x - 12)]
        y_cup_top = 22 + off
        y_cup_bot = 24 + off
        px(img, x, y_cup_top, c("steel", 1))
        for y in range(y_cup_top + 1, y_cup_bot + 1):
            px(img, x, y, ferrule_cols[x - 5])

    # Wide flat elliptical iron flange shoe (x=3..21)
    for x in range(3, 22):
        bo = base_off[abs(x - 12)]
        yb = 25 + bo
        px(img, x, yb, c("steel", 0))
        if x in (3, 21):
            px(img, x, yb - 1, c("steel", 0))
        elif x <= 7:
            px(img, x, yb - 1, c("steel", 5))
            px(img, x, yb - 2, c("steel", 6) if x >= 4 else c("steel", 0))
        elif x <= 12:
            px(img, x, yb - 1, c("steel", 4))
            px(img, x, yb - 2, c("steel", 5))
        elif x <= 16:
            px(img, x, yb - 1, c("steel", 3))
            px(img, x, yb - 2, c("steel", 4))
        else:
            px(img, x, yb - 1, c("steel", 2))
            px(img, x, yb - 2, c("steel", 2) if x <= 19 else c("steel", 0))

    # Top outline on protruding left/right iron shoe ears + ferrule rivets
    px(img, 4, 24, c("steel", 0))
    px(img, 20, 24, c("steel", 0))
    px(img, 7, 25, c("steel", 6))
    px(img, 12, 26, c("steel", 5))
    px(img, 17, 25, c("steel", 3))

    # 6. Metal hinge & round leather cap flopped open to the right (x=19..30, y=8..16)
    # Hinge connecting tube mouth rim to cap
    row_pixels(img, 19, 9, [c("steel", 6), c("steel", 4)])
    row_pixels(img, 19, 10, [c("steel", 5), c("steel", 6)])
    row_pixels(img, 19, 11, [c("steel", 2), c("steel", 1)])

    # Open cap showing hollow circular interior cup & cylindrical outer drum
    hline(img, 22, 26, 8, c("wood", 0))
    row_pixels(
        img,
        21,
        9,
        [c("cedar", 5), c("cedar", 4), c("cedar", 4), c("cedar", 4), c("cedar", 3), c("floorwood", 3), c("wood", 0)],
    )
    row_pixels(
        img,
        21,
        10,
        [
            c("cedar", 5),
            c("darkwood", 0),
            c("darkwood", 0),
            c("darkwood", 1),
            c("darkwood", 1),
            c("darkwood", 0),
            c("cedar", 4),
            c("wood", 0),
        ],
    )
    row_pixels(
        img,
        21,
        11,
        [
            c("wood", 1),
            c("darkwood", 1),
            c("darkwood", 1),
            c("darkwood", 2),
            c("darkwood", 2),
            c("darkwood", 1),
            c("cedar", 5),
            c("floorwood", 3),
            c("wood", 0),
        ],
    )
    row_pixels(
        img,
        21,
        12,
        [
            c("wood", 0),
            c("cedar", 5),
            c("cedar", 5),
            c("floorwood", 4),
            c("floorwood", 4),
            c("cedar", 4),
            c("floorwood", 3),
            c("floorwood", 2),
            c("wood", 0),
        ],
    )
    row_pixels(
        img,
        21,
        13,
        [
            c("wood", 0),
            c("floorwood", 4),
            c("floorwood", 3),
            c("floorwood", 3),
            c("floorwood", 2),
            c("floorwood", 1),
            c("wood", 2),
            c("wood", 0),
        ],
    )
    row_pixels(
        img,
        22,
        14,
        [c("wood", 0), c("floorwood", 3), c("floorwood", 3), c("floorwood", 2), c("floorwood", 1), c("wood", 1), c("wood", 0)],
    )
    row_pixels(img, 23, 15, [c("wood", 0), c("floorwood", 2), c("floorwood", 1), c("wood", 1), c("wood", 0)])
    hline(img, 24, 26, 16, c("wood", 0))

    # Dangling leather buckle-latch tab on outer lip of flipped cap
    px(img, 29, 12, c("darkwood", 3))
    row_pixels(img, 29, 13, [c("darkwood", 4), c("darkwood", 0)])
    row_pixels(img, 29, 14, [c("darkwood", 2), c("darkwood", 0)])
    row_pixels(img, 29, 15, [c("yellow", 4), c("darkwood", 0)])
    px(img, 29, 16, c("darkwood", 0))

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-folded-guard-tabards", (32, 16), draw_folded_guard_tabards()),
        ("fa-buckled-map-quiver", (32, 32), draw_buckled_map_quiver()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()