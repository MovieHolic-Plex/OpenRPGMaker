import os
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PALETTE = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}

ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for colors in PALETTE.values()
    for rgba in colors
}


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PALETTE[ramp][idx]


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def stamp_grid(
    img: Image.Image,
    ox: int,
    oy: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and ch in cmap:
                put_px(img, ox + dx, oy + dy, cmap[ch])


def draw_berry_bottle(img: Image.Image, bx: int, ty: int, max_y: int) -> None:
    """Draw an upright 8px-wide dark berry juice glass bottle with cork starting at (bx, ty)."""
    # Cork top outline (4px)
    for dx in range(2, 6):
        put_px(img, bx + dx, ty, C("straw", 0))

    # Squat cork body (6px wide, 2px tall)
    cork_r1 = [C("straw", 0), C("straw", 5), C("straw", 4), C("straw", 3), C("straw", 2), C("straw", 0)]
    cork_r2 = [C("straw", 0), C("straw", 4), C("straw", 3), C("straw", 2), C("straw", 1), C("straw", 0)]
    for i, col in enumerate(cork_r1):
        put_px(img, bx + 1 + i, ty + 1, col)
    for i, col in enumerate(cork_r2):
        put_px(img, bx + 1 + i, ty + 2, col)

    # Flared clear glass rim/lip (6px wide)
    lip_row = [C("glass", 1), C("coolwhite", 5), C("glass", 6), C("glass", 5), C("glass", 3), C("glass", 0)]
    for i, col in enumerate(lip_row):
        put_px(img, bx + 1 + i, ty + 3, col)

    # Short glass neck showing dark purple headspace (6px wide)
    neck_row = [C("glass", 1), C("glass", 5), C("rooftile", 1), C("rooftile", 0), C("glass", 2), C("glass", 0)]
    for i, col in enumerate(neck_row):
        put_px(img, bx + 1 + i, ty + 4, col)

    # Upper shoulder curve (6px wide)
    sh1 = [C("brick", 0), C("coolwhite", 5), C("glass", 6), C("pink", 2), C("pink", 1), C("ink", 0)]
    for i, col in enumerate(sh1):
        if ty + 5 <= max_y:
            put_px(img, bx + 1 + i, ty + 5, col)

    # Full 8px shoulder filled with dark berry juice + crisp top-left glass specular
    sh2 = [
        C("brick", 0),
        C("coolwhite", 5),
        C("pink", 3),
        C("pink", 2),
        C("pink", 1),
        C("rooftile", 1),
        C("rooftile", 0),
        C("ink", 0),
    ]
    for i, col in enumerate(sh2):
        if ty + 6 <= max_y:
            put_px(img, bx + i, ty + 6, col)

    # Upper body with vertical glass sheen streak on left
    body_glint = [
        C("brick", 0),
        C("glass", 5),
        C("pink", 3),
        C("pink", 2),
        C("pink", 1),
        C("rooftile", 1),
        C("rooftile", 0),
        C("ink", 0),
    ]
    for i, col in enumerate(body_glint):
        if ty + 7 <= max_y:
            put_px(img, bx + i, ty + 7, col)

    # Main rich dark berry body inside the crate compartment
    body_main = [
        C("brick", 0),
        C("pink", 2),
        C("pink", 2),
        C("pink", 1),
        C("rooftile", 1),
        C("brick", 1),
        C("rooftile", 0),
        C("ink", 0),
    ]
    for y in range(ty + 8, max_y + 1):
        for i, col in enumerate(body_main):
            put_px(img, bx + i, y, col)


def make_berry_jugs_crate() -> Image.Image:
    """fa-market-rhubarb-free-berry-jugs: 32x32 square wooden bottle crate with 4 upright dark berry juice bottles."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Opaque soft contact shadow below and slightly bottom-right (top-left light)
    for x in range(4, 29):
        col = C("asphalt", 1) if x in (4, 28) else C("asphalt", 0)
        put_px(img, x, 29, col)
    put_px(img, 29, 28, C("asphalt", 1))
    put_px(img, 29, 27, C("asphalt", 1))

    # 2. Crate top plane & interior compartment box (x=3..28, y=8..18)
    # Dark interior fill
    draw.rectangle([4, 9, 27, 17], fill=C("darkwood", 0))

    # Outer crate top-plane borders
    for x in range(3, 29):
        put_px(img, x, 8, C("wood", 1) if x < 10 else C("wood", 0))
    for y in range(9, 18):
        put_px(img, 3, y, C("wood", 1) if y < 14 else C("wood", 0))
        put_px(img, 28, y, C("wood", 0))

    # Back wooden rim top face (y=9)
    for x in range(4, 28):
        if x < 13:
            put_px(img, x, 9, C("cedar", 5))
        elif x < 21:
            put_px(img, x, 9, C("cedar", 4))
        else:
            put_px(img, x, 9, C("cedar", 3))

    # Left and right wooden rim top faces (x=4 and x=27)
    for y in range(9, 18):
        put_px(img, 4, y, C("cedar", 5) if y < 14 else C("cedar", 4))
        put_px(img, 27, y, C("cedar", 3) if y < 14 else C("cedar", 2))
        # Subtle inner compartment wall thickness on left-facing inner edges
        put_px(img, 5, y, C("wood", 2) if y in (10, 11, 14, 15) else C("darkwood", 1))

    # Center vertical wooden divider (x=15..16, y=9..17)
    for y in range(9, 18):
        put_px(img, 15, y, C("cedar", 4))
        put_px(img, 16, y, C("cedar", 3))
        put_px(img, 17, y, C("wood", 2) if y in (10, 11, 14, 15) else C("darkwood", 1))

    # 3. Back row of 2 upright berry juice bottles (left bx=6, right bx=18, ty=2..12)
    draw_berry_bottle(img, 6, 2, 12)
    draw_berry_bottle(img, 18, 2, 12)

    # Center horizontal wooden cross-divider (y=13, x=5..26) in front of back bottle bases
    for x in range(5, 27):
        col = C("cedar", 4) if x < 16 else C("cedar", 3)
        put_px(img, x, 13, col)
        if x not in (15, 16):
            put_px(img, x, 14, C("wood", 1))

    # 4. Front row of 2 upright berry juice bottles (left bx=6, right bx=18, ty=8..17)
    draw_berry_bottle(img, 6, 8, 17)
    draw_berry_bottle(img, 18, 8, 17)

    # 5. Crate front rim & plain horizontal slatted front face (x=3..28, y=18..28)
    # Front top wooden rim (y=18)
    put_px(img, 3, 18, C("wood", 0))
    put_px(img, 28, 18, C("wood", 0))
    for x in range(4, 28):
        if x < 11:
            put_px(img, x, 18, C("cedar", 6))
        elif x < 20:
            put_px(img, x, 18, C("cedar", 5))
        else:
            put_px(img, x, 18, C("cedar", 4))

    # Side outlines of front face
    for y in range(19, 29):
        put_px(img, 3, y, C("wood", 0))
        put_px(img, 28, y, C("wood", 0))

    # Upper horizontal wooden slat (y=19..22)
    for x in range(4, 28):
        # y=19: under-rim step bevel
        put_px(img, x, 19, C("cedar", 3) if x < 16 else (C("cedar", 2) if x < 23 else C("wood", 3)))
        # y=20: lit upper face of slat
        put_px(img, x, 20, C("cedar", 5) if x < 9 else (C("cedar", 4) if x < 19 else C("cedar", 3)))
        # y=21: mid slat face
        put_px(img, x, 21, C("cedar", 4) if x < 11 else (C("cedar", 3) if x < 21 else C("wood", 4)))
        # y=22: shaded bottom edge of upper slat
        put_px(img, x, 22, C("wood", 3) if x < 17 else C("wood", 2))

    # Wood grain texture & corner post nails on upper slat
    for x in (9, 10, 11):
        put_px(img, x, 21, C("cedar", 3))
    for x in (18, 19, 20):
        put_px(img, x, 20, C("cedar", 3))
    put_px(img, 5, 20, C("wood", 1))
    put_px(img, 26, 20, C("wood", 1))

    # Narrow plain horizontal slat gap (y=23) - solid corner posts & divider, linear shadow gap
    put_px(img, 4, 23, C("wood", 3))
    put_px(img, 5, 23, C("wood", 2))
    put_px(img, 26, 23, C("wood", 2))
    put_px(img, 27, 23, C("wood", 1))
    put_px(img, 15, 23, C("wood", 2))
    put_px(img, 16, 23, C("wood", 1))
    for x in range(6, 15):
        put_px(img, x, 23, C("pink", 0) if 8 <= x <= 11 else C("wood", 1))
    for x in range(17, 26):
        put_px(img, x, 23, C("brick", 0) if 20 <= x <= 23 else C("wood", 1))

    # Lower horizontal wooden slat (y=24..27)
    for x in range(4, 28):
        # y=24: top edge of lower slat catching top-left light
        put_px(img, x, 24, C("cedar", 4) if x < 13 else (C("cedar", 3) if x < 22 else C("wood", 4)))
        # y=25: mid slat face
        put_px(img, x, 25, C("cedar", 3) if x < 12 else (C("wood", 4) if x < 21 else C("wood", 3)))
        # y=26: lower mid face
        put_px(img, x, 26, C("wood", 4) if x < 10 else (C("wood", 3) if x < 20 else C("wood", 2)))
        # y=27: bottom shaded bevel
        put_px(img, x, 27, C("wood", 2) if x < 15 else C("wood", 1))

    # Wood grain texture & corner post nails on lower slat
    for x in (12, 13, 14):
        put_px(img, x, 25, C("cedar", 3))
    for x in (7, 8):
        put_px(img, x, 26, C("wood", 3))
    put_px(img, 5, 25, C("wood", 1))
    put_px(img, 26, 25, C("wood", 1))

    # Crate bottom outline (y=28)
    for x in range(3, 29):
        put_px(img, x, 28, C("wood", 0))

    return img


def make_peach_slipper_bin() -> Image.Image:
    """fa-market-peach-slipper-bin: 32x32 woven basket holding pairs of peach-pink silk slippers lying flat."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the curved woven basket base
    for x in range(6, 27):
        col = C("asphalt", 1) if x in (6, 26) else C("asphalt", 0)
        put_px(img, x, 29, col)
    put_px(img, 5, 28, C("asphalt", 1))
    put_px(img, 26, 28, C("asphalt", 0))
    put_px(img, 27, 28, C("asphalt", 1))

    # 2. Basket back braided rim & dark woven interior cavity (y=7..18)
    # Back rim outline
    for x in range(7, 25):
        put_px(img, x, 7, C("straw", 0))
    for x in (5, 6, 25, 26):
        put_px(img, x, 8, C("straw", 0))
    for x in (3, 4, 27, 28):
        put_px(img, x, 9, C("straw", 0))

    # Back braided rim body
    for x in range(7, 25):
        twist = (x // 2) % 2 == 0
        if x < 16:
            put_px(img, x, 8, C("straw", 4) if twist else C("straw", 3))
            put_px(img, x, 9, C("straw", 2))
        else:
            put_px(img, x, 8, C("straw", 3) if twist else C("straw", 2))
            put_px(img, x, 9, C("straw", 1))
    for x in (5, 6):
        put_px(img, x, 9, C("straw", 4))
    for x in (25, 26):
        put_px(img, x, 9, C("straw", 2))

    # Side rims (y=10..16) and dark recessed basket interior
    for y in range(10, 18):
        put_px(img, 2, y, C("straw", 0))
        put_px(img, 3, y, C("straw", 5) if y % 2 == 0 else C("straw", 4))
        put_px(img, 4, y, C("straw", 3) if y % 2 == 0 else C("straw", 2))

        put_px(img, 27, y, C("straw", 3) if y % 2 == 0 else C("straw", 2))
        put_px(img, 28, y, C("straw", 2) if y % 2 == 0 else C("straw", 1))
        put_px(img, 29, y, C("straw", 0))

        for x in range(5, 27):
            put_px(img, x, y, C("straw", 0) if y == 10 else C("wood", 1))

    # 3. Peach-pink silk slippers lying flat inside the basket, toes pointing up and out
    slipper_cmap = {
        "O": C("pink", 0),    # dark plum-silk outline (#3c1c38)
        "H": C("pink", 5),    # pale blush silk sheen (#f4c8cc)
        "h": C("aka", 7),     # creamy peach silk sheen (#f0cc9c)
        "P": C("pink", 4),    # soft peach-pink silk (#e09aa8)
        "W": C("red", 5),     # warm ripe peach silk (#ee9a6a)
        "S": C("pink", 3),    # shaded rose-peach silk (#c47088)
        "D": C("pink", 2),    # deeper silk fold shadow (#984c6a)
        "T": C("cream", 5),   # cream-gold silk vamp trim (#f2e8c4)
        "c": C("cedar", 2),   # recessed shadow under vamp (#7a543e)
        "I": C("cedar", 5),   # warm tan footbed insole (#d2ac78)
        "i": C("cedar", 4),   # mid tan footbed insole (#b88e5c)
        "L": C("cedar", 1),   # leather sole / heel rim (#5a3b38)
    }

    # Upper-center pair (angled slightly up-left and up-right, toes poking above back rim)
    center_left_slipper = [
        "OOO..",
        "OHPO.",
        "OhWPO",
        "OPWSO",
        "OTTSO",
        ".OcIO",
        ".OiLO",
        "..OO.",
    ]
    center_right_slipper = [
        "..OOO",
        ".OHPO",
        "OhWSO",
        "OPWDO",
        "OTTDO",
        "OicO.",
        "OiLO.",
        ".OO..",
    ]

    # Left pair (lying flat angled up-left, soft rounded toes pointing up & left over rim)
    up_left_slipper = [
        ".OOO...",
        "OHhPO..",
        "OHWWPO.",
        "OPWSTSO",
        ".OSTcIO",
        "..OcIiO",
        "...OiLO",
        "....OO.",
    ]

    # Right pair (lying flat angled up-right, top-left lit, toes pointing up & right over rim)
    up_right_slipper = [
        "...OOO.",
        "..OHPWO",
        ".OhWWSO",
        "OSTWSDO",
        "OicTDO.",
        "OIicO..",
        "OLiO...",
        ".OO....",
    ]

    # Front foreground pair (lying flat horizontally, toes pointing outward left & right)
    flat_out_left = [
        ".OOOO...",
        "OHhWPTO.",
        "OHWSTcIO",
        ".OSDLLLO",
        "..OOOOO.",
    ]
    flat_out_right = [
        "...OOOO.",
        ".OTHWPWO",
        "OicTWSDO",
        "OLLLSDO.",
        ".OOOOO..",
    ]

    # Layer pairs back-to-front so they nest naturally in the basket
    stamp_grid(img, 11, 5, center_left_slipper, slipper_cmap)
    stamp_grid(img, 16, 5, center_right_slipper, slipper_cmap)

    stamp_grid(img, 6, 6, up_left_slipper, slipper_cmap)
    stamp_grid(img, 19, 6, up_right_slipper, slipper_cmap)

    stamp_grid(img, 2, 8, up_left_slipper, slipper_cmap)
    stamp_grid(img, 23, 8, up_right_slipper, slipper_cmap)

    stamp_grid(img, 7, 12, flat_out_left, slipper_cmap)
    stamp_grid(img, 16, 13, flat_out_right, slipper_cmap)

    # 4. Front braided rim cradling the slippers + woven wicker basket front wall (y=15..28)
    def rim_top_y(x: int) -> int:
        if x in (3, 4, 27, 28):
            return 15
        if x in (5, 6, 7, 24, 25, 26):
            return 16
        return 17

    def row_bounds(y: int) -> tuple[int, int]:
        if y <= 18:
            return (2, 29)
        if y <= 21:
            return (3, 28)
        if y <= 24:
            return (4, 27)
        if y <= 26:
            return (5, 26)
        if y == 27:
            return (6, 25)
        return (7, 24)

    # Draw front braided rim across x=3..28
    for x in range(3, 29):
        ry = rim_top_y(x)
        # Inner/top outline of front rim
        put_px(img, x, ry, C("straw", 0))

        # 2px thick diagonal rope braid (ry+1 and ry+2)
        t1 = (x % 3) == 0
        t2 = ((x + 1) % 3) == 0
        if x < 12:
            c1 = C("straw", 2) if t1 else C("straw", 5)
            c2 = C("straw", 2) if t2 else C("straw", 4)
            crease = C("straw", 1)
        elif x <= 21:
            c1 = C("straw", 2) if t1 else C("straw", 4)
            c2 = C("straw", 1) if t2 else C("straw", 3)
            crease = C("straw", 0)
        else:
            c1 = C("straw", 1) if t1 else C("straw", 3)
            c2 = C("straw", 1) if t2 else C("straw", 2)
            crease = C("straw", 0)

        put_px(img, x, ry + 1, c1)
        put_px(img, x, ry + 2, c2)
        put_px(img, x, ry + 3, crease)

    # Draw woven wicker front wall & tapered basket silhouette (y=16..28)
    for y in range(16, 29):
        xmin, xmax = row_bounds(y)
        put_px(img, xmin, y, C("straw", 0))
        put_px(img, xmax, y, C("straw", 0))

        if y == 28:
            for x in range(xmin, xmax + 1):
                put_px(img, x, y, C("straw", 0))
            continue

        band = (y - 18) // 2
        sub = (y - 18) % 2
        shift = (band % 2) * 2

        for x in range(xmin + 1, xmax):
            if y <= rim_top_y(x) + 3:
                continue

            pos = (x + shift) % 4
            is_bottom_shade = y >= 26

            if pos == 0:
                # Vertical warp rib dip between horizontal wicker stitches
                if x < 12 and not is_bottom_shade:
                    col = C("straw", 2)
                elif x <= 21 and not is_bottom_shade:
                    col = C("straw", 1)
                else:
                    col = C("straw", 0)
            else:
                # Horizontal wicker weaver puff, top-left lit
                if x < 12 and not is_bottom_shade:
                    col = C("straw", 4) if (sub == 0 and pos == 1) else C("straw", 3)
                elif x <= 20 and not is_bottom_shade:
                    col = C("straw", 3) if sub == 0 else C("straw", 2)
                else:
                    col = C("straw", 2) if (sub == 0 and not is_bottom_shade) else C("straw", 1)

            put_px(img, x, y, col)

    return img


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-rhubarb-free-berry-jugs": make_berry_jugs_crate(),
        "fa-market-peach-slipper-bin": make_peach_slipper_bin(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()