import os
import random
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {rgba[:3] for ramp in RAMPS.values() for rgba in ramp}


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hspan(img, x0, x1, y, rgba):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, rgba)


def vspan(img, x, y0, y1, rgba):
    for y in range(y0, y1 + 1):
        put_px(img, x, y, rgba)


def draw_linked_cowbells():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wood = RAMPS["wood"]
    dwood = RAMPS["darkwood"]
    brass = RAMPS["yellow"]
    steel = RAMPS["steel"]
    shadow = RAMPS["asphalt"]

    # Ground contact shadow under post and hanging bells
    put_px(img, 0, 14, shadow[1])
    put_px(img, 5, 14, shadow[0])
    put_px(img, 6, 14, shadow[1])
    put_px(img, 0, 15, shadow[1])
    hspan(img, 1, 4, 15, shadow[0])
    put_px(img, 5, 15, shadow[1])

    # Drop shadows directly under the three hanging bells
    put_px(img, 7, 15, shadow[1])
    hspan(img, 8, 12, 15, shadow[0])
    put_px(img, 13, 15, shadow[1])

    put_px(img, 17, 15, shadow[1])
    hspan(img, 18, 20, 15, shadow[0])
    put_px(img, 21, 15, shadow[1])

    put_px(img, 25, 15, shadow[1])
    hspan(img, 26, 27, 15, shadow[0])
    put_px(img, 28, 15, shadow[1])

    # Vertical wooden post on the left (x=1..4, y=0..14) in 3/4 top-down view
    hspan(img, 1, 4, 0, wood[0])
    # Post top end-grain plane (y=1..2)
    put_px(img, 1, 1, wood[0])
    put_px(img, 2, 1, wood[6])
    put_px(img, 3, 1, wood[5])
    put_px(img, 4, 1, wood[0])

    put_px(img, 1, 2, wood[0])
    put_px(img, 2, 2, wood[6])
    put_px(img, 3, 2, wood[5])
    put_px(img, 4, 2, wood[0])

    # Post vertical front face (y=3..13)
    for y in range(3, 14):
        put_px(img, 1, y, wood[0])
        put_px(img, 2, y, wood[4] if y != 9 else wood[3])
        put_px(img, 3, y, wood[2] if y > 6 else wood[1])
        put_px(img, 4, y, wood[0])
    hspan(img, 1, 4, 14, wood[0])

    # Small diagonal wooden knee-brace supporting yoke (x=5..6, y=5..7)
    put_px(img, 5, 5, wood[2])
    put_px(img, 5, 6, wood[3])
    put_px(img, 6, 6, wood[0])
    put_px(img, 5, 7, wood[0])

    # Short horizontal wooden yoke mounted on the post (x=3..30, y=1..5)
    hspan(img, 4, 29, 1, wood[0])
    # Yoke 3/4 top plane (y=2..3)
    put_px(img, 3, 2, wood[0])
    hspan(img, 4, 29, 2, wood[5])
    hspan(img, 5, 8, 2, wood[6])
    hspan(img, 12, 17, 2, wood[6])
    hspan(img, 21, 24, 2, wood[6])
    hspan(img, 28, 29, 2, wood[4])
    put_px(img, 30, 2, wood[0])

    put_px(img, 3, 3, wood[0])
    hspan(img, 4, 24, 3, wood[6])
    hspan(img, 25, 29, 3, wood[5])
    put_px(img, 30, 3, wood[0])

    # Yoke front face (y=4) and bottom outline (y=5)
    put_px(img, 3, 4, wood[0])
    hspan(img, 4, 25, 4, wood[3])
    hspan(img, 26, 29, 4, wood[2])
    put_px(img, 4, 4, steel[4])  # Iron bolt joining yoke to post
    for sx in (9, 12, 18, 20, 25, 27):
        put_px(img, sx, 4, wood[2])
    put_px(img, 30, 4, wood[0])

    hspan(img, 4, 29, 5, wood[0])

    # Leather straps wrapping over yoke top & front + iron hanging rings
    # Strap 1 (Large bell, x=10..11)
    hspan(img, 10, 11, 1, dwood[0])
    put_px(img, 10, 2, dwood[5])
    put_px(img, 11, 2, dwood[3])
    put_px(img, 10, 3, dwood[4])
    put_px(img, 11, 3, dwood[2])
    put_px(img, 10, 4, dwood[2])
    put_px(img, 11, 4, dwood[1])
    put_px(img, 9, 5, steel[0])
    put_px(img, 10, 5, steel[5])
    put_px(img, 11, 5, steel[2])
    put_px(img, 12, 5, steel[0])

    # Strap 2 (Medium bell, x=19)
    put_px(img, 19, 1, dwood[0])
    put_px(img, 19, 2, dwood[5])
    put_px(img, 19, 3, dwood[4])
    put_px(img, 19, 4, dwood[2])
    put_px(img, 18, 5, steel[0])
    put_px(img, 19, 5, steel[5])
    put_px(img, 20, 5, steel[0])

    # Strap 3 (Small bell, x=26)
    put_px(img, 26, 1, dwood[0])
    put_px(img, 26, 2, dwood[5])
    put_px(img, 26, 3, dwood[4])
    put_px(img, 26, 4, dwood[2])
    put_px(img, 25, 5, steel[0])
    put_px(img, 26, 5, steel[5])
    put_px(img, 27, 5, steel[2])
    put_px(img, 28, 5, steel[0])

    # --- Bell 1: Large Brass Cowbell (x=6..14, body y=6..12, clapper y=13..14) ---
    # 3/4 top crown plane (y=6..7)
    put_px(img, 8, 6, brass[0])
    put_px(img, 9, 6, brass[5])
    put_px(img, 10, 6, brass[5])
    put_px(img, 11, 6, brass[4])
    put_px(img, 12, 6, brass[0])

    put_px(img, 7, 7, brass[0])
    put_px(img, 8, 7, brass[5])
    put_px(img, 9, 7, brass[5])
    put_px(img, 10, 7, brass[4])
    put_px(img, 11, 7, brass[4])
    put_px(img, 12, 7, brass[3])
    put_px(img, 13, 7, brass[0])

    # Upper front body (y=8)
    put_px(img, 7, 8, brass[0])
    put_px(img, 8, 8, brass[4])
    put_px(img, 9, 8, brass[5])
    put_px(img, 10, 8, brass[3])
    put_px(img, 11, 8, brass[3])
    put_px(img, 12, 8, brass[2])
    put_px(img, 13, 8, brass[0])

    # Flared mid & lower brass body (y=9..11)
    for y, row_cols in (
        (9, [brass[0], brass[3], brass[5], brass[4], brass[3], brass[3], brass[2], brass[1], brass[0]]),
        (10, [brass[0], brass[3], brass[5], brass[4], brass[3], brass[2], brass[2], brass[1], brass[0]]),
        (11, [brass[0], brass[4], brass[5], brass[4], brass[4], brass[3], brass[2], brass[1], brass[0]]),
    ):
        for dx, col in enumerate(row_cols):
            put_px(img, 6 + dx, y, col)

    # Downward-pointing curved 3/4 mouth rim (y=12) + iron clapper below (y=13..14)
    for dx, col in enumerate([brass[0], brass[0], brass[2], brass[3], steel[1], brass[2], brass[1], brass[0], brass[0]]):
        put_px(img, 6 + dx, 12, col)
    put_px(img, 8, 13, brass[0])
    put_px(img, 9, 13, steel[0])
    put_px(img, 10, 13, steel[5])
    put_px(img, 11, 13, steel[3])
    put_px(img, 12, 13, steel[0])
    put_px(img, 10, 14, steel[0])
    put_px(img, 11, 14, steel[0])

    # --- Bell 2: Medium Brass Cowbell (x=16..22, body y=6..11, clapper y=12..13) ---
    # 3/4 top crown plane (y=6..7)
    for dx, col in enumerate([brass[0], brass[5], brass[5], brass[4], brass[0]]):
        put_px(img, 17 + dx, 6, col)
    for dx, col in enumerate([brass[0], brass[5], brass[4], brass[3], brass[0]]):
        put_px(img, 17 + dx, 7, col)

    # Upper body (y=8)
    for dx, col in enumerate([brass[0], brass[5], brass[3], brass[2], brass[0]]):
        put_px(img, 17 + dx, 8, col)

    # Flared lower body & rim band (y=9..10)
    for y, row_cols in (
        (9, [brass[0], brass[4], brass[5], brass[3], brass[2], brass[1], brass[0]]),
        (10, [brass[0], brass[4], brass[5], brass[4], brass[2], brass[1], brass[0]]),
    ):
        for dx, col in enumerate(row_cols):
            put_px(img, 16 + dx, y, col)

    # Mouth rim (y=11) + iron clapper below (y=12..13)
    for dx, col in enumerate([brass[0], brass[0], brass[3], steel[1], brass[1], brass[0], brass[0]]):
        put_px(img, 16 + dx, 11, col)
    put_px(img, 18, 12, steel[0])
    put_px(img, 19, 12, steel[5])
    put_px(img, 20, 12, steel[0])
    put_px(img, 19, 13, steel[0])

    # --- Bell 3: Small Brass Cowbell (x=24..29, body y=6..9, clapper y=10..11) ---
    # 3/4 top crown plane (y=6) & upper shoulder (y=7)
    for dx, col in enumerate([brass[0], brass[5], brass[4], brass[0]]):
        put_px(img, 25 + dx, 6, col)
    for dx, col in enumerate([brass[0], brass[5], brass[3], brass[0]]):
        put_px(img, 25 + dx, 7, col)

    # Flared body (y=8) & mouth rim (y=9)
    for dx, col in enumerate([brass[0], brass[4], brass[5], brass[3], brass[1], brass[0]]):
        put_px(img, 24 + dx, 8, col)
    for dx, col in enumerate([brass[0], brass[0], brass[3], brass[2], brass[0], brass[0]]):
        put_px(img, 24 + dx, 9, col)

    # Iron clapper below (y=10..11)
    put_px(img, 25, 10, steel[0])
    put_px(img, 26, 10, steel[5])
    put_px(img, 27, 10, steel[2])
    put_px(img, 28, 10, steel[0])
    put_px(img, 26, 11, steel[0])
    put_px(img, 27, 11, steel[0])

    return img


def draw_giant_wingnut():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    steel = RAMPS["steel"]
    shadow = RAMPS["asphalt"]
    rust_d = RAMPS["floorwood"]
    rust_b = RAMPS["orange"]

    # Ground contact shadow beneath left wing, central hub, and right wing
    put_px(img, 3, 12, shadow[1])
    hspan(img, 4, 9, 12, shadow[0])

    hspan(img, 22, 28, 12, shadow[0])
    put_px(img, 29, 12, shadow[1])
    put_px(img, 23, 13, shadow[1])
    hspan(img, 24, 27, 13, shadow[0])
    put_px(img, 28, 13, shadow[1])

    put_px(img, 10, 14, shadow[1])
    put_px(img, 11, 14, shadow[0])
    put_px(img, 20, 14, shadow[0])
    put_px(img, 21, 14, shadow[1])
    put_px(img, 12, 15, shadow[1])
    hspan(img, 13, 19, 15, shadow[0])
    put_px(img, 20, 15, shadow[1])

    # --- Left Flat Rounded Wing (x=1..9, top plane y=3..7, thick front face y=8..11) ---
    hspan(img, 3, 8, 3, steel[0])
    # Top plane of left wing (y=4..7)
    put_px(img, 2, 4, steel[0])
    hspan(img, 3, 5, 4, steel[5])
    hspan(img, 6, 8, 4, steel[4])

    put_px(img, 1, 5, steel[0])
    hspan(img, 2, 4, 5, steel[5])
    hspan(img, 5, 8, 5, steel[4])

    put_px(img, 1, 6, steel[0])
    hspan(img, 2, 3, 6, steel[5])
    hspan(img, 4, 8, 6, steel[4])

    put_px(img, 2, 7, steel[0])
    hspan(img, 3, 7, 7, steel[5])
    put_px(img, 8, 7, steel[4])

    # Vertical front thickness of left wing (y=8..10) + bottom outline (y=11)
    put_px(img, 1, 8, steel[0])
    hspan(img, 2, 6, 8, steel[3])
    hspan(img, 7, 8, 8, steel[2])
    put_px(img, 9, 8, steel[1])

    put_px(img, 1, 9, steel[0])
    hspan(img, 2, 5, 9, steel[3])
    hspan(img, 6, 8, 9, steel[2])
    put_px(img, 9, 9, steel[1])

    put_px(img, 2, 10, steel[0])
    hspan(img, 3, 5, 10, steel[2])
    hspan(img, 6, 9, 10, steel[1])

    hspan(img, 3, 9, 11, steel[0])

    # --- Right Flat Rounded Wing (x=22..30, top plane y=3..7, thick front face y=8..11) ---
    hspan(img, 23, 28, 3, steel[0])
    # Top plane of right wing (y=4..7)
    put_px(img, 23, 4, steel[2])
    hspan(img, 24, 27, 4, steel[4])
    put_px(img, 28, 4, steel[3])
    put_px(img, 29, 4, steel[0])

    put_px(img, 23, 5, steel[2])
    hspan(img, 24, 26, 5, steel[4])
    hspan(img, 27, 29, 5, steel[3])
    put_px(img, 30, 5, steel[0])

    put_px(img, 23, 6, steel[2])
    hspan(img, 24, 25, 6, steel[4])
    hspan(img, 26, 29, 6, steel[3])
    put_px(img, 30, 6, steel[0])

    put_px(img, 23, 7, steel[3])
    hspan(img, 24, 26, 7, steel[4])
    hspan(img, 27, 28, 7, steel[3])
    put_px(img, 29, 7, steel[0])

    # Vertical front thickness of right wing (y=8..10) + bottom outline (y=11)
    put_px(img, 22, 8, steel[1])
    hspan(img, 23, 26, 8, steel[2])
    hspan(img, 27, 29, 8, steel[1])
    put_px(img, 30, 8, steel[0])

    put_px(img, 22, 9, steel[1])
    hspan(img, 23, 25, 9, steel[2])
    hspan(img, 26, 29, 9, steel[1])
    put_px(img, 30, 9, steel[0])

    hspan(img, 22, 28, 10, steel[1])
    put_px(img, 29, 10, steel[0])

    hspan(img, 22, 28, 11, steel[0])

    # --- Central Raised Ring Hub (x=9..22, top plane y=1..8, thick front wall y=9..14) ---
    # Top outline & elliptical ring collar
    hspan(img, 12, 19, 1, steel[0])

    hspan(img, 10, 11, 2, steel[0])
    hspan(img, 12, 16, 2, steel[5])
    hspan(img, 17, 19, 2, steel[4])
    hspan(img, 20, 21, 2, steel[0])

    put_px(img, 9, 3, steel[0])
    hspan(img, 10, 11, 3, steel[5])
    put_px(img, 12, 3, steel[4])
    hspan(img, 13, 18, 3, steel[0])  # Back top rim of threaded bore
    put_px(img, 19, 3, steel[4])
    hspan(img, 20, 21, 3, steel[3])
    put_px(img, 22, 3, steel[0])

    # Rows y=4..6: collar sides + large round threaded center hole (x=12..19)
    # Row y=4 (Thread ridge 1 inside bore)
    put_px(img, 9, 4, steel[3])
    hspan(img, 10, 11, 4, steel[5])
    put_px(img, 12, 4, steel[0])
    put_px(img, 13, 4, steel[0])
    put_px(img, 14, 4, steel[2])
    hspan(img, 15, 17, 4, steel[4])
    put_px(img, 18, 4, steel[3])
    put_px(img, 19, 4, steel[1])
    hspan(img, 20, 21, 4, steel[3])
    put_px(img, 22, 4, steel[2])

    # Row y=5 (Dark groove between helical threads inside bore)
    put_px(img, 9, 5, steel[3])
    hspan(img, 10, 11, 5, steel[4])
    put_px(img, 12, 5, steel[0])
    hspan(img, 13, 14, 5, shadow[0])
    hspan(img, 15, 17, 5, steel[1])
    put_px(img, 18, 5, steel[0])
    put_px(img, 19, 5, steel[2])
    hspan(img, 20, 21, 5, steel[3])
    put_px(img, 22, 5, steel[2])

    # Row y=6 (Thread ridge 2 inside bore)
    put_px(img, 9, 6, steel[3])
    hspan(img, 10, 11, 6, steel[4])
    put_px(img, 12, 6, steel[2])
    put_px(img, 13, 6, shadow[0])
    put_px(img, 14, 6, steel[1])
    hspan(img, 15, 17, 6, steel[3])
    put_px(img, 18, 6, steel[2])
    put_px(img, 19, 6, steel[4])
    hspan(img, 20, 21, 6, steel[3])
    put_px(img, 22, 6, steel[2])

    # Row y=7 (Front inner rim of bore & top collar plane)
    put_px(img, 9, 7, steel[3])
    hspan(img, 10, 11, 7, steel[4])
    hspan(img, 12, 18, 7, steel[5])
    put_px(img, 19, 7, steel[4])
    hspan(img, 20, 21, 7, steel[3])
    put_px(img, 22, 7, steel[1])

    # Row y=8 (Front chamfered rim of central collar top plane)
    hspan(img, 10, 11, 8, steel[4])
    hspan(img, 12, 16, 8, steel[5])
    hspan(img, 17, 19, 8, steel[4])
    hspan(img, 20, 21, 8, steel[3])

    # Central hub front vertical cylindrical wall (y=9..13) + curved bottom outline (y=12..14)
    for y in (9, 10, 11):
        put_px(img, 10, y, steel[2])
        hspan(img, 11, 12, y, steel[3])
        hspan(img, 13, 15, y, steel[4])
        hspan(img, 16, 18, y, steel[2])
        hspan(img, 19, 20, y, steel[1])
        put_px(img, 21, y, steel[0])

    put_px(img, 10, 12, steel[0])
    put_px(img, 11, 12, steel[2])
    hspan(img, 12, 14, 12, steel[3])
    hspan(img, 15, 17, 12, steel[2])
    hspan(img, 18, 20, 12, steel[1])
    put_px(img, 21, 12, steel[0])

    put_px(img, 11, 13, steel[0])
    hspan(img, 12, 14, 13, steel[2])
    hspan(img, 15, 19, 13, steel[1])
    put_px(img, 20, 13, steel[0])

    hspan(img, 12, 19, 14, steel[0])

    # --- Weathered Rust Spots across top planes & front faces ---
    # Patch 1: Left wing top & front edge
    put_px(img, 6, 5, rust_b[2])
    put_px(img, 5, 6, rust_d[3])
    put_px(img, 6, 6, rust_d[2])
    put_px(img, 6, 7, rust_b[3])
    put_px(img, 6, 8, rust_d[2])
    put_px(img, 7, 8, rust_d[1])
    put_px(img, 7, 9, rust_d[1])

    # Patch 2: Central collar back-left rim
    put_px(img, 11, 3, rust_b[2])
    put_px(img, 11, 4, rust_d[2])

    # Patch 3: Central hub front-right rim & vertical cylinder wall
    put_px(img, 18, 8, rust_b[2])
    put_px(img, 19, 8, rust_d[2])
    put_px(img, 17, 9, rust_d[2])
    put_px(img, 18, 9, rust_d[2])
    put_px(img, 18, 10, rust_d[1])
    put_px(img, 19, 10, rust_d[1])
    put_px(img, 18, 11, rust_d[1])

    # Patch 4: Right wing top & front face
    put_px(img, 25, 5, rust_b[2])
    put_px(img, 26, 5, rust_d[2])
    put_px(img, 26, 6, rust_d[1])
    put_px(img, 26, 8, rust_d[1])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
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
        raise RuntimeError("Expected output directory in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-linked-cowbells", (32, 16), draw_linked_cowbells()),
        ("fa-giant-wingnut", (32, 16), draw_giant_wingnut()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()