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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RGBA_PALETTE = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE.items()
}

VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for colors in RGBA_PALETTE.values()
    for rgba in colors
}


def C(ramp, idx):
    return RGBA_PALETTE[ramp][idx]


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def validate_image(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) not in palette")


def draw_foldout_tackle_box():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ground contact shadow (shifted slightly right for top-left light)
    hline(img, 8, 25, 29, C("ink", 0))
    px(img, 7, 28, C("ink", 0))
    px(img, 25, 28, C("ink", 0))
    px(img, 25, 27, C("ink", 0))

    # --- Open wooden back lid (x: 8..23, y: 2..9) ---
    hline(img, 9, 22, 2, C("wood", 0))
    vline(img, 8, 3, 9, C("wood", 0))
    vline(img, 23, 3, 9, C("wood", 0))
    hline(img, 9, 16, 3, C("cedar", 5))
    hline(img, 17, 22, 3, C("cedar", 4))
    vline(img, 9, 4, 8, C("cedar", 4))
    vline(img, 22, 4, 8, C("wood", 3))

    # Recessed lid interior panel + cork lure strip
    rect(img, 10, 4, 21, 8, C("wood", 3))
    hline(img, 10, 21, 4, C("wood", 1))
    vline(img, 10, 4, 8, C("wood", 2))
    rect(img, 11, 5, 20, 7, C("straw", 3))
    hline(img, 11, 17, 5, C("straw", 4))
    # Pinned flies/hooks on lid cork strip
    px(img, 12, 6, C("red", 4))
    px(img, 13, 6, C("orange", 4))
    px(img, 14, 7, C("steel", 6))
    px(img, 17, 6, C("yellow", 4))
    px(img, 18, 6, C("green", 4))
    px(img, 19, 7, C("steel", 5))

    # Lid seam and brass hinges at y=9
    hline(img, 9, 22, 9, C("wood", 1))
    px(img, 11, 9, C("yellow", 4))
    px(img, 12, 9, C("yellow", 2))
    px(img, 19, 9, C("yellow", 3))
    px(img, 20, 9, C("yellow", 1))

    # --- Main central brown wooden chest (x: 7..24, y: 10..28) ---
    # Deep central compartment well (x: 8..23, y: 10..18)
    hline(img, 8, 16, 10, C("cedar", 4))
    hline(img, 17, 23, 10, C("wood", 4))
    rect(img, 9, 11, 22, 12, C("darkwood", 2))
    rect(img, 9, 13, 22, 18, C("darkwood", 1))
    hline(img, 9, 22, 13, C("darkwood", 0))
    vline(img, 11, 13, 18, C("darkwood", 0))

    # Fishing gear inside deep central compartment
    # Red-and-white diagonal fishing float/bobber
    px(img, 12, 14, C("white", 5))
    px(img, 13, 15, C("red", 4))
    px(img, 14, 15, C("red", 3))
    px(img, 13, 16, C("red", 3))
    px(img, 14, 16, C("white", 6))
    px(img, 15, 16, C("white", 4))
    px(img, 15, 17, C("white", 5))
    px(img, 16, 17, C("red", 3))

    # Spool of teal fishing line and silver leader hook
    px(img, 17, 14, C("cedar", 4))
    px(img, 18, 14, C("teal", 4))
    px(img, 19, 14, C("teal", 3))
    px(img, 18, 15, C("teal", 3))
    px(img, 19, 15, C("teal", 2))
    px(img, 20, 15, C("cedar", 3))
    px(img, 17, 17, C("steel", 6))
    px(img, 18, 17, C("steel", 5))
    px(img, 19, 18, C("yellow", 4))

    # Front rim of central chest (y: 19)
    vline(img, 7, 19, 28, C("wood", 0))
    vline(img, 24, 19, 28, C("wood", 0))
    hline(img, 7, 24, 28, C("wood", 0))
    hline(img, 8, 16, 19, C("cedar", 5))
    hline(img, 17, 23, 19, C("cedar", 4))

    # Front wooden chest face (y: 20..27, x: 8..23)
    hline(img, 8, 15, 20, C("wood", 6))
    hline(img, 16, 20, 20, C("wood", 5))
    hline(img, 21, 23, 20, C("wood", 4))

    rect(img, 8, 21, 14, 26, C("wood", 4))
    rect(img, 15, 21, 20, 26, C("wood", 3))
    rect(img, 21, 21, 23, 26, C("wood", 2))

    # Subtle wood plank grain and shading on front face
    hline(img, 9, 12, 22, C("wood", 5))
    hline(img, 8, 14, 24, C("wood", 3))
    hline(img, 15, 20, 24, C("wood", 2))
    hline(img, 21, 23, 24, C("wood", 1))
    hline(img, 10, 13, 25, C("wood", 5))
    hline(img, 8, 15, 27, C("wood", 2))
    hline(img, 16, 23, 27, C("wood", 1))

    # Under-tray shadow on top-left and top-right corners of front face
    hline(img, 8, 11, 20, C("wood", 2))
    hline(img, 20, 23, 20, C("wood", 1))

    # Brass bottom corner brackets
    px(img, 8, 26, C("yellow", 3))
    px(img, 8, 27, C("yellow", 3))
    px(img, 9, 27, C("yellow", 2))
    px(img, 23, 26, C("yellow", 2))
    px(img, 23, 27, C("yellow", 1))
    px(img, 22, 27, C("yellow", 2))

    # Broad brass front clasp (x: 13..18, y: 20..24)
    hline(img, 13, 18, 24, C("wood", 1))
    rect(img, 13, 20, 18, 23, C("yellow", 3))
    hline(img, 13, 17, 20, C("yellow", 4))
    vline(img, 13, 20, 22, C("yellow", 4))
    vline(img, 18, 20, 23, C("yellow", 1))
    hline(img, 14, 18, 23, C("yellow", 2))
    px(img, 14, 21, C("yellow", 5))
    px(img, 15, 22, C("yellow", 0))
    px(img, 16, 22, C("yellow", 0))

    # --- Stepped Fold-Out Trays (Left Side) ---
    # 1. Left Upper-Outer Tray (x: 1..9, y: 6..13)
    rect(img, 1, 6, 9, 13, C("wood", 0))
    hline(img, 2, 8, 7, C("cedar", 5))
    vline(img, 2, 7, 11, C("cedar", 5))
    vline(img, 8, 7, 11, C("cedar", 4))
    hline(img, 2, 8, 11, C("cedar", 5))
    hline(img, 2, 8, 12, C("wood", 4))
    # Divided compartments (x: 3..7, y: 8..10)
    rect(img, 3, 8, 7, 10, C("darkwood", 1))
    vline(img, 5, 8, 10, C("cedar", 4))
    # Left slot: silver hooks
    px(img, 3, 8, C("steel", 5))
    px(img, 3, 9, C("steel", 6))
    px(img, 4, 10, C("steel", 6))
    px(img, 4, 9, C("steel", 4))
    # Right slot: orange-yellow feather lure
    px(img, 6, 9, C("orange", 4))
    px(img, 7, 9, C("yellow", 4))
    px(img, 7, 8, C("steel", 6))

    # 2. Left Lower-Inner Stepped Tray (x: 3..11, y: 12..19)
    rect(img, 3, 12, 11, 19, C("wood", 0))
    hline(img, 4, 10, 13, C("cedar", 4))
    vline(img, 4, 13, 17, C("cedar", 5))
    vline(img, 10, 13, 17, C("cedar", 4))
    hline(img, 4, 10, 17, C("cedar", 5))
    hline(img, 4, 7, 18, C("wood", 4))
    hline(img, 8, 10, 18, C("wood", 3))
    # Divided compartments (x: 5..9, y: 14..16)
    rect(img, 5, 14, 9, 16, C("darkwood", 1))
    vline(img, 7, 14, 16, C("cedar", 4))
    # Left slot: small red/white float
    px(img, 5, 14, C("red", 4))
    px(img, 6, 14, C("red", 3))
    px(img, 5, 15, C("white", 6))
    px(img, 6, 15, C("white", 4))
    # Right slot: brass spoon lure & hook
    px(img, 8, 14, C("yellow", 5))
    px(img, 8, 15, C("yellow", 3))
    px(img, 9, 15, C("red", 4))
    px(img, 9, 16, C("steel", 6))

    # --- Stepped Fold-Out Trays (Right Side) ---
    # 1. Right Upper-Outer Tray (x: 22..30, y: 6..13)
    rect(img, 22, 6, 30, 13, C("wood", 0))
    hline(img, 23, 29, 7, C("cedar", 4))
    vline(img, 23, 7, 11, C("cedar", 4))
    vline(img, 29, 7, 11, C("wood", 4))
    hline(img, 23, 29, 11, C("cedar", 4))
    hline(img, 23, 27, 12, C("wood", 3))
    hline(img, 28, 29, 12, C("wood", 2))
    # Divided compartments (x: 24..28, y: 8..10)
    rect(img, 24, 8, 28, 10, C("darkwood", 1))
    vline(img, 26, 8, 10, C("wood", 4))
    # Left slot: blue minnow lure
    px(img, 24, 9, C("blue", 4))
    px(img, 25, 9, C("blue", 5))
    px(img, 25, 10, C("steel", 5))
    # Right slot: silver hooks
    px(img, 27, 8, C("steel", 6))
    px(img, 28, 9, C("steel", 5))
    px(img, 27, 10, C("steel", 6))

    # 2. Right Lower-Inner Stepped Tray (x: 20..28, y: 12..19)
    rect(img, 20, 12, 28, 19, C("wood", 0))
    hline(img, 21, 27, 13, C("wood", 4))
    vline(img, 21, 13, 17, C("cedar", 4))
    vline(img, 27, 13, 17, C("wood", 3))
    hline(img, 21, 27, 17, C("cedar", 4))
    hline(img, 21, 25, 18, C("wood", 3))
    hline(img, 26, 27, 18, C("wood", 2))
    # Divided compartments (x: 22..26, y: 14..16)
    rect(img, 22, 14, 26, 16, C("darkwood", 1))
    vline(img, 24, 14, 16, C("wood", 4))
    # Left slot: green/yellow jig lure
    px(img, 22, 14, C("green", 4))
    px(img, 23, 15, C("yellow", 4))
    px(img, 22, 16, C("steel", 5))
    # Right slot: red fly & lead weights
    px(img, 25, 14, C("red", 4))
    px(img, 26, 15, C("steel", 6))
    px(img, 25, 16, C("steel", 3))

    # --- Steel Cantilever Linkage Arms ---
    # Left linkage bar
    px(img, 2, 12, C("steel", 5))
    px(img, 3, 13, C("steel", 4))
    px(img, 4, 18, C("steel", 5))
    px(img, 5, 19, C("steel", 4))
    px(img, 6, 20, C("steel", 5))
    px(img, 7, 20, C("steel", 2))
    # Right linkage bar
    px(img, 29, 12, C("steel", 4))
    px(img, 28, 13, C("steel", 3))
    px(img, 27, 18, C("steel", 4))
    px(img, 26, 19, C("steel", 3))
    px(img, 25, 20, C("steel", 4))
    px(img, 24, 20, C("steel", 1))

    return img


def draw_wool_cape_hamper():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ground contact shadow
    hline(img, 7, 25, 29, C("ink", 0))
    px(img, 6, 28, C("ink", 0))
    px(img, 25, 28, C("ink", 0))
    px(img, 26, 28, C("ink", 0))

    # --- Open Hinged Wicker Lid at Back (x: 5..26, y: 2..11) ---
    hline(img, 7, 24, 2, C("straw", 0))
    px(img, 6, 3, C("straw", 0))
    px(img, 25, 3, C("straw", 0))
    vline(img, 5, 4, 10, C("straw", 0))
    vline(img, 26, 4, 10, C("straw", 0))

    # Braided lid outer frame (lit top-left, shaded right)
    hline(img, 7, 17, 3, C("straw", 5))
    hline(img, 18, 24, 3, C("straw", 4))
    for y in range(4, 10):
        px(img, 6, y, C("straw", 5 if y % 2 == 0 else 4))
        px(img, 25, y, C("straw", 3 if y % 2 == 0 else 2))

    # Inner recessed frame border of open lid
    hline(img, 7, 24, 4, C("straw", 1))
    vline(img, 7, 4, 9, C("straw", 1))
    vline(img, 24, 4, 9, C("straw", 1))

    # Woven wicker underside panel of lid (x: 8..23, y: 5..9)
    for y in range(5, 10):
        for x in range(8, 24):
            cell = ((x // 2) + y) % 2
            if x < 15:
                col = C("straw", 3 if cell == 0 else 2)
            elif x < 20:
                col = C("straw", 2 if cell == 0 else 1)
            else:
                col = C("straw", 2 if (cell == 0 and y % 2 == 1) else 1)
            px(img, x, y, col)

    # Continuous braided wicker hinge seam along y=10..11
    for x in range(6, 26):
        px(img, x, 10, C("straw", 2 if x % 2 == 0 else 1))
    hline(img, 6, 25, 11, C("straw", 0))

    # --- Main Wicker Hamper Body (x: 4..27, y: 11..28) ---
    # Side woven carry handles
    vline(img, 3, 20, 22, C("straw", 0))
    px(img, 4, 19, C("straw", 0))
    px(img, 4, 23, C("straw", 0))
    px(img, 4, 20, C("straw", 4))
    px(img, 4, 21, C("straw", 5))
    px(img, 4, 22, C("straw", 3))

    vline(img, 28, 20, 22, C("straw", 0))
    px(img, 27, 19, C("straw", 0))
    px(img, 27, 23, C("straw", 0))
    px(img, 27, 20, C("straw", 2))
    px(img, 27, 21, C("straw", 2))
    px(img, 27, 22, C("straw", 1))

    # Outer outline of hamper front & sides
    vline(img, 4, 12, 17, C("straw", 0))
    vline(img, 27, 12, 17, C("straw", 0))
    vline(img, 5, 18, 26, C("straw", 0))
    vline(img, 26, 18, 26, C("straw", 0))
    px(img, 6, 27, C("straw", 0))
    px(img, 25, 27, C("straw", 0))
    hline(img, 6, 25, 28, C("straw", 0))

    # Front & side woven basketweave body (x: 6..25, y: 19..26)
    for y in range(19, 27):
        for x in range(6, 26):
            weave_hi = (((x + (2 if y % 2 else 0)) // 2) % 2) == 0
            rib_groove = (x % 4 == 0) and ((y + (x // 4)) % 2 == 0)
            if x <= 12:
                if rib_groove:
                    col = C("straw", 2)
                elif weave_hi:
                    col = C("straw", 4 if x > 7 else 5)
                else:
                    col = C("straw", 3)
            elif x <= 19:
                if rib_groove:
                    col = C("straw", 1)
                elif weave_hi:
                    col = C("straw", 4 if y < 22 else 3)
                else:
                    col = C("straw", 2)
            else:
                if rib_groove or x == 25:
                    col = C("straw", 1)
                elif weave_hi:
                    col = C("straw", 2)
                else:
                    col = C("straw", 1)
            px(img, x, y, col)

    # Lip shadow directly beneath front rim
    hline(img, 6, 25, 19, C("straw", 1))
    hline(img, 6, 12, 19, C("straw", 2))

    # Braided bottom base rim (y: 27, x: 7..24)
    for x in range(7, 25):
        if x < 15:
            px(img, x, 27, C("straw", 4 if x % 2 == 0 else 3))
        elif x < 21:
            px(img, x, 27, C("straw", 3 if x % 2 == 0 else 2))
        else:
            px(img, x, 27, C("straw", 2 if x % 2 == 0 else 1))

    # --- Top Opening Plane & Rolled Wicker Rim (y: 11..18) ---
    # Deep interior basket cavity (visible especially on the right side)
    rect(img, 7, 12, 24, 16, C("darkwood", 0))
    vline(img, 24, 12, 16, C("straw", 1))
    vline(img, 23, 12, 16, C("straw", 0))
    hline(img, 7, 23, 12, C("straw", 0))

    # Left rolled braided rim (x: 5..6, y: 12..17)
    for y in range(12, 18):
        px(img, 5, y, C("straw", 5 if y % 2 == 0 else 4))
        px(img, 6, y, C("straw", 3 if y % 2 == 0 else 4))

    # Right rolled braided rim (x: 25..26, y: 12..17)
    for y in range(12, 18):
        px(img, 25, y, C("straw", 2 if y % 2 == 0 else 1))
        px(img, 26, y, C("straw", 3 if y % 2 == 0 else 2))

    # Front rolled braided rim (x: 6..25, y: 17..18)
    for x in range(6, 26):
        if x < 15:
            px(img, x, 17, C("straw", 5 if x % 2 == 0 else 4))
            px(img, x, 18, C("straw", 4 if x % 2 == 1 else 3))
        elif x < 21:
            px(img, x, 17, C("straw", 4 if x % 2 == 0 else 3))
            px(img, x, 18, C("straw", 3 if x % 2 == 1 else 2))
        else:
            px(img, x, 17, C("straw", 3 if x % 2 == 0 else 2))
            px(img, x, 18, C("straw", 2 if x % 2 == 1 else 1))

    # --- Folded Brown Wool Cape Inside Hamper + Corner Draped Over Rim ---
    # Back folded layer lying inside basket (x: 7..20, y: 12..14)
    hline(img, 8, 19, 12, C("cha", 0))
    px(img, 7, 13, C("cha", 0))
    px(img, 20, 13, C("cha", 0))
    hline(img, 8, 14, 13, C("cha", 5))
    hline(img, 15, 18, 13, C("cha", 4))
    px(img, 19, 13, C("cha", 3))
    hline(img, 8, 13, 14, C("cha", 4))
    hline(img, 14, 18, 14, C("cha", 3))
    px(img, 19, 14, C("cha", 2))
    px(img, 20, 14, C("cha", 0))
    # Soft crease between folded layers
    hline(img, 9, 19, 14, C("cha", 1))
    px(img, 8, 14, C("cha", 3))

    # Second folded wool layer inside opening (x: 7..21, y: 15..16)
    px(img, 7, 15, C("cha", 0))
    px(img, 7, 16, C("cha", 0))
    hline(img, 8, 14, 15, C("cha", 5))
    hline(img, 15, 19, 15, C("cha", 4))
    px(img, 20, 15, C("cha", 2))
    px(img, 21, 15, C("cha", 0))

    hline(img, 8, 14, 16, C("cha", 4))
    hline(img, 15, 18, 16, C("cha", 3))
    hline(img, 19, 20, 16, C("cha", 2))
    px(img, 21, 16, C("cha", 0))

    # Cast shadow of draped wool corner onto front wicker face
    px(img, 16, 18, C("straw", 1))
    px(img, 16, 19, C("straw", 0))
    px(img, 16, 20, C("straw", 1))
    px(img, 15, 20, C("straw", 0))
    px(img, 15, 21, C("straw", 0))
    px(img, 15, 22, C("straw", 1))
    px(img, 14, 22, C("straw", 0))
    px(img, 14, 23, C("straw", 0))
    px(img, 13, 24, C("straw", 0))
    px(img, 12, 25, C("straw", 0))
    px(img, 11, 26, C("straw", 1))
    px(img, 10, 26, C("straw", 1))

    # Asymmetric triangular cape corner draped over front-left rim (x: 8..15, y: 17..25)
    # Row 17..18: cresting over the front rim
    px(img, 8, 17, C("cha", 0))
    hline(img, 9, 12, 17, C("cha", 5))
    hline(img, 13, 14, 17, C("cha", 4))
    px(img, 15, 17, C("cha", 0))

    px(img, 8, 18, C("cha", 0))
    hline(img, 9, 11, 18, C("cha", 5))
    hline(img, 12, 13, 18, C("cha", 4))
    px(img, 14, 18, C("cha", 3))
    px(img, 15, 18, C("cha", 0))

    # Row 19..25: hanging wool drape with soft vertical pleat and hem
    px(img, 8, 19, C("cha", 0))
    px(img, 9, 19, C("cha", 5))
    px(img, 10, 19, C("cha", 4))
    px(img, 11, 19, C("cha", 2))
    px(img, 12, 19, C("cha", 4))
    px(img, 13, 19, C("cha", 3))
    px(img, 14, 19, C("cha", 2))
    px(img, 15, 19, C("cha", 0))

    px(img, 8, 20, C("cha", 0))
    px(img, 9, 20, C("cha", 5))
    px(img, 10, 20, C("cha", 4))
    px(img, 11, 20, C("cha", 2))
    px(img, 12, 20, C("cha", 4))
    px(img, 13, 20, C("cha", 2))
    px(img, 14, 20, C("cha", 0))

    px(img, 8, 21, C("cha", 0))
    px(img, 9, 21, C("cha", 4))
    px(img, 10, 21, C("cha", 4))
    px(img, 11, 21, C("cha", 2))
    px(img, 12, 21, C("cha", 3))
    px(img, 13, 21, C("cha", 2))
    px(img, 14, 21, C("cha", 0))

    px(img, 9, 22, C("cha", 0))
    px(img, 10, 22, C("cha", 5))
    px(img, 11, 22, C("cha", 3))
    px(img, 12, 22, C("cha", 2))
    px(img, 13, 22, C("cha", 0))

    px(img, 9, 23, C("cha", 0))
    px(img, 10, 23, C("cha", 4))
    px(img, 11, 23, C("cha", 3))
    px(img, 12, 23, C("cha", 1))
    px(img, 13, 23, C("cha", 0))

    px(img, 9, 24, C("cha", 0))
    px(img, 10, 24, C("cha", 4))
    px(img, 11, 24, C("cha", 2))
    px(img, 12, 24, C("cha", 0))

    px(img, 10, 25, C("cha", 0))
    px(img, 11, 25, C("cha", 0))

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-lodge-foldout-tackle-box": (draw_foldout_tackle_box(), (32, 32)),
        "fa-lodge-wool-cape-hamper": (draw_wool_cape_hamper(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_image(img, size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()